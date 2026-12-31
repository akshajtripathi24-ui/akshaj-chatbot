"""Quizzes, flashcards, lessons, scripts, charts, files and thinking. The pretend AI hands in messy work, and the app has to clean it up."""
import io, json, os, re, sys, time, unittest, urllib.error, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_everyday import App, Model, sample
from test_accounts import sign_up
Q = lambda n, a, same=False: {"question": "Question %d?" % n, "choices": ["w%d" % n, "x%d" % n, "y%d" % n, "w%d" % n if same else "z%d" % n], "answer": a, "why": "Because."}


def pdf(pages):
    """A small real PDF, one text for each page."""
    from reportlab.pdfgen import canvas
    b = io.BytesIO(); c = canvas.Canvas(b)
    for t in pages: [c.drawString(72, 760 - 16 * i, l) for i, l in enumerate(t.split("\n"))]; c.showPage()
    c.save(); return b.getvalue()


def picture(color="red", kind="PNG", size=(320, 200)):
    from PIL import Image
    b = io.BytesIO(); Image.new("RGB", size, color).save(b, kind); return b.getvalue()


class Makers(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.a = App(8807); cls.b = sign_up(cls.a.other(), "maker@example.com", "Mae")
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def setUp(self): [x.clear() for x in (Model.seen, Model.options, Model.sent)]
    def tearDown(self): Model.reply, Model.can = "This is the pretend model.", ["completion"]
    def gives(self, data, talk="Here you go."):
        """The AI fills in a form with this data, and says `talk` everywhere else."""
        def reply(b):
            if "Write a short title" in json.dumps(b): return "A chat"
            f = b.get("format"); return (json.dumps(data) if f and set(data) == set(f.get("properties", {})) else json.dumps(sample(f)) if isinstance(f, dict) else talk)
        Model.reply = reply
    def ask(self, q, files=(), chat=None, **more):
        r = self.b.call("/api/chat/send", {"text": q, "chat": chat, "files": list(files), "compare": False, "suggest": False, **more}); self.chat = r["chat"]["id"]; end = time.time() + 60
        while time.time() < end:
            s = self.b.call("/api/chat?id=" + self.chat); m = s["chat"]["messages"][-1]
            if not s["busy"] and (m.get("answers") or m.get("error")): return m["answers"][-1] if m.get("answers") else self.fail(m["error"])
            time.sleep(0.05)
        self.fail("no answer")
    def up(self, data, name): return self.b.call("/api/files/upload", data, X_File_Name=name)["id"]
    def file(self, r): return self.b.raw("/api/file?id=" + r["made"]["id"])
    def word(self, data): return re.sub(r"<[^>]+>", " ", zipfile.ZipFile(io.BytesIO(data)).read("word/document.xml").decode())
    def is_png(self, fid): d = self.b.raw("/api/file?id=" + fid); self.assertTrue(d.startswith(b"\x89PNG")); self.assertGreater(len(d), 3000)

    def test_quiz(self):
        self.gives({"title": "Mars", "questions": [Q(1, 0), Q(2, 3), Q(3, 1, same=True), Q(4, 2)]}); a = self.ask("Make a 3-question quiz about Mars")["a"]; self.assertIn("```html", a); self.assertIn("Question 2?", a); self.assertNotIn("Question 3?", a, "two choices are the same")
        import importlib; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brain")]; import app; app.install(); import creators
        got = creators.check_quiz({"questions": [Q(1, 1), Q(2, 4), Q(3, 2)]}); self.assertEqual([x["answer"] for x in got], [0, 3, 1], "it counted from 1, in the whole quiz"); self.assertEqual([x["answer"] for x in creators.check_quiz({"questions": [Q(1, 0), Q(2, 3)]})], [0, 3]); self.assertEqual(creators.check_quiz({"questions": [Q(1, 9)]}), [])
    def test_flashcards(self):
        c = lambda f, b: {"front": f, "back": b}; self.gives({"title": "Space words", "cards": [c("Orbit", "A path around something"), c("orbit", "Again"), c("Comet", "A path around something"), c("Star", 'A "hot" ball, of gas')]}); r = self.ask("Make 4 flashcards about space"); self.assertIn("(2 cards)", r["a"]); self.assertIn("left out 2 cards", r["a"]); self.assertIn("```html", r["a"])
        import csv; rows = list(csv.reader(io.StringIO(self.file(r).decode("utf-8-sig")))); self.assertIn(["Star", 'A "hot" ball, of gas'], rows)
    def test_chat_into_notes_and_cards(self):
        self.gives({"title": "Servo notes", "sections": [{"heading": "Basics", "points": ["A servo turns to an angle"]}]}, "A servo turns to an angle."); self.ask("Tell me what a servo is"); c = self.chat; r = self.ask("Turn this chat into notes", chat=c); self.assertIn("A servo turns to an angle", r["a"]); self.assertIn("Servo notes", self.word(self.file(r))); self.assertTrue(any("AI: A servo turns" in s for s in Model.seen), "it was given the chat")
        self.gives({"title": "Servos", "cards": [{"front": "Servo", "back": "Turns to an angle"}, {"front": "Horn", "back": "The arm on top"}]}); self.assertEqual(self.ask("Turn this chat into flashcards", chat=c)["made"]["kind"], "csv")
    def test_worksheet_key_is_right(self):
        r = self.ask("Make a worksheet about multiplication with 8 questions"); text, key = r["a"].split("**Answer key:**"); qs, ans = re.findall(r"(?m)^\d+\. (\d+) . (\d+)", text), re.findall(r"\d+\. (\d+)", key); self.assertEqual(len(qs), 8); self.assertEqual([int(a) * int(b) for a, b in qs], [int(x) for x in ans]); self.assertEqual(r["confidence"], "checked"); self.assertIn("Answer", self.word(self.file(r)))
        self.gives({"title": "Volcanoes", "questions": [{"question": q, "answer": a} for q, a in (("What is lava?", "Melted rock"), ("what is lava?", "Rock"), ("What is ash?", "Dust"), ("", "x"), ("What is a vent?", "An opening"))]}); r = self.ask("Make a worksheet about volcanoes"); self.assertIn("(3 questions)", r["a"]); self.assertIn("check the answer key", r["a"])
    def test_lesson_times_add_up(self):
        p = lambda n, m: {"name": n, "minutes": m, "activity": "Do it"}; self.gives({"title": "Circuits", "objectives": ["Know a circuit", "Build one"], "parts": [p("Intro", 10), p("Build", 25), p("End", 5)], "materials": ["Battery"]}); a = self.ask("Make a lesson plan about circuits for 60 minutes")["a"]; self.assertIn("(60 minutes)", a); t = [(int(x), int(y)) for x, y in re.findall(r"\| (\d+)\D(\d+) min", a)]; self.assertEqual((t[0][0], t[-1][1]), (0, 60)); self.assertTrue(all(x[1] == y[0] for x, y in zip(t, t[1:])))
    def test_story(self):
        self.gives({"title": "Chapter 1: The Tin Dog", "chapters": [{"title": "Lost", "text": "A dog was lost. " * 60}, {"title": "Found", "text": "It came home. " * 60}]}); r = self.ask("Write a story about a tin dog with 3 chapters"); self.assertIn("**The Tin Dog**", r["a"]); self.assertIn("## Chapter 2: Found", r["a"]); self.assertIn("you asked for 3 chapters", r["a"].lower()); self.assertIn("Found", self.word(self.file(r)))
    def test_youtube(self):
        self.gives({"hook": "Look at this robot.", "sections": [{"heading": "Parts", "lines": "word " * 298}, {"heading": "Build", "lines": "word " * 100}], "outro": "Bye for now."}); a = self.ask("Write a YouTube script about my robot arm for 10 minutes")["a"]; self.assertRegex(a, r"40\d words, about 2:4\d"); self.assertIn("shorter than the 10 minutes", a)
        self.gives({"titles": ["My robot arm " * 12, "Robot arm", "My arm"], "description": "A robot arm.", "tags": ["Robot", "robot", "arm, 3D <b>"] + ["a long tag number %02d here" % i for i in range(22)]}); a = self.ask("Write a description for my YouTube video about a robot arm")["a"]; tags = re.search(r"`([^`]+)`", a)[1]; self.assertLessEqual(len(tags), 500); self.assertEqual(tags.lower().split(", ").count("robot"), 1); self.assertNotIn("<", tags); self.assertTrue(all(len(t) <= 100 for t in re.findall(r"(?m)^\d\. (.*?) \*\(", a)))
        self.gives({"ideas": [{"text": t, "why": "It pops"} for t in ("it moves!", "one two three four five six seven", "Robot vs me", "Wait what", "No way")]}); a = self.ask("Give me thumbnail text ideas for a video about my robot arm")["a"]; self.assertIn("**IT MOVES!** (2 words)", a); self.assertNotIn("SEVEN", a); self.assertIn("left out 1 idea", a)
    def test_drawings(self):
        self.gives({"center": "Robots", "branches": [{"name": n, "leaves": ["one", "two"]} for n in ("Parts", "Code", "Power")]}); self.is_png(self.ask("Make a mind map about robots")["graph"]); s = lambda t, k, n=0: {"text": t, "kind": k, "if_no_go_to": n}; self.gives({"steps": [s("Put bread in", "step"), s("Is it golden?", "decision", 40), s("Eat", "step")]}); r = self.ask("Make a flowchart of making toast"); self.is_png(r["graph"]); self.assertIn("(5 steps)", r["a"], "a start and an end were added")
        Model.reply = "```mermaid\nsequenceDiagram\n  participant A as Phone\n  participant B as Pi\n  A->>B: hello\n  B-->>A: hi\n```"; r = self.ask("Make a sequence diagram of a phone talking to a server"); self.is_png(r["graph"]); self.assertTrue(r["extra_files"])
    def test_compare_and_estimate(self):
        o = lambda n: {"name": n, "pros": ["Cheap", "Small"], "cons": ["Slow", "Old"], "best_for": "Learning"}; self.gives({"options": [o("Wood"), o("Metal")], "verdict": "It depends."}); a = self.ask("Compare wood and plastic for a robot body")["a"]; self.assertIn("| **Wood** |", a); self.assertRegex(a.lower(), "left out plastic")
        e = lambda w, op, v, u: {"what": w, "op": op, "value": v, "unit": u}; self.gives({"steps": [e("Bus volume", "start", 60, "m3"), e("Ball volume", "divided by", 0.0075, "m3"), e("Share that is empty", "times", 0.5, "")], "answer_unit": "balls"}); a = self.ask("Estimate how many basketballs fit in a school bus")["a"]; self.assertIn("about 4,000 balls", a); self.assertIn("check each assumption", a)
        self.gives({"steps": [e("Bus", "start", 1, "m3"), e("Ball", "divided by", 90, "m3")], "answer_unit": "balls"}); self.assertIn("couldn't make a sensible estimate", self.ask("Estimate how many footballs fit in a school bus")["a"])
    def test_logic_puzzle(self): r = self.ask("Logic puzzle: Ann, Ben and Cal each have a different pet: a cat, a dog or a fish. Ann does not have the cat. Ben has the dog. Who has which pet?"); self.assertRegex(r["a"], r"(?s)Ann.*fish"); self.assertRegex(r["a"], r"(?s)Cal.*cat"); self.assertEqual(r["confidence"], "checked")
    def test_editing_a_page(self):
        old = "<!doctype html><html><title>Clock</title><h1>Hi</h1><script>let a = 1;</script><p>%s</p></html>" % ("text " * 60); Model.reply = "Here:\n```html\n%s\n```" % old; self.ask("Make me a web page with a clock"); c = self.chat; Model.reply = "```html\n%s\n```" % old.replace("<h1>Hi</h1>", "<h1 style='font-size:60px'>Hi</h1>"); r = self.ask("Make the title bigger", chat=c); self.assertIn("font-size:60px", r["a"]); self.assertIn("lines changed", r["a"]); self.assertNotIn("Check it", r["a"]); Model.reply = "```html\n<p>oops</p>\n```"; self.assertIn("couldn't change that page", self.ask("Make the title blue", chat=c)["a"]); self.assertEqual(len(self.b.call("/api/artifacts?q=clock")["artifacts"]), 2, "the old version is still there")
    def test_ask_about_files(self):
        ino = self.up(b"// blink\nconst int LED_PIN = 13;\nvoid setup() { pinMode(LED_PIN, OUTPUT); }\n", "blink.ino"); note = self.up("The rover weighs 412 grams.".encode(), "rover.txt"); r = self.ask("Which pin is the LED on, and how heavy is the rover?", [ino, note]); t = "\n".join(Model.seen); self.assertIn("LED_PIN = 13", t); self.assertIn("412 grams", t); self.assertEqual([f["name"] for f in r["files"]], ["blink.ino", "rover.txt"]); Model.reply = "It weighs 999 grams."; r = self.ask("How heavy is the rover?", [note]); self.assertEqual(r["confidence"], "unsure"); self.assertEqual(r["unchecked"], ["999"]); Model.reply = "It weighs 412 grams."; self.assertEqual(self.ask("How heavy is the rover then?", [note])["confidence"], "checked")
        first = self.chat; self.ask("Hello there, how are you?"); self.assertNotIn("rover.txt", json.dumps(self.b.call("/api/chat?id=" + self.chat)["chat"])); self.assertIn("rover.txt", json.dumps(self.b.call("/api/chat?id=" + first)["chat"])); mine = self.b.call("/api/files"); self.assertIn("rover.txt", [f["name"] for f in mine["files"]]); self.assertEqual(self.a.call("/api/files")["files"], []); self.b.call("/api/files/delete", {"id": note}); self.assertNotIn("rover.txt", [f["name"] for f in self.b.call("/api/files")["files"]])
    def test_only_good_files_come_in(self):
        for name, data in (("run.exe", b"MZ123"), ("empty.txt", b""), ("fake.png", b"not a picture"), ("fake.pdf", b"hello"), ("big.txt", b"x" * (10 * 1024 * 1024 + 1))):
            with self.subTest(name):
                try: self.up(data, name); self.fail("it came in")
                except urllib.error.HTTPError as e: self.assertIn(e.code, (400, 413)); self.assertTrue(json.loads(e.read())["error"])
                except (ConnectionError, urllib.error.URLError): self.assertEqual(name, "big.txt")
    def test_long_documents(self):
        pages = ["Page about %s.\nNothing special here." % w for w in ("rain", "snow", "wind", "fog", "hail", "frost")]; pages[4] = "The secret launch code is ZEBRA-77.\nKeep it safe."; f = self.up(pdf(pages), "weather.pdf"); self.ask("What is the secret launch code?", [f]); self.assertIn("ZEBRA-77", "\n".join(Model.seen)); r = self.ask("Find the sentence that mentions the launch code", [f]); self.assertIn("> The secret launch code is ZEBRA-77.", r["a"]); self.assertIn("page 5", r["a"].lower())
        self.gives({"points": [{"point": "The secret launch code is ZEBRA", "page": 2}, {"point": "A page about snow, nothing special", "page": 2}, {"point": "Elephants love swimming pools", "page": 1}]}); a = self.ask("Summarize this", [f])["a"]; self.assertRegex(a, r"(?i)ZEBRA.*page 5|page 5.*ZEBRA|p\. ?5"); self.assertNotIn("Elephants", a)
        big = self.up(("Filler line about nothing.\n" * 9000 + "The blue robot is named Quib.\n" + "More filler here.\n" * 9000).encode(), "long.txt"); Model.seen.clear(); self.ask("What is the blue robot named?", [big]); self.assertIn("named Quib", "\n".join(Model.seen)); self.assertLess(max(map(len, Model.seen)), 40000)
    def test_tables_from_a_pdf(self):
        from reportlab.lib.pagesizes import A4; from reportlab.platypus import SimpleDocTemplate, Table; b = io.BytesIO(); SimpleDocTemplate(b, pagesize=A4).build([Table([["Part", "Price"], ["Motor", "12"], ["Wheel", "3"]], style=[("GRID", (0, 0), (-1, -1), 1, "black")])]); r = self.ask("Extract the tables", [self.up(b.getvalue(), "parts.pdf")]); self.assertIn("Motor", r["a"]); import openpyxl; w = openpyxl.load_workbook(io.BytesIO(self.file(r))); self.assertIn("Motor", [c.value for row in w.worksheets[0].iter_rows() for c in row])
    def test_pictures(self):
        one, two = self.up(picture(), "one.png"), self.up(picture("blue", "JPEG"), "two.jpg"); r = self.ask("What is in this picture?", [one]); self.assertIn("you can't see pictures yet", "\n".join(Model.seen)); self.assertFalse(r["seen"]); Model.can = ["completion", "vision"]; time.sleep(0.1); self.b.call("/api/status")
        end = time.time() + 70
        while time.time() < end and not self.ask("What is in this picture now?", [one])["seen"]: time.sleep(5)
        sent = lambda: [m for b in Model.sent for m in b["messages"] if m.get("images")]; self.assertTrue(sent())
        for q, files, kind, want in (("What kind of plant is this?", [one], "guess", "clearly it's a guess"), ("What is different between these?", [one, two], "compare", "two pictures"), ("How many screws are there?", [one], "count", "as an estimate"), ("What is wrong with my breadboard?", [one], "circuit", "electronics circuit"), ("Describe this picture for a blind person", [one], None, "only what you can really see")):
            with self.subTest(q): Model.seen.clear(); Model.sent.clear(); r = self.ask(q, files); self.assertEqual(r["vision"], kind); self.assertIn(want, "\n".join(Model.seen)); self.assertEqual(max(len(m["images"]) for m in sent()), len(files)); self.assertEqual(r["confidence"], "seen")
    def test_thinking(self):
        long = "First I look at it. " * 8 + "So 3 shelves times 4 boxes = 12 boxes. " + "Then I look again at the boxes. " * 14 + "So the answer is 12 boxes."; Model.reply = {"thinking": long, "content": "There are 12 boxes."}; r = self.ask("Think about the boxes on my shelves", think=True); self.assertEqual(r["thinking"].strip(), long); self.assertEqual(r["a"], "There are 12 boxes."); self.assertIn("So the answer is 12 boxes.", r["think_summary"]["points"]); self.assertGreaterEqual(r["thought_seconds"], 0)
        self.assertFalse(self.ask("Hello, how is your day?", think="auto").get("thinking")); r = self.ask("Here is a riddle: what gets wetter the more it dries?", think="auto"); self.assertTrue(r["auto_think"]); self.assertTrue(r["thinking"])
        Model.reply = lambda b: {"thinking": "Hmm, wait. " * 900, "content": "The answer is 7." if not b.get("think") else ""}; r = self.ask("Think hard about my favorite puzzle", think=True, think_budget="short"); self.assertTrue(r["thought_cut"]); self.assertLess(len(r["thinking"]), 2500); self.assertEqual(r["a"], "The answer is 7.")
    def test_small_steps_for_a_hard_problem(self):
        self.gives({"steps": [{"question": "Boxes?", "calc": "3 * 4"}, {"question": "Motors?", "calc": "12 * 5"}]}, "It is 60."); q = "My shop has 3 shelves, each shelf holds 4 boxes and each box holds 5 small motors, so tell me the total number of motors please"; r = self.ask(q, think=True); shapes = [b["format"]["properties"] for b in Model.sent if isinstance(b.get("format"), dict)]; self.assertTrue(r.get("breakdown"), shapes); self.assertIn("60", [str(x["result"]) for x in r["breakdown"]]); self.assertTrue(any("12 * 5 = 60" in s for s in Model.seen))
    def test_checks_the_steps(self):
        def reply(b): return "Step 2: 4 + 4 is 8, not 9." if "You check a student's worked answer" in str(b.get("messages")) else "1. Take 4.\n2. Add 4 to get 9.\n3. Then stop." if b.get("messages") else "x"
        Model.reply = reply; r = self.ask("Show your work: how do I double my favorite number of cookies?"); self.assertEqual(r["stepcheck"], "Step 2: 4 + 4 is 8, not 9.")
    def test_plans_and_runs_a_job(self):
        def reply(b): return "1. MATH: 15% of 800\n2. WRITE: a short text about saving money\n3. FILE: a Word document" if "RESEARCH" in str((b.get("messages") or [{}])[0].get("content")) else "# Saving\n\n" + "You save 120 dollars each time. " * 12
        Model.reply = reply; r = self.ask("/agent write a Word document about saving 15% of 800 dollars"); self.assertIn("MATH", json.dumps(r["agent"])); c = self.chat; r = self.ask("Run the plan", chat=c); self.assertIn("120", r["a"]); self.assertIn("120 dollars", self.word(self.file(r)))


if __name__ == "__main__": unittest.main(verbosity=1)
