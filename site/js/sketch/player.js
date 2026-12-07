// Sketch player (Task 3): inlines one 1440x900 hand-drawn SVG slice per stop, walks between slices (parallax, a gliding sun, a fade-in of the incoming
// slice) and breathes (CSS only, see css/sketch.css). Scenes (Tasks 6 and 7) drive it through show()/anchor(). No libraries, no ?. or ?? (Chrome 87).
// Slice contract (tools/art_contract.json): layers #sky #far #street #near #figure are direct children of the root svg, #sun-anchor sits inside #sky (any depth);
// every other contract id is a state group. For speed each slice is split into one <svg> per layer (same viewBox, same crop) inside a div.sk-slice, so a walk
// moves whole layers with a CSS translate3d that Chrome 87 composites instead of repainting. Root children that are not layers (state groups, props) form
// "rest" svgs that move at the street rate. State groups (tag-, bag-, shelf-, ... ids) start hidden; the scene turns them on with show(id, true).
// A walk moves far 0.28x, street 1x, near 1.22x; sky and figure stay put; the sun is always lifted out of #sky into its own svg (keeping its position)
// and glides by transform between the drawn #sun-anchor centres (sun.js is the fallback).
// Phones: preserveAspectRatio "xMidYMid slice" keeps the safe box x 530-910, y 205-695 in view.
import { sunFor } from './sun.js';

var SVGNS = 'http://www.w3.org/2000/svg';
var WALK_MS = 2000;
var DIST = 420; // user units a layer at rate 1 travels during a walk
var RATE = { far: 0.28, street: 1, near: 1.22 }; // sky and figure: 0; other root children ("rest" svgs): 1
var LAYERS = ['sky', 'far', 'street', 'near', 'figure'];
var LOAD_MS = 6000; // a slice slower than this is treated as failed for that goTo (the previous slice stays)
var INHERIT = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray']; // presentation attributes a lifted sun keeps from its old parents
var STATE_RE = /^(tag|bag|notes|food|shelf|schoolbag|quilt|phone|loan|line|end)-/;
var URL_RE = /url\(\s*['"]?#([^)'"\s]+)['"]?\s*\)/g;
var seq = 0; // one number per player: id prefixes stay unique when both games are on one page

function ease(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(2 - 2 * t, 2) / 2; }
// The cinematic walk (o.cinema, Game 1): a CSS-style cubic-bezier(.65,0,.35,1), solved by bisection (called once per frame)
function bezier(x1, y1, x2, y2) {
  var cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  return function (t) {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    var lo = 0, hi = 1, u = t;
    for (var i = 0; i < 22; i++) {
      var x = ((ax * u + bx) * u + cx) * u;
      if (x < t) lo = u; else hi = u;
      u = (lo + hi) / 2;
    }
    return ((ay * u + by) * u + cy) * u;
  };
}
var CINEMA = { ms: 2600, ease: bezier(0.65, 0, 0.35, 1), push: 0.04, fadeFrom: 0.2, fadeTo: 0.8 };
function smooth(f) { f = f < 0 ? 0 : f > 1 ? 1 : f; return f * f * (3 - 2 * f); }
function each(list, fn) { Array.prototype.forEach.call(list, fn); }

// Move el into a new <g class=cls> so a CSS transform on the wrapper never replaces a transform attribute drawn on the art itself
function wrap(el, cls) {
  var g = document.createElementNS(SVGNS, 'g');
  g.setAttribute('class', cls);
  el.parentNode.insertBefore(g, el);
  g.appendChild(el);
  return g;
}

// Slices share one document: rename ids that gradients, clips and <use> refer to (to <pre>id) so slice A never picks up slice B's definition.
// The original id stays in data-sk-id, so show() and the state-group test still find it.
function scopeRefs(svg, pre) {
  var used = {};
  var all = svg.querySelectorAll('*');
  function scan(v) { v.replace(URL_RE, function (m, id) { used[id] = 1; return m; }); }
  each(all, function (el) {
    each(el.attributes, function (a) {
      scan(a.value);
      if ((a.name === 'href' || a.name === 'xlink:href') && a.value.charAt(0) === '#') used[a.value.slice(1)] = 1;
    });
  });
  each(all, function (el) {
    if (el.id && used[el.id]) { el.setAttribute('data-sk-id', el.id); el.setAttribute('id', pre + el.id); }
    each(el.attributes, function (a) {
      if (a.name === 'href' || a.name === 'xlink:href') { if (a.value.charAt(0) === '#' && used[a.value.slice(1)]) a.value = '#' + pre + a.value.slice(1); }
      else if (a.value.indexOf('url(') >= 0) a.value = a.value.replace(URL_RE, function (m, id) { return used[id] ? 'url(#' + pre + id + ')' : m; });
    });
  });
}

