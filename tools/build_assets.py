#!/usr/bin/env python3
"""Compile readable source assets into the deterministic runtime contract."""

from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.archive.runtime_assets import FONT_NAMES, MATERIAL_NAMES, asset_path, publish_assets
from build_name_font import build_name_font

STYLE_SOURCES = (
    ROOT / "src/styles/base.css",
    ROOT / "src/styles/instruments.css",
    ROOT / "src/styles/performance.css",
    ROOT / "src/styles/identity-2026.css",
    ROOT / "src/styles/research-motion-2026.css",
    ROOT / "src/styles/editorial-identity.css",
)

SCRIPT_SOURCES = (
    ROOT / "src/scripts/core.js",
    ROOT / "src/scripts/gate.js",
    ROOT / "src/scripts/analytics.js",
)


def join_sources(paths: tuple[Path, ...]) -> str:
    """Join source modules in declared cascade order without hiding boundaries."""
    return "\n\n".join(path.read_text(encoding="utf-8").rstrip() for path in paths) + "\n"


def minify_css(css: str) -> str:
    """Compact generated CSS deterministically while keeping source files readable."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,])\s*", r"\1", css)
    css = css.replace(";} ", "} ").replace(";}", "}")
    return css.strip() + "\n"


def _backtick_parity(line: str) -> int:
    """Return whether a line contains an odd number of unescaped template delimiters."""
    count = 0
    escaped = False
    for character in line:
        if escaped:
            escaped = False
            continue
        if character == "\\":
            escaped = True
            continue
        if character == "`":
            count += 1
    return count % 2


def compact_js(js: str) -> str:
    """Remove source-only space while preserving multiline template literal content."""
    output: list[str] = []
    in_block_comment = False
    in_template = False

    for line in js.splitlines():
        stripped = line.strip()

        if not in_template:
            if in_block_comment:
                if "*/" in stripped:
                    in_block_comment = False
                continue
            if stripped.startswith("/*"):
                if "*/" not in stripped:
                    in_block_comment = True
                continue
            if not stripped or stripped.startswith("//"):
                continue
            rendered = line.lstrip().rstrip()
        else:
            rendered = line.rstrip()

        output.append(rendered)
        if _backtick_parity(line):
            in_template = not in_template

    return "\n".join(output).rstrip() + "\n"


def validate_source_inventory(paths: tuple[Path, ...], directory: Path, suffix: str) -> None:
    """Keep the active source directory identical to the declared build inventory."""
    declared = set(paths)
    present = set(directory.glob(f"*{suffix}"))
    if len(declared) != len(paths) or declared != present:
        missing = sorted(str(path.relative_to(ROOT)) for path in declared - present)
        unused = sorted(str(path.relative_to(ROOT)) for path in present - declared)
        raise ValueError(f"Source inventory mismatch: missing={missing}, unused={unused}, duplicate={len(declared) != len(paths)}")


def editorial_font_payloads() -> dict[str, bytes]:
    """Retain the source fonts and subset Newsreader to its declared web repertoire."""
    from io import BytesIO
    from fontTools import subset
    from fontTools.ttLib import TTFont

    payloads = {name: (ROOT / (asset_path(name) if name == "fonts/JaIndexSans-Medium.woff2" else "assets/" + name)).read_bytes() for name in FONT_NAMES}
    # The supplied Japanese index subset is already content-addressed. Never create a mutable alias.
    name = "fonts/Newsreader-Variable.woff2"
    source = TTFont(BytesIO(payloads[name]), recalcTimestamp=False)
    css = (ROOT / "src/styles/base.css").read_text(encoding="utf-8")
    face = re.search(r'@font-face\s*\{[^{}]*font-family:\s*"Newsreader Variable"[^{}]*\}', css)
    if not face:
        raise ValueError("Newsreader face missing")
    ranges = re.search(r"unicode-range:\s*([^;]+);", face.group()).group(1)
    codepoints = set()
    for value in ranges.split(","):
        parts = value.strip().removeprefix("U+").split("-")
        lo, hi = int(parts[0], 16), int(parts[-1], 16)
        codepoints.update(range(lo, hi + 1))
    expected = codepoints.intersection(source.getBestCmap())
    # The approved editorial role uses reading-size letterforms at all scales.
    # Keep the weight axis variable, but avoid downloading unused optical masters.
    from fontTools.varLib.instancer import instantiateVariableFont
    original_axes = {axis.axisTag: axis for axis in source["fvar"].axes}
    if "opsz" in original_axes:
        optical = original_axes["opsz"]
        reading_size = min(optical.maxValue, max(optical.minValue, 20))
        source = instantiateVariableFont(source, {"opsz": reading_size}, inplace=True)
    axes = [(axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) for axis in source["fvar"].axes]
    options = subset.Options()
    options.recalc_timestamp = False
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_legacy = True
    options.name_languages = ["*"]
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=expected)
    subsetter.subset(source)
    source.flavor = "woff2"
    output = BytesIO()
    source.save(output)
    data = output.getvalue()
    rebuilt = TTFont(BytesIO(data), recalcTimestamp=False)
    if not expected.issubset(rebuilt.getBestCmap()):
        raise ValueError("Newsreader subset lost supported characters")
    if axes != [(axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) for axis in rebuilt["fvar"].axes]:
        raise ValueError("Newsreader subset changed variation axes")
    if len(data) >= len(payloads[name]):
        raise ValueError("Newsreader subset did not reduce transfer size")
    payloads[name] = data
    return payloads


def responsive_material_payloads() -> dict[str, bytes]:
    """Derive the small plate texture without modifying the full-size source."""
    from io import BytesIO
    from PIL import Image

    with Image.open(ROOT / asset_path("research-metal.webp")) as original:
        small = original.convert("RGB").resize((1400, 821), Image.Resampling.LANCZOS)
    output = BytesIO()
    small.save(output, format="WEBP", quality=56, method=6)
    data = output.getvalue()
    if len(data) > 25_000:
        raise ValueError("Responsive research texture exceeds 25 KB")
    return {"research-metal-small.webp": data}


def build_assets() -> None:
    build_name_font()
    validate_source_inventory(STYLE_SOURCES, ROOT / "src/styles", ".css")
    validate_source_inventory(SCRIPT_SOURCES, ROOT / "src/scripts", ".js")
    # Frozen original font sources are not overwritten. Current references
    # always use exact content-addressed paths, never mutable aliases.
    publish_assets({**editorial_font_payloads(), **responsive_material_payloads()})
    css = minify_css(join_sources(STYLE_SOURCES))
    for name in FONT_NAMES + MATERIAL_NAMES:
        css = css.replace("/assets/" + name, asset_path(name).removeprefix("assets/"))
    publish_assets({
        "site.css": css.encode("utf-8"),
        "site.js": compact_js(join_sources(SCRIPT_SOURCES)).encode("utf-8"),
    })


if __name__ == "__main__":
    build_assets()
