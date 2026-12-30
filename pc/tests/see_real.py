"""Asks a real vision model about pictures, through the whole app: python see_real.py <ollama model>. It runs a fresh copy."""
import http.cookiejar, io, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from PIL import Image, ImageDraw, ImageFont
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = "http://localhost:8796"; home = tempfile.mkdtemp(); pc = os.path.join(home, "pc")
shutil.copytree(PC, pc, ignore=shutil.ignore_patterns("data", "__pycache__", "config.json")); json.dump({"model": sys.argv[1], "math_paused": True}, open(os.path.join(pc, "brain", "config.json"), "w"))
app = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(pc, "app.py"), "--no-open"], env={**os.environ, "SELF_PORT": "8796"})
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def call(path, body=None, **head):
    data = None if body is None else body if isinstance(body, bytes) else json.dumps(body).encode()
    return json.load(web.open(urllib.request.Request(U + path, data, {"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in head.items()}}), timeout=60))
def picture(draw, size=(640, 420), kind="PNG"):
    im = Image.new("RGB", size, "white"); draw(ImageDraw.Draw(im)); b = io.BytesIO(); im.save(b, kind); return b.getvalue()
big = ImageFont.load_default(64)
CASES = [("shape.png", picture(lambda d: d.ellipse((180, 70, 460, 350), fill="red")), "What shape and color is in this picture?", ("red", "circle")),
         ("sign.jpg", picture(lambda d: (d.rectangle((40, 120, 600, 300), fill="#0b5"), d.text((90, 170), "ROBOT LAB 7", fill="white", font=big)), kind="JPEG"), "What does the sign say?", ("robot", "lab", "7")),
         ("math.png", picture(lambda d: d.text((90, 160), "3x + 7 = 25", fill="black", font=big)), "Solve this", ("6",)),
         ("times.jpg", picture(lambda d: d.text((90, 160), "47 x 38", fill="black", font=big), kind="JPEG"), "What's the answer?", ("1786",)),
         ("square.png", picture(lambda d: d.text((90, 160), "x^2 - 9 = 0", fill="black", font=big)), "Solve this", ("3", "-3")),
         ("wide.png", picture(lambda d: d.text((60, 40), "5(x - 2) = 30", fill="black", font=big), (768, 160)), "Solve this", ("8",))]
ok = 0
try:
    for _ in range(60):
        try: call("/api/status"); break
        except OSError: time.sleep(1)
    call("/api/auth/guest", {})
    for name, data, q, want in CASES:
        f = call("/api/files/upload", data, X_File_Name=name); cid = (call("/api/chat/send", {"text": q, "files": [f["id"]], "compare": False, "suggest": False}).get("chat") or {}).get("id"); t = time.time(); a = {}
        while time.time() - t < 150:
            time.sleep(1); s = call("/api/chat?id=%s" % cid)
            if not s.get("busy"): m = s["chat"]["messages"][-1]; a = (m.get("answers") or [{}])[-1]; break
        said = a.get("a") or str(m.get("error") if a == {} and "m" in globals() else ""); good = all(w in re.sub(r"(?<=\d),(?=\d{3})", "", said.lower()).replace("\u00b1 ", "\u00b1").replace("\u00b13", "3 -3") for w in want) and (bool(a.get("read_text")) or not want[0].strip("-").isdigit()); ok += good
        print("%s %3ds %s | %s | seen=%s read=%r\n     %s" % ("ok  " if good else "MISS", time.time() - t, name, q, a.get("seen"), a.get("read_text"), " ".join(said.split())[:260]), flush=True)
finally:
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(app.pid)], capture_output=True) if os.name == "nt" else app.kill(); shutil.rmtree(home, ignore_errors=True)
print("%d of %d right" % (ok, len(CASES))); sys.exit(0 if ok == len(CASES) else 1)
