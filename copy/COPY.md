# Copy v2: "Tk 17,000: A wage increase, but can a family make ends meet?"

Step 2.12, 3 Dec 2026. Replaces COPY v1 (28 Nov, the session-1 "walk home" page; archived at internal/archive/COPY_v1.md). Every reader string on the page: the reporter's paragraphs by reference, both games (stops, options, previews, commits, readouts, endings, sheets, captions, fallback and no-JS text, a11y labels, sound), the charts, the close, the method note and the SEO metadata. The machine copy is **internal/design/copy.json** (flat keys to strings, with a parallel `_ids` map); this file is its readable twin, built from the same table. **Status: DRAFT for Mir, then Zyma on the lines marked for her.**

Inputs: internal/sources/main-story-draft.md (P1-P31, verbatim), QUESTIONS_FOR_ZYMA Z1-Z15 (all approved), STORYBOARD v2.2, GAME_SPEC v2.1, OWNER_GAME_SPEC v2.1 (+ game2_oracle.json copy_draft), CHARTS v2.1, ELEVATION_DECISIONS section 5, REDTEAM_2B, GATE2_CALLS_2B, r6c copy-draft.json (Gemini; used only where it passes the hard lines), verified-numbers.json v2.

## How to read this file

- `- [v] \`key\` text <!-- src: ... -->` is a visible line, counted by count_copy.py. `- [x]` is not counted (screen-reader text, notes, method, sources, metadata). The key is the copy.json key.
- `{name}` is a live value the view fills from the Snap (exact taka, "Tk", a space, a comma for thousands). `{{name}}` is an editorial slot that must be filled before publishing.
- Every string with a number has json ids in copy.json `_ids` (shown here as **ids**). `var:` = a live value and its source; `oracle:` = a game oracle value; the ids first proposed in JSON_V2_1_PROPOSAL.md (wage_2earn, glwc_sat_shelf_m2lo, fob_cut_tk, owner_ladder_* rows) are now real ids in verified-numbers.json v2.1 (GC-23, Mir, 3 Dec 2026). The build script resolved every plain id against verified-numbers.json and matched every printed number to an id's display, value, basis, caveat or source (one exception: the meter's "0" axis end).
- Key namespaces: Game 1's `bal.*`, `end.*`, `ww.*`, `rc.*` and Game 2's `r.*`, `cf.*`, `cw.*`, `cb.*` keep the bare ids the Snap emits (GAME_SPEC 4, OWNER_GAME_SPEC 4). Everything new is `g1.*`, `g2.*`, `ui.*`, `c12.*`, `c3.*`, `c4.*`, `close.*`, `ft.*`, `method.*`, `seo.*`, `src.*`, `story.*`.

## Wording locks (checked by the build script)

- **Tk 17,000 is a board recommendation**, gross, entry grade (`wage_g4`): "recommended", "proposed" or "the new minimum"; never "the law", "final", "basic" or "gazetted" (RT-2). The only "law" is F1's conditional "Once gazetted, the minimum wage is the law." (R2-4, open question 6).
- "Tk" with a space, never the taka sign. "About" in sentences, "~" in labels, chips and buttons (house editorial rule). No en or em dashes in our copy (hyphens in ranges); the reporter's own dashes stay.
- Per worker vs per household is named wherever a Tk figure could be read either way ("for four", "a worker", "per earner", basis chips). CPD's and GLWC's per-worker figures carry "1.58 earners in a family of four" in tooltips and the method note (RT-15).
- **Game 2 v2 (Mir, 7 Dec 2026)** lifts the old never-show rule: the game shows the factory's money plainly (what Kabir keeps or loses on a shirt, in US cents with "~"). The never-show scan now covers only bankrupt and cushion. "Two in three" always with "surveyed". No order effects (RT-1).
- Dignity: no shame or pity words for Zorina, no villain or victim for Kabir, no score, no "win", no path counts, no "runs out before she gets home", no "~two-thirds energy" in the games (ELEVATION D3, D4). Game prices are labelled illustrative; Zorina and Kabir are labelled composites.
- Lengths (phones at 320 px): Game 1 legends at most 70 characters (2 lines at 288 px), Game 1 buttons at most 30 with the price; Game 2 legends at most 76, buttons at most 28, readouts at most 42 with the price filled. All pass.
- **The 58%** appears in P6 (`mark.hl--key`), on Chart 1+2 card 1 and in that chart's alt text only; never on a screen with the Game 1 receipt (RT-7; layout, not copy).

## What changed from v1 (STORYBOARD 10)

v1 described a different page (no reporter text, a night-band reveal, B1-B3 blocks). Nothing stale carries over: no Tk 14,832 fixed costs or bus fare (fixed costs are Tk 9,936 and she walks); no Badda and no two rooms (Tongi, one room: Z11, D9); no flat Tk 2,000 loan (the loan is the gap, owed rounded up to the next Tk 100, plus interest); no Tk 9,000 ending threshold (endings follow the food choice; E2_MIN_SHORT is never printed); no N06 (N06b, about Tk 19,250, replaces it); no "runs out before she gets home" headline (the reporter's headline, D12); no Tk 19,115 or rent Tk 8,000; "FAO healthy diet" is now "healthy diet for four, ~Tk 19,200, our calculation"; v1's reveal, B1, B2, B3, "top grade 73%" and "two Grade 3 wages" lines are gone. v1's `rv.c2` (Tk 12,350 short) is not used; it matches P6 anyway (`gap_pl_1` = 29,353 - 17,000).

## 1. The reporter's text (P1-P31, by reference)

Source: internal/sources/main-story-draft.md, body paragraphs numbered as in STORYBOARD 1 (headings and `[...]` markers excluded). Kept paragraphs are her words exactly; copy.json `story.Pn` holds each one, built from the source file with the edits below applied by exact string replacement (the build fails if a source string changes). Her markdown links become `<a href>`; the docx export's empty `[ ](url)` links become a space. The headline is `hero.h1`; the chapter heads are `story.H1` "A wage that does not cover a decent life", `story.H2` "When prices rise faster than pay" and `story.H3` "What does a wage increase mean for a factory?". "Story Draft" and "A month of 17,000 Tk" are dropped (D12).

| P | Source line | Words | Status | Change (approval) | Where |
|---|---|---|---|---|---|
| P1 | 9 | 45 | edited | Z11 | #hero prose (drop cap) |
| P2 | 11 | 38 | kept |  | #hero prose |
| P3 | 15 | 45 | kept |  | #game1 out, 100svh block |
| P4 | 17 | 20 | kept |  | #game1 out, 100svh block |
| P5 | 21 | 33 | kept |  | #chart-12 prose |
| P6 | 23 | 59 | kept |  | #chart-12 s1, card 1 (58% as mark.hl--key) |
| P7 | 25 | 42 | cut | Z7 |  |
| P8 | 27 | 44 | edited | Z4 | #chart-12 card 2 |
| P9 | 31 | 34 | cut | Z7 |  |
| P10 | 33 | 85 | edited | Z13, RT-10; Z13; Z13 | #chart-12 cards 3-4 (split at "But a healthy diet") |
| P11 | 35 | 14 | edited | Z13 | #chart-12 card 5 |
| P12 | 37 | 44 | kept |  | #chart-12 after unpin |
| P13 | 41 | 59 | kept |  | #chart-3 prose |
| P14 | 47 | 41 | kept |  | #prices |
| P15 | 49 | 55 | edited | Z13 (wording to confirm) | #prices |
| P16 | 51 | 40 | cut | Z7 |  |
| P17 | 53 | 32 | cut | Z7 |  |
| P18 | 55 | 45 | kept |  | #prices |
| P19 | 57 | 38 | edited | Z15 | #prices |
| P20 | 60 | 48 | edited | Z9 | #factory beat 1 |
| P21 | 61 | 31 | kept |  | #factory beat 1 |
| P22 | 62 | 20 | cut | Z7 |  |
| P23 | 63 | 43 | kept |  | #factory beat 2, with `factory.caption.fob` |
| P24 | 64 | 70 | edited | Z6, Z13; Z9; Z5; Z14 (Z16: 'those margins', Mir 3 Dec on recommendation; Zyma sees it at the publish read-through) | #factory beat 3 |
| P25 | 65 | 46 | kept |  | #factory beat 3 |
| P26 | 67 | 50 | cut | Z7 |  |
| P27 | 69 | 65 | edited | Z12 line 69 | #chart-4 prose |
| P28 | 70 | 39 | edited | Z12 line 70 | #chart-4 prose |
| P29 | 71 | 43 | kept |  | #close |
| P30 | 72 | 35 | kept |  | #close |
| P31 | 73 | 27 | kept |  | #close |

Body after the cuts and edits: **1112 words** (STORYBOARD estimated ~1,090; the Z12 and Z13 additions make up the difference).

**Edited paragraphs in full** (only the marked words changed; everything else is verbatim, apostrophes as in her file):

- **P1** (Z11): Zorina has just finished her shift at a garment factory in Tongi. Her monthly salary is Tk 17,000, the new minimum wage proposed for garment workers. As she leaves the factory, she begins thinking about how to make that money last until the next payday.
- **P8** (Z4): A decent standard of living would cost more. CPD’s living-wage estimate is Tk 24,204 per earner. Even if there are two earning members in a family, their combined income of Tk 34,000 would remain below the implied family-level decent-living cost of about Tk 38,243.
- **P10** (Z13, RT-10; Z13; Z13): Other cost benchmarks tell a similar story. The minimum food basket for a family of four costs about Tk 11,472 a month (the World Food Programme’s Tk 2,868 per person in its June 2026 market monitor, times four). A Tk 17,000 wage can cover that basket on paper. But a healthy diet for the same family is estimated to cost about Tk 19,200, while the living-wage benchmark for workers in satellite cities around Dhaka is Tk 25,166 per worker (Global Living Wage Coalition, 2025 estimate).
- **P11** (Z13): In Dhaka city, the estimated living wage is Tk 30,459 per worker (2025 estimate).
- **P15** (Z13 (wording to confirm)): The sector’s minimum wage rose from Tk 627 in 1985 to Tk 12,500 in 2023. But higher nominal wages have not necessarily meant greater purchasing power. The analysis found that real wages in 2023 were 12–15% lower than in 2018, though it does not say whether that was before or after the December 2023 raise.
- **P19** (Z15): That brings the question beyond what workers need to earn. It also raises a question about how much buyers pay factories for the garments they produce, and how much room there is in those prices to improve wages.
- **P20** (Z9): Consider a garment factory with 300 workers, each earning the proposed minimum wage of Tk 17,000. The factory makes basic 200 GSM cotton T-shirts. If wages go up, the cost of making each shirt will also rise. But how much room does a factory have to absorb it?
- **P24** (Z6, Z13; Z9; Z5; Z14 (Z16: 'those margins', Mir 3 Dec on recommendation; Zyma sees it at the publish read-through)): The second method takes a wider view. It considers the wages of all workers involved in production. <a href="https://www.reuters.com/business/retail-consumer/wage-unrest-tests-bangladesh-garment-industrys-low-cost-edge-2026-11-04/">Reuters reported</a> that labour accounts for 10 to 13 percent of the industry's costs. Under the model's assumptions, higher wages would take up far more of the margins factories report. Raising wages further to a living-wage level or to the <a href="https://www.bssnews.net/others/447267">Tk 32,000 workers' representatives proposed</a> would put even more pressure on those margins.
- **P27** (Z12 line 69): The model also looks at how much of the additional cost could be passed on to international buyers. If wages rose from Tk 17,000 to the living-wage benchmark for areas around Dhaka, about Tk 25,166, the cost of landing a T-shirt in the US, duty included, could rise by an estimated 8 to 46 cents. The exact increase depends on how labour costs are calculated.
- **P28** (Z12 line 70): If buyers cover the full additional cost, the price of a $10 T-shirt would rise by a relatively small amount: about 8 to 46 cents, or up to about $1 if the retailer also kept its usual percentage mark-up.

Notes on the edits:
- P10 merges three approved changes into her sentence: WFP's per-person figure times four (Z13 bullet 1, RT-10, in STORYBOARD's wording), "about Tk 19,200" (Z13) and the GLWC credit and date (Z13). The parenthetical form is ours (open question 2).
- P15: Z13 approved the principle (the 12-15% is not dated against the December 2023 raise) but gave no words. The added clause is ours (open question 2).
- P24: Z14's "its margins" had lost its antecedent; Z16 applied as "those margins" (Mir, 3 Dec 2026, session 6; Zyma sees the final text at the publish read-through). The BSS link now covers "Tk 32,000 workers' representatives proposed" (Z5).
- P27 keeps her first and last sentences; the middle one is Z12's line 69. P28 is Z12's line 70.

## 2. Hero

Hero = headline, dek, byline only (house rule; no kicker). **Superseded for this story (Mir, 5 Dec 2026): the hero holds the headline and the dek only, over background art and animation; `hero.byline` moves directly below the hero (PHASE3_PLAN.md › Slice 5b).** **Mir, 6 Dec 2026, session 11: `hero.byline` is not shown anywhere; the footer credits are the only byline.** The headline is hers (D12). The dek is ours and needs Zyma's OK (open question 1); it names no shirt cost, so it needs no pass-through condition. If the desk prefers a dek with the 8-46 cents, use: "On the recommended Tk 17,000, one wage falls short of what CPD says a family of four needs; a living wage would add cents to a T-shirt, if buyers pay." (no 58%, which belongs to P6).

- [v] `hero.h1` Tk 17,000: A wage increase, but can a family make ends meet? <!-- ids: wage_g4 --> <!-- src: main-story-draft.md line 7, the reporter's headline (PLAN D12); verified-numbers.json, wage_g4 -->
- [v] `hero.dek` The wage board has recommended Tk 17,000 a month for entry-level garment workers: follow one worker's month, then a factory owner's sums on each T-shirt. <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 (caveat: board recommendation; never 'the law', 'final' or 'gazetted'). DRAFT for Zyma -->
- [v] `hero.byline` By Zyma Islam (not shown: Mir, 6 Dec 2026, session 11, footer credits only) <!-- src: PLAN D12; STORYBOARD 8 call 4 -->

