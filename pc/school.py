"""Extra features 31 to 65: exact answers for school. Like workshop.py, each tool needs its own words and its numbers."""
import datetime
import itertools
import math
import re
import statistics

from workshop import I, N, f, g, say as _say

NEG = r"([-\u2212]?\d+(?:\.\d+)?)"
z = lambda t: float(t.replace("\u2212", "-"))
UP = str.maketrans("0123456789-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b")
DOWN = str.maketrans("0123456789", "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")


def say(text, *steps):
    return {**_say(text, *steps), "kind": "workshop"}


def nums(t):
    return [f(x) for x in re.findall(r"(?<![\w.])" + N + r"(?![\w])", t)]


# ---------------------------------------------------------------- grades
def letter(p):
    return next(l for l, low in (("A", 90), ("B", 80), ("C", 70), ("D", 60), ("F", -1)) if p >= low)


def test_score(q):
    m = re.search(N + r"\s*(?:out\s+of|/)\s*" + N, q, I)
    if not m or not re.search(r"\b(?:test|quiz|exam|score|grade|percent(?:age)?|points?|homework|assignment)\b|%", q, I) or f(m[2]) == 0:
        return None
    p = 100 * f(m[1]) / f(m[2])
    return say("%s out of %s is **%s%%**, usually %s **%s**" % (g(f(m[1])), g(f(m[2])), g(p, 4), "an" if letter(p) in "AF" else "a", letter(p)), "%s \u00f7 %s \u00d7 100" % (g(f(m[1])), g(f(m[2]))), "That's with 90, 80, 70 and 60 as the lines. Your school may use others")


POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}


def gpa(q):
    if not re.search(r"\bGPA\b|\bgrade point average\b", q, I):
        return None
    got = re.findall(r"(?<![A-Za-z])((?:AP|IB|[Hh]onou?rs)\s+(?:\w+\s+)?)?([A-DF])([+\-\u2212]?)(?![A-Za-z])", q)
    if len(got) < 2:
        return None
    base = [min(4.0, max(0, POINTS[l] + (0.3 if s == "+" and l != "F" else -0.3 if s and s != "+" and l not in "F" else 0))) for _, l, s in got]
    extra = [0 if l == "F" else 1.0 if re.match(r"AP|IB", h or "") else 0.5 if h else 0 for h, l, _ in got]
    n = len(got)
    text = "Your GPA is **%.2f**" % (sum(base) / n)
    if any(extra):
        text += ", or **%.2f** weighted" % ((sum(base) + sum(extra)) / n)
    return say(text, "(%s) \u00f7 %d" % (" + ".join("%.1f" % b for b in base), n), "That's on the usual 4.0 scale, with every class counting the same", *(["Weighted adds 1 for AP or IB and 0.5 for honors. Schools differ"] if any(extra) else []))


def weighted(q):
    got = re.findall(N + r"\s*%?\s*,?\s*(?:\(|(?:and |which |that )?(?:is |are |it's |they're )?)(?:worth|weighted(?: at)?|weight(?: of)?|counts?(?: for)?|counting(?: for)?)\s*" + N + r"\s*%", q, I)
    if len(got) < 2:
        return None
    rows = [(f(a), f(b)) for a, b in got]
    w = sum(b for _, b in rows)
    if not 0 < w <= 100.01:
        return say("Those weights add up to %s%%, and they can't be more than 100%%" % g(w))
    p = sum(a * b for a, b in rows) / w
    return say("Your grade is **%s%%**, usually %s **%s**%s" % (g(p, 4), "an" if letter(p) in "AF" else "a", letter(p), "" if w > 99.9 else ", from the %s%% that's graded so far" % g(w)), " + ".join("%s \u00d7 %s%%" % (g(a), g(b)) for a, b in rows) + (" = %s" % g(p, 4) if w > 99.9 else ", divided by %s%%" % g(w)))


def final_exam(q):
    w = re.search(r"\bfinal\b", q, I) and (re.search(r"\b(?:worth|counts?(?: for)?|weighs?|weighted(?: at)?|is)\s+" + N + r"\s*%", q[re.search(r"\bfinal\b", q, I).start():], I))
    now = re.search(r"\b(?:have|got|at|current(?:ly)?(?: grade)?(?: is)?|grade is|with)\s+(?:an?\s+)?" + N + r"\s*%?", q, I)
    q = q.replace(w[0], " ") if w else q                         # ("counts for 20%" isn't the goal)
    want = re.search(r"\b(?:for|get|want|keep|reach|end(?: up)? with|finish with)\s+(?:an?\s+)?" + N + r"\s*%?(?!\s*(?:of|worth))", q, I) or re.search(r"\b(?:for|get|want|keep|reach)\s+(?:an?\s+)(A|B|C|D)\b", q)
    if not w or not now or not want or not re.search(r"\bneed\b|\bhave to\b|\bmust\b", q, I):
        return None
    share, have, goal = f(w[1]) / 100, f(now[1]), {"A": 90, "B": 80, "C": 70, "D": 60}[want[1]] if want[1] in "ABCD" else f(want[1])
    if not 0 < share < 1:
        return None
    need = (goal - have * (1 - share)) / share
    how = "(%s \u2212 %s \u00d7 %s%%) \u00f7 %s%%" % (g(goal), g(have), g(100 - share * 100), g(share * 100))
    if need > 100:
        return say("You'd need **%s%%** on the final, so %s%% isn't possible without extra credit" % (g(need, 4), g(goal)), how, "With 100%% on the final, you'd end with %s%%" % g(have * (1 - share) + 100 * share, 4))
    if need <= 0:
        return say("You'd get %s%% **even with a 0** on the final" % g(goal), how)
    return say("You need **%s%%** on the final" % g(need, 4), how)


