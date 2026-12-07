// Pure Game 2 state machine ("The factory owner's calculations", Kabir), v2 (Mir, 7 Dec 2026): one shirt, three hands.
// Stop 1 the raise arrives (one option, 'go'); stop 2 the buyer answers Kabir's ask (yes $3.60 / no $3.50 / cut $3.47); stop 3 Kabir picks the wage
// (Tk 12,500 / Tk 17,000 / Tk 25,166); stop 4 the verdict. Money is in US cents per shirt: kept = price - other costs (held fixed) - wages.
// Every number comes from G2_DATA (gen.py builds it from verified-numbers.json ids). No DOM, no Date or random. Node-importable. Chrome 87 safe.
// Exports: initial, commit, preview, back, reset, snapshot, setChoiceAtEnd, money.
import { G2_DATA } from '../data.js';

function deepFreeze(obj) {
  if (!obj || typeof obj !== 'object') return obj;
  Object.freeze(obj);
  const keys = Object.keys(obj);
  for (let i = 0; i < keys.length; i++) {
    const val = obj[keys[i]];
    if (val && typeof val === 'object' && !Object.isFrozen(val)) deepFreeze(val);
  }
  return obj;
}

function r5(n) { return Math.round(n * 100000) / 100000; }

function isOptionValid(stop, optId) {
  const list = G2_DATA.options[stop];
  return !!list && list.indexOf(optId) >= 0;
}

function has(committed, stop) { return committed.indexOf(stop) >= 0; }

/** The ending id for a buyer answer and a wage. */
export function endingFor(buyer, wage) {
  if (wage === 'w12500') return 'workers';
  if (wage === 'w25166') return 'living';
  return buyer === 'yes' ? 'shared' : buyer === 'cut' ? 'twice' : 'kabir';
}

/** The shirt for a buyer answer and a wage: price, other costs, wages, what Kabir keeps (negative = a loss), who paid, the worker's month. */
export function money(buyer, wage) {
  const D = G2_DATA;
  const price = D.priceCents[buyer];
  const wages = D.wageCents[wage];
  const kept = r5(price - D.otherCents - wages);
  const tk = D.wageTk[wage];
  return {
    buyer, wage, price, other: D.otherCents, wages, kept,
    loss: kept < 0,
    keptC: Math.round(Math.abs(kept)),                                   // whole cents, shown with "~"
    keptTk: Math.round(Math.abs(kept) * D.tkPerUsd / 100),               // Tk a shirt, shown with "~"
    paid: {
      buyer: r5(price - D.fobCents),                                     // more than $3.50 (negative: the buyer took money back)
      kabir: r5(D.keptBefore - kept),                                    // what Kabir gave up against his share before the raise (negative: gained)
      workers: wage === 'w12500' ? D.raiseCents : 0,                     // the raise the workers are owed and do not get
    },
    worker: { tk, shortLaw: wage === 'w12500' ? D.raiseTk : 0, shortLiving: Math.max(0, D.wageTk.w25166 - tk) },
    lakh: D.lakh[wage],
  };
}

export function initial() {
  return deepFreeze({ stop: 1, choices: { buyer: G2_DATA.defaults.buyer, wage: G2_DATA.defaults.wage }, committed: [] });
}

export function reset() { return initial(); }

export function snapshot(state) {
  const stop = state.stop;
  const ch = state.choices;
  const c1 = has(state.committed, 1), c2 = has(state.committed, 2), c3 = has(state.committed, 3);
  // what the shirt shows: before the raise the old wage and $3.50; after stop 1 the new minimum; the buyer's answer and the wage once committed
  const buyer = c2 ? ch.buyer : 'no';
  const wage = c3 ? ch.wage : c1 ? 'w17000' : 'w12500';
  const m = money(buyer, wage);
  const parts = [];
  if (c1) parts.push('go');
  if (c2) parts.push(ch.buyer);
  if (c3) parts.push(ch.wage);
  return deepFreeze({
    game: 'g2',
    stop,
    stopId: G2_DATA.stopIds[stop],
    committed: state.committed.slice(),
    choices: { buyer: ch.buyer, wage: ch.wage },
    path: parts.join('-'),
    isDefault: ch.buyer === G2_DATA.defaults.buyer && ch.wage === G2_DATA.defaults.wage,
    raised: c1,
    money: m,
    floor: { lines: stop === 3 ? G2_DATA.lines : 0 },
    ending: stop === 4 ? endingFor(ch.buyer, ch.wage) : null,
  });
}

