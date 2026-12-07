"""g1_math.py: Game 1 logic and math through the page (Task 6, fix round 1, Mir's note D). Playwright, Python, channel="chrome", reduced motion (instant swaps) except test 4.

  1. every_path   EVERY path of reference/game_paths.csv (194) is played through the tags. After each commit the counter, its label, the red/borrowed label and the
                  warmth equal what the core's snapshot says (and the oracle frame of reference/game1_steps.json and the CSV's bal_sN / readout_sN); at the end the
                  end text is the copy template filled with the CSV's numbers (ending, borrowed, owed, short, left, total, went_without). 1440x900, plus 320x568 on a sample.
  2. back         from every stop of a sample of paths: Back restores the previous stop's counter, flag, choices, bag, notes and line exactly.
  3. walk_again   "Walk again" from every ending resets to stop 1, Tk 17,000, empty bag; a second full play equals the first (and a fresh page).
  4. rapid_back   (real motion, 1440x900) Back pressed during the purchase hold and mid-walk, then mashed: always a consistent, tappable stop, one slice, no errors.

Run: python site/tools/tests/g1_math.py [--quick] [--only=path1,path2]   (--quick: a sample of paths for a fast check). Workers (4): one Chromium each, one shared static server.
"""
import csv
import json
import multiprocessing as mp
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

import flow_common as F
from flow_common import Page

ROOT = F.SITE.parent
OPT_ORDER = ["food", "father", "school", "winter", "phone", "loan"]  # the option choosen at stops 2..7
COPY = {k: (re.sub(r"(?<=\w)'(?=\w)", "’", v) if isinstance(v, str) else v)  # gen.py prints apostrophes between letters as the curly one
        for k, v in json.loads((ROOT / "copy" / "copy.json").read_text(encoding="utf8")).items()}
STEPS = json.loads((ROOT / "reference" / "game1_steps.json").read_text(encoding="utf8"))["rows"]
ROWS = list(csv.DictReader(open(ROOT / "reference" / "game_paths.csv", encoding="utf8")))

READY = ("(s) => window.__MW__.getG1Snap().stop === s && !window.__MW__.g1Busy() && (s === 8 ? !document.querySelector('#game1 .g1-end').hidden"
         " : !!document.querySelector('#game1 .sk-tags.is-in .sk-tag'))")
STATE = """() => {
  const g = document.getElementById('game1');
  const key = (e) => e.getAttribute('data-sk-id') || e.id;
  const shown = Array.from(g.querySelectorAll('.sk-slice .sk-st')).filter((e) => !e.classList.contains('sk-off') && !e.classList.contains('sk-peek')).map(key).sort();
  const gone = Array.from(g.querySelectorAll('.sk-slice [id^="note-"]')).filter((e) => e.classList.contains('sk-note-gone')).map(key).sort();
  const flag = g.querySelector('.g1-money__flag'), num = g.querySelector('.g1-money__num'), line = g.querySelector('.g1-line'), end = g.querySelector('.g1-end');
  const s = window.__MW__.getG1Snap();
  return { stop: s.stop, choices: s.choices, shown, gone, slices: g.querySelectorAll('.sk-slice').length, num: num.textContent, label: g.querySelector('.g1-money__label').textContent,
    flag: flag.classList.contains('is-on') ? flag.textContent : '', warm: num.getAttribute('data-warm'), line: line.textContent, lineAway: line.classList.contains('is-away'),
    end: end.hidden ? '' : end.innerText, endAway: end.classList.contains('is-away'), ro: s.readout, money: s.money, ending: s.ending };
}"""


def tk(n):
    return "Tk " + format(round(abs(n)), ",")


def fill(key, **v):
    out = COPY[key]
    for k, x in v.items():
        out = out.replace("{" + k + "}", tk(x) if isinstance(x, (int, float)) else str(x))
    return out


