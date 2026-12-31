"""Akshaj Chatbot for a PC: runs the whole Pi Self-Learning AI (pc/brain, unchanged) with a modern look.

    python app.py             start it and open the page
    python app.py --no-open   start it without opening the page
"""
import os
import re
import socket
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BRAIN = os.path.join(HERE, "brain")
WINDOWS = os.name == "nt"
if __name__ == "__main__" and not sys.flags.utf8_mode:          # the Pi's files use emojis, and Windows would read them wrongly
    import subprocess
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", os.path.abspath(__file__)] + sys.argv[1:]))

os.environ["PYTHONUTF8"] = "1"
os.environ.setdefault("SELF_PORT", "8777")
os.environ.setdefault("SD_DIR", os.path.join(os.path.dirname(HERE), "sd"))
os.environ.setdefault("VOICE_DIR", os.path.join(os.path.dirname(HERE), "voice"))
sys.path.insert(0, HERE)
sys.path.insert(0, BRAIN)
import words                                                    # noqa: E402  (before any of the Pi's code)
from words import NAME, rename                                  # noqa: E402
words.install(BRAIN)

if WINDOWS:                                                     # stand-ins for the parts of Linux that the Pi's code uses
    import subprocess
    import types
    import signal
    import on_windows
    import winjob
    on_windows.fix_dates()
    for name in ("resource", "fcntl"):
        sys.modules.setdefault(name, types.ModuleType(name))
    os.nice = lambda n: 0
    os.setsid = lambda: None
    os.getloadavg = lambda: (0.0, 0.0, 0.0)
    signal.SIGSTOP, signal.SIGCONT = 19, 18                     # pausing a program: Windows has no such signals
    RealPopen = subprocess.Popen

    class Popen(RealPopen):
        """subprocess.Popen without Linux's preexec_fn. The sandbox's programs get Windows limits instead."""
        def __init__(self, *args, preexec_fn=None, **kw):
            if args and isinstance(args[0], list) and args[0][:1] == ["python3"]:
                args = ([sys.executable] + args[0][1:],) + args[1:]
            elif args and isinstance(args[0], list) and args[0] and os.path.exists(PATHS.get(args[0][0], "")):
                args = ([PATHS[args[0][0]]] + args[0][1:],) + args[1:]
            self._job = None
            boxed = getattr(preexec_fn, "__module__", "") == "sandbox"
            if kw.get("env") is not None:                       # Python can't start on Windows without this one
                kw["env"] = {**kw["env"], "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows")}
            flags = kw.get("creationflags", 0) | subprocess.CREATE_NO_WINDOW
            kw["creationflags"] = flags | (winjob.CREATE_SUSPENDED if boxed else 0)
            super().__init__(*args, **kw)
            if boxed:
                import sandbox
                # a virtual environment's python.exe starts the real one, so two programs are allowed there
                self._job = winjob.limit(self, sandbox.MEMORY, sandbox.TIME_CPU, 1 if sys.prefix == sys.base_prefix else 2)

        def __exit__(self, *a):
            try:
                return super().__exit__(*a)
            finally:
                if self._job:
                    winjob.close(self._job)
                    self._job = None

        def send_signal(self, sig):
            if sig in (19, 18):
                return winjob.pause(self, sig == 19) if self.poll() is None else None
            return super().send_signal(sig)

        def kill(self):
            if self._job:                                       # also ends the real python.exe
                winjob.close(self._job)
                self._job = None
            super().kill()
    subprocess.Popen = Popen

    import functools
    import tempfile                                             # lets another program open a temporary file while it's still in use
    tempfile.NamedTemporaryFile = functools.partial(tempfile.NamedTemporaryFile, delete_on_close=False)

# Programs that the setup puts in the app's own folder. The Pi's code calls them by their short names.
PROGRAMS = os.path.join(os.path.dirname(HERE), "programs")
PATHS = {"openscad": os.path.join(PROGRAMS, "openscad", "openscad.com"), "prusa-slicer": os.path.join(PROGRAMS, "slicer", "prusa-slicer-console.exe")}
if WINDOWS:
    import shutil
    which = shutil.which
    shutil.which = lambda name, *a, **kw: which(name, *a, **kw) or (PATHS[name] if os.path.exists(PATHS.get(name, "")) else None)

