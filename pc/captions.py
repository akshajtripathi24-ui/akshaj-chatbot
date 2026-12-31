"""Listens to a sound file and writes down every word with its time: python captions.py sound.wav words.json English|other"""
import json
import os
import sys
import wave

try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit(3)
folder = os.environ.get("VOICE_DIR", "")
name = "base.en" if sys.argv[3] == "English" else "base"
model = WhisperModel(name, device="cpu", compute_type="int8", download_root=folder or None, cpu_threads=max(1, (os.cpu_count() or 4) - 2))
with wave.open(sys.argv[1]) as w:                                # (read here: the library's own reader broke with a newer helper)
    import numpy as np
    sound = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
parts, _ = model.transcribe(sound, word_timestamps=True, vad_filter=True, language="en" if name == "base.en" else None)
words = []
for p in parts:
    words += [(round(w.start, 3), round(w.end, 3), w.word) for w in p.words or []]
    print(p.end, flush=True)
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(words, f)
sys.stdout.flush()
os._exit(0)                                                      # (the speech library can crash while it closes)
