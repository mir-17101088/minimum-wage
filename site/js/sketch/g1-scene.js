// Game 1 scene (Task 6): Zorina's walk from the factory gate to her room, on the sketch player. createSketchG1 is the drop-in for createPicG1:
//   apply(snap, events, preview, opts) turns a core snapshot (and the events of the commit that led to it) into what is on screen;
//   a commit = the purchase lands in her bag (about 600 ms, the notes leave her hand) -> the walk to the next stop (about 2 s) -> that stop's tags;
//   Back / reset / first mount (opts.cut) jump straight to the stop; at the last stop the room draws itself in (bought items, faint dashed ghosts for the rest).
//   onPhase('leave') fires when a commit starts, onPhase('arrive') once a stop is on screen: the shell hides its line and text in between.
// Tags (tags.js) are the choices; the controller's own buttons stay hidden. Chrome 87 safe: no ?. or ??.
import { createSketchPlayer } from './player.js';
import { g1Groups } from './g1-states.js';
import { createTags } from './tags.js';
import { D } from '../data.js';
import { t } from '../view/copy.js';

var G1 = D.g1;
var SLICES = [1, 2, 3, 4, 5, 6, 7, 8].map(function (n) { return 'art/g1/s' + n + '.svg'; });
var HOLD_MS = 600;   // a prop change: the purchase lands in the bag before she walks on
var NOTE_FAN = 8;    // notes drawn in the fan (note-01 .. note-08) stand for the whole pay
var STATE_RE = /^(bag|notes|food|shelf|schoolbag|quilt|phone|loan)-/; // tags (tag-*) belong to tags.js
var AMOUNT = /^(.*?),?\s*(~?Tk\s[\d,]+)$/;

/** @param {HTMLElement} host the stage host
 *  @param {{reducedMotion?:boolean, saveData?:boolean, onPick?:function(string), onPhase?:function(string), onPreview?:function(string|null)}} o
 *  onPick(optId): a tag was tapped; onPreview(optId|null): a tag was hovered or focused; onPhase('leave'|'arrive') */
