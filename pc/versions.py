"""Updates and older versions, from Settings (Pi feature 448).

GitHub tests every change on a real Windows computer. Only versions that passed show up here: the newest commit with a
green check is asked for its versions.json, which names the versions before it too. Once a day it asks for the newest one
(you can turn that off). Nothing about you is sent.

Before it switches, it keeps a copy of your chats and settings and of the app as it was, next to the app in "updates"."""
import ast
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(os.path.dirname(HERE), "updates")
REPO = "akshajtripathi24-ui/akshaj-chatbot"
TEST = os.environ.get("AKSHAJ_CHATBOT_GITHUB")                    # (the tests have a pretend GitHub)
API, RAW, ZIP = (TEST or "https://api.github.com", TEST or "https://raw.githubusercontent.com", TEST or "https://github.com")
DAY = 86400
KEEP = 2                                                         # how many copies of your chats stay in "updates"


class Cant(Exception):
    """Something a person can understand."""


def number(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))) or (0,)


def here():
    with open(os.path.join(HERE, "versions.json"), encoding="utf-8") as f:
        return json.load(f)[0]["version"]


def fetch(url, most):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "akshaj-chatbot"}), timeout=30) as r:
            data = r.read(most + 1)
    except OSError as e:
        raise Cant("GitHub is busy. Try again in an hour." if getattr(e, "code", 0) in (403, 429) else "I couldn't reach GitHub. Check the internet.") from e
    if len(data) > most:
        raise Cant("That download is much too big, so I stopped it.")
    return data


def tested():
    """The versions that passed every test, the newest first."""
    try:
        runs = json.loads(fetch("%s/repos/%s/actions/runs?branch=main&event=push&status=success&per_page=5" % (API, REPO), 5_000_000))["workflow_runs"]
        sha = next(r["head_sha"] for r in runs if r["conclusion"] == "success" and re.fullmatch(r"[0-9a-f]{40}", r["head_sha"]))
        try:
            rows = json.loads(fetch("%s/%s/%s/pc/versions.json" % (RAW, REPO, sha), 500_000))
        except Cant:
            raise Cant("The newest tested version is from before there was a list.") from None
        rows[0]["commit"] = sha
        out = [{"version": str(r["version"])[:12], "date": str(r["date"])[:10], "commit": r["commit"], "new": [str(n)[:200] for n in r["new"]][:12],
                "setup": str(r.get("setup") or "")[:300], "alone": bool(r.get("alone"))} for r in rows if re.fullmatch(r"[0-9a-f]{40}", str(r.get("commit")))]
    except (ValueError, KeyError, StopIteration, TypeError, IndexError) as e:
        raise Cant("GitHub's answer didn't make sense. Try again later.") from e
    return sorted(out, key=lambda r: number(r["version"]), reverse=True)[:30]


def code(folder):
    """The app's own files: not your chats, your settings or Python's leftovers."""
    for d, ds, fs in os.walk(folder):
        ds[:] = [x for x in ds if x != "__pycache__" and os.path.relpath(os.path.join(d, x), folder) != os.path.join("brain", "data")]
        for f in fs:
            p = os.path.relpath(os.path.join(d, f), folder)
            if p != os.path.join("brain", "config.json"):
                yield p


