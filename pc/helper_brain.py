"""The helper brain, trained on this computer.

Self-training collects facts that were checked against Wikipedia. Once a day, when nobody has chatted for a while, a small
model (0.5B) is taught those facts. Then it takes an exam in Ollama, and it's kept only if it remembers at least 60% and
isn't worse than the last one on questions it never practiced. On the Pi, a second computer had to do the training."""
import datetime
import glob
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request

PROGRAMS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "programs")
TOOLS = os.environ.get("HELPER_TOOLS") or os.path.join(PROGRAMS, "trainer")
MODEL = "akshaj-helper"
QUIET = 25 * 60                                                  # seconds without a word before it counts as stuck
CHATML = '{{ range .Messages }}<|im_start|>{{ .Role }}\n{{ .Content }}<|im_end|>\n{{ end }}<|im_start|>assistant\n'
MISSING = "the training tools aren't installed (run the setup command again and say yes to the helper brain)"
ASK = re.compile(r"^\s*(?:/brain\b|(?:please\s+)?ask\s+(?:the|my|your)\s+helper\s+brain)\s*[:,]?\s*(.*)$", re.I | re.S)


def python():
    """The training tools' own Python, if they're really there (a download can stop halfway)."""
    for p in (os.path.join(TOOLS, "Scripts", "python.exe"), os.path.join(TOOLS, "bin", "python")):
        if os.path.exists(p) and all(glob.glob(os.path.join(TOOLS, "Lib", "site-packages", x)) or glob.glob(os.path.join(TOOLS, "lib", "python3*", "site-packages", x)) for x in ("torch", "peft", "transformers")):
            return p
    return None