// Get a parsed slice ready: strip <style>, scope refs, split into layer svgs, wrap the breathing targets, hide the state groups.
// Returns { stop, root, mv: [{el, rate}], sun (its svg), sunEl, sunM (old parents' matrix), sunPos: null (measured on first mount), states }.
function prepare(svg, pre, stop) {
  svg.setAttribute('preserveAspectRatio', 'xMidYMid slice');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  svg.removeAttribute('width');
  svg.removeAttribute('height');
  each(svg.querySelectorAll('style'), function (e) { e.parentNode.removeChild(e); }); // a <style> would leak across slices
  scopeRefs(svg, pre);
  var root = document.createElement('div');
  root.className = 'sk-slice';
  var ent = { stop: stop, root: root, mv: [], sun: null, sunEl: null, sunM: null, sunPos: null, states: [] };
  var kids = Array.prototype.slice.call(svg.children), segs = [], cur = null;
  var defs = kids.filter(function (e) { return e.tagName === 'defs'; });
  kids.forEach(function (el) {
    if (el.tagName === 'defs') return;
    var layer = LAYERS.indexOf(el.id) >= 0 ? el.id : null;
    if (layer || !cur || cur.layer) {
      var s = svg.cloneNode(false); // keeps the viewBox and the crop
      s.removeAttribute('id');
      cur = { layer: layer, svg: s };
      segs.push(cur);
    }
    cur.svg.appendChild(el);
  });
  if (!segs.length) segs.push({ layer: null, svg: svg.cloneNode(false) });
  defs.forEach(function (d) { segs[0].svg.insertBefore(d, segs[0].svg.firstChild); });
  segs.forEach(function (g) {
    var rate = g.layer ? RATE[g.layer] : 1;
    g.svg.setAttribute('class', 'sk-layer' + (rate ? ' sk-mv' : ''));
    if (rate) ent.mv.push({ el: g.svg, rate: rate, push: rate <= 1 }); // the far and street planes (and the props on them) get the camera push
    root.appendChild(g.svg);
  });
  var sun = root.querySelector('#sun-anchor');
  if (sun) { // lift the sun out of #sky into its own layer svg, so the glide is a composited transform. Its place on the page must not change:
    ent.sunEl = sun; // the old parents' transforms become one matrix on a wrapper, and their inheritable presentation attributes move with it
    var m = null, at = {}, from = sun.ownerSVGElement;
    for (var n = sun.parentNode; n && n !== from; n = n.parentNode) { // inner to outer
      INHERIT.forEach(function (a) { if (!(a in at) && n.hasAttribute(a)) at[a] = n.getAttribute(a); });
      if (n.transform && n.transform.baseVal.numberOfItems) { var c = n.transform.baseVal.consolidate().matrix; m = m ? c.multiply(m) : c; }
    }
    var ss = from.cloneNode(false), into = ss, keys = Object.keys(at);
    ss.setAttribute('class', 'sk-layer sk-mv');
    from.parentNode.insertBefore(ss, from.nextSibling);
    if (m || keys.length) {
      into = document.createElementNS(SVGNS, 'g');
      keys.forEach(function (k) { into.setAttribute(k, at[k]); });
      if (m) into.setAttribute('transform', 'matrix(' + [m.a, m.b, m.c, m.d, m.e, m.f].join(' ') + ')');
      ss.appendChild(into);
    }
    into.appendChild(sun);
    ent.sun = ss;
    ent.sunM = m;
  }
  var sky = root.querySelector('#sky');
  if (sky) {
    var gs = Array.prototype.filter.call(sky.children, function (c) { return c.tagName === 'g'; });
    gs.slice(0, 3).forEach(function (c, i) { wrap(c, 'sk-drift sk-d' + i); });
  }
  var fig = root.querySelector('#figure');
  if (fig) wrap(fig, 'sk-fig');
  each(root.querySelectorAll('[id]'), function (e) {
    if (STATE_RE.test(e.getAttribute('data-sk-id') || e.id) && !e.closest('defs')) { e.classList.add('sk-st', 'sk-off'); ent.states.push(e); }
  });
  return ent;
}

// The centre of the drawn #sun-anchor in user units (needs the slice in the DOM); null-safe fallback to sun.js
function measureSun(ent, fallback) {
  var el = ent.sunEl;
  if (!el) return fallback;
  try {
    var b = el.getBBox();
    if (!b.width && !b.height) return fallback;
    var x = b.x + b.width / 2, y = b.y + b.height / 2, tl = el.transform.baseVal, m = ent.sunM;
    if (tl.numberOfItems) { var o = tl.consolidate().matrix; m = m ? m.multiply(o) : o; } // own transform, then the old parents'
    if (m) { var nx = m.a * x + m.c * y + m.e; y = m.b * x + m.d * y + m.f; x = nx; }
    return { x: x, y: y };
  } catch (err) { return fallback; }
}

