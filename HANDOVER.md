# Handover: session 16 → next (7 Dec 2026)

## Done (session 16)
Mir's feedback round, all gates green (check 0 errors, check_paragraphs, smoke 30/30, charts_qa, g2_flow 33/33, game2_oracle, sketch tests, kit lint 0 errors). Details in STATE.md "Session 16".
- Chart 12 as rising text boxes over a full-screen pinned chart; sources note removed.
- Georgia site-wide (override in css/story.css); bigger section breaks; spacing fixes on charts 3 and 4.
- New hero: "Banknote thread" (lab/hero-v2/b.html → site/tools/make_hero_art.py).
- Game 2 rebuilt with a per-shirt money panel and clear endings; one tap commits; verdict panel fixed.
- Removed "Her month", footer bylines and "Prices and sources".
- Git: repo initialised in this folder (lab/, docs/, node_modules ignored) and pushed to https://github.com/mir-17101088/minimum-wage (main). Vercel: root directory `site`, preset Other, no build.

## Open
- Game 2 text is the agent's draft: Mir rewrites it (copy/copy.json g2.* keys, then gen.py).
- Game 2: on screens under 640px tall the cards' "why" line and who-decides badge are hidden; the gate drawings only loosely match the endings.
- Publish blockers: survey details; live URL, datePublished, publisher logo (game.config.json); example.invalid URL.
- CLAUDE.md still describes the old rules (footer credits, Newsreader/Plex, no profit/loss in Game 2, "Prices and sources"): update it if Mir agrees.
- Lighthouse not re-run after this round (fonts and hero changed): do paired runs.
- g1_math.py takes over 10 minutes; run it in the background.
