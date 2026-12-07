/* js/view/charts.js: Charts 1+2, 3 and 4 as 2D HTML/CSS plots, drawn from D.charts only (js/data.charts.js carries nothing else; never the game data).
   Each figure's title, sub, data table and notes are static HTML from gen.py; this file builds the plot and, with JS on, the table is hidden.
   Chart 1+2 (#chart-12): the living-wage ladder; gen.py writes it as static HTML and this lights it step by step, driven by steps.js.
   Chart 3 (#chart-3): sector strip, draws once. Chart 4 (#chart-4): dot ladder, draws once.
   Chrome 87 safe: no optional catch, no Array.at, no replaceAll on regex, no :is(). */
import { D } from '../data.charts.js';
import { steps, once } from './steps.js';

const C = D.charts;
const TDS = window.TDS || {};

/* ---- small DOM helpers ------------------------------------------------------------------------------------------ */
function h(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}
function put(parent) {
  for (let i = 1; i < arguments.length; i++) if (arguments[i]) parent.appendChild(arguments[i]);
  return parent;
}
function css(el, vars) {
  for (const k in vars) el.style.setProperty(k, vars[k]);
  return el;
}
const NS = 'http://www.w3.org/2000/svg';
function sv(tag, attrs) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  return e;
}
const num = (v) => Math.round(v).toLocaleString('en-US');
const reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

/* A one-line tooltip for a row: tap, focus or hover; Escape or a tap elsewhere closes it. */
function tipper(plot) {
  const tip = h('div', 'c-tip');
  tip.setAttribute('role', 'tooltip');
  tip.hidden = true;
  put(plot, tip);
  let on = null;
  function hide() { tip.hidden = true; on = null; }
  function show(row, text) {
    tip.textContent = text;
    tip.hidden = false;
    const pr = plot.getBoundingClientRect(), rr = row.getBoundingClientRect();
    tip.style.top = Math.round(rr.bottom - pr.top + 4) + 'px';
    on = row;
  }
  document.addEventListener('click', (e) => { if (on && !on.contains(e.target)) hide(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hide(); });
  return {
    add(row, text) {
      row.setAttribute('tabindex', '0');
      row.setAttribute('role', 'group');
      row.setAttribute('aria-label', row.getAttribute('data-label') + '. ' + text);
      let t0 = 0;   /* a tap focuses the row first and then clicks it: the click must not undo the show */
      row.addEventListener('click', () => { if (Date.now() - t0 < 400) return; if (on === row) hide(); else show(row, text); });
      row.addEventListener('focus', () => { t0 = Date.now(); show(row, text); });
      row.addEventListener('blur', hide);
      if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
        row.addEventListener('mouseenter', () => show(row, text));
        row.addEventListener('mouseleave', hide);
      }
    },
    hide,
  };
}

/* ======================================================================================================================
   Chart 1+2: the ladder (session 14). gen.py writes the whole ladder as static HTML (the no-JS view: every measure labelled); this only lights it,
   one step per card: the measure whose data-at is the step is lit (ink tick, label, gap bracket), earlier ones stay as grey labels, later ones are
   small grey ticks; the second wage (data-from/data-upto) shows on the decent-life card. Transform and opacity only: nothing here touches layout. */
