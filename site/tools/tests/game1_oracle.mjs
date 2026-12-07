// Node oracle for site/js/core/game1.js (Slice 4): every row and column of game_paths.csv (194 Game 1 paths, built by tools/game_paths_v2.py), the
// game1_steps.json frames, and the game1_oracle.json preview and sandbox vectors. Ported from the archived 2.16 prototype test (the Game 1 part only).
// Run: node site/tools/tests/game1_oracle.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import * as g1 from '../../js/core/game1.js';
import { D, G1_DATA } from '../../js/data.js';
import { COPY, t, fmtTk } from '../../js/view/copy.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '../../..');
const designDir = path.join(rootDir, 'reference');
const copyDir = path.join(rootDir, 'copy');

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const J = (x) => JSON.parse(JSON.stringify(x));

function parseCsv(text) {
  const lines = text.trim().split(/\r?\n/);
  const splitRow = (line) => {
    const out = [];
    let cur = '';
    let inQ = false;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      if (ch === '"') {
        if (inQ && line[i + 1] === '"') { cur += '"'; i++; } else inQ = !inQ;
      } else if (ch === ',' && !inQ) { out.push(cur); cur = ''; } else cur += ch;
    }
    out.push(cur);
    return out;
  };
  const headers = splitRow(lines[0]);
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    if (!lines[i].trim()) continue;
    const vals = splitRow(lines[i]);
    const obj = {};
    for (let j = 0; j < headers.length; j++) obj[headers[j]] = vals[j];
    rows.push(obj);
  }
  return rows;
}

const g1Oracle = readJson(path.join(designDir, 'game1_oracle.json'));
const g1Steps = readJson(path.join(designDir, 'game1_steps.json'));
const g1Csv = parseCsv(fs.readFileSync(path.join(designDir, 'game_paths.csv'), 'utf8'));

let passed = 0;
let failed = 0;
function check(label, fn) {
  try {
    fn();
    passed += 1;
  } catch (err) {
    failed += 1;
    console.error('FAIL:', label);
    console.error(' ', err && err.message ? err.message : err);
  }
}
const counts = {};
const bump = (k, n = 1) => { counts[k] = (counts[k] || 0) + n; };

// ---- helpers: walks ----------------------------------------------------------------------------
function walkG1(opts) {
  // opts: array of option ids for stops 1..7 (loan last, only if offered)
  let st = g1.initial();
  for (const a of opts) st = g1.commit(st, a).state;
  return st;
}
/** Subset of a full Snap in the shape the oracle's preview `after` / step `s` uses. */
function g1Subset(snap) {
  const s = {
    stop: snap.stop,
    bal: snap.money.balance,
    ro: J(snap.readout),
    n: J(snap.notes),
    pose: snap.stage.pose,
    shot: snap.stage.shot,
    set: snap.stage.set,
    fish: snap.stage.fish,
    light: snap.stage.light,
    items: J(snap.stage.items),
    end: snap.ending,
  };
  if (snap.stop === 8) s.rc = J(snap.receipt);
  return s;
}
// =============================================================================================
// 0. DATA: generated D matches the oracle constants (numbers come from verified-numbers.json)
// =============================================================================================
check('D (generated from verified-numbers.json) equals the Game 1 oracle constants and stop tables', () => {
  const c = g1Oracle.constants;
  assert.equal(G1_DATA.wage, c.wage);
  assert.equal(G1_DATA.fixed, c.fixed);
  assert.deepEqual(J(G1_DATA.fixedKeys), c.fixed_keys);
  assert.equal(G1_DATA.tenths, c.tenths);
  assert.equal(G1_DATA.notes, c.notes);
  assert.equal(G1_DATA.foodCut, c.food_cut);
  assert.equal(G1_DATA.e2MinShort, c.e2_min_short);
  assert.deepEqual(J(G1_DATA.stop1Envelopes), c.stop1_envelopes);
  assert.deepEqual(J(G1_DATA.sets), g1Oracle.sets);
  assert.deepEqual(J(G1_DATA.lights), g1Oracle.lights);
  assert.deepEqual(J(G1_DATA.itemOrder), g1Oracle.item_order);
  assert.deepEqual(J(G1_DATA.defaults), g1Oracle.defaults);
  assert.deepEqual(J(G1_DATA.homeKeys), g1Oracle.home_keys);
  assert.deepEqual(J(G1_DATA.receiptIds), g1Oracle.receipt_ids);
  for (const [stop, def] of Object.entries(g1Oracle.stops)) {
    const mine = G1_DATA.stops[stop];
    assert.equal(mine.choice, def.choice);
    assert.equal(G1_DATA.shots[stop], def.shot);
    assert.deepEqual(mine.options.map((o) => o.id), def.options.map((o) => o.id));
    for (let i = 0; i < def.options.length; i++) {
      assert.equal(mine.options[i].cost, def.options[i].cost, `cost stop ${stop} ${def.options[i].id}`);
      assert.deepEqual(J(mine.options[i].keys), def.options[i].keys);
      assert.deepEqual(J(mine.options[i].wentWithout), def.options[i].went_without);
    }
  }
  assert.equal(G1_DATA.stops[1].options[0].cost, g1Oracle.stop1.cost);
  assert.equal(G1_DATA.shots[1], g1Oracle.stop1.shot);
  assert.equal(G1_DATA.shots[7], g1Oracle.stop7.shot);
  assert.equal(G1_DATA.shots[8], g1Oracle.stop8.shot || G1_DATA.shots[8]);
  assert.equal(D.meta.exchangeRate, 124.75);
});

