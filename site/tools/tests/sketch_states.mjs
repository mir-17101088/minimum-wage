// Node test for site/js/sketch/g1-states.js and g2-states.js (Task 4): every row of game_paths.csv (G1) and owner_paths.csv (G2) is
// driven through the cores stop by stop; the ids returned must be a subset of site/tools/art_contract.json for that stop.
// Run: node site/tools/tests/sketch_states.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import * as g1 from '../../js/core/game1.js';
import * as g2 from '../../js/core/game2.js';
import { g1Groups } from '../../js/sketch/g1-states.js';
import { g2Groups } from '../../js/sketch/g2-states.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '../../..');
const contract = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'art_contract.json'), 'utf8'));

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

const g1Csv = parseCsv(fs.readFileSync(path.join(rootDir, 'reference', 'game_paths.csv'), 'utf8'));
const g2Csv = parseCsv(fs.readFileSync(path.join(rootDir, 'reference', 'owner_paths.csv'), 'utf8'));
const BASE = ['sky', 'far', 'street', 'near', 'figure', 'sun-anchor'];

function assertValid(ids, allowed, label) {
  assert.ok(Array.isArray(ids), label + ': not an array');
  assert.equal(new Set(ids).size, ids.length, label + ': duplicate ids ' + ids.join(','));
  const bad = ids.filter((id) => allowed.indexOf(id) < 0);
  assert.deepEqual(bad, [], label + ': ids outside the contract');
  for (const b of BASE) assert.ok(ids.indexOf(b) >= 0, label + ': missing base group ' + b);
}

// ---- Game 1: walk each path, test the snapshot at every stop 1..8 ----------------------------------
let g1Stops = 0;
for (const row of g1Csv) {
  check('G1 path ' + row.path, () => {
    let st = g1.initial();
    const seq = ['fixed', row.food, row.father, row.school, row.winter, row.phone];
    if (row.loan_offered === 'True') seq.push(row.loan);
    for (let i = 0; i <= seq.length; i++) {
      const snap = g1.snapshot(st);
      const ids = g1Groups(snap);
      assertValid(ids, contract.g1[snap.stopId], row.path + ' ' + snap.stopId);
      g1Stops += 1;
      if (i < seq.length) st = g1.commit(st, seq[i]).state;
    }
    assert.equal(g1.snapshot(st).stop, 8, 'path did not reach stop 8');
    // the home scene shows exactly one group per choice
    const ids = g1Groups(g1.snapshot(st));
    const ch = g1.snapshot(st).choices;
    for (const id of ['food-' + ch.food, 'shelf-' + ch.father, 'schoolbag-' + ch.school, 'quilt-' + ch.winter, 'phone-' + ch.phone]) {
      assert.ok(ids.indexOf(id) >= 0, 'stop 8 missing ' + id);
    }
    assert.equal(ids.indexOf('loan-slip') >= 0, row.loan === 'yes' && row.loan_offered === 'True', 'loan-slip');
    assert.equal(ids.indexOf('bag-medicine') >= 0, ch.father !== 'none', 'stop 8 bag-medicine follows the father choice');
  });
}

check('G1 stop 8 with the choices cut,none,none,none,lapse,yes shows the worst case groups', () => {
  // That combination is not reachable in the core (a loan is offered only when stop 6 leaves the balance below zero), so the
  // snapshot is a core stop-8 snapshot with exactly those choices set.
  let st = g1.initial();
  for (const a of ['fixed', 'cut', 'none', 'none', 'none', 'lapse']) st = g1.commit(st, a).state;
  const real = g1.snapshot(st);
  assert.equal(real.stop, 8);
  const snap = Object.assign({}, real, { choices: { food: 'cut', father: 'none', school: 'none', winter: 'none', phone: 'lapse', loan: 'yes' } });
  const ids = g1Groups(snap);
  for (const id of ['food-cut', 'shelf-none', 'schoolbag-none', 'quilt-none', 'phone-lapse', 'loan-slip']) {
    assert.ok(ids.indexOf(id) >= 0, 'missing ' + id + ' in ' + ids.join(','));
  }
  assertValid(ids, contract.g1.s8, 'worst case');
  assert.equal(g1Groups(real).indexOf('loan-slip'), -1, 'no loan-slip when no loan was taken');
});

