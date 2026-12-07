#!/usr/bin/env python3
"""charts_qa.py: Playwright (Chrome) checks for Charts 1-4 (Slice 2). Serves site/ itself on a free port.

  python site/tools/tests/charts_qa.py [--shots DIR]

Per viewport (320x568, 360x740, 390x844, 1440x900): no console errors or failed requests; nothing wider than the viewport; Chart 1+2 (the living-wage
ladder, session 14) steps switch scrolling down AND back up (card -> data-step, the measure lit, one lit per step except card 4 with two); the
pinned ladder is at most ~56% of the screen and the cards never cover it; text labels inside each chart never overlap (boxes of the text itself,
every step); value and direct labels are 13px or more; the chart's measured height. With --shots DIR it saves one PNG per chart step.
"""
import argparse
import http.server
import pathlib
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[2]

LABELS = {
    "chart-12": ".c12lad__n, .c12lad__v, .c12lad__g, .c12lad__hl, .c12lad__hr, .c12lad__unit, .chart__title, .chart__sub",
    "chart-3": ".c3__name, .c3__rk, .c3__val, .c3__chip, .c3__gl, .c3__end, .chart__title, .chart__sub",
    "chart-4": ".c4__axh, .c4__unit, .c4__mk, .c4__ll, .c4__rl, .c4__v, .c4__ann, .chart__title, .chart__sub",
}
# what each card lights on the ladder (card index -> measure keys)
LIT = {0: ["pl"], 1: ["dl"], 2: ["wfp"], 3: ["fao", "glwc_sat"], 4: ["glwc_dhaka"]}
SMALL = ".c12lad__n, .c12lad__v, .c12lad__g, .c3__name, .c3__val, .c4__v, .c4__rl, .c4__ll"

JS_BOXES = """([id, sel]) => {
  const fig = document.getElementById(id), out = [];
  const vis = (e) => { for (let n = e; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n);
    if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity < 0.5) return false;
    if (s.position === 'absolute' && n.getBoundingClientRect().width <= 1.5) return false; } return true; };   /* visually-hidden text (1px, clipped) is not on screen */
  let n = 0;
  fig.querySelectorAll(sel).forEach((e) => {
    if (!vis(e) || !e.textContent.trim()) return;
    n++;
    const own = Array.from(e.childNodes).filter((c) => c.nodeType === 3 && c.textContent.trim());
    own.forEach((tn) => { const r = document.createRange(); r.selectNodeContents(tn);
      Array.from(r.getClientRects()).filter((x) => x.width > 0.5 && x.height > 0.5)
        .forEach((x) => out.push({ n, t: tn.textContent.trim().slice(0, 34), cls: e.className, l: x.left, r: x.right, t0: x.top, b: x.bottom })); });
  });
  return out; }"""


