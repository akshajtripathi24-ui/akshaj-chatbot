"""Starts the real app with a pretend model, and checks it on this computer (GitHub runs this on Windows and Linux)."""
import http.cookiejar, http.server, json, os, subprocess, sys, tempfile, threading, time, unittest, urllib.error, urllib.request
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


class PcTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = os.path.join(PC, "brain", "config.json"); cls.old = open(cls.config).read() if os.path.exists(cls.config) else None
        with open(cls.config, "w") as f: json.dump({"model": "test", "math_paused": True, "ollama_url": "http://localhost:%d" % OLLAMA}, f)
        cls.fake = http.server.ThreadingHTTPServer(("127.0.0.1", OLLAMA), Model); threading.Thread(target=cls.fake.serve_forever, daemon=True).start()
        cls.log = tempfile.TemporaryFile("w+", encoding="utf-8")
        cls.app = subprocess.Popen([sys.executable, os.path.join(PC, "app.py"), "--no-open"], env={**os.environ, "SELF_PORT": str(PORT)}, stdout=cls.log, stderr=subprocess.STDOUT)
        cls.web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), urllib.request.ProxyHandler({}))
        for _ in range(60):
            try: cls.get("/api/status"); break
            except OSError: time.sleep(1)
        else: cls.log.seek(0); raise RuntimeError("The app didn't start:\n" + cls.log.read()[-4000:])
        cls.post("/api/auth/guest")

    @classmethod
    def tearDownClass(cls):
        if os.name == "nt": subprocess.run(["taskkill", "/F", "/T", "/PID", str(cls.app.pid)], capture_output=True)
        else: subprocess.run(["pkill", "-f", "app.py --no-open"])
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
        page = self.get("/"); self.assertIn("/skin/skin.js", page); self.assertIn("Akshaj <span>Chatbot</span>", page); self.assertNotIn("Pi AI", page)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
