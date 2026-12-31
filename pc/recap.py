""""What did we talk about last week?" The AI can't see other chats, so it looked for news about it. The list comes from your saved chats."""
import datetime
import re
import time

DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
WHEN = r"(today|yesterday|this week|last week|this month|last month|(?:on |last |on last )?(?:%s)|(?:in )?the (?:last|past) (?:\d{1,3} )?(?:days?|weeks?|month))" % "|".join(DAYS)
ASK = re.compile(r"^\s*(?:hey,?\s+|so,?\s+)?(?:(?:what (?:did|have) (?:we|i|you and i) (?:talk(?:ed)?|chat(?:ted)?|discuss(?:ed)?|ask(?:ed)?)(?: (?:to )?you)?(?: (?:about|with you about))?)|"
                 r"what (?:were|was) (?:we|i) (?:talking|chatting|asking)(?: you)? about|what did (?:we|i) (?:do|work on) (?:in here|here|with you)|(?:show|list|give)(?: me)? (?:my|our|the) chats(?: from)?)\s*%s\s*[?.!]*\s*$" % WHEN, re.I)


def span(words, now):
    """The first day, the day after the last one, and what to call it."""
    day, w = now.date(), re.sub(r"^(?:on |in )", "", words.lower())
    back = lambda n: day - datetime.timedelta(days=n)
    if w == "today":
        return day, back(-1), "today"
    if w == "yesterday":
        return back(1), day, "yesterday"
    monday = back(day.weekday())
    if w == "this week":
        return monday, back(-1), w
    if w == "last week":
        return monday - datetime.timedelta(days=7), monday, w
    first = day.replace(day=1)
    if w == "this month":
        return first, back(-1), w
    if w == "last month":
        return (first - datetime.timedelta(days=1)).replace(day=1), first, w
    name = w.split()[-1]
    if name in DAYS:
        d = back((day.weekday() - DAYS.index(name)) % 7 or 7)
        return d, d + datetime.timedelta(days=1), "on %s, %s %d" % (d.strftime("%A"), d.strftime("%B"), d.day)
    n = int((re.search(r"\d+", w) or ["1"])[0]) * (7 if "week" in w else 30 if "month" in w else 1)
    return back(n), back(-1), "in " + w


def answer(q, chats, now=None):
    m = ASK.match(q or "")
    if not m:
        return None, []
    first, after, name = span(m[1], now or datetime.datetime.now())
    rows = []
    for c in chats:
        asked = [x for x in c["messages"] if first <= datetime.date.fromtimestamp(x.get("time") or 0) < after]
        if asked:
            rows.append((asked[-1]["time"], c, asked))
    rows.sort(key=lambda r: -r[0])
    if not rows:
        return "I have no saved chats from %s. (Private chats are never saved.)" % name.replace("on ", "", 1), []
    out = []
    for t, c, asked in rows[:12]:
        when = datetime.datetime.fromtimestamp(t)
        say = " ".join((asked[0].get("fixed") or asked[0]["you"]).split())
        out.append("- **%s**, %s%d:%02d %s: \u201c%s\u201d%s" % (c["title"], "" if name in ("today", "yesterday") else when.strftime("%a %b ") + "%d, " % when.day, when.hour % 12 or 12, when.minute,
                                                               "am" if when.hour < 12 else "pm", say[:90] + ("\u2026" if len(say) > 90 else ""), " and %d more" % (len(asked) - 1) if len(asked) > 1 else ""))
    more = "\n\nAnd %d more chats." % (len(rows) - 12) if len(rows) > 12 else ""
    return "We had %d chat%s %s:\n\n%s%s" % (len(rows), "" if len(rows) == 1 else "s", name, "\n".join(out), more), [{"chat": c["id"], "title": c["title"]} for _, c, _ in rows[:12]]


