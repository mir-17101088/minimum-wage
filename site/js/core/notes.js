// Pure drawn-tenths math for Game 1 (GAME_SPEC v2.1 section 5).
// No DOM, no Three, no Date/random. Chrome 87 safe.
import { G1_DATA } from '../data.js';

/**
 * Exact integer round-half-up of cost / 100.
 * @param {number} costTk - non-negative integer taka
 */
export function roundHalfUpTenths(costTk) {
  return Math.floor((costTk + 50) / 100);
}

/**
 * Drawn tenths S(k) with sign clamp so hand > 0 <=> bal > 0 and ghost > 0 <=> bal < 0.
 * @param {number} costTk
 * @param {number} [wageTk]
 */
export function drawnTenthsForCost(costTk, wageTk = G1_DATA.wage) {
  if (costTk <= 0) return 0;
  const raw = roundHalfUpTenths(costTk);
  const bal = wageTk - costTk;
  const maxTenths = Math.round(wageTk / 100);
  if (bal > 0) return Math.min(raw, maxTenths - 1);
  if (bal < 0) return Math.max(raw, maxTenths + 1);
  return maxTenths;
}

/**
 * Compute per-stop spentByStop[7] and goldByStop[7] arrays from cumulative stop costs.
 * @param {number[]} cumCostsByStop - length 6 array of cumulative costs at stops 1..6 (for committed stops)
 * @param {number} maxCommittedStop - highest committed stop in 0..6
 */
export function computeNotesLedger(cumCostsByStop, maxCommittedStop, loanTaken, owedTk) {
  const spentByStop = [0, 0, 0, 0, 0, 0, 0];
  const goldByStop = [0, 0, 0, 0, 0, 0, 0];
  let prevS = 0;
  for (let s = 1; s <= 6; s++) {
    if (s <= maxCommittedStop) {
      const curS = drawnTenthsForCost(cumCostsByStop[s - 1]);
      const delta = curS - prevS;
      const gold = Math.min(curS, G1_DATA.tenths) - Math.min(prevS, G1_DATA.tenths);
      spentByStop[s - 1] = delta;
      goldByStop[s - 1] = gold;
      prevS = curS;
    }
  }
  const spent = prevS;
  const hand = Math.max(0, G1_DATA.tenths - spent);
  const ghost = Math.max(0, spent - G1_DATA.tenths);
  const owedTenths = loanTaken ? Math.round(owedTk / 100) : 0;
  return {
    spentByStop,
    goldByStop,
    spent,
    hand,
    ghost,
    ghostPaid: !!loanTaken,
    owedTenths,
  };
}
