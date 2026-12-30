"""Draws one real picture with the installed picture engine, and checks it (GitHub runs this on Windows)."""
import io, os, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.find_picture_engine()
import images
from PIL import Image
maker = images.Images(tempfile.mkdtemp())
print("ready:", maker.ready(), "checker:", maker.checker.ready(), maker.checker.error); assert maker.ready()[0] and maker.checker.ready()
job = {"id": "test", "prompt": "a small friendly robot watering a plant", "style": "cartoon", "size": "square", "steps": 2, "quality": "better", "seed": 7, "step": 0, "status": "waiting"}
chatting = type("C", (), {"busy": False})(); maker.chat = chatting
def interrupt():                                                # someone chats while it draws: the drawing has to wait
    time.sleep(6); chatting.busy = True; time.sleep(3); print("paused for:", job.get("paused_for")); chatting.busy = False
threading.Thread(target=interrupt, daemon=True).start()
png = maker.draw(job); picture = Image.open(io.BytesIO(png)).convert("RGB")
chance = maker.checker.adult_chance(png); print("drawn in", job["seconds"], "seconds, size", picture.size, "adult chance %.3f" % chance)
assert picture.size == (512, 512) and len(set(picture.resize((32, 32)).getdata())) > 100 and chance < .5
open("robot.png", "wb").write(images.stamp(png))