export function createSketchG1(host, o) {
  o = o || {};
  var player = createSketchPlayer(host, { game: 'g1', slices: SLICES, reducedMotion: !!o.reducedMotion, saveData: !!o.saveData, cinema: true });
  var reduced = !!o.reducedMotion, saveData = !!o.saveData;
  var disp = 0;            // the stop on screen (0 before the first slice)
  var at = 0;              // the stop of the slice the player shows or is walking to (it leads disp from the moment the walk starts)
  var shown = {};          // state ids on screen
  var tags = null, peeked = [];
  var token = 0, busy = false, holdT = 0, holdGo = null, last = null, dead = false, ro = null;

  function calm() { return reduced || saveData; }
  function elOf(id) { // the group in the slice on screen (state ids are unique inside one slice)
    var l = host.querySelectorAll('[data-sk-id="' + id + '"],[id="' + id + '"]');
    return l.length ? l[l.length - 1] : null;
  }

  // ---- state groups -------------------------------------------------------------------------------------------------------------
  function idsFor(snap, bought) {
    var ids = g1Groups(snap, bought).filter(function (id) { return STATE_RE.test(id); });
    if (ids.indexOf('bag-groceries') >= 0 || ids.indexOf('bag-medicine') >= 0) ids = ids.filter(function (id) { return id !== 'bag-empty'; }); // a full bag replaces the empty one
    return ids;
  }
  function setGroups(ids, draw) {
    var want = {};
    ids.forEach(function (id) { want[id] = 1; });
    Object.keys(shown).forEach(function (id) { if (!want[id]) { player.show(id, false); delete shown[id]; } });
    ids.forEach(function (id) { if (!shown[id]) { shown[id] = 1; player.show(id, true, draw ? { draw: true } : undefined); } });
  }
  // the fan of notes thins out as the pay goes (the whole pay is G1.tenths tenths)
  function setNotes(hand) {
    var n = hand > 0 ? Math.max(1, Math.ceil(hand / G1.tenths * NOTE_FAN)) : 0;
    var l = host.querySelectorAll('[id^="note-"]');
    for (var i = 0; i < l.length; i++) {
      var k = parseInt(l[i].id.slice(5), 10);
      if (k) l[i].classList.toggle('sk-note-gone', k > n);
    }
  }

  // ---- tags ---------------------------------------------------------------------------------------------------------------------
  function dropTags() { if (tags) { tags.destroy(); tags = null; } }
  function buildTags(snap) {
    dropTags();
    var def = G1.stops[snap.stop];
    if (!def || snap.stop > 7) return;
    var prefix = snap.stop === 1 ? 'tag-gate-' : 'tag-' + def.choice + '-';
    var opts = def.options.map(function (op) {
      var full = t('g1.opt.s' + snap.stop + '.' + op.id, { short: snap.money.short });
      var m = AMOUNT.exec(full);
      return { id: op.id, art: prefix + op.id, label: m ? m[1] : full, tk: m ? m[2] : '' };
    });
    tags = createTags(host, player, opts, function (id) { if (!busy && o.onPick) o.onPick(id); }, {
      onPreview: function (id) { if (o.onPreview && !busy) o.onPreview(id); }
    });
  }
  function relayoutAll() { if (tags) tags.relayout(); }
  if (window.ResizeObserver) { ro = new ResizeObserver(relayoutAll); ro.observe(host); }
  function phase(name) { if (o.onPhase) o.onPhase(name); }

  // ---- a stop on screen -------------------------------------------------------------------------------------------------------------
  function showStop(snap, draw) {
    last = snap;
    setGroups(idsFor(snap, false), draw);
    setNotes(snap.notes.hand);
    if (snap.stop === 8) dropTags(); else buildTags(snap);
  }
  function enter(snap, tk, draw, same) { // goTo done: a newly mounted slice has every state group off (same: the slice on screen stays)
    if (tk !== token || dead) return;
    disp = at = snap.stop;
    if (!same) shown = {};
    showStop(snap, draw);
    busy = false;
    phase('arrive');
  }

  // ---- peek: hover or focus on a tag shows what the pick would leave (faint bag, thinner fan) ----------------------------------
  function unpeek() {
    peeked.forEach(function (id) {
      var e = elOf(id);
      if (e) e.classList.remove('sk-peek');
      if (!shown[id]) player.show(id, false);
    });
    if (peeked.length && shown['bag-empty'] === 1 && !shown['bag-groceries'] && !shown['bag-medicine']) player.show('bag-empty', true); // never next to a full bag
    peeked = [];
    if (last) setNotes(last.notes.hand);
  }
  function peek(snap, pv) {
    unpeek();
    if (busy || !pv || !pv.valid || snap.stop !== disp) return;
    var bag = snap.stop === 2 ? 'bag-groceries' : (snap.stop === 3 && pv.optId !== 'none' ? 'bag-medicine' : null);
    if (bag) {
      player.show('bag-empty', false);
      player.show(bag, true);
      var e = elOf(bag);
      if (e) e.classList.add('sk-peek');
      peeked.push(bag);
    }
    setNotes(pv.after.notes.hand);
  }

  // ---- a commit: the purchase lands, then she walks on ----------------------------------------------------------------------------
  function hold(ms) {
    return new Promise(function (res) {
      holdGo = function () { holdGo = null; clearTimeout(holdT); holdT = 0; res(); };
      if (ms <= 0) holdGo(); else holdT = setTimeout(function () { if (holdGo) holdGo(); }, ms);
    });
  }
  function commit(snap) {
    var tk = ++token, from = disp;
    busy = true;
    unpeek();
    phase('leave');
    if (tags) tags.fade(); // the tags fade out, then she walks
    setGroups(idsFor({ stop: from, choices: snap.choices, notes: snap.notes, loanTaken: snap.loanTaken }, true), false);
    setNotes(snap.notes.hand);
    hold(calm() ? 0 : HOLD_MS).then(function () {
      if (tk !== token || dead) return;
      dropTags();
      at = snap.stop;
      return player.goTo(snap.stop, { walk: true }).then(function () { enter(snap, tk, true); });
    });
  }
  function jump(snap) { // Back, reset, first mount: no hold, no walk
    var tk = ++token;
    busy = true;
    if (holdGo) holdGo();
    player.finishWalk();
    unpeek();
    dropTags();
    if (snap.stop === at) { enter(snap, tk, false, true); return; } // the slice on screen is the right one (Back during the purchase hold: no walk had started)
    player.goTo(snap.stop, { walk: false }).then(function () { enter(snap, tk, false); });
  }
  return {
    apply: function (snap, events, preview, opts) {
      if (dead) return;
      var ev = events || [], cut = !!(opts && opts.cut);
      if (preview && !ev.length && !cut) { peek(snap, preview); return; }
      if (cut || !disp || snap.stop === disp) { jump(snap); return; }
      commit(snap);
    },
    peek: function (snap, pv) { if (!dead) peek(snap || last, pv); },
    setPickable: function (b) { host.classList.toggle('sk-nopick', !b); },
    setReducedMotion: function (b) { reduced = !!b; player.setReducedMotion(reduced); },
    busy: function () { return busy || player.isWalking(); },
    finishWalk: function () { if (holdGo) holdGo(); player.finishWalk(); },
    destroy: function () {
      dead = true;
      token++;
      if (holdGo) holdGo();
      if (ro) ro.disconnect();
      dropTags();
      player.destroy();
    }
  };
}
