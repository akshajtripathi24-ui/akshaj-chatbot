"""Extra features 341 to 370: exact help for building and 3D printing, asked in different ways. The values are from tables and formulas."""
import math, os, re, sys, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import making as M, mathengine, parts, tools
ASK = [
    (341, "What a print costs", r"\$1\.00", "How much filament does a 50 g print cost at $20 a kg?", "cost of a 50 g print with a $20 spool"), (342, "Prints from one spool", r"About \*\*27\*\*", "How many 35 g prints from a 1 kg spool?", "how many 35 g parts can I make with one roll of filament"), (343, "Printing temperatures", r"230 to 250 .C, bed 70 to 85", "What temperature for PETG?", "nozzle and bed temp for PETG"), (344, "Picking a plastic", r"^\*\*PETG", "PLA or PETG for outdoors?", "best filament for outside"), (344, "", r"^\*\*TPU", "which filament for something flexible"), (345, "Layer heights and counts", r"\*\*0\.2 mm.*0\.32", "What layer height for a 0.4 mm nozzle?", "best layer height with a 0.4 nozzle"), (345, "", r"150 layers", "How many layers in 30 mm at 0.2 mm?"),
    (346, "Fixing print problems", r"Stringing.*Dry the filament", "Why is my print stringing?", "how do I stop stringing on my PETG prints"), (346, "", r"Warping", "My print is warping", "how to fix corners lifting on ABS prints"), (346, "", r"first layer", "why won't my print stick to the bed? it doesn't stick"), (347, "E-steps", r"97\.895", "E-steps calibration: asked for 100 mm got 95 mm at 93 steps", "my e-steps are at 93, I asked for 100 mm but got 95 mm"), (348, "Flow", r"88\.9%", "Flow rate: my wall is 0.45 should be 0.4", "what flow if the wall measures 0.45 but should be 0.4"), (349, "Shrinking", r"0\.8 mm.*100\.81%", "Shrinkage for a 100 mm ABS part", "how much does ABS shrink on 100 mm"), (350, "Room between parts", r"0\.1 mm.*press fit", "What clearance for a press fit?", "tolerance for a press fit 3d print"), (350, "", r"10\.3 mm", "clearance for a sliding fit on a 10 mm peg"), (351, "Heat inserts", r"\*\*4 mm", "Hole size for a M3 heat insert?", "what hole for an M3 heat-set insert"),
    (352, "Bolt strength", r"300 kg.*74 kg", "How strong is an M3 bolt?", "how much can an M3 screw hold"), (352, "", r"6\.2 N", "Torque for an M5 bolt"), (353, "How fast plastic can melt", r"5\.4 mm", "Volumetric flow at 60 mm/s 0.2 layer 0.45 width", "flow for 60 mm/s with 0.2 layer height and 0.45 line width"), (353, "", r"122 mm/s", "max speed for 11 mm3/s at 0.2 layer 0.45 width"), (354, "Parts bigger than the bed", r"turned by about 45", "Can I print a 300 mm part on a 220 mm bed?", "does a 300 mm part fit on a 220 mm bed"), (355, "Scale models", r"187\.5 mm", "1:24 scale model of a 4.5 m car", "how long is a 4.5 m car in 1:24 scale"),
    (356, "Volume", r"24 cm", "Volume of a 40x30x20 mm box", "what is the volume of a 40 x 30 x 20 mm block"), (356, "", r"1,571 cm.*1\.571 liters", "volume of a cylinder 10 cm diameter and 20 cm high"), (357, "What a part weighs", r"40\.5 g", "Weight of an aluminum plate 100x50x3 mm", "how much does a 100x50x3 mm aluminum plate weigh"), (357, "", r"617 g", "weight of a steel rod 10 mm diameter 1 m long", "how heavy is a steel rod with a diameter of 10 mm and a length of 1 m"), (357, "", r"305 g", "weight of an aluminum tube 20 mm diameter with 2 mm thick walls 1 m long"), (358, "Inches and millimeters", r"9\.525 mm", "Convert 3/8 inch to mm", "3/8\" in mm"), (358, "", r"38\.1 mm", "1 1/2 inch in mm", "1-1/2 inches to mm"), (358, "", r"9/32 inch.*5/16", "Nearest inch fraction of 7.2 mm"),
    (359, "Cut lists", r"2 boards.*with 238 left", "Cut list: 4 pieces of 600 mm and 2 of 350 mm from 2400 mm boards", "how many boards for 4 pieces of 600 mm and 2 of 350 mm from 2400 mm boards"), (360, "What a 2x4 really measures", r"1\.5 . 3\.5 inches\*\* \(38 . 89", "What size is a 2x4 really?", "actual size of a 2x4"), (361, "Board feet", r"8 board feet", "Board feet of 2x6x8", "how many board feet in a 2x6x8"), (362, "Wood screws", r"45 mm", "What length screw for 18 mm plywood?", "how long should screws be for 18 mm plywood"), (363, "Drill speed", r"1,300 RPM", "Drill speed for 6 mm in steel", "what rpm to drill a 6 mm hole in steel"), (364, "Sandpaper", r"\*\*180\*\*", "What sandpaper grit after 120?", "which grit after 120"), (365, "Resin for a mold", r"110 mL", "How much epoxy for a 200x100x5 mm mold?", "how much resin do I need for 200 x 100 x 5 mm"),
    (366, "How much a beam bends", r"2\.2\d* mm", "How much does a 1 m aluminum 20x20 mm bar bend with 10 kg", "deflection of a 20x20 mm aluminum bar 1 m long with 10 kg in the middle"), (367, "Bending sheet metal", r"4\.398 mm.*3\.602", "Bend allowance for 2 mm aluminum at 90 degrees", "sheet metal bend allowance 2 mm thick 90 deg"), (368, "Belts", r"240 mm.*120 teeth", "Belt length for 2 pulleys with 20 teeth 100 mm apart", "how long a GT2 belt for two 20 tooth pulleys 100 mm apart"), (369, "Lead screws", r"40 mm/s", "Lead screw speed 8 mm lead 300 rpm", "how fast does a lead screw with 8 mm lead go at 300 rpm"), (370, "Where it balances", r"22 cm", "Center of gravity of 2 kg at 10 cm and 3 kg at 30 cm", "balance point of 2 kg at 10 cm and 3 kg at 30 cm")]
