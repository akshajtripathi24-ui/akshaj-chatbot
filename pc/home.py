"""Extra features 108 to 141: exact help for everyday life. Like workshop.py, each tool needs its own words and its numbers."""
import datetime
import math
import re
import secrets
from fractions import Fraction

from workshop import I, N, f, g, say

MONEY = r"\$\s*" + N
rng = secrets.SystemRandom()


def d(x):
    return "${:,.2f}".format(x + 1e-9).replace(".00", "") if abs(x - round(x)) < 0.005 else "${:,.2f}".format(x + 1e-9)


def dollars(q):
    return [f(x) for x in re.findall(MONEY, q)]


def percents(q):
    return [f(x) for x in re.findall(N + r"\s*(?:%|percent\b)", q, I)]


def names(t):
    """["Sam", "Mia"] from "Sam, Mia and Leo"."""
    got = [x.strip(" .!?\"'") for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+|\s*&\s*|\n", t) if x.strip(" .!?\"'")]
    return got if len(got) > 1 and all(len(x) <= 40 for x in got) else []


def one_of(n, a, b=None):
    return "%s %s" % (g(n), a if abs(n - 1) < 1e-9 else b or a + "s")


# ---------------------------------------------------------------- money
def bill(q):
    m, p = dollars(q), percents(q)
    people = re.search(r"\b(?:between|among|by|with|for)\s+(\d{1,3})\b|\b(\d{1,3})\s+(?:people|friends|ways|of us)\b", q, I)
    if len(m) != 1 or not re.search(r"\btip\b|\bsplit\b|\bdivide\b", q, I) or len(p) > 1 or not (p or people) or re.search(r"\bpaid\b", q, I):
        return None
    tip = m[0] * p[0] / 100 if p else 0
    total, n = m[0] + tip, int(people[1] or people[2]) if people else 1
    if n < 1:
        return None
    each = math.ceil(total / n * 100 - 1e-6) / 100
    if n > 1:
        return say("**%s each**" % d(each), *(["%s + %s%% tip (%s) = %s" % (d(m[0]), g(p[0]), d(tip), d(total))] if p else []), "%s \u00f7 %d people" % (d(total), n), *(["Rounded up by a cent, so it's enough"] if abs(each * n - total) > 0.004 else []))
    return say("The tip is **%s**, so it's **%s** in total" % (d(tip), d(total)), "%s \u00d7 %s%%" % (d(m[0]), g(p[0])))


def discount(q):
    m, p = dollars(q), percents(q)
    if len(m) != 1 or not 1 <= len(p) <= 4 or not re.search(r"\boff\b|\bdiscount\b|\bsale\b(?!s)|\bcoupon\b", q, I) or max(p) > 100 or re.search(r"\btax\b", q, I) and len(p) < 2:
        return None
    tax = None
    t = re.search(N + r"\s*(?:%|percent)\s*(?:sales\s+)?tax\b", q, I)
    if t:
        tax = f(t[1])
        p.remove(tax)
    price, steps = m[0], []
    for x in p:
        steps.append("%s \u2212 %s%% = %s" % (d(price), g(x), d(price * (1 - x / 100))))
        price *= 1 - x / 100
    if len(p) > 1:
        steps.append("Together that's %s%% off, not %s%%, because each one is taken from the new price" % (g(100 * (1 - price / m[0])), g(sum(p))))
    if tax is not None:
        steps.append("+ %s%% tax" % g(tax))
        price *= 1 + tax / 100
    return say("It costs **%s**" % d(price) + (", so you save %s" % d(m[0] - price) if tax is None else " with tax"), *steps)


def tax(q):
    m, p = dollars(q), percents(q)
    if len(m) == 1 and len(p) == 1 and re.search(r"\btax\b", q, I) and not re.search(r"\boff\b|\bincome\b", q, I):
        if re.search(r"\b(?:before|without)\s+(?:the\s+)?tax\b", q, I) and re.search(r"\bincluding\b|\bincludes\b|\bwith tax\b|\btotal\b", q, I):
            return say("Before tax it was **%s**" % d(m[0] / (1 + p[0] / 100)), "%s \u00f7 %s" % (d(m[0]), g(1 + p[0] / 100, 5)))
        return say("**%s** with tax" % d(m[0] * (1 + p[0] / 100)), "The tax is %s \u00d7 %s%% = %s" % (d(m[0]), g(p[0]), d(m[0] * p[0] / 100)))


UNITS = {"oz": 28.3495, "ounce": 28.3495, "lb": 453.592, "pound": 453.592, "g": 1, "gram": 1, "kg": 1000, "ml": 1, "l": 1000, "liter": 1000, "gallon": 3785.41}


def cheaper(q):
    if not re.search(r"\b(?:cheaper|better (?:deal|price|value|buy)|best (?:deal|price|value|buy))\b", q, I):
        return None
    rows = re.findall(N + r"\s*([A-Za-z]+)?\s*(?:\w+\s+){0,2}?(?:for|at|costs?|is)\s*\$\s*" + N, q, I)
    if len(rows) < 2:
        return None
    unit = lambda u: UNITS.get(u.lower().rstrip("s"), UNITS.get(u.lower()))
    same = len({(u or "").lower().rstrip("s") for _, u, _ in rows}) == 1
    if not same and not all(unit(u or "") for _, u, _ in rows):
        return None
    each = [(f(c) / (f(a) * (1 if same else unit(u))), "%s %s for %s" % (a, u, d(f(c)))) for a, u, c in rows]
    word = (rows[0][1] or "one").rstrip("s") if same else "gram"
    best = min(each)
    cents = lambda x: "%s cents" % g(x * 100) if x < 1 else d(x)
    if len({round(x, 9) for x, _ in each}) == 1:
        return say("They cost **the same**: %s for each %s" % (cents(best[0]), word))
    return say("**%s** is cheaper" % best[1], *("%s: %s for each %s" % (t, cents(x), word) for x, t in each), "That's %s%% less than the most expensive one" % g(100 * (1 - best[0] / max(each)[0])))


