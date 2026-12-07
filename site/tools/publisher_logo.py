"""Render img/publisher-logo.png (300x60, transparent) from img/logo.svg: the stand-in for JSON-LD publisher.logo until Mir gives the
Daily Star's own hosted logo URL (game.config.json site.publisherLogoUrl). Run from anywhere: python site/tools/publisher_logo.py"""
import pathlib
from playwright.sync_api import sync_playwright
site = pathlib.Path(__file__).resolve().parent.parent
svg = (site / "img" / "logo.svg").read_text(encoding="utf8")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 300, "height": 60}, device_scale_factor=1)
    pg.set_content('<body style="margin:0;background:transparent"><div style="width:300px;height:60px">' + svg.replace("<svg ", '<svg width="300" height="60" ', 1) + "</div>")
    pg.screenshot(path=str(site / "img" / "publisher-logo.png"), omit_background=True)
    b.close()
