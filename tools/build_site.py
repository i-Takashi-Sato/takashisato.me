#!/usr/bin/env python3
"""Build The Proper Ending Index from the canonical authoring source."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.archive.feeds import atom_feed, research_index, sitemap
from src.archive.citations import citation_export
from src.archive.publications import catalogue, publications_page
from src.archive.model import PAPERS, SITE, VERSION
from src.archive.pages import (
    about_page,
    home_page,
    legacy_notice,
    paper_page,
    papers_index_page,
    utility_page,
)
from build_assets import build_assets
from generate_og import main as generate_og

def write(path: str, content: str) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

def main() -> None:
    generate_og()
    build_assets()
    write("index.html", home_page())
    write("papers/index.html", papers_index_page())
    for paper in PAPERS:
        write(f"papers/{paper['slug']}.html", paper_page(paper))
        for kind in ("bib", "ris", "json"):
            write(f"citations/v{VERSION}/{paper['slug']}.{kind}", citation_export(paper, kind))
    write("about.html", about_page())
    write("publications/index.html", publications_page())
    write("publications.json", json.dumps(catalogue(), ensure_ascii=False, indent=2) + "\n")

    write(
        "privacy.html",
        utility_page(
            slug="privacy.html",
            title="Privacy",
            description="Privacy information for the Takashi Sato archive.",
            content=dedent(
                """
                <section><h2 class="sr-only">Overview</h2><p class="lead">This is a static research archive. It provides no user accounts, advertising, profiling, or first-party cookies.</p></section>
                <section><h2>Measurement</h2><p>A small local adapter emits aggregate page and link events inside the browser. It does not transmit data by itself. If a compatible external analytics property is configured, it is intended for aggregate archive measurement rather than identifying visitors or building advertising profiles.</p></section>
                <section><h2>Hosting logs</h2><p>The hosting and network providers may process standard operational logs such as IP address, user agent, requested path, and timestamp for delivery, abuse prevention, and security.</p></section>
                <section><h2>External records</h2><p>Links to SSRN, DOI, ORCID, and Google Scholar lead to services governed by their own privacy policies.</p></section>
                <section><h2>Contact</h2><p>Privacy questions may be sent to <a href="mailto:i@takashisato.me">i@takashisato.me</a>.</p><p>Last updated: 23 August 2026.</p></section>
                """
            ).strip(),
        ),
    )
    write(
        "security.html",
        utility_page(
            slug="security.html",
            title="Security",
            description="Security contact and disclosure information for the Takashi Sato archive.",
            content=dedent(
                """
                <section><h2 class="sr-only">Overview</h2><p class="lead">If you believe you have found a security issue affecting this archive, please report it privately.</p><div class="hero-actions"><a class="button primary" href="mailto:i@takashisato.me">i@takashisato.me</a><a class="button" href="/.well-known/security.txt">security.txt</a></div></section>
                <section><h2>Scope</h2><p>The site is a static GitHub Pages archive with no login, application database, server-side form, or payment surface. Reports should include the affected URL, reproducible steps, impact, and any safe proof of concept.</p></section>
                """
            ).strip(),
        ),
    )
    write(
        "colophon.html",
        utility_page(
            slug="colophon.html",
            title="Colophon",
            description="Design, technology, and preservation notes for the Takashi Sato archive.",
            content=dedent(
                """
                <section><h2 class="sr-only">Overview</h2><p class="lead">The archive is designed for legibility, evidence traceability, and long-term survival—not for product conversion or decorative spectacle.</p></section>
                <section><h2>Architecture</h2><p>Every public page is pre-rendered static HTML from a small source model: canonical research metadata, document chrome, page renderers, source styles, and progressive-enhancement modules. Build output remains one shared stylesheet and one script; the stylesheet is preloaded and applied without an inline style block. There is no framework runtime, remote font request, client-side router, account system, or third-party UI package.</p></section>
                <section><h2>Typography &amp; material</h2><p>Primary interface and reading typography uses self-hosted Inter Variable with system fallbacks. The author chamber may use editorial serif typography, the approved paper material and supplied signature. The research pages use a light reading field, measured typographic hierarchy and research-linked geometry. Functional diagrams remain semantic HTML and CSS so their content is selectable, responsive, and printable.</p></section>
                <section><h2>Interaction</h2><p>The archive preserves native pointer behavior. Section orientation and paper-specific state motion enhance the pre-rendered research record without replacing navigation or citations. Touch, keyboard, no-JavaScript, and reduced-motion users retain the scholarly record; the optional conceptual probe is not an operational decision engine.</p></section>
                <section><h2>Accessibility</h2><p>Landmarks, heading order, skip links, keyboard-visible focus, 44-pixel navigation targets, reduced-motion behavior, high-contrast text, and print styles are part of the base system.</p></section>
                <section><h2>Preservation</h2><p>SSRN remains the primary external research record. Versioned local PDFs are preserved with file size and SHA-256 recorded on each paper page and in <a href="/research-index.json">research-index.json</a>.</p></section>
                <section><h2>Use of AI</h2><p>Generative AI tools were used in the development and revision of the current research collection, including drafting, critical review, and assistance with code and computational checks. AI-assisted review and verification do not establish independent peer review or independent third-party reproduction. Responsibility for the published work rests with the named author.</p></section>
                <section><h2>Build</h2><p>The site is generated by a deterministic Python build with pinned image and font tools and checked by a repository validator in continuous integration. The current scholarly record is version 6.3, revised 28 November 2026. Earlier PDFs and citations remain preserved. The visual identity was revised on 23–24 November 2026. On 24 November 2026 the website clarified computational provenance and recorded a subsequent author-side re-execution of the recovered v5.9 finite-state checker; the preserved manuscripts and their reported results were not changed.</p></section>
                """
            ).strip(),
        ),
    )
    write(
        "404.html",
        utility_page(
            slug="404.html",
            title="Record not found",
            description="The requested record is not part of the Takashi Sato archive.",
            robots="noindex,follow",
            content='<section><h2 class="sr-only">Overview</h2><p class="lead">This path does not resolve to a current archive record.</p><div class="hero-actions"><a class="button primary" href="/">Open the index</a><a class="button" href="/papers/">Browse papers</a></div></section>',
        ),
    )

    write("demo/index.html", legacy_notice(path="/demo/"))
    write("demo/altrion-part1.html", legacy_notice(path="/demo/altrion-part1.html", part=1))
    write("demo/altrion-part2.html", legacy_notice(path="/demo/altrion-part2.html", part=2))

    write("research-index.json", json.dumps(research_index(), ensure_ascii=False, indent=2) + "\n")
    write("sitemap.xml", sitemap())
    write("feed.xml", atom_feed())
    write(
        "robots.txt",
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n# Archive orientation: {SITE}/llms.txt\n",
    )
    write(
        "llms.txt",
        dedent(
            f"""
            # Takashi Sato

            > Independent research and writing by Takashi Sato. The current published research collection is The Proper Ending Index, on workflow-centric AI governance, governing-capacity loss, Proper Ending, and Authority Return.

            Canonical site: {SITE}/
            Author: Takashi Sato (佐藤貴士), Independent Researcher, Sapporo, Japan
            ORCID: https://orcid.org/0009-0003-1584-6965
            SSRN author record: https://papers.ssrn.com/Sol3/Cf_Dev/AbsByAuth.cfm?per_id=9540672
            Publication catalogue: {SITE}/publications/
            Machine-readable catalogue: {SITE}/publications.json
            Machine-readable index (AI governance trilogy): {SITE}/research-index.json
            Current paper version: 6.3 (28 November 2026)

            ## Papers

            - Part I — Workflow-Centric AI Governance: A Typed Gate Contract for Accountable Human–AI Decisions
              {SITE}/papers/part1.html
              DOI: 10.2139/ssrn.5911063
            - Part II — Procedural Continuity and Governing-Capacity Loss in AI-Assisted Institutions: A Descriptive Profile Model and a Rejection-Oriented Research Program
              {SITE}/papers/part2.html
              DOI: 10.2139/ssrn.5913703
            - Part III — From Governance Drift to Accountable Exit: Proper Ending and Authority Return in AI-Assisted Institutions
              {SITE}/papers/part3.html
              DOI: 10.2139/ssrn.6066430

            ## Research provenance

            - Part I: Finite-stage conformance using two same-author encodings and an integrated model with 134,672 reachable states. Every state has a path to a recorded outcome; independent third-party reproduction is not established.
            - Part II: Descriptive profile and separate causal specification; 81 three-valued profiles; empirical validation is not established.
            - Part III: Historical safety model (8,564 states, 36,096 transitions), reachability defect (1,152 states), and revised bounded PE-R1 (98,948 states). Historical synthetic generator is not included; no field validation.
            - Current source and reproduction archive: {SITE}/reproduction/v6.3/trilogy_v6.3_publication_6953eeb9.zip
             - Historical checker subset (not the full reproducibility package): {SITE}/reproduction/v5.9/part3-historical-checker.zip
            - Subsequent author-side re-execution record: {SITE}/reproduction/v5.9/part3-reexecution-2026-11-24.json

            ## Interpretation boundary

            - These are working papers, not legal advice, compliance certification, or an operational decision service.
            - Exhaustive finite checks are exhaustive only over each declared abstraction.
            - Synthetic results are implementation and stress-test results, not field sensitivity, specificity, or effectiveness.
            - The shared official-record corpus supports traceability, not frequency, prediction, causal sufficiency, or independent validation.
            - Earlier ALTRION visualizers are superseded and do not represent v6.3.
            """
        ).strip()
        + "\n",
    )
    write(
        "humans.txt",
        dedent(
            """
            /* AUTHOR */
            Takashi Sato / 佐藤貴士
            Independent Researcher
            Sapporo, Hokkaido, Japan
            ORCID: 0009-0003-1584-6965

            /* SITE */
            Takashi Sato
            Current research collection: The Proper Ending Index
            Static HTML, CSS, and progressive JavaScript
            Self-hosted typography and a four-character author-name subset; no framework runtime
            Current research version: 6.3
            Last update: 2026-11-28

            /* ORIENTATION */
            https://takashisato.me/llms.txt
            https://takashisato.me/research-index.json
            """
        ).strip()
        + "\n",
    )
    write(
        "site.webmanifest",
        json.dumps(
            {
                "name": "Takashi Sato",
                "short_name": "Takashi Sato",
                "description": "Independent research and writing by Takashi Sato.",
                "id": "/",
                "start_url": "/",
                "scope": "/",
                "display": "standalone",
                "lang": "en",
                "background_color": "#F8F8F7",
                "theme_color": "#F8F8F7",
                "icons": [
                    {"src": "/android-chrome-192x192.png", "sizes": "192x192", "type": "image/png"},
                    {"src": "/android-chrome-512x512.png", "sizes": "512x512", "type": "image/png"},
                    {"src": "/maskable-512x512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
                ],
            },
            indent=2,
        )
        + "\n",
    )
    write(
        ".well-known/security.txt",
        "Contact: mailto:i@takashisato.me\nExpires: 2027-08-23T00:00:00.000Z\nPreferred-Languages: en, ja\nCanonical: https://takashisato.me/.well-known/security.txt\nPolicy: https://takashisato.me/security.html\n",
    )

if __name__ == "__main__":
    main()
