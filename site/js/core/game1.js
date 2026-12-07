// Pure Game 1 state machine ("A month on Tk 17,000", Zorina) — GAME_SPEC v2.2 section 4.
// No DOM, no Three, no Date or random. Node-importable. Chrome 87 safe.
// Exports: initial, commit, preview, back, reset, snapshot, poseFor, setChoiceAtHome.
import { G1_DATA } from '../data.js';
import { computeNotesLedger } from './notes.js';

function deepFreeze(obj) {
  if (!obj || typeof obj !== 'object') return obj;
  Object.freeze(obj);
  const keys = Object.keys(obj);
  for (let i = 0; i < keys.length; i++) {
    const val = obj[keys[i]];
    if (val && typeof val === 'object' && !Object.isFrozen(val)) {
      deepFreeze(val);
    }
  }
  return obj;
}

function getOption(stop, optId) {
  const def = G1_DATA.stops[stop];
  if (!def) return null;
  for (let i = 0; i < def.options.length; i++) {
    if (def.options[i].id === optId) return def.options[i];
  }
  return null;
}

function hasCommitted(committed, stop) {
  for (let i = 0; i < committed.length; i++) {
    if (committed[i] === stop) return true;
  }
  return false;
}

function costForChoices(choices, upToStop) {
  if (upToStop < 1) return 0;
  let total = G1_DATA.fixed;
  for (let s = 2; s <= Math.min(6, upToStop); s++) {
    const def = G1_DATA.stops[s];
    const opt = getOption(s, choices[def.choice]);
    if (opt) total += opt.cost;
  }
  return total;
}

function computeWentWithout(choices) {
  const out = [];
  for (let s = 2; s <= 6; s++) {
    const def = G1_DATA.stops[s];
    const opt = getOption(s, choices[def.choice]);
    if (opt && opt.wentWithout.length > 0) {
      for (let j = 0; j < opt.wentWithout.length; j++) {
        out.push(opt.wentWithout[j]);
      }
    }
  }
  out.push('reserve');
  return out;
}

function computeEnding(balance, foodChoice, loanTaken) {
  if (loanTaken) return 'E1';
  if (balance >= 0) return 'E4';
  return foodChoice === 'enough' ? 'E2' : 'E3';
}

function computeReceipt(choices, loanTaken) {
  const rows = [
    { id: 'fixed', keys: G1_DATA.fixedKeys.slice(), tk: G1_DATA.fixed },
  ];
  let total = G1_DATA.fixed;
  for (let s = 2; s <= 6; s++) {
    const def = G1_DATA.stops[s];
    const opt = getOption(s, choices[def.choice]);
    const tk = opt ? opt.cost : 0;
    const keys = opt ? opt.keys.slice() : [];
    rows.push({ id: def.choice, keys, tk });
    total += tk;
  }
  const balance = G1_DATA.wage - total;
  const short = Math.max(0, -balance);
  const left = Math.max(0, balance);
  const ending = computeEnding(balance, choices.food, loanTaken);
  return { rows, total, short, left, ending };
}

/** Committed purchases in stop order (v2.2): food, fish, meds, notebooks, shawl; absence unmarked, no phone prop. */
function computeItems(choices, committed) {
  const out = [];
  const keys = ['food', 'father', 'school', 'winter', 'phone'];
  for (let i = 0; i < keys.length; i++) {
    const stop = G1_DATA.stopOfKey[keys[i]];
    if (!hasCommitted(committed, stop)) continue;
    const list = G1_DATA.itemsFor[keys[i]][choices[keys[i]]] || [];
    for (let j = 0; j < list.length; j++) out.push(list[j]);
  }
  return out;
}

export function poseFor(snap) {
  if (!snap || !snap.notes) return 'paying';
  if (snap.stop === 8) return 'neutral'; // RT-19 / GC-9 (Mir, 3 Dec 2026): one neutral end pose for every ending
  return snap.notes.hand === 0 ? 'empty' : 'paying';
}

export function initial() {
  return deepFreeze({
    stop: 1,
    choices: {
      food: G1_DATA.defaults.food,
      father: G1_DATA.defaults.father,
      school: G1_DATA.defaults.school,
      winter: G1_DATA.defaults.winter,
      phone: G1_DATA.defaults.phone,
      loan: G1_DATA.defaults.loan,
    },
    committed: [],
  });
}

export function reset() {
  return initial();
}