## 3. Game 1: A month on Tk 17,000

Stop order unchanged (GAME_SPEC 3). Each stop's `legend` carries the place and the question (no separate scene line). The default option is previewed on arrival; tapping an option or the tray previews (`g1.ui.if`), and the Pay row commits (`g1.ui.pay`, or `g1.ui.pay_none` for a Tk 0 option; stop 7 uses `g1.ui.commit_yes` / `g1.ui.commit_no`). Readouts are exact (no "~"); "~" sits on the rent chip, the rent row and the `some` button. Endings: RT-18 (E2, E3, `ww.head`, `rc.total`, `rc.short`) and RT-20 (E4) are applied as recommended (GATE2 calls 8 and 10); the v2.1 DRAFT alternatives are in open question 7. In E4 the list follows `end.E4`, then `end.E4_food`. The receipt keeps six rows (a Tk 0 row prints `rc.none`); with a loan it adds `rc.borrowed` and `rc.owed`. No-JS: `g1.nojs.note`, then the default receipt (total Tk 27,568, pay Tk 17,000, `rc.short` Tk 10,568), `end.E2` with {total} = Tk 27,568 and {short} = Tk 10,568, `ww.head` + `ww.reserve`, `g1.floor`, `g1.prices_note`, `g1.loan_note` and the closed "Prices and sources". The SVG fallback uses the same strings; its picture is `aria-hidden`.

