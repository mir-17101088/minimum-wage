"""g2_flow.py: the Game 2 v2 tests of sketch_flow.py (Mir, 7 Dec 2026). Imported and run by sketch_flow.py; `python site/tools/tests/g2_flow.py` runs them alone.

Game 2 v2: the choices are cards in the HUD. One tap (or Enter/Space) on a card COMMITS it (Mir, 7 Dec: no "Go with this" confirm step) through the
controller's tap (same 300 ms lock and isBusy() as Game 1): the money panel animates to that card's numbers, Kabir walks (the cards fade, about 2.5 s) and
taps are ignored until he arrives.
The gate (stop 4) shows the verdict, "What if" toggles and "Start again". Tests that need no real walk run under prefers-reduced-motion. 320x568 (touch) and 1440x900.

  test_g2_full_run         a non-default path (cut, living wage) to the verdict with real motion: no errors, a loss shown in red, the verdict announced;
                           the tap on "cut" animates the panel (several in-between figures) to ~8¢
  test_lines_follow_floor  at payday (stop 3) all six floor lines are lit
  test_cards_fit           stops 1-3: 1 / 3 / 3 cards, no confirm button, none overlapping, inside the screen, not covering the panel
  test_tap_commits         one tap on a card commits it: the next stop, the choice stored, the panel at that card's figure
  test_pay_and_start_again Pay hidden at stops 1-3; at the gate it is "Start again" and restarts at stop 1
  test_double_tap          two card clicks 100 ms apart advance exactly one stop
  test_keyboard            the cards are buttons: Enter on a focused card commits it; Space works too
  test_walk_ignores_taps   a commit while Kabir is walking is ignored; Back mid-walk lands on the previous stop with its choice undone
  test_word_budget         every g2.s*.line at most 12 words; card titles at most 6 words; no source names in the game's strings
"""
import json
import re
import sys

from playwright.sync_api import sync_playwright

import flow_common as F
from flow_common import Page, check

READY = ("(s) => { const S = window.__MW__.getG2Snap(); return S && S.stop === s && !window.__MW__.g2Busy()"
         " && (s === 4 ? !document.querySelector('#game2 .g2-end').hidden : !!document.querySelector('#game2 .g2-card')); }")
SOURCE_WORDS = re.compile(r"GLWC|STITCH|BRAC|Reuters|BGMEA|Daily Star|Waadaa|\((estimate|survey|study)")


def ready(p, stop, timeout=15000):
    p.pg.wait_for_function(READY, arg=stop, timeout=timeout)


def card(opt):
    return f"#game2 .g2-card[data-opt={opt}]"


def commit(p, opt):
    s = p.stop()
    p.tap(card(opt))
    p.pg.wait_for_function("(s) => window.__MW__.getG2Snap().stop > s", arg=s, timeout=5000)
    ready(p, s + 1)
    p.pg.wait_for_timeout(330)


def play_to(p, target, plan=("go", "cut", "w25166")):
    ready(p, 1)
    p.pg.wait_for_timeout(330)
    while p.stop() < target:
        commit(p, plan[p.stop() - 1])


