"""g1_flow.py: the Game 1 sketch-walk tests of sketch_flow.py (Task 6). Imported and run by sketch_flow.py; `python site/tools/tests/g1_flow.py` runs them alone.

Game 1 is always in commit-on-tap mode: the choices are the tags (cards below 400px) drawn over the art, one tap commits, a walk of about 2.6 s follows (the
purchase lands for 0.6 s, then 2 s of walking) and taps are ignored until she arrives. Tests that need no real walk run under prefers-reduced-motion
(changes are swapped instantly, the same game). Run at 320x568 (touch) and 1440x900 (mouse).

  test_g1_full_run            play every stop to the ending (real motion), no console or page errors, the end text shown, nothing tappable in the room, Walk again shown
  test_cards_fit_320          stop 3: the three cards (320) or tags (1440) have no overlapping rects and sit inside the screen
  test_pay_and_walk_again     Pay hidden at the gate (the tag is the commit); at the end it is "Walk again" and restarts at stop 1 with Tk 17,000
  test_tap_commits            one tap on a tag advances one stop with the choice applied
  test_double_tap             two clicks 100 ms apart advance exactly one stop
  test_keyboard               the tags are reachable by keyboard; Enter and Space each commit
  test_hover_previews         (1440) hovering a tag previews the result in the counter and commits nothing
  test_walk_ignores_taps      a commit while she is walking is ignored; once she arrives the next stop's tags work
  test_back_mid_walk          Back during the purchase/walk lands on the previous stop with the choice kept, tappable at once
  test_word_budget            every g1.s*.line is at most 10 words; every option label 1-4 words before its Tk
"""
import json
import re
import sys

from playwright.sync_api import sync_playwright

import flow_common as F
from flow_common import Page, check

PLAN = {1: "fixed", 2: "cut", 3: "insulin", 4: "none", 5: "none", 6: "lapse", 7: "no"}  # ends at stop 8 with winter = none (a ghost quilt)
TAG = "#game1 .sk-tag"
READY = ("(s) => window.__MW__.getG1Snap().stop === s && !window.__MW__.g1Busy() && (s === 8 ? !document.querySelector('#game1 .g1-end').hidden"
         " : !!document.querySelector('#game1 .sk-tags.is-in .sk-tag'))")


def tag(opt):
    return f"{TAG}[data-opt={opt}]"


def ready(p, stop, timeout=15000):
    p.pg.wait_for_function(READY, arg=stop, timeout=timeout)


def play_to(p, target, plan=PLAN):
    while p.stop() < target:
        s = p.stop()
        ready(p, s)
        p.tap(tag(plan[s]))
        p.pg.wait_for_timeout(150)
        ready(p, p.stop())
        p.pg.wait_for_timeout(350)  # past the view's 300 ms tap lock: the next tap is never swallowed by it
    ready(p, target)