- [v] `g1.title` A month on Tk 17,000 <!-- ids: wage_g4 --> <!-- src: main-story-draft.md line 13 (game marker); verified-numbers.json, wage_g4 -->
- [v] `g1.intro` Payday: her first month's pay at the new minimum. Walk home with a worker like Zorina and choose what the money pays for. <!-- NOT PLACED since session 14: replaced on the page by `g1.handoff.in` --> <!-- src: GAME_SPEC 1 (December 2026 is her first month at the new minimum; a worker like Zorina) -->
- [v] `g1.how` Tap a choice to see what it leaves her, then pay. <!-- src: ELEVATION 2 (tap previews, Pay commits) -->
- [v] `g1.composite` Zorina is a composite, not a real person. Shops and prices are illustrative. <!-- src: GAME_SPEC 1; verified-numbers.json, game.price_policy -->
- [v] `g1.handoff.in` Payday. Tk 17,000 in Zorina's hand, and a long walk home. Every stall wants a share. You choose what she pays for. <!-- Claude's draft (session 14); NOT reporter text; Mir to approve. ids: wage_g4. Placed under the Game 1 heading, just before the stage (replaces `g1.intro`). -->
- [v] `g1.handoff.out` That was one month. The next one starts the same way: the same Tk 17,000, the same stalls. <!-- Claude's draft (session 14); NOT reporter text; Mir to approve. ids: wage_g4. Placed at the top of #after-game1, just after the Game 1 stage. -->
- [v] `g1.skip` Skip the game <!-- src: copy (a11y bypass link; new, see open questions) -->
- [v] `bal.start` Her pay: Tk 17,000 gross, for four <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 (gross; for a household of four) -->
- [v] `bal.left` {left} left <!-- ids: var:left=oracle:game_paths.csv balance --> <!-- src: live, GAME_SPEC 5 -->
- [v] `bal.even` Nothing left <!-- src: GAME_SPEC 5 (unreachable with today's data) -->
- [v] `bal.short` {short} short <!-- ids: var:short=oracle:game_paths.csv short --> <!-- src: live, GAME_SPEC 5 -->
- [v] `bal.borrowed` Owes {owed} plus interest <!-- ids: var:owed=oracle:game_paths.csv owed, g:loan --> <!-- src: live, GAME_SPEC 5 and 7; one line at 288 px (GATE2 call 14); the borrowed sum is in the ending and the receipt -->
- [v] `g1.legend.s1` Payday at the factory gate. Rent and bills come first. <!-- src: GAME_SPEC v2.1 3 stop 1; ELEVATION G1-2 -->
- [v] `g1.legend.s2` The bazaar. How much food for the four of them this month? <!-- src: GAME_SPEC v2.1 3 stop 2 -->
- [v] `g1.legend.s3` The pharmacy. Her father's diabetes: insulin, medicine and tests? <!-- src: GAME_SPEC v2.1 3 stop 3; g:insulin, g:meds, g:tests -->
- [v] `g1.legend.s4` The stationery stall. Her sister's school costs this month? <!-- src: GAME_SPEC v2.1 3 stop 4; g:school -->
- [v] `g1.legend.s5` A footpath stall. It is winter: warm clothes for the family? <!-- src: GAME_SPEC v2.1 3 stop 5; g:winter (winter month) -->
- [v] `g1.legend.s6` The top-up kiosk. Her phone, for work and family: which pack? <!-- src: GAME_SPEC v2.1 3 stop 6; CONCEPTS.md -->
- [v] `g1.legend.s7` A samity, a local lending group. Borrow the gap? <!-- src: GAME_SPEC v2.1 7; REDTEAM_2B RT-23 (lender wording) -->
- [v] `g1.legend.s8` Home: one rented room in a tin shed in Tongi. <!-- src: main-story-draft.md P2 (one room); QUESTIONS Z11 (Tongi) -->
- [v] `g1.s1.line` Payday at the factory gate. Rent and bills first. <!-- src: sketch games (Task 6), placeholder trimmed from g1.legend.s1; Mir rewrites -->
- [v] `g1.s2.line` The bazaar. How much food for four? <!-- src: sketch games placeholder from g1.legend.s2 -->
- [v] `g1.s3.line` The pharmacy. Her father's insulin, medicine and tests? <!-- src: sketch games placeholder from g1.legend.s3 -->
- [v] `g1.s4.line` The stationery stall. Her sister's school costs? <!-- src: sketch games placeholder from g1.legend.s4 -->
- [v] `g1.s5.line` A footpath stall. Winter clothes for the family? <!-- src: sketch games placeholder from g1.legend.s5 -->
- [v] `g1.s6.line` The top-up kiosk. Which phone pack? <!-- src: sketch games placeholder from g1.legend.s6 -->
- [v] `g1.s7.line` A samity, a local lending group. Borrow the gap? <!-- src: sketch games placeholder from g1.legend.s7 -->
- [v] `g1.s8.line` Home: one rented room in Tongi. <!-- src: sketch games placeholder from g1.legend.s8 -->
- [v] `g1.counter.start` pay <!-- src: sketch games: the one-word counter label before the first commit; the counter shows what she has left, the flag shows short or owed -->
- [v] `g1.flag.short` Short {short} <!-- ids: var:short=oracle:game_paths.csv short --> <!-- src: sketch games: the red flag beside the counter when she is short (the borrowed case uses `bal.borrowed`) -->
- [v] `g1.counter.left` left <!-- src: sketch games: counter label -->
- [v] `g1.chip.rent` Rent ~Tk 6,000 <!-- ids: g:rent --> <!-- src: verified-numbers.json, game.items g:rent (estimate, needs reporting) -->
- [v] `g1.chip.lpg` Cooking gas Tk 2,350 <!-- ids: g:lpg --> <!-- src: verified-numbers.json, game.items g:lpg -->
- [v] `g1.chip.power` Electricity Tk 816 <!-- ids: g:power --> <!-- src: verified-numbers.json, game.items g:power -->
- [v] `g1.chip.water` Water Tk 200 <!-- ids: g:water --> <!-- src: verified-numbers.json, game.items g:water -->
- [v] `g1.chip.soap` Soap Tk 570 <!-- ids: g:soap --> <!-- src: verified-numbers.json, game.items g:soap -->
- [v] `g1.opt.s1.fixed` Take the pay, Tk 9,936 <!-- ids: game_fixed, g:rent, g:lpg, g:power, g:water, g:soap --> <!-- src: verified-numbers.json, game.items g:rent + g:lpg + g:power + g:water + g:soap -->
- [v] `g1.opt.s2.enough` Enough food, Tk 11,472 <!-- ids: g:food_l1, g:food_l1_other, wfp_family --> <!-- src: verified-numbers.json, game.items g:food_l1 + g:food_l1_other -->
- [v] `g1.opt.s2.cut` Less food, Tk 4,760 <!-- ids: g:food_l2 --> <!-- src: verified-numbers.json, game.items g:food_l2 -->
- [v] `g1.opt.s3.full` All three, Tk 2,500 <!-- ids: g:insulin, g:meds, g:tests --> <!-- src: verified-numbers.json, game.items g:insulin + g:meds + g:tests -->
- [v] `g1.opt.s3.insulin` Insulin only, Tk 415 <!-- ids: g:insulin --> <!-- src: verified-numbers.json, game.items g:insulin -->
- [v] `g1.opt.s3.none` Nothing this month <!-- src: GAME_SPEC v2.1 3 -->
- [v] `g1.opt.s4.paid` School costs, Tk 1,511 <!-- ids: g:school --> <!-- src: verified-numbers.json, game.items g:school -->
- [v] `g1.opt.s4.none` Not this month <!-- src: GAME_SPEC v2.1 3 -->
- [v] `g1.opt.s5.all` For all four, Tk 1,550 <!-- ids: g:winter --> <!-- src: verified-numbers.json, game.items g:winter -->
- [v] `g1.opt.s5.some` All but hers, ~Tk 1,250 <!-- ids: g:winter_some --> <!-- src: verified-numbers.json, game.items g:winter_some (labelled an estimate) -->
- [v] `g1.opt.s5.none` Not this winter <!-- src: GAME_SPEC v2.1 3 -->
- [v] `g1.opt.s6.p599` 40 GB pack, Tk 599 <!-- ids: g:phone --> <!-- src: verified-numbers.json, game.items g:phone -->
- [v] `g1.opt.s6.p299` 2 GB pack, Tk 299 <!-- ids: g:phone_low --> <!-- src: verified-numbers.json, game.items g:phone_low -->
- [v] `g1.opt.s6.lapse` No phone pack <!-- src: GAME_SPEC v2.1 3 -->
- [v] `g1.opt.s7.no` Go home short <!-- src: GAME_SPEC v2.1 7 (default) -->
- [v] `g1.opt.s7.yes` Borrow {short} <!-- ids: var:short=oracle:game_paths.csv borrowed, g:loan --> <!-- src: GAME_SPEC v2.1 7 (she borrows exactly the gap) -->
- [v] `g1.opt.s8.again` Walk again <!-- src: GAME_SPEC v2.1 3 -->
- [v] `g1.ui.pay` Pay {cost} <!-- ids: var:cost=option cost, g: keys --> <!-- src: ELEVATION 5 -->
- [v] `g1.ui.pay_none` Buy nothing here <!-- src: ELEVATION 5 (Tk 0 options) -->
- [v] `g1.ui.commit_yes` Borrow {short} <!-- ids: var:short=oracle:game_paths.csv borrowed, g:loan --> <!-- src: ELEVATION 3.1 (stop 7 commit row) -->
- [v] `g1.ui.commit_no` Go home <!-- src: ELEVATION 3.1 (stop 7 commit row) -->
- [v] `g1.ui.if` If she pays: {readout} <!-- ids: var:readout=bal.* of the previewed Snap --> <!-- src: ELEVATION 5 -->
- [v] `g1.ui.if_none` If she goes without: {readout} <!-- ids: var:readout=bal.* of the previewed Snap --> <!-- src: ELEVATION 5 -->
- [v] `g1.ui.if_loan` If she borrows: {readout} <!-- ids: var:readout=bal.borrowed --> <!-- src: copy (stop 7 preview) -->
- [v] `g1.ui.if_noloan` If she goes home: {readout} <!-- ids: var:readout=bal.short --> <!-- src: copy (stop 7 preview) -->
- [v] `end.E1` She borrows {borrowed} to cover the gap. She owes {owed}, plus interest. <!-- ids: var:borrowed=oracle:game_paths.csv borrowed, var:owed=oracle:game_paths.csv owed, g:loan --> <!-- src: GAME_SPEC v2.1 6 and 7 -->
- [v] `end.E2` The month needs {total}. Her pay is Tk 17,000. {short} has no money behind it. <!-- ids: wage_g4, var:total=oracle:game_paths.csv total, var:short=oracle:game_paths.csv short --> <!-- src: GAME_SPEC v2.1 12 call 1 (REDTEAM_2B RT-18) -->
- [v] `end.E3` Even with less food, the month needs {total}. {short} has no money behind it. <!-- ids: var:total=oracle:game_paths.csv total, var:short=oracle:game_paths.csv short --> <!-- src: GAME_SPEC v2.1 6; RT-18 wording -->
- [v] `end.E4` They reach the end of the month without borrowing, but only by going without. <!-- src: GAME_SPEC v2.1 12 call 3 (REDTEAM_2B RT-20) -->
- [v] `end.E4_food` The {left} left cannot buy back about Tk 6,700 of food. <!-- ids: game_food_cut, game_e4_left, var:left=oracle:game_paths.csv left --> <!-- src: verified-numbers.json, game_food_cut; game_e4_left -->
- [v] `ww.head` Already going without <!-- src: REDTEAM_2B RT-18 -->
- [v] `ww.food` enough food <!-- ids: g:food_l2 --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.fish` fish <!-- ids: g:fish --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.meds_tests` her father's medicine and tests <!-- ids: g:meds, g:tests --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.father_all` all her father's care <!-- ids: g:insulin, g:meds, g:tests --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.school` her sister's school fees and books <!-- ids: g:school --> <!-- src: GAME_SPEC v2.1 8; g:school item text -->
- [v] `ww.own_sweater` her own sweater <!-- ids: g:winter_some --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.winter` warm clothes this winter <!-- ids: g:winter --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.phone` a phone pack <!-- ids: g:phone --> <!-- src: GAME_SPEC v2.1 8 -->
- [v] `ww.reserve` savings for emergencies <!-- ids: g:reserve --> <!-- src: GAME_SPEC v2.1 8 (CPD's 5% reserve; no figure printed) -->
- [v] `rc.head` The month for a household like Zorina's <!-- src: GAME_SPEC v2.1 1 and 4 -->
- [v] `rc.fixed` Rent (~), cooking gas, electricity, water, soap <!-- ids: g:rent, g:lpg, g:power, g:water, g:soap --> <!-- src: GAME_SPEC v2.1 4 (row label; the Tk comes from the Snap) -->
- [v] `rc.food` Food for four <!-- src: GAME_SPEC v2.1 4 -->
- [v] `rc.father` Her father's care <!-- src: GAME_SPEC v2.1 4 -->
- [v] `rc.school` Her sister's school <!-- src: GAME_SPEC v2.1 4 -->
- [v] `rc.winter` Winter clothes (one-off) <!-- ids: g:winter --> <!-- src: GAME_SPEC v2.1 4; g:winter rule (one-off) -->
- [v] `rc.phone` Phone pack, 30 days <!-- ids: g:phone --> <!-- src: GAME_SPEC v2.1 4 -->
- [v] `rc.none` none <!-- src: GAME_SPEC v2.1 4 (a Tk 0 row) -->
- [v] `rc.total` The month needs <!-- src: REDTEAM_2B RT-18 -->
- [v] `rc.wage` Her pay (gross, recommended by the wage board) <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 (caveat) -->
- [v] `rc.short` No money behind it <!-- src: REDTEAM_2B RT-18 -->
- [v] `rc.left` Left over <!-- src: GAME_SPEC v2.1 4 -->
- [v] `rc.borrowed` Borrowed from the samity <!-- ids: g:loan --> <!-- src: GAME_SPEC v2.1 7 -->
- [v] `rc.owed` Owed: {owed}, plus interest <!-- ids: var:owed=oracle:game_paths.csv owed, g:loan --> <!-- src: GAME_SPEC v2.1 7 -->
- [v] `g1.floor` Even at the lowest prices we found, rent, cooking gas, electricity, soap and WFP's minimum food basket alone cost about Tk 19,250, more than Tk 17,000, before any medicine, schooling or phone. <!-- ids: N06b, game_floor_wfp, wfp_family, wage_g4 --> <!-- src: verified-numbers.json, claims N06b; game_floor_wfp -->
- [v] `g1.prices_note` Shops and prices are illustrative, based on Dhaka market reports, mostly Nov 2026. Rent (~) is an estimate. <!-- ids: game.price_policy, g:rent --> <!-- src: verified-numbers.json, game.price_policy; g:rent rule -->
- [v] `g1.loan_note` The samity loan is illustrative: a loan from a local lending group; terms vary. <!-- ids: g:loan --> <!-- src: REDTEAM_2B RT-23 (GATE2 call 11) -->
- [v] `g1.sources.head` Prices and sources <!-- src: copy (closed details) -->
- [v] `g1.sources.col1` Item <!-- src: copy -->
- [v] `g1.sources.col2` In the game <!-- src: copy -->
- [v] `g1.sources.col3` Reported range <!-- src: copy -->
- [v] `g1.sources.col4` Source and date <!-- src: copy -->
- [v] `g1.end.try` Try other choices <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.head` What this month asks of her <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.sub` Change any choice. The prices stay the same. <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.status` {readout}. {ending} <!-- ids: var:readout=bal.*, var:ending=end.* --> <!-- src: ELEVATION 5 (one live update per toggle) -->
- [v] `g1.sheet.row.food` Food <!-- src: ELEVATION 5 -->
- [v] `g1.pill.food.enough` Enough food <!-- src: ELEVATION 5 -->
- [v] `g1.pill.food.cut` Less food <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.row.father` Her father's care <!-- src: ELEVATION 5 -->
- [v] `g1.pill.father.full` Full care <!-- src: copy (matches the stop 3 button) -->
- [v] `g1.pill.father.insulin` Insulin only <!-- src: ELEVATION 5 -->
- [v] `g1.pill.father.none` None <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.row.school` School <!-- src: ELEVATION 5 -->
- [v] `g1.pill.school.paid` Paid <!-- src: ELEVATION 5 -->
- [v] `g1.pill.school.none` Not paid <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.row.winter` Winter clothes <!-- src: ELEVATION 5 -->
- [v] `g1.pill.winter.all` All four <!-- src: ELEVATION 5 -->
- [v] `g1.pill.winter.some` All but hers <!-- src: ELEVATION 5 -->
- [v] `g1.pill.winter.none` None <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.row.phone` Phone <!-- src: ELEVATION 5 -->
- [v] `g1.pill.phone.p599` Tk 599 <!-- ids: g:phone --> <!-- src: verified-numbers.json, game.items g:phone -->
- [v] `g1.pill.phone.p299` Tk 299 <!-- ids: g:phone_low --> <!-- src: verified-numbers.json, game.items g:phone_low -->
- [v] `g1.pill.phone.lapse` No pack <!-- src: ELEVATION 5 -->
- [v] `g1.sheet.row.loan` The gap <!-- src: ELEVATION 5 (row shown only when the loan is offered) -->
- [v] `g1.pill.loan.no` Goes home short <!-- src: ELEVATION 5 -->
- [v] `g1.pill.loan.yes` Borrows the gap <!-- src: ELEVATION 5 -->
- [v] `g1.nojs.note` This game needs JavaScript. Here is the month with the first choice at every stop. <!-- src: GAME_SPEC v2.1 9 (no-JS static summary) -->

## 4. Factory lead-in and Game 2: The factory owner's calculations

### Game 2 v2 keys (Mir, 7 Dec 2026; lab/g2-v2/PLAN.md)

One shirt, three hands: the money panel, the cards (one tap or Enter/Space commits; no confirm step, Mir 7 Dec), the verdict with "Who paid" and "What if". Every number is a `var:` from the core (G2_DATA, built by gen.py from ids) or carries its ids. Claude's draft wording: Mir rewrites the game text by hand. The v1 keys listed further down in this section (`g2.legend.*`, `g2.button.*` except `again`, `g2.sk.*`, `g2.pill.*`, `g2.meter.*`, `g2.sheet.*`, `g2.chip*`, `g2.inspect.*`, `g2.ui.*`, `g2.end.E*`, `g2.carried.head`, `g2.party.factory`, `g2.counter.price`, `g2.how`, `g2.intro`, `r.*`, `cf.*`, `cw.*`, `cb.*`) were removed from copy.json; their entries below are history. `g2.caption.*` stay for the method note.

- [v] `g2.button.again` Start again
- [v] `g2.composite` Kabir is a composite, not a real factory owner. The figures are reported or estimated, not his.
- [v] `g2.handover` How much would a higher wage add to each shirt? It depends on how you count labour. The chart below shows both.
- [v] `g2.handoff.in` Now step through the factory gate. Kabir pays 300 workers like Zorina, and a buyer abroad sets his price. <!-- ids: factory300_min -->
- [v] `g2.handoff.out` Kabir's sums come down to one question: who pays for a higher wage? The chart below shows what it would add to a shirt.
- [v] `g2.nojs.note` This game needs JavaScript. Here is one path through Kabir's game: the buyer says no, and Kabir pays the new minimum.
- [v] `g2.skip` Skip the game
- [v] `g2.stage.aria` Game: The factory owner's calculations
- [v] `g2.title` The factory owner's calculations
- [v] `g2.s1.line` January: the new minimum wage is Tk 17,000, up from Tk 12,500. <!-- ids: wage_g4, wage_old -->
- [v] `g2.s1.q` Kabir must pay it. Watch what it does to every shirt.
- [v] `g2.s2.line` Kabir asks his US buyer for 10¢ more a shirt, the industry's own estimate. <!-- ids: bgmea_10c -->
- [v] `g2.s2.q` What does the buyer say?
- [v] `g2.s3.line` Payday on the floor.
- [v] `g2.s3.q` What does Kabir pay each worker?
- [v] `g2.s4.line` Night at the gate. Who paid for the raise?
- [v] `g2.who.s1` The law
- [v] `g2.who.s2` The buyer decides
- [v] `g2.who.s3` Kabir decides
- [v] `g2.opt.go` Pay the new minimum
- [v] `g2.opt.go.sub` Wages rise {c} a shirt <!-- ids: var:c=owner_ladder_M2lo_17000 - owner_ladder_M2lo_12500 -->
- [v] `g2.opt.yes` Yes: $3.60 <!-- ids: fob_ask_tk, bgmea_10c -->
- [v] `g2.opt.yes.sub` If the buyer agreed to the full ask (illustrative)
- [v] `g2.opt.no` No: it stays $3.50 <!-- ids: fob_tee -->
- [v] `g2.opt.no.sub` What two in three surveyed factories heard <!-- ids: sr_no_price_rise -->
- [v] `g2.opt.cut` Cut: $3.47 <!-- ids: fob_cut_tk, buyer_cut_3c -->
- [v] `g2.opt.cut.sub` One US buyer asked a factory for 3¢ less <!-- ids: buyer_cut_3c -->
- [v] `g2.opt.w12500` Tk 12,500: the old wage <!-- ids: wage_old -->
- [v] `g2.opt.w12500.sub` Against the law
- [v] `g2.opt.w17000` Tk 17,000: the new minimum <!-- ids: wage_g4 -->
- [v] `g2.opt.w17000.sub` What the law asks
- [v] `g2.opt.w25166` Tk 25,166: a living wage <!-- ids: glwc_sat -->
- [v] `g2.opt.w25166.sub` Enough for a decent life
- [v] `g2.eff.keeps` Kabir keeps {c} <!-- ids: var:c=kept -->
- [v] `g2.eff.loses` Kabir loses {c} <!-- ids: var:c=kept -->
- [v] `g2.panel.aria` One shirt, in US cents
- [v] `g2.panel.head.keeps` On every shirt, Kabir keeps
- [v] `g2.panel.head.loses` On every shirt, Kabir loses
- [v] `g2.panel.tk` (~{tk} a shirt) <!-- ids: var:tk=kept x meta.exchange_rate -->
- [v] `g2.panel.tk.loss` (~{tk} lost a shirt) <!-- ids: var:tk=kept x meta.exchange_rate -->
- [v] `g2.panel.price` The buyer pays
- [v] `g2.panel.other` Materials and running costs
- [v] `g2.panel.wages` Workers' wages
- [v] `g2.panel.keeps` Kabir keeps
- [v] `g2.panel.loses` Kabir loses
- [v] `g2.month.before` Before the raise: 300 workers, basic T-shirts for a US buyer. <!-- ids: factory300_min -->
- [v] `g2.month.w12500` Wage bill unchanged. Each worker goes without {tk} a month. <!-- ids: var:tk=raise_g4 -->
- [v] `g2.month.w17000` Wage bill: at least Tk {lakh} lakh more a month. <!-- ids: var:lakh=factory300_min -->
- [v] `g2.month.w25166` Wage bill: about Tk {lakh} lakh more a month. <!-- ids: var:lakh=workers x (glwc_sat - wage_old) -->
- [v] `g2.end.workers.title` The workers paid.
- [v] `g2.end.workers.body.yes` Kabir keeps {kept} a shirt, more than before: the buyer's extra 10¢ went to him, not to them. Each of his 300 workers goes without {raise} a month that the law says is theirs. <!-- ids: bgmea_10c, factory300_min, var:kept, var:raise=raise_g4 -->
- [v] `g2.end.workers.body.no` Kabir keeps {kept} a shirt, as before. Each of his 300 workers goes without {raise} a month that the law says is theirs. <!-- ids: factory300_min, var:kept, var:raise=raise_g4 -->
- [v] `g2.end.workers.body.cut` Kabir keeps {kept} a shirt, even after the buyer's cut. Each of his 300 workers goes without {raise} a month that the law says is theirs. <!-- ids: factory300_min, var:kept, var:raise=raise_g4 -->
- [v] `g2.end.shared.title` The buyer and Kabir shared it.
- [v] `g2.end.shared.body` The buyer paid 10¢ of the {raise} raise. Kabir's share fell from {before} to {kept} a shirt. Workers got Tk 17,000, still {short} short of a living wage. <!-- ids: bgmea_10c, wage_g4, glwc_sat, var:raise, var:before, var:kept, var:short=glwc_sat - wage_g4 -->
- [v] `g2.end.kabir.title` Kabir paid for it.
- [v] `g2.end.kabir.body` The buyer gave nothing more. Kabir's share fell from {before} to {kept} a shirt: at least Tk 13.5 lakh more in wages a month. Workers got Tk 17,000, still {short} short of a living wage. <!-- ids: factory300_min, wage_g4, glwc_sat, var:before, var:kept, var:short=glwc_sat - wage_g4 -->
- [v] `g2.end.twice.title` Kabir paid twice.
- [v] `g2.end.twice.body` He paid the raise, and the buyer took 3¢ back. Kabir's share fell from {before} to {kept} a shirt. Workers got Tk 17,000, still {short} short of a living wage. <!-- ids: buyer_cut_3c, wage_g4, glwc_sat, var:before, var:kept, var:short=glwc_sat - wage_g4 -->
- [v] `g2.end.living.title` A living wage, at a loss.
- [v] `g2.end.living.body` Kabir loses {kept} on every shirt, about Tk {lakh} lakh more in wages a month. He would need about {even} a shirt just to break even, more than the 10¢ the industry asked for. A living wage needs the buyer to pay. <!-- ids: bgmea_10c, glwc_sat, var:kept, var:lakh, var:even=other + owner_ladder_M2lo_25166 -->
- [v] `g2.end.sens` Kabir is a composite. His {before} a shirt before the raise assumes the 7.34% margin reported for 2024. Some owners say they keep only 2-3%: at that margin, Tk 17,000 at $3.50 is already a loss of {range} a shirt. <!-- ids: margin_2024, margin_ceo, wage_g4, fob_tee, var:before, var:range=margin_ceo x fob_tee - raise -->
- [v] `g2.paid.head` Who paid for the higher wage? (per shirt)
- [v] `g2.party.buyer` Buyer
- [v] `g2.party.kabir` Kabir
- [v] `g2.party.workers` Workers
- [v] `g2.paid.buyer.more` paid {c} more <!-- ids: var:c -->
- [v] `g2.paid.buyer.back` took {c} back <!-- ids: var:c -->
- [v] `g2.paid.buyer.none` paid nothing more
- [v] `g2.paid.kabir.gave` gave up {c} <!-- ids: var:c -->
- [v] `g2.paid.kabir.gained` gained {c} <!-- ids: var:c -->
- [v] `g2.paid.kabir.none` no change
- [v] `g2.paid.workers.lost` went without {tk} a month <!-- ids: var:tk=raise_g4 -->
- [v] `g2.paid.workers.got` got {tk} a month <!-- ids: var:tk=wage -->
- [v] `g2.whatif.aria` Change the buyer's answer or the wage
- [v] `g2.whatif.buyer` What if the buyer said…
- [v] `g2.whatif.wage` What if Kabir paid…
- [v] `g2.sr.keeps` The buyer pays {price} a shirt. Wages take {wages}. Kabir keeps {kept}, about {tk} a shirt. <!-- ids: fob_tee, var:price, var:wages, var:kept, var:tk -->
- [v] `g2.sr.loses` The buyer pays {price} a shirt. Wages take {wages}. Kabir loses {kept}, about {tk} a shirt. <!-- ids: fob_tee, var:price, var:wages, var:kept, var:tk -->


The three lead-in beats are her P20-P21, P23 and P24-P25 verbatim; P23's beat carries `factory.caption.fob` (RT-13, publish blocker until the survey details are written up). Oracle strings are kept as they are except where a house rule forced a change (see "Game 2 oracle sync" below). The legend carries the setup; the full attributed facts (F1-F3) are the always-visible caption under the stage. The meter's `aria-label` joins `g2.caption.meter_title`, `g2.caption.margins`, `g2.caption.N12` and, from stop 3, `g2.caption.N13` (R6C-5). The readout's visible text uses symbols; screen readers get the `*.sr` sentence (the visible span is `aria-hidden`), still in the one live region. `g2.ui.asking` is transient and not live. The ending shows `g2.end.En.title`, `g2.end.En.body`, then the carried list under `g2.party.*` headings, then `g2.handover` and {{quote_owner}}. No-JS: `g2.nojs.note`, the three legends with the default choices, F1-F3, the static meter with its full caption, E1 with its carried list (`cf.asked`, `cw.law`, `cb.same`) and the hand-over.

- [v] `factory.caption.fob` Our estimate: a basic 200 GSM tee at $3.50 to a US buyer (Daily Star market survey, Nov 2026; cost shares from Rajib et al. 2023). <!-- ids: fob_tee --> <!-- src: verified-numbers.json, fob_tee; STORYBOARD 8 call 2 (REDTEAM_2B RT-13) -->
- [v] `g2.title` The factory owner's calculations <!-- src: main-story-draft.md line 66 (game marker) -->
- [v] `g2.intro` A factory like Kabir's: 300 workers making basic T-shirts for a US buyer, at $3.50 a shirt. The new minimum takes effect on 1 December and is first paid with January 2027 salaries. <!-- NOT PLACED since session 14: replaced on the page by `g2.handoff.in` --> <!-- ids: fob_tee, factory300_min, wage_g4 --> <!-- src: OWNER_GAME_SPEC v2.1 1; verified-numbers.json, fob_tee, factory300_min (300 workers), wage_g4 -->
- [v] `g2.handoff.in` Now step through the factory gate. Kabir pays 300 workers like Zorina, and a buyer abroad sets his price. <!-- Claude's draft (session 14); NOT reporter text; Mir to approve. ids: factory300_min. Placed under the Game 2 heading, just before the stage (replaces `g2.intro`). -->
- [v] `g2.handoff.out` Whatever Kabir chose, the wage ends up in the same place: Zorina's hand, on payday. <!-- Claude's draft (session 14); NOT reporter text; Mir to approve. Placed at the top of #chart-4-block, just after the Game 2 stage. -->
- [v] `g2.how` Tap a choice to see what it adds, then go with it. <!-- src: ELEVATION 2 -->
- [v] `g2.composite` Kabir is a composite, not a real factory owner. The figures are reported or estimated, not his. <!-- src: OWNER_GAME_SPEC v2.1 1 and 5 (footnote) -->
- [v] `g2.skip` Skip the game <!-- src: copy (a11y bypass link) -->
- [v] `g2.legend.s1` Recommended Tk 17,000: at least Tk 13.5 lakh more a month. Who carries it? <!-- ids: wage_g4, factory300_min --> <!-- src: OWNER_GAME_SPEC v2.1 3 (oracle string) -->
- [v] `g2.legend.s2.ask` The buyer says no to $3.60. What do you do about the price? <!-- ids: fob_ask_tk, bgmea_10c --> <!-- src: OWNER_GAME_SPEC v2.1 3 (oracle string) -->
- [v] `g2.legend.s2.absorb` Two in three surveyed factories got no price rise from buyers. Your call? <!-- ids: sr_no_price_rise, N14 --> <!-- src: OWNER_GAME_SPEC v2.1 3 (oracle string) -->
- [v] `g2.legend.s3` Living wage (GLWC, 2025): about Tk 25,166 a worker. What would that take? <!-- ids: glwc_sat --> <!-- src: Gate 2 ask 4, Gemini wording, working default taken by Mir's standing rule (Slice 5, 5 Dec) -->
- [v] `g2.button.ask` Ask the buyer to share it <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.absorb` Carry it yourself <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.keep` Keep $3.50 <!-- ids: fob_tee --> <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.hold` Hold out for $3.60 <!-- ids: fob_ask_tk, bgmea_10c --> <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.hold.absorb` Ask for $3.60 after all <!-- ids: fob_ask_tk, bgmea_10c --> <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.cut` Take 3 cents off: $3.47 <!-- ids: fob_tee, buyer_cut_3c, fob_cut_tk --> <!-- src: OWNER_GAME_SPEC v2.1 3; TR-15 -->
- [v] `g2.button.law` Stay at Tk 17,000 <!-- ids: wage_g4 --> <!-- src: OWNER_GAME_SPEC v2.1 3 (id law is internal only) -->
- [v] `g2.button.alone` Pay a living wage alone <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.buyer` Take the sum to the buyer <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.button.again` Start again <!-- src: OWNER_GAME_SPEC v2.1 3 -->
- [v] `g2.ui.go` Go with this <!-- src: ELEVATION 5 -->
- [v] `g2.ui.if` If chosen: {readout} <!-- ids: var:readout=r.* of the previewed Snap --> <!-- src: ELEVATION 5 -->
- [v] `g2.ui.inspect_cue` See shirt shares <!-- src: R11 a5 (Gemini), reworded by R14 r14-12 (session 11; was "Tap stack · shares", device-neutral and shorter); our own UI copy, not Zyma's: for Mir's read-through -->
- [v] `g2.ui.inspect_close` Close share note <!-- src: R11 a5 (Gemini), reworded by R14 (session 11; was "Hide share note"); aria-label of the 44 px close button; our own UI copy: for Mir's read-through -->
- [v] `g2.ui.asking` Asking $3.60 <!-- ids: fob_ask_tk, bgmea_10c, fob_tee --> <!-- src: ELEVATION 5 (transient, not live) -->
- [v] `r.min` {price} · +~4-23¢ from Tk 12,500 <!-- ids: raise_cost_range, wage_old, var:price=fob_tee or fob_tee - buyer_cut_3c --> <!-- src: OWNER_GAME_SPEC v2.1 5 (hyphen for the oracle's en dash) -->
- [v] `r.living` {price} · +~7-36¢ on top of Tk 17,000 <!-- ids: glwc_sat_step_factory, wage_g4, var:price=fob_tee or fob_tee - buyer_cut_3c --> <!-- src: OWNER_GAME_SPEC v2.1 5 -->
- [v] `r.ask` {price} · asked: +~7-36¢ on top of Tk 17,000 <!-- ids: glwc_sat_step_factory, wage_g4, var:price=fob_tee or fob_tee - buyer_cut_3c --> <!-- src: OWNER_GAME_SPEC v2.1 5 -->
- [x] `r.min.sr` Price {price} a shirt. The new minimum adds about 4 to 23 US cents a shirt, counted from Tk 12,500. <!-- ids: raise_cost_range, wage_old --> <!-- src: copy (screen-reader text of the readout) -->
- [x] `r.living.sr` Price {price} a shirt. A living wage would add about 7 to 36 US cents a shirt on top of Tk 17,000. <!-- ids: glwc_sat_step_factory, wage_g4 --> <!-- src: copy (screen-reader text of the readout) -->
- [x] `r.ask.sr` Price {price} a shirt. Kabir has asked the buyer for about 7 to 36 US cents more a shirt, on top of Tk 17,000. <!-- ids: glwc_sat_step_factory, wage_g4 --> <!-- src: copy (screen-reader text of the readout) -->
- [v] `g2.meter.tag.margins` Reported margins <!-- ids: margin_ceo, margin_2024 --> <!-- src: OWNER_GAME_SPEC v2.1 5 -->
- [v] `g2.meter.tag.min` Minimum, from Tk 12,500 <!-- ids: raise_pct_fob_g4, wage_old --> <!-- src: OWNER_GAME_SPEC v2.1 5 -->
- [v] `g2.meter.tag.living` Living wage, from Tk 12,500 <!-- ids: glwc_pct_fob_cum, wage_old --> <!-- src: OWNER_GAME_SPEC v2.1 5 -->
- [v] `g2.meter.axis.lo` 0 <!-- ids: oracle:METER_MAX --> <!-- src: OWNER_GAME_SPEC v2.1 5 (a scale end) -->
- [v] `g2.meter.axis.hi` 20% <!-- ids: oracle:METER_MAX --> <!-- src: OWNER_GAME_SPEC v2.1 5 (a scale end, not data) -->
- [v] `g2.caption.meter_title` The raise and the margins factories report (share of the factory price) <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.margins` Reported margins: 2-3% (one factory chief, to Reuters) to 7.34% (2024, STITCH/BRAC University study, via The Daily Star). The basis of each is not stated. <!-- ids: margin_ceo, margin_2024 --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string; RT-14) -->
- [v] `g2.caption.N12` What the new minimum adds, from Tk 12,500 (the wage when those margins were reported): about 1% to 6.5% <!-- ids: N12, raise_pct_fob_g4, wage_old --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.N13` What a living wage would add, also from Tk 12,500: about 3% to 17% <!-- ids: N13, glwc_pct_fob_cum, wage_old --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.footnote` The margins' bases are not published and are not like for like. These are reported figures, not Kabir's. <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.shares` Shares of the factory price: materials 75-80%, wages 12-15% (BGMEA, via Daily Waadaa). Kabir is a composite; the $3.47 price is a game option, illustrative. <!-- ids: share_materials, share_bgmea, buyer_cut_3c --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.F1` The new minimum (a board recommendation, effective 1 December; the gazette is pending) raises all four grades. For a factory of 300 workers that is at least Tk 13.5 lakh more a month. Per shirt, from Tk 12,500, it is roughly 4 to 23 US cents (about Tk 5 to Tk 28), depending on whose pay you count; BGMEA puts it at about 10 cents. Once gazetted, the minimum wage is the law. <!-- ids: wage_g4, wage_old, factory300_min, raise_cost_range, raise_cost_tk, bgmea_10c, N09 --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string; R2-4 open) -->
- [v] `g2.caption.F2` Kabir can ask for 10 cents more a shirt, the industry's own estimate: $3.60. If he asks, the buyer says no. Two in three (67.11%) surveyed factories reported no price increase from buyers (STITCH Consortium/BRAC University survey, via The Daily Star, 23 Nov 2026). One US buyer asked one factory for 3 cents off (Reuters, 4 Nov 2026): $3.47. $3.50 is our estimate from a Daily Star market survey (Nov 2026). <!-- ids: bgmea_10c, fob_ask_tk, sr_no_price_rise, buyer_cut_3c, fob_tee --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string) -->
- [v] `g2.caption.F3` The Global Living Wage Coalition (GLWC) puts a living wage around Dhaka at about Tk 25,166 a worker (2025 estimate). On top of Tk 17,000, at the factory price, that is about 7 to 36 US cents (about Tk 8 to Tk 45) a shirt. Separately, workers' representatives proposed Tk 32,000 to the wage board. <!-- ids: demand_opening, glwc_sat, glwc_sat_step_factory, glwc_sat_step_tk, wage_g4, N15, N11 --> <!-- src: OWNER_GAME_SPEC v2.1 5 (oracle string; data flag D1) -->
- [v] `g2.chip.materials` Materials <!-- ids: share_materials --> <!-- src: ELEVATION 5 -->
- [v] `g2.chip.wages` Wages <!-- ids: share_bgmea --> <!-- src: ELEVATION 5 -->
- [v] `g2.chip.other` Everything else <!-- src: ELEVATION 5 -->
- [v] `g2.inspect.materials` Materials: 75-80% of the factory price (BGMEA, via Daily Waadaa) <!-- ids: share_materials --> <!-- src: verified-numbers.json, share_materials (data flag D7) -->
- [v] `g2.inspect.wages` Wages: 12-15% of the factory price (BGMEA, via Daily Waadaa) <!-- ids: share_bgmea --> <!-- src: verified-numbers.json, share_bgmea (not said whether before or after the raise) -->
- [v] `g2.inspect.other` Everything else, including the factory's margin <!-- src: verified-numbers.json, share_materials caveat; no percentage printed -->
- [v] `g2.end.E1.title` Tk 17,000, on time <!-- ids: wage_g4 --> <!-- src: OWNER_GAME_SPEC v2.1 6 (RT-2) -->
- [v] `g2.end.E1.body` The factory pays Tk 17,000 on time. A living wage around Dhaka is about Tk 25,166 a worker (GLWC, 2025 estimate). The difference stays with workers' families, like Zorina's. <!-- ids: wage_g4, glwc_sat --> <!-- src: OWNER_GAME_SPEC v2.1 6 E1 -->
- [v] `g2.end.E2.title` Alone <!-- src: OWNER_GAME_SPEC v2.1 6 -->
- [v] `g2.end.E2.body` Kabir would pay about Tk 25,166 a worker (GLWC, 2025 estimate). That would take up far more of the margins factories report. The game does not say what would follow. <!-- ids: glwc_sat, glwc_pct_fob_cum, margin_2024 --> <!-- src: OWNER_GAME_SPEC v2.1 6 E2; main-story-draft.md P24 as edited (Z9) -->
- [v] `g2.end.E3.title` The ask <!-- src: OWNER_GAME_SPEC v2.1 6 -->
- [v] `g2.end.E3.body` Kabir takes the living-wage sum to the buyer. Two in three surveyed factories got no price increase from buyers. This buyer has not answered yet. <!-- ids: sr_no_price_rise, N14 --> <!-- src: OWNER_GAME_SPEC v2.1 6 E3 -->
- [v] `g2.carried.head` Who carried the raise? <!-- src: OWNER_GAME_SPEC v2.1 1; ELEVATION 5 -->
- [v] `g2.party.factory` Factory <!-- src: ELEVATION 5 -->
- [v] `g2.party.workers` Workers <!-- src: ELEVATION 5 -->
- [v] `g2.party.buyer` Buyer <!-- src: ELEVATION 5 -->
- [v] `cf.asked` Asked the buyer to share the new minimum. The buyer said no. <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cf.absorb` Carried the new minimum. <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cf.hold` Held out for $3.60. <!-- ids: fob_ask_tk --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cf.cut` Took 3 cents off the price, $3.47. <!-- ids: buyer_cut_3c, fob_tee --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cf.living` Would pay the living wage itself: about 7 to 36 US cents (Tk 8 to Tk 45) more a shirt, on top of Tk 17,000, at the factory price. <!-- ids: glwc_sat_step_factory, glwc_sat_step_tk, wage_g4 --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cw.law` Paid Tk 17,000 a worker, against about Tk 25,166 for a living wage (GLWC, 2025 estimate). <!-- ids: wage_g4, glwc_sat --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cw.living` Would be paid about Tk 25,166 a worker (GLWC, 2025 estimate). <!-- ids: glwc_sat --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cw.wait` Stay at Tk 17,000 while the buyer decides. <!-- ids: wage_g4 --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cb.same` Pays the same $3.50. <!-- ids: fob_tee --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cb.less` Pays $3.47, 3 cents less. <!-- ids: buyer_cut_3c, fob_tee --> <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `cb.ask` Has the living-wage sum on the table. No answer yet. <!-- src: OWNER_GAME_SPEC v2.1 6 (oracle string) -->
- [v] `g2.counter.price` price <!-- src: Claude's draft (session 14), Task 7: the one-word label beside Game 2's counter (the price of a shirt); Mir rewrites -->
- [v] `g2.s1.line` Payroll office. Who carries the new minimum? <!-- src: Claude's draft (session 14), Task 7: the stop line of the sketch game (7 words); Mir rewrites -->
- [v] `g2.s2.line` The buyer's call. What happens to the price? <!-- src: Claude's draft (session 14), Task 7: the stop line of the sketch game (8 words); Mir rewrites -->
- [v] `g2.s3.line` Evening on the floor. What would a living wage take? <!-- src: Claude's draft (session 14), Task 7: the stop line of the sketch game (10 words); Mir rewrites -->
- [v] `g2.s4.line` Night at the gate. Who carried the raise? <!-- src: Claude's draft (session 14), Task 7: the stop line of the sketch game (8 words); the end text answers it; Mir rewrites -->
- [v] `g2.sk.cw.law` Paid Tk 17,000 a worker, against about Tk 25,166 for a living wage. <!-- ids: wage_g4, glwc_sat --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's end text: `cw.law` with the bracketed source removed, same figures; Mir rewrites -->
- [v] `g2.sk.cw.living` Would be paid about Tk 25,166 a worker. <!-- ids: glwc_sat --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's end text: `cw.living` with the bracketed source removed, same figures; Mir rewrites -->
- [v] `g2.sk.opt.payroll.ask` Ask the buyer <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.ask`; Mir rewrites -->
- [v] `g2.sk.opt.payroll.absorb` Carry it yourself <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.absorb`; Mir rewrites -->
- [v] `g2.sk.opt.buyer.keep` Keep $3.50 <!-- ids: fob_tee --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.keep`; Mir rewrites -->
- [v] `g2.sk.opt.buyer.hold` Hold out for $3.60 <!-- ids: fob_ask_tk, bgmea_10c --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.hold`; Mir rewrites -->
- [v] `g2.sk.opt.buyer.hold.absorb` After all, ask $3.60 <!-- ids: fob_ask_tk, bgmea_10c --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.hold.absorb`; reworded in Task 8 (Claude's draft, session 14: the price now ends the label, so it splits off like the other tags; "Ask $3.60 after all" would not split); Mir rewrites -->
- [v] `g2.sk.opt.buyer.cut` Take 3 cents off: $3.47 <!-- ids: fob_tee, buyer_cut_3c, fob_cut_tk --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.cut`; Mir rewrites -->
- [v] `g2.sk.opt.gate.law` Stay at Tk 17,000 <!-- ids: wage_g4 --> <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.law`; Mir rewrites -->
- [v] `g2.sk.opt.gate.alone` Pay it alone <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.alone`; Mir rewrites -->
- [v] `g2.sk.opt.gate.buyer` Go to the buyer <!-- src: Claude's draft (session 14), Task 7: the sketch game's tag label (4 words or fewer before the price): shortened from `g2.button.buyer`; Mir rewrites -->
- [v] `g2.handover` How much would a higher wage add to each shirt? It depends on how you count labour. The chart below shows both. <!-- src: OWNER_GAME_SPEC v2.1 6 (hand-over) -->
- [v] `g2.end.try` Try other choices <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.head` Who carried the raise? <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.row.payroll` The raise <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.row.buyer` The price <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.row.gate` A living wage <!-- src: ELEVATION 5 -->
- [v] `g2.pill.payroll.ask` Ask the buyer <!-- src: ELEVATION 5 -->
- [v] `g2.pill.payroll.absorb` Carry it <!-- src: ELEVATION 5 -->
- [v] `g2.pill.buyer.keep` $3.50 <!-- ids: fob_tee --> <!-- src: ELEVATION 5 -->
- [v] `g2.pill.buyer.hold` Hold out for $3.60 <!-- ids: fob_ask_tk --> <!-- src: ELEVATION 5 -->
- [v] `g2.pill.buyer.cut` $3.47 <!-- ids: fob_tee, buyer_cut_3c --> <!-- src: ELEVATION 5 -->
- [v] `g2.pill.gate.law` Stay at Tk 17,000 <!-- ids: wage_g4 --> <!-- src: ELEVATION 5 -->
- [v] `g2.pill.gate.alone` Pay it alone <!-- src: ELEVATION 5 -->
- [v] `g2.pill.gate.buyer` Take it to the buyer <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.note` In this game the buyer says no whenever Kabir asks. Two in three surveyed factories got no price increase (STITCH/BRAC University, via The Daily Star). <!-- ids: sr_no_price_rise, N14 --> <!-- src: ELEVATION 5 -->
- [v] `g2.sheet.status` {readout}. {ending} <!-- ids: var:readout=r.*, var:ending=g2.end.*.title --> <!-- src: copy (one live update per toggle) -->
- [v] `g2.nojs.note` This game needs JavaScript. Here is Kabir's game with the first choice at every stop. <!-- src: OWNER_GAME_SPEC v2.1 8 (no JS) -->

## 5. Shared controls, sound, haptics and screen-reader text

Sound is off by default, a 44 px toggle with `aria-pressed` (GATE2 / ELEVATION call 5). Haptics are light ticks, feature-detected, off under reduced motion, with no visible control unless Gate 2 takes call 4's alternative (then `ui.haptics` sits beside `ui.sound`). Canvases and SVG pictures are `aria-hidden`; every fact is in HTML.

- [v] `ui.back` Back <!-- src: GAME_SPEC 10 -->
- [v] `ui.sheet.close` Close <!-- src: ELEVATION 5 -->
- [v] `ui.sound` Sound <!-- src: ELEVATION 5 (aria-pressed; off by default; GATE2 call 5) -->
- [x] `ui.haptics` Vibration <!-- src: ELEVATION 8 call 4 alternative only (opt-in with sound); unused if light ticks stay on by default -->
- [x] `ui.loading` Loading the game <!-- src: copy (aria-busy text while three loads) -->
- [x] `g1.stage.aria` Game: A month on Tk 17,000 <!-- ids: wage_g4 --> <!-- src: copy (region label) -->
- [x] `g2.stage.aria` Game: The factory owner's calculations <!-- src: copy (region label) -->
- [x] `g1.sheet.aria` What this month asks of her: change any choice <!-- src: copy (dialog label) -->
- [x] `g2.sheet.aria` Who carried the raise: change any choice <!-- src: copy (dialog label) -->
- [x] `g2.chips.aria` Show one layer of the shirt's price <!-- src: copy (group label of the three chips) -->
- [x] `close.aria` Her pay, Tk 17,000, as 17 notes of Tk 1,000. The month needs {total}. Already going without: {ww}. <!-- ids: wage_g4, var:total=last Game 1 Snap, var:ww=ww.* list --> <!-- src: copy (role img label of the close notes) -->

## 6. Charts

Titles are findings (CHARTS call 4); the reporter's chart markers are the fallback titles: "What Tk 17,000 covers", "The cost of living against the proposed RMG wage", "Entry-level minimum wages across selected sectors", "How a higher wage changes the estimated cost of a T-shirt". Chart 3's 27-row table takes sector names from the json `name` fields (minus "Minimum wage: "); Chart 3's tea label and Chart 4's Tk 32,000 lane follow the RT-22 and RT-21 recommendations (GATE2 calls 3 and 2). Never on a chart: a game number, Game 1's Tk 19,250 floor, profit/loss/margin, CPD and GLWC together on Chart 4.

- [v] `c12.title` One wage falls short of every living-wage measure <!-- src: CHARTS.md v2.1 Chart 1+2 (finding title; call 4) -->
- [v] `c12.s1.sub` For a family of four in Dhaka, Tk a month, October 2026 prices <!-- ids: cpd_pl_family, cpd_dl_family --> <!-- src: CHARTS.md v2.1 step 1 -->
- [v] `c12.s1.axis` Tk thousand <!-- src: CHARTS.md v2.1 step 1 -->
- [v] `c12.row.one` One wage, Tk 17,000 <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 -->
- [v] `c12.row.two` Two wages, Tk 34,000 <!-- ids: cov_pl_2, gap_dl_2, wage_2earn --> <!-- src: verified-numbers.json, cov_pl_2, gap_dl_2 (basis 34,000) -->
- [v] `c12.row.pl` Poverty line, family of four (CPD), Tk 29,353 <!-- ids: cpd_pl_family --> <!-- src: verified-numbers.json, cpd_pl_family -->
- [v] `c12.row.dl` Decent life, family of four (CPD), Tk 38,243 <!-- ids: cpd_dl_family --> <!-- src: verified-numbers.json, cpd_dl_family (Z4) -->
- [v] `c12.end.pl` about 58% covered <!-- ids: cov_pl_1 --> <!-- src: verified-numbers.json, cov_pl_1 (the key figure; card 1 only) -->
- [v] `c12.ann1` Two wages clear the poverty line but miss a decent life by about Tk 4,250. <!-- ids: cov_pl_2, gap_dl_2 --> <!-- src: verified-numbers.json, cov_pl_2, gap_dl_2 -->
- [v] `c12.s2.sub` Tk a month; each row's basis is named <!-- src: CHARTS.md v2.1 step 2 (RT-11) -->
- [v] `c12.chip.food` Food only, family of four <!-- src: CHARTS.md v2.1 shared grammar -->
- [v] `c12.chip.worker` Per worker <!-- src: CHARTS.md v2.1 shared grammar -->
- [v] `c12.chip.ours` Our calculation <!-- src: CHARTS.md v2.1 shared grammar -->
- [v] `c12.row.wfp` WFP food basket, ~Tk 11,472 <!-- ids: wfp_family, wfp_pp --> <!-- src: verified-numbers.json, wfp_family -->
- [v] `c12.mark.wfp` food only <!-- src: CHARTS.md v2.1 step 2 -->
- [v] `c12.row.diet` Healthy diet for four, ~Tk 19,200, our calculation <!-- ids: fao_family --> <!-- src: verified-numbers.json, fao_family (RT-11) -->
- [v] `c12.row.glwc_sat` GLWC satellite cities, Tk 25,166 <!-- ids: glwc_sat --> <!-- src: verified-numbers.json, glwc_sat -->
- [v] `c12.row.glwc_dhaka` GLWC Dhaka city, Tk 30,459 <!-- ids: glwc_dhaka --> <!-- src: verified-numbers.json, glwc_dhaka -->
- [v] `c12.lab.glwc` 2025 estimate, per worker <!-- ids: glwc_sat, glwc_dhaka --> <!-- src: verified-numbers.json, glwc_sat caveat (Z13) -->
- [v] `c12.ann2` Tk 17,000 covers the food basket on paper, but no living-wage benchmark. <!-- ids: wage_g4, wfp_cov, glwc_sat_cov, glwc_dhaka_cov --> <!-- src: verified-numbers.json, wfp_cov, glwc_sat_cov, glwc_dhaka_cov -->
- [v] `c12.lad.wage` One wage <!-- src: Claude's draft (session 14), Task 9a: the gold marker on the ladder (the Tk 17,000 wage); number shown from wage_g4; Mir rewrites -->
- [v] `c12.lad.wage2` Two wages <!-- src: Claude's draft (session 14), Task 9a: the second marker, lit on the decent-life card (two earners); number from wage_2earn; Mir rewrites -->
- [v] `c12.lad.pl` Poverty line <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.pl (CPD poverty line); Mir rewrites -->
- [v] `c12.lad.dl` Decent life <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.dl (CPD decent life); Mir rewrites -->
- [v] `c12.lad.wfp` Food basket <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.wfp (WFP food basket); Mir rewrites -->
- [v] `c12.lad.diet` Healthy diet <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.diet (our healthy-diet calculation; the value carries the ~); Mir rewrites -->
- [v] `c12.lad.sat` Living wage, satellite cities <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.glwc_sat (GLWC satellite cities); Mir rewrites -->
- [v] `c12.lad.dhaka` Living wage, Dhaka <!-- src: Claude's draft (session 14), Task 9a: short ladder name of c12.row.glwc_dhaka (GLWC Dhaka city); Mir rewrites -->
- [v] `c12.lad.short` ~{gap} short <!-- src: Claude's draft (session 14), Task 9a: the bracket text on the ladder; {gap} = measure minus the wage (wage minus measure for none), computed by gen.py from the ids and rounded to the nearest Tk 50; the ~ marks the rounding (the reporter writes 'about Tk 4,250'; the ladder needs the shorter form to fit a phone); Mir rewrites -->
- [v] `c12.lad.short2` Two wages: ~{gap} short <!-- src: Claude's draft (session 14), Task 9a: the bracket text on the decent-life tick: from two wages (wage_2earn) to cpd_dl_family, the gap_dl_2 figure rounded to Tk 50; Mir rewrites -->
- [v] `c12.lad.spare` ~{gap} to spare <!-- src: Claude's draft (session 14), Task 9a: the bracket text for the food basket, which Tk 17,000 clears (an estimate, ~): wage minus wfp_family, rounded to Tk 50; Mir rewrites -->
- [v] `c12.lad.hl` A family of four <!-- src: Claude's draft (session 14), Task 9a: foot label under the left column of the ladder (household measures); Mir rewrites -->
- [v] `c12.lad.hr` Per worker <!-- src: Claude's draft (session 14), Task 9a: foot label under the right column (per-worker figures); Mir rewrites -->
- [v] `c12.lad.unit` Tk thousand a month <!-- src: Claude's draft (session 14), Task 9a: foot label of the ladder's scale; Mir rewrites -->
- [x] `c12.tip.wfp` 4 × Tk 2,868 a person (WFP market monitor, June 2026). Tk 17,000 covers about 148%. <!-- ids: wfp_pp, wfp_family, wfp_cov --> <!-- src: verified-numbers.json, wfp_pp, wfp_cov -->
- [x] `c12.tip.diet` About Tk 160 a person a day × 4 × 30 days, 2025 prices: our calculation from a Daily Star conversion of an FAO figure. Tk 17,000 covers about 89%. <!-- ids: fao_pp_day, fao_family, fao_cov --> <!-- src: verified-numbers.json, fao_pp_day, fao_family, fao_cov -->
- [x] `c12.tip.glwc_sat` Global Living Wage Coalition, 2025 estimate. Per worker, assuming 1.58 earners in a family of four. Tk 17,000 covers about 68%. <!-- ids: glwc_sat, glwc_sat_cov, cpd_earners --> <!-- src: verified-numbers.json, glwc_sat, glwc_sat_cov (RT-15) -->
- [x] `c12.tip.glwc_dhaka` Global Living Wage Coalition, 2025 estimate. Per worker, assuming 1.58 earners in a family of four. Tk 17,000 covers about 56%. <!-- ids: glwc_dhaka, glwc_dhaka_cov, cpd_earners --> <!-- src: verified-numbers.json, glwc_dhaka, glwc_dhaka_cov (RT-15) -->
- [x] `c12.tip.pl` CPD's poverty line for four in Dhaka, October 2026 prices: Tk 7,338 a person × 4. <!-- ids: cpd_pl_family, cpd_pl_pp --> <!-- src: verified-numbers.json, cpd_pl_pp -->
- [x] `c12.tip.dl` CPD's cost of a basic but decent life for four, October 2026 prices. CPD's Tk 24,204 per earner assumes 1.58 earners. <!-- ids: cpd_dl_family, cpd_range_high --> <!-- src: verified-numbers.json, cpd_dl_family, cpd_range_high (RT-15) -->
- [x] `c12.note` Sources: CPD, 18 Nov 2026; WFP market monitor, June 2026 (Tk 2,868 a person; Tk 11,472 is our times four); GLWC, 2025 estimates. The ~Tk 19,200 healthy diet is our calculation from a Daily Star conversion of an FAO figure. CPD's and GLWC's per-worker figures assume 1.58 earners in a family of four. <!-- ids: cpd_pl_family, wfp_pp, wfp_family, glwc_sat, fao_family, cpd_earners --> <!-- src: CHARTS.md v2.1 source note -->
- [x] `c12.alt` A ladder of living-wage measures in Tk a month, with the Tk 17,000 wage as a gold marker. For a family of four, one wage of Tk 17,000 covers about 58% of CPD's Tk 29,353 poverty line; two wages pass it but stop about Tk 4,250 short of CPD's Tk 38,243 decent-life cost. Tk 17,000 clears the ~Tk 11,472 food basket for four and falls short of GLWC's 2025 estimates of Tk 25,166 and Tk 30,459 a month per worker. <!-- ids: cov_pl_1, cpd_pl_family, gap_dl_2, cpd_dl_family, wfp_family, glwc_sat, glwc_dhaka --> <!-- src: CHARTS.md v2.1 alt (TR-7); session 14 Task 9a: the first sentence now describes the ladder instead of gold notes (Claude's draft; Mir rewrites) -->
- [x] `c12.tbl.col1` Yardstick <!-- src: copy -->
- [x] `c12.tbl.col2` Tk a month <!-- src: copy -->
- [x] `c12.tbl.col3` Basis <!-- src: copy -->
- [x] `c12.tbl.col4` Source <!-- src: copy -->
- [v] `c3.title` At Tk 17,000, garment workers would rank third of 27 sectors <!-- ids: wage_g4, rmg_rank, sector_count --> <!-- src: CHARTS.md v2.1 Chart 3 -->
- [v] `c3.sub` Entry-level legal minimum, Tk per worker a month: the rate set, not what is paid <!-- src: CHARTS.md v2.1 Chart 3 -->
- [v] `c3.row.S001` Tannery <!-- ids: sector_S001 --> <!-- src: verified-numbers.json, sector_S001 -->
- [v] `c3.row.S002` Sawmills <!-- ids: sector_S002 --> <!-- src: verified-numbers.json, sector_S002 -->
- [v] `c3.row.rmg` Garments (RMG) <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 -->
- [v] `c3.row.S003` Construction and wood <!-- ids: sector_S003 --> <!-- src: verified-numbers.json, sector_S003 -->
- [v] `c3.row.S004` Ship-breaking <!-- ids: sector_S004 --> <!-- src: verified-numbers.json, sector_S004 -->
- [v] `c3.row.S005` Pharmaceuticals <!-- ids: sector_S005 --> <!-- src: verified-numbers.json, sector_S005 -->
- [v] `c3.row.S006` Cold storage <!-- ids: sector_S006 --> <!-- src: verified-numbers.json, sector_S006 -->
- [v] `c3.row.S007` Hotels and restaurants <!-- ids: sector_S007 --> <!-- src: verified-numbers.json, sector_S007 -->
- [v] `c3.row.S008` Rubber <!-- ids: sector_S008 --> <!-- src: verified-numbers.json, sector_S008 -->
- [v] `c3.row.S009` Hosiery <!-- ids: sector_S009 --> <!-- src: verified-numbers.json, sector_S009 -->
- [v] `c3.chip.rmg` Proposed, not yet gazetted <!-- ids: wage_g4 --> <!-- src: verified-numbers.json, wage_g4 caveat -->
- [v] `c3.guide` Tk 12,500, the old garment minimum <!-- ids: wage_old --> <!-- src: verified-numbers.json, wage_old -->
- [v] `c3.ann1` Garments would rank third of the 27 sectors we compared. <!-- ids: rmg_rank, sector_count --> <!-- src: verified-numbers.json, rmg_rank -->
- [v] `c3.ann2` At Tk 12,500 they ranked 10th. <!-- ids: rmg_rank_old, wage_old --> <!-- src: verified-numbers.json, rmg_rank_old -->
- [v] `c3.rug.label` 17 other sectors <!-- ids: sector_count --> <!-- src: CHARTS.md v2.1 Chart 3 tail (S010 to S026) -->
- [v] `c3.rug.hi` Leather goods Tk 11,900 <!-- ids: sector_S010 --> <!-- src: verified-numbers.json, sector_S010 -->
- [v] `c3.rug.lo` Tea gardens: Tk 170 a day <!-- ids: sector_S026, sector_tea_month --> <!-- src: verified-numbers.json, sector_S026 (GATE2 call 3, RT-22 recommendation) -->
- [x] `c3.tip.tea` Tk 170 a day; plotted at ~Tk 4,420, a 26-day month, our illustration <!-- ids: sector_S026, sector_tea_month --> <!-- src: verified-numbers.json, sector_tea_month -->
- [v] `c3.note.wfp` 12 of the 27 minimums, the old garment one included, buy WFP's ~Tk 11,472 food basket for four, on paper. <!-- ids: sectors_clear_wfp, wfp_family --> <!-- src: verified-numbers.json, sectors_clear_wfp, wfp_family -->
- [x] `c3.source` Source: Minimum Wage Board gazettes, 2018-2026, compiled by The Daily Star. Lowest regular grade, highest area tier. <!-- ids: rmg_rank --> <!-- src: verified-numbers.json, rmg_rank caveat (gazettes dated 2018-2026) -->
- [x] `c3.alt` Sector minimum wages, highest first: tannery Tk 18,001, sawmills Tk 17,900, then garments at the proposed Tk 17,000, third of 27; at Tk 12,500 garments ranked tenth. <!-- ids: sector_S001, sector_S002, wage_g4, rmg_rank, rmg_rank_old, wage_old --> <!-- src: CHARTS.md v2.1 alt -->
- [x] `c3.tbl.col1` Sector <!-- src: copy -->
- [x] `c3.tbl.col2` Entry wage, Tk a month <!-- src: copy -->
- [x] `c3.tbl.col3` Note <!-- src: copy -->
- [v] `c4.title` A living wage would add about 8 to 46 cents to a US T-shirt, depending on what you count <!-- ids: glwc_sat_shelf --> <!-- src: CHARTS.md v2.1 Chart 4 (RT-5) -->
- [v] `c4.sub` From Tk 17,000 to Tk 25,166: US cents added to a shirt that leaves the factory at $3.50 and sells for $10, landed in the US, duty included, if buyers pay the full cost. Estimates. <!-- ids: wage_g4, glwc_sat, fob_tee, shelf_example, glwc_sat_shelf --> <!-- src: CHARTS.md v2.1 Chart 4 sub (RT-5) -->
- [v] `c4.axis.head` Tk 17,000, the proposed minimum <!-- ids: wage_g4 --> <!-- src: CHARTS.md v2.1 Chart 4 axis -->
- [v] `c4.axis.unit` US cents added per shirt <!-- src: CHARTS.md v2.1 Chart 4 axis -->
- [v] `c4.axis.note` Up to about $1 with the retailer's mark-up <!-- ids: glwc_sat_shelf_markup --> <!-- src: verified-numbers.json, glwc_sat_shelf_markup (upper bound) -->
- [v] `c4.lane1` Tk 25,166, living wage around Dhaka (GLWC, 2025 estimate) <!-- ids: glwc_sat --> <!-- src: verified-numbers.json, glwc_sat -->
- [v] `c4.row.m1` Sewing time only <!-- src: CHARTS.md v2.1 Chart 4 -->
- [v] `c4.row.m2` The whole wage bill <!-- src: CHARTS.md v2.1 Chart 4 -->
- [v] `c4.val1.m1` ~8¢ <!-- ids: glwc_sat_shelf --> <!-- src: verified-numbers.json, glwc_sat_shelf (low) -->
- [v] `c4.val1.m2` ~35 to ~46¢ <!-- ids: glwc_sat_shelf, owner_ladder, glwc_sat_shelf_m2lo --> <!-- src: verified-numbers.json, glwc_sat_shelf (high); owner_ladder M2lo row at 25,166 -->
- [v] `c4.lane2` Tk 32,000, workers' representatives' opening proposal (9 Nov) <!-- ids: demand_opening --> <!-- src: verified-numbers.json, demand_opening (GATE2 call 2, RT-21 recommendation) -->
- [v] `c4.val2.m1` ~15¢ <!-- ids: owner_ladder, owner_ladder_M1_32000 --> <!-- src: verified-numbers.json, owner_ladder M1 row at 32,000 -->
- [v] `c4.val2.m2` ~64 to ~84¢ <!-- ids: owner_ladder, owner_ladder_M2lo_32000, owner_ladder_M2hi_32000 --> <!-- src: verified-numbers.json, owner_ladder M2lo and M2hi rows at 32,000 -->
- [v] `c4.ann1` Counted by sewing time, about 8 cents; by the whole wage bill, about 35 to 46. <!-- ids: glwc_sat_shelf, owner_ladder, glwc_sat_shelf_m2lo --> <!-- src: verified-numbers.json, glwc_sat_shelf; owner_ladder -->
- [x] `c4.note` Our estimate, using BGMEA's 12-15% labour share. <!-- ids: share_bgmea --> <!-- src: verified-numbers.json, share_bgmea -->
- [x] `c4.tbl.factory` At the factory, about 7 to 36 cents <!-- ids: glwc_sat_step_factory --> <!-- src: verified-numbers.json, glwc_sat_step_factory -->
- [x] `c4.alt` From Tk 17,000 to Tk 25,166, counting only sewing time adds about 8 US cents to a shirt landed in the US; counting the whole wage bill adds about 35 to 46 cents, if buyers pay the full cost. <!-- ids: wage_g4, glwc_sat, glwc_sat_shelf, owner_ladder, glwc_sat_shelf_m2lo --> <!-- src: CHARTS.md v2.1 alt -->
- [x] `c4.tbl.col1` Wage step <!-- src: copy -->
- [x] `c4.tbl.col2` Counted as <!-- src: copy -->
- [x] `c4.tbl.col3` US cents added per shirt <!-- src: copy -->

