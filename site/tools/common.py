"""Shared helpers for tools/gen.py and tools/check.py (stdlib only).

Paths, the json loaders, the id-trace for numerals, the apostrophe normaliser (C-18) and the Game 2 never-show scan.
"""
import json
import math
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
ROOT = SITE.parent
DEFAULT_JSON = ROOT / "data" / "verified-numbers.json"
DEFAULT_COPY = ROOT / "copy" / "copy.json"
DEFAULT_CONFIG = SITE / "tools" / "game.config.json"
FIXTURE = SITE / "tools" / "fixtures" / "nojs-default.json"
CHART_COPY = SITE / "tools" / "chart_copy.json"      # site-only copy overlay (Slice 2): chart captions copy.json does not carry

SLOT_RE = re.compile(r"\{\{[^}]*\}\}")
GAME2_COPY_RE = re.compile(r"^(g2|r|cf|cw|cb)\.")


class GenError(Exception):
    pass


def load(path):
    try:
        with open(path, encoding="utf8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise GenError(f"missing input file: {path}")
    except json.JSONDecodeError as e:
        raise GenError(f"{path} is not valid JSON: {e}")


def load_copy(path):
    """copy.json plus the site-only overlay tools/chart_copy.json ({key: {text, ids, src}}). An overlay key may not shadow a copy.json key."""
    copy = load(path)
    if CHART_COPY.exists():
        ov = load(CHART_COPY)
        copy["_ids"] = dict(copy.get("_ids", {}))
        for k, ent in ov.items():
            if k.startswith("_"):
                continue
            if k in copy:
                raise GenError(f"{CHART_COPY.name}: key {k} already exists in copy.json")
            copy[k] = ent["text"]
            copy["_ids"][k] = list(ent.get("ids", []))
    return copy


# ---- numbers ---------------------------------------------------------------------------------------------------
def num_index(vn):
    """id -> number record; also game.items keys (g:...) as pseudo-records."""
    by = {}
    for n in vn.get("numbers", []):
        by[n["id"]] = n
    for it in vn.get("game", {}).get("items", []):
        by.setdefault(it["key"], {"id": it["key"], "value": it.get("game_value"), "display": "", "name": it.get("item", ""),
                                  "basis": it.get("rule", ""), "unit": "", "caveat": it.get("official_range", ""),
                                  "source": it.get("source", ""), "label": "ILLUSTRATIVE", "_game_item": True})
    for cl in vn.get("claims", []):
        by.setdefault(cl["id"], {"id": cl["id"], "value": None, "display": "", "name": cl.get("text", ""), "basis": "",
                                 "unit": "", "caveat": cl.get("caveat", "") or "", "source": "", "label": cl.get("label", ""),
                                 "status": "approved" if cl.get("status") in ("keep", "reword") else cl.get("status", "unapproved"),
                                 "_claim": True, "_via": list(cl.get("number_ids", []))})
    er = vn.get("meta", {}).get("exchange_rate")
    if er:
        by.setdefault("meta.exchange_rate", {"id": "meta.exchange_rate", "value": er["value"], "display": f"Tk {er['value']} per USD",
                                             "name": "exchange rate", "basis": er.get("source", ""), "unit": er.get("unit", ""), "caveat": "", "source": er.get("source", "")})
    pp = vn.get("game", {}).get("price_policy")
    if pp:
        by.setdefault("game.price_policy", {"id": "game.price_policy", "value": None, "display": "", "name": "price policy", "basis": pp, "unit": "", "caveat": "", "source": ""})
    return by


def resolve_id(by, vn, i):
    """True when the id resolves to an approved record. var:/oracle: ids are live values and always pass."""
    if i.startswith(("var:", "oracle:")):
        return True
    n = by.get(i)
    if n is None:
        return False
    return n.get("status", "approved") == "approved"


def is_game_only(cfg, i):
    return i in cfg["gameOnlyIds"] or i.startswith(tuple(cfg["gameOnlyPrefixes"]))


def fmt_int(n):
    return f"{int(round(n)):,}"


def tk(n):
    return "Tk " + fmt_int(abs(n))


def js_num(x):
    """A JSON number the way JS prints it: integral floats without '.0'."""
    if isinstance(x, float) and x.is_integer():
        return int(x)
    return x


def clean(o):
    """Recursively turn integral floats into ints (so data.js prints 17000, not 17000.0)."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return js_num(o)


def half_up(x):
    return math.floor(x + 0.5)


def r5(x):
    return math.floor(x * 100000 + 0.5) / 100000


# ---- numeral trace ---------------------------------------------------------------------------------------------
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
MONTHS = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
DATE_RES = [
    re.compile(rf"\b\d{{1,2}}(?:\s*[-–]\s*\d{{1,2}})?\s+{MONTHS}\b(?:\s+(?:19|20)\d\d)?"),
    re.compile(rf"\b{MONTHS}\s+(?:19|20)\d\d\b"),
    re.compile(r"\b(?:19|20)\d\d(?:\s*[-–]\s*(?:19|20)?\d\d)?\b"),     # years and year ranges (2018-2026)
    re.compile(r"\bP\d+\b"),
]


def norm_tok(t):
    return t.replace(",", "").rstrip(".")


def value_forms(v, out):
    if isinstance(v, bool) or v is None:
        return
    if isinstance(v, (int, float)):
        out.add(norm_tok(f"{v:g}"))
        out.add(norm_tok(f"{v:.1f}".rstrip("0").rstrip(".")))
        out.add(norm_tok(f"{v:.2f}"))
        out.add(norm_tok(f"{v:.3f}".rstrip("0").rstrip(".")))
        out.add(str(int(round(v))))
        out.add(str(int(math.floor(v))))
        if abs(v) >= 100000:
            out.add(norm_tok(f"{v / 100000:g}"))
        if v < 0:
            value_forms(-v, out)
    elif isinstance(v, (list, tuple)):
        for x in v:
            value_forms(x, out)
    elif isinstance(v, dict):
        for x in v.values():
            value_forms(x, out)


def evidence(rec):
    """Set of normalised numeric tokens an id can account for: its display, name, basis, unit, caveat, source and value."""
    out = set()
    for f in ("display", "name", "basis", "unit", "caveat", "source", "source_date", "formula"):
        s = rec.get(f)
        if isinstance(s, str):
            for m in NUM_RE.finditer(s):
                out.add(norm_tok(m.group()))
    value_forms(rec.get("value"), out)
    return out


def strip_for_trace(text, cfg):
    """Remove what is not a traceable numeral: {vars}, dates and years, config allow-list spans, and HTML tags."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\{[^}]*\}", " ", text)
    for a in cfg.get("allowNumerals", []):
        text = re.sub(a["re"], " ", text)
    for r in DATE_RES:
        text = r.sub(" ", text)
    return text


