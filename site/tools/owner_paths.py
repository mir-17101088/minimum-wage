#!/usr/bin/env python3
"""owner_paths.py: the Game 2 v2 oracle, computed from data/verified-numbers.json ids alone (independent of gen.py and the JS core).

Writes reference/game2_oracle.json and reference/owner_paths.csv (9 paths: buyer yes|no|cut x wage w12500|w17000|w25166).
  python site/tools/owner_paths.py            write both files
  python site/tools/owner_paths.py --check    compare with the files on disk, write nothing (exit 1 on a difference)

The model (Mir, 7 Dec 2026; lab/g2-v2/PLAN.md section 4), US cents per shirt:
  price  = fob_tee (no) | fob_tee + bgmea_10c (yes, illustrative) | fob_tee - buyer_cut_3c (cut)
  wages  = owner_ladder_M2lo_{12500,17000,25166}.labour_c  (BGMEA's 12% labour share at Tk 12,500, scaled by the wage)
  kept0  = margin_2024 % x fob_tee  (a factory like Kabir's before the raise; an estimate)
  other  = fob_tee - wages(12500) - kept0  (materials and running costs, held fixed)
  kept   = price - other - wages
"""
import csv
import io
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
VN = ROOT / "data" / "verified-numbers.json"
ORACLE = ROOT / "reference" / "game2_oracle.json"
CSV = ROOT / "reference" / "owner_paths.csv"


def r5(x):
    return math.floor(x * 100000 + 0.5) / 100000


def num(x):
    return int(x) if isinstance(x, float) and x.is_integer() else x


def build():
    vn = json.loads(VN.read_text(encoding="utf8"))
    by = {n["id"]: n["value"] for n in vn["numbers"]}
    rate = vn["meta"]["exchange_rate"]["value"]
    fob = round(by["fob_tee"] * 100)
    price = {"yes": fob + by["bgmea_10c"], "no": fob, "cut": fob - by["buyer_cut_3c"]}
    wage_c = {f"w{w}": by[f"owner_ladder_M2lo_{w}"]["labour_c"] for w in (12500, 17000, 25166)}
    wage_tk = {"w12500": by["wage_old"], "w17000": by["wage_g4"], "w25166": by["glwc_sat"]}
    kept0 = r5(by["margin_2024"] / 100 * fob)
    other = r5(fob - wage_c["w12500"] - kept0)
    raise_c = r5(wage_c["w17000"] - wage_c["w12500"])
    workers = round(by["factory300_min"] / by["raise_g4"])
    lakh = {"w12500": 0, "w17000": r5(by["factory300_min"] / 100000), "w25166": r5(workers * (by["glwc_sat"] - by["wage_old"]) / 100000)}
    ceo = sorted(abs(r5(p / 100 * fob - raise_c)) for p in by["margin_ceo"])

    def ending(b, w):
        if w == "w12500":
            return "workers"
        if w == "w25166":
            return "living"
        return {"yes": "shared", "no": "kabir", "cut": "twice"}[b]

    paths = []
    for b in ("yes", "no", "cut"):
        for w in ("w12500", "w17000", "w25166"):
            kept = r5(price[b] - other - wage_c[w])
            paths.append({
                "path": f"go-{b}-{w}", "buyer": b, "wage": w,
                "price_c": num(price[b]), "wages_c": num(wage_c[w]), "other_c": other, "kept_c": kept,
                "kept_round": int(math.floor(abs(kept) + 0.5)), "kept_tk": int(math.floor(abs(kept) * rate / 100 + 0.5)), "loss": kept < 0,
                "paid_buyer": num(r5(price[b] - fob)), "paid_kabir": r5(kept0 - kept), "paid_workers": raise_c if w == "w12500" else 0,
                "worker_tk": wage_tk[w], "short_law": by["raise_g4"] if w == "w12500" else 0, "short_living": max(0, by["glwc_sat"] - wage_tk[w]),
                "lakh": num(lakh[w]), "ending": ending(b, w),
                "events_s1": "raise|arrive", "events_s2": ("arrive" if b == "no" else "price-move|arrive"), "events_s3": "payday|ending",
            })
    oracle = {
        "meta": {
            "spec": "Game 2 v2 (Mir, 7 Dec 2026): lab/g2-v2/PLAN.md", "generated_by": "site/tools/owner_paths.py",
            "numbers_from": "data/verified-numbers.json (ids: fob_tee, bgmea_10c, buyer_cut_3c, owner_ladder_M2lo_12500/17000/25166, wage_old, wage_g4, glwc_sat, margin_2024, margin_ceo, factory300_min, raise_g4, meta.exchange_rate)",
            "units": "US cents per shirt; kept_round and kept_tk are the displayed whole cents and Tk (half up) of |kept|; lakh is Tk lakh a month for the factory",
            "path_count": len(paths), "default_path": "go-no-w17000",
            "stops": ["raise", "buyer", "payday", "end"], "options": {"1": ["go"], "2": ["yes", "no", "cut"], "3": ["w12500", "w17000", "w25166"], "4": ["again"]},
        },
        "constants": {"fob_c": fob, "kept_before_c": kept0, "other_c": other, "raise_c": raise_c, "workers": workers, "tk_per_usd": rate,
                      "ceo_loss_c": ceo, "break_even_c": r5(other + wage_c["w25166"]), "price_c": {k: num(v) for k, v in price.items()}, "wages_c": wage_c},
        "paths": paths,
    }
    js = json.dumps(oracle, indent=1, ensure_ascii=False) + "\n"
    buf = io.StringIO()
    wr = csv.DictWriter(buf, fieldnames=list(paths[0].keys()), lineterminator="\n")
    wr.writeheader()
    for p in paths:
        wr.writerow(p)
    return js, buf.getvalue()


def main():
    js, cs = build()
    if "--check" in sys.argv:
        bad = [p.name for p, t in ((ORACLE, js), (CSV, cs)) if not p.exists() or p.read_text(encoding="utf8") != t]
        print("owner_paths --check: " + ("OK" if not bad else "differs: " + ", ".join(bad)))
        sys.exit(1 if bad else 0)
    ORACLE.write_text(js, encoding="utf8", newline="\n")
    CSV.write_text(cs, encoding="utf8", newline="\n")
    print(f"wrote {ORACLE.relative_to(ROOT)} and {CSV.relative_to(ROOT)} (9 paths)")


if __name__ == "__main__":
    main()
