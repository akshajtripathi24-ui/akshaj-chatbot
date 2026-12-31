"""Extra features 142 to 148: small things it keeps for you. A shopping list, habits, birthdays and countdowns, spending,
who owes what, and where you put something. They're saved with your memories, locked with your sign-in, and the AI isn't asked."""
import copy
import datetime
import re
import time

from home import MONTHS, birthday, d, long_date, one_of
from workshop import I, N, f

DATE = r"((?:%s)\w*\.?\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?|\d{1,2}/\d{1,2}(?:/\d{4})?)" % "|".join(m[:3] for m in MONTHS)
AISLES = (("Fruit and vegetables", "apple|banana|orange|grape|berr|lemon|lime|lettuce|tomato|potato|onion|carrot|broccoli|pepper|cucumber|garlic|avocado|spinach|celery|mushroom|melon|mango|peach|pear|corn|salad|fruit|vegetable"), ("Bread and bakery", "bread|bagel|bun|roll|tortilla|muffin|cake|croissant"),
          ("Meat and fish", "chicken|beef|pork|turkey|ham|bacon|sausage|fish|salmon|tuna|shrimp|steak|meat"), ("Milk, eggs and cheese", "milk|egg|cheese|butter|yogurt|cream"), ("Frozen", "frozen|ice"), ("Drinks", "water|juice|soda|coffee|tea|lemonade"),
          ("Home", "soap|shampoo|toothpaste|tooth ?brush|paper|detergent|sponge|trash|foil|tissue|batter(?:y|ies)|light ?bulb|napkin"))


def aisle(x):
    if re.search(r"\b(?:peanut butter|potato chips|corn ?flakes|tomato sauce|apple sauce|popcorn|corn chips)", x, I):
        return "Other"
    return next((a for a, rx in AISLES if re.search(r"\b(?:%s)" % rx, x, I)), "Other")


def things(t):
    t = re.sub(r"\b(mac|salt|peanut butter|fish) and (cheese|pepper|jelly|chips)\b", r"\1 \0 \2", t, flags=I)
    return [re.sub(r"^(?:some|a|an|the|more)\s+", "", x.replace("\0", "and").strip(" .!?\"'"), flags=I)[:80] for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+|\n", t) if x.strip(" .!?\"'")]


def same(a, b):
    n = lambda x: re.sub(r"(?:es|s)$", "", re.sub(r"[^a-z0-9 ]", "", x.lower()).strip())
    return n(a) == n(b)