def install():
    import chat
    import studytools
    C = chat.Chat
    job = C._sources_job

    def _sources_job(self, chat_, msg, q, *a, **kw):
        if ASK.match(q or ""):
            with self.lock:
                text, used = answer(q, [c for c in self.chats.values() if c.get("owner") == chat_.get("owner") and c["id"] != chat_["id"] and not c.get("incognito")])
                msg["answers"].append({"q": q, "a": text, "writing": False, "confidence": "checked", "checked": "exact", "checked_by": "python", "skill_made": True, "memories": used,
                                       "seconds": round(time.time() - msg["time"], 1)})
                chat_["updated"] = time.time()
                self._save(chat_)
            return True
        return job(self, chat_, msg, q, *a, **kw)
    C._sources_job = _sources_job
    topic = studytools.brainstorm_topic
    studytools.brainstorm_topic = lambda q: re.sub(r"^(?:me\s+)?(?:some\s+|a few\s+|\d+\s+)?ideas?\s+(?:for|about|on)\s+", "", topic(q) or "", flags=re.I) or None      # ("5 ideas for: ideas for my club")
    import skills
    made = skills.from_chat

    def from_chat(text):                                         # "...: talk like a captain, use it for sailing" is about sailing too
        sk = made(text)
        m = sk and re.search(r"[,.;]?\s*\b(?:and\s+)?use\s+(?:it|this)\s+(?:for|about|when(?:ever)?\s+(?:i\s+(?:ask|write|talk)\s+(?:about|for)|it'?s\s+about))\s+([^.;]{3,120})[.!]?\s*$", sk["instructions"], re.I)
        if not m or m.start() < 3:
            return sk
        when = re.split(r",\s*|\s+(?:and|or)\s+", m[1].strip())
        return dict(sk, instructions=sk["instructions"][:m.start()].strip(" ,;") + ".", when=", ".join([sk["when"]] + [w for w in when if w and w.lower() not in sk["when"].lower()])[:200])
    skills.from_chat = from_chat
    import moretools
    import sharedproj
    chess = moretools.chess_check
    move = r"(" + moretools.SAN + r")"

    def chess_check(q):                                          # "Is Bb5 legal after e4 e5 Nf3 Nc6?": the moves come first, then the question
        m = re.match(r"^\s*(?:in chess,?\s+)?is\s+(?:the\s+move\s+)?" + move + r"\s+(?:a\s+)?legal(?:\s+(?:chess\s+)?move)?\s*(?:in\s+chess\s*)?,?\s+(?:after|if\s+the\s+moves\s+(?:were|are))\s*:?\s*(.+?)\s*\??\s*$", q or "", re.I | re.S)
        return chess("chess: %s\nis %s legal?" % (m[2], m[1]) if m else q)
    moretools.chess_check = chess_check
    import tools
    for box in (moretools.HELPERS, tools.HELPERS):
        box[:] = [chess_check if h is chess else h for h in box]
    # the family projects took the name of the function that opens a shared chat, so copying one always failed
    opened = C.shared
    sharedproj.Shared.__call__ = lambda self, tok: opened(self.keeper, tok)
    start = C.__setattr__

    def named(self, name, value):
        if name == "shared" and isinstance(value, sharedproj.Shared):
            value.keeper = self
        start(self, name, value)
    C.__setattr__ = named
    style = C._msg_style

    def _msg_style(self, chat_, msg):                            # a thumbs up shows how you like your answers: its style is copied, never its facts
        note, q = style(self, chat_, msg), msg.get("fixed") or msg["you"]
        words, best = chat.content_words(q), None
        with self.lock:
            for c in self.chats.values():
                if c.get("owner") == chat_.get("owner") and not c.get("incognito"):
                    for m in c["messages"]:
                        for a in m.get("answers") or []:
                            if m is not msg and a.get("rating") == "up" and a.get("a") and not a.get("skill_made") and "```" not in a["a"]:
                                same = len(words & chat.content_words(a.get("q") or m["you"]))
                                if same >= 2 and (not best or (same, m["time"]) > best[:2]):
                                    best = (same, m["time"], a["a"])
        if best:
            text = " ".join(best[2].split())
            msg["liked"] = True
            note += ("\nThe student gave a thumbs up to how an earlier answer was written. Match its length, tone and layout, but don't repeat it and don't use its facts: \"%s\"" % (text[:300] + ("..." if len(text) > 300 else "")))
        return note
    C._msg_style = _msg_style
    # "Make a 5 question quiz about volcanoes" after a web page is a new page, not a change to the old one
    change = C._artifact_edit
    new = re.compile(r"^\s*(?:please\s+|now\s+|can\s+you\s+|could\s+you\s+)*(?:make|create|build|write|design|give\s+me|generate)\s+(?:me\s+)?(?:an?|another|some|\d+|one|two|three)\s+(?:[\w-]+\s+){0,4}?"
                     r"(?:web\s?pages?|pages?|web\s?sites?|sites?|quiz(?:zes)?|games?|apps?|calculators?|flash\s?cards?|worksheets?|dashboards?|clocks?|countdowns?|stor(?:y|ies))\b(?!\s+(?:background|title|colou?r|button|header|footer)s?\b)", re.I)
    same = re.compile(r"\b(?:to|on|in|into|for|of)\s+(?:it|this|that|the)\b(?!\s+\w+\s+(?:of|about))|\bversion\b", re.I)

    def _artifact_edit(self, chat_, msg, q, history):
        return False if new.match(q or "") and not same.search(q) else change(self, chat_, msg, q, history)
    C._artifact_edit = _artifact_edit