check('G1 street bag shows the purchase once bought; tags follow the stop; notes-hand tracks the hand', () => {
  let st = g1.initial();
  let ids = g1Groups(g1.snapshot(st));
  assert.ok(ids.indexOf('bag-empty') >= 0 && ids.indexOf('tag-gate-fixed') >= 0 && ids.indexOf('notes-hand') >= 0);
  st = g1.commit(st, 'fixed').state;
  ids = g1Groups(g1.snapshot(st));
  assert.ok(ids.indexOf('tag-food-' + g1.snapshot(st).choices.food) >= 0);
  assert.equal(ids.indexOf('bag-groceries'), -1);
  const pick = g1.commit(st, 'cut').state; // stop 3 snapshot: food committed
  assert.ok(g1Groups(g1.snapshot(pick)).indexOf('tag-father-' + g1.snapshot(pick).choices.father) >= 0);
  // after the reader picks at stop 2, the bag holds groceries (stop 2 snapshot, bought flag)
  assertValid(g1Groups(g1.snapshot(st), true), contract.g1.s2, 's2 bought');
  assert.ok(g1Groups(g1.snapshot(st), true).indexOf('bag-groceries') >= 0);
  // stop 3: medicine unless the father choice is none
  const s3 = g1.commit(st, 'enough').state;
  const fullPick = g1.commit(s3, 'full').state; // committed, now at stop 4
  assert.equal(g1.snapshot(fullPick).choices.father, 'full');
  assert.ok(g1Groups(g1.snapshot(s3), true).indexOf('bag-medicine') >= 0 || g1.snapshot(s3).choices.father === 'none');
  assertValid(g1Groups(g1.snapshot(s3), true), contract.g1.s3, 's3 bought');
  const noneSnap = Object.assign({}, g1.snapshot(s3), { choices: Object.assign({}, g1.snapshot(s3).choices, { father: 'none' }) });
  assert.equal(g1Groups(noneSnap, true).indexOf('bag-medicine'), -1);
  const fullSnap = Object.assign({}, g1.snapshot(s3), { choices: Object.assign({}, g1.snapshot(s3).choices, { father: 'insulin' }) });
  assert.ok(g1Groups(fullSnap, true).indexOf('bag-medicine') >= 0);
  // notes-hand disappears once the hand is empty
  const empty = Object.assign({}, g1.snapshot(s3), { notes: Object.assign({}, g1.snapshot(s3).notes, { hand: 0 }) });
  assert.equal(g1Groups(empty).indexOf('notes-hand'), -1);
});

check('G1 preview snapshots (the state after each option at each stop) stay inside the contract', () => {
  let n = 0;
  const walk = (st, depth) => {
    const snap = g1.snapshot(st);
    if (snap.stop >= 8) return;
    for (const optId of Object.keys(optionsAt(snap.stop))) {
      const res = g1.commit(st, optId);
      if (res.state === st) continue;
      const after = g1.snapshot(res.state);
      assertValid(g1Groups(after), contract.g1[after.stopId], 'preview ' + snap.stop + ' ' + optId);
      n += 1;
      if (depth < 8) walk(res.state, depth + 1);
    }
  };
  walk(g1.initial(), 0);
  assert.ok(n > 0);
});

check('every option of every stop yields an in-contract tag when it is the current choice (G1 stops 2-7); G2 shows no tag (cards in the HUD)', () => {
  const g1Keys = { 2: 'food', 3: 'father', 4: 'school', 5: 'winter', 6: 'phone', 7: 'loan' };
  let n = 0;
  for (const stop of [2, 3, 4, 5, 6, 7]) {
    // walk to the stop through a loan-offering path so stop 7 exists
    let st = g1.initial();
    const to = ['fixed', 'enough', 'full', 'paid', 'all', 'p599'];
    for (let i = 0; i < stop - 1; i++) st = g1.commit(st, to[i]).state;
    const snap = g1.snapshot(st);
    assert.equal(snap.stop, stop);
    for (const opt of Object.keys(optionsAt(stop))) {
      const s2 = Object.assign({}, snap, { choices: Object.assign({}, snap.choices, { [g1Keys[stop]]: opt }) });
      const ids = g1Groups(s2);
      assert.ok(ids.indexOf('tag-' + g1Keys[stop] + '-' + opt) >= 0, 'tag ' + stop + ' ' + opt);
      assertValid(ids, contract.g1['s' + stop], 'tag s' + stop + ' ' + opt);
      assertValid(g1Groups(s2, true), contract.g1['s' + stop], 'bought s' + stop + ' ' + opt);
      n += 1;
    }
  }
  // Game 2 v2: the choices are cards in the HUD, so no tag group is ever shown at any stop or for any option
  let g = g2.initial();
  const g2Opts = { 1: ['go'], 2: ['yes', 'no', 'cut'], 3: ['w12500', 'w17000', 'w25166'] };
  for (const stop of [1, 2, 3]) {
    const snap = g2.snapshot(g);
    for (const opt of g2Opts[stop]) {
      const after = g2.preview(g, opt).after;
      for (const sn of [snap, after]) {
        const ids = g2Groups(sn);
        assert.ok(!ids.some((id) => /^tag-/.test(id)), 'g2 tag shown at s' + sn.stop);
        assertValid(ids, contract.g2['s' + sn.stop], 'g2 s' + sn.stop + ' ' + opt);
      }
    }
    g = g2.commit(g, g2Opts[stop][stop === 1 ? 0 : 1]).state;
  }
  assert.equal(n, 15);
});

