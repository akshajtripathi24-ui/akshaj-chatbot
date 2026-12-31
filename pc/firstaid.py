"""Six things the Pi's code promises that didn't hold up here:

- "No fake papers or books": a made-up study with a made-up DOI came through without a word.
- "No made-up facts about you": "As a 15-year-old who loves chess, you should..." stayed in the answer.
- "People go first": while the test questions ran, your own message was refused.
- Your ISS and stock trackers run on the Pi, not here. The question is looked up instead of asking to read them.
- Your project notes: the list of folders was split at ":", which is in every Windows path (C:\\...).
- "Where is the ISS?" has an exact answer."""
import os
import re
import socket
import threading
import time
import urllib.parse

NAMES = r"[A-Z][\w'\u2019-]+"
ID = re.compile(r"\b10\.\d{4,9}/[^\s\"')\]]+|\barXiv:?\s*\d{4}\.\d{4,5}|\bISBN(?:-1[03])?:?\s*[\d-]{10,17}[\dX]\b", re.I)
PAPER = re.compile(r"\b%s(?:,? (?:and|&) %s| et al\.?),?\s*\(?(?:19|20)\d\d\)?|\b(?:Journal|Proceedings|Annals|Transactions) (?:of|on) (?:the )?[A-Z]\w+|\b%s \((?:19|20)\d\d\)" % (NAMES, NAMES, NAMES))
WANTS = re.compile(r"\b(?:books?|papers?|stud(?:y|ies)|articles?|references?|citations?|cite|bibliography|sources?|journals?|research(?:ers)?)\b", re.I)
BOOK = re.compile(r"[\"\u201c*_][^\"\u201d*_\n]{4,90}[\"\u201d*_]+,?\s+(?:by|\()\s*%s" % NAMES)
AGE = re.compile(r"(^|(?<=[.!?]\s)|(?<=\n))(?:As|Since you(?:'|\u2019)?re|Because you(?:'|\u2019)?re|Since you are|Because you are|Being)\s+(?:an?\s+)?\d{1,2}[- ]year[- ]old\b[^,.!?\n]{0,80},\s*(\w)")
NOTE = "\n\n*I can't check that these books or papers exist, and AIs often make them up. Look for them on [Google Scholar](https://scholar.google.com/) or in a library before you use them.*"


def unknown_work(question, answer, known):
    """Does the answer name a paper or book that nothing it read has?"""
    text = re.sub(r"```.*?```", " ", answer, flags=re.S)
    found = [m[0] for m in ID.finditer(text)]
    if WANTS.search(question or ""):
        found += [m[0] for m in PAPER.finditer(text)] + [m[0] for m in BOOK.finditer(text)]
    flat = lambda t: re.sub(r"\W+", " ", t.lower()).strip()
    have = flat(known + " " + (question or ""))
    return [f for f in found if flat(f) not in have]


def here(url):
    """Is a program answering at this address on this computer? (Other addresses count as yes.)"""
    u = urllib.parse.urlparse(url or "")
    if u.hostname not in ("127.0.0.1", "localhost"):
        return bool(u.hostname)
    try:
        with socket.create_connection((u.hostname, u.port or 80), 0.3):
            return True
    except OSError:
        return False


def folders(app_folder, home=None):
    env = os.environ.get("KNOWLEDGE_DIRS")
    if env:
        return [d for d in env.split(os.pathsep) if os.path.isdir(d)]
    home = home or os.path.expanduser("~")
    mine = [os.path.join(home, *p) for p in (("my-projects",), ("Documents", "my-projects"), ("OneDrive", "Documents", "my-projects"))]
    return [app_folder] + [d for d in mine if os.path.isdir(d)]


WHERE = re.compile(r"^\s*(?:please\s+)?(?:tell me\s+)?(?:where(?:'s|\u2019s|\s+is|\s+are)\s+(?:the\s+)?(?:iss|(?:international\s+)?space\s+station)|(?:iss|space\s+station)\s+(?:location|position)|what\s+is\s+the\s+(?:iss|space\s+station)\s+(?:over|above))\b.{0,30}$", re.I)


def iss(sources):
    p = sources._http_json("http://api.open-notify.org/iss-now.json")["iss_position"]
    lat, lon = float(p["latitude"]), float(p["longitude"])
    return ("The International Space Station is at **%.1f\u00b0 %s, %.1f\u00b0 %s** right now. It goes all the way around the Earth in about 90 minutes, so in one minute it's already somewhere else.\n\n"
            "[See that spot on a map](https://www.openstreetmap.org/?mlat=%.3f&mlon=%.3f#map=3/%.2f/%.2f)" % (abs(lat), "north" if lat >= 0 else "south", abs(lon), "east" if lon >= 0 else "west", lat, lon, lat, lon))


