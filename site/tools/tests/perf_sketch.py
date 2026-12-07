#!/usr/bin/env python3
"""perf_sketch.py: frame times of the sketch walk on a slow phone (Playwright, Python, channel="chrome").

  python site/tools/tests/perf_sketch.py [--runs N] [--rate 4] [--cores N]

For each game: Chrome at 360x740 (mobile emulation, touch) with the CPU throttled 4x through CDP (Emulation.setCPUThrottlingRate), the game opened at
stop 1, one tag tapped, and every animation frame recorded (a requestAnimationFrame loop) from the tap until the walk to stop 2 has arrived.
PASS if the median frame time is under 34 ms (about 30 fps) in every run. If it fails, boot.js must switch to its light mode (no breathing) on
navigator.hardwareConcurrency <= 4 and this test re-runs (--cores N pins navigator.hardwareConcurrency to N so the light mode can be tested too).
Reports the median, the 95th percentile, the worst frame, the frame count and the walk's length, per game and run.
"""
import argparse
import statistics
import sys

from playwright.sync_api import sync_playwright

from flow_common import check, results, serve

LIMIT_MS = 34.0
GAMES = [("g1", "game1"), ("g2", "game2")]

REC = """
window.__rec = new Promise((resolve) => {
  const t = [];
  const t0 = performance.now();
  function frame(now) {
    t.push(now);
    const done = %s;
    if (done || now - t0 > 12000) { resolve(t); return; }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
});
undefined;
"""


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))]


def measure(b, base, game, sec, rate, cores):
    ctx = b.new_context(viewport={"width": 360, "height": 740}, has_touch=True, is_mobile=True, device_scale_factor=2)
    if cores:
        ctx.add_init_script("Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => %d });" % cores)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
    pg.goto(base + "/index.html?test", wait_until="load")
    start = "window.__MW__.start()" if game == "g1" else "window.__MW__.startG2()"
    for attempt in range(3):
        pg.evaluate("(id) => { window.scrollTo(0, 0); document.getElementById(id).scrollIntoView(); }", sec)
        if attempt == 2:
            pg.evaluate(start)
        try:
            pg.wait_for_function("(id) => document.getElementById(id).classList.contains('is-live')", arg=sec, timeout=8000)
            break
        except Exception:  # noqa: BLE001
            if attempt == 2:
                raise
    busy = "window.__MW__.%sBusy()" % game
    snap = "window.__MW__.get%sSnap()" % game.upper()
    # Game 1 taps a tag the scene draws; Game 2 v2 taps a card in the HUD (one tap commits, Mir 7 Dec)
    sel = ".sk-tags.is-in .sk-tag" if game == "g1" else ".g2-cards:not(.is-away) .g2-card"
    pg.wait_for_function(f"() => !{busy} && !!document.querySelector('#{sec} {sel}')", timeout=30000)
    pg.wait_for_timeout(800)  # the first slice settled, the view's tap lock over
    tag = pg.query_selector(f"#{sec} {sel}")
    tag.scroll_into_view_if_needed()
    done = f"({snap}).stop >= 2 && !{busy}"
    pg.evaluate(REC % done)  # starts the recorder (its promise is read after the tap)
    tag.click()
    frames = pg.evaluate("window.__rec")
    stop = pg.evaluate(f"({snap}).stop")
    ctx.close()
    deltas = [frames[i + 1] - frames[i] for i in range(len(frames) - 1)]
    return deltas, (frames[-1] - frames[0]) if frames else 0, stop, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--rate", type=int, default=4)
    ap.add_argument("--cores", type=int, default=0)
    a = ap.parse_args()
    srv, port = serve()
    base = f"http://127.0.0.1:{port}"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        for game, sec in GAMES:
            meds = []
            for r in range(a.runs):
                deltas, span, stop, errs = measure(b, base, game, sec, a.rate, a.cores)
                med = statistics.median(deltas) if deltas else 9999.0
                meds.append(med)
                print(f"  {game} run {r + 1}: frames {len(deltas) + 1}, walk {span:.0f} ms, median {med:.1f} ms, p95 {pct(deltas, .95):.1f} ms, worst {max(deltas):.1f} ms" if deltas else f"  {game} run {r + 1}: no frames", flush=True)
                check(f"{game} run {r + 1}: the walk reached stop 2 without page errors", stop >= 2 and not errs, (stop, errs[:2]))
            check(f"{game}: median frame {max(meds):.1f} ms (worst run of {a.runs}) < {LIMIT_MS:.0f} ms at {a.rate}x CPU throttle, 360x740", max(meds) < LIMIT_MS, meds)
        b.close()
    srv.shutdown()
    bad = results.count(False)
    print(f"perf_sketch: {len(results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
