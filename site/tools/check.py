#!/usr/bin/env python3
"""check.py: the numeral and house-rule gate for the built page (stdlib only).

  python site/tools/check.py              dev gate: exit 1 on any untraced numeral or rule break
  python site/tools/check.py --publish    also exit 1 while a slot, a dev stand-in URL/date or an empty site field remains

Numeral rule (ARCHITECTURE 8): every numeral in the page text sits in a [data-num] element, a generated block element that carries
data-ids (gen.py traced each numeral to those ids and fails the build otherwise), or the #close-snapshot allowlist. Years and dates
are not numerals to trace. Also checked: no game-only id in prose, charts, the lead-in or the close outside #close-snapshot; no
chart-only or CPD id inside a game or #close-snapshot; every data-ids id still resolves to an approved id; no taka sign; one gold;
the kit files are unedited; editorial slots are listed (and block --publish).
"""
import argparse
import colorsys
import html.parser
import pathlib
import re
import sys

import common as C

KIT = pathlib.Path(r"C:\Users\Asus\Desktop\Daily Star Story System\kit")
KIT_FILES = ["js/story.js", "css/tokens.css", "css/base.css", "css/components.css", "css/charts.css", "vendor/d3.min.js"]
# fonts/*.woff2 are subset by the kit's fonts.py (Slice 8); the unedited kit originals are kept in source/fonts-full and compared instead
KIT_FONTS = ["newsreader.woff2", "newsreader-italic.woff2", "plex-sans.woff2", "plex-mono-400.woff2", "plex-mono-500.woff2"]
SKIP_TAGS = {"script", "style", "svg", "noscript"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
PUBLIC_SELECTORS = ("prose", "hero", "beat", "chart-cards")       # class names whose subtrees count as "prose"


class Walker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.region, self.findings = [], None, []
        self.texts = []          # (line, text, ctx dict)
        self.slots, self.idsets = [], []     # (line, name), (line, ids list, ctx)
        self.attr_texts = []

    def ctx(self):
        c = {"region": self.region, "data_ids": None, "data_num": False, "snapshot": False, "game": None, "public": False, "chart": False,
             "method": False, "skip": False, "summary": False}
        for tag, a in self.stack:
            if "data-ids" in a and c["data_ids"] is None:
                c["data_ids"] = a["data-ids"]
            if "data-num" in a:
                c["data_num"] = True
            if a.get("id") == "close-snapshot":
                c["snapshot"] = True
            if a.get("id") in ("game1", "game2"):
                c["game"] = a["id"]
            cls = (a.get("class") or "").split()
            if any(x in PUBLIC_SELECTORS for x in cls) or a.get("id") in ("factory", "close", "prices") or tag == "header":
                c["public"] = True
            if (a.get("id") or "").startswith("chart-") or "data-chart" in a:
                c["chart"] = True
            if "method" in cls:
                c["method"] = True
            if "game__summary" in cls:
                c["summary"] = True
            if tag in SKIP_TAGS:
                c["skip"] = True
        return c

    def handle_comment(self, data):
        m = re.match(r"\s*gen:(begin|end) (\S+)", data)
        if m:
            self.region = m.group(2) if m.group(1) == "begin" else None

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        if tag in VOID:
            return
        self.stack.append((tag, a))
        if "data-slot" in a:
            self.slots.append((self.getpos()[0], a["data-slot"]))
        if "data-ids" in a:
            self.idsets.append((self.getpos()[0], a["data-ids"].split(), self.ctx()))
        for k in ("aria-label", "alt"):
            if a.get(k):
                self.attr_texts.append((self.getpos()[0], a[k], self.ctx()))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if data.strip():
            self.texts.append((self.getpos()[0], data, self.ctx()))


def hue_gold(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return 35 <= hh * 360 <= 52 and ss > 0.55 and 0.25 < ll < 0.75


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", default=str(C.SITE))
    ap.add_argument("--json", default=str(C.DEFAULT_JSON))
    ap.add_argument("--copy", default=str(C.DEFAULT_COPY))
    ap.add_argument("--config", default=str(C.DEFAULT_CONFIG))
    ap.add_argument("--publish", action="store_true")
    a = ap.parse_args()
    site = pathlib.Path(a.site)
    try:
        vn, copy, cfg = C.load(a.json), C.load_copy(a.copy), C.load(a.config)
    except C.GenError as e:
        C.die(e)
    by = C.num_index(vn)
    errors, warns = [], []
    page = (site / "index.html").read_text(encoding="utf8")
    w = Walker()
    w.feed(page)

    # ---- numerals ----------------------------------------------------------------------------------------------------
    checked = untraced = 0
    for ln, text, c in w.texts + w.attr_texts:
        if c["skip"]:
            continue
        rest = C.strip_for_trace(text, cfg)
        if not re.search(r"\d", rest):
            continue
        checked += 1
        ok = c["data_num"] or c["snapshot"] or (c["region"] is not None and c["data_ids"] is not None) or c["region"] == "meta"
        if not ok:
            untraced += 1
            where = f"in gen block '{c['region']}' without data-ids" if c["region"] else "outside every gen block"
            errors.append(f"index.html:{ln}: untraced numeral ({where}): {re.sub(chr(10), ' ', text.strip())[:90]!r}")

    # ---- ids: resolve, scope --------------------------------------------------------------------------------------------
    chart_keys = [k for k in copy if k.startswith(("c12.", "c3.", "c4."))]
    game_keys = [k for k in copy if re.match(r"^(g1|g2|ui|bal|rc|end|ww|r|cf|cw|cb)\.", k)]
    ids_of = lambda keys: {i for k in keys for i in copy.get("_ids", {}).get(k, []) if not i.startswith(("var:", "oracle:"))}
    chart_only = ids_of(chart_keys) - ids_of(game_keys) - ids_of([k for k in copy if k.startswith(("story.", "hero.", "factory.", "close."))])
    cpd = {i for i, n in by.items() if n.get("label") == "CPD"}
    for ln, ids, c in w.idsets:
        for i in ids:
            if not C.resolve_id(by, vn, i):
                errors.append(f"index.html:{ln}: data-ids id {i} does not resolve to an approved id")
            go = C.is_game_only(cfg, i)
            if go and c["public"] and not c["snapshot"] and not c["method"] and not c["game"]:
                errors.append(f"index.html:{ln}: game-only id {i} in prose, the hero, the lead-in or the close (outside #close-snapshot)")
            if go and c["chart"]:
                errors.append(f"index.html:{ln}: game-only id {i} inside a chart mount")
            if (i in chart_only or (i in cpd and c["snapshot"])) and (c["game"] or c["snapshot"]):
                errors.append(f"index.html:{ln}: chart-only or CPD id {i} inside a game or #close-snapshot")
    for ln, text, c in w.texts:
        if c["chart"] and re.search(r"\b(profit|loss|break-even)\b", text, re.I):
            errors.append(f"index.html:{ln}: profit/loss wording inside a chart")

    # ---- typography and house rules --------------------------------------------------------------------------------------
    own = [site / "index.html", site / "css" / "story.css", site / "css" / "gold.gen.css", site / "js" / "data.js", site / "js" / "view" / "copy.js",
           site / "source" / "story.md"] + sorted((site / "js" / "view").glob("*.js"))
    for f in dict.fromkeys(own):
        if f.exists() and "\u09f3" in f.read_text(encoding="utf8"):
            errors.append(f"{f.relative_to(site)}: contains the taka sign; write 'Tk'")
    gold = {cfg["GOLD"]["base"].lower(), cfg["GOLD"]["ink"].lower()}
    gold_files = [site / "css" / "story.css", site / "css" / "hero.css", site / "index.html"] + [p for p in (site / "js").rglob("*.js")
                                                                      if p.name not in ("story.js", "charts.js", "data.js") and "vendor" not in p.parts and "app" not in p.parts and "dist" not in p.parts]  # js/dist is the bundler output of the sources scanned here
    for f in gold_files:
        if not f.exists():
            continue
        for m in re.finditer(r"#[0-9a-fA-F]{6}\b", f.read_text(encoding="utf8")):
            if m.group().lower() not in gold and hue_gold(m.group()):
                errors.append(f"{f.relative_to(site)}: a second gold {m.group()} (the one gold is {cfg['GOLD']['base']} in tools/game.config.json)")
    gcss = (site / "css" / "gold.gen.css").read_text(encoding="utf8") if (site / "css" / "gold.gen.css").exists() else ""
    if cfg["GOLD"]["base"].lower() not in gcss.lower():
        errors.append("css/gold.gen.css does not carry GOLD.base: run gen.py")
    for pal in site.rglob("palette.js"):
        t = pal.read_text(encoding="utf8")
        if "GOLD_BASE" not in t and any(hue_gold(h) for h in re.findall(r"#[0-9a-fA-F]{6}\b", t)):
            errors.append(f"{pal.relative_to(site)}: palette.js carries a literal gold; it must read D.tokens.GOLD_BASE")

    # ---- kit unedited -----------------------------------------------------------------------------------------------------
    if KIT.exists():
        for rel in KIT_FILES:
            k, s = KIT / rel, site / rel
            if s.exists() and k.exists() and k.read_bytes() != s.read_bytes():
                errors.append(f"{rel} differs from the kit copy (kit files stay unedited)")
        for fn in KIT_FONTS:
            k, s = KIT / "fonts" / fn, site / "source" / "fonts-full" / fn
            if k.exists() and (not s.exists() or k.read_bytes() != s.read_bytes()):
                errors.append(f"source/fonts-full/{fn} is missing or differs from the kit font")
    else:
        warns.append(f"kit folder not found, kit-unedited check skipped: {KIT}")

    # ---- slots and publish blockers ---------------------------------------------------------------------------------------
    blockers = [f"slot [{n}] at index.html:{ln}" for ln, n in w.slots]
    site_cfg = cfg["site"]
    for k in ("url", "datePublished", "publisherLogoUrl"):
        if not site_cfg.get(k):
            blockers.append(f"game.config.json site.{k} is empty (the page carries a dev stand-in)")
    if "example.invalid" in page:
        blockers.append("index.html still carries the example.invalid dev URL")
    for m in re.finditer(r"\{\{[^}]*\}\}", page):
        blockers.append(f"unresolved placeholder {m.group()} at index.html:{page.count(chr(10), 0, m.start()) + 1}")

    print(f"check.py: {checked} text runs with numerals checked, {untraced} untraced; {len(w.idsets)} data-ids blocks; "
          f"{len(w.slots)} editorial slot(s); {len(errors)} error(s)")
    for e in errors:
        print("  ERR  " + e)
    for x in warns:
        print("  WARN " + x)
    if blockers:
        print(f"publish blockers ({len(blockers)}):")
        for b in blockers:
            print("  - " + b)
    if errors or (a.publish and blockers):
        print("check.py FAIL" + (" (publish)" if not errors else ""))
        sys.exit(1)
    print("check.py PASS")


if __name__ == "__main__":
    main()
