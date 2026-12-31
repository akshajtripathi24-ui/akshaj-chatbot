"""Really makes 3D models with the installed programs, and measures them."""
import os, sys, unittest, zipfile, io
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import threed
BOX = "width = 40;\nheight = 20;\nwall = 2;\ndifference() { cube([width, 30, height]); translate([wall, wall, wall]) cube([width - 2 * wall, 30 - 2 * wall, height]); }"


class Make(unittest.TestCase):
    def test_model_and_every_format(self):
        stl, r = threed.build(BOX, "a 40 mm wide box"); print("\nbox:", r); self.assertEqual(r["size"], (40.0, 30.0, 20.0)); self.assertTrue(r["watertight"] and r["size_ok"]); self.assertEqual(r["warnings"], [])
        self.assertIn(b"\nf ", threed.to_obj(stl)); self.assertIn("3D/3dmodel.model", zipfile.ZipFile(io.BytesIO(threed.to_3mf(stl))).namelist())
        step, _ = threed.to_step(stl); self.assertTrue(step.startswith(b"ISO-10303-21")); print("step:", len(step), "bytes")
        gcode, g = threed.slice_stl(stl); print("print file:", {k: g[k] for k in ("layers", "minutes", "grams", "size")}); self.assertGreater(g["layers"], 90); self.assertIn(b"G1", gcode); self.assertGreater(g["grams"], 1)

    def test_ready_made_parts(self):
        for q in ("make a 3d printable box with a lid 60 x 40 x 30 mm", "3d model of a servo mount for an SG90", "3d print an L bracket", "3d model of a wheel 60 mm", "3d printed gear with 20 teeth"):
            with self.subTest(q):
                p = threed.template(q) or threed.part(q); self.assertTrue(p, "no ready-made part")
                code = next(x for x in p if isinstance(x, str) and (";" in x or "{" in x)); stl, r = threed.build(code, expect=[]); print(q, "->", r["size"], "closed" if r["watertight"] else "OPEN"); self.assertTrue(r["watertight"], r)

    def test_the_parts_page(self):
        """Every part, really built: it's closed, and it has the size and the amount of plastic it should."""
        import math, parts
        shop = parts.Shop(); near = lambda a, b, by=0.02: self.assertLess(abs(a - b) / b, by, (a, b))
        for k in parts.PARTS:
            with self.subTest(k): x = shop.make(k, {}); print("%-8s %s, %s g" % (k, x["size"], x["grams"])); self.assertTrue(x["closed"]); self.assertFalse(x["warnings"]); self.assertGreater(x["cm3"], 0.3); raw, _ = shop.file(x["key"], "stl"); self.assertEqual(len(raw), 84 + 50 * len(x["tris"])); self.assertEqual(threed.measure(threed.triangles(raw))[0], x["size"])
        x = shop.make("box", {"l": 50, "d": 30, "h": 20, "w": 2, "gap": 0.4}); self.assertEqual(x["size"], (116.0, 34.0, 22.0)); x = shop.make("spacer", {"o": 20, "i": 10, "h": 30, "n": 3}); near(x["cm3"], 3 * math.pi * (400 - 100) / 4 * 30 / 1000); x = shop.make("gear", {"z": 30, "m": 2, "h": 10, "b": 5}); near(x["cm3"], math.pi * (30 ** 2 - 2.6 ** 2) * 10 / 1000, 0.05); self.assertAlmostEqual(x["size"][0], 64, delta=0.4)
        x = shop.make("knob", {"d": 13, "h": 26, "s": 4.8, "f": 1.7, "n": 14}); self.assertTrue(x["closed"]); x = shop.make("wheel", {"d": 35, "w": 5, "b": 2, "f": 0, "n": 3}); self.assertTrue(x["closed"]); self.assertTrue(shop.make("gear", {"z": 80, "m": 4, "h": 30, "b": 20})["closed"]); self.assertTrue(shop.file(x["key"], "3mf")[0].startswith(b"PK")); self.assertTrue(shop.file(x["key"], "step")[0].startswith(b"ISO-10303-21"))

    def test_slice_a_part(self):
        import parts, shutil
        if not (shutil.which("slic3r") or shutil.which("prusa-slicer")) and not os.environ.get("CI"): self.skipTest("no slicer here")
        x = parts.Shop().make("knob", {}); gcode, r = threed.slice_stl(x["stl"], "ender3", "PETG", 0.2, 15, False); print("knob: %s min, the slicer says %s g and the page says %s g" % (r["minutes"], r["grams"], x["grams"])); self.assertIn(b"G1", gcode); self.assertLess(abs(r["grams"] - x["grams"]) / r["grams"], 0.5)

    def test_edit(self):
        code, changed = threed.edit(BOX, "make the walls 3 mm thick"); self.assertIn("wall = 3", code)

    def test_cannot_read_your_files(self):
        for c in ('import("C:/secret.stl");', "include <secret.scad>", "use <x.scad>", 'surface("x.png");'):
            with self.assertRaises(ValueError): threed.build(c)

    def test_mistakes_are_explained(self):
        with self.assertRaisesRegex(ValueError, "OpenSCAD couldn't build"): threed.build("cube([1,2,3)")


unittest.main(verbosity=1)
