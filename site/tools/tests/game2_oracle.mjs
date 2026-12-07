// Node oracle for site/js/core/game2.js, Game 2 v2 (Mir, 7 Dec 2026): all 9 rows of reference/owner_paths.csv and game2_oracle.json (written by
// tools/owner_paths.py from verified-numbers.json alone), every "What if" toggle at the end, Back from every stop, reset, invalid options, previews,
// the "every option changes the shirt" rule (Mir: "whatever option I click the same things happen"), no hidden state, and the copy registry.
// Run: node site/tools/tests/game2_oracle.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import * as g2 from '../../js/core/game2.js';
import { G2_DATA } from '../../js/data.js';
import { COPY, t } from '../../js/view/copy.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '../../..');
const oracle = JSON.parse(fs.readFileSync(path.join(rootDir, 'reference', 'game2_oracle.json'), 'utf8'));
const csvRows = fs.readFileSync(path.join(rootDir, 'reference', 'owner_paths.csv'), 'utf8').trim().split(/\r?\n/);
const head = csvRows[0].split(',');
const csv = csvRows.slice(1).map((l) => { const v = l.split(','); const o = {}; head.forEach((h, i) => { o[h] = v[i]; }); return o; });

let passed = 0, failed = 0, pathsPassed = 0, togglesPassed = 0;
function check(name, fn) {
  try { fn(); passed++; return true; } catch (e) { failed++; console.log('FAIL ' + name + ' :: ' + (e && e.message ? e.message.split('\n')[0] : e)); return false; }
}
const near = (a, b, msg) => assert.ok(Math.abs(a - b) < 1e-6, `${msg}: ${a} != ${b}`);
const BUYERS = ['yes', 'no', 'cut'], WAGES = ['w12500', 'w17000', 'w25166'];

function play(buyer, wage) {
  const ev = [];
  let st = g2.initial();
  for (const opt of ['go', buyer, wage]) {
    const r = g2.commit(st, opt);
    ev.push(r.events.map((e) => e.e).join('|'));
    st = r.state;
  }
  return { st, ev };
}

check('the oracle has 9 paths, the CSV the same 9', () => {
  assert.equal(oracle.paths.length, 9);
  assert.equal(csv.length, 9);
  assert.deepEqual(csv.map((r) => r.path), oracle.paths.map((p) => p.path));
});

check('G2_DATA matches the oracle constants (gen.py and owner_paths.py agree)', () => {
  const c = oracle.constants;
  assert.equal(G2_DATA.fobCents, c.fob_c);
  near(G2_DATA.keptBefore, c.kept_before_c, 'kept before');
  near(G2_DATA.otherCents, c.other_c, 'other');
  near(G2_DATA.raiseCents, c.raise_c, 'raise');
  assert.equal(G2_DATA.workers, c.workers);
  assert.equal(G2_DATA.tkPerUsd, c.tk_per_usd);
  for (const b of BUYERS) assert.equal(G2_DATA.priceCents[b], c.price_c[b]);
  for (const w of WAGES) near(G2_DATA.wageCents[w], c.wages_c[w], w);
  const ceo = g2.ceoRange();
  near(ceo[0], c.ceo_loss_c[0], 'ceo lo'); near(ceo[1], c.ceo_loss_c[1], 'ceo hi');
  near(g2.breakEven(), c.break_even_c, 'break-even');
});

for (const row of oracle.paths) {
  const ok = check('path ' + row.path, () => {
    const { st, ev } = play(row.buyer, row.wage);
    const s = g2.snapshot(st);
    assert.equal(s.stop, 4);
    assert.equal(s.path, row.path);
    assert.equal(s.ending, row.ending);
    const m = s.money;
    assert.equal(m.price, row.price_c);
    near(m.wages, row.wages_c, 'wages');
    near(m.other, row.other_c, 'other');
    near(m.kept, row.kept_c, 'kept');
    assert.equal(m.keptC, row.kept_round);
    assert.equal(m.keptTk, row.kept_tk);
    assert.equal(m.loss, row.loss);
    near(m.paid.buyer, row.paid_buyer, 'paid buyer');
    near(m.paid.kabir, row.paid_kabir, 'paid kabir');
    near(m.paid.workers, row.paid_workers, 'paid workers');
    assert.equal(m.worker.tk, row.worker_tk);
    assert.equal(m.worker.shortLaw, row.short_law);
    assert.equal(m.worker.shortLiving, row.short_living);
    near(m.lakh, row.lakh, 'lakh');
    assert.deepEqual(ev, [row.events_s1, row.events_s2, row.events_s3]);
    assert.ok(Object.isFrozen(s) && Object.isFrozen(s.money));
  });
  if (ok) pathsPassed++;
}