## 7. Close and footer

After P29-P31: the caption (`close.caption.played` when the reader played, else `close.caption.default`), then her 17 notes from the last Game 1 state seen (sheet toggles included) with `close.label.*`; no CPD figure beside them. Footer credits follow STORYBOARD 8 call 4 (Mir, 6 Dec 2026, session 11: the footer credits are the only byline).

- [v] `close.caption.played` Her month, as you left it in the game <!-- src: STORYBOARD row 14 (A11; ELEVATION call 8: last state seen) -->
- [v] `close.caption.default` Her month, with the first choice at every stop <!-- src: STORYBOARD row 14 (the reader skipped the game) -->
- [v] `close.label.spent` Spent <!-- src: STORYBOARD 3 item 4 -->
- [v] `close.label.short` No money behind it <!-- src: REDTEAM_2B RT-18 -->
- [v] `close.label.ww` Already going without <!-- src: REDTEAM_2B RT-18 -->
- [v] `ft.credit.reporting` Reporting: Zyma Islam <!-- src: STORYBOARD 8 call 4 -->
- [v] `ft.credit.additional` Additional reporting: Tarek Hossain and Abir Ayon <!-- src: STORYBOARD 8 call 4 -->
- [v] `ft.credit.data` Data: Jahin <!-- src: STORYBOARD 8 call 4 (surname to confirm) -->
- [v] `ft.credit.design` Design and development: Mir Rownak <!-- src: site/source/credits.md -->
- [v] `ft.copy` © 2026 The Daily Star. All rights reserved. <!-- src: site/source/credits.md -->

