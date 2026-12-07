// Game 2 scene, v2 (Mir, 7 Dec 2026): Kabir's day, from the payroll office to the gate at night, on the sketch player. The choices are no longer tags drawn
// over the art: they are cards in the HUD (view/game2-ui.js), with the money panel above. This file only moves the picture:
//   apply(snap, events, preview, opts): a commit to a new stop = a short hold (the cards fade) -> the 2.6 s cinematic walk -> that stop's groups;
//   Back / reset / first mount (opts.cut) and the verdict's "What if" toggles (same stop) jump straight to the state.
//   onPhase('leave') fires when a commit starts, onPhase('arrive') once a stop is on screen: the HUD hides its cards and line in between.
// Chrome 87 safe: no ?. or ??.
import { createSketchPlayer } from './player.js';
import { g2Groups } from './g2-states.js';

var SLICES = [1, 2, 3, 4].map(function (n) { return 'art/g2/s' + n + '.svg'; });
var HOLD_MS = 450;   // the cards fade out before Kabir walks on
var STATE_RE = /^(line|end)-/;

/** @param {HTMLElement} host the stage host
 *  @param {{reducedMotion?:boolean, saveData?:boolean, onPhase?:function(string)}} o */
export function createSketchG2(host, o) {
  o = o || {};
  var player = createSketchPlayer(host, { game: 'g2', slices: SLICES, reducedMotion: !!o.reducedMotion, saveData: !!o.saveData, cinema: true });
  var reduced = !!o.reducedMotion, saveData = !!o.saveData;
  var disp = 0;            // the stop on screen (0 before the first slice)
  var at = 0;              // the stop of the slice the player shows or is walking to
  var shown = {};          // state ids on screen
  var token = 0, busy = false, holdT = 0, holdGo = null, dead = false;

  function calm() { return reduced || saveData; }
  function phase(name) { if (o.onPhase) o.onPhase(name); }

  function setGroups(snap, draw) {
    var ids = g2Groups(snap).filter(function (id) { return STATE_RE.test(id); });
    var want = {};
    ids.forEach(function (id) { want[id] = 1; });
    Object.keys(shown).forEach(function (id) { if (!want[id]) { player.show(id, false); delete shown[id]; } });
    ids.forEach(function (id) { if (!shown[id]) { shown[id] = 1; player.show(id, true, draw ? { draw: true } : undefined); } });
  }
  function enter(snap, tk, draw, same) {
    if (tk !== token || dead) return;
    disp = at = snap.stop;
    if (!same) shown = {};
    setGroups(snap, draw);
    busy = false;
    phase('arrive');
  }
  function hold(ms) {
    return new Promise(function (res) {
      holdGo = function () { holdGo = null; clearTimeout(holdT); holdT = 0; res(); };
      if (ms <= 0) holdGo(); else holdT = setTimeout(function () { if (holdGo) holdGo(); }, ms);
    });
  }
  function commit(snap) {
    var tk = ++token;
    busy = true;
    phase('leave');
    hold(calm() ? 0 : HOLD_MS).then(function () {
      if (tk !== token || dead) return;
      at = snap.stop;
      return player.goTo(snap.stop, { walk: true }).then(function () { enter(snap, tk, true); });
    });
  }
  function jump(snap) {
    var tk = ++token;
    busy = true;
    if (holdGo) holdGo();
    player.finishWalk();
    if (snap.stop === at) { enter(snap, tk, false, true); return; }
    player.goTo(snap.stop, { walk: false }).then(function () { enter(snap, tk, false); });
  }
  return {
    apply: function (snap, events, preview, opts) {
      if (dead) return;
      var cut = !!(opts && opts.cut);
      if (cut || !disp || snap.stop === disp) { jump(snap); return; }
      commit(snap);
    },
    peek: function () {},
    setPickable: function (b) { host.classList.toggle('sk-nopick', !b); },
    setReducedMotion: function (b) { reduced = !!b; player.setReducedMotion(reduced); },
    busy: function () { return busy || player.isWalking(); },
    finishWalk: function () { if (holdGo) holdGo(); player.finishWalk(); },
    destroy: function () {
      dead = true;
      token++;
      if (holdGo) holdGo();
      player.destroy();
    }
  };
}