def unpack(data, to):
    """The "pc" folder out of GitHub's ZIP, checked before anything is replaced."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > 300_000_000:
                raise Cant("That download is much too big, so I stopped it.")
            for i in z.infolist():
                parts = i.filename.split("/")[1:]                # (GitHub puts everything in one folder)
                if i.is_dir() or parts[:1] != ["pc"] or parts[1:3] in (["brain", "data"], ["brain", "config.json"]):
                    continue
                if any(p in ("", ".", "..") or re.search(r'[\\:*?"<>|]', p) for p in parts):
                    raise Cant("That download has a strange file in it, so I stopped.")
                p = os.path.join(to, *parts[1:])
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "wb") as f:
                    f.write(z.read(i))
        for need in ("app.py", "requirements.txt", os.path.join("brain", "server.py")):
            if not os.path.exists(os.path.join(to, need)):
                raise Cant("That download isn't complete. Try again.")
        for p in code(to):
            if p.endswith(".py"):
                with open(os.path.join(to, p), "rb") as f:
                    ast.parse(f.read())
    except (zipfile.BadZipFile, SyntaxError, ValueError) as e:
        raise Cant("That download is broken. Try again.") from e


def packages(new):
    """Adds the Python packages the other version needs, when they aren't the same."""
    def read(folder, f):
        p = os.path.join(folder, f)
        return open(p, encoding="utf-8").read().split() if os.path.exists(p) else []
    wanted = ["requirements.txt"] if set(read(new, "requirements.txt")) - set(read(HERE, "requirements.txt")) else []
    if not wanted:
        return
    uv = os.path.join(os.path.dirname(HERE), "uv.exe" if os.name == "nt" else "uv")
    if not os.path.exists(uv):
        raise Cant("This version needs new parts. Run the setup command to get it.")
    r = subprocess.run([uv, "pip", "install", "--quiet", "--python", sys.executable, "-r", os.path.join(new, wanted[0])], capture_output=True, timeout=1200, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise Cant("The new parts didn't install, so nothing was changed. Check the internet, then try again.")


def keep_chats(version):
    data = os.path.join(HERE, "brain", "data")
    if not os.path.isdir(data):
        return
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(data) for f in fs)
    if shutil.disk_usage(FOLDER).free < size + 1_000_000_000:
        raise Cant("There isn't enough room on the disk to keep a copy of your chats first. Make some space, then try again.")
    shutil.copytree(data, os.path.join(FOLDER, "chats-%s-before-%s" % (time.strftime("%Y%m%d-%H%M%S"), version)), ignore=shutil.ignore_patterns("*.lock", "*.tmp"))
    copies = sorted(f for f in os.listdir(FOLDER) if re.match(r"chats-\d{8}-\d{6}-before-", f))
    for f in copies[:-KEEP]:
        shutil.rmtree(os.path.join(FOLDER, f), ignore_errors=True)


