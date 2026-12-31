"""Extra features 81 to 107: every video tool, run for real. The new videos are measured, not just made."""
import io, json, os, re, shutil, struct, subprocess, sys, tempfile, time, unittest, wave
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import video as V
from PIL import Image
D = tempfile.mkdtemp()


def ff(*a): r = subprocess.run([V.ffmpeg(), "-hide_banner", "-y", *a], cwd=D, capture_output=True); assert not r.returncode, r.stderr.decode()[-800:]; return r
def take(name): p = os.path.join(D, name); return {"path": p, "name": name, "kind": V.kind(name), "size": os.path.getsize(p), "info": V.info(p) if V.kind(name) in ("video", "sound") else {}}
def pixel(path, t, x=0.5, y=0.5):
    b = subprocess.run([V.ffmpeg(), "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout; im = Image.open(io.BytesIO(b)).convert("RGB"); return im.getpixel((int(im.width * x), int(im.height * y)))
def loud(path, a=0, d=None):
    said = subprocess.run([V.ffmpeg(), "-hide_banner", "-ss", str(a), *(["-t", str(d)] if d else []), "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True).stderr.decode("utf-8", "replace"); return float(re.findall(r"I:\s+(-?[\d.]+|-?inf|nan) LUFS", said)[-1])
def close(a, b, by=30): return all(abs(x - y) <= by for x, y in zip(a, b))
RED, GREEN, BLUE, BLACK = (254, 0, 0), (0, 128, 0), (0, 0, 254), (0, 0, 0)


class Video(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ff("-f", "lavfi", "-i", "color=red:s=640x360:r=30:d=2", "-f", "lavfi", "-i", "color=blue:s=640x360:r=30:d=2", "-f", "lavfi", "-i", "sine=440:d=4:r=48000", "-filter_complex", "[0][1]concat=n=2[v]", "-map", "[v]", "-map", "2:a", "-pix_fmt", "yuv420p", "clip.mp4")           # 2 s of red, then 2 s of blue
        ff("-f", "lavfi", "-i", "color=green:s=320x240:r=25:d=2", "-pix_fmt", "yuv420p", "mute.mp4"); ff("-f", "lavfi", "-i", "sine=880:d=1:r=44100", "tune.mp3"); Image.new("RGB", (200, 100), "yellow").save(os.path.join(D, "logo.png"))
        # talking, then 2 s of silence, three times. A white flash and a beep start together after each silence
        beep = "sine=1000:d=9:r=48000,volume='if(between(mod(t,3),0,1),1,0)':eval=frame"; ff("-f", "lavfi", "-i", "color=black:s=320x180:r=30:d=9", "-f", "lavfi", "-i", beep, "-vf", "drawbox=c=white:t=fill:enable='between(mod(t,3),0,0.2)'", "-pix_fmt", "yuv420p", "pauses.mp4")
        ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=4", "-f", "lavfi", "-i", "sine=300:d=4", "-pix_fmt", "yuv420p", "busy.mp4")
    @classmethod
    def tearDownClass(cls): shutil.rmtree(D, ignore_errors=True)
    def do(self, tool, *names, **options):
        f = tempfile.mkdtemp(dir=D); before = {n: open(os.path.join(D, n), "rb").read() for n in names}; shares = []; out = V.do(f, tool, [take(n) for n in names], options, lambda s, n: shares.append(s))
        for n in names: self.assertEqual(open(os.path.join(D, n), "rb").read(), before[n], "the original changed")
        self.assertTrue(all(0 <= s <= 1.001 for s in shares)); self.assertEqual(shares, sorted(shares)); self.made = [n for _, n in out]; return [p for p, _ in out]
    def is_(self, path, secs=None, size=None, sound=True):
        i = V.info(path)
        if secs is not None: self.assertAlmostEqual(i["seconds"], secs, delta=0.12)
        if size: self.assertEqual((i["width"], i["height"]), size)
        self.assertEqual(i["sound"], sound); return i

    def test_trim(self): p, = self.do("trim", "clip.mp4", start="0:01.5", end="3"); self.is_(p, 1.5); self.assertTrue(close(pixel(p, 0.2), RED)); self.assertTrue(close(pixel(p, 1.2), BLUE)); self.is_(self.do("trim", "tune.mp3", start="0.5")[0], 0.5)
    def test_join(self): p, = self.do("join", "clip.mp4", "mute.mp4"); self.is_(p, 6, (640, 360)); self.assertTrue(close(pixel(p, 5), GREEN)); self.assertTrue(close(pixel(p, 5, 0.02), BLACK)); self.assertLess(loud(p, 4.3, 1.5), -60)
    def test_vertical(self):
        for style, edge in (("blur", None), ("crop", RED), ("bars", BLACK)): p, = self.do("vertical", "clip.mp4", style=style); self.is_(p, 4, (1080, 1920)); self.assertTrue(close(pixel(p, 1), RED)); edge and self.assertTrue(close(pixel(p, 1, 0.5, 0.05), edge), style)
    def test_cut_silences_stays_together(self):
        p, = self.do("silences", "pauses.mp4"); i = self.is_(p); self.assertAlmostEqual(i["seconds"], 3.72, delta=0.25); self.assertIn("shorter", self.made[0])
        flash = [k / 30 for k in range(int(i["seconds"] * 30)) if pixel(p, (k + 0.5) / 30)[0] > 128]; starts = [t for t in flash if t - 1 / 30 not in flash and not any(abs(t - 1 / 30 - x) < 1e-6 for x in flash)]
        wav = os.path.join(D, "check.wav"); subprocess.run([V.ffmpeg(), "-y", "-i", p, "-ac", "1", "-ar", "16000", wav], capture_output=True); w = wave.open(wav); s = struct.unpack("<%dh" % w.getnframes(), w.readframes(w.getnframes())); on, beeps = False, []
        for k in range(0, len(s) - 160, 160):
            now = max(map(abs, s[k:k + 160])) > 800
            if now and not on and (not beeps or k / 16000 - beeps[-1] > 0.3): beeps.append(k / 16000)
            on = now
        self.assertEqual(len(starts), 3, starts); self.assertEqual(len(beeps), 3, beeps)
        for a, b in zip(starts, beeps): self.assertLess(abs(a - b), 0.06, (starts, beeps))
        with self.assertRaisesRegex(V.Cant, "didn't find any"): self.do("silences", "clip.mp4")
        many = [(k * 2.0, k * 2.0 + 1) for k in range(V.MANY)]; self.assertLess(2 * len("+".join("between(n,%d,%d)" % (a + 200000, b + 200000) for a, b in V.keep_parts(many, 2000, 0.12, 60))), 30000)
    def test_speed(self):
        for x in (2, 0.5, 0.25): self.is_(self.do("speed", "clip.mp4", times=x)[0], 4 / x)
        with self.assertRaises(V.Cant): self.do("speed", "clip.mp4", times=1)
    def test_split(self): p = self.do("split", "pauses.mp4", minutes=0.1); self.assertEqual(len(p), 2); self.is_(p[0], 6); self.is_(p[1], 3)
    def test_backwards(self): self.assertTrue(close(pixel(self.do("backwards", "clip.mp4")[0], 1), BLUE))
    def test_title_and_logo(self):
        p, = self.do("title", "clip.mp4", text="It's 100% \"done\": a\\b, 'ok'; [x]", start="0:01", length=1.5, place="middle"); self.is_(p, 4); self.assertTrue(close(pixel(p, 0.5), RED)); self.assertFalse(close(pixel(p, 1.7, 0.5, 0.46), RED, 20)); self.assertTrue(close(pixel(p, 3.3), BLUE))
        p, = self.do("mark", "clip.mp4", "logo.png", strength=100); self.assertTrue(close(pixel(p, 1, 0.9, 0.9), (255, 255, 0), 40)); p, = self.do("mark", "clip.mp4", text="Akshaj Tech"); self.is_(p, 4)
        with self.assertRaisesRegex(V.Cant, "Write the text"): self.do("title", "clip.mp4")
    def test_face_camera(self): p, = self.do("facecam", "clip.mp4", "mute.mp4", place="top left", size=30); self.is_(p, 4, (640, 360)); self.assertTrue(close(pixel(p, 1, 0.1, 0.12), GREEN)); self.assertTrue(close(pixel(p, 1, 0.8, 0.8), RED)); self.assertTrue(close(pixel(p, 3.5, 0.1, 0.12), BLUE))
    def test_green_screen(self):
        ff("-f", "lavfi", "-i", "color=0x00d000:s=640x360:r=30:d=2", "-vf", "drawbox=x=270:y=130:w=100:h=100:c=red:t=fill", "-pix_fmt", "yuv420p", "screen.mp4"); p, = self.do("green", "screen.mp4", "logo.png"); self.is_(p, 2, (640, 360), False); self.assertTrue(close(pixel(p, 1, 0.1, 0.1), (255, 255, 0), 40)); self.assertGreater(pixel(p, 1)[0], 180); self.assertLess(pixel(p, 1)[1], 80)
    def test_look(self):
        self.is_(self.do("steady", "busy.mp4")[0], 4, (640, 360)); self.is_(self.do("turn", "clip.mp4", way="left")[0], 4, (360, 640)); p, = self.do("fade", "clip.mp4", length=1); self.assertTrue(close(pixel(p, 0), BLACK)); self.assertTrue(close(pixel(p, 1.5), RED)); self.is_(self.do("resize", "clip.mp4", height="720")[0], 4, (1280, 720)); self.is_(self.do("to_mp4", "mute.mp4")[0], 2, (320, 240), False)
    def test_sound(self):
        ff("-i", "busy.mp4", "-af", "volume=0.05", "-c:v", "copy", "soft.mp4"); self.assertLess(loud(os.path.join(D, "soft.mp4")), -35); p, = self.do("loudness", "soft.mp4"); self.assertAlmostEqual(loud(p), -14, delta=2.5); a = loud(os.path.join(D, "busy.mp4")); self.assertAlmostEqual(loud(self.do("volume", "busy.mp4", percent=50)[0]), a - 6, delta=0.7)
        ff("-f", "lavfi", "-i", "anoisesrc=d=4:a=0.02:c=pink", "-i", "busy.mp4", "-map", "1:v", "-map", "0:a", "-c:v", "copy", "hiss.mp4"); self.assertLess(loud(self.do("denoise", "hiss.mp4", strength="a lot")[0], 1.5), loud(os.path.join(D, "hiss.mp4"), 1.5) - 6)
        ff("-i", "hiss.mp4", "-af", "volume='if(between(t,0.5,1),0,1)':eval=frame", "-c:v", "copy", "gap.mp4"); self.assertLess(loud(self.do("denoise", "gap.mp4", strength="a lot")[0], 1.8), loud(os.path.join(D, "gap.mp4"), 1.8) - 6, "a moment of perfect silence isn't the noise")
        ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "1", "-c:a", "aac", "nothing.m4a")
        with self.assertRaisesRegex(V.Cant, "silent"): self.do("denoise", "nothing.m4a")
        p, = self.do("to_mp3", "clip.mp4"); self.assertFalse(self.is_(p, 4)["video"]); self.is_(self.do("mute", "clip.mp4")[0], 4, sound=False)
        with self.assertRaisesRegex(V.Cant, "no sound"): self.do("to_mp3", "mute.mp4")
    def test_music_gets_quieter(self):
        p, = self.do("music", "mute.mp4", "tune.mp3", volume=50); self.is_(p, 2); self.assertGreater(loud(p, 0, 1), -40)
        band = lambda path, a: float(re.findall(r"mean_volume: (-?[\d.]+)", subprocess.run([V.ffmpeg(), "-ss", str(a), "-t", "0.6", "-i", path, "-af", "bandpass=f=880:width_type=h:w=25,bandpass=f=880:width_type=h:w=25,volumedetect", "-f", "null", "-"], capture_output=True).stderr.decode())[-1])
        p, = self.do("music", "pauses.mp4", "tune.mp3", volume=40); self.assertLess(band(p, 3.3), band(p, 5.2) - 4, "quieter while there's talking"); self.is_(p, 9)
    def test_smaller(self):
        ff("-f", "lavfi", "-i", "nullsrc=s=640x360:r=30:d=20", "-f", "lavfi", "-i", "sine=300:d=20", "-vf", "geq=random(1)*255:128:128,noise=alls=40:allf=t", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", "big.mp4"); self.assertGreater(os.path.getsize(os.path.join(D, "big.mp4")), 8e6); p, = self.do("smaller", "big.mp4", size=3); self.is_(p, 20); self.assertLess(os.path.getsize(p), 3.0e6 * 1.03); self.assertGreater(os.path.getsize(p), 1.8e6)
        with self.assertRaisesRegex(V.Cant, "already smaller"): self.do("smaller", "clip.mp4", size=100)
    def test_gif_and_pictures(self):
        p, = self.do("gif", "clip.mp4", start="1", length=2, width="320"); im = Image.open(p); self.assertEqual((im.width, im.is_animated), (320, True)); p = self.do("frames", "clip.mp4"); self.assertEqual(len(p), 6); self.assertTrue(close(Image.open(p[0]).convert("RGB").getpixel((50, 50)), RED)); self.assertTrue(close(Image.open(p[5]).convert("RGB").getpixel((50, 50)), BLUE))
    def test_captions(self):
        words = [(0.0, 0.4, " Hello"), (0.4, 0.8, " there."), (0.8, 1.2, " This"), (1.2, 1.4, " is"), (1.4, 1.9, " a"), (1.9, 2.4, " robot."), (4.0, 4.4, " Bye"), (4.4, 4.9, " now")]; self.assertEqual([t for _, _, t in V.lines(words)], ["Hello there. This is a robot.", "Bye now"]); self.assertEqual(V.stamp(3661.5), "01:01:01,500"); long_ = V.lines([(k * 0.3, k * 0.3 + 0.25, " word%d" % k) for k in range(40)]); self.assertTrue(all(len(t) <= 45 for _, _, t in long_)); self.assertTrue(all(a[1] <= b[0] + 1e-9 for a, b in zip(long_, long_[1:])))
        with open(os.path.join(D, "c.srt"), "w", encoding="utf-8") as f: f.write("1\n00:00:00,500 --> 00:00:01,800\nWWWWWW it's \u00e9t\u00e9\n")
        p, = self.do("burn", "clip.mp4", "c.srt", size="big"); self.is_(p, 4); row = lambda t: sum(not close(pixel(p, t, 0.3 + k * 0.02, y), RED, 25) for k in range(20) for y in (0.84, 0.87, 0.9)); self.assertGreater(row(1), 3); self.assertEqual(row(0.2), 0)
    def test_strange_files_and_names(self):
        shutil.copy(os.path.join(D, "clip.mp4"), os.path.join(D, "it's 100% [new], \u00e9.mp4")); self.is_(self.do("trim", "it's 100% [new], \u00e9.mp4", end="1")[0], 1)
        open(os.path.join(D, "fake.mp4"), "w").write("#EXTM3U\n#EXTINF:1,\nfile:///etc/passwd\n")
        with self.assertRaises(V.Cant): take("fake.mp4")
        for bad in ("abc", "1:2:3:4", "-5"):
            with self.assertRaises(V.Cant): V.seconds(bad)
        self.assertEqual([V.seconds(t) for t in ("1:23", "83", "0:05.5", "1:00:01", "1m 5s", "90s")], [83, 83, 5.5, 3601, 65, 90]); self.assertIsNone(V.kind("virus.exe"))
        with self.assertRaisesRegex(V.Cant, "only 0:04"): self.do("trim", "clip.mp4", start="9")

    def test_little_videos_in_a_chat(self):
        import moretools
        r = moretools.video("make a 3 second countdown video"); self.assertTrue(r and r.get("file"), r); name, data = r["file"]; self.assertTrue(name.endswith(".mp4")); self.assertIn(b"ftyp", data[:32]); p = os.path.join(tempfile.mkdtemp(), name); open(p, "wb").write(data); self.assertGreater(len(data), 3000); print("countdown:", name, len(data), r["text"][:120])
    def test_numbers(self): self.assertEqual(sorted(t[0] for t in V.TOOLS.values()), list(range(81, 108)))


if __name__ == "__main__": unittest.main(verbosity=1)
