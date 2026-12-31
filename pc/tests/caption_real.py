"""Says something with the app's own voice, puts it in a video, and makes captions from it. Needs the voice part."""
import os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
server = app.install()
import video as V
lab = server.Lab.__new__(server.Lab); assert all(lab.voice_ready().values()), lab.voice_ready(); d = tempfile.mkdtemp(); wav = os.path.join(d, "say.wav"); clip = os.path.join(d, "talk.mp4")
lab.voice_run("tts", wav, "Hello everyone, and welcome back to my workshop. Today I am building a robot that waters seven plants. First, we need two motors and a battery."); r = subprocess.run([V.ffmpeg(), "-y", "-f", "lavfi", "-i", "color=navy:s=640x360:r=30", "-i", wav, "-shortest", "-pix_fmt", "yuv420p", clip], capture_output=True); assert not r.returncode, r.stderr[-500:]
f = {"path": clip, "name": "talk.mp4", "kind": "video", "size": os.path.getsize(clip), "info": V.info(clip)}
for tool in ("captions", "burn"):
    out = V.do(tempfile.mkdtemp(dir=d), tool, [f], {}); print(tool, [n for _, n in out])
    srt = open(next(p for p, _ in out if p.endswith(".srt")), encoding="utf-8").read(); print(srt) if tool == "captions" else None
    said = " ".join(l for l in srt.lower().splitlines() if not re.match(r"\d", l) or "motors" in l)
    for w in ("welcome", "workshop", "robot", "plants", "battery"): assert w in said, w
times = [V.seconds(t.replace(",", ".")[1:]) for t in re.findall(r"(\d\d:\d\d:\d\d,\d+)", srt)]; assert times == sorted(times) and times[-1] <= f["info"]["seconds"] + 1 and len(times) >= 6, times
big = V.info(next(p for p, _ in out if p.endswith(".mp4"))); assert abs(big["seconds"] - f["info"]["seconds"]) < 0.2 and big["sound"]; print("OK")
os._exit(0)