function buildC12(fig) {
  const c = C.c12, L = c.ladder, plot = fig.querySelector('.chart__plot'), root = fig.querySelector('.c12lad');
  if (!root || !L) throw new Error('ladder markup missing');
  const tips = tipper(plot);
  const tipOf = {};
  L.measures.forEach((m) => { tipOf[m.k] = m.tip; });
  const ms = Array.prototype.slice.call(root.querySelectorAll('.c12lad__m[data-at]'));
  ms.forEach((el) => { const t = tipOf[el.getAttribute('data-k')]; if (t) tips.add(el, t); });
  const brs = {};
  Array.prototype.forEach.call(root.querySelectorAll('.c12lad__br'), (el) => { brs[el.getAttribute('data-for')] = el; });
  const timed = Array.prototype.slice.call(root.querySelectorAll('[data-from]'));
  plot.setAttribute('data-built', '1');

  const cards = Array.prototype.slice.call(document.querySelectorAll('#chart-12-run .chart-cards [data-step]'));
  cards.sort((a, b) => +a.getAttribute('data-step') - +b.getAttribute('data-step'));
  let now = -1;
  function step(i) {
    if (i === now) return;
    now = i;
    root.setAttribute('data-step', String(i));
    for (let k = 0; k < ms.length; k++) {
      const at = +ms[k].getAttribute('data-at'), key = ms[k].getAttribute('data-k');
      ms[k].classList.toggle('is-lit', at === i);
      ms[k].classList.toggle('is-past', at < i);
      ms[k].setAttribute('tabindex', at === i ? '0' : '-1');   /* only the lit tick is a stop */
      if (brs[key]) brs[key].classList.toggle('is-on', at === i);
    }
    for (let k = 0; k < timed.length; k++) {
      timed[k].classList.toggle('is-on', +timed[k].getAttribute('data-from') <= i && i <= +timed[k].getAttribute('data-upto'));
    }
    tips.hide();
  }
  step(0);
  steps(cards, (i) => step(i));
}

/* ======================================================================================================================
   Chart 3: sector strip. Ten bars (highest first, RMG at its rank in gold), a dotted guide at the old minimum, the other sectors as
   a rug of 1 px ticks on the same axis. Draws once on entering view; the gold bar then extends from the guide to Tk 17,000. */
function buildC3(fig) {
  const c = C.c3, plot = fig.querySelector('.chart__plot'), max = c.axisMax;
  plot.setAttribute('role', 'img');
  plot.setAttribute('aria-label', c.alt);
  const root = h('div', 'c3');
  const rows = h('div', 'c3__rows');
  const ov = h('div', 'c3__ov');
  const gd = css(sv('svg', { class: 'c3__guide', 'aria-hidden': 'true', focusable: 'false' }), { '--x': (c.guide.value / max * 100) + '%' });
  gd.appendChild(sv('line', { x1: '1', y1: '0', x2: '1', y2: '100%' }));
  put(ov, gd, css(h('p', 'c3__gl', c.ann[1]), { '--x': (c.guide.value / max * 100) + '%' }));   /* annotation 2, on the guide */
  put(rows, ov);
  c.rows.forEach((r, n) => {
    const isG = r.k === 'rmg';
    const row = h('div', 'c3__row' + (isG ? ' is-rmg' : ''));
    css(row, { '--i': n });
    row.setAttribute('data-k', r.k);
    const name = put(h('div', 'c3__name'), h('span', 'c3__rk', String(n + 1)), document.createTextNode(r.label));
    const trk = h('div', 'c3__trk');
    if (isG) {
      put(trk, css(h('i', 'c3__bar c3__bar--g'), { '--w': (c.guide.value / max * 100) + '%' }),
        css(h('i', 'c3__bar c3__bar--g c3__raise'), { '--a': (c.guide.value / max * 100) + '%', '--w': ((r.plot - c.guide.value) / max * 100) + '%' }));
    } else {
      put(trk, css(h('i', 'c3__bar'), { '--w': (r.plot / max * 100) + '%' }));
    }
    put(row, name, trk, h('div', 'c3__val', num(r.value)));
    if (isG && r.chip) put(row, h('span', 'caveat c3__chip', r.chip));
    put(rows, row);
  });
  /* rug: one tick per remaining sector, labelled at its two ends */
  const rug = h('div', 'c3__rug');
  const strip = h('div', 'c3__strip');
  c.rug.forEach((r) => put(strip, css(h('i', 'c3__tickmark'), { '--x': (r.plot / max * 100) + '%' })));
  put(rug, h('div', 'c3__name c3__name--rug', c.rugLabels.label), strip);
  const lo = c.rug[c.rug.length - 1], hi = c.rug[0];
  const ends = h('div', 'c3__ends');
  put(ends, css(h('p', 'c3__end c3__end--lo', c.rugLabels.lo), { '--x': (lo.plot / max * 100) + '%' }),
    css(h('p', 'c3__end c3__end--hi', c.rugLabels.hi), { '--x': (hi.plot / max * 100) + '%' }));
  put(root, rows, rug, ends);   /* annotation 1 repeats the title (third of 27), so it is not drawn; the table and alt text carry it */
  put(plot, root);
  plot.setAttribute('data-built', '1');
  if (reduce) root.classList.add('is-drawn'); else once(fig, () => root.classList.add('is-drawn'));
}

