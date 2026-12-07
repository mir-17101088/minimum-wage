"""g2_math.py: Game 2 v2 logic and math through the page (Mir, 7 Dec 2026). Playwright, Python, channel="chrome", reduced motion (instant swaps) except test 4.

  1. every_path   EVERY path of reference/owner_paths.csv (9) is played through the cards (one tap commits, Mir 7 Dec). At every stop, the commit moves the money
                  panel to what that option gives; the panel's big figure, its Tk line, the bar's price tick and the four
                  rows equal the oracle (reference/game2_oracle.json, from verified-numbers.json alone) formatted the way the copy says; every card's effect line
                  equals the oracle too; at the gate the verdict title and body are the copy filled from the oracle, the "who paid" rows match its paid_* columns,
                  and the drawn end groups follow the choices. 1440x900 and 320x568.
  2. what_if      at the gate, every "What if" toggle re-renders the verdict and the panel to the toggled path's oracle row, in place (still stop 4).
  3. back         Back from every stop restores the previous stop's panel (its choice undone); Start again resets to the shirt before the raise.
  4. rapid_back   (real motion, both sizes) Back pressed during the card fade and mid-walk, then mashed: always a consistent stop, one slice, no errors.

Run: python site/tools/tests/g2_math.py [--quick]   (--quick: three paths)
"""
import json
import re
import sys

from playwright.sync_api import sync_playwright

import flow_common as F
from flow_common import Page, check

ROOT = F.SITE.parent
COPY = {k: (re.sub(r"(?<=\w)'(?=\w)", "’", v) if isinstance(v, str) else v)
        for k, v in json.loads((ROOT / "copy" / "copy.json").read_text(encoding="utf8")).items()}
OR = json.loads((ROOT / "reference" / "game2_oracle.json").read_text(encoding="utf8"))
PATHS = OR["paths"]
CON = OR["constants"]
BY = {(p["buyer"], p["wage"]): p for p in PATHS}

READY = ("(s) => { const S = window.__MW__.getG2Snap(); return S && S.stop === s && !window.__MW__.g2Busy()"
         " && (s === 4 ? !document.querySelector('#game2 .g2-end').hidden : !!document.querySelector('#game2 .g2-card')); }")
PANEL = """() => {
  const g = document.getElementById('game2'), q = (s) => g.querySelector(s);
  const txt = (r) => (q('[data-role=' + r + ']') || {}).textContent || '';
  const end = q('.g2-end');
  return { stop: window.__MW__.getG2Snap().stop, num: txt('readout'), tk: txt('panel-tk'), head: txt('panel-head'), tick: txt('bar-tickv'),
    price: txt('row-price'), other: txt('row-other'), wages: txt('row-wages'), kept: txt('row-kept'), keptLabel: txt('row-kept-label'),
    loss: q('[data-role=readout]').classList.contains('is-loss'),
    cards: Array.from(g.querySelectorAll('.g2-card')).map((c) => [c.getAttribute('data-opt'), c.querySelector('.g2-card__eff').textContent]),
    confirm: g.querySelectorAll('.g2-go').length,
    title: end.hidden ? '' : q('.g2-end__title').textContent, body: end.hidden ? '' : q('.g2-end__body').textContent,
    paid: end.hidden ? [] : Array.from(g.querySelectorAll('.g2-paid__row')).map((r) => [r.getAttribute('data-who'), r.querySelector('.g2-paid__v').textContent]),
    shown: Array.from(g.querySelectorAll('.sk-slice .sk-st')).filter((e) => !e.classList.contains('sk-off')).map((e) => e.getAttribute('data-sk-id') || e.id).sort(),
    slices: g.querySelectorAll('.sk-slice').length };
}"""


def fill(key, **v):
    out = COPY[key]
    for k, x in v.items():
        out = out.replace("{" + k + "}", str(x))
    return out


def tk(n):
    return "Tk " + f"{int(round(n)):,}"


def cents(v):
    return "~" + str(int(abs(v) + 0.5)) + "¢"


def usd(c):
    return f"${c / 100:.2f}"


def expect_panel(price, wages):
    kept = price - CON["other_c"] - wages
    loss = kept < -0.5
    ktk = int(abs(kept) * CON["tk_per_usd"] / 100 + 0.5)
    return {"num": cents(kept), "kept": cents(kept), "price": usd(price), "other": "~" + usd(CON["other_c"]), "wages": cents(wages), "tick": usd(price),
            "tk": fill("g2.panel.tk.loss" if loss else "g2.panel.tk", tk=tk(ktk)), "head": COPY["g2.panel.head.loses" if loss else "g2.panel.head.keeps"],
            "keptLabel": COPY["g2.panel.loses" if loss else "g2.panel.keeps"], "loss": loss}


def same_panel(got, want):
    return {k: (got[k], v) for k, v in want.items() if got[k] != v}


