"""Do your settings really reach the AI? The pretend model writes down everything it's told."""
import json, os, sys, time, unittest, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_everyday import App, Model
from test_accounts import sign_up
Q = "Why do robots need sensors?"


class Personal(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.a = App(8800); cls.n = 0
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def setUp(self): Personal.n += 1; self.b = sign_up(self.a.other(), "p%d@example.com" % self.n, "Pat")
    def told(self, q=Q, **more):
        """What the model was told while it answered this."""
        Model.seen.clear(); r = self.b.call("/api/chat/send", {"text": q, "compare": False, "suggest": False, **more}); self.b.chat = r["chat"]["id"]; end = time.time() + 40
        while time.time() < end:
            s = self.b.call("/api/chat?id=" + self.b.chat)
            if not s.get("busy") and (s["chat"]["messages"][-1].get("answers") or s["chat"]["messages"][-1].get("error")): self.last = s["chat"]["messages"][-1]; return "\n".join(Model.seen)
            time.sleep(0.05)
        self.fail("no answer")
    def me(self, **k): return self.b.call("/api/me/update", k)
    def memory(self, action, arg=None): return self.b.call("/api/chat/memory", {"action": action, "arg": arg})

    def test_about_you(self):
        self.assertNotIn("Captain", self.told()); self.me(nickname="Captain", pronouns="they/them", interests=["chess"], about="I am in 10th grade", prefs="Always give an example", extra_system="Use metric units"); t = self.told("How do solar panels work?")
        for w in ("Captain", "they/them", "chess", "10th grade", "Always give an example", "Use metric units"): self.assertIn(w, t)
        self.me(ai_name="Bolt"); self.assertIn("Bolt", self.told("How do magnets work?")); self.told("Who are you?"); self.assertIn("I'm Bolt", self.last["answers"][0]["a"])

    def test_style_length_and_mode(self):
        self.assertIn("Keep it to 1 or 2 sentences", self.told(length="short")); self.assertIn("longer, detailed answer", self.told(length="long")); self.assertIn("formal and precise", self.told(style="formal")); self.assertIn("one guiding question", self.told(mode="study"))
        self.me(chat_style={"length": "short", "tone": "simple"}); self.assertIn("10-year-old", self.told()); s = self.b.call("/api/skills", {"action": "cmd_add", "arg": {"name": "pirate", "prompt": "Answer like a pirate:"}}); self.assertIn("Answer like a pirate", self.told("/pirate what is a servo"))

    def test_memory_is_used_and_can_be_off(self):
        self.memory("add", "My robot Zappy uses an ESP32"); self.assertIn("Zappy uses an ESP32", self.told("Which board does my robot Zappy use?")); self.memory("toggle", False); self.assertNotIn("ESP32", self.told("Which board does my robot Zappy use again?")); self.memory("toggle", True)
        i = self.memory("list")["items"][0]["id"]; self.assertEqual(self.memory("delete", i)["items"], []); self.memory("goal_add", "Learn Python loops"); self.assertIn("Learn Python loops", json.dumps(self.memory("list")))

    def test_private_chats(self):
        self.told("My robot is called Quark", incognito=True); cid = self.b.chat; time.sleep(1); data = os.path.join(self.a.home, "pc", "brain", "data", "chats"); self.assertNotIn(cid + ".json", [f for _, _, fs in os.walk(data) for f in fs]); self.assertNotIn("Quark", self.told("What do you know about my robot?")); self.assertNotIn("Quark", self.told("Do you remember what my robot was called last time in the other chat?")); self.assertEqual(self.b.call("/api/chat/search", {"words": "Quark"})["hits"], []); self.assertNotIn(b"Quark", self.b.raw("/api/me/export")); self.assertNotIn("quark", json.dumps(self.b.call("/api/chat/stats", {})).lower())
        self.told("My lamp is called Photon"); self.assertTrue(self.b.call("/api/chat/search", {"words": "Photon"})["hits"], "normal chats are still found"); self.assertIn("Photon", self.told("Do you remember what my lamp was called last time in the other chat?"))

    def test_projects_and_skills(self):
        f = self.b.call("/api/files/upload", b"The Rover project uses a 7.4 V LiPo battery.", X_File_Name="rover.txt")["id"]; r = self.b.call("/api/projects", {"action": "save", "name": "Rover", "instructions": "Talk like an engineer", "files": [f]}); p = r["projects"][0]["id"]
        t = self.told("What battery does the Rover use?", project=p); self.assertIn("Talk like an engineer", t); self.assertIn("7.4 V LiPo", t); self.assertNotIn("Talk like an engineer", self.told("What battery is best?"))
        self.b.call("/api/skills", {"action": "add", "arg": {"name": "Haiku", "when": "haiku", "instructions": "Use 5, 7 and 5 syllables"}}); self.assertIn("5, 7 and 5 syllables", self.told("Write a haiku about rain")); self.assertNotIn("5, 7 and 5 syllables", self.told("Why is the sky blue?"))

    def test_your_own_facts(self): self.b.call("/api/kb", {"action": "add", "arg": {"text": "My weather station is on the garage roof"}}); self.assertIn("garage roof", self.told("Where is my weather station?"))

    def test_answers_become_files(self):
        self.told("Why is the sky blue?"); m = self.last
        for kind, starts in (("docx", b"PK"), ("pdf", b"%PDF"), ("md", b"# ")): r = self.b.call("/api/chat/makefile", {"chat": self.b.chat, "time": m["time"], "index": 0, "kind": kind}); self.assertTrue(self.b.raw("/api/file?id=" + (r.get("id") or r["file"]["id"])).startswith(starts), kind)
        self.assertTrue(self.b.raw("/api/chat/pdf", json.dumps({"markdown": "# Hi\n\nThere", "title": "T"}).encode()).startswith(b"%PDF"))

    def test_app_data_and_code(self):
        put = lambda **k: self.b.call("/api/artifact/data", {"app": "game", **k}); put(key="score", value=42, write=True); self.assertEqual(put(key="score")["value"], 42); other = sign_up(self.a.other(), "q%d@example.com" % self.n, "Quin"); self.assertNotEqual(other.call("/api/artifact/data", {"app": "game", "key": "score"})["value"], 42)
        r = self.b.call("/api/run", {"code": "print(6 * 7)"}); self.assertIn("42", r["output"]); self.assertTrue(self.b.call("/api/run", {"code": "import os"})["blocked"])

    def test_backup_and_limits(self):
        self.told("My secret word is LYCHEE"); saved = self.b.raw("/api/me/export"); self.b.call("/api/chat/delete", {"chat": self.b.chat}); self.assertNotIn("LYCHEE", json.dumps(self.b.call("/api/chat/search", {"words": "LYCHEE"})["hits"])); self.assertEqual(self.b.call("/api/chat/restore", {"data": json.loads(saved)})["added"]["chats"], 1); self.assertTrue(self.b.call("/api/chat/search", {"words": "LYCHEE"})["hits"])
        self.me(kid_safe=True); self.assertTrue(self.b.call("/api/me")["kid_safe"]); self.told("Tell me about beer brewing"); self.told("Undo test"); self.assertEqual(self.b.call("/api/me/password", {"old": "bolts-and-robots-7", "new": "new-password-88"}).get("error"), None)
        with self.assertRaises(urllib.error.HTTPError): self.b.call("/api/me/password", {"old": "bolts-and-robots-7", "new": "another-pass-99"})


if __name__ == "__main__": unittest.main(verbosity=1)
