"""Extra features 31 to 65: exact answers for school, asked in different ways."""
import math, os, random, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import mathengine, school as S, tools, workshop as W
ASK = [   # number, name, what has to be in the answer, ways to ask
    (31, "Test score to a grade", r"81\.82%.*\*\*B\*\*", "What percent is 18 out of 22 on a test?", "I got 18/22 on my quiz, what grade is that?"), (31, "", r"\*\*A\*\*", "score of 47 out of 50"), (32, "GPA, normal and weighted", r"3\.25", "What is my GPA with A, B+, A- and C?", "GPA for A, B+, A-, C"), (32, "", r"3\.50.*4\.25", "GPA with AP A, AP B, AP A, B"),
    (33, "Weighted grade", r"81\.5%", "My homework is 90 worth 20%, tests 85 worth 50%, quizzes 70 worth 30%, what's my grade?", "90 worth 20%, 85 worth 50% and 70 worth 30%"), (33, "", r"86\.43%.*70% that's graded", "homework 90 worth 20%, tests 85 worth 50%"), (34, "What you need on the final", r"\*\*98%\*\*", "I have an 88% and the final is worth 20%, what do I need for a 90%?", "My grade is 88 and my final counts for 20%. What do I need to get an A?"), (34, "", "isn't possible", "I have a 70% and the final is worth 10%, what do I need for a 90%?"), (34, "", "even with a 0", "I have a 95% and the final is worth 10%, what do I need to keep a B?"), (34, "", r"\*\*98%\*\*", "I'm at 88% and the final weighs 20%, what do I need to end up with 90%?"),
    (35, "What you need on the next test", r"\*\*99\*\*", "My scores are 85, 90 and 78. What do I need on the next test for an 88 average?", "I got 85, 90, 78, what do I need on my next test for an average of 88"), (36, "Average without the lowest", r"84\.33", "What is my average of 85, 90, 60 and 78 if the lowest is dropped?", "drop the lowest and average 85, 90, 60, 78"), (37, "Pages and words", "4 pages", "How many pages is 1000 words double spaced?", "1000 words is how many pages"), (37, "", "1,000 words", "how many words is 2 pages single spaced"),
    (38, "How long a speech is", "3 min 34 s", "How long does it take to say 500 words?", "how long is a 500 word speech"), (38, "", "420 words", "how many words for a 3 minute speech"), (39, "Reading time", "3 h 49 min", "How long will it take to read 200 pages?", "how long to read 200 pages"), (40, "Pages a day", r"12 pages a day", "How many pages a day to read 240 pages in 20 days?", "240 pages in 20 days, how many pages per day"),
    (41, "Reading level of your text", "kindergarten", "What reading level is this: The cat sat on the mat. It was happy. The dog ran in the park all day."), (41, "", "college", "What's the reading level of this: Notwithstanding considerable methodological limitations, contemporary interdisciplinary investigations demonstrate extraordinarily heterogeneous physiological characteristics."), (42, "Pomodoro plan", "4 pomodoros", "Plan 2 hours of homework with pomodoro", "pomodoro for 2h"), (43, "Splitting study time", "55 min for each", "Split 3 hours between math, science and English", "divide 3 hours among math, science, English"),
    (44, "Slope and the line", r"\*\*2\*\*.*y = 2x\*\*", "What is the slope between (1, 2) and (4, 8)?", "equation of the line through (1,2) and (4,8)"), (44, "", "undefined", "slope of (3, 1) and (3, 9)"), (45, "Distance between points", r"\*\*5\*\*", "What is the distance between (1, 2) and (4, 6)?", "how far is (1,2) from (4,6)"), (46, "Midpoint", r"\(3, 5\)", "What is the midpoint of (1, 2) and (5, 8)?", "halfway between (1,2) and (5,8)"), (47, "Right triangles", r"\*\*5\*\*", "What is the hypotenuse of 3 and 4?", "pythagorean theorem with 3 and 4"), (47, "", r"\*\*12\*\*", "the hypotenuse is 13 and one leg is 5, find the other leg", "a hypotenuse of 13 and a leg of 5, what's the missing side"),
    (48, "Percent error", r"3\.06%", "What is the percent error if I measured 9.5 and the real value is 9.8?", "percent error: actual value 9.8, I got 9.5"), (49, "Percent change", r"25% increase", "What is the percent change from 40 to 50?", "percentage increase from $40 to $50"), (49, "", "20% decrease", "percent decrease from 50 to 40"), (50, "Scientific notation", "4.5 . 10\u207b\u2074", "Write 0.00045 in scientific notation", "0.00045 in standard form"), (50, "", r"\*\*320,000\*\*", "3.2 x 10^5 from scientific notation"),
    (51, "Molar mass", r"98\.07", "What is the molar mass of H2SO4?", "molecular weight of H2SO4"), (51, "", r"74\.09", "molar mass of Ca(OH)2"), (52, "Moles and grams", r"1\.998 mol", "How many moles are in 36 g of H2O?", "36g H2O in moles"), (52, "", r"116\.9 g", "How many grams are in 2 moles of NaCl?"), (53, "Dilutions", r"41\.67 mL.*acid into the water", "How much 12 M HCl do I need for 500 mL of 1 M?", "dilute 12 M acid to 500 mL of 1 M"), (54, "Half-life", r"12\.5 g", "How much is left of 100 g after 3 half-lives?", "100 g with a half-life of 5 years, how much after 15 years"),
    (55, "Punnett squares", r"Bb\*\* 50%.*75% shows B", "Punnett square for Bb x Bb", "cross Bb x Bb"), (55, "", r"56\.25%", "punnett square AaBb x AaBb"), (56, "DNA to RNA and protein", "UACGGU", "What is the mRNA for the DNA ATGCCA?", "transcribe ATGCCA to RNA"), (56, "", "Met-Pro", "what amino acids does AUGCCA code for"), (57, "Standard deviation", r"\*\*2\*\*.*\*\*2\.138\*\*", "What is the standard deviation of 2, 4, 4, 4, 5, 5, 7, 9?", "standard deviation: 2,4,4,4,5,5,7,9"), (58, "Z-scores", r"\*\*2\*\*.*97\.7%", "What is the z-score of 85 with a mean of 75 and a standard deviation of 5?", "z score for 85, mean 75, sd 5"),
    (59, "Combinations and orders", r"\*\*120 ways", "How many ways can I choose 3 from 10?", "10 choose 3", "how many ways to arrange 5 books"), (60, "Degrees and radians", r"\u03c0/4", "Convert 45 degrees to radians", "45\u00b0 in radians"), (60, "", r"180\u00b0", "pi radians to degrees"), (61, "Vertex and discriminant", r"\(2, \u22121\)", "What is the vertex of y = x^2 - 4x + 3?", "vertex of the parabola x\u00b2 - 4x + 3"), (61, "", "\u221211.*no real", "What is the discriminant of x^2 + 3x + 5?"), (62, "Triangles from their sides", r"90\u00b0.*\*\*6\*\*.*right triangle", "What are the angles of a triangle with sides 3, 4 and 5?", "area of a triangle with sides 3, 4, 5"), (62, "", "can't make a triangle", "area of a triangle with sides 1, 2 and 9"),
    (63, "pH of strong acids and bases", r"\*\*2\*\*", "What is the pH of 0.01 M HCl?", "pH of 0.01M HNO3"), (63, "", r"\*\*12\*\*", "pH of 0.01 M NaOH"), (64, "Interest", r"\$562\.43", "How much interest on $500 at 4% for 3 years compounded yearly?", "compound interest: $500, 4%, 3 years"), (64, "", r"\$60\.00", "simple interest on $500 at 4% for 3 years"), (65, "Number patterns", r"\*\*14\*\*", "What is the next number in 2, 5, 8, 11?", "what comes next: 2, 5, 8, 11"), (65, "", r"1,536", "What is the 10th term of 3, 6, 12?"), (65, "", r"\*\*13\*\*", "next number in the pattern 1, 2, 3, 5, 8")]