check('the CSV matches the JSON row by row', () => {
  for (let i = 0; i < 9; i++) {
    const r = csv[i], o = oracle.paths[i];
    assert.equal(r.ending, o.ending);
    near(Number(r.kept_c), o.kept_c, r.path);
    assert.equal(r.loss, o.loss ? 'True' : 'False');
  }
});

check('a loss exactly when the wage is a living wage (and never otherwise)', () => {
  for (const row of oracle.paths) assert.equal(row.loss, row.wage === 'w25166', row.path);
});

check('every option at the buyer stop and at payday changes the shirt (no two options give the same money)', () => {
  let st = g2.commit(g2.initial(), 'go').state;
  const at2 = BUYERS.map((b) => g2.preview(st, b).after.money.kept);
  assert.equal(new Set(at2).size, 3, 'buyer options ' + at2);
  for (const b of BUYERS) {
    const s3 = g2.commit(st, b).state;
    const k = WAGES.map((w) => g2.preview(s3, w).after.money.kept);
    assert.equal(new Set(k).size, 3, 'wage options after ' + b + ': ' + k);
  }
  const all = oracle.paths.map((p) => p.kept_c);
  assert.equal(new Set(all).size, 9, 'all nine outcomes differ');
});

check('the raise (stop 1) moves the shirt from the old wage to the new minimum', () => {
  const s0 = g2.snapshot(g2.initial());
  const s1 = g2.snapshot(g2.commit(g2.initial(), 'go').state);
  near(s0.money.wages, G2_DATA.wageCents.w12500, 'before');
  near(s0.money.kept, G2_DATA.keptBefore, 'kept before');
  near(s1.money.wages, G2_DATA.wageCents.w17000, 'after');
  assert.ok(s1.money.kept < s0.money.kept);
});

check('no hidden state: the ending depends only on the buyer and the wage', () => {
  for (const b of BUYERS) for (const w of WAGES) {
    const a = g2.snapshot(play(b, w).st);
    let st = g2.commit(g2.initial(), 'go').state;
    st = g2.commit(st, b === 'yes' ? 'cut' : 'yes').state;   // a detour: another answer, Back, then the real one
    st = g2.back(st);
    st = g2.commit(st, b).state;
    st = g2.commit(st, w).state;
    const c = g2.snapshot(st);
    assert.deepEqual(c.money, a.money, b + w);
    assert.equal(c.ending, a.ending);
  }
});

for (const b of BUYERS) for (const w of WAGES) {
  for (const [key, list] of [['buyer', BUYERS], ['wage', WAGES]]) {
    for (const v of list) {
      const ok = check(`toggle at the end ${b}-${w}: ${key} -> ${v}`, () => {
        const { st } = play(b, w);
        const r = g2.setChoiceAtEnd(st, key, v);
        const nb = key === 'buyer' ? v : b, nw = key === 'wage' ? v : w;
        const want = oracle.paths.find((p) => p.buyer === nb && p.wage === nw);
        if ((key === 'buyer' ? b : w) === v) { assert.equal(r.state, st); assert.equal(r.events.length, 0); return; }
        const s = g2.snapshot(r.state);
        assert.equal(s.stop, 4);
        near(s.money.kept, want.kept_c, 'kept');
        assert.equal(s.ending, want.ending);
        assert.equal(r.events[r.events.length - 1].e, 'ending');
      });
      if (ok) togglesPassed++;
    }
  }
}

check('setChoiceAtEnd is a no-op before the end and for invalid keys or options', () => {
  const st = g2.initial();
  assert.equal(g2.setChoiceAtEnd(st, 'buyer', 'yes').state, st);
  const end = play('no', 'w17000').st;
  assert.equal(g2.setChoiceAtEnd(end, 'gate', 'law').state, end);
  assert.equal(g2.setChoiceAtEnd(end, 'buyer', 'w12500').state, end);
});

check('Back from every stop lands on the previous stop with that stop uncommitted; Back at stop 1 is a no-op', () => {
  const s1 = g2.initial();
  assert.equal(g2.back(s1), s1);
  const s2 = g2.commit(s1, 'go').state;
  const s3 = g2.commit(s2, 'cut').state;
  const s4 = g2.commit(s3, 'w25166').state;
  const b3 = g2.back(s4), b2 = g2.back(b3), b1 = g2.back(b2);
  assert.equal(b3.stop, 3); assert.deepEqual(b3.committed, [1, 2]);
  assert.equal(g2.snapshot(b3).money.price, G2_DATA.priceCents.cut);
  near(g2.snapshot(b3).money.wages, G2_DATA.wageCents.w17000, 'b3 wages: the law until Kabir picks');
  assert.equal(b2.stop, 2); assert.deepEqual(b2.committed, [1]);
  assert.equal(g2.snapshot(b2).money.price, G2_DATA.fobCents);
  assert.equal(b1.stop, 1); assert.deepEqual(b1.committed, []);
  near(g2.snapshot(b1).money.kept, G2_DATA.keptBefore, 'b1 kept');
});

