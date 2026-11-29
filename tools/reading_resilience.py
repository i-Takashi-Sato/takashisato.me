#!/usr/bin/env python3
"""Reading-resilience stress probes, separate from automated WCAG conformance claims."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from visual_smoke import BASE, PAGES, JA_INDEX_GEOMETRY

OUT = Path("artifacts/visual-smoke/resilience")
CASES = (
    ("landscape", (844, 390), {}),
    ("reflow", (320, 768), {}),
    ("large-text", (390, 844), {}),
    ("forced-colors", (390, 844), {"forced_colors": "active"}),
    ("font-unavailable", (390, 844), {}),
    ("script-unavailable", (390, 844), {"java_script_enabled": False}),
    ("print", (794, 1123), {}),
)
MEASURE = """() => {
  const root = document.documentElement;
  const head = document.querySelector('main h1');
  const outside = [...document.querySelectorAll('main h1,main h2,main h3,main p,main a[href],main dt,main dd')]
    .filter(el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden')
    .map(el => {
      const r = el.getBoundingClientRect();
      return {tag: el.tagName, text: el.textContent.trim().slice(0,100),
              left: Math.round(r.left), right: Math.round(r.right),
              width: Math.round(r.width)};
    }).filter(r => r.width > 0 && (r.left < -3 || r.right > innerWidth + 3)).slice(0,12);
  const brand = document.querySelector('.header-inner .brand');
  const nav = document.querySelector('.header-inner .site-nav');
  const b = brand?.getBoundingClientRect(), n = nav?.getBoundingClientRect();
  const headerOverlap = !!(b && n && b.width && n.width &&
    Math.min(b.right,n.right)-Math.max(b.left,n.left)>1 &&
    Math.min(b.bottom,n.bottom)-Math.max(b.top,n.top)>1);
  const headerOutside = [...document.querySelectorAll('.header-inner .brand,.header-inner .site-nav a')]
    .filter(el => el.getClientRects().length)
    .map(el => el.getBoundingClientRect())
    .some(r => r.width > 0 && (r.left < -3 || r.right > innerWidth + 3));
  const overflowCandidates = root.scrollWidth > innerWidth + 3
    ? [...document.querySelectorAll('body *')].filter(el => el.getClientRects().length)
      .map(el => {
        const r = el.getBoundingClientRect(), style = getComputedStyle(el);
        return {tag: el.tagName, id: el.id, classes: el.getAttribute('class') || '',
                left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width),
                scrollWidth: el.scrollWidth, clientWidth: el.clientWidth,
                overflowX: style.overflowX, position: style.position};
      }).filter(r => r.width > 0 && (r.left < -3 || r.right > innerWidth + 3 ||
           (r.scrollWidth > r.clientWidth + 3 && r.overflowX === 'visible')))
      .sort((a,b) => Math.max(b.right-innerWidth,-b.left,b.scrollWidth-b.clientWidth) -
                     Math.max(a.right-innerWidth,-a.left,a.scrollWidth-a.clientWidth)).slice(0,30)
    : [];
  return {viewport: innerWidth, scrollWidth: root.scrollWidth,
          heading: head?.textContent.trim() || '', outside, headerOverlap, headerOutside,
          overflowCandidates, fontStatus: document.fonts.status};
}"""


def run(engine: str) -> int:
    # Chromium retains the complete seven-mode suite. The other engines
    # exercise the five comparable screen-reading modes; print and forced
    # colors remain separately covered by the Chromium suite.
    cases = CASES if engine == "chromium" else tuple(case for case in CASES if case[0] not in ("print", "forced-colors"))
    out = OUT if engine == "chromium" else Path("artifacts/cross-engine/resilience") / engine
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    records = []
    with sync_playwright() as pw:
        browser = getattr(pw, engine).launch()
        for mode, (width, height), options in cases:
            context = browser.new_context(
                viewport={"width": width, "height": height},
                reduced_motion="reduce", **options,
            )
            if mode == "font-unavailable":
                context.route("**/*", lambda route: route.abort() if route.request.resource_type == "font" else route.continue_())
            page = context.new_page()
            for name, route in PAGES.items():
                prefix = f"{engine}/{mode}/{name}"
                print(f"Checking {prefix}", flush=True)
                problems = []
                page.goto(BASE + route, wait_until="networkidle")
                if mode == "large-text":
                    # Deliberate root-font stress, not a claim of native browser zoom equivalence.
                    page.evaluate("document.documentElement.style.setProperty('font-size','200%','important')")
                if mode == "print":
                    page.emulate_media(media="print")
                # Firefox with page scripting disabled can stall asynchronous
                # evaluation. The no-script case verifies geometry after load
                # without requiring a page-world Promise to resolve.
                if mode != "script-unavailable":
                    page.evaluate("""() => Promise.race([document.fonts.ready, new Promise((_, reject) => setTimeout(() => reject(new Error('Font readiness timed out')), 15000))])""")
                else:
                    page.wait_for_load_state("load", timeout=15000)
                    page.locator("main h1").wait_for(state="visible", timeout=15000)
                if not page.locator("main h1").is_visible():
                    problems.append("main heading is not visible")
                metrics = page.evaluate(MEASURE)
                if name == "about" and mode != "print":
                    measure_identity = """() => {
                      const nodes = [...document.querySelectorAll('.portrait-name h1,.portrait-name [lang=ja]')];
                      const entries = nodes.map(el => {
                        const r = el.getBoundingClientRect(), range = document.createRange();
                        range.selectNodeContents(el);
                        const rects = [...range.getClientRects()].filter(t => t.width > 0 && t.height > 0);
                        return {text: el.textContent.trim(), writingMode: getComputedStyle(el).writingMode,
                          width: r.width, height: r.height, left: r.left, right: r.right,
                          top: r.top, bottom: r.bottom,
                          // Vertical font ranges can extend beyond the narrow inline box
                          // in Gecko without clipping. Test actual viewport bounds for
                          // vertical ink; retain element containment for horizontal text.
                          textFits: rects.length > 0 && rects.every(t =>
                            t.left >= -3 && t.right <= innerWidth + 3 &&
                            (getComputedStyle(el).writingMode !== 'horizontal-tb' ||
                             (t.left >= r.left - 3 && t.right <= r.right + 3))),
                          rects: rects.map(t => ({left:t.left,right:t.right,top:t.top,bottom:t.bottom}))};
                      });
                      const overlap = entries.length === 2 &&
                        Math.min(entries[0].right, entries[1].right) > Math.max(entries[0].left, entries[1].left) &&
                        Math.min(entries[0].bottom, entries[1].bottom) > Math.max(entries[0].top, entries[1].top);
                      const inkOverlap = entries.length === 2 && entries[0].rects.some(a =>
                        entries[1].rects.some(b => Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
                          Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1));
                      return {entries, overlap: overlap || inkOverlap, scrollWidth: document.documentElement.scrollWidth};
                    }"""
                    def identity_safe(report):
                        rows = report["entries"]
                        return (len(rows) == 2 and not report["overlap"] and report["scrollWidth"] <= width + 3
                                and all(row["width"] > 0 and row["height"] > 0 and row["left"] >= -3
                                        and row["right"] <= width + 3 and row["textFits"] for row in rows))
                    report = page.evaluate(measure_identity)
                    identity = report["entries"]
                    metrics["authorIdentity"] = report
                    if not identity_safe(report):
                        problems.append("author identity is clipped, collapsed, overlapping, or outside viewport")
                    if mode == "large-text":
                        # Disable the optional container query to test intrinsic reflow directly.
                        override = page.add_style_tag(content=".portrait-inner{container-type:normal!important;container-name:none!important}")
                        try:
                            fallback = page.evaluate(measure_identity)
                            metrics["authorIdentityWithoutContainer"] = fallback
                            if not identity_safe(fallback):
                                problems.append("author identity is unsafe without the optional container query")
                        finally:
                            override.evaluate("el => el.remove()")
                    if mode == "reflow" and (len(identity) != 2 or identity[1]["writingMode"] != "vertical-rl"):
                        problems.append("author identity not vertically composed at 320px default text")
                if name == "papers" and mode not in ("print", "forced-colors"):
                    typography = page.evaluate("""() => {
                      const labels = [...document.querySelectorAll('#japanese .section-head>.label,#japanese .record-row>div:first-child>.label,#japanese .ja-evidence>h3')];
                      const prose = [...document.querySelectorAll('#japanese p:not(.label),#japanese .record-row h3,#japanese .section-head h2')];
                      return {count: labels.length, vertical: labels.every(el => getComputedStyle(el).writingMode === 'vertical-rl'),
                        horizontal: prose.every(el => getComputedStyle(el).writingMode === 'horizontal-tb'),
                        leftAligned: [...document.querySelectorAll('#japanese p:not(.label)')].every(el => ['start','left'].includes(getComputedStyle(el).textAlign))};
                    }""")
                    metrics["japaneseTypography"] = typography
                    index_report = page.evaluate(JA_INDEX_GEOMETRY)
                    metrics["japaneseIndexGeometry"] = index_report
                    if mode != "font-unavailable" and (len(index_report) != 5 or not all(row["valid"] for row in index_report)):
                        problems.append("Japanese index glyph overlap or clipping")
                    if typography["count"] < 5 or not typography["vertical"] or not typography["horizontal"]:
                        problems.append("Japanese index/argument writing-mode contract violated")
                    if width <= 760 and not typography["leftAligned"]:
                        problems.append("narrow Japanese prose is not start-aligned")
                if mode != "print" and metrics["scrollWidth"] > metrics["viewport"] + 3:
                    problems.append("document horizontal overflow")
                if mode != "print" and metrics["outside"]:
                    problems.append("visible reading element extends outside viewport")
                if mode != "print" and metrics["headerOverlap"]:
                    problems.append("brand and navigation overlap")
                if mode != "print" and metrics["headerOutside"]:
                    problems.append("header reading target extends outside viewport")
                if name.startswith("part") and mode != "print":
                    for selector in ('main a[href*="papers.ssrn.com"]', 'main a[href*="/pdf/v6.2/"]'):
                        if not any(link.is_visible() for link in page.locator(selector).all()):
                            problems.append("missing visible research route: " + selector)
                if mode == "reflow":
                    page.keyboard.press("Tab")
                    if page.evaluate("document.activeElement?.classList.contains('skip-link')") is not True:
                        problems.append("first keyboard target is not the skip link")
                    else:
                        page.keyboard.press("Enter")
                        if page.evaluate("location.hash") != "#main":
                            problems.append("skip link did not navigate to main")
                if mode == "print":
                    page.emulate_media(media="screen")
                records.append({"engine": engine, "mode": mode, "page": name, "metrics": metrics, "problems": problems})
                if problems:
                    print(f"{prefix} diagnostic geometry: {json.dumps(metrics, ensure_ascii=False)}", flush=True)
                    failures.extend(f"{prefix}: {problem}" for problem in problems)
                if problems or mode == "large-text":
                    # WebKit can exceed its raster limit even when scrollHeight
                    # is below the nominal limit. Keep full-document geometry
                    # assertions, but record bounded viewport evidence.
                    full_page = engine == "chromium"
                    records[-1]["screenshotScope"] = "full-page" if full_page else "viewport"
                    page.screenshot(path=str(out / f"{mode}-{name}.png"), full_page=full_page, timeout=15000)
            context.close()
        browser.close()
    (out / "report.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for failure in failures:
        print(failure)
    print(f"Reading-resilience probes ({engine}): {len(records)} page/mode combinations, {len(failures)} findings.")
    return int(bool(failures))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--cross-engine", action="store_true", help="Run comparable screen-reading probes on Firefox and WebKit.")
    selection.add_argument("--engine", choices=("chromium", "firefox", "webkit"), help="Run one engine in an independent CI job.")
    args = parser.parse_args()
    engines = ("firefox", "webkit") if args.cross_engine else (args.engine or "chromium",)
    # Evaluate both engines even if one reports failures.
    return int(any([run(engine) for engine in engines]))


if __name__ == "__main__":
    raise SystemExit(main())