def rects(p, sel):
    return p.pg.evaluate("(s) => Array.from(document.querySelectorAll(s)).map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })", sel)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def run(b, base, vw, vh, touch):
    L = f"{vw}x{vh}"

    # full run with real motion
    p = Page(b, base, vw, vh, touch)
    try:
        play_to(p, 8)
        s = p.snap()
        hits = p.pg.evaluate("document.querySelectorAll('#game1 .sk-hit, #game1 .sk-tag').length")  # the room has nothing to tap
        endtxt = p.pg.inner_text("#game1 .g1-end")
        again = p.pg.locator("#game1 [data-role=pay]")
        counter = p.pg.inner_text("#game1 .g1-money__num")
        line = p.pg.inner_text("#game1 .g1-line")
        over = p.pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        check(f"{L}: test_g1_full_run reached the ending (stop {s['stop']}, ending {s['ending']}, counter {counter!r}, line {line!r}, {hits} tappable items, end text {endtxt!r}, Walk again {again.inner_text()!r})",
              s["stop"] == 8 and hits == 0 and len(endtxt) > 30 and again.is_visible() and counter.startswith("Tk") and line and over <= 0, (s["stop"], hits, counter, line, over))
        check(f"{L}: test_g1_full_run no console or page errors", not p.errs, p.errs[:3])
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_g1_full_run", False, repr(e)[:300])
    p.close()

    # tags / cards at stop 3
    p = Page(b, base, vw, vh, touch, reduced=True)
    try:
        play_to(p, 3)
        r = rects(p, TAG)
        mode = p.pg.evaluate("document.querySelector('#game1 .sk-tags').className")
        clash = [(i, j) for i in range(len(r)) for j in range(i + 1, len(r)) if overlap(r[i], r[j])]
        inside = all(x[0] >= 0 and x[2] <= vw for x in r)
        want = "cards" if vw < 400 else "tags"
        check(f"{L}: test_cards_fit_320 {len(r)} {want} at stop 3, none overlapping, inside the screen ({mode.split()[-1]})",
              len(r) == 3 and not clash and inside and want in mode, (len(r), clash, inside, mode))
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_cards_fit_320", False, repr(e)[:300])
    p.close()

    # Pay hidden at the gate; Walk again at the end
    p = Page(b, base, vw, vh, touch, reduced=True)
    try:
        pay = p.pg.locator("#game1 [data-role=pay]")
        gate_hidden = not pay.is_visible()
        play_to(p, 8)
        label = pay.inner_text()
        shown = pay.is_visible()
        p.tap("#game1 [data-role=pay]")
        p.pg.wait_for_function("() => window.__MW__.getG1Snap().stop === 1", timeout=5000)
        ready(p, 1)
        num = p.pg.inner_text("#game1 .g1-money__num")
        check(f"{L}: test_pay_and_walk_again hidden at the gate, {label!r} at the end, restart gives stop 1 and {num!r}", gate_hidden and shown and label == "Walk again" and num == "Tk 17,000", (gate_hidden, shown, label, num))
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_pay_and_walk_again", False, repr(e)[:300])
    p.close()

    # one tap commits; double tap; keyboard
    p = Page(b, base, vw, vh, touch, reduced=True)
    try:
        play_to(p, 2)
        p.tap(tag("cut"))
        p.pg.wait_for_function("() => window.__MW__.getG1Snap().stop === 3", timeout=5000)
        s = p.snap()
        check(f"{L}: test_tap_commits one tap on the cut tag advances to stop 3 with food = cut (stop {s['stop']}, food {s['choices']['food']})", s["choices"]["food"] == "cut", s["choices"])
        ready(p, 3)
        p.pg.wait_for_timeout(450)  # past the view's 300 ms tap lock after a commit
        # two clicks 100 ms apart on the same tag button: exactly one commit
        p.pg.evaluate("""() => new Promise((res) => {
          const b = document.querySelector('#game1 .sk-tag');
          b.click();
          setTimeout(() => { b.click(); res(); }, 100);
        })""")
        p.pg.wait_for_timeout(400)
        check(f"{L}: test_double_tap two clicks 100 ms apart advance exactly one stop (stop {p.stop()})", p.stop() == 4, p.stop())
        # keyboard: the tags are in the tab order (Shift+Tab from the Back arrow lands on one); Enter, then Space
        for key, want in (("Enter", 5), ("Space", 6)):
            ready(p, p.stop())
            p.pg.wait_for_timeout(350)
            p.pg.locator("#game1 [data-role=back]").focus()
            p.pg.keyboard.press("Shift+Tab")
            on_tag = p.pg.evaluate("() => !!(document.activeElement && document.activeElement.classList.contains('sk-tag'))")
            before = p.stop()
            p.pg.keyboard.press(key)
            p.pg.wait_for_function("(n) => window.__MW__.getG1Snap().stop === n", arg=want, timeout=5000)
            check(f"{L}: test_keyboard Shift+Tab from Back reaches a tag, {key} commits (stop {before} -> {p.stop()})", on_tag and p.stop() == want, (on_tag, before, p.stop()))
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_tap_commits / test_double_tap / test_keyboard", False, repr(e)[:300])
    p.close()

    # hover previews (devices that can hover)
    if not touch:
        p = Page(b, base, vw, vh, touch, reduced=True)
        try:
            play_to(p, 2)
            before = p.pg.inner_text("#game1 .g1-money__num")
            p.pg.locator(tag("cut")).hover()
            p.pg.wait_for_timeout(300)
            pv = p.pg.inner_text("#game1 .g1-money__pv")
            s = p.snap()
            peek = p.pg.evaluate("() => { const e = document.querySelector('#game1 [id=\"bag-groceries\"]'); return !!(e && !e.classList.contains('sk-off')); }")
            check(f"{L}: test_hover_previews hovering 'cut' shows {pv!r} beside {before!r}, groceries in the bag {peek}, nothing committed (stop {s['stop']})",
                  bool(pv) and s["stop"] == 2 and s["choices"]["food"] != "cut" and peek, (pv, s["stop"]))
            p.pg.mouse.move(5, 5)
            p.pg.wait_for_timeout(200)
            check(f"{L}: test_hover_previews the preview clears when the pointer leaves", p.pg.inner_text("#game1 .g1-money__pv") == "")
        except Exception as e:  # noqa: BLE001
            check(f"{L}: test_hover_previews", False, repr(e)[:300])
        p.close()

    # taps during a real walk are ignored; Back mid-walk
    p = Page(b, base, vw, vh, touch)
    try:
        ready(p, 1)
        p.tap(tag("fixed"))
        p.pg.wait_for_timeout(300)
        p.pg.evaluate("window.__MW__.g1().tap('cut')")  # the stop-2 commit while she is still walking
        p.pg.wait_for_timeout(200)
        busy = p.pg.evaluate("window.__MW__.g1Busy()")
        check(f"{L}: test_walk_ignores_taps a commit during the walk is ignored (stop {p.stop()}, busy {busy})", p.stop() == 2 and busy, (p.stop(), busy))
        ready(p, 2)
        p.tap(tag("cut"))
        p.pg.wait_for_function("() => window.__MW__.getG1Snap().stop === 3", timeout=5000)
        check(f"{L}: test_walk_ignores_taps once she arrives the next tap commits (stop {p.stop()})", True)
        p.pg.wait_for_timeout(250)  # still in the purchase/walk
        p.tap("#game1 [data-role=back]")
        p.pg.wait_for_timeout(100)
        s = p.snap()
        ready(p, 2, timeout=4000)  # the tags are back at once, no walk to wait for
        check(f"{L}: test_back_mid_walk lands on stop 2, food still cut, tags tappable at once (stop {s['stop']}, food {s['choices']['food']})", s["stop"] == 2 and s["choices"]["food"] == "cut", s)
        p.tap(tag("enough"))
        p.pg.wait_for_function("() => window.__MW__.getG1Snap().stop === 3", timeout=3000)
        check(f"{L}: test_back_mid_walk the tag after Back commits (food {p.snap()['choices']['food']})", p.snap()["choices"]["food"] == "enough")
        check(f"{L}: no page errors in the walk tests", not p.errs, p.errs[:3])
    except Exception as e:  # noqa: BLE001
        check(f"{L}: test_walk_ignores_taps / test_back_mid_walk", False, repr(e)[:300])
    p.close()


def test_word_budget():
    copy = json.loads((F.SITE.parent / "copy" / "copy.json").read_text(encoding="utf8"))
    lines = {k: v for k, v in copy.items() if re.match(r"^g1\.s\d\.line$", k)}
    long = {k: len(v.split()) for k, v in lines.items() if len(v.split()) > 10}
    check(f"test_word_budget {len(lines)} g1.s*.line keys, each at most 10 words (longest {max(len(v.split()) for v in lines.values())})", len(lines) == 8 and not long, long)
    bad = {}
    for k, v in copy.items():
        if re.match(r"^g1\.opt\.s[1-7]\.", k):
            words = re.split(r",?\s*~?Tk\s", re.sub(r"\{short\}", "Tk 0", v))[0].split()
            if not 1 <= len(words) <= 4:
                bad[k] = v
    check("test_word_budget every option label is 1 to 4 words before its Tk", not bad, bad)
    lbl = [copy.get("g1.counter." + k, "") for k in ("start", "left")]
    check(f"test_word_budget the counter labels are one word each {lbl}", all(len(x.split()) == 1 for x in lbl), lbl)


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
    print(f"g1_flow: {len(F.results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
