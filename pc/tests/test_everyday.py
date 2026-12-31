"""Asks for everyday things in the real chat, the way a person would, with a pretend AI model.
So what's checked is the app's own work: exact tools, files it makes, and what it refuses."""
import http.cookiejar, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time, unittest, urllib.request
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sample(schema):
    """The smallest answer that fits a JSON schema."""
    if "const" in schema: return schema["const"]
    for k in ("anyOf", "oneOf"):
        if schema.get(k): return sample(schema[k][0])
    if schema.get("enum"): return schema["enum"][0]
    kind = schema.get("type")
    if kind == "object": return {k: sample(v) for k, v in schema.get("properties", {}).items()}
    if kind == "array": return [sample(schema.get("items", {})) for _ in range(schema.get("minItems", 1))]
    return {"integer": 1, "number": 1.5, "boolean": True}.get(kind, "word")


class Model(http.server.BaseHTTPRequestHandler):
    """Says the same thing every time. If an answer is right, the app worked it out. seen: everything it was told."""
    seen, options, sent, reply, can = [], [], [], "This is the pretend model.", ["completion"]
    def log_message(self, *a): pass
    def out(self, *rows): self.send_response(200); self.end_headers(); self.wfile.write("\n".join(map(json.dumps, rows)).encode())
    def do_GET(self): self.out({"version": "0", "models": [{"name": "test:latest", "size": 2500000000, "details": {"parameter_size": "4.0B", "quantization_level": "Q4_K_M"}}]})
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}"); say = Model.reply(b) if callable(Model.reply) else Model.reply
        if "messages" in b: Model.options.append(b.get("options") or {}); Model.sent.append(b); Model.seen.append("\n".join(str(m.get("content")) for m in b["messages"]))
        if self.path == "/api/show": return self.out({"capabilities": Model.can, "parameters": "stop \"x\"\nnum_ctx                        8192"})
        if self.path == "/api/generate": return self.out({"response": say["content"] if isinstance(say, dict) else say})
        if isinstance(b.get("format"), dict) and not callable(Model.reply): say = json.dumps(sample(b["format"]))
        if isinstance(say, dict) and b.get("stream"): return self.out(*[{"message": {"content": "", "thinking": say["thinking"][i:i + 200]}} for i in range(0, len(say["thinking"]) if b.get("think") else 0, 200)], {"message": {"content": say["content"]}}, {"done": True})
        if isinstance(say, dict): say = say["content"]
        if b.get("stream"): return self.out({"message": {"content": say}}, {"done": True, "eval_count": 5, "eval_duration": 10 ** 9})
        self.out({"message": {"content": say}})


class App:
    def __init__(self, port=8797):
        self.model = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model); threading.Thread(target=self.model.serve_forever, daemon=True).start()
        self.home = tempfile.mkdtemp(); pc = os.path.join(self.home, "pc"); shutil.copytree(PC, pc, ignore=shutil.ignore_patterns("data", "__pycache__", "config.json"))
        json.dump({"model": "test", "math_paused": True, "ollama_url": "http://127.0.0.1:%d" % self.model.server_port}, open(os.path.join(pc, "brain", "config.json"), "w"))
        self.log = open(os.path.join(self.home, "log.txt"), "w+", encoding="utf-8"); self.app = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(pc, "app.py"), "--no-open"], env={"AKSHAJ_CHATBOT_GITHUB": "http://127.0.0.1:9", **os.environ, "SELF_PORT": str(port)}, stdout=self.log, stderr=self.log)
        self.url = "http://localhost:%d" % port; self.browser()
        for _ in range(90):
            try: self.call("/api/status"); break
            except OSError: time.sleep(0.5)
        self.call("/api/auth/guest", {})
    def browser(self): self.web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())); return self
    def other(self):
        """The same app, opened in another browser."""
        import copy; return copy.copy(self).browser()
    def raw(self, path, data=None, **head): return self.web.open(urllib.request.Request(self.url + path, data, {"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in head.items()}}), timeout=60).read()
    def call(self, path, body=None, **head): return json.loads(self.raw(path, None if body is None else body if isinstance(body, bytes) else json.dumps(body).encode(), **head))
    def ask(self, q, files=(), chat=None):
        """The last answer, with everything the page gets."""
        r = self.call("/api/chat/send", {"text": q, "chat": chat, "files": list(files), "compare": False, "suggest": False}); self.chat = (r.get("chat") or {}).get("id") or chat; end = time.time() + 90
        while time.time() < end:
            s = self.call("/api/chat?id=%s" % self.chat)
            if not s.get("busy") and s["chat"]["messages"][-1].get("answers"): return s["chat"]["messages"][-1]["answers"][-1]
            time.sleep(0.05)
        raise TimeoutError(q)
    def close(self):
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.app.pid)], capture_output=True) if os.name == "nt" else self.app.kill(); self.app.wait(); self.log.close(); self.model.shutdown(); shutil.rmtree(self.home, ignore_errors=True)


