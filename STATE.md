# State (6 Dec 2026, session 12)

## Done today
- Isolated the page from the archive "Minimum Wage" into this folder: site/, data/, copy/, sources/, reference/, lab/, esbuild 0.28.2 only. The archive was not touched.
- Removed the three.js path: js/stage/ (3D), js/dist (rebuilt), boot.js no longer loads a stage, tiers, governor or WebGL detection; both games always mount the 2D picture.
- Removed sound and vibration: js/fx/sound.js, haptics.js, their calls in boot.js and game-view.js, the Sound/Vibration pills (markup, CSS, copy keys ui.sound/ui.haptics left out of the registry).
- Removed the Game 2 lead-in's 3D stage (empty .g2-pin box, its CSS and boot.js logic); the three beat cards stay as plain prose.
- Re-pointed all paths (data/, copy/, sources/, reference/, esbuild in node_modules). Dropped the old per-game QA scripts (3D-specific) and budget scripts; added tools/tests/smoke.py.

## Results
All pass: gen, bundle (boot.js ~78 KB raw, 26 KB gzip, one file), api_scan, check, check_paragraphs, game1 oracle 255/255, game2 oracle 41/41, charts_qa, check_charts_imports, smoke 20/20 (320x568 touch and 1440x900: no console errors, no failed requests, both games played to an ending, no WebGL/audio/vibrate), kit lint 0 errors.

## The page now
The article is unchanged. Both games run as the 2D HTML/SVG version for every reader.

## Design (brainstorm, in progress)
- Concept board: lab/brainstorm/concepts-v2.html (A one room, B walk the month, C her khata), drawn after Mir's CHT-hero reference (rough thin lines, grey mist, white space, one warm glow).
- **Mir picked B, "Walk the month"** (6 Dec 2026, ~21:05 BST): Zorina walks one long hand-drawn Tongi street from the factory gate home, stopping at each stall; the street slides past with a slower far layer for depth.
- Proposed by Claude, awaiting Mir's OK: today's 8 stops map 1:1 to the 8 places (money rules unchanged); tap to choose, the walking plays by itself (no scroll-jacking); notes leave her hand at each stall and purchases go into her bag; a big bold counter; dusk to night, stall lamps as the warm glows; the finale stops at home and shows the month's result in her room (fixes B's weakness); Game 2 = Kabir's evening walk through his own factory (payroll office, the buyer's call, the sewing floor), lines humming or going dark.

- **Mir approved all of the above ("Yes, go ahead", 6 Dec ~21:05 BST)**, including Kabir's walk for Game 2.
- **R15 sent to Gemini ~21:09 BST** (brief: lab/r15/BRIEF.md; style reference lab/r15/ref/cht-hero.svg = the CHT story hero). Antigravity project "Minimum Wage" (the new folder is not an Antigravity project; the prompt uses absolute paths), conversation "RMG Minimum Wage Round R15". Expected output in lab/r15/: frames/f1-gate.svg, f2-stall.svg, f3-home.svg, f4-floor.svg, index.html (frames full-viewport with the bold game UI), motion.html (walk prototype), NOTES.md.

## Session 13 (6 Dec)
- R15 reviewed: passes art rules. Mir's notes: premium options for Gemini's 3 questions; the sun moves through the day (day = month); faces allowed; style = blend (Leonardo ink/sepia/sfumato for people and street, Van Gogh moving strokes for sky and sun); art must breathe; minimal words, caveats/sources only in the article methodology.
- Design doc: docs/2026-12-06-sketch-games-design.md (builder check done). Awaiting Mir's approval, then writing-plans; then R16 brief to Gemini.

## Budget for the redesign (Mir: at most 50% of one weekly limit)
Plan ~20-25%: style frames ~1-2% (Gemini draws; Claude only orchestrates) → storyboard of every stop ~2% → build (shared sketch player + Game 1, then Game 2; one Sonnet-high agent at a time) ~8-10% → Mir's review rounds, one medium check and fixes ~6-8%. Spent so far: isolation ~1% (0.16M agent tokens), brainstorm ~2% (orchestrator only).