// k: signed fraction of DIST; dx, dy: the sun's offset from its drawn spot (user units); s: px per user unit; op: slice opacity; z: camera push (1 = none)
function setPose(ent, k, op, dx, dy, s, z) {
  ent.mv.forEach(function (m) { m.el.style.transform = 'translate3d(' + (k * DIST * m.rate * s).toFixed(1) + 'px,0,0)' + (z > 1 && m.push ? ' scale(' + z.toFixed(4) + ')' : ''); });
  if (ent.sun) ent.sun.style.transform = 'translate3d(' + (dx * s).toFixed(1) + 'px,' + (dy * s).toFixed(1) + 'px,0)';
  ent.root.style.opacity = op >= 1 ? '' : String(op);
}
function clearPose(ent) {
  ent.mv.forEach(function (m) { m.el.style.transform = ''; });
  if (ent.sun) ent.sun.style.transform = '';
  ent.root.style.opacity = '';
}

/** @param {HTMLElement} host positioned container (gets class sk-host); scenes may put their own overlay children after the slices
 *  @param {{game:'g1'|'g2', slices:string[], reducedMotion:boolean, saveData:boolean, cinema?:boolean}} o slices[i] is the URL of stop i+1; cinema: the 2.6 s walk with a camera push */
export function createSketchPlayer(host, o) {
  var game = o.game, slices = o.slices || [], reduced = !!o.reducedMotion, saveData = !!o.saveData;
  var cache = {}, cur = null, walk = null, token = 0, raf = 0, visible = true, dead = false, io = null;
  var pid = game + 'p' + (seq++);

  function calm() { return reduced || saveData; }
  function sync() {
    host.classList.toggle('sk-breathe', visible && !calm() && !dead && !walk); // no breathing while a walk repaints
    host.classList.toggle('sk-instant', calm());
  }
  host.classList.add('sk-host');
  sync();
  if (window.IntersectionObserver) {
    io = new IntersectionObserver(function (es) {
      visible = es[es.length - 1].isIntersecting;
      sync();
      if (!visible && raf) { cancelAnimationFrame(raf); raf = 0; }
      if (visible) schedule();
    }, { threshold: 0 });
    io.observe(host);
  }

  function load(stop) { // -> Promise<ent|null>; null when missing, 404, slow or not valid SVG (and the failure is not cached)
    if (cache[stop]) return cache[stop];
    if (!slices[stop - 1]) return Promise.resolve(null);
    var p = fetch(slices[stop - 1]).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.text();
    }).then(function (txt) {
      var doc = new DOMParser().parseFromString(txt, 'image/svg+xml');
      if (doc.documentElement.nodeName !== 'svg' || doc.getElementsByTagName('parsererror').length) throw new Error('bad svg');
      return prepare(document.importNode(doc.documentElement, true), pid + 's' + stop + '-', stop);
    }).catch(function () { delete cache[stop]; return null; });
    cache[stop] = p;
    return p;
  }
  function preload(stop) { if (!saveData && stop <= slices.length) load(stop); }
  function loadSoon(stop) {
    var t;
    return Promise.race([load(stop), new Promise(function (res) { t = setTimeout(function () { res(null); }, LOAD_MS); })])
      .then(function (ent) { clearTimeout(t); return ent; });
  }

  function mount(ent, after) {
    clearPose(ent);
    ent.states.forEach(function (e) { e.classList.add('sk-off'); }); // a re-entered cached slice starts clean; the scene shows what it needs
    host.insertBefore(ent.root, after ? after.root.nextSibling : host.firstChild);
    if (!ent.sunPos) ent.sunPos = measureSun(ent, sunFor(game, ent.stop));
  }
  function unmount(ent) { clearPose(ent); if (ent.root.parentNode === host) host.removeChild(ent.root); }

  // The outgoing slice stays fully opaque; only the incoming one (mounted above it) fades in, so no paper shows through mid-walk.
  // Cinematic walk: the camera pushes in (scale up to 1.04 on far and street, settling back), the incoming slice fades over the middle 60 % of the walk
  // and the sun glides on its own, lagging curve. Everything is transform and opacity.
  function apply(w, p) {
    var c = w.cin, e = c ? c.ease(p) : ease(p), a = w.a, b = w.b;
    var z = c ? 1 + c.push * Math.sin(Math.PI * p) : 1, op = c ? smooth((p - c.fadeFrom) / (c.fadeTo - c.fadeFrom)) : e;
    var se = c ? Math.pow(e, 1.5) : e;
    setPose(w.out, -w.dir * e, 1, (b.x - a.x) * se, (b.y - a.y) * se, w.s, z);
    setPose(w.inn, w.dir * (1 - e), op, (a.x - b.x) * (1 - se), (a.y - b.y) * (1 - se), w.s, z);
  }
  function tick(now) {
    raf = 0;
    if (!walk || !visible || dead) return;
    walk.t += walk.last ? Math.min(now - walk.last, 200) : 0; // a long gap (hidden tab) never skips the walk
    walk.last = now;
    if (walk.t >= walk.ms) endWalk();
    else { apply(walk, walk.t / walk.ms); schedule(); }
  }
  function schedule() { if (walk && visible && !raf && !dead) raf = requestAnimationFrame(tick); }
  function endWalk() {
    var w = walk;
    if (!w) return;
    walk = null;
    host.classList.remove('sk-walking');
    sync();
    if (raf) { cancelAnimationFrame(raf); raf = 0; }
    unmount(w.out);
    clearPose(w.inn);
    preload(w.inn.stop + 1);
    w.done();
  }

  function goTo(stop, opts) {
    var tk = ++token, wantWalk = !!(opts && opts.walk);
    endWalk(); // a new goTo jumps any running walk to its end first
    return loadSoon(stop).then(function (ent) {
      if (tk !== token || dead) return;
      if (!ent || (cur && cur === ent)) { preload(stop + 1); return; } // load failed or same stop: the previous slice and its tags stay
      var out = cur;
      cur = ent;
      mount(ent, out);
      if (!out) { preload(stop + 1); return; }
      if (!wantWalk || calm() || !visible) { unmount(out); preload(stop + 1); return; }
      return new Promise(function (resolve) {
        var r = host.getBoundingClientRect();
        walk = { out: out, inn: ent, dir: ent.stop > out.stop ? 1 : -1, a: out.sunPos, b: ent.sunPos, s: Math.max(r.width / 1440, r.height / 900), cin: o.cinema ? CINEMA : null, ms: o.cinema ? CINEMA.ms : WALK_MS, t: 0, last: 0, done: resolve };
        host.classList.add('sk-walking'); // will-change on the layers only while they move
        sync();
        apply(walk, 0);
        schedule();
      });
    });
  }

  function stateEl(id) { return cur ? cur.root.querySelector('[id="' + id + '"],[data-sk-id="' + id + '"]') : null; }

  function draw(e) { // lines draw themselves in, one after the other (open paths in [data-draw] groups)
    var groups = e.hasAttribute('data-draw') ? [e] : Array.prototype.slice.call(e.querySelectorAll('[data-draw]'));
    var paths = [];
    groups.forEach(function (g) { each(g.children, function (p) { if (p.getTotalLength) paths.push(p); }); });
    paths.forEach(function (p) {
      var len = Math.ceil(p.getTotalLength()) + 1;
      p.style.transition = 'none';
      p.style.strokeDasharray = len;
      p.style.strokeDashoffset = len;
    });
    void e.getBoundingClientRect(); // commit the hidden start before the transition
    var step = Math.min(90, 900 / (paths.length || 1));
    paths.forEach(function (p, i) {
      p.style.transition = 'stroke-dashoffset 700ms ease-out ' + Math.round(i * step) + 'ms';
      p.style.strokeDashoffset = '0';
      clearTimeout(p.skT); // a second draw on the same paths takes over the clean-up
      p.skT = setTimeout(function () { p.style.transition = p.style.strokeDasharray = p.style.strokeDashoffset = ''; }, 760 + i * step);
    });
  }

  return {
    goTo: goTo,
    show: function (id, on, opts) {
      var e = stateEl(id);
      if (!e) return;
      e.classList.toggle('sk-off', !on);
      if (on && opts && opts.draw && !calm()) draw(e);
    },
    anchor: function (id) { var e = stateEl(id); return e ? e.getBoundingClientRect() : null; },
    isWalking: function () { return !!walk; },
    finishWalk: endWalk,
    setReducedMotion: function (b) { reduced = !!b; if (calm()) endWalk(); sync(); },
    destroy: function () {
      dead = true;
      token++;
      endWalk();
      if (io) io.disconnect();
      sync();
      host.classList.remove('sk-host', 'sk-breathe', 'sk-instant', 'sk-walking');
      Object.keys(cache).forEach(function (k) { cache[k].then(function (ent) { if (ent && ent.root.parentNode === host) host.removeChild(ent.root); }); });
      cache = {};
      cur = null;
    }
  };
}
