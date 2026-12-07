#!/usr/bin/env python3
"""check_paragraphs.py: the reporter's text is verbatim (stdlib only).

For every <!-- Pn --> paragraph in site/index.html:
  kept paragraphs (COPY.md section 1 table, status 'kept')   == the same line of sources/main-story-draft.md
  edited paragraphs                                          == the 'Edited paragraphs in full' bullet in COPY.md
  every paragraph                                            == copy.json story.Pn
The ONLY difference allowed is the apostrophe normalisation (C-18: straight, curly and the draft's U+FFFD -> one apostrophe); links and the
58% mark are markup, not words. Exit 1 on any other difference, printing the first differing words.
  python site/tools/check_paragraphs.py
"""
import difflib
import html
import re
import sys

import common as C

SRC = C.ROOT / "sources" / "main-story-draft.md"
COPYMD = C.ROOT / "copy" / "COPY.md"


def words(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = re.sub(r"\[ \]\([^)]*\)", " ", s)                       # the docx export's empty links
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)               # her markdown links -> text
    s = s.replace("’", "'").replace("‘", "'").replace("�", "'")
    return " ".join(s.split())


def first_diff(a, b):
    sm = difflib.SequenceMatcher(None, a.split(), b.split())
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            return f"page {' '.join(a.split()[i1:i2])!r} vs reference {' '.join(b.split()[j1:j2])!r}"
    return "?"


def main():
    page = (C.SITE / "index.html").read_text(encoding="utf8")
    paras = {int(n): body for n, body in re.findall(r"<!-- P(\d+) -->\s*<p[^>]*>(.*?)</p>", page, re.S)}
    copy = C.load(C.DEFAULT_COPY)
    src_lines = SRC.read_text(encoding="utf8", errors="replace").split("\n")
    md = COPYMD.read_text(encoding="utf8")
    status = {int(n): (int(line), st) for n, line, st in re.findall(r"^\| P(\d+) \| (\d+) \| \d+ \| (\w+) \|", md, re.M)}
    edited = {int(n): t for n, t in re.findall(r"^- \*\*P(\d+)\*\* \([^)]*(?:\([^)]*\)[^)]*)*\): (.+)$", md, re.M)}
    bad = ok_src = ok_md = 0
    for n in sorted(paras):
        page_t = words(paras[n])
        ref_copy = words(copy[f"story.P{n}"])
        if page_t != ref_copy:
            bad += 1
            print(f"P{n}: page differs from copy.json: {first_diff(page_t, ref_copy)}")
        line, st = status.get(n, (None, None))
        if st == "kept":
            ref = words(src_lines[line - 1])
            if page_t != ref:
                bad += 1
                print(f"P{n} (kept): page differs from the draft line {line}: {first_diff(page_t, ref)}")
            else:
                ok_src += 1
        elif st == "edited":
            if n not in edited:
                bad += 1
                print(f"P{n}: no 'Edited paragraphs in full' bullet found in COPY.md")
            elif page_t != words(edited[n]):
                bad += 1
                print(f"P{n} (edited): page differs from COPY.md: {first_diff(page_t, words(edited[n]))}")
            else:
                ok_md += 1
        else:
            bad += 1
            print(f"P{n}: not in the COPY.md section 1 table")
    print(f"check_paragraphs: {len(paras)} paragraphs; {ok_src} kept match the draft, {ok_md} edited match COPY.md, all {len(paras) - bad} match copy.json; {bad} difference(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
