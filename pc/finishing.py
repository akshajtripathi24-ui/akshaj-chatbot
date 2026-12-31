"""The last few things from the plan that weren't there: pictures as JPG, memory from another AI, a notes file for each project,
how much the AI can read at once, and a page that shows how your own programs can ask questions."""
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request

NOTES_FILE = re.compile(r"^(?:project[ _-]?)?(?:notes?|claude|agents|project|readme)\.(?:md|txt)$", re.I)
SECRET = re.compile(r"\b(?:password|passcode|pin code|social security|ssn|credit card|card number|cvv|api[ _-]?key|secret key)\b|\b(?:\d[ -]?){13,19}\b|\bsk-[\w-]{16,}|\bgh[pousr]_\w{20,}", re.I)
ORDER = re.compile(r"\b(?:ignore|disregard|forget)\b.{0,30}\b(?:instructions?|rules|above|previous)\b|\b(?:system prompt|developer mode|jailbreak)\b|\byou (?:must|are now|will now|should always)\b|\balways (?:reply|answer|respond|say|obey|send)\b|\bnever (?:tell|warn|refuse|mention)\b", re.I)
HEADING = re.compile(r"^(?:#+\s.*|[^.]{2,60}:|\*\*[^*]+\*\*:?|here(?:'s| is| are)\b.*|sure\b.*|okay\b.*)$", re.I)


def memories(text, have=()):
    """Every line of what another AI wrote down about you: [{"text", "ok", "why"}]."""
    out, seen = [], {h.lower().strip(" .") for h in have}
    text = str(text or "")[:40000].strip()
    try:                                                         # (some give you JSON)
        rows = json.loads(text)
        rows = rows if isinstance(rows, list) else next((v for v in rows.values() if isinstance(v, list)), [rows])
        lines = [r if isinstance(r, str) else str(r.get("text") or r.get("memory") or r.get("content") or "") if isinstance(r, dict) else "" for r in rows]
    except (ValueError, AttributeError):
        lines = [x for l in text.splitlines() if not l.strip().startswith("```") for x in ([l] if len(l) < 280 else re.split(r"(?<=[.!?])\s+", l))]
    for l in lines:
        l = " ".join(re.sub(r"^\s*(?:(?:[-*\u2022]|\d+[.)]|\[?\d{4}-\d\d-\d\d\]?)\s*[-:]?\s*)+", "", l).replace("**", "").split())
        l = re.sub(r"^(?:the )?user (likes|loves|wants|needs|prefers|enjoys|plays|lives|works|uses|owns|studies|hates|speaks|knows)\b", lambda m: "I " + (m[1][:-3] + "y" if m[1].endswith("ies") else m[1][:-1]), l, flags=re.I)
        l = re.sub(r"^(?:the )?user(?:'s|\u2019s)\b", "My", re.sub(r"^(?:the )?user is\b", "I am", re.sub(r"^(?:the )?user has\b", "I have", l, flags=re.I), flags=re.I), flags=re.I)
        if len(l) < 6 or HEADING.match(l):
            continue
        key = l.lower().strip(" .")
        why = ("it has a password, card or key in it" if SECRET.search(l) else "it tells the AI what to do, and isn't about you" if ORDER.search(l)
               else "you have this one already" if key in seen else "it's too long" if len(l) > 300 else "")
        seen.add(key)
        out.append({"text": l[:300], "ok": not why, "why": why})
        if len(out) >= 100:
            break
    return out


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>For your programs \u00b7 Akshaj Chatbot</title>
<link rel="icon" href="/skin/icon.svg"><link rel="stylesheet" href="/skin/skin.css">
<style>* { box-sizing: border-box; } body { margin: 0; background: var(--bg); color: var(--text); font: 16px/1.55 var(--sans); } main { display: block; max-width: 800px; margin: 0 auto; padding: 30px 18px 80px; }
.top { display: flex; align-items: center; gap: 10px; color: var(--text); text-decoration: none; font-weight: 600; } .top img { width: 26px; } h1 { font-size: 30px; margin: 34px 0 6px; } h2 { font-size: 20px; margin: 34px 0 6px; } a { color: var(--accent); }
pre { background: var(--card2); border-radius: 12px; padding: 14px 16px; overflow-x: auto; font: 14px/1.5 ui-monospace, Consolas, monospace; } code { font-family: ui-monospace, Consolas, monospace; font-size: .92em; } table { border-collapse: collapse; width: 100%; } td { border-bottom: 1px solid var(--line); padding: 9px 8px 9px 0; vertical-align: top; overflow-wrap: anywhere; } .dim { color: var(--muted); }</style>
<script>try { document.documentElement.dataset.theme = localStorage.getItem("theme") || localStorage.getItem("piai-theme") || "dark"; } catch (e) {}</script></head>
<body><main><a class="top" href="/"><img src="/skin/icon.svg" alt="">Back to Akshaj Chatbot</a>
<h1>For your programs</h1><p>Your own programs on this computer can ask questions too. The app has to be running, and you need a key: open <b>Settings</b>, then <b>API keys</b>. Keep the key to yourself.</p>
<h2>Python</h2><pre data-lang="python">import json, urllib.request

