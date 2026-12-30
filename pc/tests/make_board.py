"""Really designs circuit boards with KiCad, and checks the files a factory would get."""
import os, sys, tempfile, time, unittest, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import kicad, pcb, pcbextra
ASK = ("a PCB with 3 LEDs", "a PCB with a blinking red LED", "a 3.3V regulator PCB from 9V", "an Arduino Nano PCB with 3 LEDs and 2 buttons", "a motor driver PCB for a 12V motor", "a 6-pin breakout board", "an Arduino Uno shield with 2 LEDs and a button",
       "PCB\nParts: J1 header 2, R1 resistor 330, D1 led red\nConnect: VCC = J1.1, R1.1; LED = R1.2, D1.A; GND = D1.K, J1.2")


class Boards(unittest.TestCase):
    def test_all_kinds(self):
        print("KiCad:", kicad.find()); self.assertTrue(pcb.available())
        for q in ASK:
            with self.subTest(q), tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
                t = time.time(); board = pcb.from_request(q); self.assertTrue(board, "not understood"); r = pcb.make(board, d); print("%3ds %s %s ready=%s errors=%d open=%d %s %s" % (time.time() - t, q[:44].replace("\n", " "), r["size_mm"], r["ready"], r["drc_errors"], r["unconnected"], r["drc_lines"][:3], r["warning_lines"]), flush=True)
                self.assertEqual((r["drc_errors"], r["unconnected"], r["unrouted"]), (0, 0, [])); self.assertTrue(r["ready"], [c for c in r["checklist"] if not c["ok"]])
                names = zipfile.ZipFile(os.path.join(d, r["files"]["zip"])).namelist(); gerbers = [n for n in names if n.startswith("gerbers/")]
                self.assertGreaterEqual(len(gerbers), 9, names); self.assertTrue(any(n.endswith(".drl") for n in gerbers)); self.assertTrue(any(n.endswith("connections.pdf") for n in names)); self.assertTrue(any(n.endswith("pick-and-place.csv") for n in names), names); self.assertTrue(any(n.endswith("assembly.pdf") for n in names), names)

    def test_extras(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            b = pcb.from_request(ASK[0]); r = pcb.make(b, d); s = pcbextra.schematic(b, d, "x"); self.assertIsNone(s["error"]); svg = open(os.path.join(d, s["svg"]), encoding="utf-8").read(); self.assertGreater(len(svg), 3000); import re; self.assertLess(float(re.search(r'viewBox="\S+ \S+ (\S+)', svg)[1]), 150, "cropped to the drawing")
            t = pcbextra.board_3d(os.path.join(d, r["files"]["pcb"]), b, d, "x"); self.assertTrue(t["stl"]); self.assertTrue(t["step"], t); self.assertGreater(os.path.getsize(os.path.join(d, t["step"])), 5000); checks = [p["check"] for p in pcbextra.parts(b, os.path.join(d, r["files"]["pcb"]))]; self.assertTrue(checks and all(c and c["ok"] for c in checks), checks)
            if os.environ.get("KEEP"): import shutil; shutil.copytree(d, os.environ["KEEP"], dirs_exist_ok=True)

    def test_a_bad_board_is_caught(self):
        """KiCad's check has to find real problems, or "0 errors" means nothing."""
        import re
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            r = pcb.make(pcb.from_request(ASK[0]), d); path = os.path.join(d, r["files"]["pcb"]); good = open(path, encoding="utf-8").read(); net = re.search(r"\(segment.*?(\(net [^)]*\))", good, re.S)[1]
            def check(text):
                with open(path, "w", encoding="utf-8") as f: f.write(text)
                return kicad.ask("pcb", "check", path, d)
            short = check(good.rstrip()[:-1] + '(segment (start 8 7.25) (end 50 7.25) (width 1) (layer "F.Cu") %s))' % net); print("shorted:", short["drc_errors"], short["drc_lines"][:3]); self.assertGreater(short["drc_errors"], 0)
            loose = check(good.rstrip()[:-1] + '(segment (start 14 15) (end 40 15) (width 1) (layer "F.Cu") %s))' % net); print("loose end:", loose["drc_errors"], loose["warning_lines"]); self.assertEqual(loose["drc_errors"], 0); self.assertTrue(loose["warning_lines"])
            cut = check(re.sub(r"\n\s*\(segment(?:[^()]|\([^()]*\))*\)", "", good)); print("cut:", cut["unconnected"]); self.assertGreater(cut["unconnected"], 0)

    def test_a_mistake_is_explained(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d, self.assertRaises(ValueError): b = pcb.from_request(ASK[0]); b["parts"][0] = {**b["parts"][0], "kind": "header", "pins": 999}; pcb.make(b, d)


unittest.main(verbosity=1)