def install():
    import chat
    import connectors
    import evals
    import knowledge
    import sources
    C, E = chat.Chat, evals.Evals
    finish = chat.finish

    def checked(entry, looked):
        a = entry.get("a") or ""
        entry["a"] = AGE.sub(lambda m: m[1] + m[2].upper(), a)
        finish(entry, looked)
        if entry.get("checked") not in ("exact", "replaced", "file"):
            known = (looked or {}).get("text", "") + " ".join(s.get("title", "") for s in entry.get("sources") or [])
            odd = unknown_work(entry.get("q"), entry.get("a") or "", known)
            if odd:
                entry["a"], entry["maybe_fake"], entry["confidence"] = entry["a"].rstrip() + NOTE, odd[:5], "unsure"
    chat.finish = checked

    match = connectors.match

    def reachable(question, settings):
        hit = match(question, settings)
        return hit if hit and here((settings.get(hit[0]) or {}).get("url") or connectors.CONNECTORS[hit[0]]["url"]) else None
    connectors.match = reachable
    # (Windows writes folders with \\, and the coding helper then took a test file for the broken one)
    import codefolder
    files = codefolder.files
    codefolder.files = lambda *a, **kw: [f.replace(os.sep, "/") for f in files(*a, **kw)]
    knowledge.folders = lambda: folders(knowledge.HERE)

    job = C._sources_job

    def _sources_job(self, chat_, msg, q, *a, **kw):
        if WHERE.match(q or "") and not chat_.get("no_lookup") and not reachable(q, self.connectors.get(chat_.get("owner"), {})):
            self._set("looking")
            try:
                entry = {"a": iss(sources), "confidence": "checked", "checked": "exact", "checked_by": "python", "sources": [{"title": "Open Notify: where the ISS is", "url": "http://open-notify.org/Open-Notify-API/ISS-Location-Now/"}]}
            except Exception:
                entry = {"a": "I couldn't check where the space station is just now, and it moves 8 km every second, so I won't guess.", "confidence": "unsure"}
            with self.lock:
                msg["answers"].append({"q": q, "writing": False, "seconds": round(time.time() - msg["time"], 1), **entry})
                chat_["updated"] = time.time()
                self._save(chat_)
            return True
        return job(self, chat_, msg, q, *a, **kw)
    C._sources_job = _sources_job

    # people go first: a test question makes room, and is asked again when it's quiet
    send, ask = C.send, E._ask
    cut = threading.Event()

    def _send(self, owner, *a, **kw):
        if getattr(self, "busy", False) and getattr(self, "busy_owner", None) == "guest-evals" and owner != "guest-evals":
            cut.set()
            self.stop_asked = True
            end = time.time() + 20
            while self.busy and time.time() < end:
                time.sleep(0.05)
        return send(self, owner, *a, **kw)

    def _ask(self, q, *a, **kw):
        for _ in range(20):
            cut.clear()
            said = ask(self, q, *a, **kw)
            if not cut.is_set():
                return said
            quiet = time.time()
            while time.time() - quiet < 15:                      # (they may have more to ask)
                quiet = time.time() if self.chat.busy else quiet
                time.sleep(0.5)
        return said
    C.send, E._ask = _send, _ask

    import accounts
    A = next(c for c in vars(accounts).values() if isinstance(c, type) and hasattr(c, "start_2fa"))
    start = A.start_2fa

    def start_2fa(self, *a, **kw):                               # (an authenticator app would have listed it as "Pi AI")
        out = start(self, *a, **kw)
        return {k: v.replace("Pi%20AI", "Akshaj%20Chatbot") if isinstance(v, str) else v for k, v in out.items()}
    A.start_2fa = start_2fa

    # Hooks: Windows can't start a .py or .ps1 file by itself, so only .bat worked. They also get this app's own folder.
    import subprocess
    import sys
    import types
    import updater
    if not os.environ.get("PI_HOOKS"):
        updater.HOOKS = os.path.join(os.path.expanduser("~"), ".akshaj-chatbot", "hooks")

    def run(cmd, *a, **kw):
        ext = os.path.splitext(cmd[0])[1].lower() if len(cmd) == 1 else ""
        how = {".py": [sys.executable, "-X", "utf8"], ".ps1": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]}.get(ext)
        return subprocess.run([*how, *cmd] if how and (os.name == "nt" or ext == ".py") else cmd, *a, **kw)
    updater.subprocess = types.SimpleNamespace(**{**{k: getattr(subprocess, k) for k in dir(subprocess) if not k.startswith("__")}, "run": run})
