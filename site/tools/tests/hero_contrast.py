#!/usr/bin/env python3
"""hero_contrast.py: contrast of the hero headline and dek measured against the ACTUAL pixels behind them (Task 9b-2).

  python site/tools/tests/hero_contrast.py

Serves site/ on a free port, loads the page at 320x568, 360x740, 768x1024 and 1440x900 (reduced motion, so the art is still), hides the text (colour: transparent),
screenshots the hero, and for each line box of the h1 and the dek takes every pixel behind it: worst-case WCAG contrast of the text colour against the darkest pixel
(and the 1st-percentile pixel). Needs >= 4.5:1 on the worst pixel for the headline AND the dek (large type needs 3:1, but the gate is 4.5 for both).
"""
import http.server
import io
import pathlib
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[2]
VIEWPORTS = [(320, 568, True), (360, 740, True), (768, 1024, True), (1440, 900, False)]


def lum(rgb):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(SITE), **k)

        def log_message(self, *a):
            pass
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    from PIL import Image
    srv, port = serve()
    ok_all = True
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        for vw, vh, touch in VIEWPORTS:
            ctx = b.new_context(viewport={"width": vw, "height": vh}, has_touch=touch, is_mobile=touch, reduced_motion="reduce", device_scale_factor=1)
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(800)
            info = pg.evaluate("""() => {
              const out = {};
              for (const [k, sel] of [['h1', '.hero__title'], ['dek', '.hero__dek']]) {
                const el = document.querySelector(sel); const cs = getComputedStyle(el);
                const r = document.createRange(); r.selectNodeContents(el);
                out[k] = { color: cs.color, rects: Array.from(r.getClientRects()).map(q => [q.left, q.top, q.right, q.bottom]) };
              }
              out.hero = document.querySelector('.hero--art').getBoundingClientRect().height;
              return out;
            }""")
            pg.add_style_tag(content=".hero__title,.hero__dek{color:transparent !important}")
            pg.wait_for_timeout(200)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            for k in ("h1", "dek"):
                col = tuple(int(x) for x in re.findall(r"\d+", info[k]["color"])[:3])
                px = []
                for (l, t, r_, bt) in info[k]["rects"]:
                    box = im.crop((max(0, int(l)), max(0, int(t)), min(vw, int(r_) + 1), min(vh, int(bt) + 1)))
                    px += list(box.getdata())
                vals = sorted(ratio(col, c) for c in set(px))
                worst = vals[0]
                # 1st percentile over all pixels (not unique colours)
                allr = sorted(ratio(col, c) for c in px)
                p1 = allr[max(0, len(allr) // 100)]
                good = worst >= 4.5
                ok_all = ok_all and good
                print("%s %dx%d %s colour=%s worst=%.2f p1=%.2f px=%d hero_h=%d" % ("PASS" if good else "FAIL", vw, vh, k, col, worst, p1, len(px), info["hero"]))
            ctx.close()
        b.close()
    srv.shutdown()
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
