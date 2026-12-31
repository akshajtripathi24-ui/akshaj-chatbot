"""The self-training, from start to finish: it reads (pretend) Wikipedia, quizzes itself, gets things wrong, and learns."""
import datetime, json, os, re, sys, tempfile, time, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import lookup, selftrain as S
DAY = 86400
TEXT = "%s is a moon that was found by Ada Quill in %d. It is made of ice and rock, and it goes around its planet once in %d days. " + "It has craters. " * 60
WIKI = {"Zorb %d" % i: TEXT % ("Zorb %d" % i, 1700 + i, 40 + i) for i in range(1, 120)}
NAMES = "Alba Birk Cora Dune Elio Faro Gila Hexa Ilex Juno Kiro Lumo Mira Nodo Orla Pyxi Quen Rhea Sola Tyra Ulva Vexo Wynn Xeno Ymir Zeta".split()


class Brain:
    """A pretend AI: it writes a question about the article, and only knows an answer if its notes tell it."""
    speed = None
    def __init__(self): self.asked, self.knows, self.teach, self.temps = [], False, None, []
    def check(self): return True, ""
    def ask(self, prompt, max_tokens=0, temperature=0, stop=None):
        if stop and stop(): raise S.Interrupted()
        self.asked.append(prompt); self.temps.append(temperature); title = (re.search(r'article (?:about )?"([^"]+)"', prompt) or [0, ""])[1]
        if prompt.startswith("Here is part"): return self.teach(title, prompt) if self.teach else "QUESTION: When was the moon %s found?\nANSWER: %s" % (title, re.search(r" in (\d{4})", prompt)[1])
        if "Using only the text above" in prompt: return re.search(r" in (\d{4})", prompt)[1]
        if "Proposed answer:" in prompt: return "YES"
        said = re.search(r"Facts you checked before.*? in (\d{4})", prompt, re.S); return said[1] if said else "1999" if not self.knows else self.knows(prompt)


class Bot: hold_until, stage, state = 0, None, {}