NOT = ["What is GPA?", "How do I write an essay?", "Write me a 500 word essay about dogs", "What is DNA?", "Explain the Pythagorean theorem", "I have 88 friends", "Why is the pH of water 7?", "What is 15% of 80?", "Solve x^2 - 5x + 6 = 0", "How old is a 200 year old tree?", "What is the final score of the game?", "A CAT sat on the mat", "What are the sides of an argument?", "How many days until July 4 2027?", "What is a mole?", "How many moles live in a garden?", "I am worth 20% more", "Tell me about triangles", "What is the standard deviation?", "How long is the Nile?", "Split this string in Python", "What does the interest rate mean?", "Make a study plan for a math test on January 15 about algebra and geometry", "What is the average of 4, 8 and 15?", "He scored 3 out of the blue", "What percent of the ocean is explored?", "Is 7 out of 10 people right-handed?", "What comes next after high school?"]


class School(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                if q == "how many ways to arrange 5 books": continue
                with self.subTest(q):
                    r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex((r["text"] + " " + " ".join(r["steps"])).replace("\n", " "), want); self.assertIsNone(mathengine.find_problem(q)); self.assertNotRegex(r["text"], r"\de[+-]\d|\bnan\b|\binf\b")
        self.assertIn("**120 ways**", tools.find("how many ways to arrange 5 books")["text"])

    def test_leaves_other_questions_alone(self):
        for q in NOT:
            with self.subTest(q): self.assertIsNone(S.answer(q)); self.assertIsNone(W.answer(q))

    def test_random_numbers(self):
        r = random.Random(4)
        for _ in range(300):
            a, b, c = r.choice([-3, -2, -1, 1, 2, 5]), r.randint(-9, 9), r.randint(-9, 9); q = "vertex of y = %sx^2 %s %dx %s %d" % ({1: "", -1: "-"}.get(a, a), "-" if b < 0 else "+", abs(b), "-" if c < 0 else "+", abs(c)); x, y = (float(t.replace("\u2212", "-")) for t in re.search(r"\((\S+), (\S+)\)\*\*", S.answer(q)["text"]).groups()); self.assertAlmostEqual(x, -b / (2 * a), 2, q); self.assertAlmostEqual(y, c - b * b / (4 * a), 1, q)
            p = [r.randint(-9, 9) for _ in range(4)]
            if p[0] != p[2]:
                line = re.search(r"the line is \*\*y = (.*?)\*\*", S.answer("slope of (%d, %d) and (%d, %d)" % tuple(p))["text"])[1].replace("\u2212", "-").replace(")x", ")*x"); line = re.sub(r"(\d)x", r"\1*x", line)
                for i in (0, 2): self.assertAlmostEqual(eval(line, {"x": p[i]}), p[i + 1], 6, line)
            n = r.choice([1, -1]) * r.randint(1, 9999) * 10.0 ** r.randint(-8, 8); t = S.answer("write %s in scientific notation" % format(n, ".10f").rstrip("0").rstrip("."))["text"]; m, e = re.search(r"\*\*(\S+) \u00d7 10(\S+?)\*\*", t).groups() if "10" in t else (0, 0); self.assertAlmostEqual(float(m) * 10.0 ** int(e.translate({v: k for k, v in S.UP.items()})) / n, 1, 6)

    def test_chemistry_formulas(self):
        for w, m in (("C6H12O6", 180.16), ("Mg(NO3)2", 148.31), ("Al2(SO4)3", 342.13), ("CuSO4", 159.6)): self.assertAlmostEqual(S.formula("molar mass of " + w)[2], m, 1)
        for w in ("Hello", "Xx2", "Ca(OH", "H)2"): self.assertIsNone(S.atoms(w), w)

    def test_the_two_wrong_answers(self): self.assertNotIn("78.25 ", tools.find("What is my average of 85, 90, 60 and 78 if the lowest is dropped?")["text"]); self.assertIsNone(mathengine.find_problem("Tell me about x^2 + 3x + 5")); self.assertTrue(mathengine.find_problem("Solve x^2 - 5x + 6 = 0")); self.assertTrue(mathengine.find_problem("What is 2 + 3?"))

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(31, 66)))


if __name__ == "__main__": unittest.main(verbosity=1)
