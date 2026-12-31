"""Reads aloud. The app starts it when somebody wants to hear something, and closes it after ten quiet minutes, so the
voices only use memory while they're needed. One line of JSON comes in, one goes out:

    {"text": "Hello there.", "voice": "af_heart", "speed": 1, "to": "C:/.../part.wav"}   ->   {"ok": true, "seconds": 0.9}

Kokoro (Apache 2.0) has the natural voices. Piper's Lessac is the smaller, quicker one."""
import json
import os
import sys
import wave

HERE = os.environ["VOICE_DIR"]
MODEL, VOICES, LESSAC = (os.path.join(HERE, f) for f in ("kokoro-v1.0.fp16.onnx", "voices-v1.0.bin", "en_US-lessac-medium.onnx"))
LANG = {"a": "en-us", "b": "en-gb", "e": "es", "f": "fr-fr", "h": "hi", "i": "it", "p": "pt-br"}      # (the first letter of a Kokoro voice)
loaded = {}


def kokoro(text, voice, speed):
    import numpy as np
    if "kokoro" not in loaded:
        from kokoro_onnx import Kokoro
        loaded["kokoro"] = Kokoro(MODEL, VOICES)
    sound, rate = loaded["kokoro"].create(text, voice=voice, speed=speed, lang=LANG[voice[0]])
    return (np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes(), rate


def piper(text, speed):
    if "piper" not in loaded:
        from piper import PiperVoice
        loaded["piper"] = PiperVoice.load(LESSAC)
    from piper import SynthesisConfig
    parts = list(loaded["piper"].synthesize(text, SynthesisConfig(length_scale=1 / speed)))
    return b"".join(p.audio_int16_bytes for p in parts), parts[0].sample_rate if parts else 22050


def main():
    out = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)                                                # (a library that prints something can't mix up the answers)
    for line in sys.stdin.buffer:
        try:
            q = json.loads(line)
            speed = min(2.0, max(0.5, float(q.get("speed") or 1)))
            sound, rate = piper(q["text"], speed) if q["voice"] == "lessac" else kokoro(q["text"], q["voice"], speed)
            sound += b"\0\0" * int(rate * 0.2 / speed)           # a breath between two sentences
            with wave.open(q["to"], "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(sound)
            said = {"ok": True, "seconds": round(len(sound) / 2 / rate, 2)}
        except Exception as e:
            said = {"ok": False, "error": "%s: %s" % (type(e).__name__, str(e)[:200])}
        out.write(json.dumps(said) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