// =============================================================================================
// 1. GAME 1: 194 paths (game_paths.csv + game1_steps.json), sequences, preview, sandbox
// =============================================================================================
let g1PathsPassed = 0;
const g1CsvMap = new Map();
for (const row of g1Csv) g1CsvMap.set(row.path, row);
assert.equal(g1Csv.length, 194);
assert.equal(Object.keys(g1Steps.rows).length, 194);

for (const [pathId, frames] of Object.entries(g1Steps.rows)) {
  check(`G1 path ${pathId}`, () => {
    const csvRow = g1CsvMap.get(pathId);
    assert.ok(csvRow, `CSV row missing for ${pathId}`);
    let state = g1.initial();
    const initialSnap = g1.snapshot(state);
    assert.equal(initialSnap.stop, 1);
    assert.equal(initialSnap.notes.hand, 170);
    assert.equal(Object.isFrozen(initialSnap), true);

    const bals = [], Ss = [], hands = [], ghosts = [], readouts = [];
    let handEmptyAt = 0;
    for (let fIdx = 0; fIdx < frames.length; fIdx++) {
      const frame = frames[fIdx];
      const before = JSON.stringify(state);
      const pv = g1.preview(state, frame.a);
      assert.equal(pv.state, state);
      assert.equal(JSON.stringify(state), before, 'preview mutated state');
      const { state: nextState, events } = g1.commit(state, frame.a);
      const snap = g1.snapshot(nextState);
      assert.equal(Object.isFrozen(snap), true);
      assert.deepEqual(J(events), frame.ev, `events at frame ${fIdx} (${frame.a})`);
      assert.deepEqual(J(pv.events), frame.ev);
      assert.deepEqual(J(pv.after), J(snap), 'preview.after must equal the committed Snap');
      for (const ev of events) assert.ok(ev.e && !('t' in ev), 'events use the field e');

      const exp = frame.s;
      assert.equal(snap.stop, exp.stop);
      assert.equal(snap.money.balance, exp.bal);
      assert.deepEqual(J(snap.readout), exp.ro);
      assert.deepEqual(J(snap.notes), exp.n);
      assert.equal(snap.stage.pose, exp.pose);
      assert.equal(g1.poseFor(snap), exp.pose);
      assert.equal(snap.stage.shot, exp.shot);
      assert.equal(snap.stage.set, exp.set);
      assert.equal(snap.stage.fish, exp.fish);
      assert.equal(snap.stage.light, exp.light, 'light preset');
      assert.deepEqual(J(snap.stage.items), exp.items, 'carried items');
      assert.equal(snap.ending, exp.end);
      if (exp.rc) assert.deepEqual(J(snap.receipt), exp.rc);
      if (fIdx === 0) {
        const mv = events[0];
        assert.deepEqual(J(mv.parts), [60, 24, 8, 2, 5]);
        assert.equal(mv.parts.reduce((a, b) => a + b, 0), mv.toTenths, 'stop-1 parts sum to toTenths');
      }
      if (fIdx < 6) {
        bals.push(snap.money.balance);
        Ss.push(snap.notes.spent);
        hands.push(snap.notes.hand);
        ghosts.push(snap.notes.ghost);
        if (handEmptyAt === 0 && snap.notes.hand === 0) handEmptyAt = fIdx + 1;
      }
      readouts.push(snap.readout.id);
      state = nextState;
    }
    const end = g1.snapshot(state);
    assert.equal(end.stop, 8);
    assert.equal(end.money.cost, Number(csvRow.total_cost));
    assert.equal(end.money.balance, Number(csvRow.balance));
    assert.equal(end.money.short, Number(csvRow.short));
    assert.equal(end.money.left, Number(csvRow.left_over));
    assert.equal(end.loanOffered, csvRow.loan_offered === 'True');
    assert.equal(end.money.borrowed, Number(csvRow.borrowed));
    assert.equal(end.money.owed, Number(csvRow.owed));
    assert.equal(end.notes.owedTenths, Number(csvRow.owed_tenths));
    assert.equal(end.notes.spent, Number(csvRow.tenths_spent_drawn));
    assert.equal(end.notes.ghost, Number(csvRow.ghost_tenths));
    assert.equal(handEmptyAt, Number(csvRow.hand_empty_at));
    assert.equal(end.ending, csvRow.ending);
    assert.equal(end.stage.pose, 'neutral'); // GC-9: one neutral end pose; the CSV pose_end keeps the hand state
    assert.equal(end.notes.hand > 0 ? 'paying' : 'empty', csvRow.pose_end);
    assert.equal(end.stage.fish, csvRow.fish_shown === 'True');
    assert.equal(end.wentWithout.join(';'), csvRow.went_without);
    assert.equal(end.isDefault, csvRow.is_default === 'True');
    for (let s = 1; s <= 6; s++) {
      assert.equal(bals[s - 1], Number(csvRow[`bal_s${s}`]));
      assert.equal(Ss[s - 1], Number(csvRow[`S${s}`]));
      assert.equal(hands[s - 1], Number(csvRow[`hand_s${s}`]));
      assert.equal(ghosts[s - 1], Number(csvRow[`ghost_s${s}`]));
      assert.equal(readouts[s - 1], csvRow[`readout_s${s}`]);
    }
    assert.equal(end.readout.id, csvRow.readout_end);
    g1PathsPassed += 1;
  });
}