export function snapshot(state) {
  const stop = state.stop;
  const choices = state.choices;
  const committed = state.committed;

  // Highest committed stop in 1..6 drives current spent balance & drawn notes
  let maxMoneyStop = 0;
  for (let i = 0; i < committed.length; i++) {
    if (committed[i] >= 1 && committed[i] <= 6 && committed[i] > maxMoneyStop) {
      maxMoneyStop = committed[i];
    }
  }

  const cumCosts = [];
  for (let s = 1; s <= 6; s++) {
    cumCosts.push(costForChoices(choices, s));
  }

  const cost = maxMoneyStop > 0 ? cumCosts[maxMoneyStop - 1] : 0;
  const balance = G1_DATA.wage - cost;
  const left = Math.max(0, balance);
  const short = Math.max(0, -balance);

  const stop6Committed = hasCommitted(committed, 6);
  const stop7Committed = hasCommitted(committed, 7);
  const bal6 = G1_DATA.wage - cumCosts[5];
  const loanOffered = stop6Committed && bal6 < 0;
  const loanTaken = loanOffered && stop7Committed && choices.loan === 'yes';

  const borrowed = loanTaken ? short : 0;
  const owed = loanTaken ? Math.ceil(borrowed / 100) * 100 : 0;

  let readout;
  if (committed.length === 0) {
    readout = { id: 'bal.start', vars: { wage: G1_DATA.wage } };
  } else if (loanTaken) {
    readout = { id: 'bal.borrowed', vars: { borrowed, owed } };
  } else if (balance > 0) {
    readout = { id: 'bal.left', vars: { left } };
  } else if (balance < 0) {
    readout = { id: 'bal.short', vars: { short } };
  } else {
    readout = { id: 'bal.even', vars: {} };
  }

  const notes = computeNotesLedger(cumCosts, maxMoneyStop, loanTaken, owed);
  const ending = stop === 8 ? computeEnding(balance, choices.food, loanTaken) : null;
  const receipt = computeReceipt(choices, loanTaken);
  const wentWithout = computeWentWithout(choices);

  const isDefault =
    choices.food === G1_DATA.defaults.food &&
    choices.father === G1_DATA.defaults.father &&
    choices.school === G1_DATA.defaults.school &&
    choices.winter === G1_DATA.defaults.winter &&
    choices.phone === G1_DATA.defaults.phone &&
    choices.loan === G1_DATA.defaults.loan;

  const pose = stop === 8 ? 'neutral' : (notes.hand === 0 ? 'empty' : 'paying');
  const fish = choices.food === 'enough';

  return deepFreeze({
    game: 'g1',
    stop,
    stopId: 's' + stop,
    committed: committed.slice(),
    choices: {
      food: choices.food,
      father: choices.father,
      school: choices.school,
      winter: choices.winter,
      phone: choices.phone,
      loan: choices.loan,
    },
    loanOffered,
    loanTaken,
    money: {
      wage: G1_DATA.wage,
      cost,
      balance,
      left,
      short,
      borrowed,
      owed,
    },
    readout,
    notes,
    stage: {
      set: G1_DATA.sets[stop],
      shot: G1_DATA.shots[stop],
      pose,
      fish,
      light: G1_DATA.lights[stop],
      items: computeItems(choices, committed),
    },
    receipt,
    ending,
    wentWithout,
    isDefault,
  });
}

export function commit(state, optId) {
  const k = state.stop;
  const opt = getOption(k, optId);
  if (!opt) {
    return { state, events: [] };
  }

  if (k === 8) {
    // Only option is 'again'
    return { state: initial(), events: [{ e: 'reset' }] };
  }

  const prevSnap = snapshot(state);
  const nextChoices = {
    food: state.choices.food,
    father: state.choices.father,
    school: state.choices.school,
    winter: state.choices.winter,
    phone: state.choices.phone,
    loan: state.choices.loan,
  };
  const stopDef = G1_DATA.stops[k];
  if (stopDef.choice) {
    nextChoices[stopDef.choice] = optId;
  }

  const nextCommitted = state.committed.slice();
  if (!hasCommitted(nextCommitted, k)) {
    nextCommitted.push(k);
    nextCommitted.sort((a, b) => a - b);
  }

  // Determine next stop and forced-no loan rule
  let nextStop = k + 1;
  let willOfferLoan = false;
  if (k === 6) {
    const cost6 = costForChoices(nextChoices, 6);
    const bal6 = G1_DATA.wage - cost6;
    if (bal6 < 0) {
      nextStop = 7;
      willOfferLoan = true;
    } else {
      nextStop = 8;
      nextChoices.loan = 'no';
    }
  } else if (k === 7) {
    nextStop = 8;
  }

  const nextState = deepFreeze({
    stop: nextStop,
    choices: nextChoices,
    committed: nextCommitted,
  });
  const nextSnap = snapshot(nextState);

  const events = [];
  if (k >= 1 && k <= 6) {
    const fromTenths = prevSnap.notes.spent;
    const toTenths = nextSnap.notes.spent;
    if (fromTenths !== toTenths) {
      const gold = Math.min(toTenths, G1_DATA.tenths) - Math.min(fromTenths, G1_DATA.tenths);
      const mv = { e: 'notes-move', stop: k, fromTenths, toTenths, gold };
      if (k === 1) mv.parts = G1_DATA.stop1Envelopes.slice();
      events.push(mv);
    }
    if (prevSnap.notes.hand > 0 && nextSnap.notes.hand === 0) {
      events.push({ e: 'hand-empty', stop: k });
    }
    if (prevSnap.notes.ghost !== nextSnap.notes.ghost) {
      events.push({ e: 'shortfall', fromGhost: prevSnap.notes.ghost, toGhost: nextSnap.notes.ghost });
    }
  } else if (k === 7) {
    events.push({ e: 'loan', taken: optId === 'yes' });
  }

  if (nextStop === 8) {
    events.push({ e: 'ending', id: nextSnap.ending });
  } else {
    events.push({ e: 'arrive', stop: nextStop });
    if (nextStop === 7 && willOfferLoan) {
      events.push({ e: 'loan-offered' });
    }
  }

  return { state: nextState, events };
}

