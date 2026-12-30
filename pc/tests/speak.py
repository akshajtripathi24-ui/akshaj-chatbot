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