class Training(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); self.real = lookup._get, lookup._query, lookup.lookup; self.wiki = {("%s moon" % n): TEXT % (n, 1700 + i, 40 + i) for i, n in enumerate(NAMES)}
        lookup._get = lambda q, *a: {"query": {"search": [{"title": t} for t in self.wiki]}}; lookup._query = lambda q, *a: {"pages": [{"title": q["titles"], "extract": self.wiki[q["titles"]]}] if q["titles"] in self.wiki else []}; self.t = self.new()
    def tearDown(self): lookup._get, lookup._query, lookup.lookup = self.real
    def new(self):
        b = Bot(); b.llm = Brain(); t = S.SelfTrainer(self.dir, b); t.polite = lambda: None; t.state["settings"].update(packs=["space"], enabled=True); t.rng.seed(4); return t
    def rounds(self, n):
        for _ in range(n): self.t.round()

    def test_quizzes_itself_and_learns_from_mistakes(self):
        t = self.t; self.rounds(12); self.assertGreater(len(t.state["facts"]), 5)
        for f in t.state["facts"]: self.assertIn(f["a"], self.wiki[f["title"]]); self.assertIn(f["a"], f["sentence"]); self.assertTrue(f["url"].startswith("https://"))
        m = t.state["mistakes"]; self.assertEqual((len(m), m[0]["wrong"]), (len(t.state["facts"]), "1999")); self.assertAlmostEqual(m[0]["due"], time.time() + DAY, delta=9); first = m[0]
        for step, days in ((1, 3), (2, 7), (3, 30)): first["due"] = time.time() - 1; t.round(); self.assertEqual(first["step"], step); self.assertAlmostEqual(first["due"], time.time() + days * DAY, delta=9)      # (now it has the checked fact in its notes)
        first["due"] = time.time() - 1; t.round(); self.assertEqual(first["step"], 4); self.assertEqual(t.state["fixed"][0]["q"], first["q"]); self.assertIsNone(t.due_mistake()); m[1].update(step=2, due=0, a="nothing"); t.round(); self.assertEqual(m[1]["step"], 0, "wrong again starts over")
        r = t.report(); self.assertEqual(r["facts"], len(t.state["facts"])); self.assertTrue(r["new_unknown"] and r["fixed"]); self.assertEqual(r["score"][1], t.state["rounds"]); s = t.status(); json.dumps(s); self.assertEqual(s["curve"][-1]["day"], time.strftime("%Y-%m-%d")); self.assertIn("space", s["curve"][-1]["topics"])

    def test_only_checked_answers_count(self):
        t = self.t; b = t.bot.llm; bad = {"a made-up answer": lambda n, p: "QUESTION: When was the moon %s found?\nANSWER: 1492" % n, "the answer is in the question": lambda n, p: "QUESTION: Which year is 17%s, when %s was found?\nANSWER: %s" % ("", n, n), "no format": lambda n, p: "Hello", "too open": lambda n, p: "QUESTION: Why is %s important?\nANSWER: ice and rock" % n, "about the text": lambda n, p: "QUESTION: What is %s made of in the text?\nANSWER: ice" % n}
        for why, teach in bad.items():
            with self.subTest(why): b.teach = teach; n = t.state["bad_questions"]; t.round(); self.assertEqual((t.state["facts"], t.state["exam_pool"], t.state["bad_questions"]), ([], [], n + 1))
        b.teach = None; ask = b.ask; b.ask = lambda p, **k: "NO" if "Proposed answer:" in p else ask(p, **k); t.round(); self.assertEqual(t.state["facts"], []); self.assertGreater(sum(x["count"] for x in t.status()["problems"]), 5)

    def test_no_repeats(self): self.wiki = {k: v for k, v in list(self.wiki.items())[:2]}; self.rounds(30); q = [f["q"] for f in self.t.state["facts"] + self.t.state["exam_pool"]]; self.assertEqual((len(q), len(set(q))), (2, 2))

    def test_weak_topics_come_more_often(self):
        t = self.t; t.state["settings"].update(packs=["space", "history"]); t.state["recent"] = {"space": [1] * 30, "history": [0] * 30}; n = [t.pick_topic() for _ in range(600)]; self.assertGreater(n.count("history"), 3 * n.count("space")); self.assertGreater(n.count("space"), 5)
        t.state["settings"]["custom"] = "volcanoes"; n = [t.pick_topic() for _ in range(900)]; self.assertAlmostEqual(n.count("custom") / 900, 1 / 3, delta=0.08); asked = []; lookup._get = lambda q, *a: (asked.append(q["srsearch"]), {"query": {"search": [{"title": "Alba moon"}]}})[1]; t.article("custom"); self.assertEqual(asked, ["volcanoes"])

    def test_goals(self):
        t = self.t; t.state["settings"].update(packs=["history", "ai"], goal={"topic": "space", "target": 90}); self.assertEqual({t.pick_topic() for _ in range(30)}, {"space"}); t.state["recent"]["space"] = [1] * 28 + [0] * 2; self.assertNotIn("space", {t.pick_topic() for _ in range(30)}); self.assertIn("Goal reached", t.state["log"][-1]["text"]); self.assertTrue(t.status()["goal_done"])

    def test_levels(self):
        t = self.t; answer = lambda ok, n: [(t.count("space", ok), t.adjust_level("space")) for _ in range(n)]; answer(True, 19); self.assertEqual(t.level("space"), 1); answer(True, 1); self.assertEqual(t.level("space"), 2); answer(True, 19); self.assertEqual(t.level("space"), 2, "20 new answers at each level first"); answer(True, 1); self.assertEqual(t.level("space"), 3); answer(False, 20); self.assertEqual(t.level("space"), 2)
        for _ in range(3): answer(True, 40); self.assertEqual(t.level("space"), 3, "after many questions it still moves up"); answer(False, 60); self.assertEqual(t.level("space"), 1, "and down")

    def test_harder_levels_read_more(self): t = self.t; t.state["levels"]["space"] = 3; t.round(); hard = next(p for p in t.bot.llm.asked if p.startswith("Here is part")); t.state["levels"]["space"] = 1; t.bot.llm.asked.clear(); t.round(); easy = next(p for p in t.bot.llm.asked if p.startswith("Here is part")); self.assertGreater(len(hard), len(easy) + 80); self.assertIn("a hard question", hard); self.assertIn("an easy question", easy)

    def test_old_facts_are_checked_again(self):
        t = self.t; self.rounds(8); a, b = t.state["facts"][:2]; a["checked_at"] = b["checked_at"] = time.time() - 31 * DAY; self.wiki[b["title"]] = self.wiki[b["title"]].replace(b["a"], "1234"); self.rounds(2); self.assertIn(a, t.state["facts"]); self.assertAlmostEqual(a["checked_at"], time.time(), delta=9); self.assertNotIn(b, t.state["facts"]); c = t.state["facts"][-1]; c["checked_at"] = 0
        def offline(*a): raise OSError("no internet")
        lookup._query = offline; t.round(); self.assertIn(c, t.state["facts"], "no internet is no reason to forget")

    def test_your_corrections(self):
        t = self.t; lookup.lookup = lambda q, *a, **k: {"title": "Alba moon", "url": "https://x", "text": self.wiki["Alba moon"]}
        for fix, n, want in (("It was Ada Quill", 1, "learned"), ("It was Bob Stone", 1, "not learned"), ("Ada Quill in 1805", 1, "not learned")): t.add_feedback({"q": "Who found Alba?", "a": "Nobody", "good": False, "fix": fix}); t.round(); self.assertTrue(t.state["feedback"][-1]["result"].startswith(want), fix); self.assertEqual(len(t.state["facts"]), n)
        t.add_feedback({"q": "When was Alba found?", "a": "In 1650", "good": False, "fix": ""}); t.round(); self.assertIn("1650", t.state["feedback"][-1]["result"]); note, src = t.memory_note("Who found the Alba moon?"); self.assertIn("Ada Quill", note); self.assertEqual(src[0]["title"], "Alba moon"); self.assertNotIn("Ada", json.dumps(t.export()), "your own corrections aren't exported")

    def test_collapse_guard(self):
        t = self.t; self.rounds(6); real = len(t.state["facts"])
        for i in range(30): t.add_fact({"q": "Made up %d?" % i, "a": "x", "title": "T%d" % i, "topic": "space"})
        self.assertGreaterEqual(t.real_share(), 0.5); held = len(t.state["held"]); self.assertGreater(held, 15); [t.add_fact({"q": "Real %d?" % i, "a": "y", "title": "R", "topic": "space", "sentence": "y."}) for i in range(20)]; self.assertLess(len(t.state["held"]), held, "held facts come back later"); self.assertGreaterEqual(t.real_share(), 0.5)

    def test_exams_versions_and_going_back(self):
        t = self.t; self.rounds(8); n = len(t.state["facts"]); t.exam_wanted = True; t.round(); v = t.state["versions"][-1]; self.assertEqual((v["kept"], v["manual"], v["remember"]), (True, True, 1.0)); self.rounds(8); more = len(t.state["facts"]); self.assertGreater(more, n)
        ask = t.bot.llm.ask; t.bot.llm.ask = lambda p, **k: "no idea"; t.exam(); self.assertFalse(t.state["versions"][-1]["kept"]); self.assertEqual(len(t.state["facts"]), n, "what it forgot everything with is undone"); t.bot.llm.ask = ask; self.wiki.update({"Star %s moon" % x: v for x, v in list(self.wiki.items())}); self.rounds(12); self.assertGreater(len(t.state["facts"]), n); r = t.compare("When was the moon %s found?" % t.state["facts"][-1]["title"]); self.assertEqual(len(r), 2); self.assertEqual(r[1]["reply"], t.state["facts"][-1]["a"]); self.assertNotEqual(r[0]["reply"], r[1]["reply"]); t.go_back(1); self.assertEqual(len(t.state["facts"]), n)

    def test_saving_export_and_import(self):
        t = self.t; self.rounds(8); t.save(force=True); again = self.new(); self.assertEqual(again.state["facts"], t.state["facts"]); d = json.loads(json.dumps(t.export())); self.dir = tempfile.mkdtemp(); other = self.new(); self.assertEqual(other.import_(d), len(t.state["facts"])); self.assertEqual(other.import_(d), 0, "nothing twice"); self.assertRaises(ValueError, other.import_, {"kind": "something else"})
        with open(t.file, "w") as f: f.write('{"facts": [')
        self.assertEqual(S.SelfTrainer(os.path.dirname(t.file), t.bot).state["facts"], [], "a broken file doesn't stop the app")

    def test_replay(self):
        t = self.t; self.rounds(5); day = time.strftime("%Y-%m-%d"); self.assertEqual(t.practice_days(), [day]); self.assertEqual(len(t.practice_day(day)), 5); self.assertEqual(t.practice_day("../../secret"), [])
        for i in range(70): open(os.path.join(t.days_dir, "2020-%02d-%02d.jsonl" % (1 + i // 28, 1 + i % 28)), "w").close()
        [t._feed({"kind": "quiz"}) for _ in range(12)]; self.assertEqual(len(t.practice_days()), 60); self.assertIn(day, t.practice_days())

    def test_when_it_trains(self):
        t = self.t; real = S.datetime; self.assertIsNone(t.can_train())
        def at(h):
            class Clock(datetime.datetime):
                @classmethod
                def now(cls, tz=None): return cls(2027, 1, 5, h)
            S.datetime = type("D", (), {"datetime": Clock, "date": datetime.date})
        try: t.state["settings"]["hours"] = "night"; at(12); self.assertIn("night", t.can_train()); at(23); self.assertIsNone(t.can_train()); at(3); self.assertIsNone(t.can_train())
        finally: S.datetime = real
        t.state["settings"]["hours"] = "any"; t.bot.hold_until = time.time() + 60; self.assertIn("chat always goes first", t.can_train()); self.assertRaises(S.Interrupted, t.student, "Hi?"); self.assertTrue(t.student("Hi?", for_you=True)); t.bot.hold_until = 0; t.state["settings"]["enabled"] = False; self.assertIn("off", t.can_train())

    def test_trick_questions(self):
        t = self.t; r = S.random.Random(2); kinds = set()
        for _ in range(400):
            q, a = S.trap_question(r); kinds.add(q.split()[0]); self.assertTrue(S.trap_right("It is %s." % (" ".join(a) if q.startswith("Spell") else a), a), (q, a)); m = re.match(r"What day of the week was (\w+ \d+, \d+)", q)
            if m: self.assertEqual(datetime.datetime.strptime(m[1], "%B %d, %Y").strftime("%A"), a)
        self.assertEqual(kinds, {"How", "Which", "Spell", "What"}); t.trap_round(); self.assertEqual(len(t.state["recent"]["traps"]), 1)


if __name__ == "__main__": unittest.main(verbosity=1)