def expect_counter(ro):
    """What the counter shows for a core readout: (number text, label, red label, warmth)."""
    i, v = ro["id"], ro["vars"]
    if i == "bal.start":
        return tk(v["wage"]), COPY["g1.counter.start"], "", "none"
    left = v.get("left", 0) if i == "bal.left" else 0
    flag = fill("g1.flag.short", short=v["short"]) if i == "bal.short" else fill("bal.borrowed", owed=v["owed"]) if i == "bal.borrowed" else ""
    warm = "full" if left <= 1000 else "none" if left >= 3000 else "some"
    return tk(left), COPY["g1.counter.left"], flag, warm


def expect_end(row):
    e = row["ending"]
    line = fill("end." + e, borrowed=int(row["borrowed"]), owed=int(row["owed"]), short=int(row["short"]), left=int(row["left_over"]), total=int(row["total_cost"]))
    if e == "E4" and int(row["left_over"]) > 0:
        line += " " + fill("end.E4_food", left=int(row["left_over"]))
    ww = [COPY["ww." + w] for w in row["went_without"].split(";") if w]
    return line, ((COPY["ww.head"] + ": " + ", ".join(ww) + ".") if ww else "")


def ready(p, stop, timeout=15000):
    try:
        p.pg.wait_for_function(READY, arg=stop, timeout=timeout)
    except Exception as e:  # noqa: BLE001
        diag = p.pg.evaluate("""() => ({ stop: window.__MW__.getG1Snap().stop, busy: window.__MW__.g1Busy(), tags: Array.from(document.querySelectorAll('#game1 .sk-tags')).map((e) => e.className),
          nTag: document.querySelectorAll('#game1 .sk-tag').length, endHidden: document.querySelector('#game1 .g1-end').hidden, slices: document.querySelectorAll('#game1 .sk-slice').length })""")
        raise RuntimeError(f"not ready for stop {stop}: {diag}") from e


def commit(p, stop, opt):
    """Tap the tag after the view's 300 ms tap lock; retried once if the lock was still on."""
    sel = f"#game1 .sk-tag[data-opt={opt}]"
    for attempt in range(3):
        p.pg.wait_for_timeout(340)
        p.tap(sel)
        try:
            p.pg.wait_for_function("(s) => window.__MW__.getG1Snap().stop > s", arg=stop, timeout=1500)
            return
        except Exception:  # noqa: BLE001
            if attempt == 2:
                raise
    return


def path_options(row):
    opts = ["fixed"] + [row[k] for k in OPT_ORDER[:5]]
    if row["loan_offered"] == "True":
        opts.append(row["path"].rsplit("-loan_", 1)[1])
    return opts


def look(p):
    """The page state, read with the pointer out of the way (a hovered tag previews its result: a faint bag and a thinner note fan)."""
    if not p.touch:
        p.pg.mouse.move(3, 3)
        p.pg.wait_for_timeout(120)
    return p.pg.evaluate(STATE)


STOP_KEY = {2: "food", 3: "father", 4: "school", 5: "winter", 6: "phone", 7: "loan"}


def committed(st):
    """The choices already made at the stop on screen (the later ones still hold whatever was picked before Back: they are not part of this stop)."""
    return {k: v for s, k in STOP_KEY.items() if s < st["stop"] or st["stop"] == 8 for v in [st["choices"][k]]}


def check_state(st, ro, errs, tag):
    num, label, flag, warm = expect_counter(ro)
    if (st["num"], st["label"], st["flag"], st["warm"]) != (num, label, flag, warm):
        errs.append(f"{tag}: counter {st['num']!r}/{st['label']!r}/flag {st['flag']!r}/warm {st['warm']} != {num!r}/{label!r}/{flag!r}/{warm}")
    if st["ro"] != ro:
        errs.append(f"{tag}: snapshot readout {st['ro']} != oracle {ro}")


