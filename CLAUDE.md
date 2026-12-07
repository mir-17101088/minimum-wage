# RMG minimum wage page: working folder

The Daily Star visual story on the RMG minimum wage (Tk 12,500 -> Tk 17,000, Nov 2026): reporter Zyma Islam's main story with two embedded games. Game 1, "A month on Tk 17,000", follows the worker Zorina. Game 2, "The factory owner's calculations", follows the owner Kabir. Owner/builder: Mir Rownak. Data notes: Jahin. Use they/them for Zyma, Jahin, Tarek and Abir.

## Archive (read-only)
`C:\Users\Asus\Desktop\Minimum Wage` is history: sources (docx/pdf), analysis, the 3D work, reviews, Gemini rounds R1-R14. Never modify it. Read a file there only to answer a specific question.

## Decisions (Mir, session 12, 6 Dec 2026)
- The three.js 3D games are dropped. Both games will be rebuilt as full-viewport SVG sketch games (FT / New York Times style sketching, Gemini draws; smooth animated change on every option). Design is brainstormed with Mir first.
- No sound and no vibration anywhere. No heavy engine: SVG only.
- Sketch style (Mir): rough, not perfect, like the CHT story's hero: thin hand-drawn lines, grey mist and soft gradients, lots of white space, one warm glow. Concept boards: lab/brainstorm/ (concepts-v2.html is the CHT-style one).
- Both games are now the sketch games (Tasks 6-8, session 14); the 2D HTML/SVG version (site/js/fallback/) was deleted in Task 8. Readers without JS get a static picture of each game's first slice plus the text summary. The game caveats and sources live in the article's methodology ("How we did this").
- Inside the games the Daily Star skill's rules and the page-weight budget do NOT apply (be bold in design and text). Mir rewrites the game text by hand. No sources are shown in the games. Numbers in the games still come only from data/verified-numbers.json: never invent a figure.
- The whole game redesign must fit within 50% of one weekly limit.

## Article rules (house kit)
Reporter text verbatim; every number by id from data/verified-numbers.json; write "Tk" and "~" on estimates; one accent, gold #d9a21b; no kickers, stub lines, left-border stripes or giant number boxes; full-viewport hero with headline and dek only; no byline anywhere except the footer credits; JSON-LD author unchanged.

## Folder map
- site/ the page: index.html (generated), css/, js/ (boot.js, core/ rules, view/, sketch/ scenes and player, fx/odometer.js, dist/ built), img/, fonts/, tools/ (gen.py, bundle.mjs, checks, tests/), source/ (story.md, credits.md)
- data/verified-numbers.json the single source of numbers (v2.1)
- copy/ copy.json + COPY.md (reader strings; gen.py builds js/view/copy.js and index.html from them)
- sources/ text extracts: main story draft, comments-anchors, worker and owner storylines
- reference/ oracle fixtures (game1_oracle.json, game1_steps.json, game_paths.csv, game2_oracle.json, owner_paths.csv), BRIEF.md, ANTIGRAVITY-COORDINATION.md
- lab/ Gemini's sketch lab (lab/rN/); node_modules/ esbuild 0.28.2 only; STATE.md current state

## Commands (cwd = this folder)
- Build: `python site/tools/gen.py` then `node site/tools/bundle.mjs` (also builds the one shipped CSS file, css/page.min.css: rerun after any CSS edit) and `node site/tools/api_scan.mjs`. Run gates one at a time (parallel runs flake on local servers).
- Gate: `python site/tools/check.py` and `python site/tools/check_paragraphs.py`
- Tests: `node site/tools/tests/game1_oracle.mjs`, `node site/tools/tests/game2_oracle.mjs`, `node site/tools/tests/sketch_states.mjs`, `python site/tools/tests/sketch_flow.py`, `sketch_player.py`, `g1_math.py`, `g2_math.py`, `python site/tools/tests/charts_qa.py`, `python site/tools/tests/check_charts_imports.py`, `python site/tools/tests/smoke.py`, `python site/tools/tests/perf_sketch.py`
- Kit lint: `python "C:\Users\Asus\Desktop\Daily Star Story System\tools\story\lint.py" site --all`
- Serve: preview server "site" in .claude/launch.json (port 5181), or `python -m http.server` inside site/ (ES modules fail on file://)

## Old phones
Build target Chrome 87; test down to 320px; screenshots with Python Playwright, channel="chrome" (mobile emulation). No real-phone testing.

## Working conventions
- The orchestrator plans and reviews; heavy work runs in subagents that write to disk and return compact summaries. At most one Sonnet-high agent at a time; checks at medium.
- Show Mir every design preview in the Browser pane before writing game code, so Mir can object first. Use they/them for Mir too unless Mir says otherwise.
- Never deploy, publish or push without Mir's word.
- Usage: wrap up at 90% of the 5-hour window. Mir resets the weekly limit at 98%.

## Gemini (Antigravity)
See reference/ANTIGRAVITY-COORDINATION.md. Gemini writes only in lab/rN/. Rounds continue the archive's numbering (R15 = the sketch style frames; the archive's 3D R15 prompt was never sent). Antigravity has no project for this folder: use project "Minimum Wage" with absolute paths to this folder (conversation "RMG Minimum Wage Round R15"). The project picker's list shifts as it opens: click it once, wait, screenshot, then pick (a blind second click once opened another project's conversation). Paste protocol: re-request clipboardWrite, write_clipboard, click the box, Ctrl+A, Delete, ONE Ctrl+V, zoom to check the text, then Return. Ctrl+D cancels a reply.
