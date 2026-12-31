"""The reading voices, with a pretend voice that beeps: python pc/tests/test_voices.py. The real ones are tested by speak.py."""
import io, json, os, sys, tempfile, time, unittest, urllib.error, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PC)
FAKE = '''
import numpy as np, os, time
class Kokoro:
    def __init__(self, model, voices): open(os.path.join(os.environ["VOICE_DIR"], "starts.txt"), "a").write("x"); print("a library that talks too much")
    def create(self, text, voice, speed, lang):
        open(os.path.join(os.environ["VOICE_DIR"], "said.txt"), "a", encoding="utf-8").write("%s|%s|%s|%s\\n" % (voice, lang, speed, text))
        if "CRASH" in text and not os.path.exists(os.path.join(os.environ["VOICE_DIR"], "crashed")): open(os.path.join(os.environ["VOICE_DIR"], "crashed"), "w").close(); os._exit(3)
        if "WRONG" in text: raise ValueError("that word is too hard")
        if "SLOW" in text: time.sleep(30)
        return np.sin(np.arange(int(1200 * len(text) / speed)) * 0.1).astype("float32") * 1.5, 24000
'''
try: import av
except ImportError: av = None


def pretend():
    d, m = tempfile.mkdtemp(), tempfile.mkdtemp(); open(os.path.join(m, "kokoro_onnx.py"), "w").write(FAKE)
    for f in ("kokoro-v1.0.fp16.onnx", "voices-v1.0.bin"): open(os.path.join(d, f), "w").close()
    return d, m
def long(b): w = wave.open(io.BytesIO(b)); return w.getnframes() / w.getframerate()


class Program(unittest.TestCase):
    def setUp(self):
        import voices; self.d, m = pretend(); self.old = os.environ.get("PYTHONPATH"); os.environ["PYTHONPATH"] = m; self.s = voices.Speaker(self.d, sys.executable)
    def tearDown(self): self.s.close(); os.environ.pop("PYTHONPATH") if self.old is None else os.environ.update(PYTHONPATH=self.old)
    def read(self, f): return open(os.path.join(self.d, f), encoding="utf-8").read()
    def test_it_stays_open(self):
        a = self.s.say("Hello there.", "af_heart"); self.assertAlmostEqual(long(a), 0.6 + 0.2, 1); self.s.say("¿Qué tal, señor?", "ef_dora"); self.s.say("Faster.", "bm_george", 1.5)
        self.assertEqual(self.read("starts.txt"), "x"); self.assertEqual(self.read("said.txt").splitlines(), ["af_heart|en-us|1.0|Hello there.", "ef_dora|es|1.0|¿Qué tal, señor?", "bm_george|en-gb|1.5|Faster."])
    def test_when_something_goes_wrong(self):
        self.assertGreater(len(self.s.say("CRASH once.", "af_heart")), 1000); self.assertEqual(self.read("starts.txt"), "xx")
        with self.assertRaisesRegex(RuntimeError, "too hard"): self.s.say("WRONG", "af_heart")
        self.s.say("Fine.", "af_heart"); self.assertEqual(self.read("starts.txt"), "xx"); t = time.time()
        with self.assertRaises(RuntimeError): self.s.say("SLOW", "af_heart", timeout=2)
        self.assertLess(time.time() - t, 8); self.s.say("And again.", "af_heart"); self.s.program.kill(); self.s.say("After a crash.", "af_heart")
    def test_it_closes_when_it_is_quiet(self):
        self.s.quiet = 1; self.s.say("Bye.", "af_heart"); self.assertTrue(self.s.program); end = time.time() + 10
        while self.s.program and time.time() < end: time.sleep(0.1)
        self.assertIsNone(self.s.program); self.s.say("Back.", "af_heart")


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_everyday import App
        cls.d, m = pretend(); new = {"VOICE_DIR": cls.d, "PYTHONPATH": m}; old = {k: os.environ.get(k) for k in new}; os.environ.update(new)
        try: cls.a = App(8813)
        finally: [os.environ.pop(k) if v is None else os.environ.update({k: v}) for k, v in old.items()]
        r = {"parts": ["One two three.", "Four."], "voice": "bf_emma", "speed": 1, "name": "My <robot>/notes"}; cls.r = r
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def refused(self, code, path, body, **head):
        with self.assertRaises(urllib.error.HTTPError) as e: self.a.call(path, body, **head)
        self.assertEqual(e.exception.code, code); return json.loads(e.exception.read())["error"]
    def test_the_list(self):
        v = self.a.call("/api/voice"); self.assertTrue(v["tts"]); self.assertEqual([x["name"] for x in v["voices"]][:2], ["Heart", "Bella"]); self.assertEqual(v["langs"], ["en", "es", "fr", "hi", "it", "pt"])
    def test_reading(self):
        said = lambda: open(os.path.join(self.d, "said.txt"), encoding="utf-8").read().splitlines()[-1]; b = json.dumps({"text": "Read  this,\nplease.", "voice": "am_puck"}).encode(); self.assertGreater(long(self.a.raw("/api/voice/tts", b)), 0.5); self.assertEqual(said(), "am_puck|en-us|1.0|Read this, please.")
        for ask, want in (({"text": "Hi."}, "af_heart|en-us"), ({"text": "Hi.", "voice": "../../x"}, "af_heart|en-us"), ({"text": "Hola.", "lang": "es", "voice": "af_heart"}, "ef_dora|es")): self.a.raw("/api/voice/tts", json.dumps(ask).encode()); self.assertTrue(said().startswith(want), said())
        self.assertIn("Nothing", self.refused(400, "/api/voice/tts", {"text": " ... "})); self.assertIn("installed", self.refused(503, "/api/voice/tts", {"text": "Guten Tag", "lang": "de"})); self.assertIn("too hard", self.refused(500, "/api/voice/tts", {"text": "WRONG"}))
        self.refused(400, "/api/voice/tts", {"text": "a", "speed": "fast"}); self.refused(403, "/api/voice/tts", {"text": "a"}, Origin="http://evil.example"); out = self.a.other()
        with self.assertRaises(urllib.error.HTTPError) as e: out.call("/api/voice/tts", {"text": "a"})
        self.assertEqual(e.exception.code, 401)
    @unittest.skipUnless(av, "the voice package isn't installed here")
    def test_a_sound_file(self):
        j = self.a.call("/pc/sound", self.r); self.assertEqual(j["of"], 2); end = time.time() + 20
        while time.time() < end:
            s = self.a.call("/pc/sound?job=" + j["job"])
            if s.get("id") or s.get("error"): break
            time.sleep(0.1)
        self.assertEqual(s.get("name"), "My robotnotes.mp3", s); d = self.a.raw("/api/file?id=" + s["id"]); f = av.open(io.BytesIO(d)); self.assertEqual(f.format.name, "mp3"); self.assertAlmostEqual(f.duration / 1e6, 0.7 + 0.25 + 0.4, 0)
        two = self.a.other(); two.call("/api/auth/guest", {})
        with self.assertRaises(urllib.error.HTTPError) as e: two.call("/pc/sound?job=" + j["job"])
        self.assertEqual(e.exception.code, 404)
        self.a.call("/pc/sound", {**self.r, "parts": ["SLOW now."]}); self.assertIn("already", self.refused(409, "/pc/sound", self.r))
        two.call("/pc/sound", self.r) if False else None; self.refused(400, "/pc/sound", {**self.r, "parts": ["x" * 999] * 70}); self.refused(400, "/pc/sound", {**self.r, "parts": 5})


if __name__ == "__main__": unittest.main(verbosity=0)
