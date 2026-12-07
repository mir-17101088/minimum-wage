// Shared game controller (GAME_SPEC 10, OWNER_GAME_SPEC 8, ARCHITECTURE v2.2 3 and 4). One implementation for both games (the sketch games).
// Commit-on-tap: one tap / Enter / Space on an option COMMITS it (the options are the tags the scene draws; tap(optId) is their entry).
//   Hover and focus preview the option on (hover:hover) devices only. While isBusy() is true (a walk is playing) option taps are ignored,
//   and Back first finishes the walk (ui.finishWalk(), optional) and then steps back. The Pay button is hidden at the stops that have options
//   (stop 1 and the end stop have none, so Pay stays there as their only commit: it is the walk's start and the "again" restart).
// Focus goes to the next legend after a commit, Back or Start again, and to the ending line at the end stop.
// Chrome 87 safe.

export function createGameView({ rootEl, core, ui, onState, onPreview, reducedMotion = false, isBusy = () => false }) {
  let state = core.initial();
  let selected = null;
  let pv = null;
  let lastSnap = null;
  let reduced = !!reducedMotion;

  const $ = (role) => rootEl.querySelector('[data-role="' + role + '"]');
  const readoutEl = $('readout');
  const liveEl = $('readout-live');
  const stageHost = $('stage-host');
  const legendEl = $('legend');
  let legendTimer = 0;
  const optionsEl = $('options');
  const backBtn = $('back');
  const payBtn = $('pay');
  const extraEl = $('extra');
  const payFill = payBtn.querySelector('.pay-fill');
  const payLabel = payBtn.querySelector('.pay-label');

  // ---- announce: the readout live region is the only live region; callers set it once per change -------------
  function announce(text) {
    if (!liveEl) return;
    liveEl.textContent = '';
    liveEl.textContent = text;
  }

  // ---- slide-to-commit on the Pay button (touch-action: pan-y keeps vertical scroll native) -----------------
  let dragX = 0;
  let dragY = 0;
  let dragging = false;
  let dragLocked = false;
  let swallowClick = false;

  function resetFill() {
    payFill.style.transition = reduced ? 'none' : 'width 180ms ease-out';
    payFill.style.width = '0%';
  }
  payBtn.addEventListener('pointerdown', (e) => {
    if (e.button !== undefined && e.button !== 0) return;
    dragX = e.clientX;
    dragY = e.clientY;
    dragging = true;
    dragLocked = false;
    swallowClick = false;
    payFill.style.transition = 'none';
  });
  payBtn.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const dx = e.clientX - dragX;
    const dy = e.clientY - dragY;
    if (!dragLocked) {
      if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { dragging = false; resetFill(); return; }
      if (dx > 10 && Math.abs(dx) > Math.abs(dy)) dragLocked = true;
      else return;
    }
    const w = Math.max(80, payBtn.clientWidth);
    const pct = Math.max(0, Math.min(1, dx / (w * 0.62)));
    payFill.style.width = Math.round(pct * 100) + '%';
    if (pct >= 0.92) {
      dragging = false;
      swallowClick = true;
      resetFill();
      commitSelected();
    }
  });
  const endDrag = () => { if (dragging) { dragging = false; resetFill(); } };
  payBtn.addEventListener('pointerup', endDrag);
  payBtn.addEventListener('pointercancel', endDrag);
  payBtn.addEventListener('click', () => {
    if (swallowClick) { swallowClick = false; return; }
    commitSelected();
  });

  // ---- commit-on-tap lock: one option commit per stop -------------------------------------------------------
  // A commit re-renders the options, so a second tap would land on the NEXT stop's button in the same spot and commit it too.
  // The view therefore locks itself on every tap commit and releases when (a) the next stop's render has settled (one animation
  // frame after it, with a 1 s fallback if frames are throttled), (b) at least TAP_HOLD_MS have passed, and (c) isBusy() is false.
  const TAP_HOLD_MS = 300;
  let tapLocked = false;
  let tapLockTimer = 0;
  function releaseTapLock() {
    tapLocked = false;
    if (tapLockTimer) { clearTimeout(tapLockTimer); tapLockTimer = 0; }
  }
  function lockTaps() {
    releaseTapLock();
    tapLocked = true;
    const t0 = Date.now();
    let settled = false;
    if (window.requestAnimationFrame) window.requestAnimationFrame(() => { settled = true; });
    else settled = true;
    const check = () => {
      tapLockTimer = 0;
      const age = Date.now() - t0;
      if (age < TAP_HOLD_MS || (!settled && age < 1000) || isBusy()) { tapLockTimer = setTimeout(check, 30); return; }
      tapLocked = false;
    };
    tapLockTimer = setTimeout(check, TAP_HOLD_MS);
  }
  function tapCommit(optId) {
    if (tapLocked || isBusy()) return;
    const before = state;
    commitOption(optId);
    if (state !== before) lockTaps();
  }

  backBtn.addEventListener('click', () => {
    // commit-on-tap: Back during a walk first finishes the walk (the new stop is already in `state`), then steps back from it
    if (isBusy() && ui.finishWalk) ui.finishWalk();
    const prev = core.back(state);
    if (prev === state) return;
    state = prev;
    releaseTapLock(); // Back is a deliberate act: the stop it lands on is tappable at once
    render([], { focus: 'legend', cut: true });
  });

  // ---- selection and preview -----------------------------------------------------------------------------
  function hasPreviewStep(snap) {
    return ui.hasPreviewStep(snap);
  }

  function updatePressed() {
    const btns = optionsEl.querySelectorAll('button[data-opt]');
    for (let i = 0; i < btns.length; i++) {
      const on = btns[i].getAttribute('data-opt') === selected;
      btns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      btns[i].classList.toggle('is-selected', on);
    }
  }

  function updatePayRow(snap) {
    payLabel.textContent = ui.payLabel(snap, selected, pv);
    payBtn.classList.toggle('is-reset', ui.isEndStop(snap));
  }

  function setSelected(optId) {
    const snap = core.snapshot(state);
    selected = optId;
    pv = hasPreviewStep(snap) && optId ? core.preview(state, optId) : null;
    updatePressed();
    updatePayRow(snap);
    ui.renderPreview(snap, pv);
    if (onPreview) onPreview(snap, pv);
  }

  function canHover() {
    return !!(window.matchMedia && window.matchMedia('(hover: hover)').matches);
  }
  function previewOption(optId) {
    if (optId !== selected) setSelected(optId);
  }

  // ---- commit --------------------------------------------------------------------------------------------
  function commitSelected() {
    const snap = core.snapshot(state);
    let optId;
    if (ui.isEndStop(snap)) optId = 'again';
    else optId = selected || ui.preselected(snap);
    if (!optId) return;
    commitOption(optId);
  }

  function commitOption(optId) {
    const prevSnap = core.snapshot(state);
    const res = core.commit(state, optId);
    if (res.state === state && res.events.length === 0) return;
    state = res.state;
    render(res.events, { focus: 'next', prevSnap });
  }

  /** Sandbox toggles (end stops): re-render in place, keep focus where it is, announce once. */
  function sandbox(result) {
    if (!result || result.state === state) return;
    const prevSnap = core.snapshot(state);
    state = result.state;
    render(result.events, { focus: null, prevSnap, sandbox: true });
  }

  // ---- render --------------------------------------------------------------------------------------------
  function buildOptions(snap, sameStop) {
    if (ui.customArea(snap)) {
      ui.renderArea(snap, optionsEl, { sameStop });
      return;
    }
    while (optionsEl.firstChild) optionsEl.removeChild(optionsEl.firstChild);
    const opts = ui.options(snap);
    for (let i = 0; i < opts.length; i++) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'opt-btn';
      btn.setAttribute('data-opt', opts[i].id);
      btn.textContent = opts[i].label;
      btn.setAttribute('aria-pressed', 'false');
      const id = opts[i].id;
      btn.addEventListener('click', () => tapCommit(id));
      // hover / keyboard focus previews on devices that can hover; touch has no hover, so a tap is the commit alone
      btn.addEventListener('mouseenter', () => { if (canHover() && !isBusy()) previewOption(id); });
      btn.addEventListener('focus', () => { if (canHover() && !isBusy()) previewOption(id); });
      optionsEl.appendChild(btn);
    }
  }

  function render(events, { focus = null, prevSnap = null, cut = false, sandbox: isSandbox = false } = {}) {
    const snap = core.snapshot(state);
    const sameStop = !!(isSandbox && prevSnap && prevSnap.stop === snap.stop);

    if (legendTimer) { clearTimeout(legendTimer); legendTimer = 0; }
    // R8 r7-a3: on a price-ask the call beat plays first; keep the previous (Stop 1) legend until it ends, then swap it and move focus
    const beat = prevSnap && ui.beatMs ? ui.beatMs(events, cut) : 0;
    legendEl.textContent = ui.legend(beat ? prevSnap : snap);
    buildOptions(snap, sameStop);
    // R8 N2: the round check dot only where an option can be previewed (2+ options at a preview stop), never at one-option or end stops
    optionsEl.setAttribute('data-dots', hasPreviewStep(snap) && ui.options(snap).length >= 2 ? 'on' : 'off');

    // auto-preview the default on arrival at a 2+ option stop (no blind commit)
    if (hasPreviewStep(snap)) {
      selected = ui.preselected(snap);
      pv = core.preview(state, selected);
    } else {
      selected = null;
      pv = null;
    }
    updatePressed();
    updatePayRow(snap);

    backBtn.hidden = snap.stop <= 1; // R7 D8: no 72 px void, Pay spans the row
    backBtn.disabled = snap.stop <= 1;
    { // a tap on an option commits, so Pay is hidden wherever there are option buttons to tap
      const hidePay = !ui.customArea(snap) && ui.options(snap).length > 0;
      payBtn.hidden = hidePay;
      payBtn.style.display = hidePay ? 'none' : ''; // .pay-btn sets display:flex, which would beat [hidden]
    }

    ui.render(snap, events, {
      readoutEl, liveEl, extraEl, stageHost, prevSnap, cut, sandbox: isSandbox,
      announce, preview: pv, reduced,
      sandboxApply: sandbox,
      getState: () => state,
    });
    ui.renderPreview(snap, pv);

    lastSnap = snap;
    if (onState) onState(snap, events, { cut, preview: pv, sandbox: isSandbox });

    if (beat) {
      legendTimer = setTimeout(() => {
        legendTimer = 0;
        legendEl.textContent = ui.legend(snap);
        if (focus === 'next' || focus === 'legend') legendEl.focus({ preventScroll: true });
      }, beat);
    } else if (focus === 'next' || focus === 'legend') {
      const target = ui.isEndStop(snap) && focus === 'next' ? ui.focusEl(snap, optionsEl) : null;
      (target || legendEl).focus({ preventScroll: true });
    }
  }

  // initial mount: no focus theft, instant
  render([], { focus: null, cut: true });

  return {
    getState() { return state; },
    getSnapshot() { return core.snapshot(state); },
    getPreview() { return pv; },
    getSelected() { return selected; },
    stageHost,
    /** Commit-on-tap entry for an option drawn somewhere else (the sketch tags): same lock and isBusy() as a tap on the controller's own button. */
    tap: tapCommit,
    commit: commitSelected,
    commitOption,
    setReducedMotion(v) {
      reduced = !!v;
      if (ui.setReducedMotion) ui.setReducedMotion(reduced);
      resetFill();
    },
    reset() {
      releaseTapLock();
      state = core.reset();
      render([{ e: 'reset' }], { focus: 'legend', cut: true });
    },
    /** QA hook: replay the last Snap into a listener (used by boot after the stage mounts). */
    lastSnap() { return lastSnap; },
  };
}
