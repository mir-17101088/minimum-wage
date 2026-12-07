#!/usr/bin/env python3
"""check_charts_imports.py: static import check for the chart view (Slice 2).

  python site/tools/tests/check_charts_imports.py

js/view/charts.js and js/view/steps.js must (1) import only each other and js/data.charts.js (D = {charts} alone), (2) touch D only as D.charts, (3) never name the
game data (D.g1, D.g2, G1_DATA, G2_DATA, COPY, core/, stage/), (4) never call TDS.steps or GSAP. The import graph is walked from charts.js.
Slice 4's bundle.mjs metafile check repeats (1)-(3) on the built chunks.
"""
import pathlib
import re
import sys

VIEW = pathlib.Path(__file__).resolve().parents[2] / "js" / "view"
ALLOWED = {"./steps.js", "../data.charts.js"}
errs = []


def strip(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"(^|[^:])//[^\n]*", r"\1", src)


seen = set()


def walk(path):
    if path in seen:
        return
    seen.add(path)
    raw = path.read_text(encoding="utf8")
    src = strip(raw)
    for m in re.finditer(r"""(?:import|export)\s[^;]*?from\s*['"]([^'"]+)['"]|import\s*\(\s*['"]([^'"]+)['"]\s*\)|import\s*['"]([^'"]+)['"]""", src):
        spec = next(g for g in m.groups() if g)
        if spec not in ALLOWED:
            errs.append(f"{path.name}: imports {spec!r}; only {sorted(ALLOWED)} are allowed")
        elif spec.endswith("steps.js"):
            walk(VIEW / "steps.js")
    for bad in (r"\bg1\b", r"\bg2\b", r"G1_DATA", r"G2_DATA", r"\bCOPY\b", r"\bcore/", r"\bstage/", r"TDS\.steps", r"\bgsap\b", r"ScrollTrigger"):
        for m in re.finditer(bad, src, re.I if bad in (r"\bgsap\b",) else 0):
            errs.append(f"{path.name}: mentions {m.group()!r}")
    if path.name == "charts.js":
        for m in re.finditer(r"\bD\b(?!\s*[,}])(\.\w+)?", src):
            if m.group(1) != ".charts" and "import" not in src[max(0, m.start() - 12):m.start()]:
                errs.append(f"charts.js: D used as {m.group()!r}; only D.charts is allowed")
        if not re.search(r"import\s*\{\s*D\s*\}\s*from\s*'\.\./data\.charts\.js'", src):
            errs.append("charts.js: expected  import { D } from '../data.charts.js'")
    if path.name == "steps.js" and re.search(r"\bimport\b", src):
        errs.append("steps.js: should import nothing")
    if path.name == "steps.js" and len(re.findall(r"new IntersectionObserver", src)) != 1:
        errs.append("steps.js: must create exactly one IntersectionObserver")


walk(VIEW / "charts.js")
print(("FAIL\n  " + "\n  ".join(errs)) if errs else f"check_charts_imports OK: {sorted(p.name for p in seen)} reach only D.charts; one IntersectionObserver; no TDS.steps or GSAP")
sys.exit(1 if errs else 0)