/* ======================================================================================================================
   Chart 4: dot ladder from Tk 17,000 (the gold zero rule), US cents added to one shirt. Lane 1 gold (GLWC Tk 25,166), lane 2 grey (the
   Tk 32,000 opening proposal). Each lane has two rows: sewing time only (a dot) and the whole wage bill (a span). The dot draws first,
   the span 400 ms later. */
function buildC4(fig) {
  const c = C.c4, plot = fig.querySelector('.chart__plot'), max = c.axisMax;
  plot.setAttribute('role', 'img');
  plot.setAttribute('aria-label', c.alt);
  const root = h('div', 'c4');
  const pct = (v) => (v / max * 100) + '%';
  const head = h('div', 'c4__head');
  put(head, h('p', 'c4__axh', c.axis.head), h('p', 'c4__unit', c.axis.unit), h('p', 'c4__mk', c.axis.note));
  const lanes = h('div', 'c4__lanes');
  c.lanes.forEach((lane) => {
    const ln = h('div', 'c4__lane' + (lane.gold ? ' is-gold' : ' is-grey'));
    put(ln, h('p', 'c4__ll', lane.label));
    const rowsEl = put(h('div', 'c4__rows'), h('i', 'c4__zero'));
    lane.rows.forEach((r) => {
      const row = h('div', 'c4__row');
      row.setAttribute('data-k', lane.k + '-' + r.k);
      const trk = h('div', 'c4__trk');
      if (r.dot != null) {
        put(trk, css(h('i', 'c4__dot'), { '--x': pct(r.dot) }), css(h('span', 'c4__v c4__v--r', r.val), { '--x': pct(r.dot) }));
      } else {
        put(trk, css(h('i', 'c4__span'), { '--x': pct(r.span[0]), '--w': pct(r.span[1] - r.span[0]) }), (r.span[1] <= 60 ? css(h('span', 'c4__v c4__v--e', r.val), { '--x': pct(r.span[1]) }) : css(h('span', 'c4__v c4__v--l', r.val), { '--x': pct(r.span[0]) })));
      }
      put(row, h('div', 'c4__rl', r.label), trk);
      put(rowsEl, row);
    });
    put(ln, rowsEl);
    if (lane.ann) put(ln, h('p', 'c4__ann', lane.ann));
    put(lanes, ln);
  });
  put(root, head, lanes);
  put(plot, root);
  plot.setAttribute('data-built', '1');
  if (reduce) root.classList.add('is-drawn'); else once(fig, () => root.classList.add('is-drawn'));
}

/* ---- boot: build each figure lazily, near the viewport; if anything throws the data table stays visible ---------------------- */
function mount(id, build) {
  const fig = document.getElementById(id);
  if (!fig) return;
  const run = () => {
    try { build(fig); } catch (err) {
      fig.classList.add('chart--failed');
      if (window.console) console.warn('chart ' + id + ' not drawn:', err && err.message);
    }
  };
  if (TDS.lazy) TDS.lazy(fig, run); else run();
}
mount('chart-12', buildC12);
mount('chart-3', buildC3);
mount('chart-4', buildC4);