def next_test(q):
    m = re.search(r"\bneed\b.*\b(?:next|last|final|\d(?:th|rd|nd|st)|one more)\b", q, I) and re.search(N + r"\s*%?\s*(?:average|avg|mean)\b|\b(?:average|avg|mean)\s+(?:of|to)\s+(?:an?\s+)?" + N, q, I)
    if not m:
        return None
    goal = f(m[1] or m[2])
    rest = q[:m.start(1) if m[1] else m.start(2)] + " " + q[m.end(1) if m[1] else m.end(2):]
    scores = nums(re.sub(r"\b\d(?:th|rd|nd|st)\b", "", rest))
    if len(scores) < 2:
        return None
    need = goal * (len(scores) + 1) - sum(scores)
    how = "%s \u00d7 %d \u2212 (%s)" % (g(goal), len(scores) + 1, " + ".join(map(g, scores)))
    if need > 100:
        return say("You'd need **%s**, so one test isn't enough for an average of %s" % (g(need, 4), g(goal)), how)
    return say("You need **%s** on the next one" % g(max(0, need), 4), how, "Your average is %s now" % g(sum(scores) / len(scores), 4))


def drop_lowest(q):
    m = re.search(r"\b(?:drop\w*|without|ignor\w+|leav\w+ out)\b.{0,25}\blowest\b|\blowest\b.{0,25}\b(?:drop\w*|taken out|removed|doesn't count)\b", q, I)
    s = nums(q)
    if not m or len(s) < 3 or not re.search(r"\b(?:average|avg|mean|grade)\b", q, I):
        return None
    low = min(s)
    kept = sorted(s, reverse=True)[:-1]
    return say("Without the %s, your average is **%s**" % (g(low), g(sum(kept) / len(kept), 4)), "(%s) \u00f7 %d" % (" + ".join(map(g, kept)), len(kept)), "With it, it would be %s" % g(sum(s) / len(s), 4))


# ---------------------------------------------------------------- reading, writing, time
def pages_words(q):
    single = bool(re.search(r"\bsingle[ -]?spac", q, I))
    per = 500 if single else 250
    w, p = re.search(N + r"[ -]*words?\b", q, I), re.search(N + r"[ -]*pages?\b", q, I)
    note = "About %d words fit on a %s-spaced page (Times New Roman or Arial, size 12)" % (per, "single" if single else "double")
    if w and re.search(r"\bhow many pages\b|\bin pages\b|\bpages is\b", q, I):
        return say("That's about **%s pages**" % g(f(w[1]) / per, 2 if f(w[1]) / per < 10 else 3), note)
    if p and re.search(r"\bhow many words\b|\bin words\b", q, I):
        return say("That's about **%s words**" % g(f(p[1]) * per, 4), note)


def clock(minutes):
    s = round(minutes * 60)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return " ".join(x for x in ("%d h" % h if h else "", "%d min" % m if m else "", "%d s" % s if s and not h else "") if x) or "0 s"


def speech(q):
    w = re.search(N + r"[ -]*words?\b", q, I)
    if w and re.search(r"\b(?:say|speak|speech|talk|present|presentation|read (?:it )?(?:out loud|aloud)|video|script)\b", q, I) and re.search(r"\bhow long\b|\btime\b|\bminutes\b", q, I):
        n = f(w[1])
        return say("About **%s**" % clock(n / 140), "At a normal 140 words a minute. Slow (110) is %s, and fast (170) is %s" % (clock(n / 110), clock(n / 170)))
    m = re.search(N + r"[ -]*(?:min(?:ute)?s?)\b", q, I)
    if m and re.search(r"\bhow many words\b", q, I) and re.search(r"\b(?:speech|talk|presentation|video|script)\b", q, I):
        return say("About **%s words**" % g(f(m[1]) * 140, 3), "At a normal 140 words a minute")


def reading_time(q):
    p, w = re.search(N + r"[ -]*pages?\b", q, I), re.search(N + r"[ -]*words?\b", q, I)
    if not (p or w) or not re.search(r"\bread(?:ing)?\b", q, I) or not re.search(r"\bhow long\b|\breading time\b", q, I) or re.search(r"\baloud\b|\bout loud\b", q, I):
        return None
    n = f(p[1]) * 275 if p else f(w[1])
    return say("About **%s**" % clock(n / 240), "At 240 words a minute%s" % (", with about 275 words on a book page" if p else ""), "Textbooks take about twice as long")


def pages_a_day(q):
    p = re.search(N + r"[ -]*pages?\b", q, I)
    if not p or not re.search(r"\b(?:a|per|each|every) day\b|\bdaily\b", q, I):
        return None
    d = re.search(r"\bin\s+(\d{1,3})\s+days?\b", q, I)
    if d:
        days, until = int(d[1]), ""
    else:
        import studytools
        when = studytools._when(q, datetime.date.today())
        if not when or (when - datetime.date.today()).days < 1:
            return None
        days, until = (when - datetime.date.today()).days, ", if you start today and finish the day before %s" % (when.strftime("%A, %B ") + str(when.day))
    if days < 1:
        return None
    return say("Read **%d pages a day**%s" % (math.ceil(f(p[1]) / days), until), "%s pages \u00f7 %d days, rounded up" % (g(f(p[1]), 5), days), "That's about %s a day" % clock(math.ceil(f(p[1]) / days) * 275 / 240))


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if re.search(r"[^aeiouyl]e$|[^aeiouy]es$|[^td]ed$", w) and len(w) > 3 else 0)
    return max(1, n)