let g1SeqPassed = 0;
for (const seq of g1Oracle.sequences) {
  check(`G1 sequence ${seq.id}`, () => {
    let st = g1.initial();
    let lastEvents = [];
    for (const act of seq.actions) {
      if (act === 'back') { st = g1.back(st); lastEvents = []; } else {
        const res = g1.commit(st, act);
        st = res.state;
        lastEvents = res.events;
      }
    }
    const snap = g1.snapshot(st);
    assert.deepEqual(J(lastEvents), seq.last_events);
    assert.equal(snap.stop, seq.expect.stop);
    assert.deepEqual(J(snap.committed), seq.expect.committed);
    assert.deepEqual(J(snap.choices), seq.expect.choices);
    assert.equal(snap.loanOffered, seq.expect.loanOffered);
    assert.equal(snap.loanTaken, seq.expect.loanTaken);
    assert.deepEqual(J(snap.readout), seq.expect.readout);
    assert.deepEqual(J(snap.notes), seq.expect.notes);
    assert.equal(snap.money.balance, seq.expect.balance);
    assert.equal(snap.ending, seq.expect.ending);
    assert.equal(snap.stage.pose, seq.expect.pose);
    assert.equal(snap.stage.fish, seq.expect.fish);
    g1SeqPassed += 1;
  });
}

let g1PreviewPassed = 0;
for (const pv of g1Oracle.preview_vectors) {
  check(`G1 preview ${pv.id}`, () => {
    const st = walkG1(pv.actions);
    const before = JSON.stringify(st);
    const res = g1.preview(st, pv.opt);
    assert.equal(JSON.stringify(st), before, 'preview mutated state');
    assert.equal(res.state, st);
    assert.equal(res.valid, pv.valid);
    assert.equal(res.goldDelta, pv.goldDelta);
    assert.equal(res.ghostDelta, pv.ghostDelta);
    assert.deepEqual(J(res.events), pv.events);
    if (pv.after === null) {
      assert.equal(res.after, null);
    } else {
      assert.deepEqual(g1Subset(res.after), pv.after);
      if (pv.afterEqualsCommit) assert.deepEqual(J(res.after), J(g1.snapshot(g1.commit(st, pv.opt).state)));
    }
    g1PreviewPassed += 1;
  });
}

