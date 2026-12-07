"""Validate Gemini's sketch-game SVG slices against site/tools/art_contract.json.

  python site/tools/tests/art_contract.py <dir>          dir holds g1/s1..s8.svg and g2/s1..s4.svg
  python site/tools/tests/art_contract.py --ids-only <file.svg> <game> <stop>   required ids only
Exit 0 if valid, 1 otherwise. Standard library only.
"""
import json, os, re, sys
import xml.etree.ElementTree as ET

CONTRACT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art_contract.json")
FORBIDDEN = {"filter", "image", "text", "script", "foreignobject", "style"}  # style: a <style> block would leak across the slices the player inlines
LAYERS = ("sky", "far", "street", "near", "figure")  # must be direct children of the root: the player splits each slice into one svg per layer
MAX_BYTES = 60 * 1024
VIEWBOX = "0 0 1440 900"


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def missing_ids(root, wanted):
    have = {e.get("id") for e in root.iter() if e.get("id")}
    return ["missing id: " + i for i in wanted if i not in have]


def check_file(path, wanted):
    """Return a list of problems for one slice file."""
    errs = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        errs.append(f"size {size} B > {MAX_BYTES} B")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return errs + [f"not valid XML: {e}"]
    if local(root.tag) != "svg":
        errs.append("root element is not <svg>")
    if " ".join((root.get("viewBox") or "").split()) != VIEWBOX:
        errs.append(f'viewBox must be "{VIEWBOX}", got "{root.get("viewBox")}"')
    bad = sorted({local(e.tag) for e in root.iter() if local(e.tag).lower() in FORBIDDEN})
    errs += [f"forbidden element <{t}>" for t in bad]
    top = {c.get("id") for c in root}
    deep = {e.get("id") for e in root.iter() if e is not root and e not in list(root)}
    errs += [f"layer #{i} must be a direct child of <svg>" for i in LAYERS if i not in top and i in deep]
    for g in root.iter():
        if g.get("data-draw") is None:
            continue
        for ch in g:
            if local(ch.tag) != "path":
                errs.append(f"[data-draw] child <{local(ch.tag)}> is not a <path>")
            elif re.search(r"[zZ]", ch.get("d") or ""):
                errs.append(f"closed path in [data-draw] group (d=\"{(ch.get('d') or '')[:30]}...\")")
    return errs + missing_ids(root, wanted)


def main(argv):
    contract = json.load(open(CONTRACT, encoding="utf-8"))
    if argv and argv[0] == "--ids-only":
        if len(argv) != 4 or argv[2] not in contract or argv[3] not in contract[argv[2]]:
            print("usage: --ids-only <file.svg> <g1|g2> <sN>")
            return 2
        try:
            root = ET.parse(argv[1]).getroot()
        except (OSError, ET.ParseError) as e:
            print(f"cannot read {argv[1]}: {e}")
            return 1
        errs = missing_ids(root, contract[argv[2]][argv[3]])
        print("\n".join(errs) or "ids ok")
        return 1 if errs else 0
    if len(argv) != 1:
        print(__doc__)
        return 2
    base, found, bad = argv[0], 0, 0
    for game, stops in contract.items():
        if not os.path.isdir(os.path.join(base, game)):
            bad += 1
            print(f"FAIL {game}/ folder missing")
            continue
        for stop, wanted in stops.items():
            path = os.path.join(base, game, stop + ".svg")
            if not os.path.isfile(path):
                errs = ["slice file missing"]
            else:
                found += 1
                errs = check_file(path, wanted)
            if errs:
                bad += 1
                print(f"FAIL {game}/{stop}.svg")
                print("".join(f"  - {e}\n" for e in errs), end="")
    if not found:
        print(f"no slices found in {base} (expected g1/s1..s8.svg and g2/s1..s4.svg)")
        return 1
    print(f"{'FAIL' if bad else 'OK'}: {found} slice(s) checked, {bad} failing slice(s)/file(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
