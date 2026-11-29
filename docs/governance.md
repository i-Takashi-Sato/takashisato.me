# Repository Governance

## May change

Research revisions, new papers, verified identifiers, accessibility fixes, performance
work, and interactions that directly express the research model may change the archive.

## Must not return

Retired stage notation (`序 / 破 / 急`), liquid/membrane experiments, generic WebGL,
commercial service routes, mutable PDF aliases, keyword-stacked Japanese presentation
copy, or an ungrounded Part III visualizer.

## Release gate

Visual changes require Archive QA, Web Quality Gate, and Visual Smoke. Generated output
must be deterministic. A passing structural test is not evidence of visual quality; the
screenshot artifact is part of release review.

A build commit produced by GitHub Actions may synchronize generated assets, but it does
not substitute for release checks. After any bot-authored synchronization commit, a
user-authored repository commit must retrigger the three release gates so that the final
head being merged is the head that was actually tested.

Scope-aware release checks preserve the three workflow results for each release.
Archive QA, HTML validation, axe and baseline visual smoke are unconditional.
Only additional browser resilience, cross-engine coverage and Lighthouse may be
omitted for a conservatively classified editorial delta. Unknown scope, structural
or runtime changes, manual runs and the weekly audit use the full suite. See
[release operations](release-operations.md). Never merge on a failed or unfinished
required check; never claim publication before live release verification.

## Proper Ending for the site itself

The archive is not improved by perpetual redesign. Once a release passes its research,
visual, accessibility, performance, and search contracts, it should be allowed to remain
still until new evidence or a new research mechanism justifies change.

The author record limits public personal information to name, city, approved correspondence address and the supplied visual signature. Research identity and identifiers remain independently verifiable. Do not add detailed biography, employment history, or personal photographs without explicit authorization.

Interaction policy (2026-11-24): decorative material is confined to the author chamber (paper and supplied signature) and the research plates (a subdued derivative of the supplied black-metal image). Body copy, navigation, citation blocks and footer remain untextured. Both texture assets are local metadata-free WebP derivatives; all essential information is plain HTML. The supplied grain texture remains unused because it competes with the research lines. Preserve stable target geometry and sibling legibility on hover. Use native CSS feedback, input modality and reduced-motion safeguards; cross-document transitions remain progressive enhancement. Do not introduce pointer tracking or new third-party runtimes for decorative interaction.

Interaction refinement (2026-11-29): **Stillness by default.** Conceptual instrument geometry is invariant under hover and keyboard focus, including scale, translation, transform and position of the plate and its constituent lines. Acknowledge navigation through link background, underline and focus treatment; never imply a research-state change merely because a pointer enters or leaves a link. The tested link target remains stationary. F's reversible authority-return gesture was rejected because returning to the central position misrepresents the intended meaning. Existing Part III paper-page scroll/ending contraction and opacity (including is-ending and closure-scale) are outside this release scope; record their semantic consistency as a future review item, not an automatic redesign task.

The Index and Papers share the same generated instrument links. Each conceptual plate remains distinct, navigable and non-empirical; its visual identity carries into the corresponding paper. The home plate replaces the duplicate standalone question links, rather than adding a second navigation system. The short opening synopsis retains the research boundary and no manuscript content changes.

Social images carry the same three conceptual motifs as the live research instruments, use the local material derivatives, and retain the complete titles. The Author card uses black paper and the public name and city, without redistributing the signature. The browser and OS icons restore the author's earlier personal T mark; the open-boundary mark remains the research archive identity. Generated images are verified on the actual release head.

Mobile reading cadence: the full archive wordmark remains visible where it fits; the smallest screens retain the mark and accessible name. Compact the interval between the paper entrance and reading navigation, keep 44px minimum reading-navigation targets, and scale the catalogue's closure rings to the available plate size. These are presentation adjustments, not changes to analytical models.

Optical identity: the archive's open-boundary mark and the author's supplied personal T mark have distinct roles. The original favicon source is recovered byte-for-byte from GitHub history (f3cb3a986fdb4ed4d95ca1f748fd841cf962e32f, android-chrome-512x512.png); only tone, framing and optical raster weight are adapted. The SVG favicon is a self-contained raster wrapper, theme-aware; the maskable icon fits its circular safe zone. Social cards prioritize legible titles, thicker conceptual traces, the archive name and canonical domain. Full scholarly titles and metadata remain intact; the signature stays on the Author page.

The concept register is an editorial navigation layer derived from published archive explanations. It must link each term to its source, assessment, limits and versioned citation without introducing new research claims. Citation copy is a progressive enhancement; the visible citation and file exports remain authoritative and accessible without JavaScript.

The concept register uses the archive's existing record-row grammar, separating headings, explanatory text, and four named source links. Every link has a concept-specific accessible name; the seven stable anchors and no-JavaScript 44px target contract are tested at narrow and desktop widths. It remains an editorial index, not a new research model.

The author-wide home and publication catalogue use a separate discipline-neutral social card (`assets/og/archive.jpg`): the public name, research and writing descriptor, city, domain and approved personal T mark. The trilogy's original social cards and the author record card are preserved. No signature or additional biography is distributed.

Japanese editorial policy (2026-11-26): present the research question directly; omit recoverable first-person subjects and avoid calqued syntax. Retain explicit responsible actors, authority boundaries, causal-identification conditions and evidential limits where they are necessary. Preserve English terms, official manuscript titles and links. Japanese prose remains an explanatory guide, not a new translation or revision of the papers.

Public social identities (2026-11-26): X @takashisato_me and Instagram @takashisato.me were explicitly approved for publication. Keep social profiles distinct from scholarly identifiers; use the canonical model for visible links and author identity metadata. Do not add other accounts, embedded feeds, tracking scripts or private biographical details without approval.

Japanese typography refinement (2026-11-29): vertical Japanese identifies authorship and indexes; horizontal text carries questions, argument, numerical evidence, English terms and links. Author uses the C2 bilingual lockup in normal screen display, with intrinsic flex wrapping under text enlargement and optional container-relative horizontal composition. Papers uses C editorial index columns, with start-aligned prose on narrow screens. English pages, printed and forced-color reading layouts, manuscripts, identifiers, supplied signature and T mark remain unchanged. The retired stage notation is not restored. No release is authorized until the exact head passes the existing gates and new identity visibility/writing-mode checks.

Cross-engine identity acceptance: under enlarged text, both names must remain visible, unclipped, nonoverlapping and within the viewport, including with container queries disabled. The writing direction is not mandatory under enlarged text. Preserve the default vertical Japanese composition at 320px. Part II's phrase-level line break is attached to the heading, not its position in the list.

Japanese index font (2026-11-29): five vertical index labels use the supplied, content-addressed Noto Sans CJK JP Medium subset, with the SIL OFL copyright notice, papers-only preload, exact repertoire, vertical OpenType tables and glyph-spacing checks. The full body Japanese remains system-serif horizontal text. Preserve the existing archive and reading gates.
