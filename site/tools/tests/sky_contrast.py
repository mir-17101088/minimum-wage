#!/usr/bin/env python3
"""sky_contrast.py: the sky carry-over washes after each game must not hurt reading contrast (Task 9b-2).

  python site/tools/tests/sky_contrast.py

For #after-game1 (all of it) and the top 50vh of #chart-4-block, at 360x740 and 1440x900 (reduced motion): every text node's colour is measured against the darkest
ACTUAL pixel behind its line boxes (text hidden, full-page screenshot). Needs >= 4.5:1 for text under 24px and >= 3:1 for large text (>= 24px, or >= 18.66px bold).
"""
import http.server
import io
import pathlib
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from hero_contrast import ratio, serve  # noqa: E402

JS = """(arg) => {
  const sec = document.querySelector(arg.sel); const sr = sec.getBoundingClientRect();
  const lim = arg.limit === 'all' ? sr.bottom + scrollY : sr.top + scrollY + innerHeight * 0.5;
  const out = []; const w = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) {
    if (!n.nodeValue.trim()) continue; const el = n.parentElement; const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || (el.closest && el.closest('svg, [hidden]'))) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const rects = Array.from(r.getClientRects()).filter(q => q.width > 0 && q.height > 0 && q.top + scrollY < lim).map(q => [q.left, q.top + scrollY, q.right, q.bottom + scrollY]);
    if (!rects.length) continue;
    const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight, 10) || 400;
    out.push({ t: n.nodeValue.trim().slice(0, 40), color: cs.color, large: fs >= 24 || (fs >= 18.66 && fw >= 700), rects });
  }
  return out;
}"""


def main():
    from PIL import Image
    srv, port = serve()
    ok_all = True
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        for vw, vh, touch in ((360, 740, True), (1440, 900, False)):
            ctx = b.new_context(viewport={"width": vw, "height": vh}, has_touch=touch, is_mobile=touch, reduced_motion="reduce", device_scale_factor=1)
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_timeout(1500)
            items = []
            for sel, lim in (("#after-game1", "all"), ("#chart-4-block", "half")):
                for it in pg.evaluate(JS, {"sel": sel, "limit": lim}):
                    it["sel"] = sel
                    items.append(it)
            pg.add_style_tag(content="main *{color:transparent !important;-webkit-text-fill-color:transparent !important;text-shadow:none !important}")
            pg.wait_for_timeout(300)
            im = Image.open(io.BytesIO(pg.screenshot(full_page=True))).convert("RGB")
            worst = {}
            for it in items:
                col = tuple(int(x) for x in re.findall(r"\d+", it["color"])[:3])
                px = []
                for (l, t, r_, bt) in it["rects"]:
                    px += list(im.crop((max(0, int(l)), max(0, int(t)), min(im.width, int(r_) + 1), min(im.height, int(bt) + 1))).getdata())
                if not px:
                    continue
                rr = min(ratio(col, c) for c in set(px))
                need = 3.0 if it["large"] else 4.5
                key = it["sel"]
                if key not in worst or rr - need < worst[key][0] - worst[key][1]:
                    worst[key] = (rr, need, it["t"])
                if rr < need:
                    ok_all = False
                    print("FAIL %dx%d %s %r colour=%s ratio=%.2f need %.1f" % (vw, vh, it["sel"], it["t"], col, rr, need))
            for k, (rr, need, t) in worst.items():
                print("%dx%d %s: tightest text %r %.2f:1 (needs %.1f)" % (vw, vh, k, t, rr, need))
            ctx.close()
        b.close()
    srv.shutdown()
    print("PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
