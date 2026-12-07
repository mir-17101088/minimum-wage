// Game 2 view adapter, v2 (Mir, 7 Dec 2026): "The factory owner's calculations" as one shirt and three hands.
// The money panel (always on screen): what the buyer pays, materials and running costs, workers' wages and what Kabir keeps or loses, as an SVG bar and
// four rows, with the big figure on top. The scene text says who decides (the law, the buyer, Kabir), the line and the question. The choices are cards:
// one tap (or Enter/Space) on a card commits it: the panel animates to that card's numbers and onGo -> the controller's tap locks and walks on.
// At the gate (stop 4): the verdict, who paid for the higher wage (buyer, Kabir, workers), "What if" toggles that change the buyer's answer or the wage in
// place (the controller's sandbox), and the 2-3% line; "Start again" is the controller's Pay button. All reader text comes from js/view/copy.js.
// Numbers come from the core snapshot (G2_DATA, built by gen.py from verified-numbers.json ids). Chrome 87 safe: no ?. or ??.
import { t } from './copy.js';
import { money, setChoiceAtEnd, ceoRange, breakEven } from '../core/game2.js';
import { G2_DATA } from '../data.js';

const OPTS = { 1: ['go'], 2: ['yes', 'no', 'cut'], 3: ['w12500', 'w17000', 'w25166'] };
const SVGNS = 'http://www.w3.org/2000/svg';
// the bar: the costs are drawn as a fixed 84 of 300 units (with a break mark); the last 96 cents above them fill the other 216
const CX = 84, SPAN = 216, RANGE = 96;

function cents(v) { return '~' + Math.round(Math.abs(v)) + '¢'; }
function usd(v) { return '$' + (v / 100).toFixed(2); }
function lakh(v) { return String(Math.round(v * 10) / 10).replace(/\.0$/, ''); }

/** The label of an option at a stop (also the hidden controller button). */
export function optionLabel(snap, id) { return t('g2.opt.' + id); }