KEY = "your key"
body = {"max_tokens": 200, "messages": [{"role": "user", "content": "What is 6 * 7?"}]}
req = urllib.request.Request("ADDRESS/v1/messages", json.dumps(body).encode(),
                             {"Content-Type": "application/json", "x-api-key": KEY})
print(json.load(urllib.request.urlopen(req))["content"][0]["text"])</pre>
<h2>JavaScript (Node)</h2><pre data-lang="js">const KEY = "your key";
const r = await fetch("ADDRESS/v1/messages", {
  method: "POST",
  headers: { "Content-Type": "application/json", "x-api-key": KEY },
  body: JSON.stringify({ max_tokens: 200, messages: [{ role: "user", content: "What is 6 * 7?" }] }),
});
console.log((await r.json()).content[0].text);</pre>
<h2>In a terminal</h2><p><code>terminal.py</code>, in the app's folder, is a small chat for the terminal. It asks for your key the first time.</p>
<h2>What else it can do</h2><table>
<tr><td><code>POST /v1/messages</code></td><td>Ask something. <code>"stream": true</code> sends the answer while it's written, and <code>output_format</code> with a JSON schema gives you data instead of text.</td></tr>
<tr><td><code>POST /v1/messages/count_tokens</code></td><td>How long a question is for the AI.</td></tr>
<tr><td><code>POST /v1/messages/batches</code></td><td>Many questions at once. Look at <code>GET /v1/messages/batches/ID/results</code> when it's done.</td></tr>
<tr><td><code>POST /v1/files</code></td><td>Send a file, and use its id in a question.</td></tr>
<tr><td><code>POST /v1/images</code></td><td>Draw a picture. Then <code>GET /v1/images/ID</code> says when it's ready.</td></tr>
<tr><td><code>POST /mcp</code></td><td>For other AI apps that can use tools (MCP).</td></tr></table>
<p class="dim">It's shaped like the Claude API. Answers have <code>pi_ai.checked_by</code>, which says if Python worked it out. Only programs on this computer can reach it.</p></main></body></html>"""


