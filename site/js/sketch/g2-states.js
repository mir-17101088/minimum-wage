// Game 2 scene state mapping (pure), v2: a core snapshot() -> the ids of the SVG groups to show.
// Ids are the names in site/tools/art_contract.json (g2.s1..s4). No DOM. Chrome 87 safe (no ?. or ??).
// The choices are cards in the HUD now (view/game2-ui.js), so no tag-* group is ever shown.
// s3 (payday on the floor): every line lit. s4 (the gate at night): small props for the buyer's answer and the wage.

var BASE = ['sky', 'far', 'street', 'near', 'figure', 'sun-anchor'];
var END_BUYER = { yes: 'end-buyer-hold', no: 'end-buyer-keep', cut: 'end-buyer-cut' };
var END_GATE = { w17000: 'end-gate-law', w25166: 'end-gate-alone' };

/** @param {object} snap a Game 2 snapshot
 *  @returns {string[]} group ids to show, in draw order, no duplicates */
export function g2Groups(snap) {
  var out = BASE.slice();
  var ch = snap.choices;
  if (snap.stop === 3) {
    var lit = snap.floor ? snap.floor.lines : 0;
    for (var i = 1; i <= 6; i++) out.push('line-' + i + (i <= lit ? '-on' : '-off'));
  } else if (snap.stop === 4) {
    out.push(ch.wage === 'w12500' ? 'end-payroll-ask' : 'end-payroll-absorb');
    if (END_BUYER[ch.buyer]) out.push(END_BUYER[ch.buyer]);
    if (END_GATE[ch.wage]) out.push(END_GATE[ch.wage]);
  }
  return out;
}
