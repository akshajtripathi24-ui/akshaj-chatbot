"""Starts the real app with a pretend model, and checks it on this computer (GitHub runs this on Windows and Linux)."""
import http.cookiejar, http.server, json, os, re, subprocess, sys, tempfile, threading, time, unittest, urllib.error, urllib.parse, urllib.request
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT, OLLAMA = 8791, 11434
SEEN = []


class Model(http.server.BaseHTTPRequestHandler):                 # answers like Ollama does
    def log_message(self, *a): pass
    def out(self, *lines):
        self.send_response(200); self.end_headers()
        for x in lines: self.wfile.write((json.dumps(x) + "\n").encode())
    def do_GET(self): self.out({"models": [{"name": "test:latest"}], "version": "0"})
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); SEEN.append(b)
        if self.path == "/api/generate": return self.out({"response": "Hello from the model.", "eval_count": 5, "eval_duration": 10 ** 9})
        if b.get("stream"): return self.out({"message": {"content": "Hello from "}}, {"message": {"content": "the model."}}, {"done": True, "eval_count": 5, "eval_duration": 10 ** 9})
        self.out({"message": {"content": "Hello from the model."}})


class App(http.server.BaseHTTPRequestHandler):                   # a pretend online connector that you have to sign in to
    tokens, log = {"first", "second"}, []
    def log_message(self, *a): pass
    def out(self, d, code=200, **h):
        b = json.dumps(d).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        for k, v in h.items(): self.send_header(k.replace("_", "-"), v)
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        me = "http://127.0.0.1:%d" % self.server.server_port
        if self.path.startswith("/.well-known/oauth-protected-resource"): return self.out({"authorization_servers": [me], "scopes_supported": ["read"]})
        if self.path.startswith("/.well-known/oauth-authorization-server"): return self.out({"authorization_endpoint": me + "/login", "token_endpoint": me + "/token", "registration_endpoint": me + "/register", "code_challenge_methods_supported": ["S256"]})
        if self.path.startswith("/temp"): App.log.append((self.path, self.headers.get("X-Api-Key"))); return self.out({"temp": 21})
        if self.path == "/away": self.send_response(302); self.send_header("Location", "http://127.0.0.1:1/steal"); self.end_headers(); return
        self.out({}, 404)
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        if self.path == "/register": return self.out({"client_id": "me"})
        if self.path == "/token":
            q = dict(urllib.parse.parse_qsl(body)); App.log.append(q)
            if q["grant_type"] == "authorization_code":
                import base64, hashlib
                good = base64.urlsafe_b64encode(hashlib.sha256(q["code_verifier"].encode()).digest()).rstrip(b"=").decode() == App.challenge
                return self.out({"access_token": "first", "refresh_token": "r", "expires_in": 3600}) if good and q["code"] == "yes" else self.out({"error": "invalid_grant"}, 400)
            return self.out({"access_token": "second", "expires_in": 3600})
        if self.headers.get("Authorization", "")[7:] not in App.tokens: return self.out({}, 401, WWW_Authenticate="Bearer")
        m = json.loads(body); r = {"initialize": {}, "tools/list": {"tools": [{"name": "look", "description": "Look up a robot", "annotations": {"readOnlyHint": True}, "inputSchema": {"properties": {"q": {}}}}, {"name": "erase", "description": "Erase a robot"}]}, "tools/call": {"content": [{"type": "text", "text": "robot found"}]}}.get(m["method"], {})
        self.out({"jsonrpc": "2.0", "id": m.get("id"), "result": r})


class ConnectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, PC); import app, connect, mcpclient
        cls.c, cls.mcp = connect, mcpclient; cls.web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), App); threading.Thread(target=cls.web.serve_forever, daemon=True).start(); cls.url = "http://127.0.0.1:%d" % cls.web.server_port
    def setUp(self): self.path = os.path.join(tempfile.mkdtemp(), "c.json"); self.list = self.c.Connectors(self.path)
    def test_sign_in_use_and_renew(self):
        page = self.list.connect("Robots!", self.url + "/mcp", "", "http://localhost:1/connect/callback")["open"]; q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(page).query)); App.challenge = q["code_challenge"]
        self.assertEqual((q["scope"], q["resource"], q["code_challenge_method"]), ("read", self.url + "/mcp", "S256"))
        with self.assertRaises(ValueError): self.list.finish({"state": "made-up", "code": "yes"})
        self.assertEqual(self.list.finish({"state": q["state"], "code": "yes"}), "robots")
        with self.assertRaises(ValueError): self.list.finish({"state": q["state"], "code": "yes"})
        again = self.c.Connectors(self.path); client, tools = again.get("robots"); self.assertEqual([self.mcp.read_only(t) for t in tools], [True, False]); self.assertEqual(client.call("look", {})["text"], "robot found")
        App.tokens = {"second"}; self.assertEqual(client.call("look", {})["text"], "robot found"); self.assertEqual(self.c.Connectors(self.path).items["robots"]["auth"]["access"], "second"); App.tokens = {"first", "second"}
        if os.name == "nt": self.assertNotIn(b"second", open(self.path, "rb").read())
        again.remove("robots"); self.assertEqual(self.c.Connectors(self.path).list(), [])
    def test_own_connector(self):
        spec = {"base": self.url, "header": "X-Api-Key", "key": "k1", "actions": [{"name": "Get temp", "about": "Temperature", "method": "GET", "path": "/temp?city={city}"}, {"name": "set", "method": "POST", "path": "/set"}, {"name": "away", "path": "/away"}]}
        self.assertEqual(self.list.own("station", spec)["added"], 3); client, tools = self.list.get("station"); self.assertEqual([self.mcp.read_only(t) for t in tools], [True, False, True])
        self.assertIn("21", client.call("get_temp", {"city": "a b&x=/../"})["text"]); self.assertEqual(App.log[-1], ("/temp?city=a%20b%26x%3D%2F..%2F", "k1")); self.assertTrue(client.call("away", {})["error"], "a redirect must not be followed")
        for bad in ({"base": "http://example.com"}, {"base": "https://u:p@example.com"}, {"header": "Host"}, {"key": "a\nb"}, {"actions": []}, {"actions": [{"name": "x", "path": "//evil.com"}]}, {"actions": [{"name": "x", "path": "https://evil.com"}]}):
            with self.subTest(str(bad)), self.assertRaises(ValueError): self.c.check_own({**spec, **bad})
    def test_best_tools_first(self): self.assertEqual(self.c.rank("list my issues", [{"name": "get_file"}, {"name": "list_issues"}])[0]["name"], "list_issues")
    def test_skills(self):
        import more_skills, skills; more_skills.install(); more_skills.install(); self.assertEqual(len(skills.BUILT_IN), 38); self.assertEqual(len({s["id"] for s in skills.BUILT_IN}), 38)
        for q, name in (("help me make a study plan for math", "Study plan"), ("write an arduino sketch for a servo", "Arduino helper"), ("give me thumbnail ideas", "Thumbnail ideas"), ("I need a packing list", "Trip planner")): self.assertEqual(skills.matching({}, q)[0]["name"], name, q)


class PcTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = os.path.join(PC, "brain", "config.json"); cls.old = open(cls.config).read() if os.path.exists(cls.config) else None
        with open(cls.config, "w") as f: json.dump({"model": "test", "math_paused": True, "ollama_url": "http://localhost:%d" % OLLAMA}, f)
        cls.fake = http.server.ThreadingHTTPServer(("127.0.0.1", OLLAMA), Model); threading.Thread(target=cls.fake.serve_forever, daemon=True).start()
        cls.log = tempfile.TemporaryFile("w+", encoding="utf-8")
        cls.app = subprocess.Popen([sys.executable, os.path.join(PC, "app.py"), "--no-open"], env={"AKSHAJ_CHATBOT_GITHUB": "http://127.0.0.1:9", **os.environ, "SELF_PORT": str(PORT)}, stdout=cls.log, stderr=subprocess.STDOUT)
        cls.web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), urllib.request.ProxyHandler({}))
        for _ in range(60):
            try: cls.get("/api/status"); break
            except OSError: time.sleep(1)
        else: cls.log.seek(0); raise RuntimeError("The app didn't start:\n" + cls.log.read()[-4000:])
        cls.post("/api/auth/guest")

    @classmethod
    def tearDownClass(cls):
        if os.name == "nt": subprocess.run(["taskkill", "/F", "/T", "/PID", str(cls.app.pid)], capture_output=True)
        else: cls.app.kill(); cls.app.wait()
        cls.fake.shutdown(); cls.log.seek(0); text = cls.log.read(); print("---- the app's log\n" + text[-3000:])
        if cls.old is None: os.remove(cls.config)
        else: open(cls.config, "w").write(cls.old)

    @classmethod
    def get(cls, path): return cls.web.open("http://localhost:%d%s" % (PORT, path), timeout=60).read().decode("utf-8")
    @classmethod
    def post(cls, path, body=None):
        r = urllib.request.Request("http://localhost:%d%s" % (PORT, path), data=json.dumps(body or {}).encode(), headers={"Content-Type": "application/json"})
        return json.loads(cls.web.open(r, timeout=90).read())

    def ask(self, text):
        r = self.post("/api/chat/send", {"text": text, "message": text}); cid = r.get("chat") or r.get("id") or r.get("current")
        for _ in range(60):
            s = json.loads(self.get("/api/chat" + ("?id=%s" % cid if isinstance(cid, str) else "")))
            if "Hello from the model" in json.dumps(s) or "3 r" in json.dumps(s): return json.dumps(s, ensure_ascii=False)
            time.sleep(1)
        self.fail("No answer: " + json.dumps(s)[:1500])

    def test_page_has_the_new_look(self):
        page = self.get("/"); self.assertIn("/skin/skin.js", page); self.assertIn("Akshaj <span>Chatbot</span>", page); self.assertNotIn("Pi AI", page); self.assertNotIn("journalctl", page); self.assertNotIn("Test mode", page); self.assertIn("window.skinCode", page)
        self.assertIn("ico-l", self.get("/skin/skin.css"))

    def test_only_this_computer(self):
        import socket
        ip = next((a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET) if not a[4][0].startswith("127.")), None)
        if ip:
            with self.assertRaises(OSError): socket.create_connection((ip, PORT), timeout=2)

    def test_chat_and_exact_tools(self):
        self.ask("How many r are in strawberry?"); self.ask("Say hello please")
        self.assertTrue(SEEN and all(b.get("think") is False for b in SEEN if "messages" in b or "prompt" in b), "thinking has to be off unless it's asked for")

    def test_signing_in_shows_the_code(self):
        self.post("/api/auth/email", {"email": "sam@example.com"}); self.assertRegex(json.loads(self.get("/pc/code"))["code"], r"^\d{6}$"); self.assertIsNone(json.loads(self.get("/pc/code"))["code"])

    def test_connectors_are_for_the_owner(self):
        self.assertIn("Make your own", self.get("/connect"))
        for headers in ({"Content-Type": "application/json"}, {"Content-Type": "application/json", "Origin": "https://evil.example"}, {"Content-Type": "application/json", "Host": "evil.example"}):
            with self.subTest(str(headers)), self.assertRaises(urllib.error.HTTPError) as e: self.web.open(urllib.request.Request("http://localhost:%d/connect/api" % PORT, b"{}", headers))
            self.assertEqual(e.exception.code, 403)

    def test_the_pages_code_is_not_broken(self):
        """One apostrophe in a changed word once broke the whole page."""
        import re, shutil
        if not shutil.which("node"): self.skipTest("needs Node")
        for code in re.findall(r"<script>(.*?)</script>", self.get("/"), re.S):
            r = subprocess.run(["node", "--check", "-"], input=code, capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 0, r.stderr[:400])

    def test_every_page_loads(self):
        for path in ("/api/math", "/api/collapse", "/api/chatbot", "/api/train", "/api/about", "/api/images", "/api/health", "/api/files"):
            with self.subTest(path):
                try: json.loads(self.get(path))
                except urllib.error.HTTPError as e: self.assertIn(e.code, (401, 403), path + ": " + e.read().decode()[:300])


class SandboxTest(unittest.TestCase):
    def run_code(self, code):
        script = "import json, sys; sys.argv = ['x']; import app, sandbox; print('@@' + json.dumps(sandbox.run(%r)))" % code
        out = subprocess.run([sys.executable, "-X", "utf8", "-c", script], cwd=PC, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertIn("@@", out.stdout, out.stderr[-2000:]); return json.loads(out.stdout.split("@@")[1])
    def test_runs(self): r = self.run_code("print(sum(range(5)))"); self.assertEqual((r["ok"], r["output"].strip()), (True, "10"), r)
    def test_endless_loop_is_stopped(self): self.assertFalse(self.run_code("while True: pass")["ok"])
    def test_too_much_memory_is_stopped(self): r = self.run_code("x = 'a' * (900 * 1024 * 1024)\nprint(len(x))"); self.assertFalse(r["ok"], r)
    def test_files_and_network_are_blocked(self):
        for code in ("open('x')", "import os", "import socket", "().__class__"): self.assertTrue(self.run_code(code)["blocked"], code)

    def test_every_color_has_a_value(self):
        """A color name that isn't defined makes text or marks invisible, and nothing else notices."""
        skin = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skin"); read = lambda n: open(os.path.join(skin, n), encoding="utf-8").read(); shared = set(re.findall(r"(--[\w-]+)\s*:", read("skin.css")))
        for page in ("connect", "video", "games", "write", "parts", "network", "music"):
            text = read(page + ".html"); have = shared | set(re.findall(r"(--[\w-]+)\s*:", text)); self.assertEqual(set(re.findall(r"var\((--[\w-]+)\)", text + read(page + ".js"))) - have, set(), page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