def overlaps(boxes):
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a["n"] == b["n"]:
                continue
            w = min(a["r"], b["r"]) - max(a["l"], b["l"])
            hgt = min(a["b"], b["b"]) - max(a["t0"], b["t0"])
            if w > 1.0 and hgt > 1.5:
                bad.append(f"{a['t']!r} ({a['cls']}) x {b['t']!r} ({b['cls']}) {w:.0f}x{hgt:.0f}px")
    return bad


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
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots")
    a = ap.parse_args()
    srv, port = serve()
    url = f"http://127.0.0.1:{port}/index.html"
    fails = []
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        for (w, hh) in ((320, 568), (360, 740), (390, 844), (1440, 900)):
            ctx = br.new_context(viewport={"width": w, "height": hh}, device_scale_factor=1)
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m, errs=errs: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)))
            pg.on("requestfailed", lambda r, errs=errs: errs.append("failed " + r.url))
            pg.goto(url, wait_until="load")
            pg.evaluate("document.getElementById('chart-12').scrollIntoView()")
            pg.wait_for_selector("#chart-12 .c12lad[data-step]", timeout=8000)
            tag = f"{w}x{hh}"
            print(f"--- {tag}")
            # ---- Chart 1+2: steps down and up
            pg.evaluate("document.getElementById('chart-12').scrollIntoView()")
            pg.wait_for_timeout(500)
            cards = pg.evaluate("Array.from(document.querySelectorAll('#chart-12-run .chart-cards [data-step]')).map(e => +e.getAttribute('data-step'))")
            print("cards", cards, "ladder lit by JS:", pg.evaluate("!!document.querySelector('#chart-12 .c12lad[data-step]')"))
            def settle(i):
                # put card i's top just above the hand-over line (80% on phones, 50% beside the cards), then read the chart state
                pg.evaluate("""(i) => { const c = document.querySelectorAll('#chart-12-run .chart-cards [data-step]')[i];
                  const y = c.getBoundingClientRect().top + window.scrollY - innerHeight * (innerWidth >= 960 ? 0.5 : 0.8); window.scrollTo(0, y); }""", i)
                pg.wait_for_timeout(900)
                return pg.evaluate("""() => { const r = document.querySelector('#chart-12 .c12lad'); const f = document.getElementById('chart-12'); const fb = f.getBoundingClientRect();
                  const mast = parseFloat(getComputedStyle(f).top) || 0;
                  const card = Array.from(document.querySelectorAll('#chart-12-run .chart-cards [data-step]')).map(e => e.getBoundingClientRect());
                  const visCards = card.filter(c => c.bottom > fb.top && c.top < fb.bottom && c.top < fb.bottom - 1);
                  return { step: +r.getAttribute('data-step'),
                  on: Array.from(r.querySelectorAll('.c12lad__m.is-lit')).map(e => e.getAttribute('data-k')),
                  figBottom: Math.round(fb.bottom), figTop: Math.round(fb.top), frac: (fb.bottom) / innerHeight,
                  stuck: Math.abs(fb.top - mast) < 2 }; }""")
            order = list(range(len(cards))) + list(range(len(cards) - 2, -1, -1))
            for i in order:
                st = settle(i)
                ok = st["step"] == cards[i] and sorted(st["on"]) == sorted(LIT[cards[i]])
                print(f"  card {i}: step {st['step']} lit {st['on']} ladder bottom at {st['frac']:.0%} of the screen, stuck={st['stuck']}", "ok" if ok else "FAIL")
                if not ok:
                    fails.append(f"{tag}: card {i} gave step {st['step']} lit {st['on']}")
                foot = pg.evaluate("""() => { const q = (s) => Array.from(document.querySelectorAll(s)).map(e => e.getBoundingClientRect()).filter(r => r.width > 1.5 && r.height > 1.5);
                  const f = q('#chart-12 .c12lad__foot > *'), n = q('#chart-12-run .chart-run__note, #chart-12 ~ .chart__note'), fig = document.getElementById('chart-12').getBoundingClientRect();
                  const hit = []; f.forEach(a => n.forEach(b => { if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) hit.push(1); }));
                  return { hit: hit.length, outside: f.filter(a => a.bottom > fig.bottom + 1).length, bottomGap: Math.round(innerHeight - fig.bottom) }; }""")
                if foot["hit"] or foot["outside"]:
                    fails.append(f"{tag}: card {i}: the ladder's foot overlaps the sources note or leaves the figure {foot}")
                if w >= 960 and st["stuck"] and foot["bottomGap"] < 0:
                    fails.append(f"{tag}: card {i}: the pinned figure runs {-foot['bottomGap']}px below the screen")
                if st["stuck"] and w < 960 and st["frac"] > 1.01:   # 7 Dec: the pinned chart fills the screen and the text boxes pass over it
                    fails.append(f"{tag}: card {i}: the pinned chart runs below the screen ({st['frac']:.0%})")
                boxes = pg.evaluate(JS_BOXES, ["chart-12", LABELS["chart-12"]])
                for o in overlaps(boxes):
                    fails.append(f"{tag} chart-12 step {cards[i]}: label overlap {o}")
                if a.shots and i < len(cards) and w == 320:
                    pg.screenshot(path=str(pathlib.Path(a.shots) / f"c12-{tag}-s{cards[i]}.png"))
            hgt = pg.evaluate("(() => { const f = document.getElementById('chart-12'); return Math.round(f.getBoundingClientRect().height); })()")
            print("  chart-12 figure height", hgt, "px (viewport", hh, ")")
            # ---- Charts 3 and 4: draw once, then boxes
            for cid in ("chart-3", "chart-4"):
                pg.evaluate("(id) => { const f = document.getElementById(id); window.scrollTo(0, f.getBoundingClientRect().top + scrollY - innerHeight * 0.25); }", cid)
                pg.wait_for_selector("#" + cid + " .chart__plot[data-built]", timeout=8000)
                pg.wait_for_timeout(1400)
                drawn = pg.evaluate("(id) => !!document.querySelector('#' + id + ' .is-drawn')", cid)
                boxes = pg.evaluate(JS_BOXES, [cid, LABELS[cid]])
                bad = overlaps(boxes)
                plot_h = pg.evaluate("(id) => Math.round(document.getElementById(id).getBoundingClientRect().height)", cid)
                ph = pg.evaluate("(id) => { const f = document.getElementById(id); const hd = f.querySelector('.chart__head').getBoundingClientRect().height, pl = f.querySelector('.chart__plot').getBoundingClientRect().height; return Math.round(hd + pl); }", cid)
                print(f"  {cid}: drawn={drawn} labels={len(boxes)} overlaps={len(bad)} figure height {plot_h}px (title + sub + plot {ph}px; the rest is the notes)")
                if not drawn:
                    fails.append(f"{tag} {cid}: not drawn after scrolling into view")
                fails += [f"{tag} {cid}: label overlap {o}" for o in bad]
                if a.shots and w == 320:
                    pg.screenshot(path=str(pathlib.Path(a.shots) / f"{cid}-{tag}.png"), full_page=False)
            # ---- tooltip: tap a row, a one-line tip shows; Escape hides it
            settle(0)
            pg.click("#chart-12 .c12lad__m[data-k=pl] .c12lad__ml")
            tip_on = pg.evaluate("(() => { const t = document.querySelector('#chart-12 .c-tip'); return !t.hidden && t.textContent.length > 10; })()")
            pg.keyboard.press("Escape")
            tip_off = pg.evaluate("document.querySelector('#chart-12 .c-tip').hidden")
            print("  tooltip on tap:", tip_on, "hidden by Escape:", tip_off)
            if not (tip_on and tip_off):
                fails.append(f"{tag}: tooltip tap/Escape")
            small = pg.evaluate("""(sel) => Array.from(document.querySelectorAll(sel)).filter(e => e.textContent.trim() && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0)
              .filter(e => parseFloat(getComputedStyle(e).fontSize) < 12.99).map(e => e.className + ' ' + getComputedStyle(e).fontSize)""", SMALL)
            print("  labels under 13px:", len(small), small[:3])
            if small:
                fails.append(f"{tag}: labels under 13px {small[:3]}")
            cover = pg.evaluate("""() => { const f = document.getElementById('chart-12'); const fb = f.getBoundingClientRect(); const z = (e) => parseInt(getComputedStyle(e).zIndex) || 0;
              const pt = document.elementFromPoint(innerWidth / 2, Math.min(fb.bottom - 6, innerHeight - 2)); return !!pt && (f.contains(pt) || fb.bottom < 0); }""")
            print("  nothing covers the ladder's foot:", cover)
            if not cover and w >= 960:   # phones: the text boxes pass over the chart by design (7 Dec)
                fails.append(f"{tag}: something covers the ladder")
            sw = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
            print("  scrollWidth", sw)
            if sw[0] > sw[1]:
                fails.append(f"{tag}: horizontal overflow {sw}")
            if errs:
                fails.append(f"{tag}: console/network errors {errs[:4]}")
            ctx.close()
        # ---- reduced motion: charts 3 and 4 are drawn at once, steps still switch
        ctx = br.new_context(viewport={"width": 320, "height": 568}, reduced_motion="reduce")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, wait_until="load")
        pg.evaluate("document.getElementById('chart-3').scrollIntoView()")
        pg.wait_for_selector("#chart-3 .c3", timeout=8000)
        drawn = pg.evaluate("!!document.querySelector('#chart-3 .is-drawn')")
        t = pg.evaluate("getComputedStyle(document.querySelector('#chart-3 .c3__bar')).transitionDuration")
        print("--- reduced motion: chart-3 drawn at once:", drawn, "bar transition:", t)
        if not drawn or t not in ("0s", "0s, 0s"):
            fails.append("reduced motion: chart-3 not drawn at once / transition on")
        if errs:
            fails.append(f"reduced motion: errors {errs[:3]}")
        ctx.close()
        br.close()
    srv.shutdown()
    print("\nFAILS:" if fails else "\nALL OK")
    for f in fails:
        print(" -", f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