class Versions:
    def __init__(self, port):
        self.port, self.file, self.lock, self.step, self.error, self.checking = port, os.path.join(HERE, "brain", "data", "versions.json"), threading.Lock(), "", "", False
        try:
            with open(self.file, encoding="utf-8") as f:
                self.kept = json.load(f)
        except (OSError, ValueError):
            self.kept = {}

    def save(self, **new):
        with self.lock:
            self.kept.update(new)
            os.makedirs(os.path.dirname(self.file), exist_ok=True)
            with open(self.file + ".new", "w", encoding="utf-8") as f:
                json.dump(self.kept, f)
            os.replace(self.file + ".new", self.file)

    def check(self):
        try:
            self.save(list=tested(), checked=time.time())
            return ""
        except Cant as e:
            self.save(tried=time.time())
            return str(e)

    def daily(self):
        """Asks GitHub in the background, once a day at most."""
        if self.kept.get("auto", True) and not self.checking and time.time() - max(self.kept.get("checked", 0), self.kept.get("tried", 0)) > DAY:
            self.checking = True

            def go():
                try:
                    self.check()
                finally:
                    self.checking = False
            threading.Thread(target=go, daemon=True).start()

    def result(self):
        p = os.path.join(FOLDER, "result.json")
        try:
            with open(p, encoding="utf-8") as f:
                r = json.load(f)
            os.remove(p)
            return r
        except (OSError, ValueError):
            return None

    def state(self):
        now, rows = here(), self.kept.get("list") or []
        newest = rows[0] if rows and number(rows[0]["version"]) > number(now) else None
        return {"version": now, "list": [dict({k: v for k, v in r.items() if k != "commit"}, now=r["version"] == now) for r in rows], "newest": newest and newest["version"],
                "note": bool(newest and self.kept.get("auto", True) and self.kept.get("hide") != newest["version"]), "auto": self.kept.get("auto", True), "checked": self.kept.get("checked", 0),
                "checking": self.checking, "step": self.step, "error": self.error}

    def switch(self, version, lab):
        row = next((r for r in self.kept.get("list") or [] if r["version"] == version), None)
        if not row:
            raise Cant("I don't know that version. Press Check for updates first.")
        if version == here():
            raise Cant("That's the version you have now.")
        if lab.chat.busy:
            raise Cant("Wait until the answer being written is finished.")
        with self.lock:
            if self.step:
                raise Cant("It's already busy with that.")
            self.step, self.error = "Downloading version %s" % version, ""
        threading.Thread(target=self.work, args=(row, lab), daemon=True).start()

    def work(self, row, lab):
        try:
            os.makedirs(FOLDER, exist_ok=True)
            new, old = os.path.join(FOLDER, "new"), os.path.join(FOLDER, "old")
            for f in (new, old):
                shutil.rmtree(f, ignore_errors=True)
            unpack(fetch("%s/%s/archive/%s.zip" % (ZIP, REPO, row["commit"]), 200_000_000), new)
            self.step = "Checking its parts"
            packages(new)
            self.step = "Keeping a copy of your chats"
            lab.chat.flush()
            keep_chats(row["version"])
            for p in code(HERE):
                os.makedirs(os.path.dirname(os.path.join(old, p)), exist_ok=True)
                shutil.copyfile(os.path.join(HERE, p), os.path.join(old, p))
            if lab.chat.busy:
                raise Cant("Somebody started a new answer. Try again when it's finished.")
            newest = self.kept["list"][0]["version"]
            self.save(hide=newest if number(row["version"]) < number(here()) else self.kept.get("hide"))      # (no "there's a new version" right after you went back)
            helper, plan = os.path.join(FOLDER, "switcher.py"), os.path.join(FOLDER, "plan.json")
            shutil.copyfile(os.path.join(HERE, "switcher.py"), helper)
            with open(plan, "w", encoding="utf-8") as f:
                json.dump({"app": HERE, "new": new, "old": old, "port": self.port, "log": os.path.join(FOLDER, "log.txt"), "result": os.path.join(FOLDER, "result.json"), "version": row["version"]}, f)
            self.step = "Starting version %s" % row["version"]
            time.sleep(1.5)                                      # (the page asks how it's going)
            subprocess.Popen([sys.executable, "-X", "utf8", helper, plan], cwd=FOLDER, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             **({"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}))
            lab.chat.flush()
            os._exit(0)
        except Cant as e:
            self.step, self.error = "", str(e)
        except Exception as e:                                   # (the page is waiting to hear how it went)
            self.step, self.error = "", "That didn't work, so nothing was changed (%s)." % type(e).__name__


def install(server, send):
    H = server.Handler
    get, post, v = H.do_GET, H.do_POST, Versions(server.PORT)

    def owner(self):
        s = self._who()
        return s and (self._pi_owner(s) or not getattr(self.lab.accounts, "accounts", None))

    def do_GET(self):
        if self.path.split("?")[0] != "/pc/versions":
            return get(self)
        if not owner(self):
            return send(self, 403, {"error": "Only the owner (the first account made here) can change the version.", "version": here()})
        v.daily()
        return send(self, 200, dict(v.state(), result=v.result()))

    def do_POST(self):
        if self.path.split("?")[0] != "/pc/versions":
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or "json" not in (self.headers.get("Content-Type") or "") or n > 5000:
            self.close_connection = True
            return send(self, 403, {"error": "That can't be read."})
        raw = self.rfile.read(n)
        if not owner(self):
            return send(self, 403, {"error": "Only the owner (the first account made here) can change the version."})
        try:
            b = json.loads(raw or b"{}")
            if b.get("do") == "check":
                why = v.check()
                if why:
                    raise Cant(why)
            elif b.get("do") == "auto":
                v.save(auto=bool(b.get("on")))
            elif b.get("do") == "hide":
                v.save(hide=v.state()["newest"])
            elif b.get("do") == "switch":
                v.switch(str(b.get("version")), self.lab)
            else:
                raise Cant("That can't be read.")
        except Cant as e:
            return send(self, 409, {"error": str(e)})
        except (ValueError, AttributeError):
            return send(self, 400, {"error": "That can't be read."})
        return send(self, 200, v.state())
    H.do_GET, H.do_POST = do_GET, do_POST
