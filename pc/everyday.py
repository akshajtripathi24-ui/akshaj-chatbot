"""More ways to ask for the everyday tools. The Pi's exact helpers each know a few phrases, and miss close ones."""
import re

RUN = r"^\s*(?:please\s+)?(?:can you\s+)?"
SAY = [   # (what you might say, what the helper understands)
    (re.compile(RUN + r"(run|execute|test)\s+(?:this|it)(?:\s+for me)?\s*:?\s*(?=```)", re.I), "run this code:\n"),
    (re.compile(RUN + r"(?:format|tidy(?: up)?|clean up)\s+(?:this|it|my code)\s*:?\s*(?=```)", re.I), "format this code:\n"),
    (re.compile(RUN + r"(?:plot|graph|draw)\s+(?:the (?:graph|function) (?:of )?)?(?:y\s*=\s*|f\(x\)\s*=\s*)?(?=[-\d(]*\s*(?:x\b|sin|cos|tan|sqrt|log|exp|abs))", re.I), "graph y = "),
    (re.compile(r"^.*?\b(?:color|colour)s?(?:\s+(?:code|bands?))+\b.*?\b(\d+(?:\.\d+)?\s*[kKM]?)(?:\s*(?:ohms?|\u03a9))?\s+resistors?.*$", re.I), r"what are the color bands of a \1 resistor"),
    (re.compile(r"^\W*(\d+(?:\.\d+)?\s*[kKM]?)(?:\s*(?:ohms?|\u03a9))?\s+resistor\s+(?:color|colour)s?(?:\s+(?:code|bands?))*\W*$", re.I), r"what are the color bands of a \1 resistor"),
    (re.compile(RUN + r"(?:play|give me|generate|hear)\s+(?:me\s+)?(?:an?\s+)?(\d+)\s*hz\b(?:\s+(?:tone|sound|note))?(.*)$", re.I), r"make a \1 Hz tone\2"),
    (re.compile(r"^\W*is\s+it\s+always\s+true\s+that\s+(.+?)\s+is\s+(\w+)\W*$", re.I), r"is \1 always \2?"),
    (re.compile(r"^\W*(?:how many words(?: are)?(?: in| does)?(?: this)?|word count(?: of| for)?|count the words in)\s*:\s*(.+?)\s*$", re.I | re.S), r'how many words are in "\1"?'),
    (re.compile(r"^\W*compare\s+(-?\d[\d./]*)\s+(?:and|to|with|vs\.?)\s+(-?\d[\d./]*\d|\d)\W*$", re.I), r"which is bigger, \1 or \2?"),
]
FRACTIONS = re.compile(r"^\W*(?:compare|(?:which|what)(?: one)? is (?:bigger|larger|greater|smaller|less),?:?|is)\s+(-?\d+/\d+|-?\d+(?:\.\d+)?)\s*(?:,?\s*(?:and|to|with|or|vs\.?)|,|(?:bigger|larger|greater|smaller|less) than)\s+(-?\d+/\d+|-?\d+(?:\.\d+)?)\W*$", re.I)
WIFI = re.compile(r"\bqr\s*code\b.*\bwi-?fi\b", re.I)
REMIND = re.compile(r"^\s*(?:please\s+)?(?:can you\s+|could you\s+)?(?:set (?:a|me a) reminder|remind me)\b", re.I)
TIME = r"(?:\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.)|\d{1,2}:\d{2}|noon|midnight)"
DAY = r"(?:today|tomorrow|tonight)"
CANT_REMIND = ("I haven't set that reminder. I can do one for today or tomorrow, like **remind me tomorrow at 5 pm to charge the robot**, or a repeating one, like "
               "**every weekday at 7 am remind me to pack my bag**. For another day, ask for a calendar file: **make a calendar file for robotics club on January 8 at 4 pm**.")


def reminder(q, now):
    """"Remind me to charge the robot tomorrow at 5pm" in the one order that the Pi understands."""
    q = re.sub(r"^\s*(?:please\s+)?(?:can you\s+|could you\s+)?(?:set (?:a|me a) reminder|remind me)\s*", "", q.strip().rstrip(".!?"), flags=re.I)
    soon = re.search(r"\bin\s+(an?|\d+)\s*(minutes?|mins?|hours?|hrs?)\b", q, re.I)
    if soon:
        import datetime
        n = 1 if soon[1].lower().startswith("a") else int(soon[1])
        t = now + datetime.timedelta(minutes=n * (60 if soon[2][0] in "hH" else 1))
        if (t.date() - now.date()).days > 1:
            return None
        day, clock, rest = "tomorrow" if t.date() > now.date() else "today", t.strftime("%H:%M"), q[:soon.start()] + " " + q[soon.end():]
    else:
        at = re.search(r"\b(?:at\s+)?(%s)" % TIME, q, re.I)
        if not at:
            return None
        rest = q[:at.start()] + " " + q[at.end():]
        d = re.search(r"\b%s\b" % DAY, rest, re.I)
        if re.search(r"\b(?:on\s+)?(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|\bnext\b|\bevery\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d", rest, re.I):
            return None
        day = "tomorrow" if d and d[0].lower() == "tomorrow" else "today" if d else ""
        rest, clock = rest[:d.start()] + " " + rest[d.end():] if d else rest, {"noon": "12:00 pm", "midnight": "12:00 am"}.get(at[1].lower(), at[1])
    task = re.sub(r"^(?:to|that|about|for)\s+", "", " ".join(rest.split()).strip(" ,"), flags=re.I)
    return "remind me %s at %s to %s" % (day, clock, task) if len(task) > 1 else None


