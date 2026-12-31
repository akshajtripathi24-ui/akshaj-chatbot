"""Times the plain facts have to come first.

- The AI put a number in its answer that no source has, was told so, and did it again. The answer stayed, with a small
  warning. Now the source's own sentences are shown in its place.
- The AI model broke in the middle. The first three sentences of the article were quoted, even if the question was "how
  tall?" and the height came later. Now it's the sentences that fit the question.
- An answer with a made-up quote still said "checked", because its numbers were right.
- In a how-to guide, "Drill a hole of 32 mm." was dropped as a broken sentence, because it has no "is" or "has".
- "Which is taller, Mount Everest or K2?" read only one article. Now it reads both.
- "How long ago was July 20, 1969?" was left to the AI. Python knows."""
import datetime
import re

KINDS = [(r"\bhow (?:tall|high|deep|long|big|far|wide|heavy|old|fast|many|much)\b", r"\d"), (r"\b(?:when|what year|which year|what date)\b", r"\b\d{3,4}\b"), (r"\bwho\b", r"\b(?:by|was|is)\s+[A-Z]")]


def plain(question, text, most=2):
    """The sentences that fit the question best, in the order they have in the source."""
    import chat
    words = chat.content_words(question)
    want = [b for a, b in KINDS if re.search(a, question, re.I)]
    # (the first bit is often Wikipedia's one-line description, "Mount Everest: Mountain in Asia.")
    rows = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])|\n+", text or "") if len(s.strip()) > 12]
    score = lambda s: len(words & chat.content_words(s)) + 10 * any(re.search(p, s) for p in want) - (1 if re.match(r"[^.]{2,60}: [^.]{2,80}\.$", s) else 0)
    best = sorted(sorted(range(len(rows)), key=lambda i: (-score(rows[i]), i))[:most])
    return " ".join(rows[i] for i in best)


def in_file(answer, text):
    """Is this answer really in the file? Its numbers are (that was checked before), and here most of its words have to be too."""
    import chat
    said = chat.content_words(re.sub(r"```.*?```", " ", answer, flags=re.S))
    numbers = re.findall(r"\d+(?:[.,]\d+)*", re.sub(r"(?m)^\s*\d+[.)]\s|\[\d+\]", " ", answer))
    shared = len(said & chat.content_words(text))
    return shared >= (1 if numbers else 3) and shared >= (0.4 if numbers else 0.6) * len(said)


A, B = r"(?:the\s+)?([^,?]{2,40}?)", r"(?:the\s+)?([^,?]{2,40}?)"
PAIRS = [re.compile(p, re.I) for p in (
    r"^\s*(?:which|who|what)\b[^?]{2,60}?[,:]\s*" + A + r",?\s+or\s+" + B + r"\s*\??\s*$",
    r"^\s*(?:is|was|are|were|does|did)\s+" + A + r"\s+(?-i:(?:[a-z]+\s+){0,2})(?-i:[a-z]+er|(?:more|less)\s+[a-z]+|better|worse|farther|further)\s+than\s+" + B + r"\s*\??\s*$",
    r"\bdifferences?\s+between\s+" + A + r"\s+and\s+" + B + r"\s*\??\s*$",
    r"^\s*(?:please\s+)?compare\s+" + A + r"\s+(?:and|with|to|vs\.?|versus)\s+" + B + r"\s*[?.]?\s*$",
    r"^\s*" + A + r"\s+(?:vs\.?|versus)\s+" + B + r"\s*\??\s*$")]


def pair(question):
    """The two things a question compares, if both have a name: "Which is taller, Mount Everest or K2?" """
    for p in PAIRS:
        m = p.search(question or "")
        if m and all(re.search(r"[A-Z]", x) and len(x.split()) <= 5 for x in m.groups()):
            return [x.strip() for x in m.groups()]
    return None


def ago(q):
    """How long ago a date was, to the day."""
    from home import date
    from workshop import say
    if not re.search(r"^\s*how\s+(?:long|many\s+(?:days|weeks|months|years))\s+(?:ago\s+(?:was|is|were|did)|(?:has\s+it\s+been\s+)?since|is\s+it\s+since)\b", q, re.I):
        return None
    d, now = date(q), datetime.date.today()
    if not d or d >= now or not re.search(r"\b(?:1\d|20)\d\d\b", q):
        return None
    y = now.year - d.year - ((now.month, now.day) < (d.month, d.day))
    last = d.replace(year=d.year + y) if (d.month, d.day) != (2, 29) else datetime.date(d.year + y, 3, 1)
    m = (now.year - last.year) * 12 + now.month - last.month - (now.day < last.day)
    n = (now - d).days
    one = lambda k, w: "%d %s%s" % (k, w, "" if k == 1 else "s")
    long_ = " and ".join(one(k, w) for k, w in ((y, "year"), (m, "month")) if k)
    unit = (re.search(r"many\s+(days|weeks|months|years)", q, re.I) or [0, ""])[1].lower()
    first = {"weeks": "%s weeks" % "{:,}".format(n // 7), "months": "%s months" % "{:,}".format(12 * y + m), "years": one(y, "year")}.get(unit, "%s day%s" % ("{:,}".format(n), "" if n == 1 else "s"))
    return say("**%s**" % first + (", which is %s" % long_ if long_ and unit != "years" else ""), "From %s %d, %d until today" % (d.strftime("%B"), d.day, d.year))


def steps(text, most=1500):
    """The start of a how-to guide, whole sentences, in order."""
    text = re.sub(r"\n==+.*?==+\s*", "\n", text or "").strip()
    if len(text) <= most:
        return text
    cut = text[:most]
    return cut[:max(cut.rfind(". "), cut.rfind(".\n"), 200) + 1]


def install():
    import chat
    import lookup
    C = chat.Chat
    check, rescue = C._check, C._rescue

    def _check(self, entry, q, engine, looked, notes, hurry=False):
        stopped = check(self, entry, q, engine, looked, notes, hurry)
        if looked and entry.get("unchecked") and not engine and not stopped and entry.get("rechecked"):
            facts = plain(q, looked.get("text"))
            if facts:
                with self.lock:
                    entry["wrong"], entry["checked"] = entry["a"], "facts"
                    entry["a"] = facts
                    entry.pop("unchecked", None)
        return stopped

    def _rescue(self, chat_, msg, why):
        found = lookup.lookup
        q = msg.get("fixed") or msg.get("you") or ""

        def fitting(*a, **kw):
            got = found(*a, **kw)
            return {**got, "text": plain(q, got.get("text"), 3)} if got and got.get("text") else got
        lookup.lookup = fitting
        try:
            return rescue(self, chat_, msg, why)
        finally:
            lookup.lookup = found
    C._check, C._rescue = _check, _rescue
    topics, needs = lookup.topics, lookup.needs_lookup
    lookup.topics = lambda question, earlier="": pair(question) or topics(question, earlier)
    lookup.needs_lookup = lambda question, earlier="": bool(pair(question)) or needs(question, earlier)
    done = chat.finish

    def finish(entry, looked):
        done(entry, looked)
        if entry.get("bad_quotes") and entry.get("confidence") == "checked":
            entry["confidence"] = "unsure"
    chat.finish = finish
