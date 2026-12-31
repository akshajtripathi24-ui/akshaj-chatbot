"""Reminders the way people say them: "at 5" is this afternoon, "on Friday at 4" works, and one that was missed while the PC was off still shows up."""
import datetime
import re

DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
ASK = re.compile(r"^\s*(?:please\s+)?(?:can you\s+|could you\s+)?(?:set (?:a|me a) reminder|remind me)\b", re.I)
EVERY = r"(?:every|each)\s+(?:day|morning|afternoon|evening|night|weekday|school\s*day|week|%s)|daily" % "|".join(DAYS)
BARE = re.compile(r"\b(at\s+)(1[0-2]|[1-9])(:[0-5]\d)?(?!\d|:|\.\d|\s*(?:[ap]m\b|[ap]\.m\.?|o'?clock\s*[ap]\.?m|%|degrees|km|mph|years))(?:\s*o'?clock)?", re.I)
ON_DAY = re.compile(r"\b(?:on\s+|this\s+|next\s+)?(%s)\b" % "|".join(DAYS), re.I)
IN_DAYS = re.compile(r"\bin\s+(an?|one|two|three|\d{1,3})\s+(day|week)s?\b", re.I)
ON_DATE = re.compile(r"\b(?:on\s+)?(?:the\s+)?(%s)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?!\s*:)" % "|".join(MONTHS), re.I)


def clock(q, now):
    """"at 5" with no am or pm: the next 5 o'clock for today, and otherwise the one people are awake for."""
    def fix(m):
        h, mins = int(m[2]), m[3] or ""
        if re.search(r"\bmorning\b", q, re.I):
            half = "am"
        elif re.search(r"\b(?:afternoon|evening)\b", q, re.I) or re.search(r"\b(?:night|tonight)\b", q, re.I) and 5 <= h <= 11:
            half = "pm"
        elif re.search(r"\b(?:night|tonight)\b", q, re.I):
            half = "am"
        elif re.search(r"\b(?:%s|tomorrow|weekday|school\s*day)\b|\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|\bin\s+\w+\s+(?:days?|weeks?)\b" % EVERY, q, re.I) or ON_DATE.search(q):
            half = "am" if 7 <= h <= 11 else "pm"
        else:                                                    # (today: whichever comes first)
            early = now.replace(hour=h % 12, minute=int(mins[1:] or 0), second=0, microsecond=0)
            half = "am" if early > now else "pm" if early + datetime.timedelta(hours=12) > now else "am" if 7 <= h <= 11 else "pm"
        return "%s%d%s %s" % (m[1], h, mins, half)
    return BARE.sub(fix, q, count=1)


def day_of(q, now):
    """The date a reminder names ("on Friday", "in 3 days", "on January 8"), and the words without it."""
    m = IN_DAYS.search(q)
    if m:
        n = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3}.get(m[1].lower()) or int(m[1])
        d = now.date() + datetime.timedelta(days=n * (7 if m[2].lower() == "week" else 1))
    else:
        m = ON_DATE.search(q)
        if m:
            month = MONTHS.index(m[1].lower()[:3]) + 1
            try:
                d = datetime.date(now.year, month, int(m[2]))
                d = d if d >= now.date() else datetime.date(now.year + 1, month, int(m[2]))
            except ValueError:
                return None, q
        else:
            m = ON_DAY.search(q)
            if not m:
                return None, q
            d = now.date() + datetime.timedelta(days=(DAYS.index(m[1].lower()) - now.weekday()) % 7 or 7)
    return d, " ".join((q[:m.start()] + " " + q[m.end():]).split())


