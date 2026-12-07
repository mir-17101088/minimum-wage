// Game 1 scene state mapping (pure): a core snapshot() -> the ids of the SVG groups to show.
// Ids are the names in site/tools/art_contract.json (g1.s1..s8). No DOM. Chrome 87 safe (no ?. or ??).
// Slice s1..s7 (the street): base groups, the stop's tag for the current choice, the bag contents bought so far, and the
// note in hand while any is left. Slice s8 (home): base groups plus one group per choice, and loan-slip if a loan was taken.

var BASE = ['sky', 'far', 'street', 'near', 'figure', 'sun-anchor'];

// stop -> [choice key, tag prefix]; stop 1 (the fixed bills) has a single fixed tag and no choice.
var TAG_OF_STOP = {
  2: ['food', 'tag-food-'],
  3: ['father', 'tag-father-'],
  4: ['school', 'tag-school-'],
  5: ['winter', 'tag-winter-'],
  6: ['phone', 'tag-phone-'],
  7: ['loan', 'tag-loan-']
};

/** @param {object} snap a Game 1 snapshot
 *  @param {boolean} [bought] true once the reader has picked the option at the current stop: the bag then shows this stop's
 *  purchase (bag-groceries at stop 2, bag-medicine at stop 3 unless the father choice is none). Each street slice carries
 *  only its own stop's bag group (art_contract.json), so the earlier stop's contents are never added.
 *  @returns {string[]} group ids to show, in draw order, no duplicates */
export function g1Groups(snap, bought) {
  var out = BASE.slice();
  var ch = snap.choices;
  var stop = snap.stop;
  if (stop === 8) {
    out.push('food-' + ch.food);
    out.push('shelf-' + ch.father);
    out.push('schoolbag-' + ch.school);
    out.push('quilt-' + ch.winter);
    out.push('phone-' + ch.phone);
    if (ch.father !== 'none') out.push('bag-medicine'); // the room's art has her carrying the medicine home (s8 draws bag-medicine)
    // choices.loan is 'yes' only when the loan was offered and taken (the core forces 'no' otherwise), so both tests agree
    if (snap.loanTaken || ch.loan === 'yes') out.push('loan-slip');
    return out;
  }
  out.push('bag-empty');
  if (bought) {
    if (stop === 2) out.push('bag-groceries');
    if (stop === 3 && ch.father !== 'none') out.push('bag-medicine');
  }
  if (snap.notes && snap.notes.hand > 0) out.push('notes-hand');
  if (stop === 1) {
    out.push('tag-gate-fixed');
  } else {
    var t = TAG_OF_STOP[stop];
    if (t) out.push(t[1] + ch[t[0]]);
  }
  return out;
}