let g1SandboxSeq = 0;
for (const sb of g1Oracle.sandbox_sequences) {
  check(`G1 sandbox ${sb.id}`, () => {
    let st = walkG1(sb.start);
    assert.equal(st.stop, 8);
    sb.toggles.forEach(([key, opt], i) => {
      const res = g1.setChoiceAtHome(st, key, opt);
      assert.deepEqual(J(res.events), sb.events[i], `events of toggle ${i} (${key} ${opt})`);
      if (sb.events[i].length === 0) assert.equal(res.state, st, 'no-op keeps the same State');
      st = res.state;
    });
    const snap = g1.snapshot(st);
    const e = sb.expect;
    assert.equal(snap.stop, e.stop);
    assert.deepEqual(J(snap.committed), e.committed);
    assert.deepEqual(J(snap.choices), e.choices);
    assert.equal(snap.loanOffered, e.loanOffered);
    assert.equal(snap.loanTaken, e.loanTaken);
    assert.equal(snap.ending, e.ending);
    assert.deepEqual(J(snap.readout), e.readout);
    assert.deepEqual(J(snap.notes), e.notes);
    assert.deepEqual(J(snap.stage.items), e.items);
    assert.equal(snap.stage.light, e.light);
    assert.deepEqual(J(snap.wentWithout), e.wentWithout);
    g1SandboxSeq += 1;
  });
}

check('G1 sandbox_finals: 194 distinct states are reproduced, and every toggle of every final equals a fresh walk', () => {
  assert.equal(g1Oracle.sandbox_finals.length, 194);
  const seen = new Set();
  let toggles = 0;
  const keys = G1_DATA.homeKeys;
  const walkChoices = (ch) => {
    // the walk of 194 paths with these choices (loan only when offered)
    const seq = ['fixed', ch.food, ch.father, ch.school, ch.winter, ch.phone];
    let st = walkG1(seq);
    const sn = g1.snapshot(st);
    if (sn.stop === 7) st = g1.commit(st, ch.loan).state;
    return st;
  };
  for (const fin of g1Oracle.sandbox_finals) {
    const st = walkChoices(fin.choices);
    const snap = g1.snapshot(st);
    assert.equal(snap.stop, 8);
    assert.deepEqual(J(snap.choices), fin.choices);
    assert.deepEqual(J(snap.committed), fin.committed);
    assert.equal(snap.ending, fin.ending);
    assert.equal(snap.readout.id, fin.readout);
    assert.deepEqual(J(snap.stage.items), fin.items);
    assert.equal(snap.stage.light, fin.light);
    assert.equal(snap.notes.ghostPaid, fin.ghostPaid);
    assert.equal(snap.notes.owedTenths, fin.owedTenths);
    seen.add(JSON.stringify(fin.choices));
    for (const key of keys) {
      for (const opt of g1Oracle.home_options[key]) {
        const res = g1.setChoiceAtHome(st, key, opt);
        if (opt === fin.choices[key] || (key === 'loan' && !snap.loanOffered)) {
          assert.equal(res.state, st, `${key}=${opt} must be a no-op`);
          assert.deepEqual(res.events, []);
          continue;
        }
        const nextCh = { ...fin.choices, [key]: opt };
        const want = g1.snapshot(walkChoices(nextCh));
        assert.deepEqual(J(g1.snapshot(res.state)), J(want), `toggle ${key}=${opt} from ${JSON.stringify(fin.choices)}`);
        assert.equal(res.events.length, 2);
        assert.equal(res.events[0].e, 'rebalance');
        assert.equal(res.events[1].e, 'ending');
        toggles += 1;
      }
    }
  }
  assert.equal(seen.size, 194);
  bump('g1 sandbox toggles', toggles);
});
check('G1 Home sandbox reaches E1, E2, E3 and E4 (stop 8 only; stops 1-7 are no-ops)', () => {
  const seen = new Set();
  let st = walkG1(['fixed', 'enough', 'full', 'paid', 'all', 'p599', 'no']);
  seen.add(g1.snapshot(st).ending);
  st = g1.setChoiceAtHome(st, 'loan', 'yes').state; seen.add(g1.snapshot(st).ending);
  st = g1.setChoiceAtHome(st, 'loan', 'no').state;
  st = g1.setChoiceAtHome(st, 'food', 'cut').state; seen.add(g1.snapshot(st).ending);
  for (const [k, o] of [['father', 'insulin'], ['winter', 'none'], ['phone', 'p299']]) st = g1.setChoiceAtHome(st, k, o).state;
  seen.add(g1.snapshot(st).ending);
  assert.deepEqual([...seen].sort(), ['E1', 'E2', 'E3', 'E4']);
  const mid = walkG1(['fixed', 'enough']);
  assert.equal(g1.setChoiceAtHome(mid, 'food', 'cut').state, mid);
});

