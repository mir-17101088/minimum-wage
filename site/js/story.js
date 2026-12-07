/* ==========================================================================
   Story behaviours. No scroll listeners: IntersectionObserver + CSS, and one
   ScrollTrigger per scene (TDS.steps). Everything degrades to a complete
   static page without JS; without GSAP or under reduced motion the scenes
   "jump" between the same states (same information, no movement).

   Public API (full notes: skill references/motion.md)
     TDS.reduce, TDS.saveData                  flags
     TDS.onStep(name, fn(i, stepEl))           a step became active
     TDS.steps(name, {init, steps, build?, scrub?, fit?, focus?})   a scrubbed scene
     TDS.gsap()                                promise: window.gsap, or null (reduced motion / failed)
     TDS.lazy(el, fn)                          run fn once, near the viewport, at idle, after fonts
     TDS.setStates(scope, lists, i)            data-state focus/seen/rest on [data-k] in scope
     TDS.fit(sectionEl)                        re-measure a .scrolly--fit graphic
   ========================================================================== */
(function (global) {
  'use strict';
  var doc = document, root = doc.documentElement;
  root.classList.add('js');
  var TDS = global.TDS = global.TDS || {};
  var conn = global.navigator.connection;
  var reduce = global.matchMedia('(prefers-reduced-motion: reduce)').matches;
  TDS.reduce = reduce;
  TDS.saveData = !!(conn && (conn.saveData || /^(slow-2g|2g|3g)$/.test(conn.effectiveType || '')));
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); };
  var idle = global.requestIdleCallback
    ? function (f, ms) { global.requestIdleCallback(f, { timeout: ms || 1200 }); }
    : function (f) { setTimeout(f, 60); };
  function warn(e) { if (global.console) console.warn('TDS:', (e && e.message) || e); }
  function assign(a, b) { for (var k in b) a[k] = b[k]; return a; }

  /* ---- Reveal on enter (.reveal) --------------------------------------- */
  if ('IntersectionObserver' in global && !reduce) {
    var rio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.05 });
    $$('.reveal').forEach(function (n) { rio.observe(n); });
  } else {
    $$('.reveal').forEach(function (n) { n.classList.add('is-in'); });
  }

  /* ---- Lazy work queue --------------------------------------------------
     Charts and scene builds share one rule: start when the element is within
     1.5 screens, after the fonts are ready (raced to 1.5 s, so text is measured
     with the real face), in an idle slice, one job per slice, and never while a
     scrubbed scene is mid-flight (one busy flag; the scrub's own onScrubComplete
     restarts the queue, so nothing polls).                                  */
  var queue = [], pending = false, busy = false, busyT = 0, busyAt = 0, fontsP = null, lio = null;
  function fonts() {
    return fontsP || (fontsP = Promise.race([
      doc.fonts && doc.fonts.ready ? doc.fonts.ready : Promise.resolve(),
      new Promise(function (r) { setTimeout(r, 1500); })
    ]));
  }
  function drain() {
    if (pending || !queue.length) return;
    pending = true;
    fonts().then(function () {
      idle(function () {
        pending = false;
        if (busy) return;                       /* busyOff() calls drain() again */
        var job = queue.shift();
        try { job(); } catch (e) { warn(e); }
        drain();
      });
    });
  }
  function busyOn() {                           /* scrub onUpdate: a scene is moving */
    busy = true; busyAt = Date.now();
    if (!busyT) busyT = setTimeout(busyCheck, 1200);
  }
  function busyCheck() {                        /* safety net if onScrubComplete never comes */
    busyT = 0;
    if (Date.now() - busyAt > 1000) busyOff(); else busyT = setTimeout(busyCheck, 1200);
  }
  function busyOff() { busy = false; drain(); }

  TDS.lazy = function (el, fn) {
    if (!('IntersectionObserver' in global)) { queue.push(fn); drain(); return; }
    lio = lio || new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        lio.unobserve(e.target);
        queue = queue.concat(e.target.__lazy || []);
        e.target.__lazy = null;
      });
      drain();
    }, { rootMargin: '150% 0px' });
    el.__lazy = (el.__lazy || []).concat(fn);
    lio.observe(el);
  };

  /* ---- GSAP + ScrollTrigger: one file, after load + first paint + idle ---
     Resolves window.gsap, or null under reduced motion (or if it fails to
     load: scenes then fall back to jump mode and say so in data-scene).    */
  var gsapP = null, gsapFailed = false;
  TDS.gsap = function () {
    if (gsapP) return gsapP;
    if (reduce) return (gsapP = Promise.resolve(null));
    gsapP = new Promise(function (res) {
      function fail(e) { gsapFailed = true; warn(e); res(null); }
      function ready() {
        try {
          global.gsap.registerPlugin(global.ScrollTrigger);
          global.ScrollTrigger.config({ ignoreMobileResize: true });
          res(global.gsap);
        } catch (e) { fail(e); }
      }
      function load() {
        if (global.gsap && global.ScrollTrigger) return ready();
        var s = doc.createElement('script');
        s.src = root.getAttribute('data-gsap') || 'vendor/gsap-st.min.js';
        s.onload = ready; s.onerror = function () { fail('GSAP did not load'); };
        doc.head.appendChild(s);
      }
      function go() {                           /* two frames = first paint is out */
        global.requestAnimationFrame(function () { global.requestAnimationFrame(function () { idle(load, 2000); }); });
      }
      if (doc.readyState === 'complete') go(); else global.addEventListener('load', go);
    });
    return gsapP;
  };

  /* ---- Step-synced highlight: data-state on [data-k] --------------------
     A step card declares what it names: <div class="step" data-focus="a b">.
     Marks and labels in the held graphic carry data-k="a". On each step:
     focus = named by this card, seen = named by an earlier card, rest = the
     rest. CSS does the colour; nothing is re-rendered.                     */
  function keys(v) { return Array.isArray(v) ? v.map(String) : String(v || '').trim().split(/\s+/).filter(Boolean); }
  TDS.setStates = function (scope, lists, i) {
    var seen = {}, now = {}, j;
    for (j = 0; j < i && j < lists.length; j++) keys(lists[j]).forEach(function (k) { seen[k] = 1; });
    if (i >= 0 && lists[i]) keys(lists[i]).forEach(function (k) { now[k] = 1; });
    $$('[data-k]', scope).forEach(function (n) {
      var k = n.getAttribute('data-k'), st = i < 0 ? null : now[k] ? 'focus' : seen[k] ? 'seen' : 'rest';
      if (st === null) n.removeAttribute('data-state');
      else if (n.getAttribute('data-state') !== st) n.setAttribute('data-state', st);
    });
  };
  /* Re-apply the active step's states (a lazy build just added marks). */
  TDS.applyFocus = function (sec) {
    var r = sec && sec.__tds;
    if (r && r.lists && r.current >= 0) TDS.setStates(sec, r.lists, r.current);
  };

  /* ---- Scrollytelling ---------------------------------------------------
     <section class="scrolly" data-scrolly="name"> ... <div class="step" data-focus="a b">
     TDS.onStep('name', function (index, stepEl) { chart.update({...}) })    */
  var handlers = {};
  TDS.onStep = function (name, fn) { (handlers[name] = handlers[name] || []).push(fn); };
  $$('[data-scrolly]').forEach(function (sec) {
    var name = sec.getAttribute('data-scrolly'), steps = $$('.step', sec), current = -1;
    var layers = $$('[data-n]', sec);   /* graphic states keyed to steps: data-n="0" or "1 2" */
    var rec = sec.__tds = { steps: steps, current: -1, lists: null };
    var declared = false;
    var lists = steps.map(function (s) { var a = s.getAttribute('data-focus'); if (a != null) declared = true; return keys(a); });
    if (declared) rec.lists = lists;
    function showLayer(i) {
      var hit = layers.filter(function (n) { return n.getAttribute('data-n').split(' ').indexOf(String(i)) > -1; });
      if (hit.length) layers.forEach(function (n) { n.classList.toggle('is-active', hit.indexOf(n) > -1); });
    }
    showLayer(0);
    function activate(i) {
      if (i === current) return;
      current = rec.current = i;
      steps.forEach(function (s, j) { s.classList.toggle('is-active', j === i); });
      showLayer(i);
      TDS.applyFocus(sec);
      (handlers[name] || []).forEach(function (fn) { fn(i, steps[i]); });
      sec.dispatchEvent(new CustomEvent('step', { detail: { index: i, step: steps[i] } }));
    }
    sec.setAttribute('data-scene', 'ok');   /* TDS.steps clears this until its own set-up is done */
    if (!('IntersectionObserver' in global)) { if (steps.length) activate(0); return; }
    /* A step is active once its card has come in at the bottom of the screen (top edge past 90%), so a
       state is on screen, and its 0.38 s fade done, by the time the card is read. With several cards
       in view the latest one wins; between cards the last state stays.
       From 960px up the card sits beside the held graphic, and the hand-over line is 70%: the card being
       read keeps full strength through the middle of the screen, and the next state does not arrive early
       (Mir, Heat Economy: "this text loses its opacity too early"). The observer is rebuilt when the
       media query flips. */
    var targets = steps.map(function (s) { return s.querySelector('.step__card') || s; }), inView = {};
    var wide = global.matchMedia ? global.matchMedia('(min-width: 960px)') : null, sio = null;
    function observe() {
      if (sio) sio.disconnect();
      inView = {};
      sio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var i = targets.indexOf(e.target);
          if (e.isIntersecting) inView[i] = 1; else delete inView[i];
        });
        var hi = -1;
        for (var k in inView) hi = Math.max(hi, +k);
        if (hi > -1) activate(hi);
      }, { rootMargin: wide && wide.matches ? '0px 0px -30% 0px' : '0px 0px -10% 0px' });
      targets.forEach(function (t) { sio.observe(t); });
    }
    observe();
    if (wide) { if (wide.addEventListener) wide.addEventListener('change', observe); else if (wide.addListener) wide.addListener(observe); }
    global.addEventListener('load', function () { if (current < 0 && steps.length) activate(0); });
  });

  /* ---- Fit: hold the graphic in the room above the active card ----------
     .scrolly--fit (CSS in components.css) makes the graphic an absolutely
     positioned rail with a sticky chart in it. This sets the three numbers
     the CSS needs: --g-top (where the chart sticks), --g-room (the height
     available) and --rail-end (where the rail ends, so the chart lets go as
     the last card completes: no dead screen above or below it). Phones: the
     chart sits centred above the 72% line the cards complete at. Desktop
     (>= 960px): centred on the screen beside the cards. Reads, then writes. */
  var PAD = 20;
  function mastRoom() { var b = doc.querySelector('body > .masthead-bar'); return b ? b.offsetHeight : 0; }
  function fit(sec) {
    var g = sec.querySelector('.scrolly__graphic'), chart = g && g.firstElementChild;
    var cards = $$('.step__card', sec);
    if (!chart || !cards.length) return;
    var vh = global.innerHeight, side = global.innerWidth >= 960;
    var H = chart.offsetHeight, secTop = sec.getBoundingClientRect().top, secH = sec.offsetHeight;
    var last = cards[cards.length - 1].getBoundingClientRect();
    var top = PAD + (side ? 0 : mastRoom());                    /* phones: below the logo bar */
    var room = side ? Math.round(vh - 2 * Math.max(24, vh * 0.06)) : Math.round(vh * 0.72) - top - 16;
    var gTop = side ? Math.round((vh - H) / 2) : top + Math.max(0, Math.round((room - H) / 2));
    var release = side ? last.top + last.height / 2 - secTop - vh * 0.5 : last.top - secTop - vh * 0.72;
    sec.style.setProperty('--g-top', Math.max(PAD, gTop) + 'px');
    sec.style.setProperty('--g-room', room + 'px');
    sec.style.setProperty('--rail-end', Math.max(0, Math.round(secH - (release + Math.max(PAD, gTop) + H))) + 'px');
  }
  TDS.fit = fit;

  /* ---- Scenes: TDS.steps -------------------------------------------------
     TDS.steps('name', {
       init:  [[target, vars], ...]                     state before step 0
       steps: [ [[target, vars, {at, span, stagger}], ...], ... ]   one list per card
       build: function (ctx) {...}                      lazy: make DOM the lists refer to
       scrub: .6, fit: false, focus: [['a'], ['b']]
     })
     target = element, array/NodeList, or a selector (looked up inside the scene,
     at run time, so a build hook's DOM works). init/steps may also be functions
     of ctx ({name, sec, wrap, steps, width, vh, rebuild}). Each step list is the
     full change that step makes; state i plays while card i rises from the
     bottom of the screen to 72% of its height (so on phones the graphic above
     it is clear when the state completes), scrubbed and reversible. One paused
     timeline and one ScrollTrigger per scene; CSS sticky does the holding.
     Without GSAP, under reduced motion, or if the scene throws, the same lists
     are applied with plain set semantics on each step (jump mode).          */
  var scenes = [];
  function els(t, sec) {
    if (!t) return [];
    if (typeof t === 'string') return $$(t, sec);
    if (t.nodeType) return [t];
    return Array.prototype.slice.call(t);
  }
  var TF = ['x', 'y', 'xPercent', 'yPercent', 'scale', 'scaleX', 'scaleY', 'rotation'];
  var UNITLESS = /^(opacity|strokeDashoffset|strokeWidth|fillOpacity|strokeOpacity|zIndex)$/;
  var CONTROL = /^(ease|duration|delay|stagger|overwrite|immediateRender|onStart|onUpdate|onComplete|repeat|yoyo|paused|id|data)$/;
  /* Plain set(): GSAP's set for the properties scenes use, without GSAP. */
  function plainSet(list, p) {
    list.forEach(function (n) {
      var s = n.style, tf = n._tf || (n._tf = {}), touched = false;
      TF.forEach(function (k) { if (p[k] != null) { tf[k] = p[k]; touched = true; } });   /* merge, like GSAP */
      if (touched) {
        var sc = tf.scale != null ? tf.scale : 1;
        s.transform = 'translate(' + (tf.xPercent != null ? tf.xPercent + '%' : (tf.x || 0) + 'px') + ',' +
          (tf.yPercent != null ? tf.yPercent + '%' : (tf.y || 0) + 'px') + ') ' +
          (tf.rotation ? 'rotate(' + tf.rotation + 'deg) ' : '') +
          'scale(' + (tf.scaleX != null ? tf.scaleX : sc) + ',' + (tf.scaleY != null ? tf.scaleY : sc) + ')';
      }
      for (var k in p) {
        if (TF.indexOf(k) > -1 || CONTROL.test(k)) continue;
        var v = p[k];
        if (k === 'autoAlpha') { s.opacity = v; s.visibility = v ? 'inherit' : 'hidden'; continue; }
        s[k] = typeof v === 'number' && !UNITLESS.test(k) ? v + 'px' : v;
      }
    });
  }
  function applyList(list, sec, G) {
    (list || []).forEach(function (it) {
      var t = els(it[0], sec);
      if (G) G.set(t, it[1]); else plainSet(t, it[1]);
    });
  }
  function listsOf(v, ctx) { return typeof v === 'function' ? v(ctx) : v || []; }
  function ctxOf(sc) {
    return { name: sc.name, sec: sc.sec, wrap: sc.wrap, steps: sc.rec.steps, width: sc.sec.clientWidth,
      vh: global.innerHeight, rebuild: !!sc.built, reduce: reduce };
  }
  function mark(sc, scene) { sc.sec.setAttribute('data-scene', scene); sc.sec.setAttribute('data-mode', sc.mode || 'jump'); }

  /* Scroll windows of each card, in px of scroll past the step column's 'top 50%'. */
  function windows(wrap) {
    var vh = global.innerHeight, top = wrap.getBoundingClientRect().top;
    return $$('.step__card', wrap).map(function (c) {
      var t = c.getBoundingClientRect().top - top;           /* card top, measured from the column */
      var a = Math.max(0, t - vh * 0.6), b = Math.max(a + 40, t - vh * 0.22);
      return { a: a, b: b };
    });
  }
  function scrub(sc, G, init, steps) {
    var ST = global.ScrollTrigger, wrap = sc.wrap;
    var wins = windows(wrap), H = wrap.offsetHeight;         /* read everything ... */
    if (!wins.length) throw new Error('no .step__card in ' + sc.name);
    applyList(init, sc.sec, G);                              /* ... then write */
    var tl = G.timeline({ paused: true });
    steps.forEach(function (list, i) {
      var w = wins[Math.min(i, wins.length - 1)], d = w.b - w.a;
      (list || []).forEach(function (it) {
        var o = it[2] || {};
        var vars = assign({ duration: d * (o.span || 1), ease: o.ease || 'power2.inOut' }, it[1]);
        if (o.stagger) {
          vars.stagger = { amount: d * o.stagger, from: o.from || 'start' };
          vars.duration = d * (o.span || Math.max(0.1, 1 - o.stagger - (o.at || 0)));
        }
        tl.to(els(it[0], sc.sec), vars, w.a + d * (o.at || 0));
      });
    });
    tl.set({}, {}, H);                                       /* pad to the column's height */
    var st = ST.create({
      trigger: wrap, start: 'top 50%', end: 'bottom 50%', animation: tl,
      scrub: sc.cfg.scrub != null ? sc.cfg.scrub : 0.6,
      onUpdate: busyOn, onScrubComplete: busyOff
    });
    return function () { st.kill(); tl.kill(); };
  }
  function jump(sc, G, init, steps) {
    function upTo(i) { applyList(init, sc.sec, G); for (var k = 0; k <= i && k < steps.length; k++) applyList(steps[k], sc.sec, G); }
    sc.jump = upTo;
    upTo(Math.max(0, sc.rec.current));
    return function () { sc.jump = null; };
  }
  function start(sc, G) {
    if (sc.kill) { sc.kill(); sc.kill = null; }
    var ctx = ctxOf(sc), init, steps;
    try {
      init = listsOf(sc.cfg.init, ctx); steps = listsOf(sc.cfg.steps, ctx);
      if (G && global.ScrollTrigger && !reduce) { sc.kill = scrub(sc, G, init, steps); sc.mode = 'scrub'; }
      else { sc.kill = jump(sc, G, init, steps); sc.mode = 'jump'; }
      mark(sc, gsapFailed ? 'fallback' : 'ok');
    } catch (e) {
      warn(e);
      try { if (sc.kill) sc.kill(); sc.kill = jump(sc, G, init || [], steps || []); sc.mode = 'jump'; } catch (e2) { warn(e2); }
      mark(sc, 'fallback');
    }
    if (sc.cfg.fit) { try { fit(sc.sec); } catch (e3) { warn(e3); } }
  }
  function setup(sc) {
    try {
      if (sc.cfg.build) { sc.cfg.build(ctxOf(sc)); sc.built = true; sc.sec.setAttribute('data-built', '1'); TDS.applyFocus(sc.sec); }
    } catch (e) { warn(e); sc.built = true; }   /* a failed build still gets its jump/fallback pass */
    TDS.gsap().then(function (G) { sc.started = true; start(sc, G); });
  }

  TDS.steps = function (name, cfg) {
    var sec = doc.querySelector('[data-scrolly="' + name + '"]');
    if (!sec || !sec.__tds) { warn('TDS.steps: no [data-scrolly="' + name + '"]'); return null; }
    cfg = cfg || {};
    var sc = { name: name, sec: sec, cfg: cfg, rec: sec.__tds, built: false, started: false, kill: null, jump: null, mode: null };
    sc.wrap = sec.querySelector('.scrolly__steps, .number-scroll__steps') || (sc.rec.steps[0] && sc.rec.steps[0].parentNode);
    if (cfg.focus) { sc.rec.lists = cfg.focus.map(keys); TDS.applyFocus(sec); }
    if (cfg.fit) sec.classList.add('scrolly--fit');
    sec.removeAttribute('data-scene');
    scenes.push(sc);
    TDS.onStep(name, function (i) { if (sc.jump) sc.jump(i); });
    watchWidth();
    TDS.gsap();                                              /* start the load; nothing waits on it here */
    TDS.lazy(sec, function () { setup(sc); });
    return { kill: function () { if (sc.kill) sc.kill(); sc.kill = null; sc.started = false; sc.dead = true; } };
  };

  /* ---- Logo: sticky. Shrinks once the reader scrolls (.is-small), hides over the footer, which
     has its own (.is-off). CSS in components.css > Masthead; the phone bar follows .is-small. */
  (function () {
    var m = doc.querySelector('body > .masthead'), f = doc.querySelector('.site-footer');
    if (!m) return;
    var small = false, off = false, tick = 0;
    function chk() {
      tick = 0;
      var s = (global.pageYOffset || 0) > 40, o = !!f && f.getBoundingClientRect().top < global.innerHeight - 80;
      if (s !== small) { small = s; m.classList.toggle('is-small', s); }
      if (o !== off) { off = o; m.classList.toggle('is-off', o); }
    }
    global.addEventListener('scroll', function () { if (!tick) tick = global.requestAnimationFrame(chk); }, { passive: true });
    global.addEventListener('resize', chk, { passive: true });
    chk();
  })();

  /* ---- Width changes: rebuild scenes and refit, never on height-only resizes
     (the mobile URL bar). Rebuilds go through the same one-job-per-idle queue. */
  var lastW = global.innerWidth, rt = 0, watching = false;
  function watchWidth() {
    if (watching) return;
    watching = true;
    global.addEventListener('resize', function () {
      clearTimeout(rt);
      rt = setTimeout(function () {
        if (Math.abs(global.innerWidth - lastW) < 2) return;
        lastW = global.innerWidth;
        scenes.forEach(function (sc) {
          if (!sc.started || sc.dead) return;
          queue.push(function () { setup(sc); });
        });
        $$('.scrolly--fit').forEach(function (sec) { queue.push(function () { fit(sec); }); });
        drain();
      }, 250);
    }, { passive: true });
  }
  $$('.scrolly--fit').forEach(function (sec) { watchWidth(); TDS.lazy(sec, function () { fit(sec); }); });

  /* ---- Hero / ambient video: poster only under reduced motion and Save-Data (TDS.saveData also
     covers 2g/3g). Otherwise the file is requested once the page has loaded and the video is on
     screen, and paused whenever it leaves. Markup, no autoplay attribute and no src, so nothing
     downloads before this runs:
       <video data-ambient muted loop playsinline preload="none" poster="img/poster.webp">
         <source data-src="media/clip.mp4" type="video/mp4"></video>
     No play/pause button (Mir's call).                                                     */
  $$('video[data-ambient]').forEach(function (v) {
    v.removeAttribute('autoplay'); v.preload = 'none'; v.pause();
    if (reduce || TDS.saveData) return;                                  /* the poster is the picture */
    var hasIO = 'IntersectionObserver' in global, seen = !hasIO, loaded = doc.readyState === 'complete', ready = false;
    function go() {
      if (!seen || !loaded) return;
      if (!ready) {
        ready = true;
        $$('source[data-src]', v).forEach(function (s) { s.src = s.getAttribute('data-src'); s.removeAttribute('data-src'); });
        v.load();
      }
      var p = v.play(); if (p && p.catch) p.catch(function () {});
    }
    if (!loaded) global.addEventListener('load', function () { loaded = true; idle(go, 1500); });
    if (hasIO) new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen = e.isIntersecting; if (seen) go(); else v.pause(); });
    }, { threshold: 0.15 }).observe(v);
    else go();
  });

  /* ---- YouTube facade: load the iframe only on click -------------------- */
  $$('[data-youtube]').forEach(function (fig) {
    var btn = fig.querySelector('.video__facade');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var id = fig.getAttribute('data-youtube');
      var f = doc.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0';
      f.title = btn.getAttribute('aria-label') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      btn.replaceWith(f);
      f.focus();
    });
  });

  /* ---- Before / after compare ------------------------------------------ */
  $$('[data-compare]').forEach(function (fig) {
    var stage = fig.querySelector('.compare__stage'), range = fig.querySelector('.compare__range');
    if (!stage || !range) return;
    var set = function () { stage.style.setProperty('--pos', range.value + '%'); };
    range.addEventListener('input', set); set();
  });

  /* ---- Copy link (share row) ------------------------------------------- */
  $$('[data-copy-link]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(location.href.split('#')[0]).then(function () {
        var t = b.textContent; b.textContent = 'Link copied';
        setTimeout(function () { b.textContent = t; }, 1800);
      });
    });
  });

  /* ---- Back to top: shows once the hero has gone, hides over the footer --
     Markup, last thing before the footer: <a class="to-top" href="#top" aria-label="Back to top" hidden>.
     Without JS it stays hidden. A unit that owns the bottom of the screen (a sheet, a closing caption)
     hides it in its own CSS. The jump is instant: a smooth scroll would replay every scene on the way. */
  (function () {
    var btn = doc.querySelector('.to-top');
    if (!btn || !('IntersectionObserver' in global)) return;
    var hero = doc.querySelector('.hero'), foot = doc.querySelector('.site-footer'), past = !hero, end = false;
    function set() { btn.classList.toggle('is-on', past && !end); }
    btn.hidden = false;
    btn.addEventListener('click', function (e) { e.preventDefault(); global.scrollTo(0, 0); });
    if (hero) new IntersectionObserver(function (es) { past = !es[0].isIntersecting; set(); }).observe(hero);
    if (foot) new IntersectionObserver(function (es) { end = es[0].isIntersecting; set(); }).observe(foot);
    set();
  })();

  /* ---- Footer year ----------------------------------------------------- */
  $$('[data-year]').forEach(function (n) { n.textContent = new Date().getFullYear(); });
})(window);
