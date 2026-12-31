"""Extra features 66 to 80: exact numbers for making videos, and the way to the Video page from a chat."""
import datetime
import math
import re

from workshop import I, N, f, g, say

SIZE = {"kb": 1e3, "mb": 1e6, "gb": 1e9, "tb": 1e12}
T = r"(\d+(?::\d{2}){1,2}(?:\.\d+)?)"


def clock(s):
    s = int(round(s))
    return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 else "%d:%02d" % (s // 60, s % 60)


def spoken(s):
    if s < 90:
        return "%s seconds" % g(s)
    h, m = int(s // 3600), s % 3600 / 60
    return ("%d hour%s %d min" % (h, "" if h == 1 else "s", round(m)) if h else "%s minutes" % g(m)) if round(m) < 60 else "%d hours" % (h + 1)


def sec(t):
    out = 0.0
    for p in t.split(":"):
        out = out * 60 + float(p)
    return out


def length(q):
    """A length of time: 1:30, 10 minutes, 1 hour 20 min, 45 s."""
    m = re.search(r"(?<![\d:])" + T, q)
    if m:
        return sec(m[1])
    got = [(f(a), b[0].lower()) for a, b in re.findall(N + r"[ -]*(hours?|hrs?|h|minutes?|mins?|min|seconds?|secs?|s)\b", q, I)]
    return sum(a * {"h": 3600, "m": 60, "s": 1}[b] for a, b in got) or None


def bits(q):
    m = re.search(N + r"\s*([kKmMgG])(?:bps|bit/?s|bits? (?:per|a) second|b/s)\b", q)
    return f(m[1]) * {"k": 1e3, "m": 1e6, "g": 1e9}[m[2].lower()] if m else None


def size(q):
    m = re.search(N + r"\s*([KMGT]B)\b", q, I)
    return f(m[1]) * SIZE[m[2].lower()] if m else None


def human(b):
    return next("%s %s" % (g(b / v), k.upper()) for k, v in reversed(list(SIZE.items())) if b >= v * 0.9995 or k == "kb")


def fps(q):
    return [f(x) for x in re.findall(N + r"[ -]*(?:fps|frames (?:per|a) second)\b", q, I)]


def file_size(q):
    r, t = bits(q), length(q)
    if r and t and not size(q) and re.search(r"\b(?:how (?:big|large)|size|space|MB|GB)\b", q, I):
        return say("About **%s**" % human(r * t / 8), "%s Mbps \u00d7 %d seconds \u00f7 8 bits in a byte" % (g(r / 1e6), t))


def bitrate(q):
    b, t = size(q), length(q)
    if b and t and not bits(q) and re.search(r"\bbit ?rate\b", q, I):
        r = b * 8 / t
        return say("Use **%s Mbps** in total" % g(r / 1e6), "%s \u00d7 8 \u00f7 %d seconds" % (human(b), t), "Leave about 0.2 Mbps of that for the sound, and go a little lower to be safe", "The Video page can do it for you: **Make it smaller**")


def upload(q):
    b, r = size(q), bits(q)
    if b and r and re.search(r"\b(?:upload|download|send|transfer)", q, I):
        t = b * 8 / r
        return say("About **%s**" % spoken(t), "%s \u00d7 8 \u00f7 %s Mbps" % (human(b), g(r / 1e6)), "Real internet is often slower than that, so plan for %s" % spoken(t * 1.3))


def card(q):
    b, r = size(q), bits(q)
    if b and r and re.search(r"\b(?:card|record|fit|drive|disk|footage|ssd)\b", q, I):
        return say("About **%s** of video" % spoken(b * 8 * 0.93 / r), "%s \u00d7 8 \u00f7 %s Mbps, minus 7%% that the card keeps for itself" % (human(b), g(r / 1e6)))


def frame_count(q):
    r, t = fps(q), length(q)
    if len(r) == 1 and t and re.search(r"\bhow many frames\b|\bframes (?:in|is|are)\b|\bin frames\b", q, I):
        return say("**%s frames**" % "{:,}".format(round(r[0] * t)), "%s seconds \u00d7 %s frames a second" % (g(t, 5), g(r[0], 5)))
    m = re.search(r"\b(\d[\d,]*)\s+frames\b(?!\s+(?:per|a)\b)", q, I)
    if m and len(r) == 1 and re.search(r"\bhow long\b|\bseconds\b|\btime\b", q, I):
        return say("**%s**" % spoken(f(m[1]) / r[0]), "%s frames \u00f7 %s frames a second" % (m[1], g(r[0], 5)))


def slow_motion(q):
    r = fps(q)
    if len(r) != 2 and re.search(r"\bslow[ -]?mo", q, I):
        m = re.search(N + r"\s*(?:fps)?\s*(?:to|at|in|on|played at|into|in an?)\s+(?:an?\s+)?" + N + r"\s*fps", q, I)
        r = [f(m[1]), f(m[2])] if m else r
    if len(r) != 2 or not re.search(r"\bslow", q, I) or min(r) <= 0:
        return None
    a, b = max(r), min(r)
    return say("It's **%s times slower** (%s%% speed)" % (g(a / b), g(100 * b / a)), "%s \u00f7 %s frames a second" % (g(a), g(b)), "1 second of action lasts %s seconds" % g(a / b))


def timelapse(q):
    if not re.search(r"\btime-?\s?lapse\b", q, I):
        return None
    got = [(f(a) * {"h": 3600, "m": 60, "s": 1}[b[0].lower()], m) for m in re.finditer(N + r"[ -]*(hours?|hrs?|h|minutes?|mins?|min|seconds?|secs?|s)\b", q, I) for a, b in [(m[1], m[2])]]
    r = (fps(q) or [30])[0]
    if len(got) != 2 or got[0][0] == got[1][0]:
        return None
    real, film = max(x for x, _ in got), min(x for x, _ in got)
    shots = film * r
    return say("Take a picture every **%s seconds**" % g(real / shots), "%s seconds of video at %s frames a second is %d pictures" % (g(film), g(r), round(shots)), "%s of real time \u00f7 %d pictures" % (spoken(real), round(shots)), "It plays %s times faster than real life" % g(real / film))


def shape(q):
    m = re.search(r"\b(\d{2,5})\s*(?:x|\u00d7|by)\s*(\d{2,5})\b", q, I)
    if not m:
        return None
    w, h = int(m[1]), int(m[2])
    r = re.search(r"\b(\d{1,2})\s*:\s*(\d{1,2})\b", q)
    if re.search(r"\bcrop\b", q, I) and (r or re.search(r"\bshorts?\b|\bvertical\b|\bsquare\b|\breels?\b|\btiktok\b", q, I)):
        a, b = (int(r[1]), int(r[2])) if r else (1, 1) if re.search(r"\bsquare\b", q, I) else (9, 16)
        if not a or not b:
            return None
        cw, ch = (w, w * b / a) if w * b / a <= h else (h * a / b, h)
        cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
        return say("Crop it to **%d \u00d7 %d**" % (cw, ch), "Start at x = %d and y = %d to keep the middle" % ((w - cw) // 2, (h - ch) // 2), "You lose %d%% of the picture" % round(100 - 100 * cw * ch / (w * h)))
    new = re.search(r"\b(?:to|be|is|at)\s+(\d{2,5})\s*(?:px|pixels)?\s*(wide|tall|high|width|height)\b", q, I)
    if new:
        n = int(new[1])
        a = (n, n * h / w) if new[2].lower() in ("wide", "width") else (n * w / h, n)
        return say("**%d \u00d7 %d**" % (round(a[0] / 2) * 2, round(a[1] / 2) * 2), "The shape stays the same, and both numbers are even, which video needs")
    if re.search(r"\b(?:aspect ratio|shape|ratio)\b", q, I):
        k = math.gcd(w, h)
        near = min(((16, 9), (9, 16), (4, 3), (1, 1), (21, 9), (3, 2), (4, 5), (2, 1)), key=lambda p: abs(p[0] / p[1] - w / h))
        exact = (w // k, h // k)
        return say("It's **%d:%d**" % exact if exact[0] <= 32 else "It's about **%d:%d**" % near, "%d \u00f7 %d = %s" % (w, h, g(w / h, 4)), *(["YouTube videos are 16:9, and Shorts are 9:16"]))


def shutter(q):
    r = fps(q)
    if len(r) == 1 and re.search(r"\bshutter\b", q, I) and re.search(r"\b(?:what|which|best|should|speed for)\b", q, I):
        n = min((30, 50, 60, 100, 125, 200, 250, 500, 1000), key=lambda x: abs(x - 2 * r[0]))
        return say("Use **1/%d**" % n, "The usual rule: twice the frame rate (1/%s), so moving things blur like they do to your eyes" % g(2 * r[0]), "Under lights that flicker, use 1/60 or 1/120 in America, and 1/50 or 1/100 in Europe")


def timecodes(q):
    m = re.search(r"(?<![\d:])" + T + r"\s*(\+|\u2212|-|plus|minus)\s*" + T, q, I) or re.search(r"\bbetween\s+" + T + r"()\s+and\s+" + T, q, I)
    if not m:
        return None
    a, b = sec(m[1]), sec(m[3])
    if m[2].lower() in ("+", "plus"):
        return say("**%s**" % clock(a + b), "%s seconds + %s seconds" % (g(a, 6), g(b, 6)))
    return say("**%s**" % clock(abs(a - b)), "%s seconds \u2212 %s seconds" % (g(max(a, b), 6), g(min(a, b), 6)))


def rates(q):
    v = re.search(r"\b(\d[\d,]*)\s+(?:clicks|views)\b", q, I)
    i = re.search(r"\b(\d[\d,]*)\s+impressions\b", q, I)
    if v and i and f(i[1]):
        p = 100 * f(v[1]) / f(i[1])
        if p <= 100:
            return say("The click-through rate is **%s%%**" % g(p), "%s \u00f7 %s \u00d7 100" % (v[1], i[1]), "YouTube says half of all channels and videos are between 2% and 10%")


def retention(q):
    if not re.search(r"\b(?:watch(?:ed)?|view(?:ed)?|retention|average view duration)\b", q, I) or not re.search(r"\bpercent(?:age)?\b|%|\bretention\b", q, I):
        return None
    t = [sec(x) for x in re.findall(r"(?<![\d:])" + T, q)]
    if len(t) == 2 and max(t) > 0:
        return say("People watch **%s%%** of it on average" % g(100 * min(t) / max(t)), "%s \u00f7 %s" % (clock(min(t)), clock(max(t))))


def reach(q):
    m = re.search(r"\b(?:have|at|from|with)\s+(\d[\d,]*)\s+(?:subs(?:cribers)?|followers)\b.*?\b(\d[\d,]*)\s+(?:new\s+)?(?:(?:subs(?:cribers)?|followers)\s+)?(?:a|per|each|every)\s+(day|week|month)\b", q, I)
    goal = m and re.search(r"\b(?:reach|get to|hit|until|to)\s+(\d[\d,]*)\b", q[m.end():], I)
    if not goal:
        return None
    a, k, b = f(m[1]), f(m[2]) / {"day": 1, "week": 7, "month": 30.44}[m[3].lower()], f(goal[1])
    if b <= a or k <= 0:
        return None
    d = math.ceil((b - a) / k)
    if d > 36500:
        return None
    when = datetime.date.today() + datetime.timedelta(days=d)
    return say("In **%s days**, around **%s**" % ("{:,}".format(d), when.strftime("%B ") + "%d, %d" % (when.day, when.year)), "%s more, at %s a day" % ("{:,}".format(int(b - a)), g(k)), "That's if it keeps going at the same speed. Channels usually don't grow in a straight line")


# ---------------------------------------------------------------- text for YouTube
def title_check(q):
    m = re.search(r"\bcheck (?:my|this) (?:youtube |video )?title\s*:\s*(.+)$", q, I | re.S)
    if not m:
        return None
    t = " ".join(m[1].split())
    notes = ["It's %d characters. YouTube allows 100, and usually shows about the first 60" % len(t)]
    if len(t) > 60:
        notes.append("People may only see: %s\u2026" % t[:60].rsplit(" ", 1)[0])
    caps = [w for w in re.findall(r"[A-Za-z]{4,}", t) if w.isupper()]
    if len(caps) > 2:
        notes.append("%d words are in capitals. One is enough to stand out" % len(caps))
    if re.search(r"[!?]{2,}", t):
        notes.append("One ! or ? is enough")
    if re.search(r"[<>]", t):
        notes.append("YouTube doesn't allow < or > in titles")
    return say("**Too long**: cut %d characters" % (len(t) - 100) if len(t) > 100 else "**It fits**" if len(t) <= 60 else "**It's allowed, but the end may be cut off**", *notes)


def tags_check(q):
    m = re.search(r"\bcheck (?:my|these) (?:youtube |video )?tags\s*:\s*(.+)$", q, I | re.S)
    if not m:
        return None
    tags = [" ".join(t.split()).lstrip("#") for t in re.split(r"[,\n]", m[1]) if t.strip()]
    seen = list(dict.fromkeys(t.lower() for t in tags))
    n = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1)      # (YouTube puts quotes around tags with spaces, and counts them)
    return say("**%d tags, %d of 500 characters**%s" % (len(tags), n, "" if n <= 500 else ": too long, so take some out"), *(["%d %s there twice" % (len(tags) - len(seen), "is" if len(tags) - len(seen) == 1 else "are")] if len(seen) < len(tags) else []), "Tags only help a little. The title, the thumbnail and the video matter much more")


def chapters(q):
    m = re.search(r"\b(?:check (?:my|these) (?:youtube )?chapters|(?:make|format) (?:youtube )?chapters(?: from this)?)\s*:?\s*(.+)$", q, I | re.S)
    if not m:
        return None
    rows = [(sec(t), " ".join(n.split()).strip(" -\u2013\u2014:,")) for t, n in re.findall(r"(?<![\d:])(\d{1,2}(?::\d{2}){1,2})\s*[-\u2013\u2014:]?\s*(.*?)(?=[\s,;]*(?<![\d:])\d{1,2}:\d{2}|$)", m[1], re.S)]
    if not rows:
        return None
    fixed, notes = sorted(rows), []
    if fixed != rows:
        notes.append("I put them in order")
    if fixed[0][0] != 0:
        notes.append("The first one has to be at 0:00, so I added it")
        fixed.insert(0, (0.0, "Intro"))
    short = [clock(a[0]) for a, b in zip(fixed, fixed[1:]) if b[0] - a[0] < 10]
    if short:
        notes.append("Each one has to be at least 10 seconds. Too short: %s" % ", ".join(short))
    if len(fixed) < 3:
        notes.append("YouTube needs at least 3 chapters, and there %s %d" % ("is" if len(fixed) == 1 else "are", len(fixed)))
    if any(not n for _, n in fixed):
        notes.append("Some have no name")
    return say("%s\n\n```text\n%s\n```" % ("**Ready to paste into the description:**" if not short and len(fixed) >= 3 else "**Not ready yet:**", "\n".join("%s %s" % (clock(t), n or "(name)") for t, n in fixed)), *notes)


# ---------------------------------------------------------------- to the Video page
EDIT = (("silences", r"silences?|pauses|dead air|quiet parts"), ("burn", r"captions? (?:in|on|into|onto)|burn"), ("captions", r"captions?|subtitles?|srt"), ("vertical", r"vertical|shorts?\b|9:16|reels?|tiktok"), ("green", r"green ?screen|chroma"), ("facecam", r"face ?cam|face camera|picture in picture"), ("smaller", r"smaller|compress|shrink|reduce"),
        ("denoise", r"noise|hiss|hum"), ("loudness", r"loudness|even out|normali[sz]e"), ("music", r"music"), ("steady", r"shak\w+|stabili[sz]e|steady"), ("backwards", r"backwards?|reverse"), ("gif", r"gif"), ("frames", r"thumbnail pictures?|sharp frames?"), ("to_mp3", r"mp3|only the (?:sound|audio)|extract (?:the )?(?:audio|sound)"), ("mute", r"mute|remove (?:the )?(?:sound|audio)"),
        ("speed", r"speed up|slow down|faster|slower"), ("join", r"join|merge|combine|put together"), ("split", r"split"), ("trim", r"trim|cut"), ("fade", r"fade"), ("title", r"title|text (?:on|over)"), ("mark", r"logo|watermark"), ("turn", r"rotate|turn|mirror|flip"), ("resize", r"resize|resolution|1080p|720p"), ("to_mp4", r"mp4|convert"), ("volume", r"louder|quieter|volume"))
ASKS = re.compile(r"^\s*(?:please\s+)?(?:can you\s+|could you\s+|i want to\s+|i need to\s+|help me\s+)?(?:cut|trim|remove|take|make|add|put|write|join|merge|combine|split|speed|slow|reverse|play|turn|rotate|flip|mirror|stabili[sz]e|steady|compress|shrink|convert|extract|mute|fade|resize|normali[sz]e|even|clean|burn|get|edit|reduce|change|crop)\b.*\b(?:my|this|these|the|a) (?:\w+ ){0,2}(?:video|clip|recording|footage|vlog)s?\b", I)
IDEAS = re.compile(r"\b(?:script|ideas?|idea for|title for|titles for|description|tags|about|slideshow|storyboard|channel)\b", I)


def edit(q):
    if not ASKS.search(q) or IDEAS.search(q) or len(q) > 200 or re.search(r"https?://", q):
        return None
    import server
    import video
    t = next((k for k, rx in EDIT if re.search(r"\b(?:%s)" % rx, q, I)), None)
    if not t and not re.search(r"\bedit\b", q, I):
        return None
    page = "http://localhost:%d/video" % server.PORT
    return say("I can do that on the [Video page](%s%s)%s. Drop your video in, and I'll make a new file. Yours stays as it is, and it never leaves this computer." % (page, "?tool=" + t if t else "", ", with **%s**" % video.TOOLS[t][2] if t else ""))


TOOLS = [title_check, tags_check, chapters, edit, file_size, bitrate, card, upload, frame_count, slow_motion, timelapse, shape, shutter, retention, timecodes, rates, reach]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 3000 or "```" in q:
        return None
    for t in TOOLS if len(q) <= 400 else TOOLS[:3]:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError):
            r = None
        if r:
            return r
    return None
