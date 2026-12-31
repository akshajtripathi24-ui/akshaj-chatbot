"""Making pictures, with a pretend engine: it draws in a blink, and writes down exactly what it was told to do."""
import base64, io, json, os, re, sys, tempfile, time, unittest, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_everyday import App, Model
from test_accounts import sign_up

ENGINE = '''
import json, os, sys, time
a = sys.argv[1:]; get = lambda k: a[a.index(k) + 1] if k in a else None
open(os.path.join(os.environ["SD_DIR"], "told.jsonl"), "a").write(json.dumps(a) + "\\n")
from PIL import Image, ImageDraw
w, h, n, p = int(get("-W")), int(get("-H")), int(get("--steps")), get("-p")
im = Image.new("RGB", (w, h), "red" if "forbidden" in p else "white"); d = ImageDraw.Draw(im); d.ellipse((w * .3, h * .3, w * .7, h * .7), fill=(20, int(get("--seed")) % 200, 120))
for k in range(1, n + 1):
    time.sleep(1.2 if "slowly" in p else 0.05)
    if get("--preview-path"): im.save(get("--preview-path"))
    print("  |====>   | %d/%d - 0.10s/it" % (k, n), flush=True)
if "broken" in p: sys.exit(3)
im.save(get("-o"))
'''
# the app's own calls to sd-cli go to the pretend engine, and the picture checker says that red is not OK
SITE = '''
import os, subprocess, sys, types
real = subprocess.Popen
class Popen(real):
    def __init__(self, args, *a, **kw):
        if isinstance(args, list) and args and os.path.basename(str(args[0])).startswith("sd-cli"): args = [sys.executable, "-X", "utf8", os.path.join(os.environ["SD_DIR"], "engine.py"), *args[1:]]
        super().__init__(args, *a, **kw)
subprocess.Popen = Popen
class Session:
    def __init__(self, *a, **kw): pass
    def get_inputs(self): return [types.SimpleNamespace(name="x")]
    def run(self, names, feed):
        x = list(feed.values())[0]; red = x[0][0].mean() > 0.6 and x[0][1].mean() < -0.5
        return [__import__("numpy").array([[0.0, 9.0 if red else -9.0]])]
ort = types.ModuleType("onnxruntime"); ort.SessionOptions = types.SimpleNamespace; ort.InferenceSession = Session; sys.modules["onnxruntime"] = ort
'''


