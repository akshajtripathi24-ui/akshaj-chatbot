"""Reads a sentence aloud into a file, then listens to that file, with the app's own code. In one language and through a temporary file, like the page does."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
server = app.install()
lab = server.Lab.__new__(server.Lab)
print("ready:", lab.voice_ready()); assert all(lab.voice_ready().values())
with tempfile.NamedTemporaryFile(suffix=".wav") as f:
    lab.voice_run("tts", f.name, "The robot is watering seven plants today.")
    size = os.path.getsize(f.name); heard = lab.voice_run("stt", f.name)
print("sound:", size, "bytes. It heard:", heard); assert size > 40000 and "robot" in heard.lower() and "plants" in heard.lower()
# the natural voices, a language to practice, and a sound file
import io, time, voices
have = [v["id"] for v in lab.voice_ready()["voices"]]; print(have); assert "af_heart" in have and "lessac" in have
def heard(voice, words, lang="en", speed=1.0):
    t = time.time(); sound = lab.speaker.say(words, voice, speed); took = time.time() - t
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        f.write(sound); f.flush(); got = lab.voice_run("stt", f.name, lang=lang)
    print("%s: %.1f s to make %.1f s. It heard: %s" % (voice, took, len(sound) / 48000, got)); return got.lower(), sound
for v in ("af_heart", "am_michael", "bf_emma", "bm_george"): got, sound = heard(v, "The robot is watering seven plants today."); assert "robot" in got and "plants" in got
got, _ = heard("ef_dora", "El gato bebe agua en la casa.", "es"); assert "gato" in got and "casa" in got
m = voices.mp3([sound, sound]); print("MP3:", len(m), "bytes"); assert len(m) > 20000 and lab.speaker.program; lab.speaker.close()
