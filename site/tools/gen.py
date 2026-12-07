#!/usr/bin/env python3
"""gen.py: verified-numbers.json + copy.json + game.config.json -> the generated parts of site/ (stdlib only).

Writes (only after every check passed; nothing is written on failure):
  js/data.js          export const D = {meta, g1, g2, charts, prose, tokens}   (same D.g1/D.g2 shapes as the archive prototype data.js)
  js/view/copy.js     the reader-string registry (same shape as the archive prototype copy.js)
  css/gold.gen.css    the one gold, as --gold / --accent / --accent-ink
  source/story.md     the published reporter text as **P1.** lines (the kit lint's verbatim reference)
  index.html          every <!-- gen:begin NAME --> ... <!-- gen:end NAME --> region

Fails (exit 1, message on stderr) on: an unapproved or missing id; a game-only id in a chart, in prose or on the page outside a game;
a Game 2 never-show word in Game 2 output; a stack past 100%; a numeral no id accounts for; changed reporter wording.
Deterministic: sorted keys, no timestamps, no randomness.

  python site/tools/gen.py                      write everything
  python site/tools/gen.py --check              validate only, write nothing
  python site/tools/gen.py --json F --copy F    use other inputs (the planted-id tests)
"""
import argparse
import json
import re
import sys

import common as C
from common import GenError, fail, esc, esc_attr

COPY_KEEP = re.compile(r"^(g1|g2|ui|bal|rc|end|ww|r|cf|cw|cb|close)\.")
PAGE_PREFIXES = ("story.", "hero.", "factory.", "c12.", "c3.", "c4.", "close.", "method.", "seo.", "ft.")
PUBLIC_SCOPE = ("story.", "hero.", "factory.", "c12.", "c3.", "c4.", "close.", "seo.", "ft.")   # no game-only ids here (method.* may name them)


