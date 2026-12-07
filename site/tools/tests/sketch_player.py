#!/usr/bin/env python3
"""sketch_player.py: Playwright (Python, channel="chrome") tests of the sketch player (site/js/sketch/player.js) on sketch_harness.html.

  python site/tools/tests/make_fixture_slices.py     (once: writes the synthetic slices the harness loads)
  python site/tools/tests/sketch_player.py

Serves site/ itself on a free port (like smoke.py). Tests, at 1440x900 and 320x568 (mobile emulation, touch) where it matters:
  walk                  goTo(2,{walk:true}) resolves in under 2.6 s, isWalking() is true mid-way and false after, one slice left in the DOM
  cinema                (Game 1) 2.3-3.3 s walk; the camera push scales far and street (not near) to ~1.04 mid-walk; the incoming slice is still clear early and half in at the middle
  parallax              mid-walk the far / street / near layers move 0.28 : 1 : 1.22 and the sun glides between its two spots
  reduced motion        resolves in under 50 ms, no walk, no breathing class
  finishWalk            jumps a running walk to its end at once
  resize recrops        the safe box x 530-910, y 205-695 is fully inside the host at 320x568, and again after a resize from 1440x900
  offscreen pauses      scrolled away mid-walk: zero rAF requests and no breathing; scrolled back: the walk resumes and resolves
  load failure          s3 returns 404: goTo(3) resolves, the previous slice and its shown tag stay, anchor() still answers
  save-data             no preload of the next slice (a normal player preloads it), instant change, no breathing
  state groups          start hidden, show() reveals them, show(...,{draw:true}) draws lines in and then cleans up
  art                   an authored transform survives the wrappers; gradient ids are scoped per slice; zero console errors
"""
import http.server
import re
import pathlib
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[2]
URL = "/tools/tests/sketch_harness.html"
SAFE = (530, 205, 910, 695)

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not ok) else ""), flush=True)


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(SITE), **k)

        def log_message(self, *a):
            pass

    class S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True

        def handle_error(self, request, client_address):  # the browser aborting a request mid-send is not a test failure
            pass

    srv = S(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def open_page(b, base, vw, vh, touch, route404=None, query=""):
    ctx = b.new_context(viewport={"width": vw, "height": vh}, has_touch=touch, is_mobile=touch, device_scale_factor=1)
    pg = ctx.new_page()
    pg.errs, pg.reqs = [], []
    pg.on("console", lambda m: pg.errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: pg.errs.append("PAGEERROR " + str(e)))
    pg.on("request", lambda r: pg.reqs.append(r.url))
    if route404:
        pg.route(f"**/{route404}", lambda r: r.fulfill(status=404, body="nope"))
    pg.goto(base + URL + query, wait_until="load")
    pg.wait_for_function("window.__ready === true")
    return ctx, pg


def fire(pg, js):
    """Run js in the page without waiting for a promise it creates (pg.evaluate would await it)."""
    pg.evaluate("() => { " + js + "; }")


JS_WALK_MS = """async () => { await window.__player.goTo(1, { walk: false }); await new Promise(function (r) { setTimeout(r, 300); });
  var t = performance.now(); await window.__player.goTo(2, { walk: true }); return performance.now() - t; }"""


def timed_ok(pg, ms, lo=1800, hi=2600):
    """A walk is timer-based, so a machine at 100% CPU can stretch one run: accept the first of up to 3 runs inside the window."""
    for _ in range(2):
        if lo <= ms < hi:
            break
        ms = pg.evaluate(JS_WALK_MS)
    return lo <= ms < hi, ms


JS_SUN_CX = """() => { var c = document.querySelector('#host > .sk-slice:last-of-type circle'); return c ? Number(c.getAttribute('cx')) : null; }"""
JS_SLICES = "() => document.querySelectorAll('#host > .sk-slice').length"
JS_SAFE = """(s) => {
  var h = document.getElementById('host').getBoundingClientRect();
  var svg = document.querySelector('#host > .sk-slice:last-of-type svg.sk-layer'), m = svg.getScreenCTM();
  function pt(x, y) { var p = svg.createSVGPoint(); p.x = x; p.y = y; return p.matrixTransform(m); }
  var a = pt(s[0], s[1]), b = pt(s[2], s[3]);
  return { ax: a.x - h.left, ay: a.y - h.top, bx: b.x - h.left, by: b.y - h.top, w: h.width, h: h.height };
}"""


def safe_visible(pg):
    r = pg.evaluate(JS_SAFE, list(SAFE))
    ok = r["ax"] >= -0.5 and r["ay"] >= -0.5 and r["bx"] <= r["w"] + 0.5 and r["by"] <= r["h"] + 0.5
    return ok, r


def test_walk(b, base, vw, vh, touch):
    L = f"{vw}x{vh}"
    ctx, pg = open_page(b, base, vw, vh, touch)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(400)  # the preload of s2 settles
    check(f"{L} walk: first slice is s1 (sun cx 170)", pg.evaluate(JS_SUN_CX) == 170, pg.evaluate(JS_SUN_CX))
    # start the walk and sample it in the page at +700 ms (one evaluate, so the Python/browser round trip cannot skew the sample)
    pr = pg.evaluate("""async () => {
      window.__t0 = performance.now();
      window.__done = window.__player.goTo(2, { walk: true }).then(function () { window.__ms = performance.now() - window.__t0; });
      await new Promise(function (r) { setTimeout(r, 700); });
      var inn = document.querySelector('#host > .sk-slice:last-of-type');
      function sunGap() { var c = document.querySelectorAll('#host > .sk-slice #sun-anchor circle'), a = c[0].getBoundingClientRect(), b = c[c.length - 1].getBoundingClientRect();
        return Math.hypot(a.left + a.width / 2 - b.left - b.width / 2, a.top + a.height / 2 - b.top - b.height / 2); }
      function tx(id) { var g = inn.querySelector('#' + id).parentNode; var m = /translate3d\\(([-0-9.]+)px/.exec(g.style.transform); return m ? Number(m[1]) : null; }
      return { walking: window.__player.isWalking(), slices: document.querySelectorAll('#host > .sk-slice').length,
               far: tx('far'), street: tx('street'), near: tx('near'), sun: inn.querySelector('#sun-anchor').ownerSVGElement.style.transform, op: Number(inn.style.opacity),
               outOp: document.querySelector('#host > .sk-slice').style.opacity, breathe: document.getElementById('host').classList.contains('sk-breathe'),
               wc: getComputedStyle(inn.querySelector('.sk-mv')).willChange, layerSvgs: inn.querySelectorAll(':scope > svg.sk-layer').length, sunGap: sunGap() };
    }""")
    check(f"{L} walk: isWalking() true mid-way", pr["walking"] is True, pr)
    check(f"{L} walk: two slices in the DOM mid-way", pr["slices"] == 2, pr)
    ok = pr["street"] and abs(pr["far"] / pr["street"] - 0.28) < 0.02 and abs(pr["near"] / pr["street"] - 1.22) < 0.02
    check(f"{L} parallax: far 0.28x, street 1x, near 1.22x mid-walk", ok, pr)
    check(f"{L} perf: the outgoing slice stays at opacity 1, no breathing during the walk, will-change on moving layers, one svg per layer",
          pr["outOp"] == "" and not pr["breathe"] and pr["wc"] == "transform" and pr["layerSvgs"] >= 6, pr)
    check(f"{L} sun: the two suns stay together while gliding (gap {pr['sunGap']:.1f}px)", pr["sunGap"] < 2, pr)
    check(f"{L} parallax: the sun glides (offset set) and the incoming slice is partly faded in", "translate3d(" in pr["sun"] and 0 < pr["op"] < 1, pr)
    pg.wait_for_function("window.__ms !== undefined", timeout=5000)
    ok, ms = timed_ok(pg, pg.evaluate("window.__ms"))
    check(f"{L} walk: goTo(2,{{walk:true}}) resolved in {ms:.0f} ms (1800..2600)", ok, ms)
    check(f"{L} walk: isWalking() false after, one slice left, it is s2 (sun cx 330)",
          pg.evaluate("window.__player.isWalking()") is False and pg.evaluate(JS_SLICES) == 1 and pg.evaluate(JS_SUN_CX) == 330,
          (pg.evaluate(JS_SLICES), pg.evaluate(JS_SUN_CX)))
    inline = pg.evaluate("""() => { var g = document.querySelectorAll('#host .sk-mv, #host .sk-slice'), bad = 0;
      g.forEach(function (e) { if (e.style.transform || e.style.opacity) bad++; }); return bad; }""")
    check(f"{L} walk: layer transforms cleared after the walk", inline == 0, inline)

    # finishWalk (Back pressed mid-walk)
    resolved = pg.evaluate("""async () => {
      var settled = false;
      var p = window.__player.goTo(3, { walk: true }).then(function () { settled = true; });
      await new Promise(function (r) { setTimeout(r, 500); });
      var walkingBefore = window.__player.isWalking();
      window.__player.finishWalk();
      for (var i = 0; i < 6; i++) await Promise.resolve();   // microtasks only: no timer can excuse a late resolve
      return { walkingBefore: walkingBefore, settled: settled, walking: window.__player.isWalking() };
    }""")
    check(f"{L} finishWalk: jumps to the end at once (promise resolved in the same tick, not walking)", resolved["walkingBefore"] and resolved["settled"] and not resolved["walking"], resolved)
    check(f"{L} finishWalk: ends on s3 (sun cx 500), one slice", pg.evaluate(JS_SUN_CX) == 500 and pg.evaluate(JS_SLICES) == 1)
    # a goTo during a walk finishes the running walk first
    fire(pg, "window.__a = window.__player.goTo(4, { walk: true })")
    pg.wait_for_timeout(400)
    fire(pg, "window.__b = window.__player.goTo(5, { walk: false })")
    pg.evaluate("Promise.all([window.__a, window.__b])")
    pg.wait_for_timeout(300)
    check(f"{L} goTo during a walk: no stuck state, lands on s5 (sun cx 930)", pg.evaluate("window.__player.isWalking()") is False and pg.evaluate(JS_SUN_CX) == 930 and pg.evaluate(JS_SLICES) == 1,
          (pg.evaluate(JS_SUN_CX), pg.evaluate(JS_SLICES)))
    # walking back
    back = pg.evaluate("""async () => {
      window.__player.goTo(4, { walk: true });
      await new Promise(function (r) { setTimeout(r, 500); });
      var inn = document.querySelector('#host > .sk-slice:last-of-type');
      var m = /translate3d\\(([-0-9.]+)px/.exec(inn.querySelector('#street').parentNode.style.transform); return m ? Number(m[1]) : null; }""")
    check(f"{L} walk back: the incoming street arrives from the left (negative offset)", back is not None and back < 0, back)
    pg.evaluate("window.__player.finishWalk()")
    check(f"{L} no console errors", not pg.errs, pg.errs[:3])
    ctx.close()


def test_cinema(b, base):
    """The cinematic walk of Game 1 (o.cinema): about 2.6 s, a camera push mid-walk, the incoming slice fading over the middle 60 %."""
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({ cinema: true })")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(400)
    pr = pg.evaluate("""async () => {
      var t0 = performance.now(), out = {};
      var done = window.__player.goTo(2, { walk: true }).then(function () { out.ms = performance.now() - t0; });
      function at(ms, key) { return new Promise(function (r) { setTimeout(function () {
        var inn = document.querySelector('#host > .sk-slice:last-of-type');
        function tf(id) { return inn.querySelector('#' + id).parentNode.style.transform; }
        out[key] = { op: Number(inn.style.opacity), street: tf('street'), far: tf('far'), near: tf('near'), t: performance.now() - t0 };
        r(); }, ms); }); }
      await at(250, 'early');
      await at(1300 - 250, 'mid');
      await done;
      return out;
    }""")
    z = lambda t: float((re.search(r"scale\(([0-9.]+)\)", t) or [0, 1])[1] if re.search(r"scale\(([0-9.]+)\)", t) else 1)
    check(f"cinema: goTo walk resolved in {pr['ms']:.0f} ms (2300..3300)", 2300 <= pr["ms"] < 3300, pr["ms"])
    check(f"cinema: early (+{pr['early']['t']:.0f} ms) the incoming slice is still clear ({pr['early']['op']:.2f})", pr["early"]["op"] < 0.08, pr["early"])
    check(f"cinema: mid-walk the incoming slice is about half in ({pr['mid']['op']:.2f})", 0.3 < pr["mid"]["op"] < 0.7, pr["mid"])
    check(f"cinema: mid-walk the camera has pushed in on street and far (x{z(pr['mid']['street']):.3f}), not on near", z(pr["mid"]["street"]) > 1.03 and z(pr["mid"]["far"]) > 1.03 and "scale" not in pr["mid"]["near"], pr["mid"])
    left = pg.evaluate("() => Array.from(document.querySelectorAll('#host .sk-mv, #host .sk-slice')).filter(function (e) { return e.style.transform || e.style.opacity; }).length")
    check("cinema: transforms and opacity cleared after the walk (the push settles)", left == 0, left)
    check("cinema: zero console errors", not pg.errs, pg.errs[:3])
    ctx.close()


def test_reduced(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({ reducedMotion: true })")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(400)
    ms = pg.evaluate("""async () => { var t = performance.now(); var p = window.__player.goTo(2, { walk: true }); var w = window.__player.isWalking(); await p;
      return { ms: performance.now() - t, walking: w, after: window.__player.isWalking() }; }""")
    check(f"reduced motion: goTo(2,{{walk:true}}) resolves in {ms['ms']:.1f} ms (< 50), never walks", ms["ms"] < 50 and not ms["walking"] and not ms["after"], ms)
    check("reduced motion: swapped to s2, one slice, no breathing class", pg.evaluate(JS_SUN_CX) == 330 and pg.evaluate(JS_SLICES) == 1 and not pg.evaluate("document.getElementById('host').classList.contains('sk-breathe')"))
    an = pg.evaluate("getComputedStyle(document.querySelector('#host .sk-fig')).animationName")
    check("reduced motion: the figure does not breathe (animation none)", an == "none", an)
    # switching it on at run time
    pg.evaluate("window.__player.setReducedMotion(false)")
    check("setReducedMotion(false): breathing class back", pg.evaluate("document.getElementById('host').classList.contains('sk-breathe')"))
    fire(pg, "window.__player.goTo(3, { walk: true })")
    pg.wait_for_timeout(300)
    pg.evaluate("window.__player.setReducedMotion(true)")
    check("setReducedMotion(true) mid-walk ends the walk", pg.evaluate("window.__player.isWalking()") is False and pg.evaluate(JS_SLICES) == 1)
    ctx.close()


def test_breathing(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(200)
    fig = pg.evaluate("getComputedStyle(document.querySelector('#host .sk-fig')).animationName")
    sky = pg.evaluate("Array.from(document.querySelectorAll('#host .sk-drift')).map(function (e) { return getComputedStyle(e).animationName; })")
    check(f"breathing: figure animates ({fig}) and {len(sky)} sky groups drift (max 3)", fig == "sk-breathe" and 1 <= len(sky) <= 3 and all(s != "none" for s in sky), (fig, sky))
    # only transform / opacity: the animation names are the three keyframes of sketch.css, which use transform only
    ctx.close()


def test_resize_recrops(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    ok, r = safe_visible(pg)
    check("resize recrops: safe box visible at 1440x900", ok, r)
    pg.set_viewport_size({"width": 320, "height": 568})
    pg.wait_for_timeout(150)
    ok, r = safe_visible(pg)
    check("resize recrops: safe box (x 530-910, y 205-695) fully visible at 320x568 after a resize", ok, r)
    pg.set_viewport_size({"width": 568, "height": 320})
    pg.wait_for_timeout(150)
    ok, r = safe_visible(pg)
    check("resize recrops: safe box fully visible after rotating to 568x320 (landscape)", ok, r)
    ctx.close()
    ctx, pg = open_page(b, base, 320, 568, True)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    ok, r = safe_visible(pg)
    check("resize recrops: safe box fully visible when loaded at 320x568 (mobile emulation)", ok, r)
    ctx.close()


def test_offscreen(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(400)
    fire(pg, "window.__t0 = performance.now(); window.__done = window.__player.goTo(2, { walk: true }).then(function () { window.__ms = performance.now() - window.__t0; })")
    pg.wait_for_timeout(500)
    pg.evaluate("window.scrollTo(0, 3000)")
    pg.wait_for_timeout(250)
    pg.evaluate("window.__raf = 0")
    pg.wait_for_timeout(600)
    n = pg.evaluate("window.__raf")
    check(f"offscreen pauses: no rAF ticks while scrolled away mid-walk ({n})", n == 0, n)
    check("offscreen pauses: the walk is still pending (not lost)", pg.evaluate("window.__player.isWalking()") is True)
    cls = pg.evaluate("document.getElementById('host').classList.contains('sk-breathe')")
    an = pg.evaluate("getComputedStyle(document.querySelector('#host .sk-fig')).animationName")
    check(f"offscreen pauses: breathing off while away (class {cls}, animation {an})", not cls and an == "none", (cls, an))
    # a goTo made while away swaps instantly (nothing to watch)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.wait_for_function("window.__ms !== undefined", timeout=5000)
    check(f"offscreen pauses: back in view the walk resumes and resolves ({pg.evaluate('window.__ms'):.0f} ms total)", pg.evaluate("window.__player.isWalking()") is False and pg.evaluate(JS_SLICES) == 1)
    pg.wait_for_timeout(150)
    check("offscreen pauses: breathing back on after returning", pg.evaluate("document.getElementById('host').classList.contains('sk-breathe')"))
    pg.evaluate("window.scrollTo(0, 3000)")
    pg.wait_for_timeout(250)
    ms = pg.evaluate("""async () => { var t = performance.now(); await window.__player.goTo(3, { walk: true }); return performance.now() - t; }""")
    check(f"offscreen: a goTo made while scrolled away swaps instantly ({ms:.0f} ms)", ms < 100, ms)
    ctx.close()


def test_load_failure(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False, route404="g1/s3.svg")
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.evaluate("window.__player.goTo(2, { walk: true })")  # awaited: the walk to s2 is over
    pg.evaluate("window.__player.show('tag-food-cut', true)")
    pg.wait_for_timeout(100)
    res = pg.evaluate("""async () => { var t = performance.now(); await window.__player.goTo(3, { walk: true }); return { ms: performance.now() - t, walking: window.__player.isWalking() }; }""")
    check(f"load failure keeps tags: goTo(3) resolved in {res['ms']:.0f} ms with a 404, not walking", res["ms"] < 1500 and not res["walking"], res)
    check("load failure keeps tags: previous slice (s2, sun cx 330) stays, one slice", pg.evaluate(JS_SUN_CX) == 330 and pg.evaluate(JS_SLICES) == 1, pg.evaluate(JS_SUN_CX))
    tag = pg.evaluate("document.querySelector('#host [id=\"tag-food-cut\"]').classList.contains('sk-off')")
    anc = pg.evaluate("window.__player.anchor('tag-food-cut') !== null")
    check("load failure keeps tags: the shown tag is still on and anchor() answers", tag is False and anc, (tag, anc))
    check("load failure: anchor() of an id the slice lacks is null", pg.evaluate("window.__player.anchor('tag-nope') === null"))
    # later stops still work
    fire(pg, "window.__player.goTo(4, { walk: false })")
    pg.wait_for_timeout(300)
    check("load failure: stop 4 still loads afterwards (sun cx 720)", pg.evaluate(JS_SUN_CX) == 720, pg.evaluate(JS_SUN_CX))
    bad = [e for e in pg.errs if "404" not in e and "Failed to load resource" not in e]
    check("load failure: no console error other than the 404 itself", not bad, bad[:3])
    ctx.close()


def test_save_data(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({ saveData: true })")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(500)
    got2 = any(u.endswith("/g1/s2.svg") for u in pg.reqs)
    check("save-data: s2 is NOT preloaded after s1", not got2)
    ms = pg.evaluate("""async () => { var t = performance.now(); var p = window.__player.goTo(2, { walk: true }); var w = window.__player.isWalking(); await p; return { ms: performance.now() - t, w: w }; }""")
    check(f"save-data: goTo(2,{{walk:true}}) loads on demand and swaps instantly (no walk)", not ms["w"] and pg.evaluate(JS_SUN_CX) == 330, ms)
    check("save-data: no breathing class", not pg.evaluate("document.getElementById('host').classList.contains('sk-breathe')"))
    ctx.close()
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(500)
    check("control: without save-data s2 IS preloaded after s1", any(u.endswith("/g1/s2.svg") for u in pg.reqs))
    ctx.close()


def test_states_and_art(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(2, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    hidden = pg.evaluate("""() => ['tag-food-enough', 'tag-food-cut', 'bag-groceries', 'bag-empty', 'notes-hand'].every(function (id) {
      return document.querySelector('#host [id="' + id + '"]').classList.contains('sk-off'); })""")
    check("state groups: start hidden", hidden)
    layers = pg.evaluate("""() => ['sky', 'far', 'street', 'near', 'figure', 'sun-anchor'].every(function (id) {
      return !document.querySelector('#host [id="' + id + '"]').classList.contains('sk-off'); })""")
    check("state groups: the layers are never hidden", layers)
    pg.evaluate("window.__player.show('tag-food-cut', true); window.__player.show('tag-food-cut', false); window.__player.show('tag-food-enough', true)")
    on = pg.evaluate("""() => [document.querySelector('#host [id="tag-food-cut"]').classList.contains('sk-off'),
                           document.querySelector('#host [id="tag-food-enough"]').classList.contains('sk-off')]""")
    check("show(): on, off and on again toggle the groups", on == [True, False], on)
    # draw-in
    pg.evaluate("window.__player.show('bag-groceries', true, { draw: true })")
    mid = pg.evaluate("""() => Array.from(document.querySelectorAll('#host [id="bag-groceries"] [data-draw] > path')).map(function (p) {
      return { da: p.style.strokeDasharray, off: p.style.strokeDashoffset, tr: p.style.transition }; })""")
    check(f"draw: lines get a dash and an offset transition ({len(mid)} paths)", len(mid) == 3 and all(m["da"] and m["tr"].startswith("stroke-dashoffset") for m in mid), mid)
    pg.wait_for_timeout(1300)
    after = pg.evaluate("""() => Array.from(document.querySelectorAll('#host [id="bag-groceries"] [data-draw] > path')).map(function (p) {
      return p.style.strokeDasharray + '|' + p.style.strokeDashoffset + '|' + p.style.transition; })""")
    check("draw: inline dash styles are cleaned up afterwards", all(a == "||" for a in after), after)
    # authored transforms survive the wrappers; gradient ids scoped
    art = pg.evaluate("""() => {
      var fig = document.querySelector('#host #figure'), far = document.querySelector('#host #far path');
      return { figT: fig.getAttribute('transform'), figWrap: fig.parentNode.getAttribute('class'), farT: far.getAttribute('transform'),
               fill: document.querySelector('#host #sky rect').getAttribute('fill'), gradIds: Array.from(document.querySelectorAll('#host linearGradient')).map(function (g) { return g.id; }) };
    }""")
    check("art: authored transform attributes survive (figure, far path)", art["figT"] == "translate(0,0)" and art["farT"], art)
    check("art: the figure sits in a .sk-fig wrapper", art["figWrap"] == "sk-fig", art)
    check("art: gradient id is scoped per slice and the fill follows it", len(art["gradIds"]) == 1 and re.fullmatch(r"g1p\d+s2-mist", art["gradIds"][0]) and art["fill"] == "url(#" + art["gradIds"][0] + ")", art)
    fire(pg, "window.__player.goTo(3, { walk: true })")
    pg.wait_for_timeout(300)
    ids = pg.evaluate("Array.from(document.querySelectorAll('#host linearGradient')).map(function (g) { return g.id; })")
    check("art: mid-walk the two slices carry different gradient ids", len(ids) == 2 and all(re.fullmatch(r"g1p\d+s[23]-mist", i) for i in ids) and ids[0] != ids[1], ids)
    pg.evaluate("window.__player.finishWalk()")
    pg.evaluate("window.__player.destroy()")
    left = pg.evaluate("document.querySelectorAll('#host svg').length + '|' + document.getElementById('host').className")
    check("destroy(): slices removed and host classes cleared", left == "0|", left)
    check("no console errors", not pg.errs, pg.errs[:3])
    ctx.close()


def test_g2(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False, query="?game=g2")
    pg.evaluate("mk({})")
    fire(pg, "window.__player.goTo(1, { walk: false })")
    pg.wait_for_function("document.querySelectorAll('#host > .sk-slice').length === 1")
    pg.wait_for_timeout(300)
    ok, ms = timed_ok(pg, pg.evaluate("""async () => { var t = performance.now(); await window.__player.goTo(2, { walk: true }); return performance.now() - t; }"""))
    check(f"game 2: walk 1 -> 2 resolves in {ms:.0f} ms and lands on s2 (sun cx 900)", ok and pg.evaluate(JS_SUN_CX) == 900, (ms, pg.evaluate(JS_SUN_CX)))
    # nested sun: g2/s3 draws #sun-anchor inside a transformed group inside #sky. It must be lifted out, in the same place, with the inherited stroke.
    r = pg.evaluate("""async () => {
      await window.__player.goTo(3, { walk: false });
      var sl = document.querySelector('#host > .sk-slice'), sun = sl.querySelector('#sun-anchor'), c = sun.querySelector('circle');
      var lay = sl.querySelector('svg.sk-layer'), m = lay.getScreenCTM(), cr = c.getBoundingClientRect();
      var want = { x: m.a * 1250 + m.e, y: m.d * 480 + m.f };
      return { inSky: !!sl.querySelector('#sky #sun-anchor'), svgIsLayer: sun.ownerSVGElement.classList.contains('sk-mv'), siblingOfSky: sun.ownerSVGElement.previousElementSibling.querySelector('#sky') !== null,
               dx: cr.left + cr.width / 2 - want.x, dy: cr.top + cr.height / 2 - want.y, stroke: getComputedStyle(c).stroke };
    }""")
    check("nested sun: lifted out of #sky into its own svg right after the sky", not r["inSky"] and r["svgIsLayer"] and r["siblingOfSky"], r)
    check(f"nested sun: still drawn at its place (off by {r['dx']:.1f}, {r['dy']:.1f} px) with its inherited stroke", abs(r["dx"]) < 1.5 and abs(r["dy"]) < 1.5 and r["stroke"] == "rgb(58, 58, 58)", r)
    g = pg.evaluate("""async () => {
      await window.__player.goTo(2, { walk: false });
      window.__player.goTo(3, { walk: true });
      await new Promise(function (r) { setTimeout(r, 900); });
      var c = document.querySelectorAll('#host > .sk-slice #sun-anchor circle'), a = c[0].getBoundingClientRect(), b = c[c.length - 1].getBoundingClientRect();
      var gap = Math.hypot(a.left + a.width / 2 - b.left - b.width / 2, a.top + a.height / 2 - b.top - b.height / 2);
      window.__player.finishWalk(); return gap; }""")
    check(f"nested sun: the glide into the nested-sun slice keeps both suns together (gap {g:.1f}px)", g < 2, g)
    ctx.close()


def test_drawn_sun_and_style(b, base):
    """The sun glides to the DRAWN #sun-anchor (bbox centre), not to the sun.js spot; <style> is stripped."""
    ctx, pg = open_page(b, base, 1440, 900, False)

    def s2(route):
        body = route.fetch().text().replace('cx="330"', 'cx="700"').replace("<defs>", "<style>g { fill: red; }</style><defs>")
        route.fulfill(response=route.fetch(), body=body)

    pg.route("**/g1/s2.svg", s2)
    pg.evaluate("mk({})")
    pg.evaluate("window.__player.goTo(1, { walk: false })")
    pg.wait_for_timeout(300)
    r = pg.evaluate("""async () => {
      window.__player.goTo(2, { walk: true });
      await new Promise(function (r) { setTimeout(r, 900); });
      var c = document.querySelectorAll('#host > .sk-slice #sun-anchor circle'), a = c[0].getBoundingClientRect(), b = c[c.length - 1].getBoundingClientRect();
      var gap = Math.hypot(a.left + a.width / 2 - b.left - b.width / 2, a.top + a.height / 2 - b.top - b.height / 2);
      window.__player.finishWalk();
      return { gap: gap, styles: document.querySelectorAll('#host style').length, cx: Number(document.querySelector('#host circle').getAttribute('cx')) };
    }""")
    check(f"sun: glides to the drawn anchor (s2 sun moved to cx 700; suns {r['gap']:.1f}px apart mid-walk, sun.js says 330)", r["cx"] == 700 and r["gap"] < 2, r)
    check("art: <style> elements are stripped from inlined slices", r["styles"] == 0, r)
    ctx.close()


def test_two_players_and_reentry(b, base):
    ctx, pg = open_page(b, base, 1440, 900, False)
    pg.evaluate("mk({})")
    pg.evaluate("window.__player.goTo(1, { walk: false })")
    pg.evaluate("window.mkSecond()")
    pg.evaluate("window.__second.goTo(1, { walk: false })")
    ids = pg.evaluate("Array.from(document.querySelectorAll('linearGradient')).map(function (g) { return g.id; })")
    check(f"two players on one page: gradient ids are unique ({ids})", len(ids) == 2 and len(set(ids)) == 2 and any(i.startswith("g2p") for i in ids) and any(i.startswith("g1p") for i in ids), ids)
    # a cached slice that is re-entered starts with its state groups hidden again
    pg.evaluate("window.__player.goTo(2, { walk: false })")
    pg.evaluate("window.__player.show('tag-food-cut', true)")
    pg.evaluate("window.__player.goTo(3, { walk: false })")
    pg.evaluate("window.__player.goTo(2, { walk: false })")
    off = pg.evaluate("document.querySelector('#host [id=\"tag-food-cut\"]').classList.contains('sk-off')")
    check("re-entering a cached slice resets its state groups to hidden", off is True, off)
    # two draw calls 400 ms apart: the first call's clean-up must not strip the second draw mid-way
    r = pg.evaluate("""async () => {
      var P = window.__player; P.goTo(1, { walk: false }); await new Promise(function (r) { setTimeout(r, 100); });
      P.goTo(2, { walk: false }); await new Promise(function (r) { setTimeout(r, 100); });
      P.show('bag-groceries', true, { draw: true });
      await new Promise(function (r) { setTimeout(r, 400); });
      P.show('bag-groceries', true, { draw: true });
      await new Promise(function (r) { setTimeout(r, 600); });   // 1000 ms after the first call: its timer (about 760 ms + stagger) would have fired
      var mid = Array.from(document.querySelectorAll('#host [id="bag-groceries"] [data-draw] > path')).map(function (p) { return p.style.strokeDasharray; });
      await new Promise(function (r) { setTimeout(r, 1500); });
      var end = Array.from(document.querySelectorAll('#host [id="bag-groceries"] [data-draw] > path')).map(function (p) { return p.style.strokeDasharray; });
      return { mid: mid, end: end };
    }""")
    check("draw: a second draw() within the first one's clean-up time keeps its dashes until it finishes", all(r["mid"]) and not any(r["end"]), r)
    ctx.close()


def test_real_slices(b, base):
    """Sanity run on Gemini's real slices (lab/r17, read only): served through the harness by route, both games, two viewports. Run with --real."""
    lab = SITE.parent / "lab" / "r17"
    for game, n in (("g1", 8), ("g2", 4)):
        for vw, vh, touch in ((1440, 900, False), (320, 568, True)):
            L = f"real {game} {vw}x{vh}"
            ctx, pg = open_page(b, base, vw, vh, touch, query=f"?game={game}")

            def real(route, request):
                route.fulfill(path=str(lab / request.url.split("/slices/")[1]), content_type="image/svg+xml")  # <game>/sN.svg

            pg.route(f"**/tools/tests/fixtures/slices/{game}/*.svg", real)
            pg.evaluate("mk({})")
            pg.evaluate("window.__player.goTo(1, { walk: false })")
            pg.wait_for_timeout(500)
            ok, r = safe_visible(pg)
            info = pg.evaluate("""() => { var sl = document.querySelector('#host > .sk-slice'); return { layers: sl.querySelectorAll(':scope > svg.sk-layer').length,
              sunInSky: !!sl.querySelector('#sky #sun-anchor'), states: sl.querySelectorAll('.sk-st').length, shown: sl.querySelectorAll('.sk-st:not(.sk-off)').length }; }""")
            check(f"{L}: s1 loads ({info['layers']} layer svgs, {info['states']} state groups all hidden), sun lifted out of sky, safe box visible",
                  info["layers"] >= 6 and not info["sunInSky"] and info["shown"] == 0 and ok, (info, r))
            w = pg.evaluate("""async () => { var t = performance.now(), p = window.__player.goTo(2, { walk: true }); await new Promise(function (r) { setTimeout(r, 700); });
              var mid = window.__player.isWalking(), c = document.querySelectorAll('#host > .sk-slice #sun-anchor'), a = c[0].getBoundingClientRect(), b = c[c.length - 1].getBoundingClientRect();
              var gap = Math.hypot(a.left + a.width / 2 - b.left - b.width / 2, a.top + a.height / 2 - b.top - b.height / 2);
              await p; return { mid: mid, ms: performance.now() - t, gap: gap }; }""")
            check(f"{L}: walk 1 -> 2 runs ({w['ms']:.0f} ms, walking mid-way {w['mid']}, suns {w['gap']:.1f}px apart)", w["mid"] and 1800 <= w["ms"] < 3500 and w["gap"] < 3, w)
            bad = []
            for k in range(1, n + 1):  # every stop loads and shows
                pg.evaluate(f"window.__player.goTo({k}, {{ walk: false }})")
                if not pg.evaluate("document.querySelectorAll('#host > .sk-slice').length === 1 && !!document.querySelector('#host #figure')"):
                    bad.append(k)
            check(f"{L}: all {n} stops load without error", not bad and not pg.errs, (bad, pg.errs[:3]))
            ctx.close()


def main():
    srv, port = serve()
    base = f"http://127.0.0.1:{port}"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        test_walk(b, base, 1440, 900, False)
        test_walk(b, base, 320, 568, True)
        test_cinema(b, base)
        test_reduced(b, base)
        test_breathing(b, base)
        test_resize_recrops(b, base)
        test_offscreen(b, base)
        test_load_failure(b, base)
        test_save_data(b, base)
        test_states_and_art(b, base)
        test_g2(b, base)
        test_drawn_sun_and_style(b, base)
        test_two_players_and_reentry(b, base)
        if "--real" in sys.argv:
            test_real_slices(b, base)
        b.close()
    srv.shutdown()
    bad = results.count(False)
    print(f"sketch_player: {len(results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