def bogo(q):
    m, k = dollars(q), re.search(r"\bbuy\s+(\d+|one|two|three)\s*,?\s*get\s+(\d+|one|two|three)\s+(free|(\d+)\s*%\s*off|half off|half price)", q, I)
    if len(m) != 1 or not k:
        return None
    w = {"one": 1, "two": 2, "three": 3}
    a, b = (w.get(x.lower()) or int(x) for x in (k[1], k[2]))
    off = 1 if k[3].lower() == "free" else 0.5 if "half" in k[3].lower() else int(k[4]) / 100
    total = m[0] * (a + b * (1 - off))
    return say("**%s for %d**, which is **%s each**" % (d(total), a + b, d(total / (a + b))), "It's like %s%% off, but only if you want all %d" % (g(100 * b * off / (a + b)), a + b))


CASH = ((100, "$100 bill"), (50, "$50 bill"), (20, "$20 bill"), (10, "$10 bill"), (5, "$5 bill"), (1, "$1 bill"), (0.25, "quarter"), (0.1, "dime"), (0.05, "nickel"), (0.01, "penny"))


def change(q):
    m = dollars(q)
    if len(m) != 2 or not re.search(r"\bchange\b", q, I) or re.search(r"\bpercent|%|\bfrom\b.*\bto\b", q, I):
        return None
    left = round((max(m) - min(m)) * 100)
    out, rest = [], left
    for v, n in CASH:
        k, rest = divmod(rest, round(v * 100))
        if k:
            out.append("%d %s" % (k, n if k == 1 else "pennies" if n == "penny" else n + "s"))
    return say("The change is **%s**" % d(left / 100), ", ".join(out) or "Nothing")


def owes(q):
    rows = re.findall(r"\b([A-Z][\w'-]*|I)\s+(?:has\s+|have\s+)?(?:paid|spent|put in|covered)\s+(?:\$\s*" + N + r"|(nothing))", q)
    if len(rows) < 2 or not re.search(r"\bow(?:es?|ed|ing)\b|\beven\b|\bsettle\b|\bsplit\b", q, I):
        return None
    paid = {}
    for n, x, none in rows:
        n = "You" if n == "I" else n
        paid[n] = paid.get(n, 0) + (0 if none else f(x))
    share = sum(paid.values()) / len(paid)
    more, less = sorted(([v - share, n] for n, v in paid.items() if v - share > 0.005), reverse=True), sorted([share - v, n] for n, v in paid.items() if share - v > 0.005)[::-1]
    out = []
    while more and less:
        x = min(more[0][0], less[0][0])
        out.append("**%s** %s **%s** %s" % (less[0][1], "pay" if less[0][1] == "You" else "pays", "you" if more[0][1] == "You" else more[0][1], d(x)))
        more[0][0] -= x
        less[0][0] -= x
        more, less = [r for r in more if r[0] > 0.005], [r for r in less if r[0] > 0.005]
    return say(", and ".join(out) if out else "**Nobody owes anything**", "%s in total \u00f7 %d people = %s each" % (d(sum(paid.values())), len(paid), d(share)))


PER = {"day": 1, "week": 7, "month": 365.25 / 12, "year": 365.25}


def saving(q):
    m = dollars(q)
    every = re.search(MONEY + r"\s*(?:a|per|each|every|/)\s*(day|week|month)\b", q, I)
    if len(m) == 2 and every and re.search(r"\bsav(?:e|ing)\b|\bafford\b|\buntil I have\b", q, I) and re.search(r"\bhow long\b|\bwhen\b", q, I):
        x, goal = f(every[1]), next((v for v in m if v != f(every[1])), None)
        if not goal or not x:
            return None
        n = math.ceil(goal / x - 1e-9)
        when = datetime.date.today() + datetime.timedelta(days=round(n * PER[every[2].lower()]))
        return say("**%s**, so around **%s %d, %d**" % (one_of(n, every[2].lower()), when.strftime("%B"), when.day, when.year), "%s \u00f7 %s" % (d(goal), d(x)))
    t = re.search(r"\bin\s+(\d{1,3})\s+(day|week|month|year)s?\b", q, I)
    if len(m) == 1 and t and re.search(r"\bsav(?:e|ing)\b", q, I) and re.search(r"\b(?:a|per|each|every)\s+(?:day|week|month)\b", q, I) and int(t[1]):
        days, per = int(t[1]) * PER[t[2].lower()], re.search(r"\b(?:a|per|each|every)\s+(day|week|month)\b", q, I)[1].lower()
        k = days / PER[per]
        return say("Save **%s a %s**" % (d(math.ceil(m[0] / k * 100 - 1e-6) / 100), per), "%s \u00f7 %s" % (d(m[0]), one_of(round(k, 1), per)))


