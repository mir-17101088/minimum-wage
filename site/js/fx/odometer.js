// Stepped numeric readout (ELEVATION J2): five steps in 220 ms on the VISIBLE node only. The visible node is not a
// live region; the view sets the single live region once with the final text. A change of sign (left <-> short) or
// of kind snaps, and the in-between values are never shown across the sign. Instant under reduced motion.
export function createOdometer(el, { render, durationMs = 220, steps = 5, flashClass = '', reducedMotion = false } = {}) {
  let reduced = !!reducedMotion;
  let cur = null; // { kind, value }
  let timer = 0;
  let flashTimer = 0;
  let finalText = '';

  function clear() {
    if (timer) { clearTimeout(timer); timer = 0; }
  }
  function flash() {
    if (!flashClass || reduced) return;
    el.classList.remove(flashClass);
    void el.offsetWidth;
    el.classList.add(flashClass);
    if (flashTimer) clearTimeout(flashTimer);
    flashTimer = setTimeout(() => { el.classList.remove(flashClass); flashTimer = 0; }, 260);
  }

  /** Show a non-numeric readout (snaps). */
  function show(text) {
    clear();
    cur = null;
    finalText = text;
    el.textContent = text;
  }

  /** Move to `value` of `kind` ('left' | 'short'). render(kind, v) gives the text. */
  function set(kind, value) {
    clear();
    finalText = render(kind, value);
    const from = cur && cur.kind === kind ? cur.value : null;
    cur = { kind, value };
    if (reduced || from === null || from === value) {
      el.textContent = finalText;
      return finalText;
    }
    flash();
    const stepMs = Math.max(16, Math.round(durationMs / steps));
    let i = 1;
    const tick = () => {
      const k = i / steps;
      const ease = 1 - (1 - k) * (1 - k);
      const v = i >= steps ? value : Math.round(from + (value - from) * ease);
      el.textContent = render(kind, v);
      if (i >= steps) { timer = 0; return; }
      i += 1;
      timer = setTimeout(tick, stepMs);
    };
    tick();
    return finalText;
  }

  function snap() {
    clear();
    el.textContent = finalText;
  }
  return {
    set,
    show,
    snap,
    getText() { return finalText; },
    setReducedMotion(v) { reduced = !!v; if (reduced) snap(); },
  };
}