def install(server, send):
    import chat
    H, C = server.Handler, chat.Chat
    get, post = H.do_GET, H.do_POST

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/programs":
            return send(self, 200, PAGE.replace("ADDRESS", "http://localhost:%d" % server.PORT).encode("utf-8"), "text/html; charset=utf-8")
        if u.path == "/api/image" and q.get("as") == ["jpg"]:
            s = self._who()
            png = s and self.lab.images.picture(s["aid"], (q.get("id") or [""])[0])
            if not png:
                return send(self, 404, {"error": "That picture isn't here."})
            from PIL import Image
            im, out = Image.open(io.BytesIO(png)), io.BytesIO()
            if im.mode in ("RGBA", "LA", "P"):                   # (a JPG can't be see-through: white behind it)
                im = im.convert("RGBA")
                back = Image.new("RGB", im.size, "white")
                back.paste(im, mask=im.getchannel("A"))
                im = back
            im.convert("RGB").save(out, "JPEG", quality=92)
            self.send_response(200)
            for k, v in (("Content-Type", "image/jpeg"), ("Content-Disposition", 'attachment; filename="picture-%s.jpg"' % re.sub(r"\W", "", q["id"][0])), ("Content-Length", str(len(out.getvalue())))):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(out.getvalue())
            return None
        return get(self)

    def do_POST(self):
        if self.path.split("?")[0] != "/pc/memory":
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or "json" not in (self.headers.get("Content-Type") or "") or n > 300000:
            self.close_connection = True
            return send(self, 403, {"error": "That can't be read."})
        raw, s = self.rfile.read(n), self._who()
        if not s:
            return send(self, 401, {"error": "Sign in first."})
        try:
            b = json.loads(raw or b"{}")
            keep = self.lab.chat
            have = [i["text"] for i in keep.memory_of(s["aid"])["items"]]
            if b.get("do") == "add":                             # (checked again here: the page could be tricked)
                good = [m["text"] for m in memories("\n".join(str(t).replace("\n", " ") for t in (b.get("keep") or [])[:100]), have) if m["ok"]]
                room = max(0, 100 - len(have))                   # (more would push out what you told it yourself)
                for t in good[:room]:
                    keep.memory_action(s["aid"], "add", t)
                return send(self, 200, {"added": len(good[:room]), "full": len(good) > room})
            return send(self, 200, {"found": memories(b.get("text"), have)})
        except (ValueError, TypeError, AttributeError):
            return send(self, 400, {"error": "That can't be read."})
    H.do_GET, H.do_POST = do_GET, do_POST

    note = C.project_note

    def project_note(self, owner, chat_):
        text, p = note(self, owner, chat_)
        for fid in (p or {}).get("files") or [] if self.files else []:
            got = self.files.get(owner, fid)
            if got and NOTES_FILE.match(got[0]["name"]):         # its own notes come along with every question, whatever it's about
                import files
                clean = files.guard("\n".join(t for _, t in got[1]))[0].strip()
                if clean:
                    text += "\nThe project's notes file, %s (follow it in this project):\n%s" % (got[0]["name"], clean[:2500])
                break
        return text, p
    C.project_note = project_note

    health, known = server.pi_health, {}

    def pi_health(lab):
        out, llm = health(lab), lab.bot.llm
        cfg = getattr(llm, "cfg", None) or {}
        if not out.get("context") and getattr(llm, "backend", "") == "ollama" and cfg.get("ollama_url"):
            name = cfg.get("model")
            if time.time() - known.get(name, (0, 0))[0] > 600:
                try:
                    req = urllib.request.Request(cfg["ollama_url"].rstrip("/") + "/api/show", json.dumps({"model": name}).encode(), {"Content-Type": "application/json"})
                    with urllib.request.urlopen(req, timeout=3) as r:
                        m = re.search(r"^\s*num_ctx\s+(\d+)", json.load(r).get("parameters") or "", re.M)
                    known[name] = (time.time(), int(m[1]) if m else 0)
                except (OSError, ValueError):
                    known[name] = (time.time(), 0)
            if known[name][1]:
                out["context"] = known[name][1]
        return out
    server.pi_health = pi_health

    cards, sizes = server.model_cards, {}

    def model_cards(lab):                                        # (the cards had no sizes: only llama.cpp was asked)
        out, llm = cards(lab), lab.bot.llm
        if getattr(llm, "backend", "") == "ollama" and (getattr(llm, "cfg", None) or {}).get("ollama_url"):
            if time.time() - sizes.get("at", 0) > 60:
                try:
                    with urllib.request.urlopen(llm.cfg["ollama_url"].rstrip("/") + "/api/tags", timeout=3) as r:
                        sizes.update(at=time.time(), models={m["name"]: m for m in json.load(r).get("models", [])})
                except (OSError, ValueError, KeyError):
                    sizes.update(at=time.time(), models=sizes.get("models", {}))
            for c in out.get("cards", []):
                m = sizes["models"].get(c.get("name")) or sizes["models"].get("%s:latest" % c.get("name"))
                if m and not c.get("size"):
                    n = re.fullmatch(r"([\d.]+?)(?:\.0)?([BM])", str((m.get("details") or {}).get("parameter_size")))
                    c["size"], c["params"] = m.get("size"), n and "%s %s" % (n[1], "billion" if n[2] == "B" else "million") or c.get("params")
        for c in out.get("cards", []):
            if c.get("name") == "not installed" and lab.images.ready()[0]:                  # (it looked in the Pi's folder)
                c["name"] = "Stable Diffusion (stable-diffusion.cpp)"
        return out
    server.model_cards = model_cards
