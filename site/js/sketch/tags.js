// Tags (Task 6): the choices of a stop as real <button>s laid over the hand-drawn tag groups of the slice (tag-<key>-<opt> ids, each with a data-box "x y w h"
// in the 1440x900 user units). Below 400px, when the art is scaled too small to read, when a tag would leave the screen or when two tags would overlap, the
// same buttons become one bottom row of sketch cards (and the drawn blank tags are hidden). Overlays live inside the player's host, after the slices. No libraries, no ?. or ?? (Chrome 87).

var GAP = 6;        // px kept between two tags before they count as overlapping
var MIN_SCALE = 0.75; // below this the drawn tags are too small for a 12px two-line label
var MIN_W = 96;     // a tag button is never smaller than this or 44px high (touch target)
var MIN_H = 44;

function canHover() { return !!(window.matchMedia && window.matchMedia('(hover: hover)').matches); }

function mkLayer(host, cls) {
  var d = document.createElement('div');
  d.className = cls;
  host.appendChild(d);
  return d;
}

// The drawn tag's box (data-box) mapped to px inside the host: the slices use preserveAspectRatio "xMidYMid slice". Null when the art has no data-box.
function boxOf(host, id) {
  var els = host.querySelectorAll('[data-sk-id="' + id + '"],[id="' + id + '"]');
  var el = els.length ? els[els.length - 1] : null;
  var b = el ? el.getAttribute('data-box') : null;
  if (!b) return null;
  var p = b.split(/\s+/).map(Number);
  if (p.length < 4 || p.some(isNaN)) return null;
  var r = host.getBoundingClientRect(), s = Math.max(r.width / 1440, r.height / 900);
  return { left: (r.width - 1440 * s) / 2 + p[0] * s, top: (r.height - 900 * s) / 2 + p[1] * s, width: p[2] * s, height: p[3] * s, scale: s };
}

function grow(r, w, h) { // at least w x h, around the same centre
  var nw = Math.max(r.width, w), nh = Math.max(r.height, h);
  return { left: r.left - (nw - r.width) / 2, top: r.top - (nh - r.height) / 2, width: nw, height: nh };
}
function hit(a, b) {
  return a.left < b.left + b.width + GAP && b.left < a.left + a.width + GAP && a.top < b.top + b.height + GAP && b.top < a.top + a.height + GAP;
}

function onResize(fn) {
  var raf = 0;
  function go() { if (!raf) raf = requestAnimationFrame(function () { raf = 0; fn(); }); }
  window.addEventListener('resize', go);
  window.addEventListener('orientationchange', go);
  return function () { window.removeEventListener('resize', go); window.removeEventListener('orientationchange', go); if (raf) cancelAnimationFrame(raf); };
}

/** @param {HTMLElement} host the player's host
 *  @param {object} player createSketchPlayer(...) (show, anchor)
 *  @param {{id:string, art:string, label:string, tk:string}[]} options id = the choice key (data-opt), art = the drawn group id (tag-father-full), label = the words, tk = "Tk 415" or ''
 *  @param {function(string)} onTap called with the option id
 *  @param {{onPreview?:function(string|null)}} [hooks] hover or focus on a hover device -> id; leaving -> null
 *  @returns {{destroy:function, relayout:function, mode:function():string}} mode() is 'tags' or 'cards' */
export function createTags(host, player, options, onTap, hooks) {
  var layer = mkLayer(host, 'sk-tags');
  var btns = [], mode = '', dead = false;
  options.forEach(function (o) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'sk-tag';
    b.setAttribute('data-opt', o.id);
    b.setAttribute('aria-label', o.tk ? o.label + ', ' + o.tk : o.label);
    var l = document.createElement('span');
    l.className = 'sk-tag__l';
    l.textContent = o.label;
    b.appendChild(l);
    if (o.tk) {
      var k = document.createElement('span');
      k.className = 'sk-tag__tk';
      k.textContent = o.tk;
      b.appendChild(k);
    }
    b.addEventListener('click', function () { onTap(o.id); });
    if (hooks && hooks.onPreview) {
      b.addEventListener('mouseenter', function () { if (canHover()) hooks.onPreview(o.id); });
      b.addEventListener('focus', function () { if (canHover()) hooks.onPreview(o.id); });
      b.addEventListener('mouseleave', function () { hooks.onPreview(null); });
      b.addEventListener('blur', function () { hooks.onPreview(null); });
    }
    layer.appendChild(b);
    btns.push(b);
  });

  function relayout() {
    if (dead) return;
    var hr = host.getBoundingClientRect();
    var boxes = options.map(function (o) {
      var b = boxOf(host, o.art);
      if (b) return b;
      var a = player.anchor(o.art);
      var h = host.getBoundingClientRect();
      return a ? { left: a.left - h.left, top: a.top - h.top, width: a.width, height: a.height, scale: 1 } : null;
    });
    var cards = hr.width < 400 || boxes.some(function (b) { return !b || b.scale < MIN_SCALE; });
    var rects = [];
    if (!cards) {
      rects = boxes.map(function (b) { return grow(b, MIN_W, MIN_H); });
      cards = rects.some(function (r, i) {
        if (r.left < GAP || r.top < GAP || r.left + r.width > hr.width - GAP || r.top + r.height > hr.height - GAP) return true;
        for (var j = i + 1; j < rects.length; j++) if (hit(r, rects[j])) return true;
        return false;
      });
    }
    var next = cards ? 'cards' : 'tags', changed = next !== mode;
    mode = next;
    layer.className = 'sk-tags sk-tags--' + mode + (layer.classList.contains('is-in') ? ' is-in' : ''); // a resize must not drop the fade-in (is-in) the layer already has
    layer.setAttribute('data-count', String(options.length));
    btns.forEach(function (b, i) {
      var s = b.style;
      if (cards) { s.left = s.top = s.width = s.height = ''; }
      else { s.left = Math.round(rects[i].left) + 'px'; s.top = Math.round(rects[i].top) + 'px'; s.width = Math.round(rects[i].width) + 'px'; s.height = Math.round(rects[i].height) + 'px'; }
    });
    if (changed) options.forEach(function (o) { player.show(o.art, !cards); }); // in cards mode the blank drawn tags are hidden; touched only when the mode changes
  }
  relayout();
  var off = onResize(relayout);
  // the next frame: the layer fades in (CSS), after the first layout so the tags do not jump
  requestAnimationFrame(function () { if (!dead) layer.classList.add('is-in'); });

  return {
    relayout: relayout,
    mode: function () { return mode; },
    fade: function () { layer.classList.remove('is-in'); options.forEach(function (o) { player.show(o.art, false); }); }, // the labels and the drawn tags fade out
    destroy: function () {
      dead = true;
      off();
      options.forEach(function (o) { player.show(o.art, false); });
      if (layer.parentNode) layer.parentNode.removeChild(layer);
    }
  };
}
