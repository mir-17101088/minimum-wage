<!-- data.md: pointer to the single approved number source. No figure is typed here. -->

# Data

## Single number source
- File: `data/verified-numbers.json` (project root)
- Status: approved at Gate 1 by Mir Rownak, 2026-11-28 (all eight GATE1_DECISIONS.md recommendations accepted).
- This is the only source for any public number. Every figure in copy and charts is cited by its `id`. No figure is taken from the storyline, the checklist, the infographic or the CPD PDF directly.
- Labels used in the file: CPD (CPD's own figure), SOURCED, DERIVED (our arithmetic), SCENARIO (assumption-driven), ILLUSTRATIVE (game values, never in the reveal).
- Exchange rate: Tk 124.75 per USD (Bangladesh Bank weighted average, 26 Nov 2026).

## Counts (from the file)
- numbers: 166 (SOURCED 77, DERIVED 49, SCENARIO 19, CPD 13, ILLUSTRATIVE 8). Confidence: high 64, medium 97, low 5.
- claims: 57. Status: reword 28, keep 15, cut 14. Labels: DERIVED 22, SOURCED 10, SCENARIO 8, CPD 1, ILLUSTRATIVE 2, n/a 14.
- game: 20 items, plus price_policy and defaults.

## Rules for the build
- Game values (ILLUSTRATIVE) never appear in the reveal.
- Wage-driven values are kept in one config. Recheck the gazette (Tk 17,000 is a board recommendation) on publication day.
- Write "Tk". Mark estimates with "~". Label CPD figures against our derivations. State per-worker and per-household values explicitly.
- Open reporting checks that affect numbers: rent in Badda/Tongi, fares, LPG duration, loan terms, the sister's class, and the USD 3.50 survey details (GATE1_DECISIONS item 8).