def pay(q):
    h = re.search(MONEY + r"\s*(?:an|per|/|each)\s*(?:hour|hr)\b", q, I)
    if h and re.search(r"\b(?:year|week|month|yearly|annual\w*|weekly|monthly|salary)\b", q, I):
        w = re.search(r"\b(\d{1,2})\s*(?:hours?|hrs?)\s*(?:a|per|each|/)\s*week\b", q, I)
        k, x = int(w[1]) if w else 40, f(h[1])
        return say("About **%s a year**" % d(x * k * 52), "%s a week, for %d hours" % (d(x * k), k), "%s a month" % d(x * k * 52 / 12), "That's before taxes, and with all 52 weeks paid")
    y = re.search(MONEY + r"\s*(k)?\s*(?:a|per|/|each)\s*year\b", q, I)
    if y and re.search(r"\b(?:an?|per|each)\s+hour\b|\bhourly\b", q, I):
        x = f(y[1]) * (1000 if y[2] else 1)
        return say("About **%s an hour**" % d(x / 2080), "%s \u00f7 2,080 hours (40 a week for 52 weeks), before taxes" % d(x))


def repeating(q):
    m = re.search(MONEY + r"\s*(?:a|per|each|every|/)\s*(day|week|month)\b", q, I)
    if m and len(dollars(q)) == 1 and re.search(r"\byear(?:ly)?\b|\bannually\b", q, I) and not re.search(r"\bsav(?:e|ing)\b", q, I):
        k = {"day": 365, "week": 52, "month": 12}[m[2].lower()]
        return say("**%s a year**" % d(f(m[1]) * k), "%s \u00d7 %d" % (d(f(m[1])), k), "In 5 years it's %s" % d(f(m[1]) * k * 5))


def budget(q):
    m = dollars(q)
    if len(m) == 1 and re.search(r"\b50\s*/\s*30\s*/\s*20\b", q):
        return say("**%s** for needs, **%s** for wants and **%s** to save" % tuple(d(m[0] * k) for k in (0.5, 0.3, 0.2)), "Needs are things like food and bills. Wants are things like games and eating out")


# ---------------------------------------------------------------- the kitchen
CUP = {"powdered sugar": 120, "brown sugar": 213, "sugar": 200, "bread flour": 125, "whole wheat flour": 120, "flour": 125, "butter": 227, "rice": 185, "oats": 90, "oatmeal": 90, "milk": 244, "water": 237, "honey": 340, "maple syrup": 315, "cocoa powder": 85, "cocoa": 85, "oil": 218, "chocolate chips": 170, "peanut butter": 260, "yogurt": 245, "sour cream": 230, "cream": 238, "cheese": 113, "almonds": 143, "raisins": 145, "breadcrumbs": 108, "cornstarch": 128, "salt": 288}
SPOONS = {"cup": 1, "tablespoon": 16, "tbsp": 16, "teaspoon": 48, "tsp": 48}
GLYPH = {"\u00bd": "1/2", "\u00bc": "1/4", "\u00be": "3/4", "\u2153": "1/3", "\u2154": "2/3", "\u215b": "1/8", "\u215c": "3/8", "\u215d": "5/8", "\u215e": "7/8"}
Q = r"(\d+\s+\d/\d|\d+/\d+|\d+(?:\.\d+)?)"


def plain(q):
    for k, v in GLYPH.items():
        q = re.sub(r"(\d)?%s" % k, lambda m: (m[1] + " " if m[1] else "") + v, q)
    return q


def amount(t):
    return sum(Fraction(x) for x in t.split())


def kitchen(x):
    """1.5 is "1 1/2", the way measuring cups say it."""
    x = Fraction(x)
    best = min((Fraction(round(x * k), k) for k in (1, 2, 3, 4, 8)), key=lambda c: (abs(c - x), c.denominator))
    if abs(best - x) > Fraction(1, 50) or not best:
        return g(float(x))
    a, b = divmod(best.numerator, best.denominator)
    return "%d" % a if not b else ("%d " % a if a else "") + "%d/%d" % (b, best.denominator)


def ingredient(q):
    q = plain(q)
    what = next((k for k in CUP if re.search(r"\b%s\b" % k, q, I)), None)
    if not what:
        return None
    m = re.search(Q + r"\s*(cup|tablespoon|tbsp|teaspoon|tsp)s?\b", q, I) if re.search(r"\bgrams?\b|\bg\b|\bounces?\b|\boz\b|\bweigh", q, I) else None
    if m:
        w = float(amount(m[1])) * CUP[what] / SPOONS[m[2].lower()]
        return say("About **%s g**" % g(w), "A cup of %s is about %d g" % (what, CUP[what]), "That's %s oz" % g(w / 28.3495), "Scooping can pack it tighter, so a scale is better for baking")
    r = re.search(Q + r"\s*(g|grams?|oz|ounces?)\b", q, I)
    if r and re.search(r"\bcups?\b", q, I):
        w = float(amount(r[1])) * (28.3495 if r[2].lower().startswith("o") else 1)
        return say("About **%s**" % ("%s cup%s" % (kitchen(w / CUP[what]), "" if w <= CUP[what] * 1.01 else "s")), "A cup of %s is about %d g" % (what, CUP[what]))