def play_path(p, row, errs, rec=None):
    """Play one CSV path from stop 1 (a live Page at stop 1), checking every stop. rec (list) gets the page state after each stop."""
    name = row["path"]
    frames = STEPS[name]
    opts = path_options(row)
    ready(p, 1)
    st = look(p)
    check_state(st, {"id": "bal.start", "vars": {"wage": 17000}}, errs, name + " stop1")
    if rec is not None:
        rec.append(st)
    for i, opt in enumerate(opts):
        s = i + 1
        commit(p, s, opt)
        fr = frames[i]
        nxt = fr["s"]["stop"]
        ready(p, nxt)
        st = look(p)
        tag = f"{name} after {opt} (stop {s}->{nxt})"
        check_state(st, fr["s"]["ro"], errs, tag)
        if st["stop"] != nxt or st["money"]["balance"] != fr["s"]["bal"]:
            errs.append(f"{tag}: stop/balance {st['stop']}/{st['money']['balance']} != {nxt}/{fr['s']['bal']}")
        if s <= 6:  # the CSV columns: balance and readout after commit s
            if st["money"]["balance"] != int(row["bal_s%d" % s]) or st["ro"]["id"] != row["readout_s%d" % s]:
                errs.append(f"{tag}: csv bal_s{s} {row['bal_s%d' % s]} / {row['readout_s%d' % s]} vs {st['money']['balance']} / {st['ro']['id']}")
        if st["lineAway"] or st["line"] != COPY["g1.s%d.line" % nxt]:
            errs.append(f"{tag}: line {st['line']!r} away={st['lineAway']}")
        if rec is not None:
            rec.append(st)
    st = look(p)  # the end
    if st["stop"] != 8:
        errs.append(f"{name}: did not reach stop 8 ({st['stop']})")
        return
    if st["ro"]["id"] != row["readout_end"] or st["ending"] != row["ending"]:
        errs.append(f"{name}: end readout/ending {st['ro']['id']}/{st['ending']} != {row['readout_end']}/{row['ending']}")
    line, ww = expect_end(row)
    want = line + ("\n\n" + ww if ww else "")
    if st["end"].strip() != want:
        errs.append(f"{name}: end text {st['end']!r} != {want!r}")
    if st["endAway"]:
        errs.append(f"{name}: end text still faded out")
    if st["money"]["borrowed"] != int(row["borrowed"]) or st["money"]["owed"] != int(row["owed"]) or st["money"]["short"] != int(row["short"]) or st["money"]["left"] != int(row["left_over"]):
        errs.append(f"{name}: end money {st['money']} != csv")


def chunk(items, n):
    return [items[i::n] for i in range(n)]


# ---- workers ------------------------------------------------------------------------------------------------------------------------------------
def w_paths(args):
    port, names, vw, vh, touch = args
    base = f"http://127.0.0.1:{port}"
    errs, done = [], 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for row in (r for r in ROWS if r["path"] in names):
            p = Page(b, base, vw, vh, touch, reduced=True)
            try:
                n0 = len(errs)
                play_path(p, row, errs)
                if p.errs:
                    errs.append(f"{row['path']}: page errors {p.errs[:2]}")
                done += 1
                if len(errs) > n0:
                    print("FAIL", row["path"], errs[n0:][:2], flush=True)
            except Exception as e:  # noqa: BLE001
                errs.append(f"{row['path']}: exception {repr(e)[:200]}")
            p.close()
        b.close()
    return done, errs