## 8. Method note (closed .method)

STORYBOARD 9's required content, plus the loan, sectors, landed-cost and Game 2 notes. Tannery and sawmill minimums "widely unpaid" (CHARTS) is cut: no json id or source carries it.

- [x] `method.head` How we did this <!-- src: copy -->
- [x] `method.composites` Zorina and Kabir are composites, not real people. Zorina stands for an entry-grade worker who is the only earner for her parents and younger sister; Kabir for the owner of a 300-worker factory making basic T-shirts. Their stops, shops and choices are illustrative. <!-- ids: factory300_min --> <!-- src: GAME_SPEC 1; OWNER_GAME_SPEC 1 -->
- [x] `method.wage` Tk 17,000 is the gross minimum for the entry grade (Grade 4), recommended by the Minimum Wage Board in a 4-2 vote on 24-25 November 2026, to take effect on 1 December. The draft gazette and a 14-day objection window are pending, and the first payment comes with January 2027 salaries. The higher grades get Tk 19,200 to Tk 21,500. <!-- ids: wage_g4, board_vote, wage_g3, wage_g1 --> <!-- src: verified-numbers.json, wage_g4, board_vote, wage_g3, wage_g1 -->
- [x] `method.game1` Game prices are illustrative, based on Dhaka market reports, Nov 2026, and usually at the high end of each reported range. Rent, about Tk 6,000 for one room, is an estimate that still needs reporting. She walks to work, so there is no transport cost. Winter clothes are a one-off cost, charged in this winter month. <!-- ids: game.price_policy, g:rent, g:transport, g:winter --> <!-- src: verified-numbers.json, game.price_policy; g:rent, g:transport, g:winter rules -->
- [x] `method.food` "Enough food" costs WFP's minimum food basket for four: Tk 2,868 a person a month (June 2026 market monitor) times four, about Tk 11,472. "Less food" is a cheaper basket at TCB's Dhaka prices of 26 Nov 2026 that gives about two-thirds of the daily energy an adult needs. <!-- ids: wfp_pp, wfp_family, g:food_l2, game_kcal_share --> <!-- src: verified-numbers.json, wfp_pp, wfp_family, game_kcal_share; g:food_l2 -->
- [x] `method.floor` Even at the lowest prices we found, rent, cooking gas, electricity, soap and WFP's minimum food basket alone cost about Tk 19,250, more than Tk 17,000, before any medicine, schooling or phone. The game's cheapest months balance only by cutting food below that basket and dropping her father's medicine and tests. <!-- ids: N06b, game_floor_wfp, wfp_family, wage_g4, game_e4_left --> <!-- src: verified-numbers.json, claims N06b; game_e4_left caveat -->
- [x] `method.loan` No source gives the samity loan's terms, so it is illustrative. She borrows exactly the gap and owes that amount rounded up to the next Tk 100, plus interest; we print no rate. <!-- ids: g:loan --> <!-- src: verified-numbers.json, g:loan rule; GAME_SPEC 7 -->
- [x] `method.cpd` CPD's figures (18 November 2026, October 2026 prices) are Tk 29,353 for a family of four in Dhaka to stay above the poverty line, Tk 38,243 for a basic but decent life, and Tk 24,204 per earner, which assumes 1.58 earners in a family of four. The 58%, the two-wage figures and the gaps are our arithmetic; CPD ran no single-earner case. Zorina is her family's only earner, so per-earner and per-worker figures understate what her household needs. <!-- ids: cpd_pl_family, cpd_dl_family, cpd_range_high, cpd_earners, cov_pl_1, cov_pl_2, gap_dl_2 --> <!-- src: verified-numbers.json, cpd_pl_family, cpd_dl_family, cpd_range_high, cov_pl_1 (RT-15) -->
- [x] `method.glwc` The Global Living Wage Coalition's Tk 25,166 is its estimate for the satellite cities around Dhaka, and its Tk 30,459 is for Dhaka city. Both are 2025 estimates per worker, also assuming 1.58 earners in a family of four. <!-- ids: glwc_sat, glwc_dhaka --> <!-- src: verified-numbers.json, glwc_sat, glwc_dhaka -->
- [x] `method.diet` The healthy diet, about Tk 19,200 for four, is our calculation from a Daily Star conversion of an FAO figure: about Tk 160 a person a day, times four, times 30 days, at 2025 prices. <!-- ids: fao_family, fao_pp_day --> <!-- src: verified-numbers.json, fao_family, fao_pp_day -->
- [x] `method.sectors` Sector minimums are entry-level legal rates from Minimum Wage Board gazettes dated 2018 to 2026: the lowest regular grade at the highest area tier (for ship-breaking, Grade 4). Tea gardens pay Tk 170 a day; the ~Tk 4,420 month assumes 26 working days and is our illustration. <!-- ids: sector_S004, sector_S026, sector_tea_month --> <!-- src: verified-numbers.json, sector_S004, sector_S026, sector_tea_month -->
- [x] `method.stitch` The 31% rise in factories' wage costs, the margins of 12.61% (2022) and 7.34% (2024), and the two in three (67.11%) surveyed factories with no price increase from buyers come from a STITCH Consortium/BRAC University study, as reported in The Daily Star's Slow Reads (23 Nov 2026). The margins' bases are not stated. The 2-3% margin is one factory chief's figure, given to Reuters (4 Nov 2026). <!-- ids: sr_wagecost, margin_2022, margin_2024, sr_no_price_rise, margin_ceo --> <!-- src: verified-numbers.json, sr_wagecost, margin_2022, margin_2024, sr_no_price_rise, margin_ceo (RT-14) -->
- [x] `method.shirt` $3.50 is our estimate for a basic 200 GSM cotton T-shirt sold to a US buyer, from a Daily Star market survey (Nov 2026; {{survey details}}); it is at the top of published ranges ($2.20-4.80). Cost shares are from Rajib et al. 2023, scaled to a 200 GSM shirt. "Sewing time only" assumes about 12.5 paid minutes a shirt; "the whole wage bill" uses BGMEA's 12-15% labour share of the factory price. <!-- ids: fob_tee, paid_minutes, share_bgmea --> <!-- src: verified-numbers.json, fob_tee caveat, paid_minutes, share_bgmea (RT-13) -->
- [x] `method.landed` Landed figures add US duty (16.5%, plus a 10% Section 301 tariff that is under court challenge) and customs fees (0.47%) to the extra factory cost, and assume buyers pay the full cost. "Up to about $1" assumes the retailer keeps its usual percentage mark-up, as implied by our $10 example. We use Tk 124.75 to the US dollar (Bangladesh Bank, 26 November 2026). <!-- ids: duty_general, duty_301, fees_pct, landed_mult, glwc_sat_shelf_markup, shelf_markup, shelf_example, meta.exchange_rate --> <!-- src: verified-numbers.json, duty_general, duty_301, fees_pct, landed_mult, shelf_markup; meta exchange rate -->
- [x] `method.game2` Game 2 sets the cost of the raise, as a share of the factory price, beside the margins factories report. Those margins come from different sources, on bases that are not stated, so the game shows no per-shirt figure for what a factory earns. The shares of the price in the cost stack (materials 75-80%, wages 12-15%) are shares of export (FOB) value, which is the price the buyer pays the factory (BGMEA, via Daily Waadaa, 28 Nov 2026). The $3.47 price is a game option; it rests on one US buyer's request to one factory (Reuters, 4 Nov 2026). In the game the buyer says no whenever Kabir asks; two in three surveyed factories got no price increase. <!-- ids: buyer_cut_3c, fob_tee, sr_no_price_rise, raise_pct_fob_g4, margin_2024, margin_ceo --> <!-- src: verified-numbers.json, buyer_cut_3c, raise_pct_fob_g4; OWNER_GAME_SPEC 1 -->
- Task 8 (session 14): gen.py also prints, at the end of the method note, the caveats and sources that left the games, verbatim from their existing keys and unchanged, under the game titles as headings: `g1.title` (`g1.composite`, `g1.prices_note`) and `g2.title` (`g2.composite`, `g2.caption.F1`, `F2`, `F3`, `margins`, `N12` and `N13` as a two-item list, `footnote`, `shares`). The no-JS summaries no longer repeat them.
- Task 9b-1 (session 14): each caveat now prints once. Not printed in the method note any more because `method.composites`, `method.game1`, `method.stitch` and `method.game2` already say it: `g1.composite`, `g1.prices_note`, `g2.composite`, `g2.caption.margins`, `g2.caption.F2` and `g2.caption.shares` (the `g1.title` heading block is gone; all these keys stay in copy.json because the oracles check them; `g1.prices_note` is required by game1_oracle.mjs and `g2.caption.F2` by game2_oracle.json). Wording edits to keep one copy: `method.game2` gained F2's one unique sentence verbatim ("Kabir can ask for 10 cents more a shirt, the industry's own estimate: $3.60."), lost "on bases that are not stated" and "two in three surveyed factories got no price increase"; `method.stitch` lost "The margins' bases are not stated." (`g2.caption.footnote` keeps the one statement of the bases; `method.stitch` keeps the 67.11%). The `g2.title` heading no longer carries an empty `data-ids`.

