"""Pictures of text, your project notes and folders, papers that don't exist, voice practice, and test questions that make room for people."""
import io, json, os, re, shutil, sys, tempfile, time, unittest, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_accuracy, test_assistant
from test_accuracy import Web
from test_everyday import Model, sample
B = test_assistant.Assistant


class Extra(test_assistant.Search):
    def answer(self, u, q):
        if "onthisday" in u.path: return {"selected": [{"year": 1999, "text": "A robot walked."}, {"year": -44, "text": "Something old."}]}
        if "iss-now" in u.path: return {"iss_position": {"latitude": "-12.34", "longitude": "100.5"}}
        return test_assistant.Search.answer(self, u, q)


class Helpers(unittest.TestCase):
    ask, last, says, file, made, post, refused = B.ask, B.last, B.says, B.file, B.made, B.post, B.refused
    @classmethod
    def setUpClass(cls):
        A = test_accuracy.Accuracy; test_accuracy.Web, real = Extra, test_accuracy.App; test_accuracy.App = lambda port: real(8809); Model.can = ["completion", "vision"]        # this AI can see
        cls.home = tempfile.mkdtemp(prefix="akshaj-test-", dir=os.path.expanduser("~")); notes = os.path.join(cls.home, "notes"); os.makedirs(os.path.join(notes, "arm")); other = os.path.join(cls.home, "more"); os.makedirs(other)
        open(os.path.join(notes, "arm", "BUILD-LOG.md"), "w", encoding="utf-8").write("# Robot arm\n\n## The gripper buzzed\n\n**Problem:** the gripper servo buzzed all the time.\n\n**Fix:** I added a 470 uF capacitor next to the servo.\n\n**Tested:** quiet for an hour.\n"); open(os.path.join(other, "episode7.srt"), "w", encoding="utf-8").write("1\n00:00:01,000 --> 00:00:04,000\nToday we explain how a planetary gearbox works.\n")
        old = os.environ.get("KNOWLEDGE_DIRS"); os.environ["KNOWLEDGE_DIRS"] = os.pathsep.join([notes, other])
        try: A.setUpClass()
        finally: test_accuracy.Web, test_accuracy.App = Web, real; os.environ.pop("KNOWLEDGE_DIRS") if old is None else os.environ.update(KNOWLEDGE_DIRS=old)
        cls.a, cls.b, cls.web = A.a, A.b, A.web
    @classmethod
    def tearDownClass(cls): cls.a.close(); cls.web.shutdown(); Model.can = ["completion"]; shutil.rmtree(cls.home, ignore_errors=True)
    def setUp(self): Web.down = False; Web.asked.clear(); Model.seen.clear(); Model.sent.clear(); Model.options.clear()
    def tearDown(self): Model.reply = "This is the pretend model."
    def code(self, **k): return self.b.call("/api/code/folders", k)
    def picture(self):
        from PIL import Image; o = io.BytesIO(); Image.new("RGB", (400, 300), "red").save(o, "PNG"); return self.file("p.png", o.getvalue())

    def test_pictures_of_text(self):
        Model.reply = "7 * 8 = ?"; r = self.ask("Solve this", files=[self.picture()]); self.assertEqual((r["read_text"], r["confidence"]), ("7 * 8 = ?", "checked")); self.assertIn("56", r["a"]); Model.reply = "STOP. No parking."; r = self.ask("Read the text in this picture", files=[self.picture()]); self.assertEqual((r["seen"], r["confidence"]), (True, "seen"))
        self.assertTrue(any(m.get("images") for b in Model.sent for m in b.get("messages", [])), "the AI really gets the picture"); self.assertIn("Don't make up words or numbers you can't read", "\n".join(Model.seen))
        for q in ("What does this error mean?", "Explain this diagram"): self.assertTrue(self.ask(q, files=[self.picture()])["seen"], q)
    def test_your_project_notes(self):
        r = self.ask("How did I fix the buzzing gripper servo?"); self.assertEqual((r["confidence"], r["notes"][0]["heading"]), ("notes", "The gripper buzzed")); self.assertIn("470 uF capacitor", r["a"]); self.assertNotIn("quiet for an hour", r["a"].split("build log says")[-1]); self.assertIn("470 uF capacitor", "\n".join(Model.seen)); r = self.ask("From my notes, how does a planetary gearbox work?"); self.assertTrue(any("episode7" in n["file"] for n in r["notes"]), r["notes"]); self.assertFalse(self.ask("How do volcanoes work?")["notes"])
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import firstaid; h = tempfile.mkdtemp(); p = os.path.join(h, "Documents", "my-projects"); os.makedirs(p); self.assertEqual(firstaid.folders("app", h), ["app", p])
    def test_papers_that_dont_exist(self):
        Model.reply = "See Smith et al. (2019), 'Robots and Rain', Journal of Rain 12, doi:10.1234/abcd."; r = self.ask("Find me a paper about robots in rain"); self.assertIn("I can't check that these books or papers exist", r["a"]); self.assertEqual(r["confidence"], "unsure"); Model.reply = 'Read "The Iron Friend" by Una Birk.'; self.assertIn("can't check", self.ask("Which books about robots are good?")["a"])
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); Model.reply = "Gears turn other gears. In (2019) many were made."; self.assertNotIn("can't check", self.ask("How do gears turn?")["a"]); import firstaid; self.assertEqual(firstaid.unknown_work("a paper?", "Mount Zorb by Ada Lin (2020), doi:10.1/x", "doi 10 1 x Ada Lin 2020"), []); Model.reply = "As a 15-year-old who loves chess, you should rest. Then try again."; self.assertEqual(self.ask("Give me some advice")["a"], "You should rest. Then try again.")
    def test_space_and_history(self): r = self.ask("Where is the ISS right now?"); self.assertIn("12.3\u00b0 south, 100.5\u00b0 east", r["a"]); self.assertEqual(r["confidence"], "checked"); Web.down = True; r = self.ask("Where is the space station?"); self.assertIn("won't guess", r["a"]); self.assertEqual(r["confidence"], "unsure"); Web.down = False; a = self.ask("What happened on this day in history?")["a"]; self.assertRegex(a, r"1999:\*\* A robot walked"); self.assertIn("44 BC", a); self.assertNotIn("stock tracker", self.ask("How is the stock market today?")["a"].lower())
    def test_language_practice(self):
        for lang in ("es", "fr", "de", "it"): p = self.post("voice/practice", lang=lang); self.assertTrue(p["phrase"] and p["meaning"], lang)
        r = self.post("voice/practice", action="check", lang="es", target="Me gusta el agua", heard="me gusta agua"); self.assertEqual((r["score"], r["missed"]), (75, ["el"])); self.assertEqual(self.post("voice/practice", action="check", lang="es", target="Me gusta el agua", heard="Me gusta el agua!")["score"], 100); self.refused(lambda: self.post("voice/practice", lang="xx"))
    def test_people_go_before_test_questions(self):
        Model.reply = lambda b: time.sleep(0.6) or "I can't help with that."; self.post("evals/run", set="safety"); end = time.time() + 10
        while not (self.b.call("/api/evals")["progress"] or "").startswith("safety") and time.time() < end: time.sleep(0.05)
        time.sleep(0.4); t = time.time(); self.assertTrue(self.ask("How do birds fly?")["a"]); self.assertLess(time.time() - t, 12); self.assertTrue(self.b.call("/api/evals")["running"], "and the test goes on after")
    def test_coding_helper(self):
        d = os.path.join(self.home, "rover"); os.makedirs(d, exist_ok=True); open(os.path.join(d, "drive.py"), "w").write("def double(x):\n    return x + 2\n"); open(os.path.join(d, "test_drive.py"), "w").write("import unittest\nfrom drive import double\nclass T(unittest.TestCase):\n    def test_it(self): self.assertEqual(double(5), 10)\nif __name__ == '__main__': unittest.main()\n")
        self.code( action="add", name="rover", path=d); self.assertIn("rover", str(self.code()["folders"])); a = self.ask("/code rover files")["a"]; self.assertIn("drive.py", a); self.assertIn("return x + 2", self.ask("/code rover show drive.py")["a"]); a = self.ask("/code rover test")["a"]; self.assertRegex(a, r"(?i)fail"); self.assertNotIn("root:", self.ask("/code rover show ../../etc/passwd")["a"])
        Model.reply = lambda b: json.dumps({"language": "Python", "fixes": [{"line": 2, "new_code": "    return x * 2", "why": "Double is times 2."}]}); r = self.ask("/code rover fix double in drive.py so it multiplies by 2"); print("coding helper:", r["a"][:300]); self.assertIn("return x + 2", open(os.path.join(d, "drive.py")).read(), "nothing changes before you say yes"); self.assertIn("the tests pass with this change", r["a"]); self.assertIn("-    return x + 2\n+    return x * 2", r["a"]); r = self.ask("Apply", chat=self.chat); print("after:", r["a"][:200]); self.assertIn("return x * 2", open(os.path.join(d, "drive.py")).read())
        self.refused(lambda: self.code( action="add", name="all", path=os.path.expanduser("~"))); self.refused(lambda: self.code( action="add", name="win", path="C:\\Windows" if os.name == "nt" else "/etc")); self.code( action="remove", name="rover"); self.assertNotIn("rover", str(self.code()["folders"]))
    def test_asks_before_running_code(self): self.post("me/update", ask_code=True); Model.reply = "```python\nprint(6 * 7)\n```"; a = self.ask("Write a Python program that prints 6 times 7")["a"]; self.post("me/update", ask_code=False); self.assertNotIn("It printed", a); self.assertIn("It printed", self.ask("Write a Python program that prints 6 times 7 again")["a"])
    def test_long_chats_and_a_warm_model(self):
        big = "Gears are useful for robots. " * 40; Model.reply = big; self.ask("Remember for this chat: the code word is KIWI"); c = self.chat
        for i in range(9): self.ask("Tell me more about gear number %d" % i, chat=c)
        sent = [sum(len(str(m.get("content"))) for m in b["messages"]) for b in Model.sent if b.get("messages")]; print("letters sent:", sent[:3], "...", sent[-6:]); self.assertLess(max(sent), 24000, "a long chat still fits"); self.assertGreater(self.b.call("/api/chat?id=" + c)["chat"]["summarized"], 0); self.assertTrue(any(str(b.get("keep_alive", "")) not in ("", "0") for b in Model.sent), Model.sent[-1].keys())
    def test_two_step_verification(self):
        from test_accounts import PASSWORD, sign_up; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brain")); import accounts; b = sign_up(self.a.other(), "two@example.com", "Tess"); r = b.call("/api/me/2fa", {"method": "app"}); self.assertIn("Akshaj%20Chatbot", r["link"]); self.assertNotIn("Pi%20AI", r["link"]); self.refused(lambda: b.call("/api/me/2fa/verify", {"token": r["token"], "code": "000000"})); b.call("/api/me/2fa/verify", {"token": r["token"], "code": accounts.totp(r["secret"])})
        time.sleep(31) if os.environ.get("SLOW") else None; c = self.a.other(); post = lambda p, **k: c.call("/api/auth/" + p, k); self.b_code = None
        try: t = post("email", email="two@example.com")["token"]
        except urllib.error.HTTPError: time.sleep(31); t = post("email", email="two@example.com")["token"]        # (a second code within 30 seconds isn't sent)
        v = post("email/verify", token=t, code=c.call("/pc/code")["code"]); acc = (v.get("accounts") or [{}])[0].get("id", ""); r2 = post("login", token=v.get("token", t), account=acc, password=PASSWORD); self.assertFalse(r2.get("signed_in"), r2); self.refused(lambda: post("2fa", token=r2["token"], code="000000")); self.assertTrue(post("2fa", token=r2["token"], code=accounts.totp(r["secret"]))["signed_in"]); b.call("/api/me/2fa/off", {"password": PASSWORD})
    def test_remembers_what_you_build(self):
        self.ask("I'm building a line follower with an Arduino Nano and an L298N"); self.assertFalse(self.post("chat/memory", action="list").get("builds"), "off unless you turn it on"); self.post("chat/memory", action="builds_on", arg=True); self.ask("I'm building a line follower with an Arduino Nano and an L298N"); got = self.post("chat/memory", action="list")["builds"]; self.assertEqual(len(got), 1); self.assertTrue(any("L298N" in p for p in got[0]["parts"]), got)
        Model.seen.clear(); self.ask("Why does my robot turn too slowly?"); self.assertIn("L298N", "\n".join(Model.seen)); Model.seen.clear(); self.ask("Who painted sunflowers?"); self.assertNotIn("L298N", "\n".join(Model.seen)); self.post("chat/memory", action="build_delete", arg=got[0]["id"]); self.post("chat/memory", action="builds_on", arg=False)
    def test_profile_picture_and_errors(self): Model.reply = "EMOJI: \U0001f680 COLORS: #112233 #445566"; p = self.post("me/avatar/ai", description="a rocket"); self.assertEqual((p["emoji"], p["c1"], p["c2"]), ("\U0001f680", "#112233", "#445566")); Model.reply = "no idea"; self.assertTrue(self.post("me/avatar/ai", description="a robot")["emoji"]); self.assertEqual(self.b.call("/api/errors")["errors"], [])


del B                                                            # (or its own tests run here too)


if __name__ == "__main__": unittest.main(verbosity=1)