function optionsAt(stop) {
  // option ids by probing the cores' data through commit: read the same table the core uses
  const ids = {
    1: ['fixed'], 2: ['enough', 'cut'], 3: ['full', 'insulin', 'none'], 4: ['paid', 'none'],
    5: ['all', 'some', 'none'], 6: ['p599', 'p299', 'lapse'], 7: ['no', 'yes'],
  }[stop] || [];
  const o = {};
  ids.forEach((i) => { o[i] = 1; });
  return o;
}

// ---- Game 2 v2 ------------------------------------------------------------------------------------
const END_BUYER = { yes: 'end-buyer-hold', no: 'end-buyer-keep', cut: 'end-buyer-cut' };
const END_GATE = { w17000: 'end-gate-law', w25166: 'end-gate-alone' };
for (const row of g2Csv) {
  check('G2 path ' + row.path, () => {
    let st = g2.initial();
    const seq = ['go', row.buyer, row.wage];
    for (let i = 0; i <= seq.length; i++) {
      const snap = g2.snapshot(st);
      const ids = g2Groups(snap);
      assertValid(ids, contract.g2['s' + snap.stop], row.path + ' s' + snap.stop);
      if (snap.stop === 3) {
        const lit = ids.filter((id) => /^line-\d-on$/.test(id)).length;
        const off = ids.filter((id) => /^line-\d-off$/.test(id)).length;
        assert.equal(lit, 6);
        assert.equal(lit + off, 6);
      }
      if (snap.stop === 4) {
        const want = [row.wage === 'w12500' ? 'end-payroll-ask' : 'end-payroll-absorb', END_BUYER[row.buyer]];
        if (END_GATE[row.wage]) want.push(END_GATE[row.wage]);
        for (const id of want) assert.ok(ids.indexOf(id) >= 0, 'stop 4 missing ' + id);
        assert.equal(ids.filter((id) => /^end-/.test(id)).length, want.length);
      }
      if (i < seq.length) st = g2.commit(st, seq[i]).state;
    }
    assert.equal(g2.snapshot(st).stop, 4);
  });
}

check('G2: stops 1 and 2 show only the base groups', () => {
  const s1 = g2.snapshot(g2.initial());
  const s2 = g2.snapshot(g2.commit(g2.initial(), 'go').state);
  for (const s of [s1, s2]) assert.deepEqual(g2Groups(s), ['sky', 'far', 'street', 'near', 'figure', 'sun-anchor']);
});

check('functions are pure: same snapshot gives the same ids and the snapshot is untouched', () => {
  const snap = g1.snapshot(g1.commit(g1.initial(), 'fixed').state);
  const before = JSON.stringify(snap);
  assert.deepEqual(g1Groups(snap), g1Groups(snap));
  assert.equal(JSON.stringify(snap), before);
  const s2 = g2.snapshot(g2.initial());
  assert.deepEqual(g2Groups(s2), g2Groups(s2));
});

console.log('====================================================');
console.log(`Game 1 paths: ${g1Csv.length} (${g1Stops} stop snapshots), Game 2 paths: ${g2Csv.length}`);
console.log(`Total checks passed: ${passed}, failed: ${failed}`);
console.log('====================================================');
process.exit(failed ? 1 : 0);