## 9. SEO and share metadata

Kit template (index.html): `<title>` = headline + " | The Daily Star"; description = the dek (one sentence, 153 characters); OG and Twitter repeat headline and dek; `twitter:site` from the kit. JSON-LD is in copy.json `seo.jsonld` (below). Share image 1200x630 at img/share.jpg plus the kit's 16x9, 4x3 and 1x1 crops.

- [x] `seo.title` Tk 17,000: A wage increase, but can a family make ends meet? | The Daily Star <!-- ids: wage_g4 --> <!-- src: hero.h1 plus the kit suffix (at most 70 characters for the headline) -->
- [x] `seo.description` The wage board has recommended Tk 17,000 a month for entry-level garment workers: follow one worker's month, then a factory owner's sums on each T-shirt. <!-- ids: wage_g4 --> <!-- src: hero.dek (kit: the dek, one sentence, at most 155 characters) -->
- [x] `seo.og_title` Tk 17,000: A wage increase, but can a family make ends meet? <!-- ids: wage_g4 --> <!-- src: hero.h1 -->
- [x] `seo.og_description` The wage board has recommended Tk 17,000 a month for entry-level garment workers: follow one worker's month, then a factory owner's sums on each T-shirt. <!-- ids: wage_g4 --> <!-- src: hero.dek -->
- [x] `seo.twitter_site` @dailystarnews <!-- src: kit index.html -->
- [x] `seo.og_image_alt` Seventeen gold Tk 1,000 notes: a garment worker's Tk 17,000 monthly pay <!-- ids: wage_g4 --> <!-- src: STORYBOARD 3 (the signature); DRAFT until the share card exists -->
- [x] `seo.author` Zyma Islam <!-- src: PLAN D12 -->
- [x] `seo.contributor` Mir Rownak <!-- src: global rule: Mir Rownak credited in metadata -->
- [x] `seo.publisher` The Daily Star <!-- src: global rule -->
- [x] `seo.keywords` minimum wage, garment workers, RMG, Bangladesh, cost of living, living wage, CPD, T-shirt prices <!-- src: copy -->
- [x] `seo.about` Minimum wage; Ready-made garments; Bangladesh <!-- src: copy -->

