/* js/view/steps.js: scroll steps and draw-on-view for the page's held graphics, with ONE IntersectionObserver.
   No scroll listener, no GSAP, never TDS.steps. Chart 1+2 uses steps(); charts 3 and 4 use once(); Slice 5 reuses steps() for the lead-in.

   steps(cards, cb)   cards: elements in step order; cb(i, card) runs when the active card changes, on the way down and on the way back up.
                      A card is active once its top passes the hand-over line (phones: 86% down the screen, from 960px up: 80%); with
                      several cards past the line the latest one wins; between cards the last state stays. Returns { current() }.
   once(el, fn)       fn() runs once, when the element is 25% visible inside the same line.
   Chrome 87 safe: IntersectionObserver, matchMedia(), nothing newer. Without IntersectionObserver the first card is active and every
   once() runs at once, so the page is complete either way. */

const groups = [];
const onces = [];
let io = null;
let wide = null;

function margin() {
  return wide && wide.matches ? '0px 0px -20% 0px' : '0px 0px -14% 0px';
}

function onEntries(entries) {
  const touched = [];
  for (let k = 0; k < entries.length; k++) {
    const e = entries[k];
    for (let g = 0; g < groups.length; g++) {
      const i = groups[g].cards.indexOf(e.target);
      if (i < 0) continue;
      if (e.isIntersecting) groups[g].inView[i] = true; else delete groups[g].inView[i];
      if (touched.indexOf(groups[g]) < 0) touched.push(groups[g]);
    }
    for (let o = 0; o < onces.length; o++) {
      const w = onces[o];
      if (w.el === e.target && !w.done && e.isIntersecting && e.intersectionRatio >= 0.25) {
        w.done = true;
        io.unobserve(w.el);
        w.fn();
      }
    }
  }
  for (let t = 0; t < touched.length; t++) {
    const grp = touched[t];
    let hi = -1;
    for (const key in grp.inView) hi = Math.max(hi, +key);
    if (hi > -1 && hi !== grp.current) {
      grp.current = hi;
      grp.cb(hi, grp.cards[hi]);
    }
  }
}

function build() {
  if (io) io.disconnect();
  io = new IntersectionObserver(onEntries, { rootMargin: margin(), threshold: [0, 0.25] });
  for (let g = 0; g < groups.length; g++) {
    groups[g].inView = {};
    for (let i = 0; i < groups[g].cards.length; i++) io.observe(groups[g].cards[i]);
  }
  for (let o = 0; o < onces.length; o++) if (!onces[o].done) io.observe(onces[o].el);
}

function start() {
  if (io) return;
  wide = window.matchMedia ? window.matchMedia('(min-width: 960px)') : null;
  build();
  if (wide) {
    if (wide.addEventListener) wide.addEventListener('change', build);
    else if (wide.addListener) wide.addListener(build);
  }
}

export function steps(cards, cb) {
  const grp = { cards, cb, inView: {}, current: -1 };
  groups.push(grp);
  if (!('IntersectionObserver' in window)) {
    grp.current = 0;
    cb(0, cards[0]);
  } else if (io) {
    for (let i = 0; i < cards.length; i++) io.observe(cards[i]);
  } else {
    start();
  }
  return { current: () => grp.current };
}

export function once(el, fn) {
  if (!('IntersectionObserver' in window)) {
    fn();
    return;
  }
  onces.push({ el, fn, done: false });
  if (io) io.observe(el); else start();
}