check('G1 back/commit identity, reset equals initial, invalid option is a no-op', () => {
  const s0 = g1.initial();
  assert.deepEqual(J(g1.reset()), J(s0));
  assert.equal(g1.back(s0), s0);
  const s1 = g1.commit(s0, 'fixed').state;
  assert.deepEqual(J(g1.snapshot(g1.back(s1))), J(g1.snapshot(s0)));
  const r = g1.commit(s0, 'enough');
  assert.equal(r.state, s0);
  assert.deepEqual(r.events, []);
});


check('every Game 1 copy key the view asks for exists (options, legends, pills, rows, endings, close snapshot, cue)', () => {
  const need = [];
  for (let s = 1; s <= 8; s++) need.push('g1.legend.s' + s);
  for (let s = 1; s <= 8; s++) for (const o of G1_DATA.stops[s].options) need.push(`g1.opt.s${s}.${o.id}`);
  for (const [key, opts] of Object.entries(g1Oracle.home_options)) {
    need.push('g1.sheet.row.' + key);
    for (const o of opts) need.push(`g1.pill.${key}.${o}`);
  }
  for (const id of ['fixed', 'food', 'father', 'school', 'winter', 'phone']) need.push('rc.' + id);
  for (const id of ['E1', 'E2', 'E3', 'E4']) need.push('end.' + id);
  for (const id of ['food', 'fish', 'meds_tests', 'father_all', 'school', 'own_sweater', 'winter', 'phone', 'reserve']) need.push('ww.' + id);
  for (const id of ['left', 'short', 'borrowed', 'even', 'start']) need.push('bal.' + id);
  for (const k of ['rent', 'lpg', 'power', 'water', 'soap']) need.push('g1.chip.' + k);
  for (const k of ['close.aria', 'close.caption.default', 'close.caption.played', 'close.label.short', 'close.label.spent', 'close.label.ww', 'g1.end.cue', 'g1.prices_note', 'ui.back']) need.push(k);
  assert.deepEqual(need.filter((k) => !(k in COPY)), []);
});

check('the sheet pills carry a Tk from D.g1 costs (R7 a6): food, father, school, winter have a positive cost option', () => {
  for (const [row, stop] of [['food', 2], ['father', 3], ['school', 4], ['winter', 5], ['phone', 6]]) {
    assert.ok(G1_DATA.stops[stop].options.some((o) => o.cost > 0), 'no priced option at stop ' + stop + ' for ' + row);
  }
});

// =============================================================================================
console.log('====================================================');
console.log(`Game 1 oracle paths:      ${g1PathsPassed} / 194`);
console.log(`Game 1 call sequences:    ${g1SeqPassed} / ${g1Oracle.sequences.length}`);
console.log(`Game 1 preview vectors:   ${g1PreviewPassed} / ${g1Oracle.preview_vectors.length}`);
console.log(`Game 1 sandbox sequences: ${g1SandboxSeq} / ${g1Oracle.sandbox_sequences.length}`);
for (const [k, v] of Object.entries(counts)) console.log(`${k}: ${v}`);
console.log(`Total checks passed: ${passed}, failed: ${failed}`);
console.log('====================================================');
process.exit(failed ? 1 : 0);
