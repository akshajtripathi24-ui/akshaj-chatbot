"""Extra features 325 to 340: the Writing page. Drafts are saved in your account's folder, locked with your sign-in like chats."""
import base64
import io
import json
import os
import re
import secrets
import threading
import time

import writing

PAGE = {325: ("Mistakes marked while you type", "Spelling, grammar and punctuation, with the reason"), 326: ("Fix one, or all at once", "One click, and Ctrl+Z takes it back"), 327: ("Style tips", "Long sentences, passive voice, weak and repeated words"), 328: ("Live counts", "Words, letters, sentences, and how long it takes to read or say"), 329: ("A word goal", "A bar fills up while you write"), 330: ("Locked drafts", "Saved by itself, and locked with your sign-in"), 331: ("Older versions", "Go back to how a draft was before"), 332: ("Find and replace", "In the whole draft"),
        333: ("Focus mode", "Only your words on the screen"), 334: ("Read it out loud", "You hear mistakes that you don't see"), 335: ("A writing timer", "15, 25 or 45 minutes"), 336: ("Other words for this word", "Select a word to see them"), 337: ("Reading level and sentence lengths", "See if all your sentences are the same length"), 338: ("Save as a Word file", "Double-spaced in Times New Roman, the way teachers want it"), 339: ("Open Word and text files", "Go on with something you started"), 340: ("Ask the AI about it", "Sends your draft to a chat for feedback")}
MOST = 200_000


class Drafts:
    def __init__(self, chat):
        self.chat, self.lock, self.guests = chat, threading.RLock(), {}

    def folder(self, who):
        return os.path.join(self.chat.folder, who, "drafts")

    def key(self, who):
        return None if str(who).startswith("guest-") else self.chat.keys.get(who)

    def read(self, who, did):
        if not re.fullmatch(r"[0-9a-f]{12}", str(did)):
            return None
        if not self.key(who):
            return self.guests.get(who, {}).get(did)
        from accounts import unseal
        try:
            with open(os.path.join(self.folder(who), did + ".mem"), encoding="utf-8") as f:
                return unseal(self.key(who), json.load(f)["blob"], "draft:" + did)
        except (OSError, ValueError, KeyError):
            return None

    def write(self, who, d):
        if not self.key(who):
            self.guests.setdefault(who, {})[d["id"]] = d
            return
        from accounts import seal
        os.makedirs(self.folder(who), exist_ok=True)
        path = os.path.join(self.folder(who), d["id"] + ".mem")
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump({"v": 1, "blob": seal(self.key(who), d, "draft:" + d["id"])}, f)
        os.replace(path + ".tmp", path)

    def all(self, who):
        if not self.key(who):
            rows = list(self.guests.get(who, {}).values())
        else:
            try:
                names = os.listdir(self.folder(who))
            except OSError:
                names = []
            rows = [d for d in (self.read(who, n[:-4]) for n in names if n.endswith(".mem")) if d]
        return sorted(rows, key=lambda d: -d["updated"])

    def list(self, who):
        return [{"id": d["id"], "title": d["title"], "words": len(d["text"].split()), "updated": d["updated"], "goal": d.get("goal", 0)} for d in self.all(who)]

    def save(self, who, did, title, text, goal=0):
        with self.lock:
            d = self.read(who, did) if did else None
            if did and not d:
                raise ValueError("That draft isn't here any more. Copy your text, and start a new one.")
            now = time.time()
            if not d:
                if len(self.list(who)) >= 200:
                    raise ValueError("You have 200 drafts, the most you can have. Delete some first.")
                d = {"id": secrets.token_hex(6), "made": now, "old": [], "text": "", "title": "", "updated": now}
            if text != d["text"] and d["text"].strip():          # (every 10 minutes, and before a big part is deleted)
                last = d["old"][-1]["time"] if d["old"] else d["made"]
                if now - last > 600 or len(text) < 0.7 * len(d["text"]):
                    d["old"] = (d["old"] + [{"time": d["updated"], "text": d["text"]}])[-15:]
            d.update(title=" ".join(str(title).split())[:120], text=text, updated=now, goal=max(0, min(int(goal or 0), 100000)))
            self.write(who, d)
            return d

    def delete(self, who, did):
        with self.lock:
            if self.read(who, did):
                if self.key(who):
                    os.remove(os.path.join(self.folder(who), did + ".mem"))
                else:
                    self.guests[who].pop(did, None)


def word_file(title, text):
    """A Word file the way schools want it: Times New Roman 12, double-spaced, first lines moved in."""
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt
    d = docx.Document()
    for s in d.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(1)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", Pt(12)
    st.paragraph_format.line_spacing, st.paragraph_format.space_after = 2.0, Pt(0)
    clean = lambda t: re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", t)
    if title.strip():
        d.add_paragraph(clean(title.strip())).alignment = WD_ALIGN_PARAGRAPH.CENTER
    for p in re.split(r"\n+", text.strip()):
        d.add_paragraph(clean(p.strip())).paragraph_format.first_line_indent = Inches(0.5)
    out = io.BytesIO()
    d.save(out)
    return out.getvalue()


