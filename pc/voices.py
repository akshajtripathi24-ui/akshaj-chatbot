"""Better reading voices, and saving an answer as a sound file (Pi features 224 and 549).

The Pi's voice program starts from nothing for every sentence. Here it stays open while it's being used (voice_worker_pc.py),
so the next sentence is ready before the last one ends. Everything happens on this computer."""
import atexit
import importlib.util
import io
import json
import os
import re
import secrets
import subprocess
import tempfile
import threading
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = [("af_heart", "Heart", "American"), ("af_bella", "Bella", "American"), ("af_sarah", "Sarah", "American"), ("af_aoede", "Aoede", "American"),
          ("am_michael", "Michael", "American"), ("am_fenrir", "Fenrir", "American"), ("am_puck", "Puck", "American"),
          ("bf_emma", "Emma", "British"), ("bf_isabella", "Isabella", "British"), ("bm_george", "George", "British"), ("bm_fable", "Fable", "British")]
OTHER = {"es": "ef_dora", "fr": "ff_siwis", "hi": "hf_alpha", "it": "if_sara", "pt": "pf_dora"}      # (for practicing a language)
LESSAC = ("lessac", "Lessac (the first one, and the quickest)", "American")
QUIET = 600                                                      # seconds until the voice program closes by itself


class Stopped(RuntimeError):
    """The voice program ended before it answered."""