class Gen:
    def __init__(self, vn, copy, cfg, fx):
        self.vn, self.copy, self.cfg, self.fx = vn, copy, cfg, fx
        self.by = C.num_index(vn)
        self.ids = {k: list(v) for k, v in copy.get("_ids", {}).items()}
        self.problems = []
        self.untraced = []

    # ---- lookups -------------------------------------------------------------------------------------------------
    def N(self, i):
        if i not in self.by or self.by[i].get("_game_item"):
            fail(f"verified-numbers.json has no id {i}")
        return self.by[i]["value"]

    def Nrec(self, i):
        if i not in self.by:
            fail(f"verified-numbers.json has no id {i}")
        return self.by[i]

    def G(self, key):
        r = self.by.get(key)
        if r is None or not r.get("_game_item"):
            fail(f"verified-numbers.json game.items has no key {key}")
        return r["value"]

    def S(self, key):
        if key not in self.copy:
            fail(f"copy.json has no key {key}")
        return self.copy[key]

    # ---- validation ----------------------------------------------------------------------------------------------
    def validate_ids(self):
        st = self.vn.get("meta", {}).get("status")
        if st != "approved":
            self.problems.append(f"verified-numbers.json meta.status is {st!r}, not 'approved'")
        for key, ids in sorted(self.ids.items()):
            if key.startswith("_"):
                continue
            for i in ids:
                if not C.resolve_id(self.by, self.vn, i):
                    rec = self.by.get(i)
                    why = "is missing" if rec is None else f"has status {rec.get('status')!r}"
                    self.problems.append(f"id {i} {why} (used by copy key {key})")
                elif key.startswith(PUBLIC_SCOPE) and C.is_game_only(self.cfg, i):
                    self.problems.append(f"game-only id {i} used in public copy key {key} (charts and prose may not carry game ids)")
        for key in self.copy:
            if key.startswith(PAGE_PREFIXES) and key not in self.ids and not key.startswith("_"):
                if re.search(r"\d", C.strip_for_trace(self.copy[key], self.cfg)):
                    self.problems.append(f"copy key {key} has numerals but no ids in _ids")

    def trace(self, key, text, extra=None, label=None):
        ids = [i for i in self.ids.get(key, []) if not i.startswith(("var:", "oracle:"))]
        extra = set(extra or ()) | set(self.cfg.get("derivedTokens", {}).get(key, []))
        bad = C.untraced_tokens(text, ids, self.by, self.cfg, extra)
        for b in bad:
            self.untraced.append(f"{label or key}: numeral {b!r} is not accounted for by ids {ids}")

    def never2(self, where, text):
        m = re.search(self.cfg["never2"], text, re.I)
        if m:
            self.problems.append(f"Game 2 never-show word {m.group()!r} in {where}")

    # ---- D ---------------------------------------------------------------------------------------------------------
    def build_g1(self):
        R = self.cfg["g1"]
        wage = self.N("wage_g4")
        fk = R["fixedKeys"]
        s = lambda keys: sum(self.G(k) for k in keys)
        fixed = s(fk)
        tenths = round(wage / 100)
        env = [C.half_up(self.G(k) / 100) for k in fk[:4]]
        env.append(C.half_up(fixed / 100) - sum(env))
        stops = {}
        for sid, st in R["stops"].items():
            stops[sid] = {"choice": st["choice"], "options": [
                {"id": o["id"], "cost": s(o["keys"]), "keys": o["keys"], "wentWithout": o["wentWithout"]} for o in st["options"]]}
        e4 = self.by.get("game_e4_left")
        if e4 and e4["value"] != R["e4LeftRange"]:
            self.problems.append(f"game_e4_left is {e4['value']} but game.config.json e4LeftRange is {R['e4LeftRange']}")
        g1 = {
            "wage": wage, "fixed": fixed, "fixedKeys": fk, "notes": R["notes"], "tenths": tenths,
            "foodCut": s(["g:food_l1", "g:food_l1_other"]) - self.G("g:food_l2"),
            "e2MinShort": R["e2MinShort"], "e4LeftRange": R["e4LeftRange"], "stop1Envelopes": env,
            "receiptIds": R["receiptIds"], "defaults": R["defaults"], "sets": R["sets"], "shots": R["shots"], "lights": R["lights"],
            "itemOrder": R["itemOrder"], "itemsFor": R["itemsFor"], "homeKeys": R["homeKeys"], "stopOfKey": R["stopOfKey"], "stops": stops,
        }
        if tenths != R["notes"] * 10:
            self.problems.append(f"wage {wage} is not {R['notes']} notes of Tk 1,000")
        return g1

    def build_g2(self):
        """Game 2 v2 (Mir, 7 Dec 2026): one $3.50 shirt. Price (the buyer) - materials and running costs (held fixed) - wages (Kabir) = what Kabir keeps.
        Every figure is an id or arithmetic on ids (lab/g2-v2/PLAN.md section 4): the wage share is BGMEA's 12% end (the owner_ladder_M2lo rows), the margin
        before the raise is margin_2024 (a factory like Kabir's, an estimate), and $3.60 (fob_tee + bgmea_10c) is illustrative."""
        R = self.cfg["g2"]
        N = self.N
        fob = round(N("fob_tee") * 100)                                        # 350 US cents
        price = {"yes": fob + N("bgmea_10c"), "no": fob, "cut": fob - N("buyer_cut_3c")}
        lad = {w: N("owner_ladder_M2lo_" + str(w)) for w in (12500, 17000, 25166)}
        wages_tk = {"w12500": N("wage_old"), "w17000": N("wage_g4"), "w25166": N("glwc_sat")}
        for key, w in (("w12500", 12500), ("w17000", 17000), ("w25166", 25166)):
            if lad[w]["wage_tk"] != wages_tk[key]:
                self.problems.append(f"owner_ladder_M2lo_{w} wage_tk {lad[w]['wage_tk']} != {wages_tk[key]}")
        wage_c = {"w12500": lad[12500]["labour_c"], "w17000": lad[17000]["labour_c"], "w25166": lad[25166]["labour_c"]}
        share_lo = N("share_bgmea")[0]
        if abs(wage_c["w12500"] - share_lo / 100 * fob) > 1e-6:
            self.problems.append(f"owner_ladder_M2lo_12500 labour_c {wage_c['w12500']} is not share_bgmea low x fob_tee")
        margin = N("margin_2024")
        kept0 = C.r5(margin / 100 * fob)                                       # ~25.69 cents
        other = C.r5(fob - wage_c["w12500"] - kept0)                           # ~282.31 cents: materials and running costs, held fixed
        mat_hi = N("share_materials")[1] / 100 * fob
        if other < mat_hi:
            self.problems.append(f"Game 2 other costs {other} are below materials alone ({mat_hi})")
        workers = round(N("factory300_min") / N("raise_g4"))                   # 300 (factory300_min = 300 x raise_g4)
        rate = self.vn["meta"]["exchange_rate"]["value"]
        g2 = {
            "fobCents": fob, "priceCents": price, "wageCents": wage_c, "wageTk": wages_tk,
            "marginPct": margin, "marginCeoPct": N("margin_ceo"), "keptBefore": kept0, "otherCents": other,
            "raiseCents": C.r5(wage_c["w17000"] - wage_c["w12500"]), "raiseTk": N("raise_g4"),
            "shortLiving": N("glwc_sat") - N("wage_g4"), "workers": workers,
            "lakh": {"w12500": 0, "w17000": C.r5(N("factory300_min") / 100000), "w25166": C.r5(workers * (N("glwc_sat") - N("wage_old")) / 100000)},
            "tkPerUsd": rate,
            "lines": R["lines"], "stopIds": R["stopIds"], "defaults": R["defaults"], "options": R["options"], "stopOfKey": R["stopOfKey"],
        }
        self._g2 = g2
        return g2

    def check_stacks(self, D):
        """No stacked shirt (or any 'stack' / 'shares' object) may sum past 100%."""
        def walk(o, path):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("stackMid", "stack"):
                        tot = sum(x for x in v.values() if isinstance(x, (int, float)))
                        if any(x < 0 for x in v.values()):
                            self.problems.append(f"stack {path}.{k} has a negative layer {v}")
                        if tot > 1.00001:
                            self.problems.append(f"stack {path}.{k} sums to {tot:.4f}, past 100%")
                    walk(v, f"{path}.{k}")
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    walk(v, f"{path}[{i}]")
        walk(D, "D")
        g2 = D["g2"]   # Game 2 v2: the shirt before the raise sums to the price (other + wages + kept), and no price is below its costs at Tk 12,500
        if abs(g2["otherCents"] + g2["wageCents"]["w12500"] + g2["keptBefore"] - g2["fobCents"]) > 0.001:
            self.problems.append("g2 shirt before the raise does not sum to fob_tee")

    def build_charts(self):
        N, S, Nrec = self.N, self.S, self.Nrec
        def row(k, i, label, tip=None, **kw):
            r = {"k": k, "id": i, "value": N(i), "label": S(label)}
            if tip:
                r["tip"] = S(tip)
            r.update(kw)
            return r
        # Chart 1+2 (session 14): one vertical ladder, Tk a month. Everything the JS needs is in D.charts.c12.ladder; the gap of each
        # measure is computed here (measure - wage, or wage - measure when the wage clears it) and rounded to the nearest Tk 50 like the
        # reporter's "about Tk 4,250". The two-wage gap to the decent-life cost is gap_dl_2 (checked against the measures).
        wage, wage2 = N("wage_g4"), N("wage_2earn")
        def near50(x):
            return C.half_up(x / 50) * 50
        spec = [  # k, id, side, step, estimate, name key, tip key, extra ids
            ("wfp", "wfp_family", "l", 2, True, "c12.lad.wfp", "c12.tip.wfp", ["wfp_cov", "wfp_pp"]),
            ("fao", "fao_family", "l", 3, True, "c12.lad.diet", "c12.tip.diet", ["fao_cov"]),
            ("glwc_sat", "glwc_sat", "r", 3, False, "c12.lad.sat", "c12.tip.glwc_sat", ["glwc_sat_cov"]),
            ("pl", "cpd_pl_family", "l", 0, False, "c12.lad.pl", "c12.tip.pl", ["cov_pl_1"]),
            ("glwc_dhaka", "glwc_dhaka", "r", 4, False, "c12.lad.dhaka", "c12.tip.glwc_dhaka", ["glwc_dhaka_cov"]),
            ("dl", "cpd_dl_family", "l", 1, False, "c12.lad.dl", "c12.tip.dl", ["gap_dl_2", "wage_2earn"]),
        ]
        measures = []
        for k, i, side, stp, est, nk, tk_, extra in spec:
            v = N(i)
            if k == "dl":
                if v - wage2 != N("gap_dl_2"):
                    self.problems.append(f"gap_dl_2 {N('gap_dl_2')} is not cpd_dl_family - wage_2earn ({v - wage2})")
                base, raw = wage2, N("gap_dl_2")
            else:
                base, raw = wage, abs(v - wage)
            measures.append({"k": k, "id": i, "value": v, "side": side, "step": stp, "est": est, "name": S(nk), "tip": S(tk_), "ids": extra,
                             "from": base, "dir": "short" if v > base else "spare", "gap": near50(raw), "gapExact": raw})
        c12 = {
            "wage": {"id": "wage_g4", "value": wage, "noteTk": 1000, "notes": round(wage / 1000)},
            "title": S("c12.title"), "alt": S("c12.alt"), "note": S("c12.note"),
            "ladder": {"axisMax": 40000, "ticks": [0, 10000, 20000, 30000, 40000], "wage": {"id": "wage_g4", "value": wage, "label": S("c12.lad.wage")},
                       "wage2": {"id": "wage_2earn", "value": wage2, "label": S("c12.lad.wage2"), "step": 1},
                       "measures": measures, "headL": S("c12.lad.hl"), "headR": S("c12.lad.hr"), "unit": S("c12.lad.unit")},
            "table": {"cols": [S("c12.tbl.col1"), S("c12.tbl.col2"), S("c12.tbl.col3"), S("c12.tbl.col4")]},
        }
        # Chart 3: 27 sectors, highest first with RMG at Tk 17,000 in its place
        sec = []
        for n in range(1, 27):
            sid = f"S{n:03d}"
            rec = Nrec("sector_" + sid)
            v = N("sector_tea_month") if sid == "S026" else rec["value"]
            sec.append({"k": sid, "id": "sector_" + sid, "value": rec["value"], "plot": v, "label": self.copy.get(f"c3.row.{sid}", rec.get("name", "").replace("Minimum wage: ", ""))})
        rmg = {"k": "rmg", "id": "wage_g4", "value": N("wage_g4"), "plot": N("wage_g4"), "label": S("c3.row.rmg"), "chip": S("c3.chip.rmg")}
        ordered = sorted(sec + [rmg], key=lambda r: (-r["plot"], r["k"]))
        c3 = {
            "title": S("c3.title"), "sub": S("c3.sub"), "alt": S("c3.alt"), "source": S("c3.source"), "axisMax": 19000,
            "guide": {"id": "wage_old", "value": N("wage_old"), "label": S("c3.guide")},
            "rank": {"now": {"id": "rmg_rank", "value": N("rmg_rank")}, "old": {"id": "rmg_rank_old", "value": N("rmg_rank_old")}},
            "above": {"id": "sectors_above_old", "value": N("sectors_above_old")}, "clearWfp": {"id": "sectors_clear_wfp", "value": N("sectors_clear_wfp"), "note": S("c3.note.wfp")},
            "rows": [r for r in ordered if r["k"] == "rmg" or r["k"] <= "S009"], "rug": [r for r in ordered if r["k"] != "rmg" and r["k"] > "S009"],
            "rugLabels": {"label": S("c3.rug.label"), "hi": S("c3.rug.hi"), "lo": S("c3.rug.lo")}, "tipTea": S("c3.tip.tea"), "ann": [S("c3.ann1"), S("c3.ann2")],
            "all": ordered,
        }
        lad = lambda i: Nrec(i)["value"]
        c4 = {
            "title": S("c4.title"), "sub": S("c4.sub.short"), "alt": S("c4.alt"), "note": S("c4.note"), "axisMax": 100,
            "axis": {"head": S("c4.axis.head"), "unit": S("c4.axis.unit"), "note": S("c4.axis.note"), "markup": {"id": "glwc_sat_shelf_markup", "value": N("glwc_sat_shelf_markup")}},
            "base": {"id": "wage_g4", "value": N("wage_g4")},
            "lanes": [
                {"k": "glwc", "id": "glwc_sat", "wage": N("glwc_sat"), "label": S("c4.lane1"), "gold": True, "rows": [
                    {"k": "m1", "label": S("c4.row.m1"), "id": "glwc_sat_shelf", "dot": N("glwc_sat_shelf")[0], "val": S("c4.val1.m1")},
                    {"k": "m2", "label": S("c4.row.m2"), "id": "glwc_sat_shelf_m2lo", "span": [N("glwc_sat_shelf_m2lo"), N("glwc_sat_shelf")[1]], "val": S("c4.val1.m2")}],
                 "factory": {"id": "glwc_sat_step_factory", "value": N("glwc_sat_step_factory"), "label": S("c4.tbl.factory")}, "ann": S("c4.ann1")},
                {"k": "demand", "id": "demand_opening", "wage": N("demand_opening"), "label": S("c4.lane2"), "gold": False, "rows": [
                    {"k": "m1", "label": S("c4.row.m1"), "id": "owner_ladder_M1_32000", "dot": lad("owner_ladder_M1_32000")["inc_vs17000_landed_c"], "val": S("c4.val2.m1")},
                    {"k": "m2", "label": S("c4.row.m2"), "id": "owner_ladder_M2lo_32000",
                     "span": [lad("owner_ladder_M2lo_32000")["inc_vs17000_landed_c"], lad("owner_ladder_M2hi_32000")["inc_vs17000_landed_c"]], "val": S("c4.val2.m2")}]},
            ],
            "tbl": [S("c4.tbl.col1"), S("c4.tbl.col2"), S("c4.tbl.col3")], "shelf": {"id": "glwc_sat_shelf", "value": N("glwc_sat_shelf")},
        }
        return {"c12": c12, "c3": c3, "c4": c4}

    def build_D(self):
        g1, g2 = self.build_g1(), self.build_g2()
        charts = self.charts = self.build_charts()
        H = {k: self.copy[k] for k in ("hero.h1", "hero.dek", "hero.byline")}
        prose = {"hero": {"h1": H["hero.h1"], "dek": H["hero.dek"], "byline": H["hero.byline"]},
                 "heads": {h: self.copy["story." + h] for h in ("H1", "H2", "H3")},
                 "ids": {k[len("story."):]: [i for i in v if not i.startswith(("var:", "oracle:"))] for k, v in self.ids.items() if re.match(r"story\.P\d+$", k)}}
        tokens = {"GOLD_BASE": self.cfg["GOLD"]["base"], "GOLD_INK": self.cfg["GOLD"]["ink"]}
        meta = {"source": "data/verified-numbers.json", "status": self.vn["meta"]["status"], "exchangeRate": self.vn["meta"]["exchange_rate"]["value"]}
        D = C.clean({"meta": meta, "g1": g1, "g2": g2, "charts": charts, "prose": prose, "tokens": tokens})
        self.check_stacks(D)
        # no game id inside D.charts or D.prose, no chart-only id inside D.g1/D.g2 (by key walk over the id fields)
        def ids_in(o, out):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "id" and isinstance(v, str):
                        out.add(v)
                    ids_in(v, out)
            elif isinstance(o, list):
                for v in o:
                    ids_in(v, out)
            return out
        for part in ("charts", "prose"):
            for i in ids_in(D[part], set()):
                if C.is_game_only(self.cfg, i):
                    self.problems.append(f"game-only id {i} inside D.{part}")
        # Game 2 never-show scan: every key name and string in D.g2
        def walk_strings(o, path):
            if isinstance(o, dict):
                for k, v in o.items():
                    self.never2(f"D.g2 key {path}.{k}", str(k))
                    walk_strings(v, f"{path}.{k}")
            elif isinstance(o, list):
                for v in o:
                    walk_strings(v, path)
            elif isinstance(o, str):
                self.never2(f"D.g2 value at {path}", o)
        walk_strings(D["g2"], "D.g2")
        return D

    # ---- copy registry ---------------------------------------------------------------------------------------------
    def build_copy_js(self):
        reg = {k: self.copy[k] for k in sorted(self.copy) if not k.startswith("_") and COPY_KEEP.match(k) and k not in ("ui.sound", "ui.haptics")}  # no sound or vibration controls
        for k, v in reg.items():
            if C.GAME2_COPY_RE.match(k):
                self.never2(f"copy key {k}", v)
        # R12-9c: the same C-18 rule as index.html: a straight apostrophe between two word characters becomes U+2019 (reader strings only)
        reg = {k: (re.sub(r"(?<=\w)'(?=\w)", "’", v) if isinstance(v, str) else v) for k, v in reg.items()}
        body = json.dumps(reg, indent=1, ensure_ascii=False)
        return ("// GENERATED by tools/gen.py from copy/copy.json (do not edit). Reader text lives only here.\n"
                f"export const COPY = {body};\n\n"
                "export function fmtTk(n) {\n  return 'Tk ' + Math.round(Math.abs(n)).toLocaleString('en-US');\n}\n\n"
                "/** t(key, vars): copy string with {name} slots; numbers print as Tk amounts, strings as given. */\n"
                "export function t(key, vars) {\n  let out = COPY[key];\n  if (out === undefined) return key;\n  if (vars) {\n"
                "    const ks = Object.keys(vars);\n    for (let i = 0; i < ks.length; i++) {\n      const v = vars[ks[i]];\n"
                "      out = out.split('{' + ks[i] + '}').join(typeof v === 'number' ? fmtTk(v) : String(v));\n    }\n  }\n  return out;\n}\n"), reg

    def build_data_js(self, D):
        body = json.dumps(D, indent=1, ensure_ascii=False, sort_keys=True)
        return ("// GENERATED by tools/gen.py from data/verified-numbers.json and copy/copy.json (do not edit).\n"
                "// Every figure is a verified-numbers.json value or derived from one (sum, ratio, rounding). Chrome 87 safe.\n"
                "function deepFreeze(o) {\n  if (o && typeof o === 'object' && !Object.isFrozen(o)) {\n    Object.freeze(o);\n"
                "    const ks = Object.keys(o);\n    for (let i = 0; i < ks.length; i++) deepFreeze(o[ks[i]]);\n  }\n  return o;\n}\n"
                f"export const D = deepFreeze({body});\n"
                "export const G1_DATA = D.g1;\nexport const G2_DATA = D.g2;\n")

    def build_charts_js(self, D):
        """js/data.charts.js: D.charts alone, so the chart view's import graph never reaches the game data."""
        body = json.dumps({"charts": D["charts"]}, indent=1, ensure_ascii=False, sort_keys=True)
        nl = chr(10)
        head = "// GENERATED by tools/gen.py (do not edit): the chart data only, from the same D as js/data.js."
        fn = nl.join(["function deepFreeze(o) {", "  if (o && typeof o === 'object' && !Object.isFrozen(o)) {", "    Object.freeze(o);",
                      "    const ks = Object.keys(o);", "    for (let i = 0; i < ks.length; i++) deepFreeze(o[ks[i]]);", "  }", "  return o;", "}"])
        return head + nl + fn + nl + "export const D = deepFreeze(" + body + ");" + nl

    def build_gold_css(self):
        g = self.cfg["GOLD"]
        rgb = ",".join(str(int(g["base"][i:i + 2], 16)) for i in (1, 3, 5))
        return (f"/* GENERATED by tools/gen.py from tools/game.config.json (GOLD). The one accent: the worker's money. */\n"
                f":root {{\n  --gold: {g['base']};\n  --accent: var(--gold);\n  --accent-ink: {g['ink']}; /* gold as TEXT or plate with white type (kit: business gold) */\n  --gold-soft: rgba({rgb}, .22); /* the same gold as a flash behind the readout */\n}}\n")

    # ---- text helpers ----------------------------------------------------------------------------------------------
    def t(self, key, vars=None):
        out = self.S(key)
        for k, v in (vars or {}).items():
            out = out.replace("{" + k + "}", C.tk(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v))
        return out

    def ids_attr(self, key, extra_ids=()):
        ids = [i for i in self.ids.get(key, []) if not i.startswith(("var:", "oracle:"))] + list(extra_ids)
        return " ".join(dict.fromkeys(ids))

    def text(self, key, vars=None, trace=True, extra=None):
        s = self.t(key, vars)
        if trace:
            self.trace(key, s, extra)
        return s

    def hp(self, key, tag="p", cls=None, vars=None, extra_attrs="", raw=False, extra=None):
        """<tag data-ids="..."> for a copy key; raw=True keeps the key's own inline HTML (reporter text)."""
        s = self.t(key, vars)
        self.trace(key, s, extra)
        body = s if raw else esc(s)
        ids = self.ids_attr(key)
        c = f' class="{cls}"' if cls else ""
        a = f' data-ids="{ids}"' if ids else ""
        return f"<{tag}{c}{a}{extra_attrs}>{body}</{tag}>"

    def para(self, n, extra_attrs=""):
        key = f"story.P{n}"
        return f"<!-- P{n} -->\n" + self.hp(key, "p", raw=True, extra_attrs=extra_attrs)

    # ---- HTML regions ----------------------------------------------------------------------------------------------
    def region_meta(self):
        """Head metadata. Whatever needs the final URL, publish date or logo URL is left OUT until game.config.json `site` has it
        (check.py --publish fails while it is empty); no {{placeholders}} are written into the page head."""
        c, site = self.copy, self.cfg["site"]
        url = (site["url"] or site["devStandIns"]["url"]).rstrip("/")
        title, desc = c["seo.title"], c["seo.description"]
        for k in ("seo.title", "seo.description", "seo.og_title", "seo.og_description", "seo.og_image_alt"):
            self.trace(k, c[k])
        jl = json.loads(c["seo.jsonld"])
        subs = {"{{https://final-url}}": url, "{{YYYY-MM-DD}}": site["datePublished"] or site["devStandIns"]["date"], "{{publisher logo url}}": site["publisherLogoUrl"] or url + "/img/publisher-logo.png"}
        if site["dateModified"]:
            jl["dateModified"] = site["dateModified"]

        def fill(o):
            if isinstance(o, str):
                for k, v in subs.items():
                    o = o.replace(k, v)
                return None if (C.SLOT_RE.search(o) or not o) else o
            if isinstance(o, list):
                r = [fill(x) for x in o]
                return [x for x in r if x is not None] or None
            if isinstance(o, dict):
                r = {k: fill(v) for k, v in o.items()}
                r = {k: v for k, v in r.items() if v is not None}
                if set(r) == {"@type"}:
                    return None
                return r
            return o
        txt = json.dumps(fill(jl), indent=1, ensure_ascii=False)
        a = esc_attr
        author = f'{c["seo.author"]}, {c["seo.contributor"]}'
        lines = [
            f"<title>{esc(title)}</title>",
            f'<meta name="description" content="{a(desc)}">',
            f'<meta name="author" content="{a(author)}">',
            f'<meta name="keywords" content="{a(c["seo.keywords"])}">',
            '<meta name="robots" content="index, follow, max-image-preview:large">',
        ]
        if url:
            lines.append(f'<link rel="canonical" href="{a(url + "/")}">')
        lines += [
            '<meta name="theme-color" content="#F8F4EC">',
            '<meta property="og:type" content="article">',
            f'<meta property="og:site_name" content="{a(c["seo.publisher"])}">',
        ]
        if url:
            lines.append(f'<meta property="og:url" content="{a(url + "/")}">')
        lines += [
            f'<meta property="og:title" content="{a(c["seo.og_title"])}">',
            f'<meta property="og:description" content="{a(c["seo.og_description"])}">',
        ]
        if url:
            lines += [f'<meta property="og:image" content="{a(url + "/img/share.jpg")}">', '<meta property="og:image:width" content="1200">',
                      '<meta property="og:image:height" content="630">', f'<meta property="og:image:alt" content="{a(c["seo.og_image_alt"])}">']
        lines += [
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:site" content="{a(c["seo.twitter_site"])}">',
            f'<meta name="twitter:title" content="{a(c["seo.og_title"])}">',
            f'<meta name="twitter:description" content="{a(c["seo.og_description"])}">',
        ]
        if url:
            lines.append(f'<meta name="twitter:image" content="{a(url + "/img/share.jpg")}">')
        lines.append('<script type="application/ld+json">\n' + txt + '\n</script>')
        return "\n".join(lines)

    def region_hero(self):
        # Hero v2 (concept B "Banknote thread", Mir 7 Dec 2026): full-viewport NIGHT hero, a guilloche engraving drawn as threads (tools/make_hero_art.py builds
        # tools/hero_art.html). Title + dek only; NO byline anywhere on the page except the footer credits (hero.byline stays in copy.json, unused).
        art = (C.SITE / 'tools' / 'hero_art.html').read_text(encoding='utf8').rstrip('\n')
        cue = (C.SITE / 'tools' / 'hero_cue.html').read_text(encoding='utf8').rstrip('\n')
        return ('<header class="hero hero--art" id="top" data-theme="night">\n' + art + '\n<div class="hero__body">\n'
                f'  {self.hp("hero.h1", "h1", "hero__title")}\n  {self.hp("hero.dek", "p", "hero__dek")}\n</div>\n' + cue + '\n</header>')

    def region_open(self):
        return f'<section class="band" id="open">\n<div class="prose prose--dropcap">\n{self.para(1)}\n{self.para(2)}\n</div>\n</section>'

    # fixture-backed summaries
    def fx_extra(self):
        out = set()
        fx = self.fx
        def add(v):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                C.value_forms(v, out)
            elif isinstance(v, dict):
                for x in v.values():
                    add(x)
            elif isinstance(v, list):
                for x in v:
                    add(x)
        add(fx["g1"]["vars"]); add(fx["g1"]["receipt"]); add(fx["g1"]["total"]); add(fx["g1"]["wage"]); add(fx["g1"]["lines"])
        add(fx["g2"]["money"])
        for it in self.vn.get("game", {}).get("items", []):
            add(it.get("game_value"))
        return out

    def verify_fixture(self, g1):
        fx = self.fx["g1"]
        sums = {r["id"]: sum(self.G(k) for k in r["keys"]) for r in fx["receipt"]}
        for r in fx["receipt"]:
            if r["tk"] != sums[r["id"]]:
                self.problems.append(f"fixture receipt row {r['id']} is Tk {r['tk']} but the game items sum to Tk {sums[r['id']]}")
        total = sum(sums.values())
        if fx["total"] != total:
            self.problems.append(f"fixture total {fx['total']} != sum of default receipt rows {total}")
        if fx["wage"] != self.N("wage_g4"):
            self.problems.append(f"fixture wage {fx['wage']} != wage_g4 {self.N('wage_g4')}")
        short = max(0, total - self.N("wage_g4"))
        if fx["vars"]["short"] != short:
            self.problems.append(f"fixture short {fx['vars']['short']} != total - wage = {short}")
        if fx["notes"]["ghostTenths"] != round(short / 100):
            self.problems.append("fixture ghost tenths do not match the shortfall")
        gx, g2 = self.fx["g2"], self._g2   # Game 2 v2: the default path's shirt must match D.g2 (buyer no, wage Tk 17,000)
        m = gx["money"]
        if m["price"] != g2["priceCents"][gx["buyer"]] or m["wages"] != g2["wageCents"][gx["wage"]]:
            self.problems.append(f"fixture Game 2 price/wages {m['price']}/{m['wages']} != D.g2 for {gx['buyer']}/{gx['wage']}")
        if abs(m["kept"] - (m["price"] - g2["otherCents"] - m["wages"])) > 0.001 or m["before"] != g2["keptBefore"]:
            self.problems.append(f"fixture Game 2 kept {m['kept']} does not follow from D.g2")

    def g1_summary(self):
        fx, ex = self.fx["g1"], self.fx_extra()
        li = []
        for ln in fx["lines"]:
            li.append("<li>" + esc(self.text(ln["legend"], extra=ex)) + " <strong>" + esc(self.text(ln["opt"], {"short": ln["short"]}, extra=ex)) + "</strong></li>")
        rows = []
        for r in fx["receipt"]:
            rows.append("<li>" + esc(self.text("rc." + r["id"], extra=ex)) + ": " + esc(C.tk(r["tk"]) if r["tk"] > 0 else self.t("rc.none")) + "</li>")
        ww = "".join("<li>" + esc(self.text("ww." + i, extra=ex)) + "</li>" for i in fx["wentWithout"])
        ids = " ".join(dict.fromkeys(["wage_g4"] + [i for k in ("g1.nojs.note", "rc.head", "end." + fx["ending"]) for i in self.ids.get(k, []) if not i.startswith(("var:", "oracle:"))]))
        return (f'<div class="game__summary" id="g1-summary" data-ids="{ids}">\n'
                f'<p>{esc(self.text("g1.nojs.note"))}</p>\n<ol>{"".join(li)}</ol>\n'
                f'<p><strong>{esc(self.text("end." + fx["ending"], fx["vars"], extra=ex))}</strong></p>\n'
                f'<h3>{esc(self.text("rc.head"))}</h3>\n<ul>{"".join(rows)}</ul>\n'
                f'<p>{esc(self.text("rc.total"))}: {esc(C.tk(fx["total"]))}. {esc(self.text("rc.wage"))}: {esc(C.tk(fx["wage"]))}.</p>\n'
                f'<h3>{esc(self.text("ww.head"))}</h3>\n<ul>{ww}</ul>\n</div>')

    def game_live_g1(self):
        """Game 1's lean live shell (the sketch walk): a full-viewport stage (the scene host), the counter (one-word label, the odometer, a faint preview and the
        live region), the one line, the back arrow and the "Walk again" restart. The controller's option list stays in the DOM but hidden: the choices are the
        tags the scene draws over the art (js/sketch/tags.js). Every word is a copy.json key."""
        back = self.text("ui.back")
        arrow = ('<svg class="g1-back__ico" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">'
                 '<path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
        return ('<div class="game__live g1-live" id="g1-live">\n<div class="game__run g1-run">\n<div class="g1-stage">\n'
                '<div class="stage-host" id="g1-stage" data-role="stage-host"></div>\n'
                '<div class="g1-hud">\n'
                '<div class="g1-money"><span class="g1-money__label" data-role="counter-label"></span>'
                '<span class="readout-text g1-money__num" data-role="readout"></span>'
                '<span class="g1-money__flag" data-role="counter-flag" aria-hidden="true"></span>'
                '<span class="g1-money__pv" data-role="counter-pv" aria-hidden="true"></span>'
                '<span class="visually-hidden" data-role="readout-live" role="status" aria-live="polite" aria-atomic="true"></span></div>\n'
                f'<button type="button" class="back-btn g1-back" data-role="back">{arrow}<span class="visually-hidden">{esc(back)}</span></button>\n'
                '<p class="g1-line" data-role="legend" tabindex="-1"></p>\n</div>\n'
                '<div class="g1-end" data-role="end" hidden><p class="g1-end__line" data-role="end-line"></p><p class="g1-end__ww" data-role="end-ww"></p></div>\n'
                '<div class="g1-options" data-role="options" hidden></div>\n'
                '<button type="button" class="pay-btn g1-again" data-role="pay"><span class="pay-fill" aria-hidden="true"></span><span class="pay-label"></span></button>\n'
                '</div>\n</div>\n</div>')

    def game_live_g2(self):
        """Game 2 v2's live shell (Mir, 7 Dec 2026): a full-viewport stage (the scene host) with, over it, the money panel (one shirt: what the buyer pays,
        materials and running costs, workers' wages, what Kabir keeps or loses, as an SVG bar and four rows; the big figure is the readout), the back arrow,
        the scene text (who decides, the line, the question), the choice cards (one tap commits), the verdict at the gate and "Start again". The cards and the
        verdict are built by js/view/game2-ui.js; the controller's option list stays in the DOM but hidden. Every word is a copy.json key."""
        back, t = self.text("ui.back"), lambda k: esc(self.text(k))
        arrow = ('<svg class="g2-back__ico" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">'
                 '<path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
        bar = ('<div class="g2-bar" aria-hidden="true"><svg class="g2-bar__svg" viewBox="0 0 300 24" preserveAspectRatio="none" focusable="false">'
               '<rect class="g2-bar__cost" data-b="cost" x="0" y="0" width="84" height="24"/><path class="g2-bar__break" d="M76 -2 l-6 28 M84 -2 l-6 28"/>'
               '<rect class="g2-bar__wage" data-b="wage" x="84" y="0" width="0" height="24"/><rect class="g2-bar__kept" data-b="kept" x="84" y="0" width="0" height="24"/>'
               '<rect class="g2-bar__loss" data-b="loss" x="84" y="0" width="0" height="24"/></svg>'
               '<span class="g2-bar__tick" data-role="bar-tick"><span class="g2-bar__tickv" data-role="bar-tickv"></span></span></div>')
        rows = "".join(f'<div class="g2-row g2-row--{k}"><dt>{"<i class=" + chr(34) + "g2-sw g2-sw--" + k + chr(34) + "></i>" if k != "price" else ""}'
                       f'<span data-role="row-{k}-label">{t(lab)}</span></dt><dd data-role="row-{k}"></dd></div>'
                       for k, lab in (("price", "g2.panel.price"), ("other", "g2.panel.other"), ("wages", "g2.panel.wages"), ("kept", "g2.panel.keeps")))
        return ('<div class="game__live g2-live" id="g2-live">\n<div class="game__run g2-run">\n<div class="g2-stage">\n'
                '<div class="stage-host" id="g2-stage" data-role="stage-host"></div>\n'
                '<div class="g2-hud">\n'
                f'<section class="g2-panel" data-role="panel" aria-label="{esc_attr(self.text("g2.panel.aria"))}">\n'
                '<p class="g2-panel__head" data-role="panel-head"></p>\n'
                '<p class="g2-panel__kept"><span class="readout-text g2-panel__num" data-role="readout" aria-hidden="true"></span><span class="g2-panel__tk" data-role="panel-tk" aria-hidden="true"></span></p>\n'
                + bar + '\n'
                f'<dl class="g2-rows" aria-hidden="true">{rows}</dl>\n'
                '<p class="g2-panel__month" data-role="panel-month"></p>\n'
                '<span class="visually-hidden" data-role="readout-live" role="status" aria-live="polite" aria-atomic="true"></span>\n'
                '</section>\n'
                f'<button type="button" class="back-btn g2-back" data-role="back">{arrow}<span class="visually-hidden">{esc(back)}</span></button>\n'
                '<div class="g2-scene" data-role="scene"><p class="g2-who" data-role="who"></p><p class="g2-line" data-role="legend" tabindex="-1"></p><p class="g2-q" data-role="question"></p></div>\n'
                '</div>\n'
                '<div class="g2-cards" data-role="cards"></div>\n'
                '<section class="g2-end" data-role="end" hidden></section>\n'
                '<div class="g2-options" data-role="options" hidden></div>\n'
                '<button type="button" class="pay-btn g2-again" data-role="pay"><span class="pay-fill" aria-hidden="true"></span><span class="pay-label"></span></button>\n'
                '</div>\n</div>\n</div>')

    def game_live(self, g):
        """The live (JS) markup of a game: Game 1's and Game 2's lean sketch shells (the stage is the scene host; the view finds its parts by data-role).
        Hidden until .is-live."""
        return self.game_live_g1() if g == "g1" else self.game_live_g2()

    def nojs_art(self, g):
        """The no-JS picture: the game's first slice (the same art the game opens on) as a plain <img> inside <noscript>. Alt text is the stop-1 line."""
        alt = self.text(f"{g}.s1.line", trace=False)
        return (f'<noscript><img class="game__nojs-art" src="art/{g}/s1.svg" width="1440" height="900" alt="{esc_attr(alt)}" loading="lazy" decoding="async"></noscript>')

    def region_game1(self):
        # the stage is full-bleed (outside the text column); the no-JS summary shares the column with the chapter head
        return ('<section class="band game game--g1" id="game1" aria-labelledby="game1-h" data-game="g1">\n<div class="col col--wide">\n'
                f'<div class="chapter-head">\n<h2 id="game1-h" data-ids="{self.ids_attr("g1.title")}">{esc(self.text("g1.title"))}</h2>\n'
                f'{self.hp("g1.handoff.in", "p", "standfirst handoff")}\n</div>\n'
                f'{self.nojs_art("g1")}\n'
                f'{self.g1_summary()}\n</div>\n'
                f'{self.game_live("g1")}\n</section>')

    def region_after1(self):
        return f'<section class="band" id="after-game1">\n<div class="prose after-game">\n{self.hp("g1.handoff.out", "p", "handoff handoff--out")}\n{self.para(3)}\n{self.para(4)}\n</div>\n</section>'

    # ---- charts (Slice 2): static figure + data table from here; js/view/charts.js draws the plot from D.charts only -------------
    def ids_of(self, key):
        return [i for i in self.ids.get(key, []) if not i.startswith(("var:", "oracle:"))]

    def data_table(self, caption_key, head, rows):
        """A visible chart-src table. rows: [(ids, [cells])]; the first cell is the row header. Numbers in cells come from the json."""
        cap_ids = self.ids_attr(caption_key)
        ths = "".join(f'<th scope="col">{esc(h)}</th>' for h in head)
        trs = []
        for ids, cells in rows:
            ids = " ".join(dict.fromkeys(ids))
            tds = f'<th scope="row">{esc(cells[0])}</th>' + "".join(f'<td data-label="{esc_attr(head[n + 1])}">{esc(c)}</td>' for n, c in enumerate(cells[1:]))
            trs.append(f'<tr data-ids="{ids}">{tds}</tr>')
        return (f'<table class="chart-src" data-ids="{cap_ids}">\n<caption>{esc(self.text(caption_key))}</caption>\n'
                f'<thead><tr>{ths}</tr></thead>\n<tbody>\n' + "\n".join(trs) + "\n</tbody>\n</table>")

    def chart_fig(self, cid, title_key, sub_key, tables, notes=(), cls="", plot="", data_cls=""):
        notes_html = "".join("\n" + self.hp(k, "p", "chart__note") for k in notes)
        return (f'<figure class="chart{cls}" id="{cid}" data-chart="{cid.replace("chart-", "c")}">\n'
                f'<figcaption class="chart__head">\n{self.hp(title_key, "h3", "chart__title")}\n'
                f'{self.hp(sub_key, "p", "chart__sub", extra_attrs=f" id=" + chr(34) + cid + "-sub" + chr(34))}\n</figcaption>\n'
                + (plot or '<div class="chart__plot"></div>') + f'\n<div class="chart-data{data_cls}">\n' + "\n".join(tables) + f'\n</div>\n</figure>{notes_html}')

    def c12_tables(self):
        S, tk = self.text, C.tk
        cols = [S(f"c12.tbl.col{n}") for n in (1, 2, 3, 4)]
        hh, food, ours, worker = (S("c12.chip.household"), S("c12.chip.food"), S("c12.chip.ours"), S("c12.chip.worker"))
        def rows(spec):
            out = []
            for lk, tipk, i, basis, est in spec:
                label = S(lk)
                tip = S(tipk) if tipk else ""
                ids = self.ids_of(lk) + (self.ids_of(tipk) if tipk else []) + [i]
                out.append((ids, [label, ("~" if est else "") + tk(self.N(i)), basis, tip]))
            return out
        t1 = self.data_table("c12.s1.sub", cols, rows([
            ("c12.row.pl", "c12.tip.pl", "cpd_pl_family", hh, False), ("c12.row.dl", "c12.tip.dl", "cpd_dl_family", hh, False),
            ("c12.row.one", None, "wage_g4", "", False), ("c12.row.two", None, "wage_2earn", "", False)]))
        t2 = self.data_table("c12.s2.sub", cols, rows([
            ("c12.row.wfp", "c12.tip.wfp", "wfp_family", food, True), ("c12.row.diet", "c12.tip.diet", "fao_family", food + ", " + ours.lower(), True),
            ("c12.row.glwc_sat", "c12.tip.glwc_sat", "glwc_sat", worker, False), ("c12.row.glwc_dhaka", "c12.tip.glwc_dhaka", "glwc_dhaka", worker, False)]))
        return [t1, t2]

    def c3_tables(self):
        S, tk = self.text, C.tk
        cols = [S(f"c3.tbl.col{n}") for n in (1, 2, 3)]
        rows = []
        for r in self.charts["c3"]["all"]:
            if r["k"] == "rmg":
                rows.append((["wage_g4"], [S("c3.row.rmg"), tk(r["value"]), S("c3.chip.rmg")]))
            elif r["k"] == "S026":
                rows.append(([r["id"], "sector_tea_month"], [r["label"], "Tk " + C.fmt_int(r["value"]) + " a day", S("c3.tip.tea")]))
            else:
                rows.append(([r["id"]], [r["label"], tk(r["value"]), ""]))
        return [self.data_table("c3.sub", cols, rows)]

    def c4_tables(self):
        S = self.text
        cols = [S(f"c4.tbl.col{n}") for n in (1, 2, 3)]
        rows = []
        for ln, lane in enumerate(self.charts["c4"]["lanes"], 1):
            lk = f"c4.lane{ln}"
            for rn, r in enumerate(lane["rows"], 1):
                vk = f"c4.val{ln}.m{rn}"
                rows.append((list(dict.fromkeys(self.ids_of(lk) + self.ids_of(vk) + [r["id"]])), [S(lk), S(f"c4.row.m{rn}"), S(vk)]))
            if ln == 1:
                rows.append((self.ids_of(lk) + self.ids_of("c4.tbl.factory"), [S(lk), S("c4.tbl.factory"), ""]))
                rows.append((self.ids_of(lk) + self.ids_of("c4.axis.note"), [S(lk), S("c4.axis.note"), ""]))
        return [self.data_table("c4.sub.short", cols, rows)]

    def para_cards(self, n, split_at, cards):
        """Paragraph n as one <p> whose text is cut into step cards by wrapping spans only (no word changes)."""
        key = f"story.P{n}"
        txt = self.t(key)
        i = txt.find(split_at)
        if i < 1:
            fail(f"{key}: split marker {split_at!r} not found")
        parts = [txt[:i].rstrip(), txt[i:]]
        if len(parts) != len(cards) or " ".join(parts) != txt:
            fail(f"{key}: split would change the text")
        self.trace(key, txt)
        spans = " ".join(f'<span data-step="{s}" data-focus="{f}">{p}</span>' for p, (s, f) in zip(parts, cards))
        return f'<!-- P{n} -->\n<p data-ids="{self.ids_attr(key)}">{spans}</p>'

    def c12_ladder_html(self):
        """The Chart 1+2 ladder as static HTML (also the no-JS view: every measure labelled, the gap in its label). js/view/charts.js only lights
        the measures step by step. Positions are % of the ladder height from the top (axis 0 .. axisMax); every number is a verified id or a gap
        computed in build_charts (measure - wage)."""
        L = self.charts["c12"]["ladder"]
        mx, wage, wage2 = L["axisMax"], L["wage"]["value"], L["wage2"]["value"]
        yy = lambda v: round((1 - v / mx) * 100, 3)
        e, tk = esc, C.tk

        def label(name, value, gap=None):
            g = f' <span class="c12lad__g">{e(gap)}</span>' if gap else ""
            return f'<p class="c12lad__ml"><span class="c12lad__n">{e(name)}</span> <span class="c12lad__v">{e(value)}</span>{g}</p>'
        rail = ['<div class="c12lad__rail" aria-hidden="true">',
                f'<i class="c12lad__merc" style="--y:{yy(wage)}%"></i>',
                f'<i class="c12lad__merc c12lad__merc--2" data-from="1" data-upto="1" style="--y:{yy(wage2)}%;--y0:{yy(wage)}%"></i>']
        rail += [f'<b class="c12lad__sc" data-v="{t // 1000}" style="--y:{yy(t)}%"></b>' for t in L["ticks"] if 0 < t]
        rail.append("</div>")
        items = []
        wl, w2 = L["wage"], L["wage2"]
        items.append((wage, f'<div class="c12lad__m is-r is-wage" data-k="wage" data-ids="{wl["id"]}" style="--y:{yy(wage)}%"><i class="c12lad__tk" aria-hidden="true"></i>'
                      + label(wl["label"], tk(wage)) + "</div>"))
        items.append((wage2, f'<div class="c12lad__m is-r is-wage is-wage2" data-k="wage2" data-from="1" data-upto="1" data-ids="{w2["id"]}" style="--y:{yy(wage2)}%">'
                      f'<i class="c12lad__tk" aria-hidden="true"></i>' + label(w2["label"], tk(wage2)) + "</div>"))
        brs = []
        for m in L["measures"]:
            v, base = m["value"], m["from"]
            gk = {"short": "c12.lad.short", "spare": "c12.lad.spare"}[m["dir"]]
            if m["k"] == "dl":
                gk = "c12.lad.short2"
            gtxt = self.text(gk, {"gap": m["gap"]}, extra={str(m["gap"])})
            value = ("~" if m["est"] else "") + tk(v)
            ids = " ".join(dict.fromkeys([m["id"], "wage_g4"] + m["ids"]))
            # a tall gap (a quarter of the axis or more) on a step that lights only this measure: the bracket and its text go to the free side of the rail,
            # the text at the bracket's middle; otherwise the text stays as the label's third line
            mid = abs(v - base) / mx >= 0.24 and sum(1 for x in L["measures"] if x["step"] == m["step"]) == 1
            bside = ("r" if m["side"] == "l" else "l") if mid else m["side"]
            off = round((yy((v + base) / 2) - yy(v)) / 100, 4)
            cls = f'is-{m["side"]}' + (" has-mid" if mid else "")
            items.append((v, f'<div class="c12lad__m {cls}" data-k="{m["k"]}" data-at="{m["step"]}" data-label="{esc_attr(m["name"] + ", " + value)}" data-ids="{ids}" '
                          f'style="--y:{yy(v)}%;--hm:{off}"><i class="c12lad__tk" aria-hidden="true"></i>' + label(m["name"], value, gtxt) + "</div>"))
            top, bot = (yy(v), yy(base)) if v > base else (yy(base), yy(v))
            brs.append(f'<i class="c12lad__br is-{bside}" data-for="{m["k"]}" aria-hidden="true" style="--yt:{top}%;--h:{round(bot - top, 3)}%"></i>')
        items.sort(key=lambda t: -t[0])
        foot = (f'<div class="c12lad__foot" aria-hidden="true"><span class="c12lad__hl">{e(L["headL"])}</span><span class="c12lad__unit">{e(L["unit"])}</span>'
                f'<span class="c12lad__hr">{e(L["headR"])}</span></div>')
        alt = esc_attr(self.charts["c12"]["alt"])
        return (f'<div class="chart__plot" role="group" data-ids="{self.ids_attr("c12.alt")}" aria-label="{alt}">\n<div class="c12lad" id="c12-ladder">\n<div class="c12lad__body">\n' + "\n".join(rail) + "\n"
                + "\n".join(brs) + "\n" + "\n".join(h for _, h in items) + f'\n</div>\n{foot}\n</div>\n</div>')

    def region_c12(self):
        cards = "\n".join([
            self.para(6, ' data-step="0" data-focus="pl"'),
            self.para(8, ' data-step="1" data-focus="pl dl"'),
            self.para_cards(10, "But a healthy diet", [("2", "wfp"), ("3", "fao glwc-sat")]),
            self.para(11, ' data-step="4" data-focus="glwc-dhaka"')])
        fig = self.chart_fig("chart-12", "c12.title", "c12.s1.sub", self.c12_tables(), plot=self.c12_ladder_html(), data_cls=" visually-hidden")
        return ('<section class="band" id="chart-12-block">\n'
                f'<div class="col"><div class="chapter-head"><h2 data-ids="{self.ids_attr("story.H1")}">{esc(self.text("story.H1"))}</h2></div>\n'
                f'<div class="prose">\n{self.para(5)}\n</div></div>\n'
                f'<div class="col col--wide chart-run" id="chart-12-run">\n{fig}\n'
                f'<div class="prose chart-cards">\n{cards}\n</div>\n'
                '</div>\n'
                f'<div class="col"><div class="prose">\n{self.para(12)}\n</div></div>\n</section>')

    def region_c3(self):
        fig = self.chart_fig("chart-3", "c3.title", "c3.sub", self.c3_tables(), notes=("c3.note.wfp", "c3.source"))
        return ('<section class="band" id="chart-3-block">\n<div class="col"><div class="prose">\n' + self.para(13) + '\n</div></div>\n'
                f'<div class="col col--wide chart-solo">\n{fig}\n</div>\n</section>')

    def region_prices(self):
        ps = "\n".join(self.para(n) for n in (14, 15, 18, 19))
        return ('<section class="band" id="prices">\n<div class="col"><div class="chapter-head">'
                f'<h2>{esc(self.text("story.H2"))}</h2></div>\n<div class="prose">\n{ps}\n</div></div>\n</section>')

    def region_factory(self):
        b = lambda n, inner: f'<div class="beat" data-beat="{n}">\n{inner}\n</div>'
        cap = self.hp("factory.caption.fob", "p", "caption")
        return ('<div class="g2-lead">\n'
                '<section class="band" id="factory">\n<div class="col"><div class="chapter-head">'
                f'<h2>{esc(self.text("story.H3"))}</h2></div>\n<div class="prose">\n'
                + b(1, self.para(20) + "\n" + self.para(21)) + "\n"
                + b(2, self.para(23) + "\n<!-- src: factory.caption.fob (COPY.md section 4; id fob_tee) -->\n" + cap) + "\n"
                + b(3, self.para(24) + "\n" + self.para(25)) + "\n</div></div>\n</section>\n</div>")

    def g2_summary(self):
        """Game 2 v2's no-JS summary: one path (the buyer says no, Kabir pays Tk 17,000), the shirt, the verdict and the 2-3% line. Values from the fixture."""
        fx, ex = self.fx["g2"], self.fx_extra()
        m = fx["money"]
        cents = lambda v: "~" + str(C.half_up(abs(v))) + "\u00a2"
        li = "".join("<li>" + esc(self.text(ln["line"], extra=ex)) + " <strong>" + esc(self.text(ln["opt"], extra=ex)) + "</strong></li>" for ln in fx["lines"])
        sr = self.text("g2.sr.loses" if m["kept"] < 0 else "g2.sr.keeps",
                       {"price": f"${m['price'] / 100:.2f}", "wages": cents(m["wages"]), "kept": cents(m["kept"]), "tk": m["keptTk"]}, extra=ex)
        body_key = "g2.end." + fx["ending"] + ".body" + ("." + fx["buyer"] if fx["ending"] == "workers" else "")
        body = self.text(body_key, {"before": cents(m["before"]), "kept": cents(m["kept"]), "short": m["short"], "raise": cents(m["raise"])}, extra=ex)
        sens = self.text("g2.end.sens", {"before": cents(m["before"]), "range": "~" + str(C.half_up(m["ceo"][0])) + "-" + str(C.half_up(m["ceo"][1])) + "\u00a2"}, extra=ex)
        parts = [
            f'<p>{esc(self.text("g2.nojs.note"))}</p>', f"<ol>{li}</ol>", f"<p>{esc(sr)}</p>",
            f'<h3>{esc(self.text("g2.end." + fx["ending"] + ".title", extra=ex))}</h3><p>{esc(body)}</p>', f"<p>{esc(sens)}</p>",
            f'<p>{esc(self.text("g2.handover"))}</p>',
        ]
        keys = [ln["line"] for ln in fx["lines"]] + [ln["opt"] for ln in fx["lines"]] + [body_key, "g2.end.sens"]
        ids = " ".join(dict.fromkeys(i for k in keys for i in self.ids.get(k, []) if not i.startswith(("var:", "oracle:"))))
        out = f'<div class="game__summary" id="g2-summary" data-ids="{ids}">\n' + "\n".join(parts) + "\n</div>"
        self.never2("the Game 2 no-JS summary", re.sub(r"<[^>]+>", " ", out))
        return out

    def region_game2(self):
        # the stage is full-bleed (outside the text column); the no-JS summary shares the column with the chapter head
        return ('<section class="band game game--g2" id="game2" aria-labelledby="game2-h" data-game="g2">\n<div class="col col--wide">\n'
                f'<div class="chapter-head">\n<h2 id="game2-h">{esc(self.text("g2.title"))}</h2>\n'
                f'{self.hp("g2.handoff.in", "p", "standfirst handoff")}\n</div>\n'
                f'{self.nojs_art("g2")}\n'
                f'{self.g2_summary()}\n</div>\n'
                f'{self.game_live("g2")}\n</section>')

    def region_c4(self):
        fig = self.chart_fig("chart-4", "c4.title", "c4.sub.short", self.c4_tables(), notes=("c4.note", "c4.note2"))
        return ('<section class="band" id="chart-4-block">\n'
                f'<div class="col">{self.hp("g2.handoff.out", "p", "handoff handoff--out")}</div>\n'
                f'<div class="col col--wide chart-solo">\n{fig}\n</div>\n'
                f'<div class="col"><div class="prose">\n{self.para(27)}\n{self.para(28)}\n</div></div>\n</section>')

    def close_snapshot(self):
        fx = self.fx["g1"]
        wage, total = fx["wage"], fx["total"]
        short = fx["vars"]["short"]
        spent = min(total, wage)
        notes = wage // 1000
        gh = fx["notes"]["ghostTenths"]
        full, part = gh // 10, gh % 10
        ghost = "".join('<span class="note note--ghost"></span>' for _ in range(full))
        if part:
            ghost += f'<span class="note note--ghost note--part" style="--f:{part / 10:g}"></span>'
        ww = ", ".join(self.t("ww." + i) for i in fx["wentWithout"])
        aria = self.t("close.aria", {"total": total, "ww": ww})
        self.trace("close.aria", aria, extra=self.fx_extra())
        return ('<div class="close__snapshot" id="close-snapshot" data-snapshot="default">\n'
                f'<p class="close__caption">{esc(self.t("close.caption.default"))}</p>\n'
                f'<div class="close__notes" role="img" aria-label="{esc_attr(aria)}">'
                + '<span class="note"></span>' * notes + ghost + '</div>\n'
                f'<dl class="close__key"><div class="k-spent"><dt>{esc(self.t("close.label.spent"))}</dt><dd>{esc(C.tk(spent))}</dd></div>'
                f'<div class="k-short"><dt>{esc(self.t("close.label.short"))}</dt><dd>{esc(C.tk(short))}</dd></div>'
                f'<div><dt>{esc(self.t("close.label.ww"))}</dt><dd>{esc(ww)}</dd></div></dl>\n</div>')

    def region_close(self):
        ps = "\n".join(self.para(n) for n in (29, 30, 31))
        return ('<section class="band" id="close">\n<div class="col"><div class="prose">\n' + ps + '\n</div>\n'
                + '</div>\n</section>')   # Mir, 7 Dec: the "Her month" snapshot is removed

    SRC_ROWS = ["rent", "lpg", "power", "water", "soap", "food_l1", "food_l1_other", "food_l2", "fish", "insulin", "meds", "tests",
                "school", "winter", "winter_some", "phone", "phone_low", "loan"]
    MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    def src_date(self, rec):
        """Date(s) from the json source cell's trailing parenthetical: 2026-03 -> Mar 2026, 2026-01-03 -> 3 Jan 2026."""
        m = re.search(r"\(([^()]*)\)\s*$", rec.get("source", ""))
        if not m:
            return ""
        def one(t):
            t = t.strip()
            mm = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", t)
            if mm:
                return f"{int(mm.group(3))} {self.MON[int(mm.group(2)) - 1]} {mm.group(1)}"
            mm = re.fullmatch(r"(\d{4})-(\d{2})", t)
            if mm:
                return f"{self.MON[int(mm.group(2)) - 1]} {mm.group(1)}"
            return t
        out = []
        for part in m.group(1).split(" / "):
            out.append(" to ".join(one(x) for x in part.split(" to ")))
        return "; ".join(out)

    def region_sources(self):
        return '<!-- Mir, 7 Dec: the "Prices and sources" table is removed -->'
        head = self.text("g1.sources.head")
        c1, c2, c4 = (self.text(f"g1.sources.col{n}") for n in (1, 2, 4))
        slot = "{{source text: Jahin}}"
        rows = []
        for r in self.SRC_ROWS:
            key = f"src.item.{r}"
            label = self.hp(key, "th", extra_attrs=' scope="row"')
            ids = self.ids_attr(key)
            rec = self.G(ids.split()[0]) and self.Nrec(ids.split()[0])
            if r == "fish":
                val = self.text("src.fish.game")
            elif r == "loan":
                val = self.text("src.loan.game")
            else:
                val = C.tk(self.G(ids.split()[0]))
                self.trace(key, val)
            if r == "loan":                                     # no source exists: COPY's own wording, no date, no slot
                src = esc(self.text("src.loan.range"))
            else:
                d = self.src_date(rec)
                self.trace(key, d, extra=[])
                src = SLOT_SPLIT(esc(slot)) + (f' <span class="src-date">{esc(d)}</span>' if d else "")
            rows.append(f'<tr data-ids="{ids}">{label}<td data-label="{esc_attr(c2)}">{esc(val)}</td>'
                        f'<td data-label="{esc_attr(c4)}">{src}</td></tr>')
        return ('<section class="band band--recessed" id="sources-block">\n<div class="col">\n<details class="sources" id="sources">\n'
                f'<summary>{esc(head)}</summary>\n<div class="sources__wrap"><table class="sources__t">\n'
                f'<thead><tr><th scope="col">{esc(c1)}</th><th scope="col">{esc(c2)}</th><th scope="col">{esc(c4)}</th></tr></thead>\n<tbody>\n'
                + "\n".join(rows) + '\n</tbody></table></div>\n</details>\n</div>\n</section>')

    def region_method(self):
        keys = [k for k in sorted(self.copy) if k.startswith("method.") and k != "method.head"]
        # Task 9b-2 (Minor 4): the article's own notes first, then one short heading per game (the game's title from copy.json) with that game's items under it.
        general = ["composites", "wage", "cpd", "glwc", "diet", "sectors", "stitch", "shirt", "landed"]
        game1 = ["game1", "food", "floor", "loan"]
        game2 = ["game2"]
        known = general + game1 + game2
        rest = [k[7:] for k in keys if k[7:] not in known]

        def mp(o):
            k = "method." + o
            s = self.t(k)
            self.trace(k, s)
            return f'<p data-ids="{self.ids_attr(k)}">{SLOT_SPLIT(esc(s))}</p>'
        ps = [mp(o) for o in general + rest if "method." + o in self.copy]
        # the game caveats and sources that left the games (Task 8): the existing copy keys, verbatim, one short heading per game
        ex = self.fx_extra()

        def game_notes(title_key, own, extra):
            tid = self.ids_attr(title_key)
            out = [f'<h3{(" data-ids=" + chr(34) + tid + chr(34)) if tid else ""}>{esc(self.text(title_key))}</h3>']
            out += [mp(o) for o in own if "method." + o in self.copy]
            for k in extra:
                if isinstance(k, tuple):
                    out.append('<ul class="method__list">' + "".join(self.hp(i, "li", extra=ex) for i in k) + "</ul>")
                else:
                    out.append(self.hp(k, "p", extra=ex))
            return out
        # Task 9b-1: each caveat appears once. g1.composite, g1.prices_note, g2.composite, g2.caption.margins, g2.caption.F2 and g2.caption.shares
        # repeat method.composites / method.game1 / method.stitch / method.game2 (which now also carries F2's one unique sentence), so they are not printed again; Game 1 has no notes left of its own.
        ps += game_notes("g1.title", game1, [])
        ps += game_notes("g2.title", game2, ["g2.caption.F1", "g2.caption.F3", ("g2.caption.N12", "g2.caption.N13"), "g2.caption.footnote"])
        return ('<section class="band band--recessed" id="method-block">\n<div class="col">\n<details class="method" id="method">\n'
                f'<summary>{esc(self.t("method.head"))}</summary>\n<div>\n' + "\n".join(ps) + '\n</div>\n</details>\n</div>\n</section>')

    def region_footer(self):
        socials = [("https://www.facebook.com/dailystarnews", "Facebook", "i-facebook"), ("https://x.com/dailystarnews", "X", "i-x"),
                   ("https://www.youtube.com/channel/UCKSJ5rTXq-pYgAmAOhVS_zQ", "YouTube", "i-youtube"),
                   ("https://www.instagram.com/dailystar_bd/", "Instagram", "i-instagram"), ("https://www.linkedin.com/company/thedailystar/", "LinkedIn", "i-linkedin")]
        soc = "\n".join(f'      <a href="{u}" rel="noopener" target="_blank" aria-label="{n}"><svg aria-hidden="true"><use href="#{i}"/></svg></a>' for u, n, i in socials)
        cr = ""   # Mir, 7 Dec: no bylines in the footer (JSON-LD author is unchanged)
        copy = self.t("ft.copy").replace("2026", '<span data-year>2026</span>', 1)
        copy = copy.replace("©", "&copy;")
        return ('<footer class="site-footer" data-theme="night">\n  <div class="site-footer__inner">\n    <div>\n'
                '      <a class="site-footer__logo" href="https://www.thedailystar.net" aria-label="The Daily Star home">\n'
                '        <svg class="tds-logo" viewBox="0 0 321.41 63.84" aria-hidden="true"><use href="#tds-logo"/></svg>\n      </a>\n'
                f'{cr}\n      <p class="site-footer__copy" data-ids="">{copy}</p>\n    </div>\n'
                f'    <nav class="social" aria-label="The Daily Star on social media">\n{soc}\n    </nav>\n  </div>\n</footer>')

    def story_md(self):
        out = ["<!-- story.md: GENERATED by tools/gen.py from copy/copy.json (story.P*). The published reporter text, "
               "after Zyma's approved edits (COPY.md section 1; C-18 apostrophes normalised). The kit lint compares index.html against this. -->", ""]
        for k in sorted((k for k in self.copy if re.match(r"story\.P\d+$", k)), key=lambda k: int(k[7:])):
            txt = re.sub(r"<[^>]+>", "", self.copy[k])
            out.append(f"**P{k[7:]}.** {C.norm_apos(txt)}")
            out.append("")
        return "\n".join(out)


def SLOT_SPLIT(s):
    """Editorial slots {{...}} get a visible, countable span."""
    return re.sub(r"\{\{([^}]*)\}\}", lambda m: f'<span class="slot" data-slot="{m.group(1)}">[{m.group(1)}: to come]</span>', s)


REGIONS = ["meta", "hero", "open", "game1", "after1", "c12", "c3", "prices", "factory", "game2", "c4", "close", "sources", "method", "footer"]


def splice(html, name, body):
    pat = re.compile(r"(<!-- gen:begin %s -->\n).*?(<!-- gen:end %s -->)" % (re.escape(name), re.escape(name)), re.S)
    if not pat.search(html):
        fail(f"index.html is missing the gen:begin/end markers for region '{name}'")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), html, count=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", default=str(C.DEFAULT_JSON))
    ap.add_argument("--copy", default=str(C.DEFAULT_COPY))
    ap.add_argument("--config", default=str(C.DEFAULT_CONFIG))
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    ap.add_argument("--site", default=str(C.SITE), help="site folder to write into")
    a = ap.parse_args()
    try:
        vn, copy, cfg, fx = C.load(a.json), C.load_copy(a.copy), C.load(a.config), C.load(C.FIXTURE)
        g = Gen(vn, copy, cfg, fx)
        g.validate_ids()
        D = g.build_D()
        g.verify_fixture(D["g1"])
        copy_js, reg = g.build_copy_js()
        site = C.pathlib.Path(a.site)
        html = (site / "index.html").read_text(encoding="utf8")
        for name in REGIONS:
            body = getattr(g, "region_" + name)()
            if name != "meta":
                body = C.norm_apos(body)
            html = splice(html, name, body)
        story_md = g.story_md()
        if g.problems or g.untraced:
            lines = [f"gen.py FAILED with {len(g.problems)} problem(s) and {len(g.untraced)} untraced numeral(s):"]
            lines += ["  - " + p for p in g.problems] + ["  - " + u for u in g.untraced]
            fail("\n".join(lines))
        outs = {
            "js/data.js": g.build_data_js(D), "js/data.charts.js": g.build_charts_js(D), "js/view/copy.js": copy_js, "css/gold.gen.css": g.build_gold_css(),
            "source/story.md": story_md, "index.html": html,
        }
        if a.check:
            print(f"gen.py --check OK: {len(reg)} copy keys, {len(g.ids)} traced keys, {len(outs)} outputs not written")
            return
        for rel, content in outs.items():
            p = site / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", encoding="utf8", newline="\n") as f:
                f.write(content)
        print(f"gen.py OK: wrote {', '.join(outs)}")
    except GenError as e:
        C.die(e)


if __name__ == "__main__":
    main()