def reading_level(q):
    m = re.search(r"\b(?:reading level|readability|grade level)\b[^:]{0,40}:\s*(.+)$", q, I | re.S)
    if not m:
        return None
    text = m[1].strip()
    words, ends = re.findall(r"[A-Za-z][A-Za-z'\u2019-]*", text), [x for x in re.split(r"[.!?]+(?:\s|$)", text) if re.search(r"[A-Za-z]", x)]
    if len(words) < 8:
        return say("Give me at least a sentence or two, and I can work out its reading level")
    syl = sum(map(syllables, words))
    grade = 0.39 * len(words) / len(ends) + 11.8 * syl / len(words) - 15.59
    where = "kindergarten" if grade < 0.5 else "grade %d" % round(grade) if grade < 12.5 else "college"
    long_ = max(ends, key=lambda x: len(x.split())).split()
    return say("It reads like **%s** (Flesch-Kincaid %.1f)" % (where, max(0, grade)), "%d words in %d sentence%s: %s words in each, and %s syllables in each word" % (len(words), len(ends), "" if len(ends) == 1 else "s", g(len(words) / len(ends)), g(syl / len(words))), "Short sentences and short words make it easier", *(["The longest sentence has %d words" % len(long_)] if len(long_) > 25 else []), *(["With so little text, this is a rough guess"] if len(words) < 60 else []))


def minutes_in(q):
    h, m = re.search(N + r"\s*(?:h|hrs?|hours?)\b", q, I), re.search(N + r"\s*(?:min(?:ute)?s?)\b", q, I)
    return (f(h[1]) * 60 if h else 0) + (f(m[1]) if m else 0)


def pomodoro(q):
    t = minutes_in(q)
    if not re.search(r"\bpomodoros?\b", q, I) or not 25 <= t <= 720:
        return None
    rows, at, n = [], 0, 0
    while at + 25 <= t:
        n += 1
        rows.append("%s to %s: work" % (clock(at) if at else "Start", clock(at + 25)))
        at += 25
        rest = 15 if n % 4 == 0 else 5
        if at + rest + 25 <= t:
            rows.append("%s to %s: %s break" % (clock(at), clock(at + rest), "long" if rest == 15 else "short"))
        at += rest
    return say("**%d pomodoro%s** fit in %s: that's %s of work" % (n, "" if n == 1 else "s", clock(t), clock(n * 25)), *rows[:30])


