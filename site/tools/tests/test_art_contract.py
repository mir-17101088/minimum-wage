import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "art_contract.py")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CONTRACT = json.load(open(os.path.join(HERE, "..", "art_contract.json"), encoding="utf-8"))
NS = 'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900"'


def svg(ids, extra="", pad=0):
    body = "".join(f'<g id="{i}"/>' for i in ids)
    return f"<svg {NS}>{body}{extra}<!--{'x' * pad}--></svg>"


def run(*args):
    p = subprocess.run([sys.executable, VALIDATOR, *args], capture_output=True, text=True)
    return p.returncode, p.stdout


class ArtContract(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        # a complete valid set, then each test breaks one slice
        for game, stops in CONTRACT.items():
            os.makedirs(os.path.join(self.d, game))
            for stop, ids in stops.items():
                self.write(game, stop, svg(ids))

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, game, stop, text):
        with open(os.path.join(self.d, game, stop + ".svg"), "w", encoding="utf-8") as f:
            f.write(text)

    def test_valid(self):
        code, out = run(self.d)
        self.assertEqual(code, 0, out)

    def test_filter_fails(self):
        self.write("g1", "s1", svg(CONTRACT["g1"]["s1"], "<filter id='f'/>"))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("forbidden element <filter>", out)

    def test_style_fails(self):
        self.write("g1", "s1", svg(CONTRACT["g1"]["s1"], "<style>g{fill:red}</style>"))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("forbidden element <style>", out)

    def test_nested_layer_fails(self):
        ids = [i for i in CONTRACT["g1"]["s1"] if i != "far"]
        self.write("g1", "s1", svg(ids, '<g id="art"><g id="far"/></g>'))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("layer #far must be a direct child of <svg>", out)

    def test_missing_id_fails(self):
        self.write("g2", "s3", svg(CONTRACT["g2"]["s3"][:-1]))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("missing id: line-6-off", out)

    def test_oversize_fails(self):
        self.write("g1", "s2", svg(CONTRACT["g1"]["s2"], pad=70000))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("size", out)

    def test_closed_path_in_draw_group_fails(self):
        self.write("g1", "s4", svg(CONTRACT["g1"]["s4"], '<g data-draw=""><path d="M0 0L10 10Z"/></g>'))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("closed path", out)

    def test_open_path_in_draw_group_ok(self):
        self.write("g1", "s4", svg(CONTRACT["g1"]["s4"], '<g data-draw=""><path d="M0 0L10 10"/></g>'))
        self.assertEqual(run(self.d)[0], 0)

    def test_no_slices_found(self):
        with tempfile.TemporaryDirectory() as empty:
            code, out = run(empty)
        self.assertEqual(code, 1)
        self.assertIn("no slices found", out)

    def test_missing_game_folder_fails(self):
        import shutil
        shutil.rmtree(os.path.join(self.d, "g2"))
        code, out = run(self.d)
        self.assertEqual(code, 1)
        self.assertIn("g2/ folder missing", out)

    def test_ids_only_bad_file(self):
        missing = os.path.join(self.d, "nope.svg")
        bad = os.path.join(self.d, "bad.svg")
        open(bad, "w").write("<svg")
        for f in (missing, bad):
            code, out = run("--ids-only", f, "g1", "s1")
            self.assertEqual(code, 1)
            self.assertIn("cannot read", out)
            self.assertNotIn("Traceback", out)

    def test_ids_only(self):
        f = os.path.join(self.d, "g1", "s1.svg")
        self.assertEqual(run("--ids-only", f, "g1", "s1")[0], 0)
        self.assertEqual(run("--ids-only", f, "g1", "s2")[0], 1)

    def test_r15_frames_fail(self):
        frames = os.path.join(ROOT, "lab", "r15", "frames")
        if not os.path.isdir(frames):
            self.skipTest("lab/r15/frames not present")
        code, out = run(frames)
        self.assertEqual(code, 1)
        self.assertIn("no slices found", out)
        code, out = run("--ids-only", os.path.join(frames, "f1-gate.svg"), "g1", "s1")
        self.assertEqual(code, 1)
        self.assertIn("missing id", out)


if __name__ == "__main__":
    unittest.main()