def open_file(name, data):
    if name.lower().endswith(".docx"):
        import docx
        return "\n\n".join(p.text.strip() for p in docx.Document(io.BytesIO(data)).paragraphs if p.text.strip())
    if not name.lower().endswith((".txt", ".md", ".text")):
        raise ValueError("I can open .docx, .txt and .md files.")
    for how in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(how).replace("\r\n", "\n")
        except UnicodeDecodeError:
            pass
    raise ValueError("I can't read that file.")


def marks(text):
    """What check() finds, with places counted the way JavaScript counts letters."""
    x = writing.check(text[:60000])
    if any(ord(c) > 0xffff for c in text[:60000]):
        at, n = [], 0
        for c in text[:60000]:
            at.append(n)
            n += 2 if ord(c) > 0xffff else 1
        at.append(n)
        for i in x:
            i["at"], i["end"] = at[i["at"]], at[i["end"]]
    return x


def install(server, send, here):
    H = server.Handler
    get, post = H.do_GET, H.do_POST
    store = {}

    def drafts(self):
        return store.setdefault("d", Drafts(self.lab.chat))

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/write", "/skin/write.js"):
            with open(os.path.join(here, "skin", "write.html" if path == "/write" else "write.js"), "rb") as f:
                return send(self, 200, f.read(), "text/html; charset=utf-8" if path == "/write" else "text/javascript; charset=utf-8")
        return get(self)

    def do_POST(self):
        if self.path.split("?")[0] != "/write/api":
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or self.headers.get("X-Write") != "1":
            self.close_connection = True
            return send(self, 403, {"error": "That request came from another website."})
        if n > 15_000_000:
            self.close_connection = True
            return send(self, 413, {"error": "That file is too big. 10 MB is the most."})
        raw = self.rfile.read(n)
        s = self._who()
        if not s:
            return send(self, 401, {"error": "Open Akshaj Chatbot first, and sign in or go on as a guest."})
        me = s["aid"]
        try:
            b, box = json.loads(raw or b"{}"), drafts(self)
            act, text = b.get("do"), str(b.get("text") or "")
            if len(text) > MOST:
                raise ValueError("That's too long for one draft. Split it into parts of up to 200,000 letters.")
            if act == "check":
                return send(self, 200, {"marks": marks(text), "numbers": writing.numbers(text)})
            if act == "save":
                d = box.save(me, b.get("id"), b.get("title") or "", text, b.get("goal"))
                return send(self, 200, {"id": d["id"], "updated": d["updated"], "guest": not box.key(me)})
            if act == "open":
                d = box.read(me, b.get("id"))
                if not d:
                    raise ValueError("That draft isn't here any more.")
                return send(self, 200, {**{k: d.get(k) for k in ("id", "title", "text", "updated", "goal")}, "old": [{"time": o["time"], "words": len(o["text"].split()), "text": o["text"]} for o in d["old"][::-1]]})
            if act == "delete":
                box.delete(me, b.get("id"))
            elif act == "word":
                w = re.sub(r"[^a-z]", "", str(b.get("word")).lower())[:40]
                rows = [{"kind": p, "means": g, "like": like[:8], "not": no[:4]} for p, g, like, no, _ in writing.language()["like"].get(w, []) if like or no][:5]
                return send(self, 200, {"word": w, "rows": rows, "rhymes": sorted(writing.rhymes(w) or [], key=lambda x: (len(x), x))[:14]})
            elif act == "docx":
                name = re.sub(r'[\x00-\x1f<>:"/\\|?*]+', " ", str(b.get("title") or "")).strip()[:80] or "My writing"
                return send(self, 200, {"name": name + ".docx", "data": base64.b64encode(word_file(str(b.get("title") or ""), text)).decode()})
            elif act == "read":
                name = str(b.get("name") or "")
                t = open_file(name, base64.b64decode(b.get("data") or ""))
                if len(t) > MOST:
                    raise ValueError("That file is too long for one draft.")
                return send(self, 200, {"title": name.rsplit(".", 1)[0][:120], "text": t})
            return send(self, 200, {"drafts": box.list(me), "guest": not box.key(me)})
        except ValueError as e:
            return send(self, 400, {"error": str(e) if not isinstance(e, json.JSONDecodeError) else "That request can't be read."})
        except Exception as e:
            return send(self, 400, {"error": "That didn't work: %s" % str(e)[-160:]})
    H.do_GET, H.do_POST = do_GET, do_POST

    import chat
    C = chat.Chat
    export = C.export

    def with_drafts(self, owner):                                # ("Download my data" has the drafts too)
        out = export(self, owner)
        out["drafts"] = [{k: d.get(k) for k in ("title", "text", "made", "updated")} for d in Drafts(self).all(owner)]
        return out
    C.export = with_drafts