## Next (live; source of truth for progress: docs/plans/sdd/progress.md)
- Plan: docs/plans/2026-12-06-sketch-games-plan.md (9 tasks, subagent-driven; Mir chose it 6 Dec). Spec: docs/2026-12-06-sketch-games-design.md (approved).
- Done: T1 art contract, T4 scene states, T5 tap-to-commit. R16 approved (green Tk 1,000-style notes, no sun button). T3 player running. R17 (all 12 slices) sent to Gemini 7 Dec ~00:10 → lab/r17/; then validate + show Mir lab/r17/storyboard.html; then copy slices to site/art and T6-T9.

## Session 13 close (7 Dec, 02:50)
T1-T5 done; T6 fix round 1 done, gates green, re-review pending. Session 14 is scheduled for 04:30 (task rmg-session-14). Start from NEXT-SESSION-PROMPT.md and HANDOVER.md.


## Session 14 (7 Dec 2026, 04:30-~07:15, unattended)
T6, T7 and T8 are complete and reviewed. T9a and T9b-1 are complete and reviewed. T9b-2 and the final review are left for session 15 (not scheduled: start it by hand from NEXT-SESSION-PROMPT.md). Mir's morning file: docs/review/session-14/REVIEW.md. Start session 15 from NEXT-SESSION-PROMPT.md and HANDOVER.md.

## Session 15 (7 Dec 2026)
T9b-2 (light dusk hero from the R17 gate slice, sky carry-over, paper harmony, methodology minors), the final Opus review and its fix wave are complete and reviewed. Lighthouse mobile: perf 99, a11y/bp/seo 100. All gates green. Blocks publication: Jahin's source notes and the live URL/date/publisher logo (I1). Mir's notes: docs/review/session-15/REVIEW.md. The CSS now ships as one built file: run bundle.mjs after any CSS edit.

## Session 16 (7 Dec 2026)
Mir's feedback round; all done, all gates green, pushed to GitHub (private repo mir-17101088/minimum-wage, branch main; Vercel root dir = site, no build). Nothing deployed.
- Living-wage ladder (chart 12): the chart pins full-screen; each paragraph is a text box that rises from the bottom, leaves off the top, and lights its step on entry (phones: over the chart; 960px up: left column). Sources note under the chart removed. steps.js wide trigger now 80% down. charts_qa updated for the full-screen layout.
- Georgia everywhere: a :root override at the top of css/story.css (kit tokens.css stays byte-identical); the web-font preloads are removed. Android has no Georgia (falls back to the phone's serif).
- Section break raised to 5 / 6.5 / 8rem; more room around charts 3 and 4; chart 4 has a wider label column and a rule between lanes.
- Hero: concept B "Banknote thread" (indigo guilloché in threads, gold medallion, white logo, no figures), built by make_hero_art.py into hero_art.html; static under reduced motion/Save-Data/no-JS. Concepts in lab/hero-v2/.
- Game 2 rebuilt ("one shirt, three hands", plan lab/g2-v2/PLAN.md): per-shirt money panel (buyer pays / materials ~$2.82 / wages / Kabir keeps), the raise, then the buyer ($3.60 illustrative / $3.50 / $3.47), then Kabir's wage (Tk 12,500 / 17,000 / 25,166): 9 outcomes, 7 endings with "Who paid?". Mir overrode the no-profit/loss rule; margin framed as the 7.34% (margin_2024) with the 2-3% (margin_ceo) line; wage share at BGMEA's 12%. One tap commits (no "Go with this"). Verdict panel hugs its content on desktop. Oracle/tests rewritten (game2_oracle, g2_flow, g2_math, owner_paths.py).
- Removed: the closing "Her month" snapshot, all footer bylines (JSON-LD author kept), the "Prices and sources" table (and the method/game lines pointing to it).
- Publish blockers left (check.py, 5): survey details slot; site.url, datePublished, publisherLogoUrl in game.config.json; the example.invalid dev URL.
