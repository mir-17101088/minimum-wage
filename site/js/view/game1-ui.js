// Game 1 view adapter ("A month on Tk 17,000", Zorina): the lean shell of the sketch game.
// What is left of the old panel: the one line of the stop (the legend), the counter (the odometer, one-word label, a faint preview of a hovered pick), the
// back arrow and the "Walk again" restart at the end. The choices are the tags in the scene (sketch/tags.js); the controller keeps its own option buttons hidden.
// No sheets, legends, receipt, captions or sources here. All reader text comes from the copy registry (js/view/copy.js, generated from copy/copy.json).
import { D } from '../data.js';
import { t, fmtTk } from './copy.js';
import { createOdometer } from '../fx/odometer.js';

const G1 = D.g1;
const INK = [16, 24, 40]; // the counter's ink (#101828) warms to amber as the money runs low
const AMBER = [204, 112, 0];
const WARM_FROM = 3000; // a tint starts here ...
const WARM_FULL = 1000; // ... and is full amber at Tk 1,000 left

function readoutText(snap) {
  return t(snap.readout.id, snap.readout.vars);
}

export function createGame1Ui({ rootEl, reducedMotion = false, finishWalk = null }) {
  let reduced = !!reducedMotion;
  let odo = null;
  let flagOdo = null;
  let pendingLine = null; // the next stop's line, held back while the old one fades out for a walk
  const labelEl = rootEl.querySelector('[data-role="counter-label"]');
  const pvEl = rootEl.querySelector('[data-role="counter-pv"]');
  const flagEl = rootEl.querySelector('[data-role="counter-flag"]');
  const lineEl = rootEl.querySelector('[data-role="legend"]');
  const endEl = rootEl.querySelector('[data-role="end"]');
  const endLineEl = rootEl.querySelector('[data-role="end-line"]');
  const endWwEl = rootEl.querySelector('[data-role="end-ww"]');

  // ---- generic hooks used by the shared view -------------------------------------------------------------------
  function legend(snap) { return t('g1.s' + snap.stop + '.line'); }
  function isEndStop(snap) { return snap.stop === 8; }
  function hasPreviewStep(snap) { return snap.stop >= 2 && snap.stop <= 7; }
  function customArea(snap) { return snap.stop === 8; } // the room: no options, the items in the picture are the choices

  function options(snap) {
    const def = G1.stops[snap.stop];
    return def.options.map((o) => ({ id: o.id, label: t('g1.opt.s' + snap.stop + '.' + o.id, { short: snap.money.short }) }));
  }
  function preselected(snap) {
    const def = G1.stops[snap.stop];
    return def.choice ? snap.choices[def.choice] : def.options[0].id;
  }
  function payLabel(snap) { return snap.stop === 8 ? t('g1.opt.s8.again') : ''; }
  function renderPreview() {}
  function renderArea(snap, area) { while (area.firstChild) area.removeChild(area.firstChild); }
  function focusEl() { return null; }

  // ---- the counter ----------------------------------------------------------------------------------------------
  function warmth(snap, kind) {
    if (kind === 'start') return 0;
    return Math.max(0, Math.min(1, (WARM_FROM - snap.money.left) / (WARM_FROM - WARM_FULL)));
  }
  function counter(snap, readoutEl) {
    if (!odo) {
      odo = createOdometer(readoutEl, { render: (kind, v) => fmtTk(v), flashClass: 'readout-flash', reducedMotion: reduced });
    }
    const kind = snap.readout.id === 'bal.start' ? 'start' : 'left'; // short and borrowed show Tk 0 left, with the red label beside it
    odo.set(kind, kind === 'start' ? snap.money.wage : snap.money.left);
    if (labelEl) labelEl.textContent = t('g1.counter.' + kind);
    const w = warmth(snap, kind);
    const c = [0, 1, 2].map((k) => Math.round(INK[k] + (AMBER[k] - INK[k]) * w));
    // the warm tint is a CSS variable, not an inline colour, so the gold flash of a change (a rule with more weight) still shows over it
    if (w > 0) readoutEl.style.setProperty('--warm', 'rgb(' + c.join(',') + ')'); else readoutEl.style.removeProperty('--warm');
    readoutEl.setAttribute('data-warm', w >= 1 ? 'full' : w > 0 ? 'some' : 'none');
    flag(snap);
  }
  /** The red label beside the counter: "Short Tk n" when the month costs more than she has, the loan when she borrowed. */
  function flag(snap) {
    if (!flagEl) return;
    if (!flagOdo) flagOdo = createOdometer(flagEl, { render: (kind, v) => (kind === 'owed' ? t('bal.borrowed', { owed: v }) : t('g1.flag.short', { short: v })), reducedMotion: reduced });
    const id = snap.readout.id;
    const kind = id === 'bal.short' ? 'short' : id === 'bal.borrowed' ? 'owed' : '';
    if (kind) flagOdo.set(kind, kind === 'owed' ? snap.money.owed : snap.money.short);
    flagEl.setAttribute('data-kind', kind);
    flagEl.classList.toggle('is-on', !!kind); // the text stays while it fades out, so it never jumps
  }
  /** A hovered or focused pick: what it would leave, faint beside the counter (null clears). */
  function showPreview(pv) {
    if (!pvEl) return;
    pvEl.textContent = pv && pv.valid ? t(pv.after.readout.id, pv.after.readout.vars) : '';
  }
  // ---- the end: the line, what she went without, the money (the room has nothing to tap) ----------------------------
  function endText(snap) { // returns the text shown ('' when the end is not on screen), so render() can announce it
    if (!endEl) return '';
    const on = snap.stop === 8 && !!snap.ending;
    endEl.hidden = !on;
    if (!on) return '';
    const m = snap.money;
    let line = t('end.' + snap.ending, { borrowed: m.borrowed, owed: m.owed, short: m.short, left: m.left, total: snap.receipt.total });
    if (snap.ending === 'E4' && m.left > 0) line += ' ' + t('end.E4_food', { left: m.left });
    endLineEl.textContent = line;
    endWwEl.textContent = snap.wentWithout.length ? t('ww.head') + ': ' + snap.wentWithout.map((id) => t('ww.' + id)).join(', ') + '.' : '';
    endWwEl.hidden = !snap.wentWithout.length;
    return endLineEl.textContent + (endWwEl.hidden ? '' : ' ' + endWwEl.textContent);
  }
  /** on: the line and the end text fade out for a walk; off: they fade back once the stop is on screen. */
  function setAway(on) {
    if (!on && pendingLine !== null && lineEl) lineEl.textContent = pendingLine; // swapped while it is still invisible
    if (!on) pendingLine = null;
    if (lineEl) lineEl.classList.toggle('is-away', !!on);
    if (endEl) endEl.classList.toggle('is-away', !!on);
  }

  function render(snap, events, c) {
    counter(snap, c.readoutEl);
    const end = endText(snap);
    pendingLine = null;
    if (lineEl && !reduced && !c.cut && events && events.length && c.prevSnap && c.prevSnap.stop !== snap.stop) { // a walk follows: the old line fades out first
      lineEl.textContent = legend(c.prevSnap);
      setAway(true);
      pendingLine = legend(snap);
    }
    showPreview(null);
    c.announce(end ? readoutText(snap) + '. ' + end : readoutText(snap)); // the live region is set once per change, with the final text (at the end: the end text too)
  }

  return {
    legend, options, preselected, payLabel, renderPreview,
    isEndStop, hasPreviewStep, customArea, renderArea, focusEl,
    render, showPreview, away: setAway,
    finishWalk() { if (finishWalk) finishWalk(); },
    setReducedMotion(v) {
      reduced = !!v;
      if (odo) odo.setReducedMotion(reduced);
      if (flagOdo) flagOdo.setReducedMotion(reduced);
    },
  };
}