export function commit(state, optId) {
  const k = state.stop;
  if (!isOptionValid(k, optId)) return { state, events: [] };
  if (k === 4) return { state: initial(), events: [{ e: 'reset' }] };
  const choices = { buyer: state.choices.buyer, wage: state.choices.wage };
  if (k === 2) choices.buyer = optId;
  else if (k === 3) choices.wage = optId;
  const committed = state.committed.slice();
  if (!has(committed, k)) { committed.push(k); committed.sort((a, b) => a - b); }
  const next = deepFreeze({ stop: k + 1, choices, committed });
  const events = [];
  if (k === 1) events.push({ e: 'raise' });
  if (k === 2 && optId !== 'no') events.push({ e: 'price-move', to: G2_DATA.priceCents[optId] });
  if (k === 3) events.push({ e: 'payday', wage: optId });
  events.push(k === 3 ? { e: 'ending', id: endingFor(choices.buyer, choices.wage) } : { e: 'arrive', stop: k + 1 });
  return { state: next, events };
}

/** Pure non-mutating preview of committing optId at the current stop; `after` is null when the option is not valid here. */
export function preview(state, optId) {
  const res = commit(state, optId);
  const valid = res.state !== state && state.stop !== 4;
  return deepFreeze({ state, optId, valid, current: snapshot(state), after: valid ? snapshot(res.state) : null, events: valid ? res.events : [] });
}

export function back(state) {
  const k = state.stop;
  if (k <= 1) return state;
  const prev = k - 1;
  return deepFreeze({
    stop: prev,
    choices: { buyer: state.choices.buyer, wage: state.choices.wage },
    committed: state.committed.filter((s) => s !== prev),
  });
}

/** The verdict's "What if" toggles (stop 4 only): change the buyer's answer or the wage in place. An unchanged or invalid toggle is a no-op. */
export function setChoiceAtEnd(state, choiceKey, optId) {
  if (state.stop !== 4) return { state, events: [] };
  const stopForKey = G2_DATA.stopOfKey[choiceKey];
  if (!stopForKey || !isOptionValid(stopForKey, optId)) return { state, events: [] };
  if (state.choices[choiceKey] === optId) return { state, events: [] };
  const choices = { buyer: state.choices.buyer, wage: state.choices.wage };
  choices[choiceKey] = optId;
  const next = deepFreeze({ stop: 4, choices, committed: [1, 2, 3] });
  const events = [];
  if (choiceKey === 'buyer') events.push({ e: 'price-move', to: G2_DATA.priceCents[optId] });
  else events.push({ e: 'payday', wage: optId });
  events.push({ e: 'ending', id: endingFor(choices.buyer, choices.wage) });
  return { state: next, events };
}

/** The 2-3% sensitivity (margin_ceo): what Kabir would keep at Tk 17,000 and $3.50 if his margin before the raise were 2% or 3% of the price.
 *  Returns the two losses in cents as positive numbers, [small, large]. */
export function ceoRange() {
  const D = G2_DATA;
  const at = (pct) => r5(pct / 100 * D.fobCents - D.raiseCents);
  const a = Math.abs(at(D.marginCeoPct[1])), b = Math.abs(at(D.marginCeoPct[0]));
  return [Math.min(a, b), Math.max(a, b)];
}

/** The price at which a living wage leaves Kabir with nothing, in cents. */
export function breakEven() { return r5(G2_DATA.otherCents + G2_DATA.wageCents.w25166); }