export function createGame2Ui({ rootEl, reducedMotion = false, finishWalk = null, onGo = null }) {
  let reduced = !!reducedMotion;
  let pick = null;          // the card tapped at this stop (committed through onGo)
  let stopShown = 0;
  let ctx = null;           // the controller's render context of the last render (sandboxApply, getState, announce)
  let snapNow = null;
  const shown = { price: G2_DATA.fobCents, wages: G2_DATA.wageCents.w12500 };
  let raf = 0;

  const $ = (role) => rootEl.querySelector('[data-role="' + role + '"]');
  const el = {
    head: $('panel-head'), num: $('readout'), tk: $('panel-tk'), month: $('panel-month'), tick: $('bar-tick'), tickv: $('bar-tickv'),
    price: $('row-price'), other: $('row-other'), wages: $('row-wages'), kept: $('row-kept'), keptLabel: $('row-kept-label'),
    panel: $('panel'), who: $('who'), q: $('question'), line: $('legend'), scene: $('scene'), cards: $('cards'), end: $('end'),
  };
  const bars = {};
  Array.prototype.forEach.call(rootEl.querySelectorAll('.g2-bar [data-b]'), (n) => { bars[n.getAttribute('data-b')] = n; });

  // ---- the money panel ---------------------------------------------------------------------------------------------
  function X(c) { return CX + (c - G2_DATA.otherCents) / RANGE * SPAN; }
  function drawPanel(price, wages) {
    const kept = price - G2_DATA.otherCents - wages;
    const loss = kept < -0.5;
    const wEnd = X(G2_DATA.otherCents + wages), pEnd = X(price);
    bars.wage.setAttribute('width', Math.max(0, wEnd - CX).toFixed(2));
    bars.kept.setAttribute('x', wEnd.toFixed(2));
    bars.kept.setAttribute('width', Math.max(0, pEnd - wEnd).toFixed(2));
    bars.loss.setAttribute('x', pEnd.toFixed(2));
    bars.loss.setAttribute('width', Math.max(0, wEnd - pEnd).toFixed(2));
    el.tick.style.left = (pEnd / 300 * 100).toFixed(3) + '%';
    el.tickv.textContent = usd(price);
    el.num.textContent = cents(kept);
    el.num.classList.toggle('is-loss', loss);
    const tkv = Math.round(Math.abs(kept) * G2_DATA.tkPerUsd / 100);
    el.tk.textContent = t(loss ? 'g2.panel.tk.loss' : 'g2.panel.tk', { tk: tkv });
    el.head.textContent = t(loss ? 'g2.panel.head.loses' : 'g2.panel.head.keeps');
    el.price.textContent = usd(price);
    el.other.textContent = '~' + usd(G2_DATA.otherCents);
    el.wages.textContent = cents(wages);
    el.kept.textContent = cents(kept);
    el.kept.classList.toggle('is-loss', loss);
    el.keptLabel.textContent = t(loss ? 'g2.panel.loses' : 'g2.panel.keeps');
    el.panel.classList.toggle('is-loss', loss);
  }
  function tweenTo(price, wages) {
    if (raf) { cancelAnimationFrame(raf); raf = 0; }
    const from = { price: shown.price, wages: shown.wages };
    if (reduced || !window.requestAnimationFrame || (from.price === price && from.wages === wages)) {
      shown.price = price; shown.wages = wages; drawPanel(price, wages); return;
    }
    let t0 = 0;
    const D = 650;
    const step = (ts) => {
      if (!t0) t0 = ts;
      const p = Math.min(1, (ts - t0) / D), e = 1 - Math.pow(1 - p, 3);
      shown.price = from.price + (price - from.price) * e;
      shown.wages = from.wages + (wages - from.wages) * e;
      drawPanel(shown.price, shown.wages);
      if (p < 1) raf = requestAnimationFrame(step); else { raf = 0; shown.price = price; shown.wages = wages; drawPanel(price, wages); }
    };
    raf = requestAnimationFrame(step);
  }
  function monthLine(snap, m) {
    if (!snap.raised && !(pick === 'go' && snap.stop === 1)) return t('g2.month.before');
    if (m.wage === 'w12500') return t('g2.month.w12500', { tk: G2_DATA.raiseTk });
    return t('g2.month.' + m.wage, { lakh: lakh(m.lakh) });
  }
  function srText(m) {
    return t(m.loss ? 'g2.sr.loses' : 'g2.sr.keeps', { price: usd(m.price), wages: cents(m.wages), kept: cents(m.kept), tk: m.keptTk });
  }
  /** The shirt a pick at this stop would give (null pick: the committed shirt). */
  function moneyFor(snap, id) {
    if (!id) return snap.money;
    if (snap.stop === 1) return money('no', 'w17000');
    if (snap.stop === 2) return money(id, 'w17000');
    if (snap.stop === 3) return money(snap.choices.buyer, id);
    return snap.money;
  }
  function showMoney(snap, m) {
    tweenTo(m.price, m.wages);
    el.month.textContent = monthLine(snap, m);
  }

  // ---- the cards ---------------------------------------------------------------------------------------------------
  function node(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function effect(snap, id) {
    if (snap.stop === 1) return t('g2.opt.go.sub', { c: cents(G2_DATA.raiseCents) });
    const m = moneyFor(snap, id);
    return t(m.loss ? 'g2.eff.loses' : 'g2.eff.keeps', { c: cents(m.kept) });
  }
  function buildCards(snap) {
    const box = el.cards;
    while (box.firstChild) box.removeChild(box.firstChild);
    const list = OPTS[snap.stop];
    box.hidden = !list;
    if (!list) return;
    list.forEach((id) => {
      const b = node('button', 'g2-card');
      b.type = 'button';
      b.setAttribute('data-opt', id);
      b.appendChild(node('span', 'g2-card__t', t('g2.opt.' + id)));
      const sub = node('span', 'g2-card__s');
      if (snap.stop > 1) sub.appendChild(node('span', 'g2-card__why', t('g2.opt.' + id + '.sub') + ' · '));
      const m = moneyFor(snap, id);
      const eff = node('span', 'g2-card__eff' + (snap.stop > 1 && m.loss ? ' is-loss' : ''), effect(snap, id));
      sub.appendChild(eff);
      b.appendChild(sub);
      b.addEventListener('click', () => choose(snap, id));
      box.appendChild(b);
    });
  }
  function choose(snap, id) {
    // one tap commits: the controller's tap (onGo) locks, re-renders (the panel then tweens to this card's shirt) and walks on.
    // While a walk or the tap lock is on, the controller ignores the tap and nothing here moves.
    if (onGo) { onGo(id); return; }
    pick = id;
    showMoney(snap, moneyFor(snap, id));
  }

  // ---- the verdict --------------------------------------------------------------------------------------------------
  function paidRow(who, v, text) {
    const li = node('li', 'g2-paid__row');
    li.setAttribute('data-who', who);
    li.appendChild(node('span', 'g2-paid__who', t('g2.party.' + who)));
    const svg = document.createElementNS(SVGNS, 'svg');
    svg.setAttribute('class', 'g2-paid__bar');
    svg.setAttribute('viewBox', '0 0 120 14');
    svg.setAttribute('preserveAspectRatio', 'none');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    const axis = document.createElementNS(SVGNS, 'line');
    axis.setAttribute('class', 'g2-paid__axis');
    axis.setAttribute('x1', '60'); axis.setAttribute('x2', '60'); axis.setAttribute('y1', '0'); axis.setAttribute('y2', '14');
    svg.appendChild(axis);
    if (Math.abs(v) >= 0.5) {
      const w = Math.min(58, Math.abs(v) * 1.3);
      const r = document.createElementNS(SVGNS, 'rect');
      r.setAttribute('class', 'g2-paid__fill g2-paid__fill--' + who + (v < 0 ? ' is-gain' : ''));
      r.setAttribute('x', (v >= 0 ? 60 : 60 - w).toFixed(2)); r.setAttribute('width', w.toFixed(2));
      r.setAttribute('y', '2'); r.setAttribute('height', '10');
      svg.appendChild(r);
    }
    li.appendChild(svg);
    li.appendChild(node('span', 'g2-paid__v', text));
    return li;
  }
  function endKey(snap) { return 'g2.end.' + snap.ending + '.body' + (snap.ending === 'workers' ? '.' + snap.choices.buyer : ''); }
  function renderEnd(snap) {
    const box = el.end;
    while (box.firstChild) box.removeChild(box.firstChild);
    const on = snap.stop === 4 && !!snap.ending;
    box.hidden = !on;
    if (!on) return '';
    const m = snap.money, D = G2_DATA;
    const title = node('h3', 'g2-end__title', t('g2.end.' + snap.ending + '.title'));
    title.setAttribute('tabindex', '-1');
    title.setAttribute('data-role', 'end-title');
    box.appendChild(title);
    const body = t(endKey(snap), {
      kept: cents(m.kept), before: cents(D.keptBefore), short: m.worker.shortLiving, raise: snap.ending === 'workers' ? D.raiseTk : cents(D.raiseCents),
      lakh: lakh(m.lakh), even: usd(breakEven()),
    });
    box.appendChild(node('p', 'g2-end__body', body));
    box.appendChild(node('p', 'g2-end__h', t('g2.paid.head')));
    const ul = node('ul', 'g2-paid');
    const pb = m.paid.buyer, pk = m.paid.kabir;
    ul.appendChild(paidRow('buyer', pb, pb >= 0.5 ? t('g2.paid.buyer.more', { c: cents(pb) }) : pb <= -0.5 ? t('g2.paid.buyer.back', { c: cents(pb) }) : t('g2.paid.buyer.none')));
    ul.appendChild(paidRow('kabir', pk, pk >= 0.5 ? t('g2.paid.kabir.gave', { c: cents(pk) }) : pk <= -0.5 ? t('g2.paid.kabir.gained', { c: cents(pk) }) : t('g2.paid.kabir.none')));
    ul.appendChild(paidRow('workers', m.paid.workers, m.paid.workers ? t('g2.paid.workers.lost', { tk: D.raiseTk }) : t('g2.paid.workers.got', { tk: m.worker.tk })));
    box.appendChild(ul);
    // "What if": change the buyer's answer or the wage in place (the controller's sandbox re-renders with the new verdict)
    const wi = node('div', 'g2-whatif');
    wi.setAttribute('role', 'group');
    wi.setAttribute('aria-label', t('g2.whatif.aria'));
    [['buyer', OPTS[2], (id) => usd(D.priceCents[id])], ['wage', OPTS[3], (id) => 'Tk ' + D.wageTk[id].toLocaleString('en-US')]].forEach((row) => {
      const r = node('div', 'g2-whatif__row');
      r.appendChild(node('p', 'g2-whatif__h', t('g2.whatif.' + row[0])));
      row[1].forEach((id) => {
        const b = node('button', 'g2-whatif__b', row[2](id));
        b.type = 'button';
        b.setAttribute('data-k', row[0]);
        b.setAttribute('data-v', id);
        b.setAttribute('aria-pressed', snap.choices[row[0]] === id ? 'true' : 'false');
        b.addEventListener('click', () => {
          if (!ctx || !ctx.sandboxApply) return;
          ctx.sandboxApply(setChoiceAtEnd(ctx.getState(), row[0], id));
        });
        r.appendChild(b);
      });
      wi.appendChild(r);
    });
    box.appendChild(wi);
    const ceo = ceoRange();
    box.appendChild(node('p', 'g2-end__sens', t('g2.end.sens', { before: cents(D.keptBefore), range: '~' + Math.round(ceo[0]) + '-' + Math.round(ceo[1]) + '¢' })));
    return title.textContent + ' ' + body;
  }

  // ---- hooks used by the shared controller ------------------------------------------------------------------------
  function legend(snap) { return t('g2.s' + snap.stop + '.line'); }
  function isEndStop(snap) { return snap.stop === 4; }
  function hasPreviewStep() { return false; }       // one tap commits; the controller never preselects
  function customArea(snap) { return snap.stop === 4; }
  function options(snap) { return (OPTS[snap.stop] || []).map((id) => ({ id, label: optionLabel(snap, id) })); }
  function preselected() { return null; }
  function payLabel(snap) { return snap.stop === 4 ? t('g2.button.again') : ''; }
  function renderPreview() {}
  function renderArea(snap, area) { while (area.firstChild) area.removeChild(area.firstChild); }
  function focusEl() { return el.end.querySelector('[data-role="end-title"]'); }

  function render(snap, events, c) {
    ctx = c;
    snapNow = snap;
    if (snap.stop !== stopShown || c.cut) pick = null;   // a new stop (or Back, or a restart): nothing picked yet
    stopShown = snap.stop;
    showMoney(snap, snap.money);
    const who = snap.stop <= 3 ? t('g2.who.s' + snap.stop) : '';
    el.who.textContent = who;
    el.who.hidden = !who;
    el.who.setAttribute('data-who', snap.stop === 2 ? 'buyer' : snap.stop === 3 ? 'kabir' : 'law');
    el.q.textContent = snap.stop <= 3 ? t('g2.s' + snap.stop + '.q') : '';
    el.q.hidden = snap.stop > 3;
    buildCards(snap);
    const end = renderEnd(snap);
    rootEl.classList.toggle('g2-at-end', snap.stop === 4);
    c.announce(end ? srText(snap.money) + ' ' + end : srText(snap.money));
  }
  /** on: the scene text, the cards and the verdict fade out for a walk; off: they come back once the stop is on screen. */
  function setAway(on) {
    [el.scene, el.cards, el.end].forEach((n) => { if (n) n.classList.toggle('is-away', !!on); });
  }

  return {
    legend, options, preselected, payLabel, renderPreview,
    isEndStop, hasPreviewStep, customArea, renderArea, focusEl,
    render, showPreview() {}, away: setAway,
    pick(id) { if (snapNow && OPTS[snapNow.stop] && OPTS[snapNow.stop].indexOf(id) >= 0) choose(snapNow, id); },
    finishWalk() { if (finishWalk) finishWalk(); },
    setReducedMotion(v) { reduced = !!v; },
  };
}
