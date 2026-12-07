// Sun path (pure): where the sun (or, at night, the moon) sits in the 1440x900 slice for each stop, and the time-of-day phase.
// The slices draw their sun-anchor at this spot (art contract); the player glides it from one stop's spot to the next during a walk.
// Chrome 87 safe (no ?. or ??). No DOM.

// [x, y, phase] per stop (index 0 = stop 1). x rises across the day; y is the arc (low at dawn and dusk, high at noon).
var TABLE = {
  g1: [
    [170, 520, 'dawn'],
    [330, 360, 'morning'],
    [500, 250, 'morning'],
    [720, 170, 'noon'],
    [930, 240, 'afternoon'],
    [1120, 340, 'afternoon'],
    [1290, 500, 'dusk'],
    [1050, 210, 'night']
  ],
  g2: [
    [340, 300, 'morning'],
    [900, 260, 'afternoon'],
    [1250, 480, 'dusk'],
    [1000, 200, 'night']
  ]
};

/** @param {'g1'|'g2'} game @param {number} stop 1-based (clamped to the game's stops)
 *  @returns {{x:number, y:number, phase:string}} a fresh object */
export function sunFor(game, stop) {
  var rows = TABLE[game];
  if (!rows) throw new Error('sunFor: unknown game ' + game);
  var n = Math.min(rows.length, Math.max(1, Math.round(Number(stop)) || 1));
  var r = rows[n - 1];
  return { x: r[0], y: r[1], phase: r[2] };
}