def w_back(args):
    port, names, vw, vh, touch = args
    base = f"http://127.0.0.1:{port}"
    errs, done = [], 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for row in (r for r in ROWS if r["path"] in names):
            p = Page(b, base, vw, vh, touch, reduced=True)
            try:
                rec = []
                play_path(p, row, errs, rec)  # rec[k] is the state on arrival at stop k+1 (the last: stop 8, or stop 8 after the skipped loan stop)
                stops = [r["stop"] for r in rec]
                for k in range(len(rec) - 1, 0, -1):
                    p.tap("#game1 [data-role=back]")
                    ready(p, rec[k - 1]["stop"])
                    now = look(p)
                    want = rec[k - 1]
                    now["choices"], want = committed(now), dict(want, choices=committed(want))  # only what has been decided by this stop
                    for key in ("stop", "choices", "shown", "gone", "slices", "num", "label", "flag", "warm", "line", "end", "money", "ro"):
                        if now[key] != want[key]:
                            errs.append(f"{row['path']}: Back from stop {stops[k]} to {stops[k - 1]}: {key} {now[key]!r} != {want[key]!r}")
                    if now["lineAway"] or now["endAway"]:
                        errs.append(f"{row['path']}: Back to stop {stops[k - 1]} left the line faded out")
                done += 1
                if p.errs:
                    errs.append(f"{row['path']}: page errors {p.errs[:2]}")
            except Exception as e:  # noqa: BLE001
                errs.append(f"{row['path']}: back exception {repr(e)[:200]}")
            p.close()
        b.close()
    return done, errs


def w_again(args):
    port, names, vw, vh, touch = args
    base = f"http://127.0.0.1:{port}"
    errs, done = [], 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for row in (r for r in ROWS if r["path"] in names):
            p = Page(b, base, vw, vh, touch, reduced=True)
            try:
                first = []
                play_path(p, row, errs, first)
                p.tap("#game1 [data-role=pay]")  # Walk again
                ready(p, 1)
                st = look(p)
                if st["stop"] != 1 or st["num"] != "Tk 17,000" or st["label"] != COPY["g1.counter.start"] or st["flag"] or st["end"]:
                    errs.append(f"{row['path']}: Walk again left {st['stop']} {st['num']!r} flag {st['flag']!r} end {st['end']!r}")
                if st["choices"] != first[0]["choices"] or st["shown"] != first[0]["shown"] or any("bag-groceries" in x or "bag-medicine" in x for x in st["shown"]):
                    errs.append(f"{row['path']}: Walk again did not restore stop 1 (bag {st['shown']} vs {first[0]['shown']}, choices {st['choices']})")
                second = []
                play_path(p, row, errs, second)  # the same checks again, and the same states as the first play
                keys = ("stop", "choices", "shown", "gone", "slices", "num", "label", "flag", "warm", "line", "end", "money", "ro", "ending")
                if len(first) != len(second) or any(a[k] != b2[k] for a, b2 in zip(first, second) for k in keys):
                    errs.append(f"{row['path']}: second play differs from the first")
                done += 1
                if p.errs:
                    errs.append(f"{row['path']}: page errors {p.errs[:2]}")
            except Exception as e:  # noqa: BLE001
                errs.append(f"{row['path']}: walk-again exception {repr(e)[:200]}")
            p.close()
        b.close()
    return done, errs


