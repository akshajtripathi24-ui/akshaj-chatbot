"""Starts the installed app and asks the real model a question, like a guest would."""
import http.cookiejar, json, os, subprocess, sys, time, urllib.request
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = "http://localhost:8777"
app = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(PC, "app.py"), "--no-open"])
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def call(path, body=None):
    return json.load(web.open(urllib.request.Request(U + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=60))
for _ in range(90):
    try: call("/api/status"); break
    except OSError: time.sleep(1)
call("/api/auth/guest", {}); r = call("/api/chat/send", {"text": "Say hello to a robot in one short sentence.", "compare": False, "suggest": False}); cid = (r.get("chat") or {}).get("id"); t = time.time(); said = ""
while time.time() - t < 240:
    time.sleep(2); s = call("/api/chat?id=%s" % cid)
    if not s.get("busy"): said = " ".join(a.get("a", "") for a in s["chat"]["messages"][-1].get("answers", [])); break
print("It said, after %d seconds: %s" % (time.time() - t, said[:300])); r = call("/api/chat/send", {"text": "Who are you?", "compare": False, "suggest": False}); time.sleep(6); who = json.dumps(call("/api/chat?id=%s" % (r.get("chat") or {}).get("id")), ensure_ascii=False); print("Who are you:", "I'm Akshaj Chatbot" in who)
subprocess.run(["taskkill", "/F", "/T", "/PID", str(app.pid)], capture_output=True)
sys.exit(0 if len(said.strip()) > 3 and "had a problem" not in said and "I'm Akshaj Chatbot" in who and not any(x in said for x in ("ChatGPT", "Claude", "Gemini")) else 1)