def find_arduino():
    """The setup installs Arduino's compiler with arduino-cli. The Pi's code looks for the same files in Linux's folders."""
    import glob
    import arduino
    home = os.path.join(PROGRAMS, "arduino")
    newest = lambda *p: max(glob.glob(os.path.join(home, "data", "packages", "arduino", *p)), default=None)
    tools, core = newest("tools", "avr-gcc", "*", "bin"), newest("hardware", "avr", "*")
    if tools and core:
        os.environ["PATH"] = tools + os.pathsep + os.environ.get("PATH", "")
        arduino.HW = core
    if WINDOWS:                                                 # (it splits a list at ":", which cuts "C:\\..." in half)
        arduino.LIBDIRS = [os.path.join(home, "user", "libraries"), os.path.join(os.path.expanduser("~"), "Documents", "Arduino", "libraries"), os.path.join(os.path.expanduser("~"), "OneDrive", "Documents", "Arduino", "libraries")]
        arduino.upload_help = lambda board, filename: ("The **.hex** file below is the compiled program. The easiest way to put your sketch on the board is the Arduino IDE: paste the sketch, pick your board "
                                                       "and its COM port, and press Upload. (Checked by avr-gcc, the same compiler the Arduino IDE uses.)")


# (a folder chip broke the whole chat page: it changed a const. And an error was shown, then wiped by the next refresh)
PAGE = [("(Voices come from this device, or from this computer if its own voice is set up.)", "(The American and British voices are made on this computer. Voices from your browser may use the internet.)"),
        ("    if (voiceInfo.tts && (!lang || lang === 'en')) {\n", "    if (window.skinVoice && skinVoice.can(lang)) { const a = talk.audio = skinVoice.reader(text.slice(0, 700) + (text.length > 700 ? ' … The rest is on the screen.' : ''), lang); a.onended = done; a.onerror = e => { toast(e.message); done(); }; a.play(); return; }\n    if (false) {\n"),
        ("['docx|Word', 'pdf|PDF', 'md|Markdown']", "['docx|Word', 'pdf|PDF', 'md|Markdown', ...(voiceInfo.tts ? ['mp3|Sound'] : [])]"),
        ("const r = await post('/api/chat/makefile', {chat: chatId, time: +t, index: +i, kind});", "const r = kind === 'mp3' ? await skinVoice.save(+t, +i, pk) : await post('/api/chat/makefile', {chat: chatId, time: +t, index: +i, kind});"),
        ("function talkState(kind, text, hint) {\n", "function talkState(kind, text, hint) {\n  if (!$('talkorb')) return;\n"), ("function talkLog(html) { const l = $('talklog');", "function talkLog(html) { const l = $('talklog'); if (!l) return;"),
        ("talk.floor = Math.max(0.004, sum / 12);", "talk.floor = Math.min(0.02, Math.max(0.004, sum / 12));"),      # (talking right away was taken for a loud room, and then it never heard you)
        ("if (!spoke) { if (!done) start(); return; }", "if (!spoke) { if (!done && talk.stream) start(); return; }"),
        ('<a class="act" href="/api/image?id=${g.id}&download=1">⬇️</a>', '<a class="act" href="/api/image?id=${g.id}&download=1" title="Save as PNG">⬇️ PNG</a><a class="act" href="/api/image?id=${g.id}&as=jpg" title="Save as JPG (smaller)">JPG</a>'), ('<option value="tall">Tall (phone, Shorts)</option><option value="wide">Wide (thumbnail)</option>', '<option value="tall">Tall (Shorts, phone)</option><option value="wide">Wide (YouTube thumbnail)</option>'),
        ("(on a Pi this can take a few minutes)", "(this can take a minute or more)"), ("🐢 The Pi is small but determined…", "🐢 Small steps, but determined…"),
        ("if (a.checked_by || a.tool) rows.push(['Worked out by', CHECKED_BY[a.checked_by] || esc(a.checked_by || a.tool)]);", "if (a.checked_by || a.tool || a.engine || a.checked === 'exact') rows.push(['Worked out by', CHECKED_BY[a.checked_by || (a.engine ? 'math engine' : a.checked === 'exact' ? 'python' : '')] || esc(a.checked_by || a.tool)]);"),
        ("return text.replace(/```[\\s\\S]*?```/g, ' (code) ')", "return text.replace(/```[\\s\\S]*?```/g, ' (code) ').replace(/(\\d|\\))\\s*\\*\\s*(?=[\\d(])/g, '$1 × ')"),
        ("opinion: ['💭', 'Opinion or reasons',", "attached: ['📎', 'From your file', 'It read your file, but nothing checked every sentence'], opinion: ['💭', 'Opinion or reasons',"), ("const label = {checked: '✅ Checked',", "const label = {attached: '📎 From your file (not every sentence was checked)', checked: '✅ Checked',"),
        ('const c = chat;\n', 'let c = chat;\n'), ('const list = c.chats.filter(x => (!q ||', 'const list = c.chats.filter(x => (!folderNow || x.folder === folderNow) && (!q ||'), ("catch (e) { $('chatin').value = text; $('chatstage').textContent = '⚠️ ' + e.message; }", "catch (e) { $('chatin').value = text; toast('⚠️ ' + e.message, 'OK', () => {}); }"), ("try { await post('/api/chat/regenerate', {chat: chatId, model}); } catch (e) { $('chatstage').textContent = '⚠️ ' + e.message; }", "try { await post('/api/chat/regenerate', {chat: chatId, model}); } catch (e) { toast('⚠️ ' + e.message, 'OK', () => {}); }"),
        ("🔌 Pins this sketch uses", "Pins this sketch uses"), ("✅ No pin problems found", "No pin problems found"), ('`<div class="w">⚠️ ${esc(w)}</div>`', '`<div class="w">${esc(w)}</div>`'), ("title: '🔌 Pins: '", "title: 'Pins: '"), ("${t.length}/600 characters", "${t.length} characters"), ("textContent.slice(0, 600)", "textContent.slice(0, 4000)"), ("shared.slice(0, 600)", "shared.slice(0, 4000)"), ("doesn't change on a Pi. What grows is a memory of checked facts. With the PC helper on, those facts also train a small <b>helper brain</b> on your PC every night (below): that one's weights really do change.", "doesn't change. What grows is a memory of checked facts. Those facts can also train a small <b>helper brain</b> once a day (below): that one's weights really do change. To see what it learned, type <b>ask the helper brain:</b> and a question in a chat."),
        ("Helper brain (trained on your PC every night at 1 am): ", "Helper brain (trained once a day, while the chat is quiet): "), ("the PC helper isn\\'t on right now.", "the training tools aren\\'t installed. Run the setup command again and say yes to the helper brain."), ("It tries again tonight at 1 am, or press the button.", "It tries again tomorrow, or press the button."),
        ("Sent to your PC: it trains for a few minutes, downloads to the Pi (slow Wi-Fi can take 20+ minutes), then takes an exam here.", "Training has started. It can take 10 to 40 minutes, then it takes an exam. You can keep chatting, and closing the app stops it."),
        ("🔌 Connectors</h2>", "🔌 My own projects</h2>"), ("Your Pi time", "Your AI time"), ("Pi health", "Computer health"), ("(about a minute on a Pi)", "(about a minute)"), ("They stay on this Pi", "They stay on this computer"), ("on this Pi", "on this computer"),
        ("Copy its learning to another Pi", "Copy its learning to another computer"), ("It's slow on a Pi: each", "Each"), ("Each round takes a few minutes on a Pi", "Each round takes a few minutes"), (" To try the bigger model, run <code>bash setup-llamacpp.sh 1.5b</code> on the Pi: when", " When"),
        (" Like Claude Projects.", ""), ("(slow on a Pi: minutes per picture)", "(about a minute per picture)"), ("On this computer, run: bash setup-images.sh", "Run the setup command again and say yes to pictures."), ("runs on a Raspberry Pi 5 · a student project by Akshaj", "runs on this computer · a student project by Akshaj"),
        ("runs on a Raspberry Pi 5, built by Akshaj", "runs on your own computer, built by Akshaj"), ("all on a Raspberry Pi.", "all on your own computer."),
        ("It runs on a Raspberry Pi. Short", "It runs on your own computer. Short"), ("How your Raspberry Pi is doing", "How this computer is doing"), ("a minute or two on a Raspberry Pi", "a few minutes"),
        ("doesn't change on a Pi.", "doesn't change here."), ("It runs on a Raspberry Pi at home.", "It runs on your own computer."), ("a Raspberry Pi at home", "your own computer"),
        ("on your Pi", "on your computer"), ("on the Pi", "on this computer"), ("the Pi\\'s", "this computer\\'s"), ("the Pi's", "this computer's"),
        ("The Pi's", "This computer's"), ("the Pi", "this computer"), ("The Pi", "This computer")]