def understand(q, schedule, now):
    """What to schedule, or None. schedule: the older rules, which get the sentence in the order they know."""
    q = " ".join((q or "").split())
    asked = ASK.match(q)
    if not asked and not re.search(r"\b(?:%s)\b" % EVERY, q, re.I):
        return schedule(q)
    said = q if re.search(r"\bin\s+(?:an?|half an|\d+)\s*(?:minutes?|mins?|hours?|hrs?)\b", q, re.I) else clock(q, now)
    if asked and re.search(r"\b(?:%s)\b" % EVERY, said, re.I):   # "remind me every day at 9 to stretch"
        rest = said[asked.end():].strip().rstrip(".!?")
        every = re.search(r"\b(?:%s)\b" % EVERY, rest, re.I)
        rest2 = " ".join((rest[:every.start()] + " " + rest[every.end():]).split())
        at = re.search(r"\bat\s+(\d{1,2}(?::\d{2})?\s*(?:[ap]\.?m\.?)?|noon|midnight)(?=\s|$)", rest2, re.I)
        task = re.sub(r"^(?:to|that|about|for)\s+", "", " ".join((rest2[:at.start()] + " " + rest2[at.end():]).split()) if at else rest2, flags=re.I)
        if len(task) < 2:
            return None
        s = schedule("%s%s remind me to %s" % (every[0], " at " + at[1].strip() if at else "", task))
        return s and dict(s, task=task, remind=True)
    if not asked:                                                # "every weekday at 7 remind me to pack my bag" needs no AI: it's a reminder
        s = schedule(said)
        m = s and re.match(r"^(?:please\s+)?remind\s+me\s+(?:to|that|about)\s+(.{2,})$", s["task"], re.I)
        return dict(s, task=m[1], remind=True) if m else s
    day, rest = day_of(said, now)
    if not day:
        said = re.sub(r"\b(?:tomorrow|today)\s+(morning|afternoon|evening|night)\b", lambda m: m[0].split()[0] + ("" if re.search(r"\bat\s+\d|\bnoon\b|\bmidnight\b", said) else {"morning": " at 8 am", "afternoon": " at 3 pm", "evening": " at 6 pm", "night": " at 8 pm"}[m[1].lower()]), said, flags=re.I)
        if re.search(r"\btonight\b", said, re.I) and not re.search(r"\bat\s+\d", said, re.I):
            said = re.sub(r"\btonight\b", "today at 8 pm" if now.hour < 20 else "today at 11 pm", said, flags=re.I)
        elif re.search(r"\btomorrow\b", said, re.I) and not re.search(r"\bat\s+(?:\d|noon|midnight)|\d\s*[ap]m\b|\d:\d\d|\bin\s+(?:an?|\d+)\s", said, re.I):
            said = re.sub(r"\btomorrow\b", "tomorrow at 8 am", said, count=1, flags=re.I)
        return schedule(said)
    if not re.search(r"\bat\s+(?:\d|noon|midnight)|\d\s*[ap]\.?m\b|\d:\d\d", rest, re.I):
        rest += " at 8 am"
    s = schedule(ASK.sub("remind me tomorrow", rest, count=1))
    return s and dict(s, on=day.isoformat(), tomorrow=True)


def install():
    import time
    import assist
    import chat
    import everyday
    older, describe = assist.schedule, assist.describe_schedule
    assist.schedule = lambda q: understand(q, older, datetime.datetime.now())
    everyday.CANT_REMIND = ("I haven't set that reminder, because I couldn't find a time in it. Try **remind me at 5 to charge the robot**, **remind me on Friday at 4 pm to clean my desk**, "
                            "or **every weekday at 7 am remind me to pack my bag**.")

    def says(s):
        if s.get("on") and s["repeat"] == "once":
            d = datetime.date.fromisoformat(s["on"])
            return "on %s, %s %d at %s" % (d.strftime("%A"), d.strftime("%B"), d.day, describe(s).rsplit(" at ", 1)[1])
        if s["repeat"] == "once" and s.get("date"):              # ("tomorrow" isn't tomorrow any more, the day after)
            gap = (datetime.date.fromisoformat(s["date"]) - datetime.date.today()).days
            if gap not in (0, 1):
                return says(dict(s, on=s["date"]))
            s = dict(s, tomorrow=gap == 1)
        return describe(s)
    assist.describe_schedule = says
    run = chat.Chat._run_due

    def run_due(self, now=None):
        now = now or time.time()
        lt = time.localtime(now)
        today, hm = time.strftime("%Y-%m-%d", lt), time.strftime("%H:%M", lt)
        missed = []
        with self.lock:
            for owner, st in list(self.skills.items()):
                if owner not in self.keys:
                    continue
                for sc in list(st.get("schedules", [])):
                    made = time.localtime(sc.get("made") or 0)
                    if sc.get("on") and sc["repeat"] == "once":
                        sc["date"] = sc["on"]
                    if sc["repeat"] != "once" and sc.get("last") is None and time.strftime("%Y-%m-%d", made) == today and time.strftime("%H:%M", made) >= sc["time"]:
                        sc["last"] = today                       # (made at 9 for "every day at 7": it starts tomorrow)
                    late = (lt.tm_hour * 60 + lt.tm_min) - (int(sc["time"][:2]) * 60 + int(sc["time"][3:]))
                    if sc["repeat"] == "once" and sc.get("date") and (sc["date"] < today or sc["date"] == today and hm >= sc["time"] and late > 180):
                        missed.append((owner, sc))
            for owner, sc in missed:                             # the PC was off then: say so now, and never lose it
                c = self._new(owner)
                task = "Reminder" if sc.get("remind") else "Scheduled task"
                c["title"], c["titled"], c["sched_unseen"] = "⏰ " + sc["task"][:50], True, True
                c["messages"].append({"you": "⏰ %s (%s)" % (task, says(dict(sc, on=sc["date"]))), "fixed": "⏰ " + task, "error": None, "time": time.time(),
                                      "answers": [{"q": "reminder", "writing": False, "skill_made": True,
                                                   "a": "⏰ **%s:** %s\n\nThis was for %s, but Akshaj Chatbot wasn't running or you weren't signed in then." % (task, sc["task"], says(dict(sc, on=sc["date"])))}]})
                self._save(c)
                self.skills[owner]["schedules"] = [x for x in self.skills[owner]["schedules"] if x["id"] != sc["id"]]
                self._save_skills(owner)
        return run(self, now)
    chat.Chat._run_due = run_due
