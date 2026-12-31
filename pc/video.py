"""Extra features 81 to 107: the Video page. It edits videos with FFmpeg on this computer.

Every tool makes a new file and leaves yours alone. Videos are too big to lock like chats, so they sit in a work folder that
only the account that added them can open in the app, and that's emptied when the app starts and after a day."""
import json
import math
import os
import queue
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
MOST = 8 * 1024 ** 3
DAY = 24 * 3600
VIDEO, SOUND, PICTURE, WORDS = {"mp4", "mov", "mkv", "webm", "avi", "m4v", "mts", "ts", "wmv", "flv", "3gp", "mpg", "mpeg", "gif"}, {"mp3", "wav", "m4a", "aac", "flac", "ogg", "opus"}, {"png", "jpg", "jpeg", "webp"}, {"srt"}
TYPES = {"mp4": "video/mp4", "m4v": "video/mp4", "mov": "video/mp4", "webm": "video/webm", "mkv": "video/x-matroska", "gif": "image/gif", "mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4", "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "srt": "text/plain; charset=utf-8"}
READS = ["-protocol_whitelist", "file,pipe", "-format_whitelist", "mov,matroska,avi,mpegts,mpeg,asf,flv,gif,mp3,wav,flac,ogg,aac,png_pipe,jpeg_pipe,webp_pipe,image2,srt"]      # (a file can't make FFmpeg open other files or websites)
H264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
AAC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
FAST = ["-movflags", "+faststart"]
MANY = 480


class Cant(ValueError):
    """Something to tell the person."""


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        raise Cant("FFmpeg isn't installed. Run the setup command again.")
    return exe


def kind(name):
    e = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    return "video" if e in VIDEO else "sound" if e in SOUND else "picture" if e in PICTURE else "words" if e in WORDS else None


def seconds(t):
    """"1:23", "0:05.5", "83" or "1m 5s" in seconds."""
    t = str(t).strip().lower()
    if re.fullmatch(r"\d+(?::\d{1,2}){0,2}(?:\.\d+)?", t):
        s = 0.0
        for part in t.split(":"):
            s = s * 60 + float(part)
        return s
    m = re.fullmatch(r"(?:(\d+)\s*h\w*)?\s*(?:(\d+)\s*m\w*)?\s*(?:(\d+(?:\.\d+)?)\s*s\w*)?", t)
    if m and any(m.groups()):
        return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + float(m[3] or 0)
    raise Cant('I can\'t read the time "%s". Write it like 1:23 or 83.' % t[:20])


def clock(s):
    s = max(0, s)
    return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 else "%d:%02d" % (s // 60, s % 60)


def info(path):
    """What's in a file: how long, how big, how many frames a second, and whether it has sound."""
    r = subprocess.run([ffmpeg(), "-hide_banner", *READS, "-i", os.path.basename(path)], cwd=os.path.dirname(path) or None, capture_output=True, timeout=60).stderr.decode("utf-8", "replace")
    d = re.search(r"Duration: (\d+):(\d\d):(\d\d(?:\.\d+)?)", r)
    v = re.search(r"Stream #\S+.*?: Video: (\w+).*?(\d{2,5})x(\d{2,5})(.*)", r)
    out = {"seconds": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else 0.0, "sound": bool(re.search(r"Stream #\S+.*?: Audio:", r)), "video": bool(v), "width": 0, "height": 0, "fps": 0.0, "codec": v[1] if v else ""}
    if v:
        fps = re.search(r"([\d.]+) fps", v[4]) or re.search(r"([\d.]+) tbr", v[4])
        turn = re.search(r"rotation of (-?[\d.]+) degrees", r)
        w, h = int(v[2]), int(v[3])
        if turn and round(abs(float(turn[1]))) % 180 == 90:      # (phones save sideways, with a note to turn it)
            w, h = h, w
        out.update(width=w, height=h, fps=float(fps[1]) if fps else 30.0)
    if not v and not out["sound"]:
        raise Cant("I can't find a video or sound in that file.")
    return out


# ---------------------------------------------------------------- the tools. Each one gives a list of steps for FFmpeg.
class Job:
    """What a tool works with: files (with their names in the work folder), your choices, and helpers to run FFmpeg."""
    def __init__(self, folder, files, options, tell=lambda share, note: None):
        self.folder, self.files, self.options, self.tell, self.process, self.stopped = folder, files, options, tell, None, False

    def __getattr__(self, name):
        if name == "a":
            return self.files[0]
        raise AttributeError(name)

    def pick(self, name, allowed, default):
        v = str(self.options.get(name) or default)
        return v if v in allowed else default

    def number(self, name, low, high, default):
        try:
            v = float(self.options.get(name) if self.options.get(name) not in (None, "") else default)
        except ValueError:
            raise Cant("%s has to be a number." % name.capitalize())
        if not low <= v <= high or math.isnan(v):
            raise Cant("%s goes from %g to %g." % (name.capitalize(), low, high))
        return v

    def text(self, name, most=120):
        t = " ".join(str(self.options.get(name) or "").split())[:most]
        if not t:
            raise Cant("Write the text first.")
        return t

    def run(self, args, length=None, start=0.0, end=1.0, note="Working"):
        """Runs FFmpeg, and tells how far it is."""
        if self.stopped:
            raise Cant("Stopped.")
        flags = {"creationflags": 0x4000} if os.name == "nt" else {}                # (a bit under normal, so the computer stays quick)
        with open(os.path.join(self.folder, "log.txt"), "w+", encoding="utf-8", errors="replace") as log:
            p = self.process = subprocess.Popen([ffmpeg(), "-hide_banner", "-y", "-loglevel", "info", "-nostats", "-progress", "pipe:1"] + args, cwd=self.folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, **flags)
            for line in p.stdout:
                m = re.match(rb"out_time_us=(\d+)", line)
                if m and length:
                    self.tell(min(end, start + (end - start) * int(m[1]) / 1e6 / length), note)
            p.wait()
            log.seek(0)
            said = log.read()
        if self.stopped:
            raise Cant("Stopped.")
        if p.returncode:
            if os.environ.get("VIDEO_TRACE"):
                print(args, said[-3000:], flush=True)
            why = [l for l in said.splitlines() if re.search(r"error|invalid|fail|unable|no such", l, re.I)]
            raise RuntimeError((why or said.splitlines() or ["FFmpeg stopped"])[-1][-300:])
        return said


def src(f):
    return READS + ["-i", f["file"]]


def even(n):
    return max(2, int(round(n / 2)) * 2)


def need(f, what):
    if what == "sound" and not f["info"]["sound"]:
        raise Cant("That video has no sound.")
    if what == "video" and not f["info"]["video"]:
        raise Cant("That file is only sound. Pick a video.")


def trim(j):
    total = j.a["info"]["seconds"]
    a, b = seconds(j.options.get("start") or 0), seconds(j.options["end"]) if j.options.get("end") else total
    if a >= total:
        raise Cant("The video is only %s long." % clock(total))
    b = min(b, total)
    if b - a < 0.1:
        raise Cant("The end has to be after the start.")
    ext = "mp4" if j.a["info"]["video"] else "mp3"
    j.run(["-ss", "%.3f" % a] + src(j.a) + ["-t", "%.3f" % (b - a)] + (H264 + AAC + FAST if ext == "mp4" else ["-b:a", "192k"]) + ["out." + ext], b - a)
    return [("out." + ext, "%s to %s" % (clock(a), clock(b)))]


def fit(w, h, fps):
    return "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=%g,format=yuv420p" % (w, h, w, h, fps)


def rate(fps):
    return min((24, 25, 30, 50, 60), key=lambda x: abs(x - fps))


def join(j):
    if len(j.files) < 2:
        raise Cant("Pick at least 2 videos. They're joined in the order you pick them.")
    for f in j.files:
        need(f, "video")
    i = j.a["info"]
    w, h, fps, args, chain, pads = even(i["width"]), even(i["height"]), rate(i["fps"]), [], [], ""
    for f in j.files:
        args += src(f)
    for n, f in enumerate(j.files):
        d = f["info"]["seconds"]
        chain.append("[%d:v:0]%s[v%d]" % (n, fit(w, h, fps), n))
        chain.append(("[%d:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:%.3f[a%d]" % (n, d, n)) if f["info"]["sound"] else "anullsrc=r=48000:cl=stereo,atrim=0:%.3f[a%d]" % (d, n))
        pads += "[v%d][a%d]" % (n, n)
    j.run(args + ["-filter_complex", ";".join(chain) + ";%sconcat=n=%d:v=1:a=1[v][a]" % (pads, len(j.files)), "-map", "[v]", "-map", "[a]"] + H264 + AAC + FAST + ["out.mp4"], sum(f["info"]["seconds"] for f in j.files))
    return [("out.mp4", "joined")]


def vertical(j):
    need(j.a, "video")
    style, side = j.pick("style", ("blur", "crop", "bars"), "blur"), j.pick("side", ("middle", "left", "right"), "middle")
    if style == "crop":
        x = {"left": "0", "right": "iw-ow", "middle": "(iw-ow)/2"}[side]
        vf = "[0:v]crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':%s:(ih-oh)/2,scale=1080:1920,setsar=1[v]" % x
    elif style == "bars":
        vf = "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1[v]"
    else:
        vf = "[0:v]split[b][f];[b]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,scale=1080:1920,eq=brightness=-0.08[bg];[f]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]"
    j.run(src(j.a) + ["-filter_complex", vf, "-map", "[v]", "-map", "0:a:0?"] + H264 + AAC + FAST + ["out.mp4"], j.a["info"]["seconds"])
    return [("out.mp4", "vertical")]


def smaller(j):
    need(j.a, "video")
    i, mb = j.a["info"], j.number("size", 1, 8000, 25)
    sound = 96 if i["sound"] else 0
    kbps = mb * 8000 * 0.96 / max(0.1, i["seconds"]) - sound
    if mb * 1e6 >= j.a["size"] and i["codec"] == "h264":
        raise Cant("It's already smaller than %g MB." % mb)
    if kbps < 80:
        raise Cant("%s of video can't fit in %g MB and still look like anything. Try %d MB, or trim it first." % (clock(i["seconds"]), mb, math.ceil((200 + sound) * i["seconds"] / 7680)))
    tall = 360 if kbps < 350 else 480 if kbps < 900 else 720 if kbps < 2500 else 1080 if kbps < 9000 else 4320
    short = min(i["width"], i["height"])
    vf = ["-vf", "scale=%s" % ("-2:%d" % tall if i["width"] >= i["height"] else "%d:-2" % tall)] if short > tall else ["-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2"]
    both = vf + ["-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-b:v", "%dk" % kbps, "-maxrate", "%dk" % (kbps * 1.5), "-bufsize", "%dk" % (kbps * 3), "-passlogfile", "pass"]
    j.run(src(j.a) + both + ["-pass", "1", "-an", "-f", "null", "-"], i["seconds"], 0, 0.45, "Looking at it first")
    j.run(src(j.a) + both + ["-pass", "2"] + (["-c:a", "aac", "-b:a", "96k"] if sound else ["-an"]) + FAST + ["out.mp4"], i["seconds"], 0.45, 1)
    return [("out.mp4", "%g MB" % mb)]


def quiet_parts(said):
    """Every silence FFmpeg found: (start, end or None)."""
    a = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", said)]
    b = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", said)]
    return [(max(0.0, s), b[n] if n < len(b) else None) for n, s in enumerate(a)]


def keep_parts(quiet, total, pad, fps):
    """What's left, on whole frames, so the picture and the sound stay together: [(first frame, last frame + 1)]."""
    cuts = [(s + pad if s > 0.05 else 0.0, (e if e is not None else total + pad) - pad) for s, e in quiet]
    cuts = [(s, e) for s, e in cuts if e - s > 0.1]
    keep, at = [], 0.0
    for s, e in cuts:
        keep.append((at, s))
        at = e
    keep.append((at, total))
    frames = [(round(s * fps), round(e * fps)) for s, e in keep]
    return [(s, e) for s, e in frames if e - s >= 2]


def silences(j):
    need(j.a, "sound")
    i = j.a["info"]
    least, level, pad = j.number("shortest", 0.3, 10, 0.7), j.pick("noise", ("quiet", "normal", "noisy"), "normal"), 0.12
    said = j.run(src(j.a) + ["-vn", "-af", "silencedetect=noise=%ddB:d=%g" % ({"quiet": -42, "normal": -34, "noisy": -26}[level], least), "-f", "null", "-"], i["seconds"], 0, 0.2, "Listening for silences")
    fps = rate(i["fps"]) if i["video"] else 50
    quiet = quiet_parts(said)
    if len(quiet) > MANY:                                        # (Windows only takes commands up to 32,000 letters: the longest pauses are cut)
        longest = sorted(quiet, key=lambda q: (q[1] if q[1] is not None else i["seconds"]) - q[0])[-MANY:]
        quiet = [q for q in quiet if q in longest]
    keep = keep_parts(quiet, i["seconds"], pad, fps)
    kept = sum(b - a for a, b in keep) / fps
    if not keep:
        raise Cant("It sounds silent from start to end. Try \"Quiet room\".")
    if i["seconds"] - kept < 0.3:
        raise Cant("I didn't find any silences to cut. If there's noise in the background, try \"Noisy room\".")
    test = "+".join("between(n,%d,%d)" % (a, b - 1) for a, b in keep)
    step = 48000 // fps                                          # (one piece of sound for each frame, so both are cut at the same places)
    sound = "[0:a:0]aresample=48000:first_pts=0,aformat=channel_layouts=stereo,asetnsamples=n=%d,aselect='%s',asetpts=N/SR/TB[a]" % (step, test)
    picture = "[0:v:0]fps=%d:start_time=0,select='%s',setpts=N/%d/TB[v];" % (fps, test, fps) if i["video"] else ""
    out = "out.mp4" if i["video"] else "out.mp3"
    j.run(src(j.a) + ["-filter_complex", picture + sound] + (["-map", "[v]", "-map", "[a]"] + H264 + AAC + FAST if i["video"] else ["-map", "[a]", "-b:a", "192k"]) + [out], kept, 0.2, 1, "Cutting them out")
    return [(out, "no silences (%s shorter)" % ("%d s" % round(i["seconds"] - kept) if i["seconds"] - kept < 60 else clock(i["seconds"] - kept) + " min"))]


def sound_only(j, chain, name, start=0.0):
    """Changes the sound and keeps the picture exactly as it is."""
    need(j.a, "sound")
    v = j.a["info"]["video"]
    keep = ["-c:v", "copy"] if j.a["info"]["codec"] == "h264" else H264
    j.run(src(j.a) + (["-map", "0:v:0"] + keep if v else []) + ["-map", "0:a:0", "-af", chain] + (AAC + FAST if v else ["-b:a", "192k"]) + ["out.mp4" if v else "out.mp3"], j.a["info"]["seconds"], start)
    return [("out.mp4" if v else "out.mp3", name)]


def loudness(j):
    return sound_only(j, "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "even sound")


def denoise(j):
    need(j.a, "sound")
    j.run(src(j.a) + ["-vn", "-ac", "1", "-ar", "48000", "-af", "highpass=f=80,asetnsamples=n=4800,astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=RMS_level,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=levels.txt", "-f", "null", "-"], j.a["info"]["seconds"], 0, 0.3, "Listening to the noise")
    with open(os.path.join(j.folder, "levels.txt"), encoding="utf-8") as f:
        levels = sorted(x for x in (float(v) for v in re.findall(r"RMS_level=(-?\d[\d.]*)", f.read())) if x > -85)          # (perfect silence, like in a fade, isn't noise)
    if not levels:
        raise Cant("It's silent, so there's nothing to clean.")
    floor = max(-75, min(-22, levels[len(levels) // 10] + 6))    # (the quiet tenth of it: that's mostly the noise by itself)
    return sound_only(j, "highpass=f=80,afftdn=nr=%d:nf=%.1f" % ({"a little": 10, "normal": 18, "a lot": 28}[j.pick("strength", ("a little", "normal", "a lot"), "normal")], floor), "less noise", 0.3)


def volume(j):
    p = j.number("percent", 5, 500, 150)
    return sound_only(j, "volume=%.3f,alimiter=limit=0.97" % (p / 100), "%g%% volume" % p)


def to_mp3(j):
    need(j.a, "sound")
    j.run(src(j.a) + ["-vn", "-c:a", "libmp3lame", "-q:a", "2", "out.mp3"], j.a["info"]["seconds"])
    return [("out.mp3", "sound")]


def mute(j):
    need(j.a, "video")
    j.run(src(j.a) + ["-map", "0:v:0", "-an"] + (["-c:v", "copy"] if j.a["info"]["codec"] == "h264" else H264) + FAST + ["out.mp4"], j.a["info"]["seconds"])
    return [("out.mp4", "no sound")]


def speed(j):
    x, i = j.number("times", 0.25, 8, 1.5), j.a["info"]
    if abs(x - 1) < 0.01:
        raise Cant("1 is the normal speed. 2 is twice as fast, and 0.5 is slow motion.")
    tempo = "atempo=%g" % x if x >= 0.5 else "atempo=0.5,atempo=%g" % (x / 0.5)
    chain = (["[0:v:0]setpts=PTS/%g,fps=%d[v]" % (x, rate(i["fps"]))] if i["video"] else []) + (["[0:a:0]%s[a]" % tempo] if i["sound"] else [])
    out = "out.mp4" if i["video"] else "out.mp3"
    j.run(src(j.a) + ["-filter_complex", ";".join(chain)] + (["-map", "[v]"] + H264 if i["video"] else []) + (["-map", "[a]"] + (AAC if i["video"] else []) if i["sound"] else []) + (FAST if i["video"] else []) + [out], i["seconds"] / x)
    return [(out, "%gx speed" % x)]


def backwards(j):
    i = j.a["info"]
    if i["seconds"] > 60:
        raise Cant("Only up to 1 minute can play backwards, because all of it has to fit in memory. Trim it first.")
    need(j.a, "video")
    small = ["scale=-2:720,"] if min(i["width"], i["height"]) > 720 and i["seconds"] > 20 else [""]
    j.run(src(j.a) + ["-vf", small[0] + "reverse"] + (["-af", "areverse"] if i["sound"] else []) + H264 + AAC + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "backwards")]


def gif(j):
    need(j.a, "video")
    a, d, w = seconds(j.options.get("start") or 0), j.number("length", 0.5, 20, 4), int(j.pick("width", ("320", "480", "640"), "480"))
    if a >= j.a["info"]["seconds"]:
        raise Cant("The video is only %s long." % clock(j.a["info"]["seconds"]))
    j.run(["-ss", "%.3f" % a, "-t", "%.3f" % d] + src(j.a) + ["-filter_complex", "[0:v]fps=12,scale='min(%d,iw)':-2:flags=lanczos,split[x][y];[x]palettegen=stats_mode=diff[p];[y][p]paletteuse=dither=bayer:bayer_scale=4" % w, "out.gif"], min(d, j.a["info"]["seconds"] - a))
    return [("out.gif", "GIF")]


def frames(j):
    need(j.a, "video")
    i, n, out = j.a["info"], 6, []
    part = max(0.2, i["seconds"] / n)
    for k in range(n):
        name = "frame%d.jpg" % (k + 1)
        j.run(["-ss", "%.3f" % (k * part), "-t", "%.3f" % min(part, 5)] + src(j.a) + ["-vf", "thumbnail=60,scale='min(1920,iw)':-2", "-frames:v", "1", "-update", "1", "-q:v", "2", name])
        j.tell((k + 1) / n, "Looking for sharp pictures")
        if os.path.exists(os.path.join(j.folder, name)):
            out.append((name, "picture %d" % (k + 1)))
    return out


def to_mp4(j):
    need(j.a, "video")
    j.run(src(j.a) + ["-map", "0:v:0", "-map", "0:a:0?", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2"] + H264 + AAC + FAST + ["out.mp4"], j.a["info"]["seconds"])
    return [("out.mp4", "MP4")]


def turn(j):
    need(j.a, "video")
    way = j.pick("way", ("right", "left", "upside down", "mirror"), "right")
    j.run(src(j.a) + ["-vf", {"right": "transpose=1", "left": "transpose=2", "upside down": "hflip,vflip", "mirror": "hflip"}[way]] + H264 + ["-c:a", "aac"] + FAST + ["out.mp4"], j.a["info"]["seconds"])
    return [("out.mp4", "turned" if way != "mirror" else "mirrored")]


def resize(j):
    need(j.a, "video")
    n, i = int(j.pick("height", ("2160", "1440", "1080", "720", "480"), "1080")), j.a["info"]
    j.run(src(j.a) + ["-vf", "scale=%s:flags=lanczos" % ("-2:%d" % n if i["width"] >= i["height"] else "%d:-2" % n)] + H264 + AAC + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "%dp" % n)]


def steady(j):
    need(j.a, "video")
    s = {"a little": (4, 10), "normal": (6, 20), "a lot": (9, 35)}[j.pick("strength", ("a little", "normal", "a lot"), "normal")]
    j.run(src(j.a) + ["-vf", "vidstabdetect=shakiness=%d:accuracy=15:result=shake.trf" % s[0], "-an", "-f", "null", "-"], j.a["info"]["seconds"], 0, 0.5, "Measuring the shaking")
    j.run(src(j.a) + ["-vf", "vidstabtransform=input=shake.trf:smoothing=%d:optzoom=1,unsharp=5:5:0.5" % s[1]] + H264 + AAC + FAST + ["out.mp4"], j.a["info"]["seconds"], 0.5, 1, "Steadying it")
    return [("out.mp4", "steady")]


def fade(j):
    i, d = j.a["info"], j.number("length", 0.2, 10, 1)
    d = min(d, i["seconds"] / 2)
    end = i["seconds"] - d
    v, a = "fade=t=in:st=0:d=%.3f,fade=t=out:st=%.3f:d=%.3f" % (d, end, d), "afade=t=in:st=0:d=%.3f,afade=t=out:st=%.3f:d=%.3f" % (d, end, d)
    out = "out.mp4" if i["video"] else "out.mp3"
    j.run(src(j.a) + (["-vf", v] + H264 + FAST if i["video"] else []) + (["-af", a] + (AAC if i["video"] else []) if i["sound"] else []) + [out], i["seconds"])
    return [(out, "faded")]


def split(j):
    m, i = j.number("minutes", 0.1, 120, 5), j.a["info"]
    if i["seconds"] <= m * 60:
        raise Cant("It's only %s long, so there's nothing to split." % clock(i["seconds"]))
    if i["seconds"] / (m * 60) > 60:
        raise Cant("That would make more than 60 parts. Pick longer parts.")
    ext = "mp4" if i["video"] else "mp3"
    j.run(src(j.a) + (["-map", "0:v:0", "-map", "0:a:0?", "-force_key_frames", "expr:gte(t,n_forced*%g)" % (m * 60)] + H264 + AAC if i["video"] else ["-b:a", "192k"]) + ["-f", "segment", "-segment_times", ",".join("%.3f" % (m * 60 * k - 0.02) for k in range(1, math.ceil(i["seconds"] / (m * 60)))), "-reset_timestamps", "1", "part%02d." + ext], i["seconds"])
    return [(n, "part %d" % (k + 1)) for k, n in enumerate(sorted(x for x in os.listdir(j.folder) if x.startswith("part")))]


def music(j):
    if len(j.files) != 2 or j.files[1]["info"].get("video") and not j.files[0]["info"].get("video"):
        raise Cant("Pick your video first, then the music.")
    a, m = j.files
    need(m, "sound")
    i, vol, duck = a["info"], j.number("volume", 1, 100, 25) / 100, j.pick("duck", ("yes", "no"), "yes")
    d = i["seconds"]
    tune = "[1:a:0]aresample=48000,aformat=channel_layouts=stereo,volume=%.3f,atrim=0:%.3f,afade=t=out:st=%.3f:d=%.3f[m]" % (vol, d, max(0, d - 2), min(2, d))
    if i["sound"]:
        voice = "[0:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:%.3f" % d
        chain = tune + ";" + (voice + ",asplit[s][k];[m][k]sidechaincompress=threshold=0.03:ratio=8:attack=80:release=700[q];[s][q]" if duck == "yes" else voice + "[s];[s][m]") + "amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[a]"
    else:
        chain = tune.replace("[m]", "[a]")
    out = "out.mp4" if i["video"] else "out.mp3"
    j.run(src(a) + ["-stream_loop", "-1"] + src(m) + ["-filter_complex", chain] + (["-map", "0:v:0"] + (["-c:v", "copy"] if i["codec"] == "h264" else H264) if i["video"] else []) + ["-map", "[a]"] + (AAC + FAST if i["video"] else ["-b:a", "192k"]) + ["-t", "%.3f" % d, out], d)
    return [(out, "with music")]


def letters(folder, text, name, width, size, box=True, most=0.9):
    """A picture of the text, with a clear background. (FFmpeg's own text needs fonts and escapes that break.)"""
    from PIL import Image, ImageDraw, ImageFont
    font = None
    for f in (os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "segoeuib.ttf"), os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arialbd.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            font = ImageFont.truetype(f, size)
            break
    font = font or ImageFont.load_default(size)
    rows, row = [], ""
    for w in text.split():
        if row and font.getlength(row + " " + w) > width * most - size:
            rows.append(row)
            row = w
        else:
            row = (row + " " + w).strip()
    rows.append(row)
    pad, step = size // 2, int(size * 1.3)
    im = Image.new("RGBA", (int(max(font.getlength(r) for r in rows)) + 2 * pad, step * len(rows) + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), size // 3, (10, 14, 20, 175))
    for n, r in enumerate(rows):
        d.text((im.width / 2, pad // 2 + step * n + step / 2), r, font=font, fill="white", anchor="mm", stroke_width=0 if box else max(1, size // 14), stroke_fill=(0, 0, 0, 220))
    im.save(os.path.join(folder, name))


def title(j):
    need(j.a, "video")
    i, t = j.a["info"], j.text("text")
    a, d = seconds(j.options.get("start") or 0), j.number("length", 0.5, 60, 4)
    if a >= i["seconds"]:
        raise Cant("The video is only %s long." % clock(i["seconds"]))
    where = {"top": "H*0.08", "middle": "(H-h)/2", "bottom": "H*0.92-h"}[j.pick("place", ("top", "middle", "bottom"), "bottom")]
    letters(j.folder, t, "title.png", i["width"], max(18, min(i["width"], i["height"]) // 14))
    f = min(0.4, d / 3)
    j.run(src(j.a) + ["-loop", "1", "-t", "%.3f" % (a + d)] + READS + ["-i", "title.png", "-filter_complex", "[1:v]format=rgba,fade=t=in:st=%.3f:d=%.3f:alpha=1,fade=t=out:st=%.3f:d=%.3f:alpha=1[t];[0:v][t]overlay=(W-w)/2:%s:enable='between(t,%.3f,%.3f)':eof_action=pass[v]" % (a, f, a + d - f, f, where, a, a + d), "-map", "[v]", "-map", "0:a:0?"] + H264 + AAC + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "with a title")]


def corner(where, gap="W*0.025"):
    return {"top left": "%s:%s", "top right": "W-w-%s:%s", "bottom left": "%s:H-h-%s", "bottom right": "W-w-%s:H-h-%s"}[where] % (gap, gap)


CORNERS = ("bottom right", "bottom left", "top right", "top left")


def mark(j):
    """Your logo, or your channel's name, in a corner."""
    need(j.a, "video")
    i = j.a["info"]
    if len(j.files) > 1:
        if j.files[1]["kind"] != "picture":
            raise Cant("Pick your video first, then a picture for the logo.")
        logo = j.files[1]["file"]
    else:
        letters(j.folder, j.text("text", 60), "logo.png", i["width"], max(14, min(i["width"], i["height"]) // 24), box=False)
        logo = "logo.png"
    w = "scale='min(iw,%d)':-1," % even(i["width"] * 0.18) if len(j.files) > 1 else ""
    j.run(src(j.a) + READS + ["-i", logo, "-filter_complex", "[1:v]%sformat=rgba,colorchannelmixer=aa=%.2f[l];[0:v][l]overlay=%s[v]" % (w, j.number("strength", 10, 100, 70) / 100, corner(j.pick("place", CORNERS, CORNERS[0]))), "-map", "[v]", "-map", "0:a:0?"] + H264 + AAC + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "with a logo")]


def facecam(j):
    if len(j.files) != 2:
        raise Cant("Pick the main video first, then your face camera.")
    a, b = j.files
    need(a, "video")
    need(b, "video")
    i, w = a["info"], even(a["info"]["width"] * j.number("size", 10, 50, 25) / 100)
    snd, args = [f["info"]["sound"] for f in j.files], []
    chain = "[1:v]scale=%d:-2,pad=iw+6:ih+6:3:3:white[f];[0:v][f]overlay=%s:eof_action=pass[v]" % (w, corner(j.pick("place", CORNERS, CORNERS[0])))
    if all(snd):
        chain += ";[0:a:0][1:a:0]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[a]"
        args = ["-map", "[a]"]
    elif any(snd):
        args = ["-map", "%d:a:0" % snd.index(True)]
    j.run(src(a) + src(b) + ["-filter_complex", chain, "-map", "[v]"] + args + H264 + AAC + ["-t", "%.3f" % i["seconds"]] + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "with a face camera")]


def green(j):
    if len(j.files) != 2 or not j.files[1]["info"].get("video") and j.files[1]["kind"] != "picture":
        raise Cant("Pick the green screen video first, then the new background (a picture or a video).")
    a, b = j.files
    need(a, "video")
    i, w, h = a["info"], even(a["info"]["width"]), even(a["info"]["height"])
    color, s = {"green": "0x00d000", "blue": "0x0000ff"}[j.pick("color", ("green", "blue"), "green")], j.number("strength", 5, 60, 25) / 100
    back = ["-loop", "1"] if b["kind"] == "picture" else ["-stream_loop", "-1"]
    j.run(src(a) + back + src(b) + ["-filter_complex", "[1:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=%d[b];[0:v]scale=%d:%d,setsar=1,fps=%d,chromakey=%s:%.2f:0.08,despill=type=%s[f];[b][f]overlay=shortest=1,format=yuv420p[v]" % (w, h, w, h, rate(i["fps"]), w, h, rate(i["fps"]), color, s, "green" if color == "0x00d000" else "blue"), "-map", "[v]", "-map", "0:a:0?"] + H264 + AAC + ["-t", "%.3f" % i["seconds"]] + FAST + ["out.mp4"], i["seconds"])
    return [("out.mp4", "new background")]


def stamp(s):
    ms = int(round(max(0, s) * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def lines(words, wide=38, long_=3.5):
    """[(start, end, text)] from [(start, end, word)]: short lines that end at a pause or a full stop."""
    out, row = [], []
    for w in words:
        if row and (len("".join(x[2] for x in row).strip()) + len(w[2]) > wide or w[0] - row[-1][1] > 0.7 or w[1] - row[0][0] > long_ or re.search(r"[.?!]$", row[-1][2].strip()) and len(row) > 2):
            out.append(row)
            row = []
        row.append(w)
    out += [row] if row else []
    rows = [[r[0][0], max(r[-1][1], r[0][0] + 0.7), "".join(x[2] for x in r).strip()] for r in out]
    for a, b in zip(rows, rows[1:]):
        a[1] = min(a[1], b[0]) if b[0] > a[0] else a[1]
    return [tuple(r) for r in rows if r[2]]


def captions(j):
    need(j.a, "sound")
    i = j.a["info"]
    j.run(src(j.a) + ["-vn", "-ac", "1", "-ar", "16000", "sound.wav"], i["seconds"], 0, 0.1, "Taking out the sound")
    p = j.process = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(HERE, "captions.py"), "sound.wav", "words.json", j.pick("language", ("English", "other"), "English")], cwd=j.folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    err = []
    threading.Thread(target=lambda: err.append(p.stderr.read()), daemon=True).start()
    for line in p.stdout:
        try:
            j.tell(0.1 + 0.9 * min(1, float(line) / i["seconds"]), "Writing down what you say")
        except ValueError:
            pass
    p.wait()
    if j.stopped:
        raise Cant("Stopped.")
    if p.returncode == 3:
        raise Cant("Captions need the voice part. Run the setup command again and say yes to voice.")
    if p.returncode:
        raise RuntimeError((err and err[0] or b"").decode("utf-8", "replace")[-300:] or "listening stopped")
    with open(os.path.join(j.folder, "words.json"), encoding="utf-8") as f:
        rows = lines([tuple(w) for w in json.load(f)])
    if not rows:
        raise Cant("I didn't hear any words in it.")
    with open(os.path.join(j.folder, "out.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join("%d\n%s --> %s\n%s\n" % (n + 1, stamp(a), stamp(b), t) for n, (a, b, t) in enumerate(rows)))
    return [("out.srt", "captions")]


def burn(j):
    """Captions inside the picture, so they always show."""
    need(j.a, "video")
    made, start = [], 0.0
    if len(j.files) > 1:
        if j.files[1]["kind"] != "words":
            raise Cant("Pick your video first, then its captions (.srt). Or pick only the video, and I'll write them.")
        shutil.copyfile(os.path.join(j.folder, j.files[1]["file"]), os.path.join(j.folder, "out.srt"))
    else:
        made, tell, start = captions(j), j.tell, 0.6
        j.tell = lambda share, note: tell(share, note)
    size = {"small": 14, "normal": 18, "big": 24}[j.pick("size", ("small", "normal", "big"), "normal")]
    tall = j.a["info"]["height"] > j.a["info"]["width"]
    style = "FontName=%s,FontSize=%d,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=%d" % ("Segoe UI" if os.name == "nt" else "DejaVu Sans", size * (0.62 if tall else 1), 70 if tall else 22)
    j.run(src(j.a) + ["-vf", "subtitles=out.srt:charenc=UTF-8:force_style='%s'" % style, "-map", "0:v:0", "-map", "0:a:0?"] + H264 + AAC + FAST + ["out.mp4"], j.a["info"]["seconds"], start, 1, "Drawing the captions")
    return [("out.mp4", "with captions")] + made


def field(name, label, kind_="text", default="", options=None, hint=""):
    return {"name": name, "label": label, "type": kind_, "default": default, "options": options or [], "hint": hint}


pick = lambda name, label, options, default: field(name, label, "pick", default, options)
num = lambda name, label, default, hint="": field(name, label, "number", default, None, hint)
HOW = pick("strength", "How much", ["a little", "normal", "a lot"], "normal")
TOOLS = {   # id: (number, group, name, what it does, the function, how many files, the choices)
    "trim": (81, "Cut", "Trim", "Keep one part", trim, 1, [field("start", "From", default="0:00", hint="like 0:12"), field("end", "To", hint="empty = the end")]),
    "silences": (82, "Cut", "Cut out silences", "Takes out the pauses, so it moves faster", silences, 1, [num("shortest", "Cut pauses longer than (seconds)", 0.7), pick("noise", "Background", ["quiet", "normal", "noisy"], "normal")]),
    "join": (83, "Cut", "Join", "Puts videos one after another, in the order you pick them", join, 20, []),
    "split": (84, "Cut", "Split", "Cuts it into parts of the same length", split, 1, [num("minutes", "Minutes in each part", 5)]),
    "speed": (85, "Cut", "Speed", "Faster, or slow motion", speed, 1, [num("times", "Speed", 1.5, "2 is twice as fast, 0.5 is half")]),
    "backwards": (86, "Cut", "Backwards", "Plays it in reverse, up to 1 minute", backwards, 1, []),
    "vertical": (87, "Look", "Vertical for Shorts", "Makes a 1080 x 1920 video", vertical, 1, [pick("style", "Style", ["blur", "crop", "bars"], "blur"), pick("side", "Crop to the", ["middle", "left", "right"], "middle")]),
    "title": (88, "Look", "Title", "Shows a line of text for a few seconds", title, 1, [field("text", "Text"), field("start", "Starts at", default="0:00"), num("length", "Seconds", 4), pick("place", "Where", ["top", "middle", "bottom"], "bottom")]),
    "mark": (89, "Look", "Logo or channel name", "In a corner, the whole time. Pick a picture too, or write a name", mark, 2, [field("text", "Name", hint="not needed with a picture"), pick("place", "Where", list(CORNERS), CORNERS[0]), num("strength", "How strong (%)", 70)]),
    "facecam": (90, "Look", "Face camera", "Puts a second video in a corner", facecam, 2, [pick("place", "Where", list(CORNERS), CORNERS[0]), num("size", "Size (% of the width)", 25)]),
    "green": (91, "Look", "Green screen", "Swaps a green or blue background for a picture or video", green, 2, [pick("color", "Screen", ["green", "blue"], "green"), num("strength", "How much to take out (%)", 25)]),
    "steady": (92, "Look", "Steady", "Smooths out shaking", steady, 1, [HOW]), "turn": (93, "Look", "Turn or mirror", "Turns a sideways video", turn, 1, [pick("way", "Turn", ["right", "left", "upside down", "mirror"], "right")]),
    "fade": (94, "Look", "Fade in and out", "The picture and the sound", fade, 1, [num("length", "Seconds", 1)]),
    "loudness": (95, "Sound", "Even out the sound", "Sets it to -14 LUFS, the loudness YouTube uses", loudness, 1, []), "denoise": (96, "Sound", "Less background noise", "For fans, hiss and hum", denoise, 1, [HOW]),
    "music": (97, "Sound", "Add music", "Gets quieter while you talk. Pick the video, then the music", music, 2, [num("volume", "Music volume (%)", 25), pick("duck", "Quieter while you talk", ["yes", "no"], "yes")]),
    "volume": (98, "Sound", "Volume", "Louder or quieter", volume, 1, [num("percent", "Percent", 150)]), "to_mp3": (99, "Sound", "Only the sound", "Saves it as an MP3", to_mp3, 1, []), "mute": (100, "Sound", "Take out the sound", "Keeps only the picture", mute, 1, []),
    "captions": (101, "Words", "Write captions", "Listens and makes an .srt file for YouTube", captions, 1, [pick("language", "Language", ["English", "other"], "English")]),
    "burn": (102, "Words", "Captions in the picture", "So they always show, like on Shorts", burn, 2, [pick("size", "Size", ["small", "normal", "big"], "normal"), pick("language", "Language", ["English", "other"], "English")]),
    "smaller": (103, "Share", "Make it smaller", "To a size you pick, like 25 MB for email", smaller, 1, [num("size", "Megabytes", 25)]), "resize": (104, "Share", "Resolution", "Like 1080p or 720p", resize, 1, [pick("height", "Size", ["2160", "1440", "1080", "720", "480"], "1080")]),
    "to_mp4": (105, "Share", "Make it an MP4", "Plays everywhere", to_mp4, 1, []), "gif": (106, "Share", "GIF", "A short loop, up to 20 seconds", gif, 1, [field("start", "From", default="0:00"), num("length", "Seconds", 4), pick("width", "Width", ["320", "480", "640"], "480")]),
    "frames": (107, "Share", "Thumbnail pictures", "Finds 6 sharp pictures from all over the video", frames, 1, []),
}


def do(folder, tool, files, options, tell=lambda share, note: None, started=lambda job: None):
    """Runs one tool. files: [{"path", "name", "kind", "size", "info"}]. Gives [(path, name)] of the new files."""
    if tool not in TOOLS:
        raise Cant("There's no tool like that.")
    most = TOOLS[tool][5]
    if not files:
        raise Cant("Pick a video first.")
    if len(files) > most:
        raise Cant("This one works with %s at a time." % ("1 file" if most == 1 else "%d files" % most))
    if shutil.disk_usage(folder).free < 3 * sum(f["size"] for f in files) + 5e8:
        raise Cant("There isn't enough free space on your disk for this.")
    mine = []
    for n, f in enumerate(files):                                # (short plain names, so no character in yours can confuse FFmpeg)
        name = "in%d.%s" % (n, f["name"].rsplit(".", 1)[-1].lower())
        try:
            os.link(f["path"], os.path.join(folder, name))
        except OSError:
            shutil.copyfile(f["path"], os.path.join(folder, name))
        mine.append({**f, "file": name})
    job = Job(folder, mine, options, tell)
    started(job)
    made = TOOLS[tool][4](job)
    base = files[0]["name"].rsplit(".", 1)[0][:80]
    return [(os.path.join(folder, x), "%s - %s.%s" % (base, what, x.rsplit(".", 1)[-1])) for x, what in made]


# ---------------------------------------------------------------- the files and the waiting line
class Shelf:
    def __init__(self, root):
        self.root, self.lock, self.files, self.jobs, self.line = root, threading.RLock(), {}, {}, queue.Queue()
        shutil.rmtree(root, ignore_errors=True)                  # (nothing is kept from the last time the app was open)
        os.makedirs(root, exist_ok=True)
        threading.Thread(target=self.work, daemon=True).start()
        threading.Thread(target=self.tidy, daemon=True).start()

    def tidy(self):
        while True:
            time.sleep(1800)
            for f in [f for f in list(self.files.values()) if time.time() - f["time"] > DAY]:
                self.remove(f["who"], f["id"])

    def add(self, who, name, path, made=False):
        """Moves a file in, and looks at what it is."""
        name = re.sub(r'[\x00-\x1f<>:"/\\|?*]+', " ", name).strip()[-120:] or "video.mp4"
        k = kind(name)
        if not k:
            raise Cant("I can't open that kind of file. Videos, sounds, pictures and .srt captions work.")
        i = info(path) if k in ("video", "sound") else {}
        if k == "video" and not i["video"]:
            k = "sound"
        f = {"id": secrets.token_hex(8), "who": who, "name": name, "kind": k, "size": os.path.getsize(path), "info": i, "made": made, "time": time.time()}
        f["path"] = os.path.join(self.root, f["id"] + "." + name.rsplit(".", 1)[-1].lower())
        os.replace(path, f["path"])
        with self.lock:
            self.files[f["id"]] = f
        return f

    def mine(self, who, fid):
        f = self.files.get(str(fid))
        return f if f and f["who"] == who else None

    def remove(self, who, fid):
        f = self.mine(who, fid)
        if f:
            with self.lock:
                self.files.pop(f["id"], None)
            try:
                os.remove(f["path"])
            except OSError:
                pass

    def start(self, who, tool, ids, options):
        files = [self.mine(who, i) for i in ids]
        if not all(files):
            raise Cant("One of those files isn't here any more. Add it again.")
        if tool not in TOOLS:
            raise Cant("There's no tool like that.")
        if len([1 for x in self.jobs.values() if x["who"] == who and x["state"] in ("waiting", "working")]) >= 10:
            raise Cant("10 jobs are waiting already.")
        x = {"id": secrets.token_hex(8), "who": who, "tool": tool, "name": TOOLS[tool][2], "of": files[0]["name"], "files": files, "options": options if isinstance(options, dict) else {}, "state": "waiting", "share": 0, "note": "Waiting", "job": None, "time": time.time()}
        with self.lock:
            self.jobs[x["id"]] = x
        self.line.put(x)
        return x

    def stop(self, who, jid):
        x = self.jobs.get(str(jid))
        if x and x["who"] == who and x["state"] in ("waiting", "working"):
            x["state"], x["note"] = "stopped", "Stopped"
            if x["job"]:
                x["job"].stopped = True
                if x["job"].process and x["job"].process.poll() is None:
                    x["job"].process.kill()

    def work(self):
        while True:
            x = self.line.get()
            if x["state"] != "waiting":
                continue
            x["state"] = "working"
            folder = os.path.join(self.root, "job-" + x["id"])
            os.makedirs(folder, exist_ok=True)

            def tell(share, note):
                x["share"], x["note"] = round(share, 3), note
            try:
                made = do(folder, x["tool"], x["files"], x["options"], tell, lambda job: x.update(job=job))
                if x["state"] == "stopped":
                    continue
                out = [self.add(x["who"], name, path, True)["id"] for path, name in made]
                x.update(state="done", share=1, note="Done", made=out)
            except Cant as e:
                x.update(state="stopped" if str(e) == "Stopped." else "failed", note=str(e))
            except Exception as e:
                x.update(state="failed", note="That didn't work: %s" % str(e)[-250:])
            finally:
                x["job"] = None
                shutil.rmtree(folder, ignore_errors=True)

    def list(self, who):
        show = lambda f: {k: f[k] for k in ("id", "name", "kind", "size", "info", "made")}
        with self.lock:
            return {"files": [show(f) for f in sorted(self.files.values(), key=lambda f: -f["time"]) if f["who"] == who],
                    "jobs": [{k: x[k] for k in ("id", "tool", "name", "of", "state", "share", "note")} for x in sorted(self.jobs.values(), key=lambda x: -x["time"]) if x["who"] == who][:12]}


SPEC = [{"id": k, "group": t[1], "name": t[2], "about": t[3], "files": t[5], "fields": t[6]} for k, t in TOOLS.items()]


def install(server, send, here):
    H = server.Handler
    get, post = H.do_GET, H.do_POST
    shelf = Shelf(os.path.join(server.DATA, "video"))
    server.video_shelf = shelf

    def who(self):
        s = self._who()
        return s and s["aid"]

    def give(self, f, download):
        """A file, or the part of it that the player asks for."""
        size = os.path.getsize(f["path"])
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        a, b = 0, size - 1
        if m and (m[1] or m[2]):
            a, b = (int(m[1]), min(size - 1, int(m[2]) if m[2] else size - 1)) if m[1] else (max(0, size - int(m[2])), size - 1)
            if a > b:
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % size)
                self.send_header("Content-Length", "0")
                return self.end_headers()
        self.send_response(206 if m else 200)
        self.send_header("Content-Type", TYPES.get(f["path"].rsplit(".", 1)[-1], "application/octet-stream"))
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "private, no-store")
        if m:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (a, b, size))
        if download:
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(f["name"]))
        self.end_headers()
        with open(f["path"], "rb") as r:
            r.seek(a)
            left = b - a + 1
            while left:
                part = r.read(min(1 << 20, left))
                if not part:
                    break
                try:
                    self.wfile.write(part)
                except OSError:                                  # (the player closed, or jumped to another part)
                    return None
                left -= len(part)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/video":
            with open(os.path.join(here, "skin", "video.html"), "rb") as f:
                return send(self, 200, f.read(), "text/html; charset=utf-8")
        if u.path == "/skin/video.js":
            with open(os.path.join(here, "skin", "video.js"), "rb") as f:
                return send(self, 200, f.read(), "text/javascript; charset=utf-8")
        if u.path == "/video/api":
            me = who(self)
            return send(self, 200, {**shelf.list(me), "tools": SPEC}) if me else send(self, 401, {"error": "Open Akshaj Chatbot first, and sign in or go on as a guest."})
        if u.path == "/video/file":
            q = dict(urllib.parse.parse_qsl(u.query))
            f = who(self) and shelf.mine(who(self), q.get("id"))
            return give(self, f, "download" in q) if f else send(self, 404, {"error": "That file isn't here any more."})
        return get(self)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path not in ("/video/api", "/video/add"):
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)

        def no(code, text):
            left = n if n <= 50_000_000 else 0                   # (a small one is read anyway, or the browser misses the answer)
            while left > 0 and (got := self.rfile.read(min(1 << 20, left))):
                left -= len(got)
            self.close_connection = True
            return send(self, code, {"error": text})
        if self.headers.get("Origin", "http://" + host) != "http://" + host or self.headers.get("X-Video") != "1":
            return no(403, "That request came from another website.")
        me = who(self)
        if not me:
            return no(401, "Open Akshaj Chatbot first, and sign in or go on as a guest.")
        try:
            if u.path == "/video/add":
                name = urllib.parse.unquote(self.headers.get("X-File-Name") or "")
                if not kind(name):
                    return no(400, "I can't open that kind of file. Videos, sounds, pictures and .srt captions work.")
                if not 0 < n <= MOST:
                    return no(413, "Files can be up to 8 GB." if n else "That file is empty.")
                if shutil.disk_usage(shelf.root).free < n + 1e9:
                    return no(507, "There isn't enough free space on your disk for that file.")
                part = os.path.join(shelf.root, "new-%s.%s" % (secrets.token_hex(6), name.rsplit(".", 1)[-1].lower()))
                try:
                    left = n
                    with open(part, "wb") as f:
                        while left:
                            got = self.rfile.read(min(1 << 20, left))
                            if not got:
                                self.close_connection = True
                                return send(self, 400, {"error": "The file stopped halfway. Try again."})
                            f.write(got)
                            left -= len(got)
                    f = shelf.add(me, name, part)
                finally:
                    if os.path.exists(part):
                        os.remove(part)
                return send(self, 200, {"id": f["id"], **shelf.list(me)})
            b = json.loads(self.rfile.read(min(100_000, n)) or b"{}")
            act = b.get("action")
            if act == "run":
                shelf.start(me, str(b.get("tool")), [str(x) for x in b.get("files") or []][:20], b.get("options"))
            elif act == "stop":
                shelf.stop(me, b.get("id"))
            elif act == "hide":
                x = shelf.jobs.get(str(b.get("id")))
                if x and x["who"] == me and x["state"] not in ("waiting", "working"):
                    shelf.jobs.pop(x["id"], None)
            elif act == "remove":
                shelf.remove(me, b.get("id"))
            return send(self, 200, shelf.list(me))
        except Cant as e:
            return send(self, 400, {"error": str(e)})
        except Exception as e:
            return send(self, 400, {"error": "That didn't work: %s" % str(e)[-200:]})
    H.do_GET, H.do_POST = do_GET, do_POST