# Without email sending set up, the Pi writes sign-in codes in its log. On a PC, the page shows them (skin.js gets the code).
CODE = """`Your sign-in code is <b class="skin-code">${window.skinCode || ""}</b>. This computer can't send emails yet, so it's shown here.`"""
CODES = [
    ("""`🧪 Test mode: the code for <b>${esc(a.sentTo)}</b> is in the Pi's log. On the Pi, run: <code>journalctl -u selflearning -n 5</code>`""", CODE),
    ("""say_('setemailmsg', "🧪 Test mode: the code is in the Pi's log.", true)""",
     """say_('setemailmsg', `Your code is ${window.skinCode || ""}. This computer can't send emails yet, so it's shown here.`, true)"""),
    (r"""'🧪 Test mode: the code is in the Pi\'s log.'""", CODE),
    ('''"🧪 Test mode: the code is in the Pi's log."''', CODE),
    (r"""🧪 Test mode: this Pi isn\'t set up to send emails yet, so the code goes in the Pi\'s log. See docs/08-accounts.md to set up email.""",
     r"""This computer can\'t send emails yet, so your code will be shown on the next screen."""),
]


def page(html):
    """The Pi's page with the new name, words and look."""
    for a, b in CODES:
        html = html.replace(a, b)
    html = rename(html)
    for a, b in PAGE:
        html = html.replace(a, b)
    html = html.replace("Pi <span>AI</span>", "Akshaj <span>Chatbot</span>")
    html = html.replace("</head>", '<link rel="stylesheet" href="/skin/skin.css"></head>', 1)
    i = html.rindex("</body>")
    return html[:i] + '<script src="/skin/skin.js"></script><script src="/skin/voice.js"></script><script src="/skin/versions.js"></script>' + html[i:]