def card_effect(stop, opt, buyer):
    if stop == 1:
        return fill("g2.opt.go.sub", c=cents(CON["raise_c"]))
    row = BY[(opt, "w17000")] if stop == 2 else BY[(buyer, opt)]
    return fill("g2.eff.loses" if row["loss"] else "g2.eff.keeps", c=cents(row["kept_c"]))


def end_text(row):
    e = row["ending"]
    key = f"g2.end.{e}.body" + (f".{row['buyer']}" if e == "workers" else "")
    lakh = str(round(row["lakh"] * 10) / 10).removesuffix(".0")
    body = COPY[key]
    for k, v in {"kept": cents(row["kept_c"]), "before": cents(CON["kept_before_c"]), "short": tk(row["short_living"]),
                 "raise": tk(row["short_law"]) if e == "workers" else cents(CON["raise_c"]), "lakh": lakh, "even": usd(CON["break_even_c"])}.items():
        body = body.replace("{" + k + "}", v)
    return COPY[f"g2.end.{e}.title"], body


def expect_paid(row):
    pb, pk = row["paid_buyer"], row["paid_kabir"]
    b = fill("g2.paid.buyer.more", c=cents(pb)) if pb >= 0.5 else fill("g2.paid.buyer.back", c=cents(pb)) if pb <= -0.5 else COPY["g2.paid.buyer.none"]
    k = fill("g2.paid.kabir.gave", c=cents(pk)) if pk >= 0.5 else fill("g2.paid.kabir.gained", c=cents(pk)) if pk <= -0.5 else COPY["g2.paid.kabir.none"]
    w = fill("g2.paid.workers.lost", tk=tk(row["short_law"])) if row["paid_workers"] else fill("g2.paid.workers.got", tk=tk(row["worker_tk"]))
    return [["buyer", b], ["kabir", k], ["workers", w]]


def end_groups(row):
    g = ["end-payroll-ask" if row["wage"] == "w12500" else "end-payroll-absorb", {"yes": "end-buyer-hold", "no": "end-buyer-keep", "cut": "end-buyer-cut"}[row["buyer"]]]
    g += {"w17000": ["end-gate-law"], "w25166": ["end-gate-alone"]}.get(row["wage"], [])
    return sorted(g)


def ready(p, s):
    p.pg.wait_for_function(READY, arg=s, timeout=15000)


def tap_card(p, opt):
    """One tap on a card commits it (no confirm step): wait for the next stop and past the controller's 300 ms tap lock."""
    s = p.stop()
    p.tap(f"#game2 .g2-card[data-opt={opt}]")
    p.pg.wait_for_function("(s) => window.__MW__.getG2Snap().stop > s", arg=s, timeout=5000)
    ready(p, s + 1)
    p.pg.wait_for_timeout(330)


def every_path(b, base, vw, vh, touch, paths):
    L = f"{vw}x{vh}"
    p = Page(b, base, vw, vh, touch, game="g2", reduced=True)
    ready(p, 1)
    st = p.pg.evaluate(PANEL)
    check(f"{L}: the shirt before the raise (stop 1)", not same_panel(st, expect_panel(CON["fob_c"], CON["wages_c"]["w12500"])) and st["confirm"] == 0,
          same_panel(st, expect_panel(CON["fob_c"], CON["wages_c"]["w12500"])))
    for n, row in enumerate(paths):
        if n:
            p.tap("#game2 .g2-again")
            ready(p, 1)
            p.pg.wait_for_timeout(330)
        buyer, wage = row["buyer"], row["wage"]
        bad = []
        for stop, opt in ((1, "go"), (2, buyer), (3, wage)):
            st = p.pg.evaluate(PANEL)
            eff = {o: e for o, e in st["cards"]}
            for o in eff:
                if eff[o] != card_effect(stop, o, buyer):
                    bad.append(("card", stop, o, eff[o], card_effect(stop, o, buyer)))
            want = expect_panel(CON["price_c"][buyer] if stop >= 2 else CON["fob_c"], CON["wages_c"][wage] if stop == 3 else CON["wages_c"]["w17000"])
            tap_card(p, opt)
            st = p.pg.evaluate(PANEL)
            if same_panel(st, want):
                bad.append(("commit", stop, opt, same_panel(st, want)))
        st = p.pg.evaluate(PANEL)
        title, body = end_text(row)
        if st["title"] != title or st["body"] != body:
            bad.append(("verdict", st["title"], st["body"], title, body))
        if st["paid"] != expect_paid(row):
            bad.append(("paid", st["paid"], expect_paid(row)))
        ends = sorted(x for x in st["shown"] if x.startswith("end-"))
        if ends != end_groups(row):
            bad.append(("end groups", ends, end_groups(row)))
        if st["slices"] != 1:
            bad.append(("slices", st["slices"]))
        check(f"{L}: path {row['path']} ({row['ending']}, kept {cents(row['kept_c'])}{' loss' if row['loss'] else ''})", not bad, bad[:3])
    check(f"{L}: no console or page errors over {len(paths)} paths", not p.errs, p.errs[:3])
    return p


