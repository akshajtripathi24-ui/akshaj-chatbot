"""Two people use the same computer: accounts, chats, memory, projects and the API, and nobody sees the other's things."""
import json, os, re, sys, time, unittest, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_everyday import App, PC
sys.path.insert(0, os.path.join(PC, "brain"))
PASSWORD = "bolts-and-robots-7"


def sign_up(b, email, name):
    t = b.call("/api/auth/email", {"email": email})["token"]; code = b.call("/pc/code")["code"]; v = b.call("/api/auth/email/verify", {"token": t, "code": code})
    r = b.call("/api/auth/signup", {"token": v.get("token", t), "username": name, "password": PASSWORD}); assert r.get("signed_in"), r; return b


class Accounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.a = App(8798); cls.sam, cls.mia = sign_up(cls.a.other(), "sam@example.com", "Sam"), sign_up(cls.a.other(), "mia@example.com", "Mia")
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def refused(self, f, *codes):
        with self.assertRaises(urllib.error.HTTPError) as e: f()
        self.assertIn(e.exception.code, codes, e.exception.url); return json.loads(e.exception.read() or b"{}")
    def message(self, b): return b.call("/api/chat?id=" + b.chat)["chat"]["messages"][-1]
    def chats(self, b): return b.call("/api/chat")["chats"]

    def on_disk(self, word):
        """The saved files that have this word in them, unlocked."""
        out = []
        for root, _, names in os.walk(os.path.join(self.a.home, "pc", "brain", "data")):
            for n in names:
                with open(os.path.join(root, n), "rb") as f:
                    if word in f.read(): out.append(n)
        return out

    def test_chats(self):
        s = self.sam; s.ask("How many r are in strawberry?"); cid = s.chat; post = lambda p, **k: s.call("/api/chat/" + p, {"chat": cid, **k}); mine = lambda: next(c for c in self.chats(s) if c["id"] == cid)
        self.assertTrue(post("rename", title="Berry count")["ok"]); self.assertEqual(mine()["title"], "Berry count"); post("star", on=True); self.assertTrue(mine().get("starred")); post("folder", folder="School"); self.assertEqual(mine().get("folder"), "School")
        self.assertIn(cid, json.dumps(s.call("/api/chat/search", {"words": "strawberry"}))); m = self.message(s); self.assertTrue(post("pin", time=m["time"])["ok"]); self.assertTrue(post("react", time=m["time"], index=0, emoji="\U0001f44d")["ok"])
        s.call("/api/chat/edit", {"chat": cid, "text": "How many r are in raspberry?", "index": 0}); time.sleep(1); m = self.message(s); self.assertIn("raspberry", m["you"]); self.assertIn("3", m["answers"][0]["a"]); self.assertTrue(s.call("/api/chat/branch", {"chat": cid, "index": 0, "to": 0})["ok"]); self.assertIn("strawberry", self.message(s)["you"])
        self.assertGreater(s.call("/api/chat/stats", {})["chats"] if "chats" in s.call("/api/chat/stats", {}) else 1, 0)

    def test_nobody_sees_the_others_chats(self):
        self.sam.ask("My secret word is PINEAPPLE"); cid = self.sam.chat; self.assertNotIn("PINEAPPLE", json.dumps(self.mia.call("/api/chat"))); self.assertEqual(self.mia.call("/api/chat/search", {"words": "PINEAPPLE"})["hits"], [])
        for who in (self.mia, self.a):
            try: got = who.raw("/api/chat?id=" + cid)
            except urllib.error.HTTPError as e: got = e.read()
            self.assertNotIn(b"PINEAPPLE", got)
        self.mia.call("/api/chat/rename", {"chat": cid, "title": "mine now"}); self.assertNotIn("mine now", json.dumps(self.chats(self.sam)))
        try: self.mia.call("/api/chat/delete", {"chat": cid})
        except urllib.error.HTTPError: pass
        self.assertIn(cid, [c["id"] for c in self.chats(self.sam)])
        up = self.sam.call("/api/files/upload", b"PINEAPPLE pizza", X_File_Name="s.txt")["id"]
        for who in (self.mia, self.a): self.refused(lambda: who.raw("/api/file?id=" + up), 401, 403, 404)

    def test_saved_files_are_locked(self):
        self.sam.ask("My secret word is MANGO"); self.sam.ask("Remember that my favorite fruit is MANGO"); self.sam.call("/api/files/upload", b"MANGO juice", X_File_Name="m.txt"); time.sleep(1); self.assertEqual(self.on_disk(b"MANGO"), [], "written to the disk without a lock")

    def test_memory(self):
        s = self.sam; s.ask("Remember that my robot is called Bolt"); self.assertIn("Bolt", json.dumps(s.call("/api/chat/memory", {"action": "list"}))); self.assertNotIn("Bolt", json.dumps(self.mia.call("/api/chat/memory", {"action": "list"}))); self.assertIn("Bolt", s.ask("What do you remember about me?")["a"])
        s.ask("Forget that my robot is called Bolt"); self.assertNotIn("Bolt", json.dumps(s.call("/api/chat/memory", {"action": "list"})["items"]))

    def test_projects(self):
        s = self.sam; r = s.call("/api/projects", {"action": "save", "name": "Rover", "instructions": "Always answer in metric"}); p = next(x for x in r["projects"] if x["name"] == "Rover"); self.assertEqual(p["instructions"], "Always answer in metric"); self.assertNotIn("Rover", json.dumps(self.mia.call("/api/projects", {})))
        s.call("/api/projects", {"action": "delete", "id": p["id"]}); self.assertNotIn("Rover", json.dumps(s.call("/api/projects", {})))

    def test_api(self):
        from piai_client import PiAI, PiAIError
        self.refused(lambda: self.a.call("/api/keys", {"action": "make", "name": "x"}), 401); key = self.sam.call("/api/keys", {"action": "make", "name": "my robot"})["key"]; pi = PiAI(self.a.url, key)
        self.assertIn("120", pi.ask("What is 15% of 800?")); r = pi.messages([{"role": "user", "content": "What is 15% of 800?"}]); self.assertEqual((r["type"], r["role"], r["stop_reason"]), ("message", "assistant", "end_turn")); self.assertGreater(r["usage"]["output_tokens"], 0)
        c = pi.chat(); c.say("Hello"); self.assertTrue(c.say("And again")); self.assertEqual(set(pi.ask_json("Name a planet", {"type": "object", "properties": {"planet": {"type": "string"}, "moons": {"type": "integer"}}, "required": ["planet", "moons"]})), {"planet", "moons"})
        tool = [{"name": "get_weather", "description": "Weather in a city", "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}]; r = pi.messages([{"role": "user", "content": "Weather in Paris?"}], tools=tool, tool_choice={"type": "tool", "name": "get_weather"}); self.assertEqual((r["stop_reason"], r["content"][-1]["name"]), ("tool_use", "get_weather"))
        post = lambda path, body, k=key: urllib.request.urlopen(urllib.request.Request(self.a.url + path, json.dumps(body).encode(), {"Content-Type": "application/json", "x-api-key": k}), timeout=30).read().decode()
        self.assertGreater(json.loads(post("/v1/messages/count_tokens", {"messages": [{"role": "user", "content": "one two three"}]}))["input_tokens"], 0); events = re.findall(r"event: (\w+)", post("/v1/messages", {"stream": True, "max_tokens": 50, "messages": [{"role": "user", "content": "Hi"}]})); self.assertEqual((events[0], events[-1]), ("message_start", "message_stop")); self.assertIn("content_block_delta", events)
        import base64; f = json.loads(post("/v1/files", {"filename": "a.txt", "data": base64.b64encode(b"hello file").decode()})); get = lambda p, k=key: urllib.request.urlopen(urllib.request.Request(self.a.url + p, headers={"x-api-key": k}), timeout=30).read(); self.assertEqual(get("/v1/files/%s/content" % f["id"]), b"hello file")
        other = self.mia.call("/api/keys", {"action": "make", "name": "mia"})["key"]; self.refused(lambda: get("/v1/files/%s/content" % f["id"], other), 404); self.refused(lambda: post("/v1/messages", {"messages": []}, "piai-made-up"), 401)
        for _ in range(30):
            try: PiAI(self.a.url, other).ask("What is 2 + 2?")
            except PiAIError as e: self.assertRegex(str(e), r"minute|many"); break
        else: self.fail("no limit on requests")
        mine = self.sam.call("/api/keys", {})["keys"]; self.assertNotIn(key, json.dumps(mine)); self.sam.call("/api/keys", {"action": "revoke", "id": mine[0]["id"]}); self.assertRaises(PiAIError, pi.ask, "Hi")

    def test_your_data_and_leaving(self):
        def saved():
            d = os.path.join(self.a.home, "pc", "brain", "data"); return set(os.listdir(os.path.join(d, "chats"))) if os.path.isdir(os.path.join(d, "chats")) else set(), len(json.load(open(os.path.join(d, "accounts", "accounts.json"), encoding="utf-8")))
        before = saved(); b = sign_up(self.a.other(), "leo@example.com", "Leo"); b.ask("My secret word is KIWI"); time.sleep(1); self.assertEqual((len(saved()[0]), saved()[1]), (len(before[0]) + 1, before[1] + 1)); self.assertIn(b"KIWI", b.raw("/api/me/export")); self.assertIn("Downloaded", json.dumps(b.call("/api/audit", {}))); self.assertEqual(len(b.call("/api/devices", {})["devices"]), 1)
        self.refused(lambda: b.call("/api/me/delete", {"password": "wrong-password-1"}), 400); b.call("/api/me/delete", {"password": PASSWORD}); self.refused(lambda: b.raw("/api/me/export"), 401); self.assertEqual(saved(), before, "something of the deleted account is still on the disk")

    def test_weak_passwords_and_guests(self):
        b = self.a.other(); t = b.call("/api/auth/email", {"email": "kim@example.com"})["token"]; v = b.call("/api/auth/email/verify", {"token": t, "code": b.call("/pc/code")["code"]}); self.refused(lambda: b.call("/api/auth/signup", {"token": v.get("token", t), "username": "Kim", "password": "123"}), 400)
        g = self.a.other(); g.call("/api/auth/guest", {}); g.ask("My secret word is PAPAYA"); g2 = self.a.other(); g2.call("/api/auth/guest", {}); self.assertNotIn("PAPAYA", json.dumps(g2.call("/api/chat")))


if __name__ == "__main__": unittest.main(verbosity=1)