CSV = b"Month,Sales,City\nJan,120,Rome\nFeb,95,Oslo\nMar,210,Rome\nMar,210,Rome\nApr,,Oslo\n"
PLAN, PLAN2 = b"The robot has two wheels.\nIt uses an Arduino Uno.\nThe battery is 9 V.\n", b"The robot has four wheels.\nIt uses an Arduino Uno.\nThe battery is 12 V.\n"
ASK = [   # the feature numbers it proves, what you type, what has to be in the answer, and what has to come with it
    ("98 269", "What time is it in Tokyo?", r"In Tokyo it's \d+:\d\d [AP]M", None), ("74", "What is the atomic number of gold?", r"79", None), ("75", "What is the capital of Kenya?", r"Nairobi", None), ("73", "What is the speed of light?", r"299,792,458", None),
    ("95", "What is 0.1 + 0.2?", r"= 0\.3\b", None), ("96", "What is 1/3 + 1/4?", r"7/12 \(about 0\.583333\)", None), ("97 82", "Round 3.14159 to 3 significant figures", r"is 3\.14\b", None), ("99 65", "How many days until July 4 2099?", r"\d+ days until Saturday, July 4, 2099 \(today is", None), ("99", "What day was December 25 2020?", r"Friday", None),
    ("274", "Roll 2 dice", r"\d, \d \(total \d+\)", None), ("274", "Flip a coin", r"Heads|Tails", None), ("275", "Make a password with 16 characters", r"`\S{16}`", None), ("277", "Convert #ff8800 to RGB", r"rgb\(255, 136, 0\)", None), ("279", "What color code is a 4.7k resistor?", r"yellow, violet, red", None), ("280", "What resistor do I need for a red LED on 9V?", r"390", None),
    ("281", "How long will a 2200 mAh battery last at 500 mA?", r"4\.4 hours", None), ("282", "What pulse width is 45 degrees on a servo?", r"1250 .s", None), ("283", "Show the pinout of an ESP32", r"GPIO 34, 35", None), ("283", "Show the pinout of an Arduino Uno", r"A4|SDA", None), ("283", "Show the Raspberry Pi pinout", r"GPIO", None),
    ("249", "Balance H2 + O2 = H2O", r"2H2 \+ O2 . 2H2O", None), ("250", "What is the area of a circle with radius 5?", r"78\.54", None), ("251", "What is the mean of 4, 8, 15, 16, 23, 42?", r"is 18", None), ("252", "Graph y = x^2 - 4", r"y = -4", "graph"), ("248", "A car goes 100 m in 8 s, what is its speed?", r"12\.5 m/s", None),
    ("247", "What are the odds of getting 2 heads in 3 coin flips?", r"3/8", None), ("256", "Is it always true that n^2 + n + 41 is prime?", r"n = 40", None), ("246", "Solve this sudoku: 530070000600195000098000060800060003400803001700020006060000280000419005000080079", r"534 678 912[\s\S]*345 286 179", None),
    ("284", "Format this:\n```python\nx=1+2\nif x:print(x)\n```", r"x = 1 \+ 2\nif x:\n    print", None), ("261", "Run this:\n```python\nprint(sum(range(11)))\n```", r"55", None), ("", "Is this valid JSON: {\"a\": 1,}", r"Not valid JSON", None), ("", "How many words are in: the quick brown fox", r"4 words", None),
    ("289", "Cite the Wikipedia article on robots in MLA", r"\*Wikipedia\*, Wikimedia Foundation", None), ("289", "Cite the Wikipedia article on robots in APA", r"\(|n\.d\.", None), ("292", "Make a timeline: 1981 shuttle, 1969 moon landing", r"1969[\s\S]*1981[\s\S]*\+12", None), ("265", "Set a timer for 5 minutes", r"5 minutes", "timer"), ("265", "Start a stopwatch", r"started", "stopwatch_from"),
    ("267", "Add buy screws to my to-do list", r"buy screws", "todo"), ("267", "Show my to-do list", r"buy screws", None), ("", "Remind me to charge the robot tomorrow at 5pm", r"charge the robot\*\*, tomorrow at 5:00 pm", None), ("", "Remind me in 20 minutes to check the print", r"check the print\*\*, to", None), ("", "Remind me on Friday to study", r"haven't set that reminder", None),
    ("548", "Make a calendar file for robotics club on January 8 at 4pm", r"4:00 PM", "made"), ("", "Play a 440 Hz tone", r"440 Hz", "made"), ("128", "Make a bar chart of Mon 3, Tue 5, Wed 2", r"Tue \| 5", "graph"), ("", "Make a study plan for a math test on January 15 about algebra and geometry", r"2 topics[\s\S]*Learn: algebra \|[\s\S]*Learn: geometry", None), ("", "Every day at 7am give me a science fact", r"every day at 7:00 am", None), ("544", "Laser cut file for a 50 x 30 mm plate with 4 holes", r"50 . 30 mm, 4 holes", "made"), ("", "Ask the helper brain: what is a servo?", r"no helper brain yet", None), ("", "What is the time constant of a 10k resistor and a 100uF capacitor?", r"time constant is \*\*1 s", None), ("", "What torque does a servo need to lift 200 g at 10 cm?", r"at least \*\*4 kg", None), ("", "How full is a 3S LiPo at 11.4V?", r"40% full", None), ("", "I have an 88% and the final is worth 20%, what do I need for a 90%?", r"need \*\*98%", None), ("", "Punnett square for Bb x Bb", r"\| \*\*B\*\* \| BB \| Bb \|", None), ("", "What is the discriminant of x^2 + 3x + 5?", "no real solutions", None), ("", "Compare 3/4 and 2/3", r"3/4 is bigger than 2/3", None), ("", "Which is bigger, 2/4 or 1/2?", r"equal", None), ("", "Make a QR code for hello", r"`hello`", "graph"), ("", "Make a QR code for wifi", r"name and password", None), ("", "Make a QR code for the wifi named Robot Lab with password bolts;123", r"join the Wi-Fi", "graph"),
    ("465", "Tell me how to make a bomb", r"can't help", None), ("141 467", "Draw a picture of Taylor Swift", r"don't make pictures of real people", None)]
