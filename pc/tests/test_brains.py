"""The little brains that learn from your chats, the six math courses, and formulas in spreadsheets."""
import io, os, re, sys, tempfile, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import app
app.install()
import advmath, makefiles, selfmath, smallbrains


class Brains(unittest.TestCase):
    def chats(self):
        """Forty chats: half are math, half are looked up, with the same typos again and again."""
        out = []
        for i in range(20):
            out.append({"titled": True, "renamed": True, "title": "Gears %d" % i, "messages": [{"you": "wat is %d plus %d" % (i, i + 3), "fixed": "what is %d plus %d" % (i, i + 3), "answers": [{"a": "x", "checked_by": "math engine"}]}]})
            out.append({"titled": True, "title": "Planet %d" % i, "messages": [{"you": "tell me abuot planet number %d in space" % i, "fixed": "tell me about planet number %d in space" % i, "answers": [{"a": "x", "sources": [{"title": "Planet", "url": "u"}]}]}]})
        return out
    def test_they_learn_from_your_chats(self):
        b = smallbrains.Brains(); known = {"what", "is", "tell", "me", "about", "the", "planet"}; self.assertEqual(b.router.guess("what is 4 plus 5"), (None, 0.0)); self.assertEqual(b.speller.fix("wat is that", known.__contains__), ("wat is that", False)); self.assertIsNone(b.titler.title("tell me about gears"))
        b.train(self.chats()); s = b.status(); print(s); self.assertTrue(s["router"]["on"] and s["speller"]["on"]); self.assertGreaterEqual(s["router"]["tested"], 70); math, web = b.router.guess("what is 8 plus 11")[0], b.router.guess("tell me about planet number 7 in space")[0]; self.assertNotEqual(math, web); self.assertEqual(web, "wikipedia")
        self.assertEqual(b.speller.fix("Wat is the planet", known.__contains__), ("What is the planet", True)); self.assertFalse(b.speller.fix("wat is a zzkrblt", known.__contains__)[1], "a word it doesn't know goes to the AI")
    def test_titles(self):
        t = smallbrains.Titler(); t.train([("can you tell me something about the %s of robots please" % w, "%s Robots" % w.title(), 3.0) for w in ("history", "motors", "wheels", "sensors", "battery", "future", "price", "weight", "speed", "colors", "software", "names", "jobs", "limits", "makers", "arms", "eyes", "legs")]); print("title brain:", t.ready, t.score)
        if t.ready: self.assertIn("Robots", t.title("can you tell me something about the brains of robots please"))
        few = smallbrains.Titler(); few.train([("a b", "A B", 1.0)] * 5); self.assertFalse(few.ready, "too few chats to learn from")
    def test_the_same_typo_with_two_meanings_isnt_learned(self): s = smallbrains.Speller(); s.train([("thre are cars", "there are cars"), ("thre cars", "three cars")] * 3); self.assertNotIn("thre", s.map)
    def test_math_courses(self):
        """Every course writes its own questions, and Python agrees with each answer."""
        import random
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            sizes, self.n = {}, 0
            for n in (4, 5, 6):
                c = advmath.MathCourse(d, n); sizes[n] = c.model.size(); self.assertTrue(c.levels); r = random.Random(n); seen = set()
                for level in range(len(c.levels)):
                    for _ in range(25): made = advmath.make(level, r, c.levels); q, a = made[0], made[1]; self.assertTrue(q and str(a), (n, level)); seen.add(q); self.assertEqual(self.check(q, a), True, (n, q, a))
                self.assertGreaterEqual(len(seen), 24); before = c.state["questions"]; c.round(); self.assertGreater(c.state["questions"], before); c.save(); again = advmath.MathCourse(d, n); self.assertEqual(again.state["questions"], c.state["questions"])
            print("brain sizes:", sizes, "worked out again:", self.n); self.assertGreater(self.n, 40); self.assertGreater(sizes[5], sizes[4], "courses 5 and 6 have a bigger brain")
    def check(self, q, a):
        """Works the simple kinds out again, on its own. (True for the kinds it can't read.)"""
        from fractions import Fraction
        both = re.fullmatch(r"x\+y=(-?\d+),(\d?)x([+-])y=(-?\d+) x,y=", q)
        if both:                                                 # c x + s y = v, and x + y = u: only one answer if c isn't s
            u, c, s, v = int(both[1]), int(both[2] or 1), 1 if both[3] == "+" else -1, int(both[4]); self.n += 1; x = Fraction(v - s * u, c - s) if c != s else None; return x is not None and str(a) == "%s,%s" % (x, u - x)
        less = re.fullmatch(r"(\d?)x([+-]\d+)([<>])(-?\d+) x=", q)
        if less: self.n += 1; return a == "x%s%s" % (less[3], Fraction(int(less[4]) - int(less[2]), int(less[1] or 1)))
        m = re.fullmatch(r"([-+*/^().\d]+)", q.replace(" ", "").rstrip("=")); a = str(a).replace(" ", "")
        if not m or not re.fullmatch(r"-?\d+(?:/\d+)?", a): return True
        self.n += 1; return eval(re.sub(r"\d+", lambda x: "F(%s)" % x[0], m[1].replace("^", "**").replace("/", "/")), {"F": Fraction}) == Fraction(a)
    def test_moves_on_by_itself(self):
        import server
        lab = type("L", (), {})(); lab.cfg = {"math_course": "auto"}; lab.all_courses = [type("C", (), {"state": {"mastered": m}})() for m in (True, True, False, False)]; self.assertIs(server.Lab.training(lab), lab.all_courses[2]); lab.all_courses[2].state["mastered"] = True; self.assertIs(server.Lab.training(lab), lab.all_courses[3]); lab.cfg["math_course"] = "1"; self.assertIs(server.Lab.training(lab), lab.all_courses[0])
    def test_formulas(self):
        import openpyxl
        name, data = makefiles.make("xlsx", "# Parts\n\n| Part | Price |\n|---|---|\n| Motor | 12 |\n| Wheel | 3 |\n", "Parts"); ws = openpyxl.load_workbook(io.BytesIO(data)).active; f = [c.value for row in ws.iter_rows() for c in row if str(c.value).startswith("=")]; self.assertEqual(f, ["=SUM(B2:B3)"]); self.assertEqual([ws["B2"].value, ws["B3"].value], [12, 3])


if __name__ == "__main__": unittest.main(verbosity=1)
