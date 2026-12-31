"""Updating and going back, for real: the app is replaced and opens again. GitHub is pretend. python pc/tests/test_versions.py"""
import http.server, io, json, os, shutil, sys, tempfile, threading, time, unittest, urllib.error, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PC)
from test_everyday import App
from test_accounts import sign_up, PASSWORD
NEWEST = json.load(open(os.path.join(PC, "versions.json"), encoding="utf-8"))[0]["version"]


class Hub(http.server.BaseHTTPRequestHandler):
    """9.9 works, 9.2 crashes when it starts, 9.3 is half a download, 9.4 has a file that wants to go somewhere else"""
    asked, busy, top = [], False, "9.9"
    SHA = {"9.9": "a" * 40, "9.2": "b" * 40, "9.3": "c" * 40, "9.4": "d" * 40, NEWEST: "e" * 40}
    def log_message(self, *a): pass
    def do_GET(self):
        Hub.asked.append(self.path); code, data = 200, b""
        if Hub.busy: code = 403
        elif "/actions/runs" in self.path: data = json.dumps({"workflow_runs": [{"head_sha": Hub.SHA[Hub.top], "conclusion": "success"}]}).encode()
        elif self.path.endswith("/versions.json"): data = json.dumps(self.rows()).encode()
        elif "/archive/" in self.path: v = next(k for k, s in Hub.SHA.items() if s in self.path); data = self.zip(v)
        else: code = 404
        self.send_response(code); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    @classmethod
    def rows(cls): return [{"version": v, "date": "2027-01-0%d" % (i + 1), "commit": cls.SHA[v] if v != cls.top else None, "new": ["Thing <b>%s</b>" % v]} for i, v in enumerate(sorted(cls.SHA, key=lambda v: (v != cls.top, v)))]
    def zip(self, v):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for d, ds, fs in os.walk(PC):
                ds[:] = [x for x in ds if x not in ("data", "__pycache__", "tests", "docs", "bench")]
                for f in fs:
                    p = os.path.join(d, f); name = "repo-%s/pc/%s" % (v, os.path.relpath(p, PC).replace(os.sep, "/")); data = open(p, "rb").read()
                    if f == "config.json" or (v == "9.3" and f == "server.py"): continue
                    if f == "versions.json" and os.path.dirname(p) == PC: data = json.dumps([{"version": v, "date": "2027-01-01", "new": []}]).encode()
                    if v == "9.2" and f == "app.py": data = b"raise SystemExit(5)\n"
                    z.writestr(name, data)
            z.writestr("repo-%s/pc/only-in-%s.py" % (v, v.replace(".", "-")), "x = 1\n"); z.writestr("repo-%s/pc/brain/data/evil.json" % v, "{}"); z.writestr("repo-%s/index.html" % v, "the website")
            if v == "9.4": z.writestr("repo-9.4/pc/../../../evil.py", "x = 1")
        return out.getvalue()