STAY = "30m"                                                     # Ollama forgets the AI after 5 quiet minutes, and then the next answer has to load several GB first


def connect_ollama():
    """The Pi talks to llama.cpp. On a PC it's Ollama, which needs its own way to turn thinking on and off, to show the
    thinking separately, and to stop halfway (so the chat never waits for training)."""
    import json
    import time
    import urllib.request
    import chatbot
    import identity
    LLM = next(c for c in vars(chatbot).values() if isinstance(c, type) and hasattr(c, "chat_stream") and hasattr(c, "ask"))
    def for_ollama(messages):
        """The Pi sends pictures the llama.cpp way. Ollama wants them beside the text."""
        out = []
        for m in messages:
            if isinstance(m.get("content"), list):
                parts = m["content"]
                pics = [p["image_url"]["url"].split(",", 1)[1] for p in parts if p.get("type") == "image_url" and "," in p["image_url"]["url"]]
                m = {**m, "content": "\n".join(p["text"] for p in parts if p.get("type") == "text"), **({"images": pics} if pics else {})}
            out.append(m)
        return out

    import chat
    Chat, looked = chat.Chat, {}
    see = Chat.can_see

    def can_see(self):
        if getattr(self.bot.llm, "backend", "ollama") != "ollama":
            return see(self)
        name = self.bot.cfg["model"]
        if time.time() - looked.get(name, (0, False))[0] > 60:
            try:
                req = urllib.request.Request(self.bot.cfg["ollama_url"].rstrip("/") + "/api/show", json.dumps({"model": name}).encode(), {"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=5) as r:
                    looked[name] = (time.time(), "vision" in (json.load(r).get("capabilities") or []))
            except (OSError, ValueError):
                looked[name] = (time.time(), False)
        return looked[name][1]
    Chat.can_see = can_see
    post, stream, ask = LLM._post, LLM.chat_stream, LLM.ask

    def _post(self, url, body, *a, **kw):
        if url.startswith(self.cfg.get("ollama_url", "-").rstrip("/") + "/api/") and "model" in body:
            body = {**body, "think": False, "keep_alive": STAY, **({"messages": for_ollama(body["messages"])} if "messages" in body else {})}
            r = post(self, url, body, *a, **kw)
            if isinstance((r.get("message") or {}).get("content"), str) and "format" not in body:
                r["message"]["content"] = identity.correct(r["message"]["content"])
            return r
        return post(self, url, body, *a, **kw)

    def chat_stream(self, messages, on_text, stop=None, max_tokens=220, temperature=0.4, think=False, on_think=None):
        if getattr(self, "backend", "ollama") != "ollama":
            return stream(self, messages, on_text, stop, max_tokens, temperature, think, on_think)
        body = {"model": self.cfg["model"], "messages": for_ollama(messages), "stream": True, "think": bool(think), "keep_alive": STAY,
                "options": {"temperature": temperature, "num_predict": max_tokens}}
        req = urllib.request.Request(self.cfg["ollama_url"].rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        guard = identity.Guard(on_text)
        with urllib.request.urlopen(req, timeout=600) as r:
            for raw in r:
                if stop and stop():
                    return True                                 # leaving here hangs up on the model
                j = json.loads(raw)
                if j.get("error"):
                    raise RuntimeError(j["error"])
                m = j.get("message") or {}
                if m.get("thinking") and on_think:
                    on_think(m["thinking"])
                if m.get("content"):
                    guard.add(m["content"])
                if j.get("done") and j.get("eval_duration") and j.get("eval_count", 0) > 3:
                    self.speed = round(j["eval_count"] / (j["eval_duration"] / 1e9), 1)
                    self._note_speed()
        guard.end()
        return False

    def ask_(self, prompt, max_tokens=160, temperature=0.7, stop=None):
        if getattr(self, "backend", "ollama") != "ollama" or not stop:
            return ask(self, prompt, max_tokens, temperature, stop)
        pieces = []
        if stop() or self.chat_stream([{"role": "user", "content": prompt}], pieces.append, stop, max_tokens, temperature):
            raise chatbot.Interrupted()
        return "".join(pieces)
    LLM._post, LLM.chat_stream, LLM.ask = _post, chat_stream, ask_


def quick_localhost():
    """Windows looks for "localhost" at ::1 first, and waits 2 seconds before it tries 127.0.0.1, where Ollama is. That
    happened several times for every message."""
    look_up = socket.getaddrinfo
    if getattr(look_up, "quick", False):
        return

    def getaddrinfo(host, *a, **kw):
        return look_up("127.0.0.1" if host in ("localhost", b"localhost") else host, *a, **kw)
    getaddrinfo.quick = True
    socket.getaddrinfo = getaddrinfo


def find_ffmpeg():
    """The Pi's code runs "ffmpeg" for sound and video. The setup adds one, but under a longer name."""
    import shutil
    if shutil.which("ffmpeg"):
        return
    try:
        import imageio_ffmpeg
        found = imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return
    folder = os.path.join(os.path.dirname(HERE), "bin")
    exe = os.path.join(folder, "ffmpeg.exe" if WINDOWS else "ffmpeg")
    if not os.path.exists(exe):
        os.makedirs(folder, exist_ok=True)
        shutil.copy2(found, exe)
    os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")


def find_picture_engine():
    import images
    maker = next(c for c in vars(images).values() if isinstance(c, type) and hasattr(c, "engine") and hasattr(c, "draw"))
    engine = maker.engine

    def find(self):
        exe = os.path.join(images.SD_DIR, "bin", "sd-cli.exe")
        return exe if os.path.exists(exe) else engine(self)
    maker.engine = find


def install_once():
    """Adds the PC's parts to the Pi's server. Nothing in brain/ is changed."""
    import json
    import autoconnect
    import converting
    import kicad
    import seeing
    import coding
    import everyday
    import keep
    import writing
    import workshop
    import private
    import helper_brain
    import good_questions
    import connect
    import desk
    import games
    import music
    import network
    import parts
    import video
    import identity
    import more_skills
    import server
    connect_ollama()
    autoconnect.install(server.PORT)
    converting.install()
    kicad.install()
    seeing.install()
    everyday.install()
    import reminders
    reminders.install()
    keep.install()
    import backups
    backups.install()
    import recap
    recap.install()
    import bundle
    bundle.install()
    import firstaid
    firstaid.install()
    coding.install()
    writing.install()
    workshop.install()
    private.install()
    helper_brain.install()
    good_questions.install()
    import harmless
    harmless.install()
    import honest
    honest.install()
    import makers
    makers.install()
    identity.install()
    more_skills.install()
    import makefiles                                            # new files say who really made them
    for name in ("docx", "pdf", "xlsx", "pptx"):
        f = getattr(makefiles, name)
        f.__code__ = f.__code__.replace(co_consts=tuple(rename(c) if isinstance(c, str) else c for c in f.__code__.co_consts))
    find_picture_engine()
    quick_localhost()
    find_ffmpeg()
    find_arduino()
    if WINDOWS:
        on_windows.fix_the_rest(server)
    H = server.Handler
    get, send = H.do_GET, H._send
    types_ = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml"}
    last = {}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(BRAIN, "index.html"), encoding="utf-8") as f:
                return send(self, 200, page(f.read()).encode("utf-8"), "text/html; charset=utf-8")
        if path in ("/manifest.json", "/sw.js"):                  # installing it as an app: with this app's name and words
            with open(os.path.join(BRAIN, path[1:]), encoding="utf-8") as f:
                text = f.read()
            if path == "/sw.js":
                for a, b in (("pi-ai-page-v2", "akshaj-chatbot-page-4"), ("['/', '/icon-192.png']", "['/', '/icon-192.png', '/skin/skin.css', '/skin/skin.js', '/skin/voice.js', '/skin/versions.js', '/skin/icon.svg']"),
                             # the looks are saved too, and only the chat page is saved as the chat page (not Games, if you opened that last)
                             ("  if (e.request.mode === 'navigate') {", "  if (/^\\/skin\\/(skin\\.(css|js)|icon\\.svg)$/.test(url.pathname)) { e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); if (r.ok) caches.open(PAGE).then(c => c.put(url.pathname, copy)); return r; }).catch(() => caches.match(url.pathname))); return; }\n  if (e.request.mode === 'navigate' && url.pathname === '/') {"), ("<h1>The Pi can\\'t be reached</h1><p>Check that it\\'s on and on the same Wi-Fi.</p>", "<h1>Akshaj Chatbot isn\\'t running</h1><p>Open it with its shortcut on the desktop, then reload this page.</p>")):
                    text = text.replace(a, b)
                return send(self, 200, text.encode("utf-8"), "text/javascript; charset=utf-8")
            m = {**json.loads(text), "name": "Akshaj Chatbot", "short_name": "Akshaj Chatbot", "description": "Your own AI, on your own computer", "background_color": "#0b1017", "theme_color": "#0b1017"}
            return send(self, 200, json.dumps(m).encode("utf-8"), "application/manifest+json")
        if path in ("/icon-192.png", "/icon-512.png"):
            with open(os.path.join(HERE, "skin", path[1:]), "rb") as f:
                return send(self, 200, f.read(), "image/png")
        if path in ("/skin/skin.css", "/skin/skin.js", "/skin/voice.js", "/skin/versions.js", "/skin/connect.js", "/skin/icon.svg"):
            with open(os.path.join(HERE, *path[1:].split("/")), "rb") as f:
                return send(self, 200, f.read(), types_[os.path.splitext(path)[1]])
        if path == "/pc/code":                                  # without email sending set up, the sign-in code is shown on the page
            return send(self, 200, {"code": last.pop("code", None)})
        return get(self)
    H.do_GET = do_GET

    def _send(self, code, body, *a, **kw):
        # The page takes a 401 as "you're signed out". Here it only means "just for the owner", so guests stay signed in.
        if code == 401 and self.path.split("?")[0] == "/api/picpractice":
            code = 403
        path = self.path.split("?")[0]
        if path == "/status" and isinstance(body, bytes):         # a colored dot in place of the emoji
            body = re.sub("[\U0001f7e1\U0001f7e2\U0001f535]", lambda m: '<span style="display:inline-block;width:14px;height:14px;border-radius:50%%;background:%s"></span>' % {"\U0001f7e2": "#16a34a", "\U0001f7e1": "#d97706", "\U0001f535": "#2563eb"}[m[0]], body.decode("utf-8")).encode("utf-8")
        if isinstance(body, dict) and code >= 400 and isinstance(body.get("error"), str):
            body = {**body, "error": rename(body["error"])}
        elif isinstance(body, dict) and path in ("/api/images", "/api/about", "/api/health", "/api/update", "/api/skills", "/api/train", "/api/models", "/api/kiwix"):
            body = json.loads(rename(json.dumps(body, ensure_ascii=False)))      # the app's own words, never your chats
        return send(self, code, body, *a, **kw)
    H._send = _send

    import accounts
    sender = next((c for c in vars(accounts).values() if isinstance(c, type) and hasattr(c, "email_ready")), None)
    if sender:
        email = sender.email

        def show(self, to, code, why):
            if not self.email_ready():
                last["code"] = code
            return email(self, to, code, why)
        sender.email = show

    connect.install(server, send, HERE)
    video.install(server, send, HERE)
    games.install(server, send, HERE)
    desk.install(server, send, HERE)
    parts.install(server, send, HERE)
    network.install(server, send, HERE)
    music.install(server, send, HERE)
    import finishing
    finishing.install(server, send)
    import voices
    voices.install(server, send)
    import versions
    versions.install(server, send)
    checked_get, checked_post = H.do_GET, H.do_POST

    def ours(work):
        def run(self):                                          # another website can't pretend to be this address
            if self.headers.get("Host", "").rsplit(":", 1)[0] not in ("localhost", "127.0.0.1"):
                return send(self, 403, {"error": "Open it at http://localhost:%d/" % server.PORT})
            return work(self)
        return run
    H.do_GET, H.do_POST = ours(checked_get), ours(checked_post)

    # Only this computer can open it. The Pi's server listens to the whole home network, which a PC doesn't need.
    base = server.ThreadingHTTPServer

    class Six(base):
        address_family = socket.AF_INET6

    def listen(where, handler):
        main_one = base(("127.0.0.1", where[1]), handler)
        try:                                                    # browsers try "localhost" as ::1 first, and Windows makes them wait if nobody answers
            import threading
            threading.Thread(target=Six(("::1", where[1]), handler).serve_forever, daemon=True).start()
        except OSError:
            pass                                                # (this computer has no IPv6)
        return main_one
    server.ThreadingHTTPServer = listen
    return server


def install():
    """Puts everything together. Asking again changes nothing."""
    if not hasattr(install, "server"):
        install.server = install_once()
    return install.server


def main():
    server = install()
    url = "http://localhost:%d/" % server.PORT
    import urllib.request
    try:
        urllib.request.urlopen(url + "api/status", timeout=2)
        running = True
    except OSError:
        running = False
    if "--no-open" not in sys.argv:
        import threading
        import webbrowser
        threading.Timer(0 if running else 3, webbrowser.open, [url]).start()
    if running:
        print(NAME, "is already running at", url)
        import time
        time.sleep(1)
        return
    print(NAME, "is running at", url, "\nClose this window to stop it.", flush=True)
    server.main()


if __name__ == "__main__":
    main()