JSON-LD (`seo.jsonld`; slots in double braces):

```json
{
 "@context": "https://schema.org",
 "@type": "NewsArticle",
 "headline": "Tk 17,000: A wage increase, but can a family make ends meet?",
 "description": "The wage board has recommended Tk 17,000 a month for entry-level garment workers: follow one worker's month, then a factory owner's sums on each T-shirt.",
 "inLanguage": "en",
 "datePublished": "{{YYYY-MM-DD}}",
 "dateModified": "{{YYYY-MM-DD}}",
 "mainEntityOfPage": "{{https://final-url}}",
 "image": [
  "{{https://final-url}}/img/share-16x9.jpg",
  "{{https://final-url}}/img/share-4x3.jpg",
  "{{https://final-url}}/img/share-1x1.jpg"
 ],
 "author": [
  {
   "@type": "Person",
   "name": "Zyma Islam"
  }
 ],
 "contributor": [
  {
   "@type": "Person",
   "name": "Mir Rownak",
   "description": "Design and development"
  },
  {
   "@type": "Person",
   "name": "Jahin",
   "description": "Data"
  },
  {
   "@type": "Person",
   "name": "Tarek Hossain",
   "description": "Additional reporting"
  },
  {
   "@type": "Person",
   "name": "Abir Ayon",
   "description": "Additional reporting"
  }
 ],
 "publisher": {
  "@type": "Organization",
  "name": "The Daily Star",
  "url": "https://www.thedailystar.net",
  "logo": {
   "@type": "ImageObject",
   "url": "{{publisher logo url}}"
  }
 },
 "isAccessibleForFree": true,
 "about": [
  "Minimum wage",
  "Ready-made garments",
  "Bangladesh"
 ],
 "keywords": "minimum wage, garment workers, RMG, Bangladesh, cost of living, living wage, CPD, T-shirt prices"
}
```

