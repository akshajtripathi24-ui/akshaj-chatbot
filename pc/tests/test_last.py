"""The last corners: your own scripts, the terminal, programs that use the API, the memory guard, and what goes to the AI."""
import json, os, re, subprocess, sys, tempfile, time, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_accuracy, test_assistant
from test_accuracy import Web
from test_everyday import Model
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Last(unittest.TestCase):
    ask, last, file, made, post, refused = (getattr(test_assistant.Assistant, n) for n in ("ask", "last", "file", "made", "post", "refused"))
    @classmethod
    def setUpClass(cls):
        A = test_accuracy.Accuracy; test_accuracy.Web, real = test_assistant.Search, test_accuracy.App; test_accuracy.App = lambda port: real(8810); cls.hooks = tempfile.mkdtemp(); cls.out = os.path.join(cls.hooks, "out.txt")
        with open(os.path.join(cls.hooks, "file-uploaded.py"), "w") as f: f.write("import os\nopen(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out.txt'), 'a').write(os.environ['PI_NAME'] + '|' + os.environ['PI_EVENT'])\nprint('saw it')\n")
        os.chmod(os.path.join(cls.hooks, "file-uploaded.py"), 0o755)
        if os.name == "nt": open(os.path.join(cls.hooks, "chat-finished.ps1"), "w").write("Write-Output \"done: $env:PI_EVENT\"")
        else: open(os.path.join(cls.hooks, "chat-finished.sh"), "w").write("#!/bin/sh\necho done: $PI_EVENT\n"); os.chmod(os.path.join(cls.hooks, "chat-finished.sh"), 0o755)
        os.environ["PI_HOOKS"] = cls.hooks
        try: A.setUpClass()
        finally: test_accuracy.Web, test_accuracy.App = Web, real; os.environ.pop("PI_HOOKS")
        cls.a, cls.b, cls.web = A.a, A.b, A.web
    @classmethod
    def tearDownClass(cls): cls.a.close(); cls.web.shutdown()
    def setUp(self): Web.down = False; Web.asked.clear(); Model.seen.clear(); Model.sent.clear()
    def tearDown(self): Model.reply = "This is the pretend model."
    def wait(self, look, seconds=20):
        end = time.time() + seconds
        while time.time() < end:
            got = look()
            if got: return got
            time.sleep(0.2)
        self.fail("nothing came")

    def test_your_own_scripts_run(self):
        self.file("robot plan.txt", "Two wheels."); self.assertIn("robot plan.txt|file-uploaded", self.wait(lambda: os.path.exists(self.out) and open(self.out).read())); self.ask("My secret is PAPAYA"); runs = self.wait(lambda: (lambda r: r if {x["event"] for x in r} >= {"file-uploaded", "chat-finished"} else None)(self.b.call("/api/hooks")["runs"]))
        for r in runs: self.assertTrue(r["ok"], r)
        self.assertIn("done: chat-finished", str(runs)); self.assertNotIn("PAPAYA", str(runs)); two = test_assistant.sign_up(self.a.other(), "nosy@example.com", "Nosy"); self.refused(lambda: two.call("/api/hooks"), 403)
    def test_in_a_terminal(self):
        key = self.post("keys", action="make", name="terminal")["key"]; Model.reply = "Hello from the terminal."; r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(PC, "terminal.py")], input="Tell me something\nWhat is 6 * 7?\n/new\n/quit\n", capture_output=True, text=True, encoding="utf-8", timeout=60, env={**os.environ, "PIAI_KEY": key, "SELF_PORT": "8810"})
        self.assertIn("Hello from the terminal.", r.stdout, r.stderr); self.assertIn("42", r.stdout); self.assertIn("new conversation", r.stdout); self.assertIn("Akshaj Chatbot at http://127.0.0.1:8810", r.stdout); self.assertNotRegex(r.stdout, "Pi AI|[\U0001f000-\U0001faff]")
    def test_a_program_that_asks(self):
        sys.path.insert(0, os.path.join(PC, "brain")); from piai_client import PiAI, PiAIError; pi = PiAI(self.a.url, self.post("keys", action="make", name="program")["key"]); Model.reply = "Sensors."; self.assertEqual(pi.ask("Why do robots need eyes?"), "Sensors."); c = pi.chat(); c.say("My robot is Bolt"); Model.seen.clear(); c.say("What did I say?"); self.assertIn("My robot is Bolt", "\n".join(Model.seen))
        self.assertTrue(pi.ask_json("Name a planet", {"type": "object", "properties": {"planet": {"type": "string"}}, "required": ["planet"]})["planet"]); self.assertRaises(PiAIError, PiAI(self.a.url, "piai-wrong").ask, "Hi")
    def test_memory_guard(self): self.assertGreater(self.wait(lambda: self.b.call("/api/health")["watchdog"]["free_mb"]), 100); self.assertFalse(self.b.call("/api/health")["watchdog"]["low"])
    def test_what_goes_to_the_ai(self):
        """Short questions stay short, and the start is always the same, so the AI doesn't have to read it again."""
        self.ask("Why is the sky blue?"); self.ask("And why is grass green?", chat=self.chat); big = [b["messages"] for b in Model.sent if b.get("stream") and len(b["messages"][0]["content"]) > 700]; self.assertGreaterEqual(len(big), 2); n = [sum(len(m["content"]) for m in x) for x in big]; print("letters:", n); self.assertLess(n[0], 2600); a, b = big[0][0]["content"], big[1][0]["content"]; same = len(os.path.commonprefix([a, b])); print("the same start:", same, "of", len(a)); self.assertGreater(same, 0.6 * len(a))
    def test_looks_things_up_while_it_fixes_your_spelling(self):
        when = {}
        def reply(b):
            t = str(b.get("prompt") or (b.get("messages") or [{}])[-1].get("content"))
            if "tal is Mount" in t and "Fix" in t + str(b): time.sleep(1.5); when["fixed"] = time.time(); return "How tall is Mount Zorb?"
            return "Mount Zorb is 4,321 metres tall."
        Model.reply = reply; seen = []; add = Web.asked.append; t0 = time.time(); r = self.b.call("/api/chat/send", {"text": "How tal is Mount Zorb?", "compare": False, "suggest": False}); self.chat = r["chat"]["id"]; first = None
        while time.time() - t0 < 15 and first is None: first = time.time() if any("Zorb" in u for u in Web.asked) else None; time.sleep(0.01)
        a = self.last(); self.assertIn("4,321", a["a"]); print("looked up after %.2f s, spelling done after %.2f s" % (first - t0, when.get("fixed", 0) - t0)); self.assertLess(first, when["fixed"], "it didn't wait")
    def test_related_and_honest_about_weak_spots(self):
        r = self.ask("Tell me about Mount Zorb"); self.assertTrue(r["related"], r["sources"]); sys.path.insert(0, os.path.join(PC, "brain")); sys.path.insert(0, PC); import app; app.install(); import chat
        p = os.path.join(tempfile.mkdtemp(), "c.json"); c = chat.Calibration(p); [c.note("how many", i % 3 == 0) for i in range(12)]; self.assertEqual(c.rate("how many"), (4, 12)); self.assertEqual(chat.Calibration(p).rate("how many"), (4, 12), "kept after a restart"); self.assertEqual(c.rate("why"), (0, 0)); self.assertNotIn("Zorb", open(p).read())
    def test_two_accounts_on_one_browser(self):
        one = test_assistant.sign_up(self.a.other(), "anna@example.com", "Anna"); test_assistant.sign_up(one, "bert@example.com", "Bert"); rows = one.call("/api/auth/device")["accounts"]; self.assertEqual({r["name"] for r in rows}, {"Anna", "Bert"}, rows); other = next(r for r in rows if r["name"] == "Anna"); one.call("/api/auth/switch", {"aid": other["aid"]}); self.assertEqual(one.call("/api/me")["name"], "Anna")
    def test_morning_email(self):
        self.post("train/settings", digest="sam@example.com"); self.assertEqual(self.b.call("/api/train")["settings"]["digest"], "sam@example.com"); self.post("train/settings", digest="not an address"); self.assertEqual(self.b.call("/api/train")["settings"]["digest"], ""); sys.path.insert(0, PC); import app; server = app.install()
        lab = type("L", (), {"train": type("T", (), {"report": lambda s: {"facts": 3, "score": [4, 5], "fixed": [{"q": "Who?", "a": "Ada"}], "new_unknown": [{"q": "What?", "a": "Glue", "url": "u", "title": "t"}]}})()})(); t = server.digest_text(lab); self.assertIn("80%", t); self.assertIn("Who? Ada", t); self.assertNotIn("Pi AI", t)
    def test_a_form_for_a_board_it_doesnt_know(self): r = self.ask("Design a PCB for a smartphone"); self.assertTrue(r["pcb_form"]); self.assertIn("I can design these boards", r["a"])
    def test_units_stay_in_every_step(self): r = self.ask("How long does it take to travel 150 km at 60 km/h?"); text = r["a"] + json.dumps(r.get("engine") or {}); print(text[:300]); self.assertRegex(r["a"], r"2\.5 ?h|2 hours|2 h"); self.assertRegex(text, r"150 km.*60 km/h|km/h")


if __name__ == "__main__": unittest.main(verbosity=1)