/**
 * Pure non-mutating preview of committing optId at the current stop.
 * Never mutates state. Used by Two-Beat "Weigh, Then Pay" live preview in View + Stage.
 */
export function preview(state, optId) {
  const res = commit(state, optId);
  const valid = res.state !== state;
  const currentSnap = snapshot(state);
  const afterSnap = valid ? snapshot(res.state) : null;
  return deepFreeze({
    state, // original state, guaranteed untouched
    optId,
    valid,
    current: currentSnap,
    after: afterSnap,
    events: res.events,
    goldDelta: valid ? Math.max(0, currentSnap.notes.hand - afterSnap.notes.hand) : 0,
    ghostDelta: valid ? Math.max(0, afterSnap.notes.ghost - currentSnap.notes.ghost) : 0,
  });
}

export function back(state) {
  const k = state.stop;
  if (k <= 1) return state;

  let prevStop = k - 1;
  if (k === 8 && !hasCommitted(state.committed, 7)) {
    prevStop = 6;
  }

  const nextCommitted = [];
  for (let i = 0; i < state.committed.length; i++) {
    if (state.committed[i] !== prevStop) {
      nextCommitted.push(state.committed[i]);
    }
  }

  const nextChoices = {
    food: state.choices.food,
    father: state.choices.father,
    school: state.choices.school,
    winter: state.choices.winter,
    phone: state.choices.phone,
    loan: state.choices.loan,
  };

  // Rule A9: Back from stop 7 to 6 makes stop 6 uncommitted, so loan is no longer offered -> reset loan to 'no'
  if (prevStop <= 6) {
    nextChoices.loan = 'no';
  }

  return deepFreeze({
    stop: prevStop,
    choices: nextChoices,
    committed: nextCommitted,
  });
}

/**
 * Home sandbox (stop 8 only, v2.2): change one choice and recompute the final state through the same rules
 * as a walk of the 194 paths. Returns {state, events: [rebalance, ending]}; any invalid or unchanged toggle
 * (including a loan toggle while no loan is offered) is a no-op with no events.
 */
export function setChoiceAtHome(state, choiceKey, optId) {
  if (state.stop !== 8) return { state, events: [] };
  const stopForKey = G1_DATA.stopOfKey[choiceKey];
  if (!stopForKey) return { state, events: [] };
  if (!getOption(stopForKey, optId)) return { state, events: [] };
  if (state.choices[choiceKey] === optId) return { state, events: [] };

  const prevSnap = snapshot(state);
  if (choiceKey === 'loan' && !prevSnap.loanOffered) return { state, events: [] };

  const nextChoices = {
    food: state.choices.food,
    father: state.choices.father,
    school: state.choices.school,
    winter: state.choices.winter,
    phone: state.choices.phone,
    loan: state.choices.loan,
  };
  nextChoices[choiceKey] = optId;

  const bal6 = G1_DATA.wage - costForChoices(nextChoices, 6);
  let nextCommitted;
  if (bal6 < 0) {
    nextCommitted = [1, 2, 3, 4, 5, 6, 7];
  } else {
    nextChoices.loan = 'no';
    nextCommitted = [1, 2, 3, 4, 5, 6];
  }

  const nextState = deepFreeze({ stop: 8, choices: nextChoices, committed: nextCommitted });
  const nextSnap = snapshot(nextState);
  const fromTenths = prevSnap.notes.spent;
  const toTenths = nextSnap.notes.spent;
  const gold = Math.min(toTenths, G1_DATA.tenths) - Math.min(fromTenths, G1_DATA.tenths);
  return {
    state: nextState,
    events: [
      {
        e: 'rebalance',
        key: choiceKey,
        from: state.choices[choiceKey],
        to: optId,
        fromTenths,
        toTenths,
        gold,
        fromGhost: prevSnap.notes.ghost,
        toGhost: nextSnap.notes.ghost,
      },
      { e: 'ending', id: nextSnap.ending },
    ],
  };
}
