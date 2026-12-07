#!/usr/bin/env python3
"""make_fixture_slices.py: write SYNTHETIC test slices (simple shapes, not art) that pass the art contract.

  python site/tools/tests/make_fixture_slices.py

Writes site/tools/tests/fixtures/slices/g1/s1..s8.svg and g2/s1..s4.svg for the sketch player harness (sketch_harness.html). Layers sky, far,
street, near, figure and the sun-anchor sit where the contract says (g2/s3 has its sun nested in a transformed group); every other contract id is a small group (the ones that draw themselves in carry
a [data-draw] group of open paths). The sun spot is read from site/js/sketch/sun.js through node so the fixtures never drift from the player.
Then check them:  python site/tools/tests/art_contract.py site/tools/tests/fixtures/slices
"""
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parents[1]
CONTRACT = json.loads((SITE / "tools" / "art_contract.json").read_text(encoding="utf8"))
OUT = HERE / "fixtures" / "slices"
LAYERS = {"sky", "far", "street", "near", "figure", "sun-anchor"}
SKY = {"dawn": ("#f6d9c2", "#f1b98f"), "morning": ("#f3ead0", "#e9d79a"), "noon": ("#eef0e6", "#dfe6d2"),
       "afternoon": ("#f1e4cf", "#e8c99a"), "dusk": ("#e9c9c0", "#b9a3b8"), "night": ("#c9ced9", "#8e96ab")}


def sun_table():
    js = ("import { sunFor } from './site/js/sketch/sun.js';"
          "const o = {}; for (const [g, n] of [['g1', 8], ['g2', 4]]) o[g] = Array.from({ length: n }, (_, i) => sunFor(g, i + 1));"
          "console.log(JSON.stringify(o));")
    r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=SITE.parent, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def state_group(i, sid):
    """A small drawn group for one contract state id; the ones that grow in carry open paths in a [data-draw] group."""
    x, y = 540 + (i % 6) * 60, 330 + (i // 6) * 70
    body = f'<rect x="{x}" y="{y}" width="44" height="44" fill="none" stroke="#3a3a3a" stroke-width="2"/>'
    if sid.startswith(("bag-", "shelf-", "quilt-", "end-", "line-")):
        body += (f'<g data-draw="1" fill="none" stroke="#a5651a" stroke-width="3" stroke-linecap="round">'
                 f'<path d="M{x + 4} {y + 12} L{x + 40} {y + 14}"/><path d="M{x + 4} {y + 24} L{x + 40} {y + 26}"/>'
                 f'<path d="M{x + 4} {y + 36} Q{x + 22} {y + 30} {x + 40} {y + 38}"/></g>')
    return f'<g id="{sid}">{body}</g>'


def slice_svg(game, n, ids, sun, phase):
    top, bot = SKY[phase]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900">']
    out.append(f'<defs><linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>')
    out.append('<g id="sky"><rect x="-200" y="-100" width="1840" height="1000" fill="url(#mist)"/>')
    for k in range(3):
        y = 120 + k * 110
        out.append(f'<g fill="none" stroke="#ffffff" stroke-opacity="0.7" stroke-width="5" stroke-linecap="round">'
                   f'<path d="M{80 + k * 90} {y} Q{400 + k * 40} {y - 30} {720} {y} T{1360 - k * 60} {y}"/></g>')
    if game == "g2" and n == 3:
        # NESTED sun (the player must lift it out of #sky and keep its place): inside a group with a transform and inherited stroke attributes
        out.append(f'<g transform="translate(100 50)" stroke="#3a3a3a" stroke-width="2"><g id="sun-anchor"><circle cx="{sun["x"] - 100}" cy="{sun["y"] - 50}" r="46" fill="#f2c14e"/></g></g></g>')
    else:
        out.append(f'<g id="sun-anchor"><circle cx="{sun["x"]}" cy="{sun["y"]}" r="46" fill="#f2c14e" stroke="#3a3a3a" stroke-width="2"/></g></g>')
    out.append('<g id="far" fill="none" stroke="#7a7f8a" stroke-width="2">'
               f'<path d="M-300 560 L-100 470 L120 540 L330 440 L560 540 L790 460 L1040 550 L1260 450 L1500 540 L1740 480" transform="translate(0,{n * 3})"/></g>')
    out.append('<g id="street"><rect x="-300" y="640" width="2040" height="260" fill="#ece6d8" stroke="#3a3a3a" stroke-width="2"/>'
               f'<rect x="530" y="420" width="380" height="220" fill="#d8cdb6" stroke="#3a3a3a" stroke-width="3"/>'
               f'<path d="M530 420 L720 330 L910 420" fill="none" stroke="#3a3a3a" stroke-width="4"/></g>')
    out.append('<g id="near" fill="none" stroke="#3a3a3a" stroke-width="4">'
               + "".join(f'<path d="M{x} 900 L{x} {700 - (x // 7) % 40}"/>' for x in range(-250, 1700, 240)) + "</g>")
    out.append('<g id="figure" transform="translate(0,0)"><circle cx="720" cy="520" r="22" fill="#fff" stroke="#3a3a3a" stroke-width="3"/>'
               '<path d="M720 542 L720 620 M720 570 L690 600 M720 570 L750 600 M720 620 L700 690 M720 620 L740 690" fill="none" stroke="#3a3a3a" stroke-width="4" stroke-linecap="round"/></g>')
    extra = [i for i in ids if i not in LAYERS]
    out += [state_group(i, sid) for i, sid in enumerate(extra)]
    out.append("</svg>")
    return "\n".join(out)


def main():
    sun = sun_table()
    count = 0
    for game, stops in CONTRACT.items():
        d = OUT / game
        d.mkdir(parents=True, exist_ok=True)
        for key, ids in stops.items():
            n = int(key[1:])
            s = sun[game][n - 1]
            (d / f"{key}.svg").write_text(slice_svg(game, n, ids, s, s["phase"]), encoding="utf8")
            count += 1
    print(f"wrote {count} fixture slices to {OUT}")


if __name__ == "__main__":
    main()