check('Start again (again at stop 4) resets; reset() equals initial()', () => {
  const r = g2.commit(play('yes', 'w12500').st, 'again');
  assert.deepEqual(r.state, g2.initial());
  assert.deepEqual(r.events, [{ e: 'reset' }]);
  assert.deepEqual(g2.reset(), g2.initial());
});

check('invalid options are no-ops at every stop', () => {
  let st = g2.initial();
  for (const bad of ['yes', 'w17000', 'again', 'ask']) assert.equal(g2.commit(st, bad).state, st);
  st = g2.commit(st, 'go').state;
  for (const bad of ['go', 'w17000', 'keep']) assert.equal(g2.commit(st, bad).state, st);
  st = g2.commit(st, 'no').state;
  for (const bad of ['no', 'go', 'law']) assert.equal(g2.commit(st, bad).state, st);
});

check('preview never mutates and matches commit', () => {
  const st = g2.commit(g2.initial(), 'go').state;
  const before = JSON.stringify(st);
  const pv = g2.preview(st, 'cut');
  assert.equal(JSON.stringify(st), before);
  assert.equal(pv.valid, true);
  assert.deepEqual(pv.after, g2.snapshot(g2.commit(st, 'cut').state));
  assert.equal(g2.preview(st, 'w12500').valid, false);
  assert.equal(g2.preview(st, 'w12500').after, null);
});

check('the copy registry has every key the view asks for', () => {
  const keys = ['g2.s1.line', 'g2.s2.line', 'g2.s3.line', 'g2.s4.line', 'g2.s1.q', 'g2.s2.q', 'g2.s3.q', 'g2.who.s1', 'g2.who.s2', 'g2.who.s3',
    'g2.opt.go', 'g2.opt.go.sub', 'g2.eff.keeps', 'g2.eff.loses',
    'g2.panel.aria', 'g2.panel.head.keeps', 'g2.panel.head.loses', 'g2.panel.tk', 'g2.panel.tk.loss', 'g2.panel.price', 'g2.panel.other', 'g2.panel.wages', 'g2.panel.keeps', 'g2.panel.loses',
    'g2.month.before', 'g2.month.w12500', 'g2.month.w17000', 'g2.month.w25166', 'g2.paid.head', 'g2.party.buyer', 'g2.party.kabir', 'g2.party.workers',
    'g2.paid.buyer.more', 'g2.paid.buyer.back', 'g2.paid.buyer.none', 'g2.paid.kabir.gave', 'g2.paid.kabir.gained', 'g2.paid.kabir.none', 'g2.paid.workers.lost', 'g2.paid.workers.got',
    'g2.whatif.aria', 'g2.whatif.buyer', 'g2.whatif.wage', 'g2.sr.keeps', 'g2.sr.loses', 'g2.end.sens', 'g2.button.again'];
  for (const b of BUYERS) keys.push('g2.opt.' + b, 'g2.opt.' + b + '.sub');
  for (const w of WAGES) keys.push('g2.opt.' + w, 'g2.opt.' + w + '.sub');
  for (const e of ['workers', 'shared', 'kabir', 'twice', 'living']) keys.push('g2.end.' + e + '.title');
  for (const e of ['shared', 'kabir', 'twice', 'living']) keys.push('g2.end.' + e + '.body');
  for (const b of BUYERS) keys.push('g2.end.workers.body.' + b);
  for (const k of keys) assert.ok(typeof COPY[k] === 'string' && COPY[k].length, k);
  assert.ok(!Object.keys(COPY).some((k) => /^(r|cf|cw|cb)\./.test(k)), 'the old readout and carried keys are gone');
});

check('every verdict text fills all its slots on every path', () => {
  for (const row of oracle.paths) {
    const k = 'g2.end.' + row.ending + '.body' + (row.ending === 'workers' ? '.' + row.buyer : '');
    const s = t(k, { kept: '~1¢', before: '~26¢', short: 1, raise: '~15¢', lakh: '13.5', even: '$3.67' });
    assert.ok(!/\{\w+\}/.test(s), k + ': ' + s);
  }
});

check('Tk, not the taka sign, in all reader copy', () => {
  for (const k of Object.keys(COPY)) assert.ok(!/৳/.test(COPY[k]), k);
});

console.log('====================================================');
console.log(`Game 2 oracle paths:     ${pathsPassed} / 9`);
console.log(`Game 2 end toggles:      ${togglesPassed} / 54`);
console.log(`Total checks passed: ${passed}, failed: ${failed}`);
console.log('====================================================');
process.exit(failed ? 1 : 0);