def oven(q):
    m = re.search(r"\b(\d{2,3})\s*(?:\u00b0|degrees?)?\s*([FC])\b", q, I)
    if not m or not re.search(r"\bair[ -]?fr[iy]|\boven\b|\bgas mark\b|\bbake\b|\bconvection\b|\bfan\b", q, I):
        return None
    fa = int(m[1]) if m[2].upper() == "F" else int(m[1]) * 9 / 5 + 32
    if not 150 <= fa <= 600:
        return None
    c = (fa - 32) * 5 / 9
    five = lambda x: round(x / 5) * 5
    if re.search(r"\bair[ -]?fr[iy]|\bconvection\b|\bfan\b", q, I):
        t = re.search(r"\b(\d{1,3})\s*min", q, I)
        return say("Set it to **%d \u00b0F (%d \u00b0C)**" % (five(fa - 25), five((fa - 57) * 5 / 9)) + (", for about **%d minutes**" % round(int(t[1]) * 0.8) if t else ""), "Air fryers and fan ovens blow hot air around, so use 25 \u00b0F less" + (" and about 20% less time" if not t else " and 20% less time"), "Check early the first time")
    if not re.search(r"\b(?:in|to|as|convert|what)\b|=", q, I):
        return None
    gas = max(1, round((fa - 250) / 25)) if fa >= 275 else None
    return say("**%d \u00b0F** is **%d \u00b0C**" % (round(fa), five(c)) if m[2].upper() == "F" else "**%d \u00b0C** is **%d \u00b0F**" % (int(m[1]), five(fa)), *(["That's gas mark %d" % gas] if gas and gas <= 10 else []))


def recipe(q):
    q = plain(q)
    m = re.match(r"^\s*(?:please\s+|can you\s+)?(double|triple|halve|half|quadruple|scale|multiply|change|convert)\b(.{0,80}?):\s*(.+)$", q, I | re.S)
    if not m:
        return None
    word, how, rest = m[1].lower(), m[2], m[3]
    k = {"double": Fraction(2), "triple": Fraction(3), "halve": Fraction(1, 2), "half": Fraction(1, 2), "quadruple": Fraction(4)}.get(word)
    if not k:
        s = re.search(r"\bfrom\s+(\d+)\s*(?:servings?|people|cookies)?\s*to\s+(\d+)", how, I)
        x = re.search(r"\bby\s+" + Q, how, I)
        k = Fraction(int(s[2]), int(s[1])) if s and int(s[1]) else amount(x[1]) if x else None
    items = [x.strip() for x in re.split(r"\n|,(?!\d{3})|;", rest) if x.strip()]
    if not k or not any(re.match(Q, x) for x in items) or not (re.search(r"\brecipe\b|\bservings?\b|\bingredients?\b", how, I) or re.search(r"\b(?:cups?|tsp|tbsp|teaspoons?|tablespoons?|eggs?)\b", rest, I)):
        return None
    out = []
    for x in items:
        y = re.match(Q + r"\s*(.*)$", x, re.S)
        if y:
            n = amount(y[1]) * k
            t = re.sub(r"^(cup|teaspoon|tablespoon|egg|ounce|gram|clove|can|slice|stick)s?\b", lambda z: z[1] + ("s" if n > 1 else ""), y[2], flags=I)
            t = re.sub(r"^(\w+\s+)?(eggs?)\b", lambda z: (z[1] or "") + ("eggs" if n > 1 else "egg"), t, flags=I)
            if re.match(r"(?:\w+\s+)?eggs?\b", t, I) and n.denominator != 1:
                t += " (beat an egg and use part of it)"
            out.append("**%s** %s" % (kitchen(n), t))
        else:
            out.append(x)
    return say("Times %s:\n\n%s" % (kitchen(k), "\n".join("- " + x for x in out)), "Baking time doesn't change by the same amount. Start checking a bit earlier for less, and give it longer for more")


# ---------------------------------------------------------------- time and people
def at(t):
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?", t.strip(), I)
    if t.strip().lower() in ("noon", "midnight"):
        return 720 if t.strip().lower() == "noon" else 0
    if not m or int(m[1]) > 23 or int(m[2] or 0) > 59:
        return None
    h = int(m[1])
    if m[3]:
        if not 1 <= h <= 12:
            return None
        h = h % 12 + (12 if m[3][0].lower() == "p" else 0)
    return h * 60 + int(m[2] or 0)


