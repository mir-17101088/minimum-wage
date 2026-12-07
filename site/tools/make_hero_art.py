#!/usr/bin/env python3
"""make_hero_art.py: builds site/tools/hero_art.html, the article hero's background ("Banknote thread", hero v2 concept B, picked by Mir, 7 Dec 2026).

  python site/tools/make_hero_art.py

A taka-note guilloche engraving drawn as woven threads on night indigo: a rosette of counter-rotating rope rings (each ring is one wave curve plus
rotated <use> copies; rotating a wave ring by a fraction of its lobe angle is a phase shift, so the copies braid), a gold engraved medallion, a
microprint ring ("TK 17,000 · GARMENT WORKERS' MINIMUM WAGE"), and two braided "security thread" ribbons (phase shift == horizontal shift, so the
copies are <use x=...>). One gold (#d9a21b), bone lines, no people, no figures from the games.

Performance (Chrome 87, old Android): every moving part is its own <svg>/<div> ELEMENT and only its transform or opacity animates, so Chrome runs
the motion on the compositor (rotation does not re-rasterise). No per-path animation, no filters. hero.css gates all motion (JS on, no Save-Data,
no reduced motion); without it the markup below is the static frame. gen.py's region_hero reads the output. Lab source: lab/hero-v2/src/gen_b.py.
"""
import math
import pathlib

SITE = pathlib.Path(__file__).resolve().parents[1]
OUT = SITE / "tools" / "hero_art.html"
GOLD = "#d9a21b"
BONE = "#e9dfc8"


def f(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def closed_cr(pts):
    """closed Catmull-Rom through pts -> cubic bezier path"""
    n = len(pts)
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + "Z"


def ring(R, A, n, per_lobe=6, kind="sin"):
    N = n * per_lobe
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N
        r = R + A * (math.sin(n * t) if kind == "sin" else math.cos(n * t))
        pts.append((r * math.cos(t), r * math.sin(t)))
    return closed_cr(pts)


def rope(pid, R, A, n, m):
    step = 360 / n / m
    return f'<path id="{pid}" d="{ring(R, A, n)}"/>' + "".join(f'<use href="#{pid}" transform="rotate({step * k:.2f})"/>' for k in range(1, m))


def layer(cls, inner, stroke, op, sw):
    return (f'<svg class="hero__ly hero__ly--{cls}" viewBox="-500 -500 1000 1000" focusable="false">'
            f'<g fill="none" stroke="{stroke}" stroke-opacity="{op}" stroke-width="{sw}">{inner}</g></svg>')


def wave_path(P, A, W):
    d, x, h = f"M{-P} 0", -P, P / 2
    while x < W:   # one period = a half-sine bump up and one down (cubic control y = 4/3 of the peak)
        d += f"c{f(h * .3183)} {f(-A * 1.333)} {f(h * .6817)} {f(-A * 1.333)} {f(h)} 0c{f(h * .3183)} {f(A * 1.333)} {f(h * .6817)} {f(A * 1.333)} {f(h)} 0"
        x += P
    return d


def ribbon(cls, pid, P, A, m, stroke, op, sw, H, W=2600):
    uses = "".join(f'<use href="#{pid}" x="{f(P * k / m)}"/>' for k in range(1, m))
    return (f'<div class="hero__rb hero__rb--{cls}"><svg width="{W}" height="{H}" viewBox="0 {-H / 2:g} {W} {H}" focusable="false">'
            f'<g fill="none" stroke="{stroke}" stroke-opacity="{op}" stroke-width="{sw}"><path id="{pid}" d="{wave_path(P, A, W)}"/>{uses}</g></svg></div>')


def build():
    l1 = layer("1", rope("h-ra", 440, 22, 30, 10), BONE, .16, 1)
    l2 = layer("2", rope("h-rb", 345, 38, 20, 12), GOLD, .62, 1.1)
    l3 = layer("3", rope("h-rc", 250, 26, 14, 11) + rope("h-rd", 150, 34, 9, 12), BONE, .22, 1)
    shell = f'<path id="h-sh" d="{ring(112, 14, 12, 6, "cos")}"/>' + "".join(
        f'<use href="#h-sh" transform="rotate({k * 3.2:.1f}) scale({1 - k * 0.052:.3f})"/>' for k in range(1, 14))
    micro = "TK 17,000 · GARMENT WORKERS’ MINIMUM WAGE · " * 4
    l4 = ('<svg class="hero__ly hero__ly--4" viewBox="-500 -500 1000 1000" focusable="false">'
          '<defs><path id="h-mt" d="M-298 0a298 298 0 1 1 596 0a298 298 0 1 1 -596 0"/></defs>'
          f'<g fill="none" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.1">{shell}</g>'
          f'<g fill="none" stroke="{BONE}" stroke-opacity=".25"><circle r="296"/><circle r="308"/><circle r="200" stroke-opacity=".7" stroke-dasharray="2 5"/></g>'
          f'<text class="hero__mt" fill="{BONE}" fill-opacity=".42"><textPath href="#h-mt" textLength="1860">{micro}</textPath></text></svg>')
    rb1 = ribbon("1", "h-w1", 260, 46, 16, BONE, .2, 1, 120)
    rb2 = ribbon("2", "h-w2", 340, 30, 7, GOLD, .55, 1.2, 90)
    return ('<div class="hero__scene" aria-hidden="true"><div class="hero__glow"></div>'
            f'<div class="hero__ros">{l1}{l2}{l3}{l4}</div><div class="hero__rbs">{rb1}{rb2}</div></div>')


if __name__ == "__main__":
    html = build()
    OUT.write_text(html + "\n", encoding="utf8")
    print("hero_art.html", len(html.encode()), "bytes")
