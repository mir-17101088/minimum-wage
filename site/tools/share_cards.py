#!/usr/bin/env python3
"""Render the share cards from tools/share.html with Playwright (channel="chrome"): img/share.jpg (1200x630, og:image) and the
JSON-LD crops share-16x9 (1200x675), share-4x3 (1200x900), share-1x1 (1200x1200). Code-rendered: the headline over seventeen gold notes
(Tk 1,000 each) and ten dashed ones, no photo, no AI image. Dev tool: needs `pip install playwright` and Google Chrome.
  python site/tools/share_cards.py
"""
import pathlib
import sys

KIT = pathlib.Path(r"C:\Users\Asus\Desktop\Daily Star Story System\tools\story")
SITE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
from serve import make_server  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

SIZES = {"share.jpg": (1200, 630), "share-16x9.jpg": (1200, 675), "share-4x3.jpg": (1200, 900), "share-1x1.jpg": (1200, 1200)}

srv, base = make_server(SITE, 0, compress=False)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for name, (w, h) in SIZES.items():
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(base + "tools/share.html", wait_until="load")
            pg.evaluate("document.fonts.ready.then(() => 1)")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(SITE / "img" / name), type="jpeg", quality=84)
            pg.close()
        b.close()
finally:
    srv.shutdown()
print("share cards ->", ", ".join(SIZES))
