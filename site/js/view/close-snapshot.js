// #close-snapshot: the reader's month as notes (ARCHITECTURE section 1 row 9). Static default-path markup comes from gen.py; once the reader has
// reached Game 1's ending, boot.js calls renderCloseSnapshot(el, snap) on every ending state (sandbox toggles included), so #close shows the
// last state seen. A reader who skipped the game keeps the default. All text from the copy registry; money from the Snap. Chrome 87 safe.
import { D } from '../data.js';
import { t, fmtTk } from './copy.js';

const G1 = D.g1;

function span(cls, text) {
  const n = document.createElement('span');
  n.className = cls;
  if (text) n.textContent = text;
  return n;
}
function row(dt, dd, cls) {
  const d = document.createElement('div');
  if (cls) d.className = cls;
  const a = document.createElement('dt');
  a.textContent = dt;
  const b = document.createElement('dd');
  b.textContent = dd;
  d.appendChild(a);
  d.appendChild(b);
  return d;
}

export function renderCloseSnapshot(el, snap) {
  if (!el || !snap || snap.stop !== 8) return false;
  const m = snap.money;
  const total = snap.receipt.total;
  const goldTenths = Math.min(snap.notes.spent, G1.tenths);
  const notes = el.querySelector('.close__notes');
  const key = el.querySelector('.close__key');
  const cap = el.querySelector('.close__caption');
  if (!notes || !key || !cap) return false;
  const ww = snap.wentWithout.map((id) => t('ww.' + id)).join(', ');

  while (notes.firstChild) notes.removeChild(notes.firstChild);
  const full = Math.floor(goldTenths / 10);
  const part = goldTenths % 10;
  for (let i = 0; i < full; i++) notes.appendChild(span('note'));
  if (part) { const n = span('note note--part'); n.style.setProperty('--f', String(part / 10)); notes.appendChild(n); }
  // money still in her hand (a month that ends with some left): outlined notes; the shortfall: dashed ghosts (no money behind them)
  const handFull = Math.floor(snap.notes.hand / 10);
  const handPart = snap.notes.hand % 10;
  for (let i = 0; i < handFull; i++) notes.appendChild(span('note note--left'));
  if (handPart) { const n = span('note note--left note--part'); n.style.setProperty('--f', String(handPart / 10)); notes.appendChild(n); }
  const gFull = Math.floor(snap.notes.ghost / 10);
  const gPart = snap.notes.ghost % 10;
  for (let i = 0; i < gFull; i++) notes.appendChild(span('note note--ghost'));
  if (gPart) { const n = span('note note--ghost note--part'); n.style.setProperty('--f', String(gPart / 10)); notes.appendChild(n); }

  notes.setAttribute('aria-label', t('close.aria', { total, ww }) + (snap.loanTaken ? ' ' + t('close.aria.loan', { borrowed: m.borrowed }) : '')); // R12-6: the loan is named too
  cap.textContent = t('close.caption.played');
  while (key.firstChild) key.removeChild(key.firstChild);
  key.appendChild(row(t('close.label.spent'), fmtTk(Math.min(total, G1.wage)), 'k-spent'));
  if (snap.loanTaken) {
    key.appendChild(row(t('rc.borrowed'), fmtTk(m.borrowed), 'k-short')); // R12-6: dashed swatch = money not in her hand
    key.appendChild(row(t('rc.owed', { owed: m.owed }), ''));
  } else if (m.short > 0) {
    key.appendChild(row(t('close.label.short'), fmtTk(m.short), 'k-short'));
  } else if (m.left > 0) {
    key.appendChild(row(t('rc.left'), fmtTk(m.left), 'k-left'));
  }
  if (ww) key.appendChild(row(t('close.label.ww'), ww));
  el.setAttribute('data-snapshot', 'played');
  return true;
}