def rapid_back(port):
    """Real motion: Back during the purchase hold and mid-walk, then mashed."""
    base = f"http://127.0.0.1:{port}"
    errs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        for vw, vh, touch in F.VIEWPORTS:
            p = Page(b, base, vw, vh, touch)
            L = f"{vw}x{vh}"
            try:
                ready(p, 1)
                fresh = look(p)

                def settle(stop, tag):
                    ready(p, stop, timeout=6000)
                    st = look(p)
                    snap_ro = st["ro"]
                    check_state(st, snap_ro, errs, f"{L} {tag}")
                    if st["slices"] != 1:
                        errs.append(f"{L} {tag}: {st['slices']} slices on screen")
                    if st["lineAway"] or st["line"] != COPY["g1.s%d.line" % stop]:
                        errs.append(f"{L} {tag}: line {st['line']!r} away={st['lineAway']}")
                    return st

                # a) Back in the purchase hold (250 ms) and mid-walk (1500 ms)
                commit(p, 1, "fixed")
                p.pg.wait_for_timeout(250)
                p.tap("#game1 [data-role=back]")
                st = settle(1, "back in the hold")
                if st["num"] != "Tk 17,000" or st["shown"] != fresh["shown"]:
                    errs.append(f"{L} back in the hold: counter {st['num']!r} bag {st['shown']} != fresh {fresh['shown']}")
                commit(p, 1, "fixed")
                p.pg.wait_for_timeout(1500)
                p.tap("#game1 [data-role=back]")
                st = settle(1, "back mid-walk")
                if st["num"] != "Tk 17,000" or st["shown"] != fresh["shown"]:
                    errs.append(f"{L} back mid-walk: counter {st['num']!r} bag {st['shown']} != fresh {fresh['shown']}")
                # b) forward to stop 4 with real walks, one more commit, then Back mashed 5 times during the walk
                for s, opt in ((1, "fixed"), (2, "cut"), (3, "insulin")):
                    ready(p, s)
                    commit(p, s, opt)
                    ready(p, s + 1)
                commit(p, 4, "none")
                p.pg.wait_for_timeout(700)
                for _ in range(5):  # a real click each time; the last ones land on a disabled button (stop 1), which ignores them
                    p.pg.evaluate("document.querySelector('#game1 [data-role=back]').click()")
                    p.pg.wait_for_timeout(60)
                st = settle(1, "back mashed")
                if st["num"] != "Tk 17,000" or st["flag"] or st["shown"] != fresh["shown"]:
                    errs.append(f"{L} back mashed: counter {st['num']!r} flag {st['flag']!r} bag {st['shown']} != fresh {fresh['shown']}")
                # c) the page still plays: stop 2 and on commit again
                commit(p, 1, "fixed")
                settle(2, "play on after the mash")
                if p.errs:
                    errs.append(f"{L}: page errors {p.errs[:2]}")
            except Exception as e:  # noqa: BLE001
                errs.append(f"{L}: rapid exception {repr(e)[:240]}")
            p.close()
        b.close()
    return 1, errs


def report(name, results):
    done = sum(r[0] for r in results)
    errs = [e for r in results for e in r[1]]
    print(("PASS " if not errs else "FAIL ") + f"{name}: {done} runs, {len(errs)} problems", flush=True)
    for e in errs[:12]:
        print("   ", e)
    return not errs


def main():
    quick = "--quick" in sys.argv
    srv, port = F.serve()
    names = [r["path"] for r in ROWS]
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
    if only:
        names = [n for n in names if n in only[0].split(",")]
    n_workers = 3 if quick else 4
    if quick:
        names = names[::16]
    sample = names[::7] if not quick else names[::2]  # a spread over all endings
    ends = {}
    for r in ROWS:
        ends.setdefault(r["ending"], r["path"])
    sample = sorted(set(sample) | set(ends.values()))
    ok = True
    with mp.Pool(n_workers) as pool:
        ok &= report("test_every_path 1440x900", pool.map(w_paths, [(port, c, 1440, 900, False) for c in chunk(names, n_workers) if c]))
        ok &= report("test_every_path 320x568 sample", pool.map(w_paths, [(port, c, 320, 568, True) for c in chunk(sample, n_workers) if c]))
        ok &= report("test_back_restores 1440x900", pool.map(w_back, [(port, c, 1440, 900, False) for c in chunk(sample, n_workers) if c]))
        ok &= report("test_back_restores 320x568", pool.map(w_back, [(port, c, 320, 568, True) for c in chunk(sample[::2], n_workers) if c]))
        ok &= report("test_walk_again 1440x900 (every ending)", pool.map(w_again, [(port, c, 1440, 900, False) for c in chunk(sample, n_workers) if c]))
    ok &= report("test_rapid_back real motion", [rapid_back(port)])
    srv.shutdown()
    print("g1_math: " + ("all passed" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