def split_time(q):
    m = re.search(r"\b(?:split|divide|share)\b.*?\b(?:between|among|across|for|into)\s+(.+?)[.?!]*$", q, I)
    t = minutes_in(q)
    if not m or not t:
        return None
    subjects = [s.strip() for s in re.split(r",\s*(?:and\s+)?|\s+and\s+", m[1]) if s.strip()]
    if not 2 <= len(subjects) <= 12 or any(len(s.split()) > 4 for s in subjects) or re.search(r"\d", m[1]):
        return None
    each = math.floor((t - 5 * (len(subjects) - 1)) / len(subjects) / 5) * 5
    if each < 5:
        return say("%s is too short for %d subjects. Pick the %d most important ones" % (clock(t), len(subjects), max(1, int((t + 5) // 10))))
    rows, at = [], 0
    for s in subjects:
        rows.append("%s to %s: %s" % (clock(at) if at else "Start", clock(at + each), s))
        at += each + 5
    return say("**%s for each**, with a 5-minute break in between" % clock(each), *rows)


# ---------------------------------------------------------------- math
def points(q):
    return [(z(a), z(b)) for a, b in re.findall(r"\(\s*" + NEG + r"\s*,\s*" + NEG + r"\s*\)", q)]


sg = lambda x: g(x, 4).replace("-", "\u2212")


def frac(x):
    from fractions import Fraction
    k = Fraction(x).limit_denominator(1000)
    return str(k).replace("-", "\u2212") if abs(float(k) - x) < 1e-9 else sg(x)


def two_points(q):
    p = points(q)
    if len(p) != 2:
        return None
    (a, b), (c, d) = p
    if re.search(r"\bslope\b|\bequation\b|\bline\b", q, I):
        if a == c:
            return say("The slope is **undefined**, because the line goes straight up. Its equation is **x = %s**" % sg(a), "Both points have the same x")
        k = (d - b) / (c - a)
        i = b - k * a
        kx = "" if k == 1 else "\u2212" if k == -1 else frac(k) if "/" not in frac(k) else "(%s)" % frac(k)
        line = "y = %s" % frac(i) if k == 0 else "y = %sx%s" % (kx, "" if abs(i) < 1e-12 else " %s %s" % ("+" if i > 0 else "\u2212", frac(abs(i))))
        return say("The slope is **%s**, and the line is **%s**" % (frac(k), line), "Slope = (%s \u2212 %s) \u00f7 (%s \u2212 %s)" % (sg(d), sg(b), sg(c), sg(a)))
    if re.search(r"\bmid-?point\b|\bmiddle\b|\bhalfway\b", q, I):
        return say("The midpoint is **(%s, %s)**" % (sg((a + c) / 2), sg((b + d) / 2)), "It's the average of the x's and the average of the y's")
    if re.search(r"\bdistance\b|\bhow far\b|\blength\b", q, I):
        s = (c - a) ** 2 + (d - b) ** 2
        r = math.sqrt(s)
        return say("The distance is **%s**" % (sg(r) if r == int(r) else "\u221a%s \u2248 %s" % (sg(s), sg(r)) if s == int(s) else sg(r)), "\u221a((%s \u2212 %s)\u00b2 + (%s \u2212 %s)\u00b2)" % (sg(c), sg(a), sg(d), sg(b)))


def right_triangle(q):
    s = nums(q)
    if not re.search(r"\bhypotenuse\b|\bpythagor", q, I) or len(s) != 2 or min(s) <= 0 or points(q):
        return None
    long_ = re.search(r"\bhypotenuse (?:is|of|=)\s*(?:length\s*)?" + N, q, I)
    if long_ and re.search(r"\blegs?\b|\bother side\b|\bmissing\b", q, I):
        c = f(long_[1])
        a = s[0] if s[1] == c else s[1]
        if a >= c:
            return say("The hypotenuse has to be the longest side, so %s and %s can't be right" % (g(c), g(a)))
        return say("The other leg is **%s**" % g(math.sqrt(c * c - a * a), 4), "\u221a(%s\u00b2 \u2212 %s\u00b2)" % (g(c), g(a)))
    return say("The hypotenuse is **%s**" % g(math.hypot(*s), 4), "\u221a(%s\u00b2 + %s\u00b2)" % (g(s[0]), g(s[1])))


def percent_error(q):
    m = re.search(r"\bpercent(?:age)?\s+error\b", q, I)
    real = re.search(r"\b(?:real|actual|true|accepted|correct|theoretical|expected)\b\D{0,25}" + N, q, I)
    s = nums(q)
    if not m or not real or len(s) != 2 or f(real[1]) == 0:
        return None
    t = f(real[1])
    e = s[0] if s[1] == t else s[1]
    return say("The percent error is **%s%%**" % g(100 * abs(e - t) / t), "|%s \u2212 %s| \u00f7 %s \u00d7 100" % (g(e, 6), g(t, 6), g(t, 6)), "Your value is too %s" % ("high" if e > t else "low") if e != t else "Your value is exact")


def percent_change(q):
    m = re.search(r"\b(?:percent(?:age)?|%)\s+(?:change|increase|decrease|difference|growth|drop)\b", q, I) and re.search(r"\bfrom\s+\$?" + N + r"\D{0,12}\bto\s+\$?" + N, q, I)
    if not m or f(m[1]) == 0:
        return None
    a, b = f(m[1]), f(m[2])
    p = 100 * (b - a) / a
    return say("That's a **%s%% %s**" % (g(abs(p), 4), "increase" if p > 0 else "decrease" if p < 0 else "change"), "(%s \u2212 %s) \u00f7 %s \u00d7 100" % (g(b, 6), g(a, 6), g(a, 6)))


def scientific(q):
    if not re.search(r"\b(?:scientific|standard)\s+(?:notation|form)\b", q, I):
        return None
    m = re.search(NEG + r"\s*(?:x|\u00d7|\*)\s*10\s*\^?\s*\(?\s*([-\u2212]?\d+|[\u207b\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)", q) or re.search(r"([-\u2212]?\d+(?:\.\d+)?)e([-+]?\d+)", q, I)
    if m:
        k = int(m[2].translate(str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b\u2212", "0123456789--")))
        if abs(k) > 30:
            return None
        from decimal import Decimal
        return say("As a normal number, it's **%s**" % "{:,f}".format(Decimal(m[1].replace("\u2212", "-")).scaleb(k)), "Move the decimal point %d place%s to the %s" % (abs(k), "" if abs(k) == 1 else "s", "right" if k > 0 else "left"))
    n = re.search(r"(?<![\w.])(-?\d[\d,]*(?:\.\d+)?|-?\.\d+)(?![\w])", q)
    if not n:
        return None
    from decimal import Decimal
    d = Decimal(n[1].replace(",", ""))
    if d == 0:
        return None
    k = d.adjusted()
    c = d.scaleb(-k).normalize()
    return say("**%s \u00d7 10%s**" % ("{:f}".format(c), str(k).translate(UP)), "Move the decimal point %d place%s to the %s" % (abs(k), "" if abs(k) == 1 else "s", "left" if k > 0 else "right"))


def spread(q):
    m = re.search(r"\bstandard deviation\b|\bvariance\b", q, I)
    s = [z(x) for x in re.findall(r"(?<![\w.)])" + NEG + r"(?!\w)", q)]
    if not m or len(s) < 3 or re.search(r"\bz[ -]?score\b|\bpercentile\b", q, I):
        return None
    pop, sam = statistics.pstdev(s), statistics.stdev(s)
    return say("It's **%s** if these are all the values, or **%s** if they're a sample" % (g(pop, 4), g(sam, 4)), "The mean is %s" % sg(statistics.fmean(s)), "Add up how far each one is from the mean, squared: %s. Divide by %d (all) or %d (a sample), and take the square root" % (g(sum((x - statistics.fmean(s)) ** 2 for x in s), 4), len(s), len(s) - 1), "The variance is %s, or %s for a sample" % (g(pop ** 2, 4), g(sam ** 2, 4)))


def z_score(q):
    mean, sd = re.search(r"\b(?:mean|average)\s*(?:of|is|=|:)?\s*" + NEG, q, I), re.search(r"\b(?:standard deviation|sd|std(?:ev)?|st\.? dev\.?)\s*(?:of|is|=|:)?\s*" + N, q, I)
    if not re.search(r"\bz[ -]?score\b|\bpercentile\b", q, I) or not mean or not sd or f(sd[1]) == 0:
        return None
    rest = [z(x) for x in re.findall(r"(?<![\w.])" + NEG + r"(?!\w)", q[:mean.start()] + " " + q[mean.end():])]
    x = next((v for v in rest if v != f(sd[1])), None)
    if x is None:
        return None
    k = (x - z(mean[1])) / f(sd[1])
    return say("The z-score is **%s**" % sg(round(k, 3)), "(%s \u2212 %s) \u00f7 %s" % (sg(x), sg(z(mean[1])), g(f(sd[1]))), "In a bell curve, that's higher than about %s%% of the values" % g(100 * 0.5 * (1 + math.erf(k / math.sqrt(2)))))


def ways(q):
    c = re.search(r"\b(?:choose|pick|select)\s+(\d{1,3})\s+(?:\w+\s+){0,3}?(?:from|of|out of)\s+(?:a group of\s+)?(\d{1,3})\b", q, I) if re.search(r"\bhow many\b|\bways\b|\bcombinations?\b", q, I) else None
    c2 = re.search(r"\b(\d{1,3})\s+choose\s+(\d{1,3})\b|\b(\d{1,3})C(\d{1,3})\b", q)
    p = re.search(r"\b(?:arrange|order|line up)\s+(\d{1,3})\b(?:\s+(?:\w+\s+){0,2}?(?:of|from|out of)\s+(\d{1,3}))?", q, I) if re.search(r"\bhow many\b|\bways\b|\bpermutations?\b", q, I) else None
    if c or c2:
        k, n = (int(c[1]), int(c[2])) if c else (int(c2[2] or c2[4]), int(c2[1] or c2[3]))
        return say("There are **%s ways**" % "{:,}".format(math.comb(n, k)), "%d! \u00f7 (%d! \u00d7 %d!), because the order doesn't matter" % (n, k, n - k), "If the order did matter, it would be {:,}".format(math.perm(n, k))) if k <= n else None
    if p:
        k, n = int(p[1]), int(p[2] or p[1])
        return say("There are **%s ways**" % "{:,}".format(math.perm(n, k)), "%s, because the order matters" % (" \u00d7 ".join(str(x) for x in range(n, n - k, -1)) if k <= 12 else "%d! \u00f7 %d!" % (n, n - k))) if k <= n <= 170 else None


def radians(q):
    d = re.search(NEG + r"\s*(?:\u00b0|deg(?:ree)?s?)\s+(?:to|in|into|as)\s+rad", q, I)
    if d:
        from fractions import Fraction
        k = Fraction(d[1].replace("\u2212", "-")) / 180
        top = {1: "\u03c0", -1: "\u2212\u03c0"}.get(k.numerator, "%d\u03c0" % k.numerator)
        return say("%s\u00b0 is **%s** radians (%s)" % (sg(z(d[1])), "0" if not k else top if k.denominator == 1 else "%s/%d" % (top, k.denominator), sg(math.radians(z(d[1])))), "Multiply by \u03c0/180")
    r = re.search(r"([-\u2212]?\d*(?:\.\d+)?)\s*(\u03c0|pi)?\s*(?:/\s*(\d+))?\s*rad(?:ian)?s?\s+(?:to|in|into|as)\s+deg", q, I)
    if r and (r[1] or r[2]):
        x = (z(r[1]) if r[1] not in ("", "-", "\u2212") else -1 if r[1] else 1) * (math.pi if r[2] else 1) / (int(r[3]) if r[3] else 1)
        return say("That's **%s\u00b0**" % sg(math.degrees(x)), "Multiply by 180/\u03c0")


def quadratic(q):
    if not re.search(r"\b(?:vertex|discriminant|parabola|axis of symmetry)\b", q, I):
        return None
    m = re.search(r"([-\u2212+]?\s*\d*\.?\d*)\s*x\s*(?:\^\s*2|\u00b2)\s*(?:([-\u2212+]\s*\d*\.?\d*)\s*x(?!\s*[\^\u00b2]))?\s*([-\u2212+]\s*\d+\.?\d*)?", q)
    if not m:
        return None
    co = lambda t, one: 0.0 if t is None else (lambda s: float(s + "1") if s in ("", "+", "-") and one else float(s or 0))(re.sub(r"\s", "", t).replace("\u2212", "-"))
    a, b, c = co(m[1], True), co(m[2], True), co(m[3], False)
    if a == 0:
        return None
    d, h = b * b - 4 * a * c, -b / (2 * a)
    k = a * h * h + b * h + c
    roots = "two real solutions" if d > 0 else "one real solution" if d == 0 else "no real solutions"
    if re.search(r"\bdiscriminant\b", q, I):
        return say("The discriminant is **%s**, so there %s **%s**" % (sg(d), "is" if d == 0 else "are", roots), "b\u00b2 \u2212 4ac = (%s)\u00b2 \u2212 4 \u00d7 %s \u00d7 %s" % (sg(b), "(%s)" % sg(a) if a < 0 else sg(a), "(%s)" % sg(c) if c < 0 else sg(c)))
    return say("The vertex is **(%s, %s)**, the %s point" % (sg(h) if h else "0", sg(k) if k else "0", "lowest" if a > 0 else "highest"), "x = \u2212b \u00f7 2a = %s, and that x put into the equation gives y = %s" % (sg(h) if h else "0", sg(k) if k else "0"), "The axis of symmetry is x = %s" % (sg(h) if h else "0"), "It crosses the x-axis %s" % ("twice" if d > 0 else "once" if d == 0 else "nowhere"))


def triangle(q):
    s = nums(q)
    if not re.search(r"\btriangle\b", q, I) or not re.search(r"\bsides?\b", q, I) or not re.search(r"\b(?:angles?|area|kind|type)\b", q, I) or len(s) != 3 or min(s) <= 0:
        return None
    a, b, c = sorted(s)
    if a + b <= c:
        return say("Those sides **can't make a triangle**: %s + %s isn't more than %s" % (g(a), g(b), g(c)))
    ang = [math.degrees(math.acos(max(-1, min(1, (y * y + x * x - o * o) / (2 * x * y))))) for o, x, y in ((a, b, c), (b, a, c), (c, a, b))]
    p = (a + b + c) / 2
    kind = "right" if abs(ang[2] - 90) < 1e-6 else "obtuse" if ang[2] > 90 else "acute"
    return say("The angles are **%s\u00b0, %s\u00b0 and %s\u00b0**, and the area is **%s**" % (*(g(x, 4) for x in ang), g(math.sqrt(p * (p - a) * (p - b) * (p - c)), 4)), "It's %s %s triangle%s" % ("an" if kind != "right" else "a", kind, ", with all sides equal" if a == c else ", with two equal sides" if a == b or b == c else ""), "The angles come from the law of cosines, and the area from Heron's formula")


def interest(q):
    p, r, t = re.search(r"\$\s*" + N + r"|" + N + r"\s*(?:dollars|euros?)\b", q, I), re.search(N + r"\s*%", q), re.search(N + r"\s*(years?|months?)\b", q, I)
    if not re.search(r"\b(?:interest|compound(?:ed)?|savings? account)\b", q, I) or not p or not r or not t:
        return None
    money, rate, years = f(p[1] or p[2]), f(r[1]) / 100, f(t[1]) / (12 if t[2].lower().startswith("m") else 1)
    d = lambda x: "${:,.2f}".format(x)
    if re.search(r"\bsimple\b", q, I):
        return say("The interest is **%s**, so you'd have **%s**" % (d(money * rate * years), d(money * (1 + rate * years))), "%s \u00d7 %s%% \u00d7 %s years" % (d(money), g(rate * 100), g(years)))
    n, how = next((v for k, v in (("month", (12, "every month")), ("quarter", (4, "every 3 months")), ("daily", (365, "every day")), ("day", (365, "every day"))) if re.search(r"\bcompounded\s+(?:every\s+)?%s" % k, q, I)), (1, "once a year"))
    end = money * (1 + rate / n) ** (n * years)
    return say("You'd have **%s**, which is **%s** of interest" % (d(end), d(end - money)), "%s \u00d7 (1 + %s%% \u00f7 %d)^%s, with interest added %s" % (d(money), g(rate * 100), n, g(n * years, 5), how), "With simple interest, it would be %s of interest" % d(money * rate * years))


def sequence(q):
    m = re.search(r"\b(?:next (?:number|term|two|three)|(\d{1,3})(?:th|st|nd|rd)\s+term|what comes next|pattern|sequence)\b", q, I)
    if not m:
        return None
    s = [z(x) for x in re.findall(r"(?<![\w.])" + NEG + r"(?![\w])", re.sub(r"\b\d{1,3}(?:th|st|nd|rd)\b", "", q))]
    if len(s) < 3:
        return None
    n = int(m[1]) if m[1] else None
    if len({round(b - a, 9) for a, b in zip(s, s[1:])}) == 1:
        d = s[1] - s[0]
        rule, at = "add %s each time" % sg(d) if d >= 0 else "subtract %s each time" % sg(-d), lambda k: s[0] + d * (k - 1)
    elif all(s) and len({round(b / a, 9) for a, b in zip(s, s[1:])}) == 1:
        r = s[1] / s[0]
        rule, at = "multiply by %s each time" % frac(r), lambda k: s[0] * r ** (k - 1)
    elif all(abs(a + b - c) < 1e-9 for a, b, c in zip(s, s[1:], s[2:])):
        def at(k):
            v = list(s)
            while len(v) < k:
                v.append(v[-1] + v[-2])
            return v[k - 1]
        rule = "add the two numbers before it"
    elif len(s) >= 4 and len({round(c - 2 * b + a, 9) for a, b, c in zip(s, s[1:], s[2:])}) == 1:
        d, e = s[1] - s[0], s[2] - 2 * s[1] + s[0]
        rule, at = "the steps between them grow by %s each time" % sg(e), lambda k: s[0] + d * (k - 1) + e * (k - 1) * (k - 2) / 2
    else:
        return None
    big = lambda x: "{:,}".format(int(round(x))).replace("-", "\u2212") if abs(x - round(x)) < 1e-6 and abs(x) < 1e15 else sg(x)
    if n and n <= 500:
        return say("Term number %d is **%s**" % (n, big(at(n))), "The rule: %s" % rule)
    return say("The next one is **%s**" % big(at(len(s) + 1)), "The rule: %s" % rule, "After that come %s and %s" % (big(at(len(s) + 2)), big(at(len(s) + 3))))


# ---------------------------------------------------------------- science
MASS = dict(H=1.008, He=4.0026, Li=6.94, Be=9.0122, B=10.81, C=12.011, N=14.007, O=15.999, F=18.998, Ne=20.180, Na=22.990, Mg=24.305, Al=26.982, Si=28.085, P=30.974, S=32.06, Cl=35.45, Ar=39.95, K=39.098, Ca=40.078, Sc=44.956, Ti=47.867, V=50.942, Cr=51.996,
            Mn=54.938, Fe=55.845, Co=58.933, Ni=58.693, Cu=63.546, Zn=65.38, Ga=69.723, Ge=72.630, As=74.922, Se=78.971, Br=79.904, Kr=83.798, Rb=85.468, Sr=87.62, Y=88.906, Zr=91.224, Mo=95.95, Ag=107.87, Cd=112.41, Sn=118.71, Sb=121.76, I=126.90, Xe=131.29, Cs=132.91, Ba=137.33, W=183.84, Pt=195.08, Au=196.97, Hg=200.59, Pb=207.2, Bi=208.98, U=238.03)


def atoms(formula):
    """{element: how many} for Ca(OH)2, or None if it isn't a formula."""
    stack = [{}]
    at = 0
    for m in re.finditer(r"([A-Z][a-z]?)(\d*)|(\()|(\))(\d*)", formula):
        if m.start() != at:
            return None
        at = m.end()
        if m[1]:
            if m[1] not in MASS:
                return None
            stack[-1][m[1]] = stack[-1].get(m[1], 0) + int(m[2] or 1)
        elif m[3]:
            stack.append({})
        else:
            if len(stack) < 2:
                return None
            for k, v in stack.pop().items():
                stack[-1][k] = stack[-1].get(k, 0) + v * int(m[5] or 1)
    return stack[0] if at == len(formula) and len(stack) == 1 and stack[0] else None


def formula(q):
    for w in re.findall(r"(?<![\w(])([A-Z(][A-Za-z0-9()\u2080-\u2089]*)(?![\w])", q):
        w = w.translate(str.maketrans("\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089", "0123456789"))
        a = atoms(w)
        if a and (len(a) > 1 or re.search(r"\d", w) or w not in ("I", "W", "V", "C", "H", "U", "As", "In", "No", "He", "At") or re.search(r"\b(?:of|in)\s+%s\b" % re.escape(w), q)):
            return w, a, sum(MASS[k] * v for k, v in a.items())
    return None


def molar_mass(q):
    x = re.search(r"\b(?:molar|molecular|formula)\s+(?:mass|weight)\b", q, I) and formula(q)
    if x:
        w, a, m = x
        return say("The molar mass of %s is **%s g/mol**" % (w.translate(DOWN), g(m, 5)), " + ".join("%d \u00d7 %s (%s)" % (v, g(MASS[k], 5), k) for k, v in a.items()))


def moles(q):
    x = re.search(r"\bmoles?\b|\bmol\b", q, I) and formula(q)
    if not x or re.search(r"\bmolar\b", q, I):
        return None
    w, _, m = x
    gr, mo, name = re.search(N + r"\s*(k|m)?g(?:rams?)?\b", q), re.search(N + r"\s*(?:moles?|mol)\b", q, I), w.translate(DOWN)
    if mo and re.search(r"\b(?:grams?|mass|weigh|weight)\b", q, I):
        return say("%s mol of %s is **%s g**" % (g(f(mo[1])), name, g(f(mo[1]) * m, 4)), "%s mol \u00d7 %s g/mol" % (g(f(mo[1])), g(m, 5)))
    if gr:
        t = f(gr[1]) * {"k": 1000, "m": 0.001}.get(gr[2], 1)
        return say("%s g of %s is **%s mol**" % (g(t, 4), name, g(t / m, 4)), "%s g \u00f7 %s g/mol" % (g(t, 4), g(m, 5)))


def dilution(q):
    ms = [f(a) for a in re.findall(N + r"\s*M\b", q)]
    v = re.search(N + r"\s*(mL|ml|L|liters?|litres?)\b", q)
    if len(ms) != 2 or not v or not re.search(r"\b(?:need|dilut\w*|make|how much)\b", q, I):
        return None
    strong, weak = max(ms), min(ms)
    if strong == weak or weak == 0:
        return None
    unit = "mL" if v[2].lower() == "ml" else "L"
    total = f(v[1])
    part = weak * total / strong
    return say("Use **%s %s** of the %s M solution, and add water up to %s %s" % (g(part, 4), unit, g(strong), g(total), unit), "M1 \u00d7 V1 = M2 \u00d7 V2, so V1 = %s \u00d7 %s \u00f7 %s" % (g(weak), g(total), g(strong)), "With acids, always pour the acid into the water, never water into the acid. Wear goggles, and have your teacher there")


def half_life(q):
    if not re.search(r"\bhalf[ -]?li(?:fe|ves)\b", q, I):
        return None
    n = re.search(N + r"\s+half[ -]?li(?:fe|ves)\b", q, I)
    amount = re.search(N + r"\s*(m?g|kg|grams?|atoms?|%)", q)
    unit = r"\s*(seconds?|minutes?|hours?|days?|weeks?|months?|years?)\b"
    if not n:
        life, t = re.search(r"\bhalf[ -]?life\s*(?:is|of|=|:)?\s*" + N + unit, q, I), re.search(r"\bafter\s+" + N + unit, q, I)
        if not life or not t or life[2].rstrip("s").lower() != t[2].rstrip("s").lower() or f(life[1]) == 0:
            return None
        k = f(t[1]) / f(life[1])
    else:
        k = f(n[1])
    if k > 200:
        return None
    left = 0.5 ** k
    return say("**%s** is left%s" % ("%s %s" % (g(f(amount[1]) * left, 4), amount[2]) if amount else "%s%%" % g(100 * left, 4), " (%s%%)" % g(100 * left, 4) if amount and amount[2] != "%" else ""), "Half of it goes away %s times: \u00bd to the power of %s" % (g(k), g(k)))


def punnett(q):
    m = re.search(r"\b((?:[A-Za-z]{2}){1,2})\s*(?:x|\u00d7|and|with|cross(?:ed)? with)\s*((?:[A-Za-z]{2}){1,2})\b", q) if re.search(r"\bpunnett\b|\bcross\b|\boffspring\b|\bgenotypes?\b", q, I) else None
    if not m or len(m[1]) != len(m[2]):
        return None
    pairs = lambda t: [t[i:i + 2] for i in range(0, len(t), 2)]
    one, two = pairs(m[1]), pairs(m[2])
    if any(a[0].lower() != a[1].lower() or a[0].lower() != b[0].lower() or b[0].lower() != b[1].lower() for a, b in zip(one, two)):
        return None
    games = lambda ps: ["".join(x) for x in itertools.product(*ps)]
    child = lambda a, b: "".join("".join(sorted(x + y, key=lambda c: (c.lower(), c.islower()))) for x, y in zip(a, b))
    top, side = games(one), games(two)
    cells = [[child(a, b) for a in top] for b in side]
    flat = [c for r in cells for c in r]
    count = {c: flat.count(c) for c in sorted(set(flat), key=lambda c: (-flat.count(c), c))}
    shows = {}
    for c in flat:
        k = " and ".join("shows %s" % p[0] for p in pairs(c))
        shows[k] = shows.get(k, 0) + 1
    table = "\n\n| | %s |\n|%s|\n%s" % (" | ".join("**%s**" % t for t in top), "|".join(["---"] * (len(top) + 1)), "\n".join("| **%s** | %s |" % (b, " | ".join(r)) for b, r in zip(side, cells)))
    pc = lambda n: g(100 * n / len(flat), 4)
    return say("%s \u00d7 %s:%s\n\n%s" % (m[1], m[2], table, ", ".join("**%s** %s%%" % (c, pc(n)) for c, n in count.items())), "What you'd see, if the capital letter is dominant: %s" % ", ".join("%s%% %s" % (pc(n), k) for k, n in sorted(shows.items(), key=lambda kv: -kv[1])))


CODON = dict(zip(("".join(c) for c in itertools.product("UCAG", repeat=3)), "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))
AMINO = dict(F="Phe", L="Leu", S="Ser", Y="Tyr", C="Cys", W="Trp", P="Pro", H="His", Q="Gln", R="Arg", I="Ile", M="Met", T="Thr", N="Asn", K="Lys", V="Val", A="Ala", D="Asp", E="Glu", G="Gly")
AMINO["*"] = "stop"


def dna(q):
    m = re.search(r"\b([ACGT]{3,120}|[ACGU]{3,120})\b", q)
    if not m or not re.search(r"\b(?:m?RNA|DNA|codons?|amino|protein|complement(?:ary)?|strand|transcrib\w*|translat\w*)\b", q, I):
        return None
    s = m[1]
    if re.search(r"\bamino|\bprotein\b|\btranslat|\bcodons?\b", q, I):
        r = s.replace("T", "U")
        words = [r[i:i + 3] for i in range(0, len(r) - 2, 3)]
        return say("It codes for **%s**" % "-".join(AMINO[CODON[w]] for w in words), "Read in threes: %s" % " ".join(words), *(["That treats your DNA as the coding strand, so every T becomes U"] if "T" in s else []), *(["%d letter%s left over at the end" % (len(r) % 3, " is" if len(r) % 3 == 1 else "s are")] if len(r) % 3 else []))
    if "U" in s:
        return say("The DNA it was made from is **%s**" % s.translate(str.maketrans("ACGU", "TGCA")), "A pairs with T, U with A, and C with G")
    if re.search(r"\bm?RNA\b|\btranscrib", q, I):
        return say("The mRNA is **%s**, if that's the template strand" % s.translate(str.maketrans("ACGT", "UGCA")), "Each letter is swapped for its partner, and RNA has U where DNA has T", "If it's the coding strand, only T changes to U: %s" % s.replace("T", "U"))
    if re.search(r"\bcomplement|\bstrand\b", q, I):
        return say("The matching strand is **%s**" % s.translate(str.maketrans("ACGT", "TGCA")), "A pairs with T, and C pairs with G", "Read from the other end (5\u2032 to 3\u2032), it's %s" % s.translate(str.maketrans("ACGT", "TGCA"))[::-1])


def ph(q):
    if not re.search(r"\bpH\b", q):
        return None
    c, s = re.search(N + r"\s*M\b", q), re.search(r"\b(HCl|HBr|HI|HNO3|HClO4|NaOH|KOH|LiOH)\b", q)
    if c and s and 0 < f(c[1]) <= 10:
        p = -math.log10(f(c[1]))
        base = s[1].endswith("OH")
        if (14 - p if base else p) > 6.5 and not base or base and 14 - p < 7.5:
            return None
        v = 14 - p if base else p
        return say("The pH is **%s**" % g(round(v, 2), 4) if v >= 0 else "The pH is **%.2f**" % v, "%s is a strong %s, so all of it splits up: [%s] = %s M" % (s[1].translate(DOWN), "base" if base else "acid", "OH\u207b" if base else "H\u207a", g(f(c[1]))), "pH = 14 + log(%s)" % g(f(c[1])) if base else "pH = \u2212log(%s)" % g(f(c[1])))


TOOLS = [final_exam, weighted, next_test, drop_lowest, test_score, gpa, speech, pages_a_day, reading_time, pages_words, pomodoro, split_time, two_points, right_triangle, percent_error, percent_change, scientific, z_score, spread, ways, radians, quadratic, triangle, interest, sequence, dna, punnett, molar_mass, dilution, ph, moles, half_life]
WRITING = re.compile(r"```|^\s*(?:write (?:me )?an? |make me|create|design|draw|code|program|build|generate|remind)\b", I)


def answer(q):
    q = (q or "").strip()
    if not q or WRITING.search(q):
        return None
    tools = [reading_level] if re.search(r"\b(?:reading level|readability|grade level)\b", q, I) else TOOLS if len(q) <= 400 else []
    for t in tools:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError):
            r = None
        if r:
            return r
    return None
