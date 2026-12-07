#!/usr/bin/env python3
"""sketch_flow.py: Playwright (Python, channel="chrome") tests of the sketch games' commit-on-tap flow.

  python site/tools/tests/sketch_flow.py

Both games are sketch walks: the choices are the tags (cards below 400px) drawn over the art, the shared controller (createGameView) always runs in commit-on-tap
mode, one tap commits, and isBusy() is the scene's real walk. At 320x568 (touch, taps) and 1440x900 (mouse, clicks):
  1. Game 1 (Task 6, tools/tests/g1_flow.py): test_g1_full_run, test_cards_fit_320, test_word_budget and the walk, tap, keyboard, hover and Back tests are listed there.
  2. Game 2 (Task 7, tools/tests/g2_flow.py): test_g2_full_run, test_lines_follow_floor, test_cards_fit_320, test_word_budget and the same walk, tap, keyboard, hover and
     Back tests, listed there.
The controller tests that used Game 2's old option buttons (?tap=1, ?busy=<ms> QA switches: test_default_tap_previews, test_pay_visibility, the 900 ms busy stand-in) are
gone with those buttons: the options are tags now, and the real walk is the busy state. Their commit-on-tap assertions (tap commits, double tap, lock, keyboard, hover,
taps ignored in a walk, Back mid-walk) live in g1_flow.py and g2_flow.py.
"""
import sys

from playwright.sync_api import sync_playwright

import flow_common as F
import g1_flow
import g2_flow


def main():
    srv, port = F.serve()
    base = f"http://127.0.0.1:{port}"
    g1_flow.test_word_budget()
    g2_flow.test_word_budget()
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for vw, vh, touch in F.VIEWPORTS:
            g1_flow.run(b, base, vw, vh, touch)
            g2_flow.run(b, base, vw, vh, touch)
        b.close()
    srv.shutdown()
    bad = F.results.count(False)
    print(f"sketch_flow: {len(F.results) - bad} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