def untraced_tokens(text, ids, by, cfg, extra=None):
    """Numerals in `text` that no id in `ids` (nor the `extra` token set) accounts for."""
    ev = set(extra or ())
    for i in ids:
        rec = by.get(i)
        if rec:
            ev |= evidence(rec)
            for j in rec.get("_via", []):
                if j in by:
                    ev |= evidence(by[j])
    bad = []
    for m in NUM_RE.finditer(strip_for_trace(text, cfg)):
        t = norm_tok(m.group())
        if t not in ev and (t.lstrip("0") or "0") not in ev:
            bad.append(m.group())
    return bad


# ---- typography ------------------------------------------------------------------------------------------------
_TAG = re.compile(r"(<[^>]*>)")


def norm_apos(html):
    """C-18: straight apostrophes in TEXT become the typographic one (U+2019). Tags and attributes are untouched."""
    parts = _TAG.split(html)
    for k in range(0, len(parts), 2):
        parts[k] = parts[k].replace("'", "’")
    return "".join(parts)


def plain_apos(s):
    return s.replace("’", "'").replace("‘", "'")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def esc_attr(s):
    return esc(s).replace('"', "&quot;")


def fail(msg):
    raise GenError(msg)


def die(e):
    print("ERROR: " + str(e), file=sys.stderr)
    sys.exit(1)
