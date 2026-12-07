# Kickoff prompt (after session 15)

The site is built and reviewed. The next session starts from Mir's answers, not from a task list.

Read CLAUDE.md, STATE.md, HANDOVER.md and docs/review/session-15/REVIEW.md ("Needs you"). Apply what Mir or Jahin have decided:
- Jahin's source notes into the "Prices and sources" rows and the survey details (never invent them);
- the live URL, datePublished and publisher logo in game.config.json, then regenerate;
- budget.json if Mir approves budget.proposed.json;
- any hero, share card or copy changes Mir asks for.
Then run every gate in CLAUDE.md one at a time (parallel runs flake), plus Lighthouse paired runs. Never deploy, publish or push without Mir's word.