def end(p):
    """Stops the training, with everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        p.kill()


def install():
    import helperbrain
    import chat
    import selftrain
    H = helperbrain.HelperBrain
    start = H.__init__

    def __init__(self, data_dir, train):
        self.url = None
        start(self, data_dir, train)

    def ollama(self, path, body, timeout=600, method="POST"):
        base = (self.url or "http://127.0.0.1:11434").rstrip("/")
        req = urllib.request.Request(base + path, json.dumps(body).encode(), {"Content-Type": "application/json"}, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def answer(self, name, q, words=60):
        return json.loads(self.ollama("/api/chat", {"model": name, "stream": False, "options": {"temperature": 0, "num_predict": words, "num_ctx": 1024},
                                                    "messages": [{"role": "system", "content": helperbrain.SYSTEM}, {"role": "user", "content": q}]}))["message"]["content"].strip()

    def now(self):
        if self.busy:
            return "it's already training"
        if not python():
            return MISSING
        n = len(self.training_set(0)["facts"])
        if n < 20:
            return "it needs at least 20 checked facts, and there are %d so far. Turn on self-training to collect more" % n
        threading.Thread(target=self.run_once, args=("you pressed Train it now",), daemon=True).start()
        return None

    def due(self, now=None):
        """Once a day, if there's something new to learn and nobody is using the chat."""
        now = now or datetime.datetime.now()
        last = self.state["versions"][-1] if self.state["versions"] else None
        facts = len(self.training_set(0)["facts"])
        return bool(python() and not self.busy and self.state["last_night"] != now.date().isoformat() and facts >= 20 and facts >= (last["facts"] + 5 if last else 0)
                    and time.time() - (self.last_chat() or 0) > 20 * 60)

    def _nightly(self):
        while True:
            time.sleep(300)
            try:
                if self.due():
                    self.state["last_night"] = datetime.date.today().isoformat()
                    self._save()
                    self.run_once("the daily training")
            except Exception as e:                               # (it tries again tomorrow)
                self.note = "stopped: %s" % str(e)[:200]

    def teach(self, data, out):
        """Runs the trainer, and returns the new model's file and how long it took."""
        facts = os.path.join(out, "facts.json")
        with open(facts, "w", encoding="utf-8") as f:
            json.dump(data, f)
        flags = {"creationflags": 0x40} if os.name == "nt" else {}                  # (only uses the processor when nothing else needs it)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper_train.py")
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV")}
        log = open(os.path.join(out, "log.txt"), "w+", encoding="utf-8", errors="replace")
        p = subprocess.Popen([python(), "-X", "utf8", here, facts, out, TOOLS, str(os.getpid())], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, env=env, **flags)
        self.job, last, heard, stuck = p, {}, [time.time()], []

        def watch():                                             # (a stuck training is stopped, or it would say "training" forever)
            while p.poll() is None:
                if time.time() - heard[0] > QUIET:
                    stuck.append(True)
                    end(p)
                    return
                time.sleep(2)
        threading.Thread(target=watch, daemon=True).start()
        try:
            for line in p.stdout:
                heard[0] = time.time()
                try:
                    last = json.loads(line)
                except ValueError:
                    continue
                step = "%s of %s" % (last["step"], last["steps"]) if last.get("steps") else ""
                left = last["seconds"] / last["step"] * (last["steps"] - last["step"]) if last.get("step") and last.get("steps") else 0
                self.note = {"loading": "getting ready", "training": "training: step %s, about %d min left" % (step, round(left / 60 + 0.5)), "saving": "saving", "done": "trained"}.get(last.get("state"), self.note)
            p.wait(timeout=60)
        finally:
            if p.poll() is None:
                end(p)
            log.seek(0)
            said = log.read()[-300:]
            log.close()
        if stuck:
            raise RuntimeError("the training got stuck, so it was stopped")
        if last.get("state") != "done":
            raise RuntimeError(last.get("error") or "the training stopped early. " + said.strip()[-200:])
        return os.path.join(out, "helper-brain.gguf"), last["seconds"]

    def load(self, name, file):
        """Gives the new model to Ollama."""
        exe = shutil.which("ollama") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe")
        folder = os.path.dirname(file)
        with open(os.path.join(folder, "Modelfile"), "w", encoding="utf-8") as f:
            f.write('FROM ./helper-brain.gguf\nTEMPLATE """%s"""\nPARAMETER stop "<|im_end|>"\nPARAMETER num_ctx 1024\n' % CHATML)
        host = {"OLLAMA_HOST": re.sub(r"^https?://", "", self.url)} if self.url else {}
        r = subprocess.run([exe, "create", name, "-f", "Modelfile"], cwd=folder, capture_output=True, timeout=900, env={**os.environ, **host})
        if r.returncode:
            raise RuntimeError("Ollama couldn't open the new helper brain: " + (r.stderr or r.stdout).decode("utf-8", "ignore").strip()[-200:])

    def forget(self, name):
        try:
            self.ollama("/api/delete", {"model": name}, 60, "DELETE")
        except OSError:
            pass

    def exam(self, name):
        with self.train.lock:
            learned = [f for f in self.train.state["facts"] if f.get("topic") != "you" and not f.get("from_you")]
            held = list(self.train.state["exam_pool"])[-20:]
        sample = random.Random(len(learned)).sample(learned, min(20, len(learned)))
        right = lambda fs: sum(bool(selftrain.is_right(self.answer(name, f["q"]), f["a"])) for f in fs)
        a, b = right(sample), right(held)
        return a / len(sample) if sample else 0.0, b / len(held) if held else None, len(sample), len(held)

    def _run(self, why):
        n = max([v["v"] for v in self.state["versions"]] or [0]) + 1
        data = self.training_set(n)
        if not python():
            raise RuntimeError(MISSING)
        if len(data["facts"]) < 20:
            raise RuntimeError("only %d checked facts so far: it needs at least 20" % len(data["facts"]))
        if shutil.disk_usage(self.dir).free < 6e9:
            raise RuntimeError("less than 6 GB free on the disk")
        name = "%s:v%d" % (MODEL, n)
        self.note = "getting ready"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as out:
            file, seconds = self.teach(data, out)
            self.note = "opening it in Ollama"
            self.load(name, file)
        self.note = "the exam"
        try:
            remember, held, n_learned, n_held = self.exam(name)
        except Exception:
            self.forget(name)
            raise
        last = next((v for v in reversed(self.state["versions"]) if v.get("kept")), None)
        worse = last is not None and held is not None and last.get("held") is not None and held < last["held"] - 0.05
        kept = remember >= 0.6 and not worse
        self.state["versions"].append({"v": n, "time": time.time(), "why": why, "facts": len(data["facts"]), "real": len(data["real"]), "remember": round(remember, 3), "held": None if held is None else round(held, 3), "kept": kept, "train_seconds": seconds})
        if kept:
            old, self.state["active"] = self.state["active"], name
            if old and old != name:
                self.forget(old)                                 # (only the newest kept one: each is about 530 MB)
        else:
            self.forget(name)                                    # (automatic undo: the last kept one stays)
        self.state.pop("last_error", None)
        self._save()
        res = "kept" if kept else "undone: it remembered only %d%%" % round(remember * 100) if remember < 0.6 else "undone: on questions it never practiced, it fell from %d%% to %d%%" % (round(last["held"] * 100), round(held * 100))
        self.note = "v%d %s" % (n, res)
        self.train.log("Helper brain v%d (%d facts and %d real sentences, %d min): remembered %d%% of %d learned facts%s, %s." % (
            n, len(data["facts"]), len(data["real"]), round(seconds / 60), round(remember * 100), n_learned, "" if held is None else ", %d%% on %d questions it never practiced" % (round(held * 100), n_held), res))

    H.last_chat = lambda self: None
    H.job = None
    H._listen = lambda self: None                                # (no second computer to listen for, so no open port)
    H.pc_url = lambda self: "this computer" if python() else None
    for f in (__init__, ollama, answer, now, due, _nightly, teach, load, forget, exam, _run):
        setattr(H, f.__name__, f)

    first = chat.Chat._mcp_job

    def _mcp_job(self, chat_, msg):
        """"Ask the helper brain: ..." shows what it learned."""
        m = ASK.match(msg["you"])
        if not m:
            return first(self, chat_, msg)
        brain, q = getattr(self, "helper", None), m[1].strip()
        if not brain or not brain.state.get("active"):
            say = "There's no helper brain yet. Turn on self-training to collect checked facts, then press **Train the helper brain now** on the Self-training page."
        elif not q:
            say = "Ask it something, like: **ask the helper brain: what is the capital of Kenya?**"
        else:
            self._set("thinking")
            try:
                say = "%s\n\n*From the helper brain (v%s), a very small model trained on this computer. It's often wrong about things it wasn't taught.*" % (brain.answer(brain.state["active"], q[:400]), brain.state["active"].rsplit("v", 1)[-1])
            except OSError as e:
                say = "The helper brain didn't answer: %s" % str(e)[:150]
        return self._mcp_say(chat_, msg, msg["you"], say)
    chat.Chat._mcp_job = _mcp_job
    from server import Lab
    make = Lab.__init__

    def lab(self, *a, **kw):
        make(self, *a, **kw)
        self.brain.url = self.bot.cfg.get("ollama_url")
        self.brain.last_chat = lambda: getattr(self.chat, "last_active", 0)
        self.chat.helper = self.brain
    Lab.__init__ = lab
