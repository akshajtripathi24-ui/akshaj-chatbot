"""A real model gets a program of 1,400 letters, and then a follow-up about its last lines. Before, it only saw the first part."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, urllib.request, http.cookiejar, subprocess
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = "http://localhost:8777"
app = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(PC, "app.py"), "--no-open"]); web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def call(path, body=None): return json.load(web.open(urllib.request.Request(U + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=60))
def ask(text, cid=None):
    r = call("/api/chat/send", {"text": text, "chat": cid, "compare": False, "suggest": False}); cid = r["chat"]["id"]; t = time.time()
    while time.time() - t < 420:
        time.sleep(1); s = call("/api/chat?id=%s" % cid)
        if not s.get("busy") and s["chat"]["messages"][-1].get("answers"): return " ".join(a.get("a", "") for a in s["chat"]["messages"][-1]["answers"]), cid, time.time() - t
    return "", cid, 420
ok = first = then = False
try:
    for _ in range(90):
        try: call("/api/status"); break
        except OSError: time.sleep(1)
    call("/api/auth/guest", {}); CODE = "".join("void step%d() {\n  digitalWrite(%d, HIGH);\n  delay(100);\n}\n" % (k, k + 2) for k in range(1, 20)) + "void waterThePlants() {\n  pump.run(4321);\n}\n"
    for go in range(4):                                          # (GitHub tries this with a tiny model that mixes things up. But these words are only in the last lines of the code, so it can only say them if it saw those)
        a, cid, t = ask("Which number is inside pump.run() in this code? Answer in one short sentence.\n" + CODE); print("%d s: %s" % (t, a[:200])); b, cid, t = ask("Which void function calls pump.run()? Answer with its name.", cid); print("%d s: %s" % (t, b[:200])); first, then = first or "4321" in a, then or "waterThePlants" in b; ok = first and then
        if ok: break
finally:
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(app.pid)], capture_output=True) if os.name == "nt" else app.kill()
print("OK" if ok else "WRONG"); sys.exit(0 if ok else 1)