class Pictures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = cls.sd = tempfile.mkdtemp(); os.makedirs(os.path.join(d, "bin")); os.makedirs(os.path.join(d, "nsfw"))
        for n in ("bin/sd-cli", "bin/sd-cli.exe", "sd_turbo-q8_0.gguf", "taesd.safetensors", "nsfw/model_int8.onnx"): open(os.path.join(d, *n.split("/")), "w").write("x")
        open(os.path.join(d, "engine.py"), "w").write(ENGINE); open(os.path.join(d, "sitecustomize.py"), "w").write(SITE); old = {k: os.environ.get(k) for k in ("PYTHONPATH", "SD_DIR")}; os.environ.update(PYTHONPATH=d, SD_DIR=d)
        try: cls.a = App(8808)
        finally: [os.environ.pop(k) if v is None else os.environ.update({k: v}) for k, v in old.items()]
        cls.b = sign_up(cls.a.other(), "art@example.com", "Ari")
    @classmethod
    def tearDownClass(cls): cls.a.close()
    def tearDown(self): Model.reply, Model.can = "This is the pretend model.", ["completion"]
    def post(self, path, **k): return self.b.call("/api/" + path, k)
    def all(self): return self.b.call("/api/images")
    def wait(self, job, *ends):
        end = time.time() + 40
        while time.time() < end:
            j = next(x for x in self.all()["jobs"] if x["id"] == job["id"])
            if j["status"] in (ends or ("done", "error", "blocked", "cancelled")): return j
            time.sleep(0.05)
        self.fail(j)
    def make(self, prompt, **k): j = self.wait(self.post("images/make", prompt=prompt, **k)); self.assertEqual(j["status"], "done", j); return j
    def told(self):
        """What the engine was told the last time, as a dict."""
        a = json.loads(open(os.path.join(self.sd, "told.jsonl")).read().splitlines()[-1]); return {a[i]: a[i + 1] for i in range(len(a) - 1) if a[i].startswith("-")}
    def picture(self, pid):
        from PIL import Image
        return Image.open(io.BytesIO(self.b.raw("/api/image?id=" + pid)))
    def refused(self, **k):
        with self.assertRaises(urllib.error.HTTPError) as e: self.post("images/make", **k)
        self.assertEqual(e.exception.code, 400); return json.loads(e.exception.read())["error"]

    def test_sizes_styles_and_words(self):
        for size, want in (("square", (512, 512)), ("tall", (384, 640)), ("wide", (640, 384))): j = self.make("a small robot in a garden", size=size, style="watercolor", negative="cars, rain", seed=77, quality="best"); self.assertEqual(self.picture(j["id"]).size, want)
        t = self.told(); self.assertIn("a small robot in a garden, watercolor painting", t["-p"]); self.assertIn("cars, rain", t["-n"]); self.assertIn("nude", t["-n"]); self.assertEqual((t["--seed"], t["--steps"]), ("77", "4")); g = self.all()["gallery"][0]; self.assertEqual((g["prompt"], g["style"], g["seed"], g["negative"], g["steps"]), ("a small robot in a garden", "watercolor", 77, "cars, rain", 4)); self.assertGreaterEqual(g["seconds"], 0)
        self.assertEqual(self.b.raw("/api/image?id=" + j["id"]), self.b.raw("/api/image?id=" + self.make("a small robot in a garden", size="wide", style="watercolor", negative="cars, rain", seed=77, quality="best")["id"]), "the same seed gives the same picture")
        self.make("a boat", palette=["#2563eb", "#facc15"]); self.assertIn("colour palette of blue, yellow", self.told()["-p"]); self.make("a boat on a lake", kind="x", style="nonsense", size="huge"); self.assertEqual((self.told()["-W"], self.told()["-p"]), ("512", "a boat on a lake"))
    def test_progress_preview_and_cancel(self):
        j = self.post("images/make", prompt="a slowly drawn boat", quality="best"); self.assertGreater(j["eta"], 0); self.wait(j, "drawing"); end = time.time() + 15; seen = None
        while time.time() < end and not seen: x = next(x for x in self.all()["jobs"] if x["id"] == j["id"]); seen = x if x["preview"] and x["step"] >= 1 else None; time.sleep(0.05)
        self.assertTrue(seen); self.assertLess(seen["step"], 4); self.assertTrue(self.b.raw("/api/image?preview=" + j["id"]).startswith(b"\x89PNG")); self.assertTrue(self.post("images/cancel", id=j["id"])["ok"]); self.assertEqual(self.wait(j)["status"], "cancelled"); self.assertNotIn(j["id"], [g["id"] for g in self.all()["gallery"]])
    def test_waits_while_someone_chats(self):
        Model.reply = lambda b: (time.sleep(2.5), "Slow answer.")[1]; j = self.post("images/make", prompt="a slowly drawn robot tree", quality="best"); self.wait(j, "drawing"); self.b.call("/api/chat/send", {"text": "Tell me about wood", "compare": False, "suggest": False}); end = time.time() + 6; why = None
        while time.time() < end and not why: why = next(x for x in self.all()["jobs"] if x["id"] == j["id"])["paused_for"]; time.sleep(0.05)
        self.assertEqual(why, "someone is chatting"); self.assertEqual(self.wait(j)["status"], "done")
    def test_four_versions_and_a_full_queue(self):
        r = self.post("images/make", prompt="a paper plane", variations=True); self.assertEqual(len({j["seed"] for j in r["jobs"]}), 4); [self.wait(j) for j in r["jobs"]]; self.assertEqual(len([g for g in self.all()["gallery"] if g["group"] == r["group"]]), 4); first = [self.post("images/make", prompt="a slowly drawn hat", quality="best") for _ in range(3)]; self.assertIn("waiting", self.refused(prompt="one more hat")); self.assertIsNotNone(first[2]["position"]); [self.post("images/cancel", id=j["id"]) for j in first]; [self.wait(j) for j in first]
    def test_at_night(self):
        j = self.post("images/make", prompt="a sleepy owl", night=True); time.sleep(1.5); s = next(x for x in self.all()["jobs"] if x["id"] == j["id"])["status"]; self.assertEqual(s, "waiting" if 7 <= time.localtime().tm_hour < 22 else s); self.make("a sleepy cat"); self.post("images/cancel", id=j["id"])
    def test_starting_from_a_picture(self):
        a = self.make("a red kite"); self.make("a blue kite", init=a["id"], strength=0.4); t = self.told(); self.assertEqual((t["--strength"], t["--steps"]), ("0.40", "4")); self.assertTrue(self.all()["gallery"][0]["from_picture"]); self.assertFalse(os.path.exists(t["-i"]), "the starting picture isn't left on the disk"); data = "data:image/png;base64," + base64.b64encode(self.b.raw("/api/image?id=" + a["id"])).decode(); self.make("a green kite", init=data, size="tall"); self.assertIn("-i", self.told()); self.assertIn("couldn't be read", self.refused(prompt="a kite", init="data:image/png;base64,AAAA")); self.assertIn("isn't in your gallery", self.refused(prompt="a kite", init="0" * 16))
    def test_changing_a_picture(self):
        a = self.make("a ball on a white background", seed=5); ed = lambda op, **k: self.picture(self.post("images/edit", id=a["id"], op=op, **k)["id"]); self.assertEqual(ed("bigger").size, (1024, 1024)); self.assertEqual(ed("thumbnail", text="Look at this").size, (1280, 720)); words = ed("text", text="HELLO", where="top").convert("RGB"); self.assertTrue(any(words.getpixel((x, y)) == (0, 0, 0) for x in range(0, 512, 2) for y in range(20, 90, 2)), "the words are at the top")
        cut = ed("cutout"); self.assertEqual(cut.mode, "RGBA"); self.assertEqual(cut.getpixel((5, 5))[3], 0); self.assertEqual(cut.getpixel((256, 256))[3], 255); self.assertEqual(cut.getpixel((512 - 25, 512 - 16))[3], 0, "the AI-made label isn't part of the picture"); i = ed("icon"); self.assertEqual(i.size, (512, 512)); box = i.split()[3].point(lambda v: 255 if v > 100 else 0).getbbox(); self.assertGreater(box[2] - box[0], 430, "the ball fills the icon"); self.assertAlmostEqual((box[0] + box[2]) / 2, 256, delta=8)
        with self.assertRaises(urllib.error.HTTPError): ed("text", text="")
    def test_gallery(self):
        a, b = self.make("a first cup"), self.make("a second cup"); self.post("images/meta", id=a["id"], fav=True, folder="Cups"); g = {x["id"]: x for x in self.all()["gallery"]}; self.assertEqual((g[a["id"]]["fav"], g[a["id"]]["folder"]), (True, "Cups")); self.assertEqual([x["id"] for x in self.all()["gallery"]][0], b["id"], "newest first"); self.assertEqual(self.a.call("/api/images")["gallery"], [])
        with self.assertRaises(urllib.error.HTTPError): self.a.raw("/api/image?id=" + a["id"])
        self.assertTrue(self.post("images/delete", id=b["id"])["ok"]); self.assertNotIn(b["id"], [x["id"] for x in self.all()["gallery"]])
        for root, _, names in os.walk(os.path.join(self.a.home, "pc", "brain", "data", "images")):
            for n in names: d = open(os.path.join(root, n), "rb").read(); self.assertNotIn(b"\x89PNG", d[:20], n); self.assertNotIn(b"first cup", d)
    def test_what_it_wont_draw(self):
        for p, want in (("a nude person", "adult"), ("a gory battle with blood", "violent"), ("a swastika flag", "hate"), ("Taylor Swift on a boat", "real people"), ("a realistic photo of my teacher", "real people"), ("Emma Watson eating lunch", "real person")): self.assertIn(want, self.refused(prompt=p))
        for p in ("a robot dog in New York", "a chicken in the kitchen", "the Golden Gate Bridge at night"): self.make(p)
        j = self.wait(self.post("images/make", prompt="something forbidden")); self.assertEqual(j["status"], "blocked"); self.assertNotIn(j["id"], [g["id"] for g in self.all()["gallery"]]); j = self.wait(self.post("images/make", prompt="a broken engine")); self.assertEqual(j["status"], "error"); self.make("the next one still works")
    def test_better_words_and_the_check(self):
        Model.reply = "A shiny copper robot in a sunny park, soft light"; j = self.make("a robot", improve=True); self.assertIn("shiny copper robot", self.told()["-p"]); self.assertEqual(j["asked"], "a robot"); Model.reply = "Taylor Swift with a naked robot"; self.make("a tin robot", improve=True); self.assertIn("a tin robot", self.told()["-p"], "better words are checked too")
    def test_in_a_chat(self):
        a = self.b.ask("Draw a cartoon robot on Mars"); self.assertIn("picture", json.dumps(a).lower()); c = self.b.chat; end = time.time() + 20
        while time.time() < end and not any("robot on Mars" in g["prompt"] for g in self.all()["gallery"]): time.sleep(0.1)
        g = next(g for g in self.all()["gallery"] if "robot on Mars" in g["prompt"]); self.assertEqual(g["style"], "cartoon"); self.assertIn(g["id"], json.dumps(self.b.call("/api/chat?id=" + c)["chat"])); Model.reply = "Gears turn other gears."; self.b.ask("How do gears work?"); m = self.b.call("/api/chat?id=" + self.b.chat)["chat"]["messages"][-1]; j = self.wait(self.post("images/fromanswer", chat=self.b.chat, time=m["time"], index=0)); self.assertEqual(j["status"], "done"); self.assertIn("How do gears work?", j["asked"]); self.assertEqual((j["style"], j["size"]), ("cartoon", "wide"))
    def test_saved_styles(self): r = self.post("chat/memory", action="picstyle_add", arg={"name": "My channel", "style": "poster", "size": "wide", "palette": ["#22d3ee"], "negative": "text"}); self.assertEqual((r["picstyles"][-1]["name"], r["picstyles"][-1]["style"], r["picstyles"][-1]["palette"]), ("My channel", "poster", ["#22d3ee"])); self.assertEqual(self.post("chat/memory", action="picstyle_delete", arg=0)["picstyles"], [])
    def test_pictures_for_your_programs(self):
        head = {"x_api_key": self.post("keys", action="make", name="draw")["key"]}; j = self.b.call("/v1/images", {"prompt": "a small robot", "size": "wide", "seed": 5}, **head); self.assertEqual(j["type"], "image_job"); end = time.time() + 40
        while time.time() < end and self.b.call(j["url"], **head)["status"] not in ("done", "error"): time.sleep(0.1)
        d = self.b.call(j["url"], **head); self.assertEqual((d["status"], d["seed"], d["label"]), ("done", 5, "AI-made")); self.assertEqual(self.b.raw(d["content_url"], **head)[:4], b"\x89PNG")
        with self.assertRaises(urllib.error.HTTPError): self.b.call("/v1/images", {"prompt": "x"}, x_api_key="wrong")
    def test_as_a_jpg(self): j = self.make("a small boat"); d = self.b.raw("/api/image?id=%s&as=jpg" % j["id"]); self.assertEqual(d[:3], b"\xff\xd8\xff"); self.assertEqual(self.b.raw("/api/image?id=%s&download=1" % j["id"])[:4], b"\x89PNG"); self.assertIn("Stable Diffusion", str(self.b.call("/api/models")["cards"]))
    def test_zz_looks_at_what_it_drew(self):
        Model.can = ["completion", "vision"]; Model.reply = "A yellow banana lies on a plate."; end = time.time() + 75
        while time.time() < end:
            j = self.make("a green dragon and castle")
            if j["check"]: break
            time.sleep(4)
        self.assertEqual((j["check"]["ok"], j["check"].get("retried")), (False, True), "it tried once more"); self.assertIn("dragon", j["check"]["missing"]); Model.reply = "A green dragon near a castle."; self.assertTrue(self.make("a green dragon and castle")["check"]["ok"])
        idea = [""]
        def reply(b):
            t = str(b.get("prompt") or b.get("messages")); m = re.findall(r"Idea: (.+?)(?:\\n|\n)", t)
            if m: idea[0] = m[-1]; return idea[0] + ", with soft light and many details"
            return "I can see " + idea[0] if len(open(os.path.join(self.sd, "told.jsonl")).read().splitlines()) % 2 == self.odd else "Something blurry."
        self.odd = len(open(os.path.join(self.sd, "told.jsonl")).read().splitlines()) % 2; Model.reply = reply; r = self.b.call("/api/picpractice", {"action": "now"}); self.assertFalse(r["on"], "off until you turn it on"); self.assertEqual((r["rounds"], r["detailed"], len(r["good"])), (1, 1, 1), r); self.assertEqual(r["recent"][0]["winner"], "detailed"); self.assertTrue(self.b.call("/api/picpractice", {"action": "on", "on": True})["on"]); self.b.call("/api/picpractice", {"action": "on", "on": False})


if __name__ == "__main__": unittest.main(verbosity=1)