def wifi_code(q):
    """A QR code that joins a phone to the Wi-Fi: it needs the network's name and password."""
    m = re.search(r"\b(?:named?|called|network|ssid)\s*(?:is\s*)?:?\s*[\"\u201c]?(.+?)[\"\u201d]?\s*,?\s*(?:and\s+|with\s+)?(?:the\s+)?(?:password|passcode|key)\s*(?:is\s*)?:?\s*[\"\u201c]?(.+?)[\"\u201d]?\s*$", q, re.I)
    if not m:
        return None
    safe = lambda t: re.sub(r'([\\;,:"])', r"\\\1", t)
    return "WIFI:T:WPA;S:%s;P:%s;;" % (safe(m[1]), safe(m[2]))


def fractions(q):
    m = FRACTIONS.match(q)
    if not m or "/" not in m[1] + m[2]:
        return None
    from fractions import Fraction
    try:
        a, b = Fraction(m[1]), Fraction(m[2])
    except ZeroDivisionError:
        return None
    if a == b:
        return {"kind": "fractions", "text": "%s and %s are equal" % (m[1], m[2]), "steps": []}
    d = a.denominator * b.denominator
    return {"kind": "fractions", "text": "%s is bigger than %s" % ((m[1], m[2]) if a > b else (m[2], m[1])),
            "steps": ["Over the same bottom number: %s = %d/%d and %s = %d/%d" % (m[1], a * d, d, m[2], b * d, d)]}


TOPICS = re.compile(r"^(.*?\b(?:study|revision)\b.*?\b(?:test|exam|quiz|final|midterm)s?\b[^:]*?)\s+(?:about|covering|on (?=[a-z]+(?: and |, )))\s*([^:]+?)\s*[.!]?$", re.I)


def study(q):
    """"A study plan for a math test on January 15 about algebra and geometry": the topics are what comes after "about"."""
    m = TOPICS.match(q or "")
    return "%s: %s" % (m[1], re.sub(r",?\s+and\s+", ", ", m[2])) if m else q


def install():
    import datetime
    import assist
    import makefiles
    import mathengine
    import moretools
    import studytools
    import tools
    moretools.DIRECT.add("fractions")                            # (shown exactly as it is, not put into words by the AI)
    problem, find, schedule, plan = mathengine.find_problem, tools.find, assist.schedule, studytools.plan

    def again(q):
        for rx, to in SAY:
            new = rx.sub(to, q or "", count=1)
            if new != q:
                return new
        return None

    def find_problem(q, *a, **kw):
        if "```" in (q or "") or re.match(r"\s*(?:graph|plot)\b", q or "", re.I):       # code isn't an equation, and a graph is a picture
            return None
        p = problem(q, *a, **kw)
        if p and p[0] == "arithmetic" and re.search(r"\b[a-z]\s*(?:\^|\u00b2)|\d\s*[xyzn]\b", q or ""):          # "2 + 3" isn't the answer to anything about x^2 + 3x + 5
            return None
        return None if p and "math I can read" in str(p[2]) else p                       # (it showed "that isn't math I can read" as a checked answer)

    def found(q, *a, **kw):
        if WIFI.search(q or "") and "WIFI:" not in q:
            code = wifi_code(q)
            if not code:
                return {"kind": "qr", "steps": [], "text": "Tell me the network's name and password, like: **make a QR code for the wifi named Robot Lab with password bolts123**. Anyone who scans it can join, so only share it with people you'd give the password to."}
            r = find("make a qr code for " + code, *a, **kw)
            return r and {**r, "text": "Scan this with a phone's camera to join the Wi-Fi. Anyone who scans it can join."}
        exact = fractions(q or "")
        if exact:
            return exact
        new = again(q)
        return (find(new, *a, **kw) if new else None) or find(q, *a, **kw)

    def sched(q):
        s = schedule(q)
        if s or not REMIND.match(q or ""):
            return s
        new = reminder(q, datetime.datetime.now())
        return schedule(" ".join(new.split())) if new else None

    def planned(q, *a, **kw):
        p = plan(study(q), *a, **kw)
        if p or not REMIND.match(q or "") or sched(q):
            return p
        return {"ask": CANT_REMIND}                              # (or the AI says "Sure, I'll remind you", and never does)
    mathengine.find_problem, tools.find, assist.schedule, studytools.plan = find_problem, found, sched, planned
    make = makefiles.make

    def named(kind, md, title="Akshaj Chatbot", *a, **kw):       # "a slide deck about Mars" is a deck called "Mars", not "Deck about Mars"
        t = re.sub(r"^(?:slide\s+)?(?:deck|slides?|slideshow|presentation|sheet|spreadsheet|table|document|doc|file|pdf|report|page)\s+(?:about|of|on|for|with)\s+(?:my\s+|the\s+)?", "", title or "", flags=re.I)
        return make(kind, md, t[:1].upper() + t[1:] if t else title, *a, **kw)
    makefiles.make = named