def what_if(p, L):
    """From the gate of the last path: every toggle lands on the toggled row's panel and verdict."""
    bad = []
    snap = p.snap()
    buyer, wage = snap["choices"]["buyer"], snap["choices"]["wage"]
    for key, vals in (("buyer", ("yes", "no", "cut")), ("wage", ("w12500", "w17000", "w25166"))):
        for v in vals:
            p.tap(f"#game2 .g2-whatif__b[data-k={key}][data-v={v}]")
            p.pg.wait_for_timeout(120)
            if key == "buyer":
                buyer = v
            else:
                wage = v
            row = BY[(buyer, wage)]
            st = p.pg.evaluate(PANEL)
            title, body = end_text(row)
            want = expect_panel(row["price_c"], row["wages_c"])
            if st["stop"] != 4 or same_panel(st, want) or st["title"] != title or st["body"] != body or st["paid"] != expect_paid(row):
                bad.append((key, v, st["stop"], same_panel(st, want), st["title"]))
            pressed = p.pg.evaluate("(k) => Array.from(document.querySelectorAll('#game2 .g2-whatif__b[data-k=' + k + '][aria-pressed=true]')).map((b) => b.getAttribute('data-v'))", key)
            if pressed != [v]:
                bad.append(("pressed", key, pressed))
    check(f"{L}: every 'What if' toggle re-renders the verdict and the panel in place", not bad, bad[:3])


def back_and_again(p, L):
    bad = []
    p.tap("#game2 .g2-again")
    ready(p, 1)
    p.pg.wait_for_timeout(330)
    tap_card(p, "go")
    tap_card(p, "cut")
    tap_card(p, "w25166")
    for to, want in ((3, expect_panel(CON["price_c"]["cut"], CON["wages_c"]["w17000"])), (2, expect_panel(CON["fob_c"], CON["wages_c"]["w17000"])),
                     (1, expect_panel(CON["fob_c"], CON["wages_c"]["w12500"]))):
        p.tap("#game2 .g2-back")
        ready(p, to)
        p.pg.wait_for_timeout(120)
        st = p.pg.evaluate(PANEL)
        if same_panel(st, want) or to in p.snap()["committed"]:
            bad.append((to, same_panel(st, want), p.snap()["committed"]))
    check(f"{L}: Back from every stop restores that stop's shirt with its choice undone", not bad, bad)
    p.pg.wait_for_timeout(330)
    tap_card(p, "go")
    tap_card(p, "yes")
    tap_card(p, "w12500")
    p.tap("#game2 .g2-again")
    ready(p, 1)
    st = p.pg.evaluate(PANEL)
    check(f"{L}: Start again resets to the shirt before the raise", not same_panel(st, expect_panel(CON["fob_c"], CON["wages_c"]["w12500"])) and p.snap()["committed"] == [],
          same_panel(st, expect_panel(CON["fob_c"], CON["wages_c"]["w12500"])))


def rapid_back(b, base, vw, vh, touch):
    L = f"{vw}x{vh}"
    p = Page(b, base, vw, vh, touch, game="g2")
    ready(p, 1)
    p.pg.wait_for_timeout(330)
    p.tap("#game2 .g2-card[data-opt=go]")
    p.pg.wait_for_timeout(150)  # in the card fade
    p.tap("#game2 .g2-back")
    ready(p, 1)
    s1 = p.pg.evaluate(PANEL)
    p.pg.wait_for_timeout(330)
    p.tap("#game2 .g2-card[data-opt=go]")
    p.pg.wait_for_timeout(1200)  # mid-walk
    p.tap("#game2 .g2-back")
    for _ in range(4):
        p.pg.evaluate("document.querySelector('#game2 .g2-back').click()")
        p.pg.wait_for_timeout(40)
    p.pg.wait_for_function("() => !window.__MW__.g2Busy()", timeout=15000)
    p.pg.wait_for_timeout(400)
    st = p.pg.evaluate(PANEL)
    ok = st["stop"] == 1 and st["slices"] == 1 and s1["stop"] == 1 and len(st["cards"]) == 1
    check(f"{L}: Back in the fade and mid-walk, then mashed: stop 1, one slice, the card ready", ok, (st["stop"], st["slices"], st["cards"]))
    check(f"{L}: no console or page errors with real motion", not p.errs, p.errs[:3])
    p.close()


def main():
    quick = "--quick" in sys.argv
    paths = [BY[("no", "w17000")], BY[("yes", "w12500")], BY[("cut", "w25166")]] if quick else PATHS
    srv, port = F.serve()
    base = f"http://127.0.0.1:{port}"
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True, args=["--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        for vw, vh, touch in F.VIEWPORTS:
            L = f"{vw}x{vh}"
            p = every_path(b, base, vw, vh, touch, paths)
            what_if(p, L)
            back_and_again(p, L)
            p.close()
            rapid_back(b, base, vw, vh, touch)
        b.close()
    srv.shutdown()
    bad = F.results.count(False)
    print(f"g2_math: {len(F.results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
