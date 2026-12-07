// Page entry for the games. Bundled to js/dist/boot.js by tools/bundle.mjs.
// Both games are full-viewport sketch walks on the same player (js/sketch/g1-scene.js, g2-scene.js); the choices are tags drawn over the art (js/sketch/tags.js).
// No WebGL, no sound, no vibration. ?test unlocks window.__MW__ (QA hook). Chrome 87 safe.
import * as g1Core from './core/game1.js';
import * as g2Core from './core/game2.js';
import { createGameView } from './view/game-view.js';
import { createGame1Ui } from './view/game1-ui.js';
import { createGame2Ui } from './view/game2-ui.js';
import { createSketchG1 } from './sketch/g1-scene.js';
import { createSketchG2 } from './sketch/g2-scene.js';
import { renderCloseSnapshot } from './view/close-snapshot.js';

const params = (() => {
  try { return new URLSearchParams(window.location.search); } catch (_) { return new URLSearchParams(''); }
})();
const TEST = params.has('test');

// ---- hero (Slice 5b): --vh follows innerHeight (the head script sets it first; here on resize/orientationchange, rAF-throttled, passive), and one
// IntersectionObserver pauses the hero's CSS animations while it is off-screen (.is-offscreen in css/hero.css) -------------------------------
(function heroLife() {
  const hero = document.querySelector('.hero--art');
  if (!hero) return;
  const root = document.documentElement;
  let raf = 0;
  function setVh() { raf = 0; root.style.setProperty('--vh', window.innerHeight * 0.01 + 'px'); }
  function onResize() { if (!raf) raf = window.requestAnimationFrame(setVh); }
  setVh();
  window.addEventListener('resize', onResize, { passive: true });
  window.addEventListener('orientationchange', onResize, { passive: true });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => { hero.classList.toggle('is-offscreen', !entries[0].isIntersecting); }, { threshold: 0.01 }).observe(hero);
  }
})();

// ---- reduced motion: initial value plus a live change listener ------------------------------------------------------------
const mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
let reducedMotion = !!(mq && mq.matches);

// ---- links to the sources list: a closed <details> does not open on a hash jump in Chrome 87, so open it ---------------------
function openSources() {
  const d = document.getElementById('sources');
  if (d && d.tagName === 'DETAILS') d.open = true;
}
document.addEventListener('click', (e) => {
  const a = e.target && e.target.closest ? e.target.closest('a[href="#sources"]') : null;
  if (a) openSources();
});
window.addEventListener('hashchange', () => { if (window.location.hash === '#sources') openSources(); });
if (window.location.hash === '#sources') openSources();

const games = {};       // id -> { id, section, host, view, pic, ui, started }

/** Run a layout change (a game swapping its static summary for the live panel, the lead-in stage taking its height) without moving what the reader is looking at:
 *  the element under the middle of the screen keeps its place, so a jump or a restored scroll position past a game (a link to a chart below it) does not slide. */
function keepPosition(change, inside) {
  const a = document.elementFromPoint(Math.round(window.innerWidth / 2), Math.round(window.innerHeight / 2));
  const t0 = a ? a.getBoundingClientRect().top : 0;
  change();
  if (!a || (inside && inside.contains(a))) return;
  const d = a.getBoundingClientRect().top - t0;
  if (Math.abs(d) > 1) window.scrollBy(0, d);
}

// ---- Game 1 ---------------------------------------------------------------------------------------------------------------
// The choices are the tags drawn over the art; the controller commits on one tap; isBusy() is the scene's walk.
function initGame1() {
  const g = games.g1;
  if (g.view) return;
  const section = g.section;
  const closeSnap = document.getElementById('close-snapshot');
  const saveData = document.documentElement.classList.contains('save-data');
  const ui = createGame1Ui({ rootEl: section, reducedMotion, finishWalk: () => { if (g.pic) g.pic.finishWalk(); } });
  const pic = createSketchG1(g.host, {
    reducedMotion,
    saveData,
    onPick: (optId) => { if (g.view) g.view.tap(optId); },
    onPhase: (p) => ui.away(p === 'leave'),
    onPreview: (optId) => {
      if (!g.view) return;
      const pv = optId ? g1Core.preview(g.view.getState(), optId) : null;
      pic.peek(g.view.getSnapshot(), pv);
      ui.showPreview(pv);
    },
  });
  g.ui = ui;
  g.pic = pic;

  g.view = createGameView({
    rootEl: section,
    core: g1Core,
    ui,
    reducedMotion,
    isBusy: () => pic.busy(),
    onState(snap, events, opts) {
      pic.apply(snap, events, null, opts);
      if (closeSnap && snap.stop === 8) renderCloseSnapshot(closeSnap, snap); // #close-snapshot was removed 7 Dec; kept null-safe
    },
  });
  keepPosition(() => section.classList.add('is-live'), section); // hides the static summary, shows the game
}