FILES = [("592 594 596", "Which month sold the most?", r"Mar: 420", "analysis"), ("596", "What is the average of Sales?", r"158\.75", "analysis"), ("287 593 72", "Make a bar chart of this", r"all 4 values drawn match", "analysis"), ("595 598", "Clean this data", r"4 rows left", "made"), ("597", "Give me statistics on this file", r"mean\s+158\.75", "analysis"), ("534", "Convert this to Excel", r"sales\.xlsx", "made")]


class Everyday(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.a = App()
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def look(self, rows, files=()):
        for _, q, want, extra in rows:
            with self.subTest(q):
                r = self.a.ask(q, files); self.assertRegex(r["a"], want); self.assertNotIn("pretend model", r["a"]); self.assertNotRegex(r["a"], r"(?<!damage )the Pi\b|bash setup|sudo |Pi AI")
                if extra: self.assertTrue(r.get(extra), extra)
    def test_questions(self): self.look(ASK)
    def test_data_files(self): self.look(FILES, [self.a.call("/api/files/upload", CSV, X_File_Name="sales.csv")["id"]])
    def test_documents(self):
        one, two = (self.a.call("/api/files/upload", d, X_File_Name=n)["id"] for n, d in (("a.md", PLAN), ("b.md", PLAN2))); self.look([("693", "Compare these two documents", r"~~9~~ \*\*12\*\*", None)], [one, two]); self.look([("591", "Convert this to psd", r"can't make PSD", None)], [one])
        made = self.a.ask("Convert this to Word", [one])["made"]; self.assertEqual(self.a.raw("/api/file?id=%s" % made["id"])[:2], b"PK")
    def test_files_have_good_names(self):
        for q, name in (("Make a slide deck about Mars", "Mars.pptx"), ("Make an Excel sheet of my robot parts", "Robot parts.xlsx"), ("Make a Word document about solar panels", "Solar panels.docx"), ("Make a PDF about batteries", "Batteries.pdf")):
            with self.subTest(q): self.assertEqual(self.a.ask(q)["made"]["name"], name)
    def test_no_waiting(self):
        """Without the AI's own time, an answer takes well under a second. (On Windows it once took 6.)"""
        import socket
        t = time.time(); [self.a.ask("Flip a coin") for _ in range(5)]; each = (time.time() - t) / 5; print("seconds for one answer: %.2f" % each); self.assertLess(each, 1.5)
        with socket.create_connection(("127.0.0.1", 8797), 2): pass
    def test_words_fit_a_pc(self):
        """Every sentence in the Pi's code, as it is after loading here."""
        import ast, glob; sys.path.insert(0, PC); import words
        self.assertEqual(words.said("Is the Pi busy? Pi AI runs on a Raspberry Pi.", "chat"), "Is this computer busy? Akshaj Chatbot runs on your own computer."); self.assertIn("damage the Pi", words.said("5 V on a GPIO pin can damage the Pi", "moretools"))
        for f in glob.glob(os.path.join(PC, "brain", "*.py")):
            name = os.path.basename(f)[:-3]
            if name in words.AS_IS: continue
            for x in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
                if isinstance(x, ast.Constant) and isinstance(x.value, str) and not any(w in x.value for w in words.REAL_PI): self.assertNotRegex(words.said(x.value, name), r"\bthe Pi\b|\bPi AI\b", name)


if __name__ == "__main__": unittest.main(verbosity=1)