## 10. Prices and sources: item labels

Closed details under the receipt. Rows, in this order: g:rent, g:lpg, g:power, g:water, g:soap, g:food_l1, g:food_l1_other, g:food_l2, g:fish, g:insulin, g:meds, g:tests, g:school, g:winter, g:winter_some, g:phone, g:phone_low, g:loan. Columns `g1.sources.col1-4`: the label below; the json `game_value` as "Tk n" ("~" on rent; g:fish uses `src.fish.game`; g:loan uses `src.loan.game`); the json `official_range` (g:loan uses `src.loan.range`: its json range describes the retired flat instalment); the json `source`. g:transport is not a row (she walks; the method note says so). The json `source` cells still hold internal notes ("sources-c.csv P031", "search snippet only"); gen.py needs reader-facing source text before publishing (open question 20).

- [x] `src.item.rent` Rent: one room in a tin-shed home near the factory (estimate) <!-- ids: g:rent --> <!-- src: verified-numbers.json, game.items g:rent item text -->
- [x] `src.item.lpg` Cooking gas: one 12 kg LPG cylinder <!-- ids: g:lpg --> <!-- src: verified-numbers.json, game.items g:lpg item text -->
- [x] `src.item.power` Electricity <!-- ids: g:power --> <!-- src: verified-numbers.json, game.items g:power item text -->
- [x] `src.item.water` Water <!-- ids: g:water --> <!-- src: verified-numbers.json, game.items g:water item text -->
- [x] `src.item.soap` Soap and cleaning <!-- ids: g:soap --> <!-- src: verified-numbers.json, game.items g:soap item text -->
- [x] `src.item.food_l1` Enough food: core items, near WFP's minimum basket <!-- ids: g:food_l1 --> <!-- src: verified-numbers.json, game.items g:food_l1 item text -->
- [x] `src.item.food_l1_other` Enough food: vegetables, fish, sugar, salt, spices and flour (the rest of WFP's basket) <!-- ids: g:food_l1_other --> <!-- src: verified-numbers.json, game.items g:food_l1_other item text -->
- [x] `src.item.food_l2` Less food: a cheaper basket <!-- ids: g:food_l2 --> <!-- src: verified-numbers.json, game.items g:food_l2 item text -->
- [x] `src.item.fish` Fish: 500 g of tilapia or pangas (part of enough food; not added to the total) <!-- ids: g:fish --> <!-- src: verified-numbers.json, game.items g:fish item text -->
- [x] `src.item.insulin` Her father's insulin: one 10 ml vial <!-- ids: g:insulin --> <!-- src: verified-numbers.json, game.items g:insulin item text -->
- [x] `src.item.meds` Her father's other diabetes medicine and glucose strips <!-- ids: g:meds --> <!-- src: verified-numbers.json, game.items g:meds item text -->
- [x] `src.item.tests` Her father's tests (blood, kidney, liver, ECG): a month's share <!-- ids: g:tests --> <!-- src: verified-numbers.json, game.items g:tests item text -->
- [x] `src.item.school` Her sister's school costs: tuition, books, stationery <!-- ids: g:school --> <!-- src: verified-numbers.json, game.items g:school item text -->
- [x] `src.item.winter` Winter clothes for four (one-off) <!-- ids: g:winter --> <!-- src: verified-numbers.json, game.items g:winter item text -->
- [x] `src.item.winter_some` Winter clothes for three, not her own sweater (one-off, estimate) <!-- ids: g:winter_some --> <!-- src: verified-numbers.json, game.items g:winter_some item text -->
- [x] `src.item.phone` Phone: 30-day pack, 40 GB <!-- ids: g:phone --> <!-- src: verified-numbers.json, game.items g:phone item text -->
- [x] `src.item.phone_low` Phone: cheaper 30-day pack, 2 GB and 350 minutes <!-- ids: g:phone_low --> <!-- src: verified-numbers.json, game.items g:phone_low item text -->
- [x] `src.item.loan` Samity loan (illustrative) <!-- ids: g:loan --> <!-- src: verified-numbers.json, game.items g:loan item text -->
- [x] `src.loan.game` The gap; owed rounded up to the next Tk 100, plus interest <!-- ids: g:loan --> <!-- src: verified-numbers.json, g:loan rule; GAME_SPEC 7 -->
- [x] `src.loan.range` No source found for the terms <!-- ids: g:loan --> <!-- src: verified-numbers.json, g:loan source -->
- [x] `src.fish.game` Tk 130 (shown only) <!-- ids: g:fish --> <!-- src: verified-numbers.json, game.items g:fish -->

## 11. Game 2 oracle sync (for Phase 3)

owner_paths.py holds Game 2's DRAFT strings and fails on drift (ELEVATION 3.2: rerun it so `copy_draft` holds the new keys). Of its 43 strings, 40 are unchanged here. Changed:

- `r.min`: oracle "{price} · +~4–23¢ from Tk 12,500" -> COPY v2 "{price} · +~4-23¢ from Tk 12,500" (house rule: no en dash in our copy).
- `r.living`: oracle "{price} · +~7–36¢ on top of Tk 17,000" -> COPY v2 "{price} · +~7-36¢ on top of Tk 17,000" (house rule: no en dash in our copy).
- `r.ask`: oracle "{price} · asked: +~7–36¢ on top of Tk 17,000" -> COPY v2 "{price} · asked: +~7-36¢ on top of Tk 17,000" (house rule: no en dash in our copy).

New Game 2 keys the oracle does not hold yet: the `g2.ui.*`, `g2.chip.*`, `g2.inspect.*`, `g2.sheet.*`, `g2.pill.*`, `g2.party.*`, `g2.end.En.body`, `g2.intro`, `g2.how`, `g2.composite`, `g2.skip`, `g2.nojs.note`, `g2.handover` and `r.*.sr` keys. All pass the never-show and "two in three ... surveyed" scans. Attribution tokens (OWNER_GAME_SPEC 3) are untouched because F1-F3 and the legends are unchanged. No tool or oracle file was edited in 2.12.

## 12. Open copy questions (for Mir; the ones marked Zyma go through Mir)

1. **Dek (Zyma).** `hero.dek` is ours: "The wage board has recommended Tk 17,000 a month for entry-level garment workers: follow one worker's month, then a factory owner's sums on each T-shirt." It doubles as the meta and OG description. Alternative with the shirt cost and its condition in section 2's note.
2. **P10 and P15 wording (Zyma).** Z13 approved the attributions and the real-wage caveat, not exact words. P10 uses parentheses for WFP x4 and the GLWC credit; P15 adds "though it does not say whether that was before or after the December 2023 raise". Alternative for P15: move the real-wage sentence ahead of "Tk 12,500 in 2023" (a reorder, which she would also need to approve).
3. **Byline and credits (Mir, STORYBOARD call 4).** Byline "By Zyma Islam"; footer "Reporting", "Additional reporting: Tarek Hossain and Abir Ayon", "Data: Jahin" (surname?), "Design and development: Mir Rownak". JSON-LD lists all four contributors.
4. **Z16 (Zyma).** P24 "...even more pressure on its margins" -> "those margins". APPLIED (Mir, 3 Dec 2026, on recommendation); Zyma sees it at the publish read-through.
5. **$3.50 survey details (publish blocker).** `method.shirt` has a `{{survey details}}` slot; `factory.caption.fob` credits the Daily Star market survey. Gate 1 decision 8 still owes the write-up.
6. **F1's "Once gazetted, the minimum wage is the law." (R2-4).** Kept: it is conditional, and it is an attribution token. Alternatives: "The minimum wage becomes law once the gazette is issued." or drop it (then remove the token from the oracle list). On publication day recheck the gazette; if it is out, drop "Recommended" (`g2.legend.s1`), "recommended by the wage board" (`rc.wage`), "Proposed, not yet gazetted" (`c3.chip.rmg`), the dek's "has recommended" and F1's pending clause.
7. **Game 1 endings (GATE2 calls 8, 10).** Applied as recommended: E2 "The month needs {total}. Her pay is Tk 17,000. {short} has no money behind it.", E3 likewise, E4 "They reach the end of the month without borrowing, but only by going without.", list head "Already going without". Alternatives (v2.1 DRAFT): E2 "Her hands are empty. The four of them are {short} short.", E3 "Even after eating less, they are {short} short.", E4 "They get through the month, but only by going without.", head "Gone without". RT-20's "father's care first when father_all" is a list-order rule for the view and oracle, not copy.
8. **The lender (GATE2 call 11).** Applied: legend "A samity, a local lending group. Borrow the gap?" and `g1.loan_note` "The samity loan is illustrative: a loan from a local lending group; terms vary." Alternative: "samity" alone.
9. **`bal.borrowed` (GATE2 call 14).** Shortened to one line, "Owes {owed} plus interest" (Tk 10,600 at most: 28 characters). The borrowed sum is in `end.E1` and `rc.borrowed`. Alternative: the spec's "{borrowed} borrowed, {owed} owed plus interest" on two lines.
10. **Game 2 refusal and gate (GATE2 calls 15, 16).** Not applied, because the legends are oracle strings with attribution tokens. If Mir takes RT-17: `g2.legend.s2.ask` "The buyer says no to $3.60, as for two in three surveyed. Your price?" (69 characters). If Mir takes RT-16: `g2.legend.s3` "GLWC's 2025 estimate: about Tk 25,166 a worker. What would that take?" (69). F2 and `g2.sheet.note` already tie the refusal to the survey. **DECIDED (Mir, 3 Dec 2026, session 6): the gate legend (RT-16) is applied: `g2.legend.s3` "GLWC's 2025 estimate: about Tk 25,166 a worker. What would that take?" (69); F3 now starts with GLWC. The refusal legend (RT-17) is NOT applied: `sr_no_price_rise` and N14 say buyers gave two in three surveyed factories no price increase, not that buyers refused; `g2.legend.s2.ask` is unchanged.**
11. **"Around Dhaka" for Tk 25,166 (data flag D1).** `glwc_sat` is GLWC's satellite-city figure. The copy says "around Dhaka" (F3, `g2.end.E1.body`, `c4.lane1`, Z12's P27) and "satellite cities around Dhaka" (P10, `c12.row.glwc_sat`, `method.glwc`), which we read as the same place. Confirm with Jahin. **DECIDED (Mir, 3 Dec 2026, session 6): keep "around Dhaka"; `method.glwc` now says Tk 25,166 is GLWC's estimate for the satellite cities around Dhaka.**
12. **Shares "of the factory price" (data flag D7).** `g2.inspect.*` say "of the factory price"; the oracle caption says "Shares of the price"; the json says "% of FOB". Same thing if FOB = the factory price; confirm with Jahin. **DECIDED (Mir, 3 Dec 2026, session 6): every share caption says "of the factory price" (oracle strings updated); `method.game2` says the shares are of export (FOB) value, the price the buyer pays the factory.**
13. **New strings outside the specs.** `g1.how`/`g2.how` (one-line instructions in the game intro; GAME_SPEC 10 says no hint text, but these sit above the stage, not on the buttons), `g1.skip`/`g2.skip` (a bypass link for keyboard and screen-reader users past a ~2 minute pinned stage), the `r.*.sr` screen-reader readouts, `g2.end.En.body` (OWNER_GAME_SPEC 6 gave only the titles and the gist), `close.label.*`, `src.item.*`. Keep or cut.
14. **E1 body and Zorina (RT-24).** `g2.end.E1.body` ends "The difference stays with workers' families, like Zorina's." (OWNER_GAME_SPEC 6: "links back to a worker like Zorina"). It does not say Kabir employs her; no location is printed. Alternative: end at "...stays with workers' families."
15. **Chart labels in plain English.** Chart 3 rows say "Garments (RMG)" and "Hotels and restaurants"; the annotation says "Garments would rank third" (CHARTS has "RMG"). Chart 4's axis head says "the proposed minimum" (CHARTS: "the new minimum"), matching P1's "proposed". Chart 3's sub drops "what the law sets" for "the rate set" (RT-2 scan).
16. **Chart 4 and Chart 3 calls (GATE2 calls 2, 3).** Applied as recommended: lane 2 "Tk 32,000, workers' representatives' opening proposal (9 Nov)"; tea "Tea gardens: Tk 170 a day", with ~Tk 4,420 only in the tooltip and table. The ~35, ~15, ~64 and ~84 cent values cite `owner_ladder` until json v2.1 adds row ids.
17. **"About two-thirds of the daily energy" in the method note.** `game_kcal_share` allows it while the storyline basket stays in the game; ELEVATION D4 bans it in the game UI, and it appears only in `method.food`. Keep or cut.
18. **Reporter apostrophes.** Her file mixes straight and curly apostrophes (a docx artefact). Normalising them at build time changes no words; recommend yes, with Mir's OK.
19. **The Game 2 oracle (Phase 3).** Three readouts changed (en dash to hyphen) and about 40 keys are new; owner_paths.py must be synced before its next run (section 11).
20. **Prices and sources (Jahin, before publishing).** The json `source` cells carry internal notes ("sources-c.csv P031", "search snippet only"), and g:loan's `official_range` still describes the retired flat Tk 2,000 instalment. Reader-facing source text is needed; this file supplies the item labels and the loan cells only. Related: count_copy.py's row list still includes g:transport and the Tk 2,000 loan row; it writes rows only between ROWS markers, which v2 no longer has, so it now only checks [v] lines and counts words.

Registry size: 376 keys, 221 with ids. Visible words we wrote, by the build script's count ([v] lines, chart labels and game strings included): 1916; count_copy.py's count is on the last line. Reporter body: 1112.

**Visible word count: 1906** (count_copy.py; [v] lines only; method note, sources rows, meta and alt excluded; slots counted as written).