def day(t, today):
    """(month, day, year or None)"""
    m = re.match(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?$", t)
    if m:
        mo, da, y = int(m[1]), int(m[2]), m[3]
    else:
        m = re.match(r"([A-Za-z]{3})\w*\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?$", t)
        mo, da, y = next(i for i, x in enumerate(MONTHS) if x.startswith(m[1].lower())) + 1, int(m[2]), m[3]
    datetime.date(int(y) if y else 2024, mo, da)                 # (a wrong date, like February 31, stops here)
    return mo, da, int(y) if y else None


def nearest(x, today):
    """The next time this date comes."""
    if x["kind"] == "day" and x.get("year"):
        return datetime.date(x["year"], x["month"], x["day"])
    base = datetime.date(2024, x["month"], x["day"])
    t = birthday(base, today.year)
    return t if t >= today else birthday(base, today.year + 1)


def until(n):
    return "today" if n == 0 else "tomorrow" if n == 1 else "in %d days" % n if n > 0 else "%s ago" % one_of(-n, "day")


# ---------------------------------------------------------------- each one takes the words, the box and today, and gives (answer, changed)
SHOP = r"(?:my\s+|the\s+|our\s+)?(?:shopping|grocery|groceries)(?:\s+list)?"


def shopping(q, box, today):
    items = box.setdefault("shop", [])
    if re.search(r"^\s*(?:clear|empty|delete|erase)\s+%s\s*[.!]?\s*$" % SHOP, q, I):
        box["shop"] = []
        return "Your shopping list is empty now.", True
    m = re.match(r"^\s*(?:please\s+|can you\s+)?(?:add|put)\s+(.+?)\s+(?:to|on)\s+%s\s*(?:please)?[.!?]?\s*$" % SHOP, q, I | re.S)
    if m:
        new = [x for x in things(m[1]) if not any(same(x, y) for y in items)]
        had = len(things(m[1])) - len(new)
        items += new
        box["shop"] = items[-200:]
        return ("Added **%s**. " % ", ".join(new) if new else "") + ("%s already on it. " % ("That was" if had == 1 else "%d of those were" % had) if had else "") + "Your shopping list has %s." % one_of(len(items), "thing"), bool(new)
    m = re.match(r"^\s*(?:please\s+)?(?:remove|delete|take|cross)\s+(?:off\s+)?(.+?)\s+(?:from|off|off of|on)\s+%s\s*[.!]?\s*$" % SHOP, q, I) or (re.match(r"^\s*i\s+(?:got|bought)\s+(?:the\s+)?(.+?)\s*[.!]?\s*$", q, I) if items else None)
    if m:
        want = things(m[1])
        gone = [y for y in items if any(same(x, y) for x in want)]
        if not gone:
            return ("**%s** isn't on your shopping list." % m[1], False) if re.search(SHOP, q, I) and re.search(r"\b(?:shopping|grocer)", q, I) else (None, False)
        box["shop"] = [y for y in items if y not in gone]
        return "Crossed off **%s**. %s left." % (", ".join(gone), one_of(len(box["shop"]), "thing")), True
    if re.search(r"^\s*(?:(?:what(?:'s| is)|show(?: me)?|read|see|open)\s+(?:on\s+|in\s+)?%s|what do i need (?:to buy|from the store|at the store))\s*[.?!]?\s*$" % SHOP, q, I):
        if not items:
            return "Your shopping list is empty. Try: *Add milk and eggs to my shopping list*.", False
        by = {}
        for x in items:
            by.setdefault(aisle(x), []).append(x)
        order = [a for a, _ in AISLES] + ["Other"]
        return "Your shopping list:\n\n" + "\n\n".join("**%s**\n%s" % (a, "\n".join("- %s" % x for x in by[a])) for a in order if a in by), False
    return None, False


def streak(days, today):
    """(days in a row up to now, the longest ever)."""
    s = sorted({datetime.date.fromisoformat(x) for x in days})
    best = run = 0
    last = None
    for x in s:
        run = run + 1 if last and (x - last).days == 1 else 1
        best, last = max(best, run), x
    return (run if last and (today - last).days <= 1 else 0), best


def habits(q, box, today):
    h = box.setdefault("habits", {})
    find = lambda t: next((k for k in h if same(k, t)), None) or next((k for k in h if t.lower() in k.lower() or k.lower() in t.lower()), None) if len(t) > 2 else None
    m = re.match(r"^\s*(?:please\s+)?(?:start|add|make|track|create|new)\s+(?:an?\s+|my\s+)?(?:new\s+)?(?:daily\s+)?habit\s*(?:of|to|called|for|:)?\s*:?\s*(.{2,60}?)\s*[.!]?\s*$", q, I)
    if m:
        if find(m[1]) and same(find(m[1]), m[1]):
            return "You're already tracking **%s**." % find(m[1]), False
        if len(h) >= 30:
            return "You have 30 habits, the most you can have. Delete one first.", False
        h[m[1]] = {"days": [], "made": today.isoformat()}
        return "Tracking **%s**. When you've done it, tell me: *I did %s*." % (m[1], m[1]), True
    m = re.match(r"^\s*(?:delete|remove|stop|stop tracking)\s+(?:my\s+)?(?:habit\s*:?\s*(.+?)|(.+?)\s+habit)\s*[.!]?\s*$", q, I)
    if m:
        k = find(m[1] or m[2])
        if k:
            del h[k]
        return ("Stopped tracking **%s**." % k, True) if k else ("You aren't tracking that habit.", False)
    if re.match(r"^\s*(?:show(?: me)?|what are|how are|list|see|check)\s+(?:my\s+)?(?:habits?|streaks?)(?:\s+going)?\s*[.?!]?\s*$", q, I):
        if not h:
            return "You have no habits yet. Try: *Start a habit: read 20 minutes*.", False
        rows = []
        for k, v in h.items():
            now, best = streak(v["days"], today)
            week = "".join("\u25cf" if (today - datetime.timedelta(days=n)).isoformat() in v["days"] else "\u25cb" for n in range(6, -1, -1))
            rows.append("| %s | %s | %s | %s |" % (k.replace("|", "/"), one_of(now, "day"), one_of(best, "day"), week))
        return "| Habit | In a row | Best | Last 7 days |\n|---|---|---|---|\n" + "\n".join(rows), False
    m = re.match(r"^\s*(?:i\s+(?:did|finished|completed)|did|done with|check off)\s+(?:my\s+)?(.+?)(\s+(?:today|yesterday))?\s*[.!]?\s*$", q, I)
    k = m and find(re.sub(r"\s+habit$", "", m[1], flags=I))
    if k:
        on = today - datetime.timedelta(days=1 if "yesterday" in (m[2] or "").lower() else 0)
        had = on.isoformat() in h[k]["days"]
        if not had:
            h[k]["days"] = sorted(h[k]["days"] + [on.isoformat()])[-1000:]
        now, best = streak(h[k]["days"], today)
        return ("You already told me. " if had else "Nice! ") + "**%s**: %s in a row%s." % (k, one_of(now, "day"), ", your best so far" if now == best and now > 1 else ", and your best is %d" % best if best > now else ""), not had
    return None, False


def dates(q, box, today):
    all_ = box.setdefault("dates", [])
    m = re.match(r"^\s*(?:remember\s+(?:that\s+)?)?(my|[A-Z][\w .'-]{0,30}?(?:'s|\u2019s|s')|my \w+(?:'s|\u2019s))\s+(?:birthday|bday)\s+is\s+(?:on\s+)?%s\s*[.!]?\s*$" % DATE, q, I)
    if m:
        who = "Your" if m[1].lower() == "my" else re.sub(r"^my\b", "Your", m[1].replace("\u2019", "'"), flags=I)
        mo, da, y = day(m[2], today)
        x = {"kind": "birthday", "name": who, "month": mo, "day": da, "year": y}
        box["dates"] = [o for o in all_ if not (o["kind"] == "birthday" and o["name"].lower() == who.lower())][-199:] + [x]
        n = nearest(x, today)
        return "Got it: **%s birthday is %s %d**. That's %s, on a %s." % (who, MONTHS[mo - 1].capitalize(), da, until((n - today).days), n.strftime("%A")), True
    m = re.match(r"^\s*(?:please\s+)?(?:add|start|make|set)\s+(?:a\s+)?(?:countdown|count down)\s+(?:to|for|until)\s+(?:my\s+|the\s+)?(.{2,60}?)\s*(?:,|\bon\b|:)\s*%s\s*[.!]?\s*$" % DATE, q, I)
    if m:
        mo, da, y = day(m[2], today)
        x = {"kind": "day", "name": m[1], "month": mo, "day": da, "year": y}
        x["year"] = y or nearest(x, today).year
        n = nearest(x, today)
        if n < today:
            return "That day is already over (%s)." % long_date(n), False
        box["dates"] = [o for o in all_ if not (o["kind"] == "day" and same(o["name"], m[1]))][-199:] + [x]
        return "Counting down to **%s**: %s, on %s." % (m[1], until((n - today).days), long_date(n)), True
    m = re.match(r"^\s*(?:delete|remove|forget|stop)\s+(?:the\s+|my\s+)?(?:countdown\s+(?:to|for)\s+(?:my\s+|the\s+)?(.+?)|(.+?(?:'s|\u2019s))\s+birthday)\s*[.!]?\s*$", q, I)
    if m:
        t = (m[1] or m[2]).replace("\u2019", "'")
        keep = [o for o in all_ if not same(o["name"], t)]
        box["dates"] = keep
        return ("Removed.", True) if len(keep) < len(all_) else ("I don't have that one.", False)
    if not all_:
        return None, False
    m = re.match(r"^\s*(?:when is|when's|what day is|how (?:long|many days) (?:until|till|to|is it until|is it till))\s+(.+?)\s*\??\s*$", q, I)
    if m:
        t = re.sub(r"^(?:my|the)\s+(?=\w+\s*\w*$)", "", re.sub(r"\s+(?:birthday|bday)$", "", m[1].replace("\u2019", "'"), flags=I), flags=I)
        born = bool(re.search(r"\b(?:birthday|bday)$", m[1], I))
        want = [re.sub(r"^my\b", "Your", x, flags=I) for x in (t, re.sub(r"\s+(?:birthday|bday)$", "", m[1].replace("\u2019", "'"), flags=I))]
        x = next((o for o in all_ if (o["kind"] == "birthday") == born and any(same(o["name"], w) for w in want)), None)
        if x:
            n = nearest(x, today)
            age_ = " %s turning %d." % ("You're" if x["name"] == "Your" else "They're", n.year - x["year"]) if born and x.get("year") else ""
            return "%s, **%s**.%s" % (long_date(n), until((n - today).days), age_), False
        return None, False
    if re.match(r"^\s*(?:whose birthday is (?:next|coming up)|(?:show|list)(?: me)?\s+(?:my\s+|all\s+|the\s+)*(?:birthdays|countdowns)|what(?:'s| is) coming up|(?:any\s+)?upcoming birthdays|what birthdays are coming up)\s*[.?!]?\s*$", q, I):
        rows = sorted([(nearest(o, today), k) for k, o in enumerate(all_) if nearest(o, today) >= today])
        if "birthday" in q.lower():
            rows = [r for r in rows if all_[r[1]]["kind"] == "birthday"]
        elif "countdown" in q.lower():
            rows = [r for r in rows if all_[r[1]]["kind"] == "day"]
        if not rows:
            return "Nothing is coming up.", False
        return "Coming up:\n\n" + "\n".join("- **%s**: %s, %s" % (all_[k]["name"] + (" birthday" if all_[k]["kind"] == "birthday" else ""), n.strftime("%A, %B ") + str(n.day), until((n - today).days)) for n, k in rows[:15]), False
    return None, False


KINDS = (("Food", "lunch|dinner|breakfast|snack|pizza|coffee|food|grocer|burger|ice cream|drink|restaurant|candy"), ("Getting around", "bus|train|gas|uber|taxi|ticket to|parking|bike"), ("Fun", "game|movie|book|toy|music|concert|robux|skin"), ("Making things", "arduino|filament|sensor|motor|parts?|tools?|wires?|solder|battery|kit|esp32|raspberry|led"), ("Clothes", "shirt|shoes|pants|jacket|clothes|socks|hat"), ("School", "school|pencil|notebook|pens?|backpack"))


def spending(q, box, today):
    s = box.setdefault("spend", [])
    m = re.match(r"^\s*(?:i\s+)?(?:just\s+)?(?:spent|paid)\s+\$\s*%s\s+(?:on|for)\s+(.{2,60}?)(\s+(?:today|yesterday))?\s*[.!]?\s*$" % N, q, I)
    months = lambda: [x for x in s if x["date"][:7] == today.isoformat()[:7]]
    left = lambda: ("" if not box.get("budget") else " You have **%s** left of your %s for %s." % (d(box["budget"] - sum(x["n"] for x in months())), d(box["budget"]), today.strftime("%B")) if sum(x["n"] for x in months()) <= box["budget"] else " That's **%s over** your %s for %s." % (d(sum(x["n"] for x in months()) - box["budget"]), d(box["budget"]), today.strftime("%B")))
    if m:
        on = today - datetime.timedelta(days=1 if "yesterday" in (m[3] or "").lower() else 0)
        what = re.sub(r"^(?:some|a|an|the|my)\s+", "", m[2], flags=I)
        s.append({"n": round(f(m[1]), 2), "what": what, "date": on.isoformat()})
        box["spend"] = s = s[-3000:]
        return "Wrote down **%s** for %s." % (d(f(m[1])), what) + left(), True
    m = re.match(r"^\s*(?:set\s+)?my\s+(?:monthly\s+)?(?:spending\s+)?budget\s+(?:is|to)\s+\$\s*%s(?:\s*(?:a|per|each|every)\s*month)?\s*[.!]?\s*$" % N, q, I)
    if m:
        box["budget"] = f(m[1])
        return "Your budget is **%s a month**." % d(f(m[1])) + (left() if months() else ""), True
    if re.match(r"^\s*(?:undo|delete|remove)\s+(?:my\s+|the\s+)?last\s+(?:spending|purchase|expense)\s*[.!]?\s*$", q, I):
        if not s:
            return "There's nothing to remove.", False
        x = s.pop()
        return "Removed %s for %s." % (d(x["n"]), x["what"]), True
    m = re.match(r"^\s*(?:how much (?:have i spent|did i spend)|what (?:have i spent|did i spend)|show(?: me)?\s+my\s+spending|my spending)(?:\s+(?:money\s+)?(?:on\s+(.+?)))?\s*(today|yesterday|this week|this month|last month|this year)?\s*[.?!]?\s*$", q, I)
    if not m or not s:
        return None, False
    when, first = (m[2] or "this month").lower(), today.replace(day=1)
    a, b = {"today": (today, today), "yesterday": (today - datetime.timedelta(days=1),) * 2, "this week": (today - datetime.timedelta(days=today.weekday()), today), "this month": (first, today), "last month": ((first - datetime.timedelta(days=1)).replace(day=1), first - datetime.timedelta(days=1)), "this year": (today.replace(month=1, day=1), today)}[when]
    rows = [x for x in s if a.isoformat() <= x["date"] <= b.isoformat() and (not m[1] or m[1].lower().rstrip("s") in x["what"].lower() or kind_of(x["what"]).lower() == m[1].lower())]
    if not rows:
        return "You haven't told me about any spending%s %s." % (" on " + m[1] if m[1] else "", when), False
    by = {}
    for x in rows:
        by[kind_of(x["what"])] = by.get(kind_of(x["what"]), 0) + x["n"]
    table = "\n\n| Kind | Spent |\n|---|---|\n" + "\n".join("| %s | %s |" % (k, d(v)) for k, v in sorted(by.items(), key=lambda p: -p[1])) if len(by) > 1 else ""
    return "You spent **%s**%s %s, on %s.%s%s" % (d(sum(x["n"] for x in rows)), " on " + m[1] if m[1] else "", when, one_of(len(rows), "thing"), left() if when == "this month" and not m[1] else "", table), False


def kind_of(t):
    return next((k for k, rx in KINDS if re.search(r"\b(?:%s)" % rx, t, I)), "Other")


def loans(q, box, today):
    """Who owes what. More than 0: they owe you."""
    o = box.setdefault("owe", {})
    key = lambda n: next((k for k in o if k.lower() == n.lower()), n[:1].upper() + n[1:])

    def tell(n):
        x = round(o.get(n, 0), 2)
        if not x:
            o.pop(n, None)
            return "You and **%s** are even." % n
        return "**%s** owes you **%s**." % (n, d(x)) if x > 0 else "You owe **%s** **%s**." % (n, d(-x))
    m = re.match(r"^\s*([A-Za-z][\w'-]{0,30})\s+(owes me|paid me back|paid me|gave me back)\s*(?:\$\s*%s)?(?:\s+(?:for|because)\b.{0,60})?\s*[.!]?\s*$" % N, q, I)
    if m and m[1].lower() not in ("who", "what", "he", "she", "they", "nobody", "it", "someone"):
        n, back = key(m[1]), m[2].lower() != "owes me"
        if not m[3] and not (back and n in o):
            return None, False
        o[n] = o.get(n, 0) + (-(f(m[3]) if m[3] else o[n]) if back else f(m[3]))
        return tell(n), True
    m = re.match(r"^\s*i\s+(owe|paid back|paid)\s+([A-Za-z][\w'-]{0,30}?)(\s+back)?\s*(?:\$\s*%s)?(?:\s+(?:for|because)\b.{0,60})?\s*[.!]?\s*$" % N, q, I)
    if m and (m[1].lower() == "owe" or m[3] or "back" in m[1].lower()):
        n, back = key(m[2]), m[1].lower() != "owe"
        if not m[4] and not (back and n in o):
            return None, False
        o[n] = o.get(n, 0) + ((f(m[4]) if m[4] else -o[n]) if back else -f(m[4]))
        return tell(n), True
    if o and re.match(r"^\s*(?:who owes (?:me|who)(?: money)?|who do i owe(?: money)?(?: to)?|what do i owe|how much do i owe)\s*[.?!]?\s*$", q, I):
        return "\n".join("- " + tell(n) for n in list(o)), False
    return None, False


def where(q, box, today):
    w = box.setdefault("where", {})
    m = re.match(r"^\s*(?:remember\s+(?:that\s+)?)?i\s+(?:just\s+)?(?:put|left|hid|stored|keep|kept|parked)\s+(?:my|the)\s+(.{2,50}?)\s+((?:in|on|under|behind|at|next to|inside|by|near|above|with|below|beside)\s+.{2,100}?)\s*[.!]?\s*$", q, I)
    if m:
        k = m[1].lower()
        w.pop(k, None)
        w[k] = {"at": m[2], "date": today.isoformat()}
        while len(w) > 300:
            w.pop(next(iter(w)))
        return "I'll remember: your **%s** is **%s**." % (m[1], mine(m[2])), True
    m = re.match(r"^\s*where\s+(did i (?:put|leave|park|hide|store|keep)|do i keep|is|are|'s)\s+(?:my|the)\s+(.{2,50}?)\s*\??\s*$", q.replace("Where's", "Where is").replace("where's", "where is"), I)
    if m:
        k = next((k for k in w if same(k, m[2])), None) or next((k for k in w if re.search(r"\b%s\b" % re.escape(m[2].lower()), k)), None)
        if k:
            n = (today - datetime.date.fromisoformat(w[k]["date"])).days
            return "Your **%s**: **%s**. You told me %s." % (k, mine(w[k]["at"]), "today" if n <= 0 else "yesterday" if n == 1 else "%d days ago" % n), False
        if m[1].lower() not in ("is", "are", "'s"):
            return "You haven't told me where your %s is. Next time, tell me: *I put my %s in the top drawer*." % (m[2], m[2]), False
    m = re.match(r"^\s*forget where\s+(?:my|the)\s+(.{2,50}?)\s+(?:is|are)\s*[.!]?\s*$", q, I)
    if m and any(same(k, m[1]) for k in w):
        box["where"] = {k: v for k, v in w.items() if not same(k, m[1])}
        return "Forgotten.", True
    return None, False


def mine(t):
    return re.sub(r"\bmy\b", "your", t, flags=I)


CLEAR = {"habits": "habits", "birthdays": "dates", "countdowns": "dates", "spending": "spend", "budget": "budget", "loans": "owe", "debts": "owe"}


def clear(q, box, today):
    m = re.match(r"^\s*(?:clear|delete|erase|forget)\s+(?:all\s+)?(?:of\s+)?my\s+(%s)\s*[.!]?\s*$" % "|".join(CLEAR), q, I)
    if not m:
        return None, False
    k, one = CLEAR[m[1].lower()], {"birthdays": "birthday", "countdowns": "day"}.get(m[1].lower())
    if not box.get(k):
        return "There was nothing to delete.", False
    if one:
        box[k] = [o for o in box[k] if o["kind"] != one]
    else:
        del box[k]
    return "Deleted your %s." % m[1].lower(), True


TOOLS = [clear, shopping, habits, dates, spending, loans, where]


def answer(q, box, today=None):
    """(what to say or None, True if something has to be saved)."""
    q = (q or "").strip()
    if not q or len(q) > 600:
        return None, False
    for t in TOOLS:
        try:
            text, changed = t(q, box, today or datetime.date.today())
        except (ValueError, OverflowError):
            text, changed = None, False
        if text:
            return text, changed
    return None, False


def install():
    import chat
    C = chat.Chat
    maker = C._maker

    def _maker(self, chat_, msg, q, *a, **kw):
        owner = chat_.get("owner")
        with self.lock:
            mem = self.memory.setdefault(owner, {"on": True, "items": []})
            # "Try again" and an edited message would write the same thing down twice, so the first time is taken back
            u = mem.get("home_undo")
            if u and u["chat"] == chat_["id"] and not msg["answers"] and (u["time"] == msg["time"] or u["time"] not in [m["time"] for m in chat_["messages"]]):
                mem["home"] = u["before"]
                del mem["home_undo"]
                self._save_memory(owner)
            before = mem.get("home") or {}
            box = copy.deepcopy(before)
            text, changed = answer(q, box)
            if text and changed and chat_.get("incognito"):
                text = "This is a private chat, so I don't keep anything from it. Tell me again in a normal chat."
            elif text and changed:
                if not mem.get("home_undo") or mem["home_undo"]["time"] != msg["time"]:
                    mem["home_undo"] = {"chat": chat_["id"], "time": msg["time"], "before": before}
                mem["home"] = box
                self._save_memory(owner)
                if str(owner).startswith("guest-"):
                    text += "\n\nYou're a guest, so it's gone when you leave. Sign in and I'll keep it."
            if text:
                msg["answers"].append({"q": q, "a": text, "writing": False, "confidence": None, "skill_made": True, "seconds": round(time.time() - msg["time"], 1)})
                chat_["updated"] = time.time()
                self._save(chat_)
                return True
        return maker(self, chat_, msg, q, *a, **kw)
    C._maker = _maker
