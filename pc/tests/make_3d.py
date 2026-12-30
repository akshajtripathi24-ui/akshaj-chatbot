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

    def test_edit(self):
        code, changed = threed.edit(BOX, "make the walls 3 mm thick"); self.assertIn("wall = 3", code)

    def test_cannot_read_your_files(self):
        for c in ('import("C:/secret.stl");', "include <secret.scad>", "use <x.scad>", 'surface("x.png");'):
            with self.assertRaises(ValueError): threed.build(c)

    def test_mistakes_are_explained(self):
        with self.assertRaisesRegex(ValueError, "OpenSCAD couldn't build"): threed.build("cube([1,2,3)")


unittest.main(verbosity=1)
