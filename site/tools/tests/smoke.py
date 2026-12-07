#!/usr/bin/env python3
"""smoke.py: Playwright (Python, channel="chrome") smoke test of the served page (serves site/ itself on a free port).

  python site/tools/tests/smoke.py

At 320x568 (mobile emulation, touch) and 1440x900: zero console errors and zero failed requests, no external request; both games are played from the
first choice to an ending (the sketch walks, tapping the tags or cards); no getContext('webgl'/'webgl2'), no AudioContext, no <audio>, no navigator.vibrate call.
"""
import http.server
import pathlib
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[2]
VIEWPORTS = [(320, 568, True), (1440, 900, False)]
END_STOP = {"g1": 8, "g2": 4}
SECTION = {"g1": "game1", "g2": "game2"}

INIT = """
window.__spy = { gl: 0, audio: 0, vib: 0, audioEls: 0 };
(function () {
  var o = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t) { if (/webgl/i.test(String(t))) window.__spy.gl++; return o.apply(this, arguments); };
  ['AudioContext', 'webkitAudioContext', 'OfflineAudioContext'].forEach(function (n) {
    if (window[n]) window[n] = function () { window.__spy.audio++; throw new Error('audio is not allowed'); };
  });
  var Au = window.Audio; window.Audio = function () { window.__spy.audio++; return new Au(); };
  navigator.vibrate = function () { window.__spy.vib++; return true; };
})();
"""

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

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.request_queue_size = 128  # the default backlog of 5 refuses connections when a page opens many requests at once
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


READY_SEL = {"g1": ".sk-tags.is-in .sk-tag", "g2": ".g2-cards:not(.is-away) .g2-card"}  # Game 2 v2: cards in the HUD (one tap commits)


def play(pg, g):
    """Play one game from its first choice to an ending: tap the first tag (Game 1) or pick the first card and Go (Game 2) each time the walk has arrived.
    Returns the stop reached."""
    sec = SECTION[g]
    pg.evaluate("(id) => document.getElementById(id).scrollIntoView()", sec)
    pg.wait_for_function("(id) => document.getElementById(id).classList.contains('is-live')", arg=sec, timeout=8000)
    snap = "window.__MW__.get%sSnap()" % g.upper()
    busy = "window.__MW__.%sBusy()" % g
    stop = pg.evaluate(snap)["stop"]
    for _ in range(12):
        if stop >= END_STOP[g]:
            break
        try:
            pg.wait_for_function(f"() => !{busy} && !!document.querySelector('#{sec} {READY_SEL[g]}')", timeout=15000)
        except Exception as e:  # noqa: BLE001
            diag = pg.evaluate(f"() => [{snap}.stop, {busy}, document.visibilityState, (document.querySelector('#{sec} .sk-tags') || {{}}).className || null]")
            raise RuntimeError(f"tags never ready at stop {stop}: stop/busy/visibility/tags = {diag}") from e
        pg.wait_for_timeout(400)  # past the view's 300 ms tap lock
        tag = pg.query_selector(f"#{sec} .sk-tag" if g == "g1" else f"#{sec} .g2-card")
        tag.scroll_into_view_if_needed()
        tag.click()  # one tap commits (Game 2 too: no confirm step since 7 Dec)
        pg.wait_for_function(f"(s) => window.__MW__.get{g.upper()}Snap().stop > s", arg=stop, timeout=5000)
        stop = pg.evaluate(snap)["stop"]
    pg.wait_for_function(f"() => !{busy}", timeout=15000)
    return stop


def resize_keeps_tags(pg, vw, vh, g):
    """A resize of the stage (a phone's address bar, a rotation) re-lays the tags out: they must stay on screen (the .is-in fade-in class must survive)."""
    sec = SECTION[g]
    pg.evaluate("(id) => document.getElementById(id).scrollIntoView()", sec)
    pg.wait_for_function("(id) => document.getElementById(id).classList.contains('is-live')", arg=sec, timeout=8000)
    pg.wait_for_function(f"() => !window.__MW__.{g}Busy() && !!document.querySelector('#{sec} {READY_SEL[g]}')", timeout=15000)
    pg.set_viewport_size({"width": vw, "height": vh - 40})
    pg.wait_for_timeout(500)
    ok = pg.evaluate(f"!!document.querySelector('#{sec} {READY_SEL[g]}')")
    pg.set_viewport_size({"width": vw, "height": vh})
    pg.wait_for_timeout(300)
    return ok


def run(b, base, vw, vh, touch):
    L = f"{vw}x{vh}"
    ctx = b.new_context(viewport={"width": vw, "height": vh}, has_touch=touch, is_mobile=touch, device_scale_factor=1)
    ctx.add_init_script(INIT)
    pg = ctx.new_page()
    errs, failed, reqs = [], [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.on("requestfailed", lambda r: failed.append(r.url))
    pg.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    pg.on("request", lambda r: reqs.append(r.url))
    pg.goto(base + "/index.html?test", wait_until="load")
    for g in ("g1", "g2"):
        try:
            check(f"{L}: {g} tags stay visible after the stage is resized", resize_keeps_tags(pg, vw, vh, g))
        except Exception as e:  # noqa: BLE001
            check(f"{L}: {g} tags stay visible after the stage is resized", False, repr(e)[:300])
        try:
            stop = play(pg, g)
            check(f"{L}: {g} played from the first choice to an ending (stop {stop})", stop >= END_STOP[g], stop)
        except Exception as e:  # noqa: BLE001
            check(f"{L}: {g} played to an ending", False, repr(e)[:300])
        check(f"{L}: {g} shows its picture (the sketch scene)", pg.evaluate(f"!!document.querySelector('#{SECTION[g]} .sk-slice svg')"))
        check(f"{L}: {g} has no <filter>, <image> or <text> anywhere in its section", pg.evaluate(f"!document.querySelector('#{SECTION[g]} filter, #{SECTION[g]} .sk-slice image, #{SECTION[g]} .sk-slice text')"))
    pg.wait_for_timeout(300)
    check(f"{L}: zero console errors", not errs, errs[:3])
    check(f"{L}: zero failed requests", not failed, failed[:3])
    check(f"{L}: no external request", all(r.startswith(base) or r.startswith("data:") for r in reqs), [r for r in reqs if not r.startswith(base)][:3])
    spy = pg.evaluate("window.__spy")
    check(f"{L}: no webgl context, no audio, no vibrate ({spy})", spy == {"gl": 0, "audio": 0, "vib": 0, "audioEls": 0}, spy)
    check(f"{L}: no <audio> element", pg.evaluate("document.querySelectorAll('audio').length") == 0)
    check(f"{L}: no <filter> element anywhere in the DOM", pg.evaluate("document.querySelectorAll('filter').length") == 0)
    check(f"{L}: no horizontal overflow", pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0)
    ctx.close()


def main():
    srv, port = serve()
    base = f"http://127.0.0.1:{port}"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True, args=["--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--disable-background-timer-throttling"])  # a stalled rAF (an occluded window) made the tags' fade-in wait forever
        for vw, vh, touch in VIEWPORTS:
            run(b, base, vw, vh, touch)
        b.close()
    srv.shutdown()
    bad = results.count(False)
    print(f"smoke: {len(results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