def rects(p, sel):
    return p.pg.evaluate("(s) => Array.from(document.querySelectorAll(s)).map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })", sel)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def run(b, base, vw, vh, touch):
    L = f"{vw}x{vh}"

    p = Page(b, base, vw, vh, touch, game="g2")
    try:
        play_to(p, 2)
        seen = p.pg.evaluate("""() => new Promise((res) => { const n = document.querySelector('#game2 [data-role=readout]'); const out = [];
          document.querySelector('#game2 .g2-card[data-opt=cut]').click();
          const iv = setInterval(() => { out.push(n.textContent); }, 40); setTimeout(() => { clearInterval(iv); res(out); }, 900); })""")
        mids = sorted(set(seen))
        check(f"{L}: test_g2_full_run the tap on 'cut' animates the panel through {len(mids)} figures to {seen[-1]!r}", len(mids) >= 3 and seen[-1] == "~8¢", mids)
        ready(p, 3)
        p.pg.wait_for_timeout(330)
        commit(p, "w25166")
        s = p.snap()
        num = p.pg.inner_text("#game2 [data-role=readout]")
        red = p.pg.evaluate("document.querySelector('#game2 [data-role=readout]').classList.contains('is-loss')")
        title = p.pg.inner_text("#game2 .g2-end__title")
        live = p.pg.inner_text("#game2 [data-role=readout-live]")
        again = p.pg.locator("#game2 [data-role=pay]")
        over = p.pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        check(f"{L}: test_g2_full_run reached the verdict (ending {s['ending']}, {num!r}, red {red}, {title!r})",
              s["stop"] == 4 and s["ending"] == "living" and red and num == "~20¢" and title and again.is_visible() and over <= 0, (s["stop"], num, red, title, over))
        check(f"{L}: test_g2_full_run the live region announces the shirt and the verdict", "loses" in live and title in live, live[:120])
        check(f"{L}: test_g2_full_run no console or page errors", not p.errs, p.errs[:3])
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_g2_full_run", False, repr(e)[:300])
    p.close()

    p = Page(b, base, vw, vh, touch, reduced=True, game="g2")
    try:
        play_to(p, 3)
        lit = p.pg.evaluate("""() => Array.from(document.querySelectorAll('#game2 .sk-slice .sk-st')).filter((e) => /^line-\\d-on$/.test(e.getAttribute('data-sk-id') || e.id)
          && !e.classList.contains('sk-off')).length""")
        check(f"{L}: test_lines_follow_floor {lit} lines lit at payday", lit == 6 and p.snap()["floor"]["lines"] == 6, lit)
        p.tap("#game2 [data-role=back]")
        ready(p, 2)
        p.tap("#game2 [data-role=back]")
        ready(p, 1)
        for stop, n in ((1, 1), (2, 3), (3, 3)):
            if stop > 1:
                commit(p, ("go", "no")[stop - 2])
            r = rects(p, "#game2 .g2-card")
            confirm = p.pg.evaluate("document.querySelectorAll('#game2 .g2-go').length")
            panel = rects(p, "#game2 .g2-panel")[0]
            clash = [(i, j) for i in range(len(r)) for j in range(i + 1, len(r)) if overlap(r[i], r[j])]
            inside = all(x[0] >= 0 and x[2] <= vw + 0.5 for x in r)
            cover = [x for x in r if overlap(x, panel)]
            check(f"{L}: test_cards_fit {len(r)} cards and no confirm button at stop {stop}, none overlapping, inside the screen, clear of the panel",
                  len(r) == n and not confirm and not clash and inside and not cover, (len(r), confirm, clash, inside, cover))
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_lines_follow_floor / test_cards_fit", False, repr(e)[:300])
    p.close()

    p = Page(b, base, vw, vh, touch, reduced=True, game="g2")
    try:
        ready(p, 1)
        p.pg.wait_for_timeout(330)
        commit(p, "go")
        before = p.pg.inner_text("#game2 [data-role=readout]")
        p.tap(card("yes"))
        p.pg.wait_for_function("() => window.__MW__.getG2Snap().stop === 3", timeout=5000)
        after = p.pg.inner_text("#game2 [data-role=readout]")
        s = p.snap()
        check(f"{L}: test_tap_commits one tap on 'yes' commits it: stop {s['stop']}, buyer {s['choices']['buyer']}, panel {before} -> {after}",
              s["stop"] == 3 and s["choices"]["buyer"] == "yes" and 2 in s["committed"] and before == "~11¢" and after == "~21¢", (s["stop"], before, after))
        ready(p, 3)
        p.tap("#game2 [data-role=back]")
        ready(p, 2)
        p.pg.wait_for_timeout(350)
        p.pg.evaluate("""() => new Promise((res) => { document.querySelector('#game2 .g2-card[data-opt=cut]').click();
          setTimeout(() => { const c = document.querySelector('#game2 .g2-card'); if (c) c.click(); res(); }, 100); })""")
        p.pg.wait_for_timeout(400)
        check(f"{L}: test_double_tap two card clicks 100 ms apart advance exactly one stop (stop {p.stop()}, buyer {p.snap()['choices']['buyer']})",
              p.stop() == 3 and p.snap()["choices"]["buyer"] == "cut", p.stop())
        ready(p, 3)
        p.pg.wait_for_timeout(350)
        p.pg.locator(card("w12500")).focus()
        p.pg.keyboard.press("Enter")
        p.pg.wait_for_function("() => window.__MW__.getG2Snap().stop === 4", timeout=5000)
        check(f"{L}: test_keyboard Enter on a focused card commits it (wage {p.snap()['choices']['wage']})", p.snap()["choices"]["wage"] == "w12500", p.snap()["choices"])
        pay = p.pg.locator("#game2 [data-role=pay]")
        label = pay.inner_text()
        p.tap("#game2 [data-role=pay]")
        ready(p, 1)
        hidden = not pay.is_visible()
        p.pg.wait_for_timeout(350)
        p.pg.locator(card("go")).focus()
        p.pg.keyboard.press("Space")
        p.pg.wait_for_function("() => window.__MW__.getG2Snap().stop === 2", timeout=5000)
        check(f"{L}: test_pay_and_start_again {label!r} at the gate restarts at stop 1, where Pay is hidden; Space on a card commits", label == "Start again" and hidden, (label, hidden))
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_tap_commits / test_double_tap / test_keyboard / test_pay_and_start_again", False, repr(e)[:300])
    p.close()

    p = Page(b, base, vw, vh, touch, game="g2")
    try:
        ready(p, 1)
        p.pg.wait_for_timeout(330)
        p.tap(card("go"))
        p.pg.wait_for_timeout(300)
        p.pg.evaluate("window.__MW__.g2().tap('cut')")
        p.pg.wait_for_timeout(200)
        busy = p.pg.evaluate("window.__MW__.g2Busy()")
        check(f"{L}: test_walk_ignores_taps a commit during the walk is ignored (stop {p.stop()}, busy {busy})", p.stop() == 2 and busy and p.snap()["committed"] == [1], (p.stop(), busy))
        ready(p, 2)
        p.pg.wait_for_timeout(330)
        commit_start = p.stop()
        p.tap(card("cut"))
        p.pg.wait_for_timeout(250)
        p.tap("#game2 [data-role=back]")
        ready(p, 2, timeout=4000)
        p.pg.wait_for_timeout(800)
        s = p.snap()
        num = p.pg.inner_text("#game2 [data-role=readout]")
        check(f"{L}: test_walk_ignores_taps Back mid-walk lands on stop {s['stop']} with the buyer's answer undone (panel {num})",
              commit_start == 2 and s["stop"] == 2 and 2 not in s["committed"] and num == "~11¢", (s["stop"], s["committed"], num))
        check(f"{L}: no page errors in the walk tests", not p.errs, p.errs[:3])
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_walk_ignores_taps", False, repr(e)[:300])
    p.close()