NOT = ["What is 3D printing?", "Make a 3d printable box 60 x 40 x 30 mm", "What is a good first project?", "How do I use OpenSCAD?", "print hello world in Python", "My printer is out of paper", "How do I drill a well?", "What is aluminum?", "Is steel stronger than iron?", "The weather is warping my mood", "How long is a football field?", "What size shoes should I buy?", "How strong is an ant?", "What temperature is it outside?", "What's the best material for a bridge?", "Who invented the screw?", "The layers of the atmosphere", "How heavy is an elephant?", "Belt size for my pants", "Cut the video from 0:10", "How many boards does a surfer need?", "Convert 5 inches to cm", "What is the volume of the ocean?", "How do I glue wood?", "Design a bracket", "How many people fit in a car?"]


class Making(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q): r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(r["text"] + " " + " ".join(r["steps"]), re.compile(want, re.S)); self.assertIsNone(mathengine.find_problem(q))

    def test_leaves_other_questions_alone(self):
        import test_coding, test_home, test_puzzles, test_school, test_science, test_studio, test_workshop, test_writing
        for q in NOT:
            with self.subTest(q): self.assertIsNone(M.answer(q))
        for t in (test_coding, test_home, test_puzzles, test_school, test_science, test_studio, test_workshop, test_writing):
            for row in t.ASK:
                for q in [x for x in row[3:] if isinstance(x, str)]:
                    with self.subTest((t.__name__, q[:70])): self.assertIsNone(M.answer(q))

    def test_cut_lists_never_waste_a_board(self):
        import random
        r = random.Random(3)
        for _ in range(25):
            a = [(r.randint(1, 5), r.randint(100, 1500)) for _ in range(r.randint(1, 4))]; t = M.answer("cut list: %s from 2400 mm boards" % " and ".join("%d pieces of %d mm" % x for x in a))["text"]; rows = [[float(x.replace(",", "")) for x in l.split(", with")[0].split(". ", 1)[1].split(" + ")] for l in t.split("\n")[2:]]
            self.assertEqual(sorted(sum(rows, [])), sorted(float(b) for n, b in a for _ in range(n))); self.assertTrue(all(sum(x) + 3 * (len(x) - 1) <= 2400 for x in rows), t); self.assertGreaterEqual(len(rows), math.ceil(sum(n * b for n, b in a) / 2400))

    def test_gears_are_real(self):
        for z, m in ((12, 1), (20, 2), (60, 1.5)):       # at the middle circle, a tooth and a gap are the same (minus the play)
            p = parts.gear_points(z, m, 0); self.assertAlmostEqual(max(math.hypot(*x) for x in p), m * (z / 2 + 1), places=6); r = m * z / 2; side = [(math.hypot(*x), math.atan2(x[1], x[0])) for x in p[len(p) // z // 2:len(p) // z]][::-1]
            a = next(t0 + (r - r0) / (r1 - r0) * (t1 - t0) for (r0, t0), (r1, t1) in zip(side, side[1:]) if r0 <= r <= r1); self.assertAlmostEqual(2 * a * r, math.pi * m / 2, delta=0.02 * m)

    def test_sizes_outside_the_limits(self):
        for part, sizes in (("box", {"l": 9999}), ("box", {"l": "abc"}), ("box", {"l": float("nan")}), ("battery", {"cell": "X"}), ("spacer", {"o": 5, "i": 5}), ("nope", {})):
            with self.assertRaises((parts.Cant, KeyError)): parts.code(part, parts.values(part, sizes))
        self.assertNotIn('"); cube', parts.code("tag", parts.values("tag", {"text": '"); cube(9); //'})))

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(341, 371))); self.assertEqual(len(M.TOOLS), 30); self.assertEqual(sorted(v[0] for v in parts.PARTS.values()), list(range(371, 391)))


if __name__ == "__main__": unittest.main(verbosity=1)
