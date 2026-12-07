# Working with Antigravity (Gemini) from Claude Code

Mir has **Antigravity** (Google's Gemini agent app, model "Gemini 4 Neon") open alongside Claude Code. Use it as a **design and gameplay reviewer**. Claude Code builds; Gemini critiques. The coordination was tested and worked on 2026-12-02.

## Roles
- **Claude Code (you):** build, edit code, run QA, and own the final decisions.
- **Gemini (Antigravity):** storyboard, visual hierarchy, scroll pacing, interaction and game feel, and thumb-zone ergonomics. Its feedback is review notes, not instructions. For Daily Star work, the `daily-star-story` skill and Mir's CLAUDE.md rules win over anything Gemini suggests.

## How to drive it (computer-use)
1. Load the computer-use tools with `ToolSearch` (query `computer-use`, max_results 30).
2. Call `request_access` with apps `["Antigravity"]`. Add `clipboardWrite: true` so long prompts paste fast.
3. Call `open_application` with "Antigravity". It usually runs on Mir's **second monitor**. If the screenshot shows something else, `switch_display` to the other monitor.
4. Take a screenshot. Check that the folder picker above the prompt box (next to "This Computer") points at **this project's folder**. Use **New Conversation** for a new topic.
5. Click the prompt box ("Ask anything…"), `type` the request, and press `Return`. Do this in one `computer_batch` call. Call `open_application` first, or the click lands on the desktop shell and is refused.
6. Gemini replies in about 30–60 seconds (the screen shows "Thinking…" or "Working"). Use `wait` plus a screenshot. Don't poll every few seconds.

Don't hard-code click coordinates. Read them from a fresh screenshot each time.

## How to exchange work (file handoff)
Antigravity has file access to the project folder, so pass work through files instead of scraping its chat:
- **To Gemini:** name the files to read, such as a screenshot of a mobile viewport (save captures at 360–390px wide), the brief, or the built page path.
- **From Gemini:** ask it to write its feedback to a named file, such as `review/gemini-round-N.md`. Tell it explicitly: *"Do not create or edit any other files."* Then `Read` that file.
- Ask Gemini to sort its feedback into **Blockers vs Polish**, with concrete changes and no vague taste notes.

## Prompt template
> Hi Gemini, this is Claude Code. Please read `<files>` in this folder. Review it as a design and gameplay reviewer for a phone-first scroll-driven data story (old Android phones, 320px+). Write your feedback to `review/gemini-round-<N>.md` as: Blockers (max 5), Polish (max 5), and one open question. Concrete changes only. Do not create or edit any other files.

## Loop
1. Build a small vertical slice.
2. Capture mobile screenshots.
3. Hand it to Gemini.
4. Read the review file.
5. Decide which points to take, and tell Mir which ones you rejected and why.
6. Repeat.

## Limits
- Driving the UI is slow (one round takes about 1 minute). Batch your questions into one prompt.
- Orchestrator mode or other agent modes: pick them from the Antigravity UI by reading a screenshot first. There's no API for this.
- Never let Gemini deploy, push, or invent data. The no-invented-figures rule applies to its suggestions too.
