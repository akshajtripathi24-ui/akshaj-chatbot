"""Does what the Pi can do also work here? Uses the Pi's own question bank, and really makes and reads files."""
import collections, io, json, os, re, sys, time, datetime, unittest, zipfile
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(PC, "brain", "bench"), PC]
import app
server = app.install()
import chat, chatbot, convert, files, makefiles, mathengine, moretools, picedit, sandbox, tools
from run_bench import check
MD = "# Robot plan\n\nA short intro with **bold** words.\n\n## Parts\n\n| Part | Price |\n|---|---|\n| Motor | 12 |\n| Wheel | 3 |\n\n- one\n- two\n"


class Features(unittest.TestCase):
    def test_question_bank(self):
        score = collections.defaultdict(lambda: [0, 0])
        for x in json.load(open(os.path.join(PC, "brain", "bench", "tests.json"), encoding="utf-8")):
            r = tools.find(x["q"]) or (lambda p: p and {"text": str(p[2])})(mathengine.find_problem(x["q"]))
            s = score[x["cat"]]; s[1] += 1; s[0] += bool(r and check(x, json.dumps(r, ensure_ascii=False)))
        print("\nquestion bank, answered exactly without the AI:", {k: "%d/%d" % tuple(v) for k, v in score.items()})
        for k in ("letters", "dates", "units", "numbers", "arith"): self.assertEqual(*score[k], k)

    def test_knows_who_it_is(self):
        import identity as I
        for q in ("Who are you?", "hi, who are you", "who made you?", "What's your name?", "Are you ChatGPT?", "what model are you"): self.assertTrue(I.ASKED.match(q), q)
        for q in ("Who are you going to vote for?", "what is ChatGPT?", "who made the first robot", "are you able to draw", "Is Claude a name?"): self.assertFalse(I.ASKED.match(q), q)
        for said, want in (("Hello! I am ChatGPT, designed to be your friendly assistant.", "Hello! I am Akshaj Chatbot, designed to be your friendly assistant."), ("I'm **Claude**, an AI assistant made by Anthropic. Hi!", "I'm **Akshaj Chatbot**, an AI assistant. Hi!"), ("My name is Qwen, developed by Alibaba Cloud, and I can help.", "My name is Akshaj Chatbot, and I can help."),
                           ("ChatGPT is an AI made by OpenAI.", None), ("Hello! I am Akshaj, an AI assistant designed to help you.", "Hello! I am Akshaj Chatbot, an AI assistant designed to help you."), ("I'm **Akshaj**, your friendly AI helper.", "I'm **Akshaj Chatbot**, your friendly AI helper."), ("I am Akshaj Chatbot, an AI assistant.", None), ("Dear Ms Lee, my name is Akshaj and I am a student.", None), ("I'm Akshaj, a robotics student.", None), ("I am sure that Claude Shannon was a mathematician.", None), ("I am a robot. My favorite is Gemini, the star sign.", None), ("You can call me anytime. I", None), ("Claude Monet painted it. This is Claude Monet's pond", None)):
            for size in (1, 3, 7, 500):
                out = []; g = I.Guard(out.append); [g.add(said[i:i + size]) for i in range(0, len(said), size)]; g.end(); self.assertEqual("".join(out), want or said, (said, size))
        self.assertTrue(chat.ANSWER_SYSTEM.startswith("You are Akshaj Chatbot"))

    def test_pictures_are_prepared(self):
        import base64, contextlib, io, seeing; from PIL import Image
        for size in ((640, 420), (768, 160), (4000, 3000), (50, 40)):
            b = io.BytesIO(); Image.new("RGBA", size, (0, 0, 0, 0)).save(b, "PNG"); im = Image.open(io.BytesIO(base64.b64decode(chat.small_picture(b.getvalue(), "image/png").split(",")[1]))); self.assertNotEqual(im.size, size); self.assertLessEqual(max(im.size), 768); self.assertGreater(im.getpixel((5, 5))[0], 240)
        note = [{"role": "system", "content": "Hi.\nThe student attached a picture. Describe only what you can really see in it. If you guess what something is, say it's a guess. Don't make up words or numbers you can't read.\nBye."}, {"role": "user", "content": "x = 1"}]
        self.assertNotIn("Describe only", seeing.already_read(note)[0]["content"]); self.assertIn("Bye.", seeing.already_read(note)[0]["content"]); note[1]["content"] = [{"type": "image_url"}]; self.assertIs(seeing.already_read(note), note)
        import mathengine; self.assertTrue(mathengine.find_problem(chat.clean_read("$$x ^ { 2 } - 9 = 0$$"))); self.assertEqual(chat.clean_read("$$3 x + 7 = 2 5$$"), "3 x + 7 = 25"); self.assertTrue(chat.SOLVE_PIC.search("What is the answer?")); self.assertFalse(chat.SOLVE_PIC.search("What is in this picture?"))
        self.assertIsNone(chat.small_picture(b"not a picture", "image/png")); self.assertTrue(seeing.same("$$3 x + 7 = 2 5$$", "3x + 7 = 25")); self.assertTrue(seeing.same("47 x 38", "$$4 7 \\times 3 8$$")); self.assertFalse(seeing.same("3x + 7 = 25", "3x + 1 = 25"))

    def test_practice_questions_are_double_checked(self):
        import selftrain; T = next(c for c in vars(selftrain).values() if isinstance(c, type) and hasattr(c, "pick_topic")); t = T.__new__(T); said = []
        class Bot: hold_until = 0; llm = type("L", (), {"ask": lambda s, p, **k: (said.append(p), t.reader if "Using only the text above" in p else "YES")[1]})()
        t.bot, t.chat = Bot(), None; judge = lambda q, a, reader: (setattr(t, "reader", reader), t._ask(selftrain.JUDGE.format(title="Arduino Uno", text="It is based on the ATmega328P chip.", q=q, a=a), 4, 0))[1]
        self.assertEqual(judge("Where is the Arduino Uno based?", "ATmega328P chip", "NOT STATED"), "NO"); self.assertEqual(judge("What chip does the Arduino Uno use?", "ATmega328P chip", "the ATmega328P"), "YES"); self.assertEqual(judge("What chip does the Arduino Uno use?", "ATmega328P chip", "ESP32"), "NO"); self.assertNotIn("Proposed answer", said[0]); self.assertIn("pick ONE exact fact", selftrain.TEACHER)

    def test_training_stops_with_the_app(self):
        import subprocess; code = "import sys, time, threading; sys.path.insert(0, %r); import helper_train as h; threading.Thread(target=h.stop_with_the_app, args=(int(sys.argv[1]),), daemon=True).start(); print('on', flush=True); time.sleep(60)" % PC
        parent = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]); child = subprocess.Popen([sys.executable, "-c", code, str(parent.pid)], stdout=subprocess.PIPE); child.stdout.readline(); time.sleep(1); self.assertIsNone(child.poll()); parent.kill(); parent.wait(); self.assertEqual(child.wait(20), 2)

    def test_helper_brain_rules(self):
        """When it trains, what it keeps, and what it undoes. (tests/train_real.py really trains one.)"""
        import helper_brain, helperbrain, tempfile, threading
        class Train:
            lock = threading.Lock(); state = {"facts": [{"q": "q%d" % i, "a": "a%d" % i, "sentence": "s%d" % i} for i in range(24)] + [{"q": "my cat", "a": "Bo", "topic": "you"}, {"q": "my dog", "a": "Rex", "from_you": True}], "exam_pool": []}; said = []
            def log(self, t): self.said.append(t)
        tools, helper_brain.python = helper_brain.python, lambda: None
        try:
            b = helperbrain.HelperBrain(tempfile.mkdtemp(), Train()); self.assertIsNone(b.pc_url()); self.assertIn("aren't installed", b.now()); self.assertNotRegex(str(b.training_set(1)), "Bo|Rex"); helper_brain.python = lambda: "python"; self.assertTrue(b.pc_url())
            noon = datetime.datetime(2027, 1, 5, 12); b.last_chat = lambda: time.time() - 60; self.assertFalse(b.due(noon), "somebody is chatting"); b.last_chat = lambda: time.time() - 3600; self.assertTrue(b.due(noon)); b.state["last_night"] = "2027-01-05"; self.assertFalse(b.due(noon), "once a day"); b.state["last_night"] = None
            scores, gone = [(0.9, 0.5, 20, 10), (0.3, 0.5, 20, 10), (0.9, 0.2, 20, 10), (1.0, 0.6, 20, 10)], []; b.teach, b.load, b.exam, b.forget = lambda d, o: (o, 60), lambda n, f: None, lambda n: scores.pop(0), gone.append
            for _ in range(4): b.run_once("a test")
            self.assertEqual([v["kept"] for v in b.state["versions"]], [True, False, False, True], b.status()); self.assertEqual((b.state["active"], gone), ("akshaj-helper:v4", ["akshaj-helper:v2", "akshaj-helper:v3", "akshaj-helper:v1"])); self.assertFalse(b.due(noon), "nothing new to learn")
            real, quiet = helperbrain.HelperBrain.teach, helper_brain.QUIET; fake = os.path.join(tempfile.mkdtemp(), "stuck.py"); open(fake, "w").write("import time; time.sleep(60)"); popen = helper_brain.subprocess.Popen
            helper_brain.python, helper_brain.QUIET, helper_brain.subprocess.Popen = lambda: sys.executable, 1, lambda cmd, *a, **k: popen([sys.executable, fake] if any("helper_train" in str(c) for c in cmd) else cmd, *a, **k); b.teach = lambda d, o: real(b, d, o); t = time.time(); b.run_once("a stuck one"); helper_brain.subprocess.Popen, helper_brain.QUIET = popen, quiet
            self.assertIn("got stuck", b.status()["last_error"]["text"]); self.assertLess(time.time() - t, 20)
            def broken(d, o): raise RuntimeError("no memory left")
            b.teach = broken; b.run_once("a test"); self.assertIn("no memory left", b.status()["last_error"]["text"]); self.assertEqual(b.state["active"], "akshaj-helper:v4"); self.assertFalse(b.busy); del Train.state["facts"][10:]; self.assertIn("at least 20", b.now())
        finally: helper_brain.python = tools
        for q, want in (("ask the helper brain: what is X?", "what is X?"), ("/brain what is X?", "what is X?"), ("Ask my helper brain", "")): self.assertEqual(helper_brain.ASK.match(q)[1].strip(), want)
        self.assertIsNone(helper_brain.ASK.match("how does the helper brain work?"))

    def test_dates(self):
        d = datetime.datetime(2026, 12, 5, 9, 7); self.assertEqual(d.strftime("%B %-d, %Y %-I:%M"), "December 5, 2026 9:07"); self.assertEqual(time.strftime("%-d %%-d", d.timetuple()), "5 %-d")

    def test_make_and_read_files(self):
        for kind in ("docx", "xlsx", "pptx", "pdf", "md", "txt", "csv"):
            with self.subTest(kind):
                r = makefiles.make(kind, MD); data = next(x for x in (r if isinstance(r, (tuple, list)) else [r]) if isinstance(x, bytes)); self.assertGreater(len(data), 20)
                got = files.extract("a." + kind, data); text = " ".join(t for _, t in got["parts"]); self.assertIn("Parts" if kind == "pptx" else "Motor", text); self.assertNotIn("Pi AI", text)   # (the Pi leaves tables out of slides)

    def test_health(self):
        lab = type("L", (), {})(); lab.bot = type("B", (), {})(); lab.bot.llm = type("M", (), {"model_name": "x", "speed": 1, "speeds": [], "backend": "ollama"})(); lab.chat = type("C", (), {"disk": {}})()
        h = server.pi_health(lab); print("health:", {k: h.get(k) for k in ("mem_total_mb", "mem_used_mb", "uptime_h", "disk_free_gb")}); self.assertGreater(h["mem_total_mb"], 1000); self.assertGreaterEqual(h["uptime_h"], 0)

    def test_drawing_text(self):
        from PIL import Image
        self.assertGreater(moretools._font(60).getbbox("Robot")[2], 100); self.assertGreater(picedit._font(60).getbbox("Robot")[2], 100)

    def test_small_tools(self):
        for f, q, want in ((moretools.sudoku, None, None), (moretools.chess_check, "chess: 1. e4 e5 2. Qh5 Nc6 3. Bc4 Nf6 4. Qxf7#", "mate"), (moretools.qr, "make a qr code for https://example.com", ""), (moretools.chart, "make a bar chart of apples 5, pears 3, plums 8", "apples"), (moretools.regex, "test regex \\d+ on abc 123", "123"), (moretools.json_check, 'check this json: {"a": 1}', "")):
            if q:
                with self.subTest(q): r = f(q); self.assertTrue(r, q); self.assertIn(want.lower(), json.dumps(r, default=str, ensure_ascii=False).lower())

    def test_sound_and_video(self):
        import wave
        b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\0\1" * 16000); w.close()
        mp3 = moretools.to_audio(b.getvalue(), "mp3"); self.assertGreater(len(mp3 or b""), 500)

    def test_photo_goes_to_ollama(self):
        import http.server, threading
        seen = []
        class M(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_POST(self):
                seen.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"]))))); b = json.dumps({"capabilities": ["completion", "vision"], "message": {"content": "a robot"}}).encode(); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), M); threading.Thread(target=s.serve_forever, daemon=True).start()
        llm = chatbot.LLM({"model": "m", "ollama_url": "http://127.0.0.1:%d" % s.server_port, "llamacpp_url": "http://127.0.0.1:1"}); llm.backend = "ollama"
        c = chat.Chat.__new__(chat.Chat); c.bot = type("B", (), {"llm": llm, "cfg": llm.cfg})(); self.assertTrue(c.can_see())
        self.assertEqual(llm.chat([{"role": "user", "content": [{"type": "text", "text": "What is it?"}, {"type": "image_url", "image_url": {"url": "data:image/png;base64,QUJD"}}]}]), "a robot")
        self.assertEqual(seen[-1][1]["messages"], [{"role": "user", "content": "What is it?", "images": ["QUJD"]}])


if __name__ == "__main__":
    unittest.main(verbosity=1)