class Versions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hub); threading.Thread(target=cls.hub.serve_forever, daemon=True).start()
        os.environ["AKSHAJ_CHATBOT_GITHUB"] = "http://127.0.0.1:%d" % cls.hub.server_port
        try: cls.a = App(8814)
        finally: os.environ.pop("AKSHAJ_CHATBOT_GITHUB")
        cls.pc = os.path.join(cls.a.home, "pc"); cls.guest = cls.a; cls.a = sign_up(cls.a.other(), "sam@example.com", "Sam"); cls.mia = sign_up(cls.a.other(), "mia@example.com", "Mia")
    @classmethod
    def tearDownClass(cls):
        import subprocess
        if os.name == "nt": subprocess.run(["powershell", "-NoProfile", "-Command", "Get-NetTCPConnection -LocalPort 8814 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"], capture_output=True)
        else: subprocess.run(["pkill", "-9", "-f", os.path.join(cls.pc, "app.py")])
        cls.guest.close(); cls.hub.shutdown()
    def refused(self, code, **body):
        with self.assertRaises(urllib.error.HTTPError) as e: self.a.call("/pc/versions", body)
        self.assertEqual(e.exception.code, code); return json.loads(e.exception.read())["error"]
    def sign_in(self):
        b = self.a; t = b.call("/api/auth/email", {"email": "sam@example.com"})["token"]; v = b.call("/api/auth/email/verify", {"token": t, "code": b.call("/pc/code")["code"]}); self.assertTrue(b.call("/api/auth/login", {"token": v.get("token", t), "account": v["accounts"][0]["id"], "password": PASSWORD})["signed_in"])
    def switch(self, v, seconds=60):
        """Asks for it, and gives back how it went: an error, or what the app says after it opened again."""
        self.a.call("/pc/versions", {"do": "switch", "version": v}); end = time.time() + seconds; self.steps = []
        while time.time() < end:
            try:
                s = self.a.call("/pc/versions"); self.steps.append(s["step"])
                if s.get("error") or s.get("result"): return s
            except (urllib.error.HTTPError) as e:
                if e.code != 403: raise
                self.sign_in()                                   # (everybody is signed out when the app closes: the keys to the chats are only in memory)
            except OSError: pass
            time.sleep(0.2)
        self.fail("it never came back: %s %s" % (self.steps[-3:], open(os.path.join(self.a.home, "updates", "log.txt")).read()[-800:]))
    def test_everything_in_order(self):
        a = self.a; end = time.time() + 15
        while not (s := a.call("/pc/versions"))["list"] and time.time() < end: time.sleep(0.2)
        self.assertEqual((s["version"], s["newest"], s["note"], s["auto"]), (NEWEST, "9.9", True, True)); self.assertNotIn("commit", str(s["list"])); self.assertEqual([r["version"] for r in s["list"]], ["9.9", "9.4", "9.3", "9.2", NEWEST])
        n = len(Hub.asked); a.call("/pc/versions"); a.call("/pc/versions"); time.sleep(0.5); self.assertEqual(len(Hub.asked), n, "it asked GitHub again on the same day"); self.assertTrue(all("@" not in x and "?" not in x or "branch=main" in x for x in Hub.asked))
        s = a.call("/pc/versions", {"do": "hide"}); self.assertFalse(s["note"]); self.assertFalse(a.call("/pc/versions", {"do": "auto", "on": False})["auto"]); a.call("/pc/versions", {"do": "auto", "on": True})
        # things that can't work change nothing
        self.assertIn("don't know", self.refused(409, do="switch", version="7.7")); self.assertIn("have now", self.refused(409, do="switch", version=NEWEST)); self.refused(409, do="explode")
        with self.assertRaises(urllib.error.HTTPError) as e: a.call("/pc/versions", {"do": "check"}, Origin="http://evil.example")
        self.assertEqual(e.exception.code, 403); Hub.busy = True; self.assertIn("busy", self.refused(409, do="check")); Hub.busy = False
        before = {f: open(os.path.join(self.pc, f), "rb").read() for f in ("app.py", "versions.json", "brain/server.py")}; same = lambda: self.assertEqual(before, {f: open(os.path.join(self.pc, f), "rb").read() for f in before})
        self.assertIn("isn't complete", self.switch("9.3")["error"]); same(); self.assertIn("strange file", self.switch("9.4")["error"]); same(); self.assertFalse(os.path.exists(os.path.join(os.path.dirname(a.home), "evil.py")))
        # a version that crashes: the old one comes back, with the chats
        a.ask("Remember the blue robot"); chat = a.chat; s = self.switch("9.2"); self.assertEqual((s["version"], s["result"]["ok"], s["result"]["version"]), (NEWEST, False, "9.2"), s); self.assertIn("didn't start", s["result"]["why"]); same(); self.assertFalse(os.path.exists(os.path.join(self.pc, "only-in-9-2.py"))); self.assertIn("blue robot", str(a.call("/api/chat?id=" + chat)))
        # an update that works
        s = self.switch("9.9"); self.assertEqual((s["version"], s["result"]["ok"]), ("9.9", True), s); self.assertTrue(os.path.exists(os.path.join(self.pc, "only-in-9-9.py"))); self.assertFalse(os.path.exists(os.path.join(self.pc, "brain", "data", "evil.json"))); self.assertIn("blue robot", str(a.call("/api/chat?id=" + chat))); self.assertIn("pretend", a.ask("Are you still there?", chat=chat)["a"])
        self.assertIsNone(a.call("/pc/versions")["result"]); self.assertIsNone(a.call("/pc/versions")["newest"])
        # and back again
        s = self.switch(NEWEST); self.assertEqual((s["version"], s["result"]["ok"], s["note"]), (NEWEST, True, False), s); self.assertIn("still there", str(a.call("/api/chat?id=" + chat))); kept = [f for f in os.listdir(os.path.join(a.home, "updates")) if f.startswith("chats-")]; self.assertEqual(len(kept), 2, kept); self.assertTrue(all(os.listdir(os.path.join(a.home, "updates", f)) for f in kept))
    def test_only_the_owner(self):
        for b in (self.mia, self.guest.other()):
            for body in (None, {"do": "switch", "version": "9.9"}):
                with self.assertRaises(urllib.error.HTTPError) as e: b.call("/pc/versions", body)
                self.assertEqual(e.exception.code, 403)
        import versions; self.assertGreater(versions.number("1.10"), versions.number("1.9"))


if __name__ == "__main__": unittest.main(verbosity=0)