// ---- Game 2 ---------------------------------------------------------------------------------------------------------------
// Game 2 v2: the choices are cards in the HUD (view/game2-ui.js): one tap (or Enter/Space) on a card commits it through the controller's tap (same lock and
// isBusy() as Game 1's tags); the scene only walks Kabir between the stops.
function initGame2() {
  const g = games.g2;
  if (g.view) return;
  const section = g.section;
  const saveData = document.documentElement.classList.contains('save-data');
  const ui = createGame2Ui({
    rootEl: section,
    reducedMotion,
    finishWalk: () => { if (g.pic) g.pic.finishWalk(); },
    onGo: (optId) => { if (g.view) g.view.tap(optId); },
  });
  const pic = createSketchG2(g.host, {
    reducedMotion,
    saveData,
    onPhase: (p) => ui.away(p === 'leave'),
  });
  g.ui = ui;
  g.pic = pic;
  g.view = createGameView({
    rootEl: section,
    core: g2Core,
    ui,
    reducedMotion,
    isBusy: () => pic.busy(),
    onState(snap, events, opts) {
      pic.apply(snap, events, null, opts);
    },
  });
  keepPosition(() => { section.classList.add('is-live'); }, section);
}

// ---- reduced motion: one setter for the views and the pictures (live: the mq change event) ----------------------------------
function setReducedMotion(val) {
  reducedMotion = !!val;
  document.documentElement.classList.toggle('reduced-motion', reducedMotion);
  Object.keys(games).forEach((id) => {
    const g = games[id];
    if (g.view) g.view.setReducedMotion(reducedMotion);
    if (g.pic) g.pic.setReducedMotion(reducedMotion);
  });
}
if (mq) {
  const onChange = (e) => setReducedMotion(e.matches);
  if (mq.addEventListener) mq.addEventListener('change', onChange);
  else if (mq.addListener) mq.addListener(onChange);
}
document.documentElement.classList.toggle('reduced-motion', reducedMotion);

// ---- lazy start: build the view when the game is near -----------------------------------------------------------------------
const gameOn = new Set();                   // runs in view: the kit's back-to-top button steps aside while any is
let leadOn = false;                         // Game 2's lead-in is in view: the button steps aside there too
function syncGameOnClass() { document.documentElement.classList.toggle('game-on', gameOn.size > 0 || leadOn); }
// the closing section (the snapshot and its caption) owns the bottom of the screen too: the button steps aside while any of #close is in view (the kit's story.js already hides it over the footer)
{
  const closeEl = document.getElementById('close');
  if (closeEl && typeof IntersectionObserver !== 'undefined') {
    new IntersectionObserver((es) => { document.documentElement.classList.toggle('close-on', es[es.length - 1].isIntersecting); }).observe(closeEl);
  }
}

function startGame(id) {
  const g = games[id];
  if (g.started) return;
  g.started = true;
  if (id === 'g1') initGame1(); else initGame2();
  // the game owns the bottom of the screen while it is in view: the kit's back-to-top button steps aside (css/game.css: .game-on .to-top)
  const run = g.section.querySelector('.game__run');
  if (run && typeof IntersectionObserver !== 'undefined') {
    new IntersectionObserver((es) => {
      if (es[es.length - 1].isIntersecting) gameOn.add(id); else gameOn.delete(id);
      syncGameOnClass();
    }).observe(run);
  }
  const lead = id === 'g2' ? document.querySelector('.g2-lead') : null;
  if (lead && typeof IntersectionObserver !== 'undefined') {
    new IntersectionObserver((es) => { leadOn = es[es.length - 1].isIntersecting; syncGameOnClass(); }).observe(lead);
  }
}

function registerGame(id, section, host, extra) {
  games[id] = Object.assign({ id, section, host, view: null, pic: null, ui: null, started: false }, extra || {});
  const go = () => startGame(id);
  const nearEl = extra && extra.nearEl ? extra.nearEl : section;
  if (typeof IntersectionObserver === 'undefined') { go(); return; }
  // start while the reader is still about a screen and a half away
  const io = new IntersectionObserver((entries) => {
    for (let i = 0; i < entries.length; i++) {
      if (entries[i].isIntersecting) { io.disconnect(); go(); return; }
    }
  }, { rootMargin: '150% 0px 150% 0px' });
  io.observe(nearEl);
}

(function registerGames() {
  const s1 = document.getElementById('game1');
  const h1 = s1 && s1.querySelector('[data-role="stage-host"]');
  if (s1 && h1) registerGame('g1', s1, h1);
  const s2 = document.getElementById('game2');
  const h2 = s2 && s2.querySelector('[data-role="stage-host"]');
  const run = document.getElementById('g2-run');
  if (s2 && h2 && run) registerGame('g2', s2, h2, { nearEl: run });
})();

// ---- QA hook: only under ?test -----------------------------------------------------------------------------------------------
if (TEST) {
  window.__MW__ = {
    start: () => { if (games.g1) startGame('g1'); },
    startG2: () => { if (games.g2) startGame('g2'); },
    g1: () => (games.g1 ? games.g1.view : null),
    g2: () => (games.g2 ? games.g2.view : null),
    getG1Snap: () => (games.g1 && games.g1.view ? games.g1.view.getSnapshot() : null),
    g1Busy: () => !!(games.g1 && games.g1.pic && games.g1.pic.busy()),
    g2Busy: () => !!(games.g2 && games.g2.pic && games.g2.pic.busy()),
    getG2Snap: () => (games.g2 && games.g2.view ? games.g2.view.getSnapshot() : null),
  };
}