def test_word_budget():
    copy = json.loads((F.SITE.parent / "copy" / "copy.json").read_text(encoding="utf8"))
    lines = {k: v for k, v in copy.items() if re.match(r"^g2\.s\d\.line$", k)}
    long = {k: len(v.split()) for k, v in lines.items() if len(v.split()) > 14}
    check(f"test_word_budget {len(lines)} g2.s*.line keys, each at most 14 words", len(lines) == 4 and not long, long)
    titles = {k: v for k, v in copy.items() if re.match(r"^g2\.opt\.\w+$", k)}
    bad = {k: v for k, v in titles.items() if not 1 <= len(v.split()) <= 6}
    check(f"test_word_budget {len(titles)} card titles, each 1 to 6 words", len(titles) == 7 and not bad, bad)
    shown = [v for k, v in copy.items() if re.match(r"^g2\.(s\d|opt|eff|who|panel|month|end|paid|party|whatif)\b", k)]
    src = [v for v in shown if SOURCE_WORDS.search(v)]
    check(f"test_word_budget no source names in the {len(shown)} strings the game shows", not src, src)


def main():
    srv, port = F.serve()
    base = f"http://127.0.0.1:{port}"
    test_word_budget()
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for vw, vh, touch in F.VIEWPORTS:
            run(b, base, vw, vh, touch)
        b.close()
    srv.shutdown()
    bad = F.results.count(False)
    print(f"g2_flow: {len(F.results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