class Speaker:
    def __init__(self, folder, python, quiet=QUIET):
        self.folder, self.python, self.quiet = folder, python, quiet
        self.lock, self.program, self.closing = threading.Lock(), None, None
        atexit.register(self.close)

    def has(self, *files):
        return all(os.path.exists(os.path.join(self.folder, f)) for f in files)

    def voices(self):
        can = lambda m: importlib.util.find_spec(m) is not None
        return ((VOICES if self.has("kokoro-v1.0.fp16.onnx", "voices-v1.0.bin") and can("kokoro_onnx") else [])
                + ([LESSAC] if self.has("en_US-lessac-medium.onnx") and can("piper") else []))

    def pick(self, voice, lang="en"):
        """The voice you asked for if it's here, or the best one that is."""
        have = [v[0] for v in self.voices()]
        if lang != "en":
            return OTHER[lang] if lang in OTHER and "af_heart" in have else None
        return voice if voice in have else have[0] if have else None

    def close(self):
        p, self.program = self.program, None
        if p and p.poll() is None:
            p.kill()
            p.wait()
        for pipe in (p.stdin, p.stdout) if p else ():
            try:
                pipe.close()
            except OSError:                                      # (what was still waiting to be sent has nowhere to go)
                pass

    def rest(self):
        with self.lock:
            if self.program and time.time() - self.used >= self.quiet - 0.05:
                self.close()

    def say(self, text, voice, speed=1.0, timeout=120):
        """Words -> a WAV file's bytes. If the voice program stopped, a new one gets the same words, one time."""
        with self.lock:
            start = time.time()
            try:
                return self.once(text, voice, speed, timeout)
            except Stopped:
                self.close()                                     # (Windows can take a moment to notice that a program ended)
                if time.time() - start > timeout - 1:
                    raise
                return self.once(text, voice, speed, timeout)

    def once(self, text, voice, speed, timeout):
        if self.program is None or self.program.poll() is not None:
            self.close()
            self.program = subprocess.Popen([self.python, "-X", "utf8", os.path.join(HERE, "voice_worker_pc.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                            env=dict(os.environ, VOICE_DIR=self.folder), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        fd, path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        late = threading.Timer(timeout, self.program.kill)   # (a voice program that hangs is closed, and the next sentence starts a new one)
        late.start()
        try:
            self.program.stdin.write(json.dumps({"text": text, "voice": voice, "speed": speed, "to": path}).encode() + b"\n")
            self.program.stdin.flush()
            line = self.program.stdout.readline()
            if not line:
                raise Stopped("the voice program stopped")
            said = json.loads(line)
            if not said["ok"]:
                raise RuntimeError(said["error"])
            with open(path, "rb") as f:
                return f.read()
        except (OSError, ValueError) as e:
            self.close()
            raise Stopped("the voice program stopped") from e
        finally:
            late.cancel()
            os.remove(path)
            self.used = time.time()
            if self.closing:
                self.closing.cancel()
            self.closing = threading.Timer(self.quiet, self.rest)
            self.closing.daemon = True
            self.closing.start()


def mp3(parts):
    """WAV files, one after the other, as one MP3."""
    import av
    import numpy as np
    out, rate = io.BytesIO(), wave.open(io.BytesIO(parts[0])).getframerate()
    with av.open(out, "w", format="mp3") as f:
        s = f.add_stream("libmp3lame", rate=rate, layout="mono")
        s.bit_rate = 96000
        for p in parts:
            with wave.open(io.BytesIO(p)) as w:
                frame = av.AudioFrame.from_ndarray(np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(1, -1), format="s16", layout="mono")
            frame.rate = rate
            for packet in s.encode(frame):
                f.mux(packet)
        for packet in s.encode(None):
            f.mux(packet)
    return out.getvalue()


def install(server, send):
    H, L = server.Handler, server.Lab
    post, get, ready, jobs = H.do_POST, H.do_GET, L.voice_ready, {}

    def speaker(lab):
        if not hasattr(L, "_speaker"):
            L._speaker = Speaker(L.VOICE_DIR, L.VOICE_PY)
        return L._speaker

    def voice_ready(self):
        s, out = speaker(self), dict(ready(self))
        have = s.voices()
        return dict(out, tts=bool(have), voices=[{"id": i, "name": n, "group": g} for i, n, g in have], langs=["en"] + (list(OTHER) if ("af_heart" in [v[0] for v in have]) else []) if have else [])
    L.voice_ready, L.speaker = voice_ready, property(speaker)

    def work(lab, job, owner, parts, voice, speed, name):
        try:
            made = []
            for p in parts:
                if job.get("stop"):
                    return
                made.append(lab.speaker.say(p, voice, speed))
                job["done"] += 1
            info = lab.files.add(owner, name, mp3(made), made=True)
            job.update(id=info["id"], name=info["name"])
        except Exception as e:                                   # (the page is waiting to hear how it went)
            job["error"] = "That couldn't be saved as a sound: %s" % str(e)[:150]
        finally:
            job["at"] = time.time()

    def do_GET(self):
        if not self.path.startswith("/pc/sound?"):
            return get(self)
        s, job = self._who(), jobs.get(self.path.split("job=")[-1])
        if not s or not job or job["owner"] != s["aid"]:
            return send(self, 404, {"error": "That sound isn't being made."})
        return send(self, 200, {k: v for k, v in job.items() if k in ("done", "of", "id", "name", "error")})

    def do_POST(self):
        path = self.path.split("?")[0]
        if path not in ("/api/voice/tts", "/pc/sound"):
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or "json" not in (self.headers.get("Content-Type") or "") or n > 400000:
            self.close_connection = True
            return send(self, 403, {"error": "That can't be read."})
        raw, s = self.rfile.read(n), self._who()
        if not s:
            return send(self, 401, {"error": "Sign in first."})
        try:
            b = json.loads(raw or b"{}")
            speed, lang = min(1.6, max(0.6, float(b.get("speed") or 1))), str(b.get("lang") or "en")
            parts = [" ".join(str(p).split())[:1000] for p in (b["parts"] if path == "/pc/sound" else [b.get("text") or ""])]
        except (ValueError, TypeError, AttributeError, KeyError):
            return send(self, 400, {"error": "That can't be read."})
        parts, voice = [p for p in parts if re.search(r"\w", p)], self.lab.speaker.pick(b.get("voice"), lang)
        if not voice:
            return send(self, 503, {"error": "The voices aren't installed yet. Run the setup command again and say yes to voice."})
        if not parts:
            return send(self, 400, {"error": "Nothing to read."})
        if path == "/pc/sound":
            if sum(map(len, parts)) > 60000:
                return send(self, 400, {"error": "That's more than an hour of reading. Pick a shorter answer."})
            for k in [k for k, j in jobs.items() if j.get("at", time.time()) < time.time() - 600]:
                del jobs[k]
            if any(j["owner"] == s["aid"] and "at" not in j for j in jobs.values()):
                return send(self, 409, {"error": "A sound is already being made. Wait until it's done."})
            name = re.sub(r"[^\w \-']", "", str(b.get("name") or "")).strip()[:50].strip() or "Answer"
            key = secrets.token_hex(8)
            jobs[key] = job = {"owner": s["aid"], "done": 0, "of": len(parts)}
            threading.Thread(target=work, args=(self.lab, job, s["aid"], parts, voice, speed, name + ".mp3"), daemon=True).start()
            return send(self, 200, {"job": key, "of": len(parts)})
        try:
            sound = self.lab.speaker.say(parts[0], voice, speed)
        except RuntimeError as e:
            return send(self, 500, {"error": "It couldn't read that aloud: %s" % str(e)[:150]})
        return send(self, 200, sound, "audio/wav")
    H.do_GET, H.do_POST = do_GET, do_POST