def clock(m):
    m = round(m) % 1440
    return "%d:%02d %s" % (m // 60 % 12 or 12, m % 60, "AM" if m < 720 else "PM")


CLOCK = r"(\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.)|\d{1,2}:\d{2}|noon|midnight)"


def sleep(q):
    if not re.search(r"\b(?:sleep|slept|asleep|bed(?:time)?|wake|woke|nap)\b", q, I):
        return None
    t = [at(x) for x in re.findall(CLOCK, q, I)]
    if len(t) == 2 and None not in t and re.search(r"\bhow (?:long|much|many)\b", q, I):
        n = (t[1] - t[0]) % 1440
        return say("**%d hours and %d minutes**" % (n // 60, n % 60), "From %s to %s" % (clock(t[0]), clock(t[1])), "Teenagers need 8 to 10 hours, and adults 7 to 9")
    if len(t) != 1 or t[0] is None or not re.search(r"\bwhat time\b|\bwhen\b|\bbedtime\b", q, I):
        return None
    if re.search(r"\b(?:wake up|get up|be up|up)\s+(?:at|by)\b", q, I):
        return say("Go to bed at **%s** or **%s**" % (clock(t[0] - 9 * 60 - 15), clock(t[0] - 450 - 15)), "That's 9 hours or 7\u00bd hours of sleep, plus 15 minutes to fall asleep", "Sleep comes in cycles of about 90 minutes, and it's easier to wake up between them. That differs from person to person", "Teenagers need 8 to 10 hours, and adults 7 to 9")
    if re.search(r"\b(?:bed|asleep|sleep)\s+(?:at|by)\b", q, I):
        return say("Wake up at **%s** or **%s**" % (clock(t[0] + 450 + 15), clock(t[0] + 540 + 15)), "That's 7\u00bd or 9 hours of sleep, plus 15 minutes to fall asleep", "Teenagers need 8 to 10 hours, and adults 7 to 9")


MONTHS = "january february march april may june july august september october november december".split()


def date(q):
    m = re.search(r"\b(%s)\w*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b" % "|".join(x[:3] for x in MONTHS), q, I)
    if m:
        mo, day, y = next(i for i, x in enumerate(MONTHS) if x.startswith(m[1].lower())) + 1, int(m[2]), int(m[3])
    else:
        m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", q) or re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", q)
        if not m:
            return None
        mo, day, y = (int(m[1]), int(m[2]), int(m[3])) if len(m[1]) < 3 else (int(m[2]), int(m[3]), int(m[1]))
    try:
        return datetime.date(y, mo, day)
    except ValueError:
        return None


def long_date(x):
    return x.strftime("%A, %B ") + "%d, %d" % (x.day, x.year)


def birthday(born, year):
    try:
        return born.replace(year=year)
    except ValueError:                                           # (February 29)
        return datetime.date(year, 3, 1)


def age(q):
    b, t = date(q), datetime.date.today()
    if not b or not re.search(r"\b(?:born|birthday|how old|age)\b", q, I) or not re.search(r"\bhow old\b|\bage\b", q, I) or b > t:
        return None
    last = birthday(b, t.year)
    last = last if last <= t else birthday(b, t.year - 1)
    y = last.year - b.year
    months = (t.year - last.year) * 12 + t.month - last.month - (t.day < last.day)
    nxt = birthday(b, last.year + 1)
    return say("**%d years%s old**" % (y, " and %s" % one_of(months, "month") if months else ""), "Born on a %s, %s days ago" % (b.strftime("%A"), "{:,}".format((t - b).days)), "Happy birthday!" if last == t else "Turning %d in %s, on a %s" % (y + 1, one_of((nxt - t).days, "day"), nxt.strftime("%A")))


def workdays(q):
    m = re.search(r"\b(\d{1,4})\s+(?:business|working|work|school|week)\s*days?\b", q, I)
    if not m or not re.search(r"\bfrom\b|\bafter\b|\bin\b|\bago\b|\bbefore\b", q, I) or re.search(r"\bhow many\b", q, I):
        return None
    t, n, step = date(q) or datetime.date.today(), int(m[1]), -1 if re.search(r"\bago\b|\bbefore\b", q, I) else 1
    if n > 2000:
        return None
    start = t
    while n:
        t += datetime.timedelta(days=step)
        n -= t.weekday() < 5
    return say("**%s**" % long_date(t), "Counting Monday to Friday %s %s. Holidays aren't left out" % ("back from" if step < 0 else "from", long_date(start)))


def leap(q):
    if not re.search(r"\bleap year\b", q, I):
        return None
    y = datetime.date.today().year
    is_ = lambda x: x % 4 == 0 and (x % 100 != 0 or x % 400 == 0)
    if re.search(r"\bnext\b", q, I):
        n = next(x for x in range(y + 1, y + 10) if is_(x))
        return say("**%d**" % n, "%d %s one" % (y, "is also" if is_(y) else "isn't"))


def time_spent(q):
    m = re.search(N + r"\s*(hours?|hrs?|minutes?|mins?)\s*(?:a|per|each|every)\s*day\b", q, I)
    if not m or not re.search(r"\b(?:year|month|week|lifetime|life)\b", q, I) or re.search(r"\$|\bread\b|\bpages?\b|\bwatts?\b|\bW\b", q):
        return None
    h = f(m[1]) / (60 if m[2].lower().startswith("m") else 1)
    if h > 24:
        return None
    return say("**%s hours a year**, which is %s whole days" % (g(h * 365), g(h * 365 / 24)), "%s hours a week, and %s a month" % (g(h * 7), g(h * 365 / 12)))


# ---------------------------------------------------------------- getting around
def drive(q):
    dist, sp = re.search(N + r"\s*(miles?|mi|km|kilomet(?:er|re)s?)\b(?!\s*(?:per|an|/)\s*h)", q, I), re.search(N + r"\s*(mph|km/h|kph|kmh|miles (?:per|an) hour)\b", q, I)
    if not dist or not sp or not f(sp[1]) or not re.search(r"\bhow long\b|\bhow much time\b|\bwhen\b", q, I):
        return None
    km = lambda u: 1 if u.lower().startswith("k") else 1.609344
    h = f(dist[1]) * km(dist[2]) / (f(sp[1]) * km(sp[2]))
    m = round(h * 60)
    go = re.search(r"\bleav\w*\s+at\s+" + CLOCK, q, I)
    text = "**%s**" % (one_of(m // 60, "hour") if m >= 60 and not m % 60 else "%d h %d min" % (m // 60, m % 60) if m >= 60 else "%d minutes" % m)
    return say(text + (", so you get there at **%s**" % clock(at(go[1]) + m) if go and at(go[1]) is not None else ""), "%s %s \u00f7 %s %s" % (g(f(dist[1])), dist[2], g(f(sp[1])), sp[2]), "Stops and traffic come on top of that")


def fuel(q):
    dist, mpg, price = re.search(N + r"\s*(?:miles?|mi)\b(?!\s*per)", q, I), re.search(N + r"\s*(?:mpg|miles (?:per|a) gallon)\b", q, I), re.search(MONEY + r"\s*(?:a|per|/)?\s*(?:gallon|gal)\b", q, I)
    if not dist or not mpg or not f(mpg[1]):
        return None
    gal = f(dist[1]) / f(mpg[1])
    return say("**%s gallons**" % g(gal) + (", which costs **%s**" % d(gal * f(price[1])) if price else ""), "%s miles \u00f7 %s miles a gallon" % (g(f(dist[1])), g(f(mpg[1]))), *(["%s to drive there and back" % d(2 * gal * f(price[1]))] if price else []))


RACES = {"5k": 5, "10k": 10, "half marathon": 21.0975, "marathon": 42.195, "mile": 1.609344}


def pace(q):
    race = next((v for k, v in RACES.items() if re.search(r"\b%s\b" % k, q, I)), None)
    m = re.search(N + r"\s*(miles?|mi|km|k)\b", q, I)
    km = race or m and f(m[1]) * (1.609344 if m[2].lower().startswith("m") else 1)
    t = re.search(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?\b", q)
    mins = (int(t[1]) * 60 + int(t[2]) + int(t[3]) / 60 if t[3] else int(t[1]) + int(t[2]) / 60) if t else None
    if mins is None:
        h, n = re.search(N + r"\s*(?:hours?|hrs?|h)\b", q, I), re.search(N + r"\s*(?:min(?:ute)?s?)\b", q, I)
        mins = (f(h[1]) * 60 if h else 0) + (f(n[1]) if n else 0)
    if not km or not mins or not re.search(r"\bpace\b", q, I):
        return None
    p = lambda x: "%d:%02d" % divmod(round(x * 60), 60)
    if re.search(r"\bpace (?:of|at)\b|\bat an? .*\bpace\b", q, I) and race:
        per = 1.609344 if re.search(r"\bmile\b", q, I) else 1
        total = mins / per * km
        return say("**%s**" % ("%d:%02d:%02d" % (total // 60, total % 60, round(total * 60) % 60) if total >= 60 else p(total)), "At %s for each %s" % (p(mins), "mile" if per > 1 else "km"))
    return say("**%s for each mile**, or **%s for each km**" % (p(mins / km * 1.609344), p(mins / km)), "That's %s mph (%s km/h)" % (g(km / 1.609344 / mins * 60), g(km / mins * 60)))


def steps(q):
    s, m = re.search(r"\b(\d[\d,]*)\s+steps\b", q, I), re.search(N + r"\s*(miles?|km|kilomet(?:er|re)s?)\b", q, I)
    if s and re.search(r"\b(?:miles?|km|kilomet\w+|how far)\b", q, I):
        return say("About **%s miles** (%s km)" % (g(f(s[1]) / 2100), g(f(s[1]) / 2100 * 1.609344)), "At about 2,100 steps a mile. It's more if you're short, and less if you're tall")
    if m and re.search(r"\bhow many steps\b|\bin steps\b", q, I):
        mi = f(m[1]) / (1 if m[2].lower().startswith("m") else 1.609344)
        return say("About **%s steps**" % "{:,}".format(round(mi * 2100, -2 if mi * 2100 < 20000 else -3) if mi * 2100 >= 1000 else round(mi * 2100)).replace(".0", ""), "At about 2,100 steps a mile. It's more if you're short, and less if you're tall")


# ---------------------------------------------------------------- the house
def electricity(q):
    w, h = re.search(N + r"\s*(k?)W(?:atts?)?\b(?!h)", q, I), re.search(N + r"\s*(?:hours?|hrs?|h)\b(\s*(?:a|per|each|every)\s*day)?", q, I)
    if not w or not h or not re.search(r"\bcosts?\b|\belectric|\bbill\b", q, I):
        return None
    c, m = re.search(N + r"\s*(?:cents?|\u00a2)", q, I), re.search(MONEY + r"\s*(?:a|per|/)\s*kwh", q, I)
    rate = f(c[1]) / 100 if c else f(m[1]) if m else 0.17
    kwh = f(w[1]) * (1 if w[2] else 0.001) * f(h[1])
    note = "%s kWh \u00d7 %s cents" % (g(kwh), g(rate * 100)) + ("" if c or m else ". I used 17 cents, about normal in the USA: your bill says yours")
    if h[2]:
        return say("**%s a day**, or **%s a month**" % (d(kwh * rate), d(kwh * rate * 365 / 12)), note)
    return say("**%s**" % (d(kwh * rate) if kwh * rate >= 0.01 else "Less than a cent"), note)


def paint(q):
    r = re.search(N + r"\s*(?:x|\u00d7|by)\s*" + N + r"\s*(ft|feet|foot|m|met(?:er|re)s?)?\b", q, I)
    if not r or not re.search(r"\bpaint\b", q, I) or not re.search(r"\broom\b|\bwalls?\b", q, I) or not re.search(r"\bhow much\b|\bgallons?\b|\bliters?\b", q, I):
        return None
    metric = bool(r[3] and r[3].lower().startswith("m"))
    h = re.search(N + r"\s*(?:ft|feet|foot|m|met(?:er|re)s?)?\s*(?:high|tall|ceilings?)", q, I)
    tall = f(h[1]) if h else 2.4 if metric else 8
    area = 2 * (f(r[1]) + f(r[2])) * tall
    if metric:
        return say("About **%s liters** for 2 coats" % g(math.ceil(area * 2 / 10 * 2) / 2), "The walls are %s m\u00b2, and a liter covers about 10 m\u00b2" % g(area), "I didn't take off doors and windows, so there's a little extra")
    return say("About **%s** for 2 coats" % one_of(math.ceil(area * 2 / 350), "gallon"), "The walls are %s square feet, and a gallon covers about 350" % g(area), "I didn't take off doors and windows, so there's a little extra", *([] if h else ["I assumed 8-foot ceilings"]))


def pizza(q):
    if not re.search(r"\bpizzas?\b", q, I):
        return None
    w = {"one": 1, "a": 1, "an": 1, "two": 2, "three": 3, "four": 4}
    rows = [(w.get((n or "one").lower()) or int(n), f(s)) for n, s in re.findall(r"(?:\b(one|two|three|four|an?|\d)\s+)?" + N + r"[ -]*(?:inch|in\b|\"|\u2033)", q, I)]
    if len(rows) != 2:
        return None
    a = [n * math.pi * s * s / 4 for n, s in rows]
    t = ["%d \u00d7 %s inch" % (n, g(s)) if n > 1 else "the %s inch" % g(s) for n, s in rows]
    k = 0 if a[0] >= a[1] else 1
    if abs(a[0] - a[1]) < 0.5:
        return say("They're **the same size**")
    return say("**%s** is bigger, by %s%%" % (t[k][0].upper() + t[k][1:], g(100 * (a[k] / a[1 - k] - 1))), *("%s: %d square inches" % (x, round(y)) for x, y in zip(t, a)), "Twice as wide is four times as much pizza")


def shoes(q):
    m = re.search(r"\b(US|EU|UK)\s*(?:(?:men'?s|women'?s)\s*)?(?:shoe\s*)?(?:size\s*)?(\d{1,2}(?:\.5)?)\b|\b(?:shoe )?size\s*(\d{1,2}(?:\.5)?)\s*(US|EU|UK)\b", q, I)
    if not m or not re.search(r"\bshoes?\b|\bsneakers?\b|\bboots?\b", q, I):
        return None
    kind, n = (m[1] or m[4]).upper(), float(m[2] or m[3])
    half = lambda x: g(round(x * 2) / 2)
    inch = {"US": lambda w: (n + (21 if w else 22)) / 3, "UK": lambda w: (n + 23) / 3, "EU": lambda w: (n / 1.5 - 1.5) / 2.54}[kind]
    if not 1 <= n <= 60 or kind != "EU" and n > 18 or kind == "EU" and n < 15:
        return None
    who = [True] if re.search(r"\bwom[ea]n", q, I) else [False] if re.search(r"\bm[ea]n'?s?\b", q, I) else [False, True]
    out = []
    for w in who:
        x = inch(w)
        all_ = {"US": half(3 * x - (21 if w else 22)), "UK": half(3 * x - 23), "EU": half(1.5 * (x * 2.54 + 1.5))}
        out.append("%s: %s, for a foot of about %s cm" % ("Women's" if w else "Men's", ", ".join("**%s %s**" % (k, v) for k, v in all_.items() if k != kind), g(x * 2.54)))
    return say("About:\n\n" + "\n".join("- " + x for x in out), "Every brand is a little different, so check theirs, and measure your foot")


def feels(q):
    t = re.search(r"([-\u2212]?\d{1,3}(?:\.\d+)?)\s*(?:\u00b0|degrees?)?\s*([FC])\b", q, I)
    wind, wet = re.search(N + r"\s*(mph|km/h|kph)\b", q, I), re.search(N + r"\s*%", q)
    if not t or not re.search(r"\bfeels? like\b|\bwind ?chill\b|\bheat index\b", q, I) or not (wind or wet):
        return None
    v = float(t[1].replace("\u2212", "-"))
    x = v if t[2].upper() == "F" else v * 9 / 5 + 32
    show = lambda y: "%d \u00b0F (%d \u00b0C)" % (round(y), round((y - 32) * 5 / 9))
    if wind and x <= 50:
        w = f(wind[1]) / (1 if wind[2].lower() == "mph" else 1.609344)
        if w < 3:
            return say("It feels like the real temperature, **%s**, because there's almost no wind" % show(x))
        y = 35.74 + 0.6215 * x - 35.75 * w ** 0.16 + 0.4275 * x * w ** 0.16
        return say("It feels like **%s**" % show(y), "The wind chill formula of the National Weather Service", *(["Skin can freeze in 30 minutes. Cover your face and hands"] if y <= -18 else []))
    if wet and x >= 80 and 0 <= f(wet[1]) <= 100:
        r = f(wet[1])
        y = -42.379 + 2.04901523 * x + 10.14333127 * r - 0.22475541 * x * r - 6.83783e-3 * x * x - 5.481717e-2 * r * r + 1.22874e-3 * x * x * r + 8.5282e-4 * x * r * r - 1.99e-6 * x * x * r * r
        y = max(y, x) if r >= 40 else y
        return say("It feels like **%s**" % show(y), "The heat index formula of the National Weather Service, in the shade", *(["That's dangerous heat: drink water, and take breaks in the shade"] if y >= 103 else []))


def pet(q):
    m = re.search(N + r"[ -]*(?:years?|yrs?)?[ -]*(?:old)?\s*(dog|cat)\b|\b(dog|cat)\b.{0,20}?" + N + r"\s*(?:years?|yrs?)?\b", q, I)
    if not m or not re.search(r"\b(?:human|people|dog|cat) years\b", q, I):
        return None
    n, k = f(m[1] or m[4]), (m[2] or m[3]).lower()
    if not 0 < n <= 30:
        return None
    first = 15 * n if n <= 1 else 15 + 9 * (n - 1) if n <= 2 else None
    if k == "cat":
        return say("About **%d** in human years" % round(first if first is not None else 24 + 4 * (n - 2)), "15 for the first year, 9 for the second, and 4 for every year after that")
    return say("About **%d** in human years" % round(first if first is not None else 24 + 5 * (n - 2)), "15 for the first year, 9 for the second, and about 5 for every year after that", *(["Small dogs age slower (about %d), and big dogs faster (about %d)" % (24 + 4 * (n - 2), 24 + 7 * (n - 2))] if n > 2 else []))


def charge(q):
    b, w = re.search(N + r"\s*mAh\b", q, I), re.search(N + r"\s*W(?:atts?)?\b", q, I)
    if not b or not w or not f(w[1]) or not re.search(r"\bcharg", q, I) or re.search(r"\b\d+S\b|\blipo\b", q, I):
        return None
    wh = f(b[1]) * 3.85 / 1000
    m = wh / f(w[1]) * 60 * 1.35
    return say("About **%s**" % ("%d minutes" % (round(m / 5) * 5) if m < 90 else "%s hours" % g(m / 60)), "The battery holds %s Wh, and about a quarter is lost as heat and at the slow end" % g(wh), "Phones slow down after 80%, and many can't take the charger's full power")


def moon(q):
    if not re.search(r"\bmoon\b", q, I) or not re.search(r"\bphase\b|\bfull moon\b|\bnew moon\b", q, I) or not re.search(r"\b(?:tonight|today|now|next|when|current)\b", q, I) and not date(q):
        return None
    month = 29.530588853
    t = date(q)
    now = datetime.datetime.combine(t, datetime.time(20), datetime.timezone.utc) if t else datetime.datetime.now(datetime.timezone.utc)
    old = ((now - datetime.datetime(2000, 1, 6, 18, 14, tzinfo=datetime.timezone.utc)).total_seconds() / 86400) % month
    phase = ["new moon", "waxing crescent", "first quarter", "waxing gibbous", "full moon", "waning gibbous", "last quarter", "waning crescent"][(0 if old < 1 or old > month - 1 else 1 if old < 6.4 else 2 if old < 8.4 else 3 if old < 13.8 else 4 if old < 15.8 else 5 if old < 21.1 else 6 if old < 23.1 else 7)]
    lit = 50 * (1 - math.cos(2 * math.pi * old / month))
    full, new = (month / 2 - old) % month, (month - old) % month
    when = lambda k: long_date((now + datetime.timedelta(days=k)).date())
    return say("It's a **%s**, about %d%% lit" % (phase, round(lit)), "The next full moon is around %s" % when(full), "The next new moon is around %s" % when(new), "This can be off by a day")


# ---------------------------------------------------------------- picking and sharing
def teams(q):
    m = re.search(r"\b(?:split|divide|put|make|sort)\s+(.+?)\s+in(?:to)?\s+(\d{1,2}|two|three|four)\s+(?:\w+\s+)?(?:teams?|groups?)\b", q, I | re.S) or re.search(r"\b(\d{1,2}|two|three|four)\s+(?:\w+\s+)?(?:teams?|groups?)\s+(?:from|of|with|out of|for)\s*:?\s*(.+)$", q, I | re.S)
    if not m:
        return None
    a, b = (m[1], m[2]) if not re.fullmatch(r"\d{1,2}|two|three|four", m[1], I) else (m[2], m[1])
    who, n = names(a), {"two": 2, "three": 3, "four": 4}.get(b.lower()) or int(b)
    if not 2 <= n <= len(who):
        return None
    rng.shuffle(who)
    return say("\n".join("- **Team %d:** %s" % (k + 1, ", ".join(who[k::n])) for k in range(n)), "Picked by chance, and fair: everyone had the same odds")


def santa(q):
    m = re.search(r"\bsecret santa\b.*?(?:for|with|between|among|:)\s*:?\s*(.+)$", q, I | re.S)
    who = names(m[1]) if m else []
    if len(who) < 3 or len({w.lower() for w in who}) != len(who):
        return None
    order = who[:]
    rng.shuffle(order)
    give = {a: b for a, b in zip(order, order[1:] + order[:1])}
    return say("\n".join("- **%s** gives to **%s**" % (w, give[w]) for w in who), "Nobody got themselves", "Everyone who reads this sees it all, so have one person send each name in a private message")


def chores(q):
    m = re.search(r"\bchores?\b.{0,20}?\b(?:for|between|among)\s+(.+?)\s*(?::|\bwith\b|\bdoing\b)\s*(.+)$", q, I | re.S)
    who, what = (names(m[1]), [x.strip(" .") for x in re.split(r",\s*(?:and\s+)?|\s+and\s+|\n", m[2]) if x.strip(" .")]) if m else ([], [])
    if not 2 <= len(who) <= 10 or not 1 <= len(what) <= 15:
        return None
    rows = ["| %s | %s |" % (c, " | ".join(who[(i + w) % len(who)] for w in range(len(who)))) for i, c in enumerate(what)]
    return say("| Chore | %s |\n|%s\n%s" % (" | ".join("Week %d" % (w + 1) for w in range(len(who))), "---|" * (len(who) + 1), "\n".join(rows)), "Everyone gets every chore once in %d weeks. Then it starts again" % len(who))


TOOLS = [owes, bogo, discount, tax, bill, cheaper, change, saving, pay, repeating, budget, recipe, ingredient, oven, sleep, pet, age, workdays, leap, electricity, time_spent, fuel, pace, drive, steps, paint, pizza, shoes, feels, charge, moon, teams, santa, chores]
WRITING = re.compile(r"```|^\s*(?:write|draw|code|program|build|generate|remind)\b|\b(?:essay|story|poem|python|javascript)\b", I)


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 1500 or WRITING.search(q):
        return None
    for t in TOOLS if len(q) <= 400 else [recipe, teams, santa, chores]:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError):
            r = None
        if r:
            return r
    return None
