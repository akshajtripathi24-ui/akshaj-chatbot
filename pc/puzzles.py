"""Extra features 241 to 270: word games, secret codes and puzzles, solved by trying everything instead of guessing.
The words are ENABLE (public domain), with rude ones left out. Common words are marked with TV and film word counts."""
import collections
import functools
import gzip
import itertools
import math
import os
import re
import secrets

from workshop import I, g, say

rng = secrets.SystemRandom()
HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache(maxsize=1)
def words():
    """(common words, all words)"""
    with gzip.open(os.path.join(HERE, "words.gz"), "rt", encoding="ascii") as f_:
        a, b = f_.read().split("\n\n")
    a = a.split()
    return a, frozenset(a) | frozenset(b.split()) | {"qi", "za"}      # (two that came into word games later)


def box(t):
    if "```" in t:
        raise ValueError
    return "```text\n%s\n```" % t


def rest(q, rx):
    """What comes after a command, without quotes."""
    m = re.match(r"^\s*(?:please\s+|can you\s+|could you\s+)?" + rx + r"\s*:?\s+(.+?)\s*[?]?\s*$", q, I | re.S)
    return m[m.lastindex].strip().strip("\"'`") if m else None


# ---------------------------------------------------------------- words
def unscramble(q):
    t = rest(q, r"(?:unscramble|(?:find |make |what are )?(?:the |an? )?anagrams? (?:of|for|from))(?: (?:the |these |this )?(?:word|letters?|letters))?")
    if not t:
        return None
    parts = re.findall(r"[a-z]+", t.lower())
    if not parts or len(parts) > 1 and all(len(p) == 1 for p in parts):
        parts = ["".join(parts)] if parts else []
    if not parts or len(parts) > 8 or max(map(len, parts)) > 20:
        return None
    common, all_ = words()
    out = []
    for p in parts:
        k = sorted(p)
        a = [w for w in common if len(w) == len(p) and sorted(w) == k and w != p]
        a += sorted(w for w in all_ if len(w) == len(p) and w not in a and w != p and sorted(w) == k)
        out.append((p, a))
    if len(out) == 1:
        p, a = out[0]
        return say(("**%s**" % ", ".join(a[:12])) if a else "No other word uses exactly the letters of **%s**" % p, *(["Ask for *words from the letters %s* to get shorter ones" % p] if not a else []))
    return say("\n".join("- %s: **%s**" % (p, ", ".join(a[:5]) or (p if p in all_ else "nothing found")) for p, a in out))


def from_letters(q):
    m = re.search(r"\bwords?\b.*\b(?:from|with|using|out of|of)\s+(?:only\s+)?(?:the\s+|these\s+|my\s+)?(?:letters?|tiles?)\s*:?\s*([a-z?,\s]+?)\s*[?.]?\s*$", q, I) or re.search(r"\bwords?\s+(?:can|could)\s+(?:i|you|we)\s+(?:make|spell|build)\s+(?:from|with|using|out of)\s*:?\s*([a-z?,\s]+?)\s*[?.]?\s*$", q, I)
    if not m:
        return None
    t = re.sub(r"\b(?:and|the|letters?)\b", " ", m[1].lower())
    p = re.findall(r"[a-z?]+", t)
    if not p or len(p) > 1 and any(len(x) > 1 for x in p):
        return None
    have = collections.Counter("".join(p))
    n = sum(have.values())
    if not 2 <= n <= 15:
        return None
    wild = have.pop("?", 0)
    can = lambda w: len(w) <= n and sum((collections.Counter(w) - have).values()) <= wild
    common, all_ = words()
    a = [w for w in common if can(w)]
    by = {}
    for w in a:
        by.setdefault(len(w), []).append(w)
    best = max((w for w in all_ if can(w)), key=lambda w: (tiles_worth(w, have), len(w), w), default=None)
    if not best:
        return say("I can't make any word from those letters")
    return say("\n".join("- **%d letters:** %s%s" % (k, ", ".join(by[k][:14]), " and %d more" % (len(by[k]) - 14) if len(by[k]) > 14 else "") for k in sorted(by, reverse=True)[:6]) or "Only rare words", "Most points with letter tiles: **%s**, %d" % (best, tiles_worth(best, have)))


TILE = {c: v for v, cs in ((1, "aeioulnstr"), (2, "dg"), (3, "bcmp"), (4, "fhvwy"), (5, "k"), (8, "jx"), (10, "qz")) for c in cs}


def tiles_worth(w, have=None):
    if have is None:
        return sum(TILE[c] for c in w)
    left, s = dict(have), 0
    for c in w:
        if left.get(c):
            left[c] -= 1
            s += TILE[c]
    return s


def pattern(q):
    m = re.search(r"\b(?:words?|crossword)\b.*?\b(?:like|match(?:ing)?|pattern|fits?|for)\b\s*:?\s*[\"'`]?([a-z]*[_?.*\-][a-z_?.*\- ]*)[\"'`]?", q, I)
    if m:
        t = re.sub(r"\s", "", m[1].lower())
        if re.fullmatch(r"[a-z]{3,}[?.]", t):                    # ("a word for happy?" is only a question)
            return None
        t = re.sub(r"[?.\-*]", "_", t).strip()
        if not 2 <= len(t) <= 20 or "_" not in t or not re.search(r"[a-z]", t):
            return None
        rx = re.compile(t.replace("_", "[a-z]") + r"\Z")
    else:
        n = re.search(r"\b(\d{1,2})[- ]letter\s+words?\b", q, I)
        if not n or not re.search(r"\b(?:start|begin|end|contain|with|has|have|middle|without|no)\w*\b", q, I):
            return None
        k = int(n[1])
        tail, t = q[n.end():].lower(), ["[a-z]"] * k
        x = re.search(r"\b(?:start|begin)\w*\s+(?:with|in)\s+[\"']?([a-z]+)\b", tail)
        y = re.search(r"\bend\w*\s+(?:with|in)\s+[\"']?([a-z]+)\b", tail)
        z = re.search(r"\b([a-z])\s+(?:in|as)\s+the\s+middle\b", tail)
        if x:
            t[:len(x[1])] = x[1]
        if y:
            t[-len(y[1]):] = y[1]
        if z and k % 2:
            t[k // 2] = z[1]
        for a, b in re.findall(r"\b([a-z])\s+(?:is\s+|in\s+(?:the\s+)?|as\s+the\s+)?(first|second|third|fourth|fifth|sixth|last)\b", tail):
            t[{"first": 0, "second": 1, "third": 2, "fourth": 3, "fifth": 4, "sixth": 5, "last": -1}[b]] = a
        no = re.search(r"\b(?:without|no|not)\s+((?:[a-z]\b[\s,]*(?:(?:or|and)\s+)?)+)", tail)
        yes = re.search(r"\b(?:contain\w*|with|has|have|having|including)\s+(?:an?\s+)?((?:[a-z]\b[\s,]*(?:(?:or|and)\s+)?)+)(?!\s*(?:in the middle))", re.sub(r"\b(?:start|begin|end)\w*\s+with\s+[a-z]+", " ", tail))
        look = "".join("(?=.*%s)" % c for c in re.findall(r"\b[a-z]\b", re.sub(r"\b(?:or|and)\b", " ", yes[1]))) if yes else ""
        ban = "".join(re.findall(r"\b[a-z]\b", re.sub(r"\b(?:or|and)\b", " ", no[1]))) if no else ""
        if t == ["[a-z]"] * k and not look and not ban or len(t) != k:
            return None
        rx = re.compile(look + ("(?!.*[%s])" % ban if ban else "") + "".join(t) + r"\Z")
    common, all_ = words()
    a = [w for w in common if rx.match(w)]
    b = sorted(w for w in all_ if rx.match(w) and w not in set(a)) if len(a) < 12 else []
    if not a and not b:
        return say("I don't know any word that fits")
    return say("**%s**%s" % (", ".join((a or b)[:30]), " and %d more" % (len(a) - 30) if len(a) > 30 else ""), *(["Rare ones: %s" % ", ".join(b[:15])] if a and b else []))


def is_word(q):
    m = re.match(r"^\s*is\s+[\"'`]?([a-z]+)[\"'`]?\s+(?:a|an)\s+(?:real |valid |scrabble )?word\s*(?:in scrabble)?\s*\??\s*$", q, I)
    if m:
        w = m[1].lower()
        common, all_ = words()
        return say("**Yes**, *%s* is a word" % w if w in all_ else "**No**, *%s* isn't in my list of 170,000 words" % w, *([] if w not in all_ else ["With letter tiles it's worth %d" % tiles_worth(w)] + (["It's a rare one"] if w not in common else [])), *(["Names and very new words aren't in it"] if w not in all_ else []))


def score(q):
    m = re.search(r"\b(?:scrabble|tile|letter tiles?)\s+(?:score|points?|worth|value)\s+(?:of|for|is)\s+[\"'`]?([a-z]+)\b", q, I) or re.search(r"\b(?:how (?:much|many points) is|what(?:'s| is))\s+[\"'`]?([a-z]+)[\"'`]?\s+(?:worth\s+)?in scrabble\b", q, I)
    if m:
        w = m[1].lower()
        return say("**%d points**" % tiles_worth(w), " + ".join("%s %d" % (c.upper(), TILE[c]) for c in w), "Before bonus squares%s" % (", and 50 more if it uses all 7 tiles" if len(w) >= 7 else ""), *(["But it isn't in my word list"] if w not in words()[1] else []))


def palindrome(q):
    m = re.match(r"^\s*is\s+(.+?)\s+(?:a\s+)?palindromes?\s*\??\s*$", q, I)
    if m:
        t = re.sub(r"[^a-z0-9]", "", m[1].lower())
        return say("**Yes**, it's the same both ways" if t == t[::-1] else "**No**: backwards it's *%s*" % t[::-1]) if len(t) > 1 else None


# ---------------------------------------------------------------- secret codes
def shift(t, k):
    return "".join(chr((ord(c) - b + k) % 26 + b) if (b := 65 if "A" <= c <= "Z" else 97 if "a" <= c <= "z" else 0) else c for c in t)


FREQ = dict(zip("abcdefghijklmnopqrstuvwxyz", (8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4, 6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074)))


def english(t):
    """Higher is more like English: real words count most, then common letters."""
    w = re.findall(r"[a-z]+", t.lower())
    all_, common = words()[1], set(words()[0])
    return sum(len(x) * (3 if x in common or x in ("a", "i") else 1 if x in all_ and len(x) > 2 else 0) for x in w) + sum(math.log(FREQ[c] / 3.8) for x in w for c in x) / 5


def caesar(q):
    if not re.search(r"\bcaesar\b|\brot ?-?13\b|\bcipher\b|\bsecret (?:code|message)\b", q, I) or re.search(r"\bvigen", q, I):
        return None
    k = re.search(r"\b(?:shift(?:ed)?|key|by)\s*(?:of|by|=|is)?\s*(-?\d{1,2})\b", q, I)
    rot = re.search(r"\brot ?-?13\b", q, I)
    clean = re.sub(r"[,;]?\s*(?:\b(?:with|using|and|by)\b)?\s*(?:\ba\s+)?\b(?:shift(?:ed)?|key)\s*(?:of|by|=|is)?\s*-?\d{1,2}\b", " ", q, flags=I)
    t = rest(clean, r"(?:encode|encrypt|decode|decrypt|crack|break|solve|read)\b(?:\s+(?:this|the|a))*(?:\s+(?:caesar|rot ?-?13|secret))*(?:\s+(?:cipher|code|message))*(?:\s+(?:in|with|to|into|using)\s+(?:a\s+)?(?:caesar(?:\s+cipher)?|rot ?-?13))?") or rest(clean, r"(?:caesar(?: cipher)?|rot ?-?13)(?:\s+(?:encode|decode|of|for))*")
    if not t:
        return None
    t = re.sub(r"[,\s]+(?:in|with|to|into|using|from)\s+(?:a\s+)?(?:caesar|rot ?-?13)(?:\s+cipher)?\s*$|\s+(?:caesar|rot ?-?13)(?:\s+cipher)?\s*$", "", t, flags=I).strip(" \"'`")
    if not re.search(r"[A-Za-z]{2}", t):
        return None
    back = re.search(r"\b(?:decode|decrypt|crack|break|solve|read)\b", q, I)
    if rot:
        return say(box(shift(t, 13)), "Each letter moves 13 places. Doing it again turns it back")
    if back and not k:
        all_ = sorted(((english(shift(t, -n)), n) for n in range(26)), reverse=True)
        n = all_[0][1]
        return say(box(shift(t, -n)), "The shift was %d. I tried all 26 and kept the one with real words" % n, *(["It's short, so I'm not sure. The next best: *%s*" % shift(t, -all_[1][1])] if all_[0][0] - all_[1][0] < 4 else []))
    n = int(k[1]) if k else 3
    return say(box(shift(t, -n if back else n)), "Shift %d%s" % (n, "" if k else ", like Julius Caesar used"), *(["Easy to crack: there are only 25 shifts to try"] if not back else []))


MORSE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,?!/-:'()=@", ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----. .-.-.- --..-- ..--.. -.-.-- -..-. -....- ---... .----. -.--. -.--.- -...- .--.-.".split()))
UNMORSE = {v: k for k, v in MORSE.items()}


def morse(q):
    m = re.search(r"((?:[.\-\u2013\u2014\u00b7\u2022_]{1,7}(?:\s+|/|$|(?=\?))){1,}[.\-\u2013\u2014\u00b7\u2022_/\s]*)\??\s*$", q)
    if m and re.search(r"\bmorse\b|\bdecode\b|\btranslate\b|\bwhat does\b", q, I) and len(re.findall(r"[.\-\u2013\u2014\u00b7\u2022]", m[1])) > 1:
        t = re.sub(r"[\u00b7\u2022]", ".", re.sub(r"[\u2013\u2014_]", "-", m[1].strip()))
        w = [[UNMORSE.get(c, "?") for c in x.split()] for x in re.split(r"\s*/\s*|\s{3,}", t) if x.strip()]
        return say("**%s**" % " ".join("".join(x) for x in w), *(["? is a group that isn't a letter"] if any("?" in x for x in w) else []))
    m = re.match(r"^\s*(?:(?:convert|translate|write|encode|say|put|what(?:'s| is))\s+)?(.+?)\s+(?:in|to|into|as)\s+morse(?:\s+code)?\s*\??\s*$", q, I | re.S)
    t = m[1].strip("\"'` ") if m else rest(q, r"(?:what(?:'s| is)\s+)?(?:the\s+)?morse(?: code)?\s+(?:for|of)")
    if t and re.fullmatch(r"[A-Za-z0-9.,?!/\-:'()=@\s]{1,200}", t):
        return say(box(" / ".join(" ".join(MORSE[c] for c in w.upper()) for w in t.split())), "A space ends a letter, and / ends a word", "A dash is 3 times as long as a dot")


def vigenere(q):
    if not re.search(r"\bvigen[e\u00e8]re\b", q, I):
        return None
    k = re.search(r"\b(?:key|password|keyword)\s*(?:is|=|:)?\s*[\"'`]?([A-Za-z]+)\b", q, I)
    t = rest(re.sub(r"\s*(?:with|using|and)?\s*(?:the\s+|a\s+)?(?:key|password|keyword)\s*(?:is|=|:)?\s*[\"'`]?[A-Za-z]+[\"'`]?", " ", q, flags=I), r"(?:(?:encode|encrypt|decode|decrypt)\s+)?(?:(?:this|with|in|a|the)\s+)*vigen[e\u00e8]re(?:\s+(?:cipher|encode|encrypt|decode|decrypt))*") or rest(re.sub(r"\s*(?:with|using|in)?\s*(?:the\s+|a\s+)?vigen[e\u00e8]re(?:\s+cipher)?|\s*(?:with|using|and)?\s*(?:the\s+|a\s+)?(?:key|password|keyword)\s*(?:is|=|:)?\s*[\"'`]?[A-Za-z]+[\"'`]?", " ", q, flags=I), r"(?:encode|encrypt|decode|decrypt)")
    if not k or not t:
        return None
    way, n, out = -1 if re.search(r"\bdec(?:ode|rypt)\b", q, I) else 1, 0, []
    for c in t:
        if c.isascii() and c.isalpha():
            out.append(shift(c, way * (ord(k[1][n % len(k[1])].lower()) - 97)))
            n += 1
        else:
            out.append(c)
    return say(box("".join(out)), "Each letter moves by the next letter of the key %s" % k[1].upper(), "Better than Caesar, but computers can still break it")


NATO = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", "Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu Zero One Two Three Four Five Six Seven Eight Nine".split()))


def nato(q):
    if not re.search(r"\bnato\b|\bphonetic alphabet\b|\bpilot alphabet\b", q, I):
        return None
    m = re.search(r"\b(?:spell|say|write|what is|what's)\s+[\"'`]?(.+?)[\"'`]?\s+(?:in|with|using)\s+(?:the\s+)?(?:nato|phonetic|pilot)", q, I) or re.search(r"\b(?:nato|phonetic|pilot)(?:\s+alphabet)?\s+(?:for|of|:)\s*[\"'`]?([A-Za-z0-9 ]+)", q, I)
    if m and re.search(r"[A-Za-z0-9]", m[1]) and len(m[1]) <= 60:
        return say("**%s**" % " ".join(NATO.get(c, "/") if c != " " else "/" for c in m[1].upper()))


def pig_latin(q):
    m = re.search(r"^\s*(?:(?:what(?:'s| is)|translate|say|convert|write|put)\s+)?[\"'`]?(.+?)[\"'`]?\s+(?:in|to|into)\s+pig latin\s*\??\s*$", q, I)
    if not m:
        return None

    def one(x):
        w, k = x[0], re.match(r"(?i)(?:[^aeiouy]*qu|y(?=[aeiou])|[^aeiouy]+)?", x[0])[0]
        r = w[len(k):] + k.lower() + "ay" if k else w + "way"
        return r[0].upper() + r[1:] if w[0].isupper() and len(w) > 1 else r
    return say("**%s**" % re.sub(r"[A-Za-z']+", one, m[1]))


def binary_text(q):
    m = re.search(r"\b((?:[01]{8}\s*){2,})(?:\s*(?:to|in|into|as)\s+(?:text|letters|words|ascii))?\s*\??\s*$", q, I)
    if m and re.search(r"\b(?:text|letters?|words?|decode|say|ascii|translate|mean)\b", q, I) and len(re.sub(r"\s", "", m[1])) >= 16:
        b = re.sub(r"\s", "", m[1])
        t = bytes(int(b[i:i + 8], 2) for i in range(0, len(b), 8)).decode("utf-8")
        return say("**%s**" % t) if t.isprintable() else None
    m = re.search(r"^\s*(?:(?:what(?:'s| is)|translate|say|convert|write|put|encode)\s+)?(?:the\s+(?:word|text)\s+)?[\"'`]?([A-Za-z][A-Za-z ,.!?']*?)[\"'`]?\s+(?:in|to|into|as)\s+binary(?:\s+code)?\s*\??\s*$", q, I)
    if m and len(m[1]) <= 60:
        return say(box(" ".join("{:08b}".format(c) for c in m[1].encode())), "8 bits for each letter (ASCII)")


# ---------------------------------------------------------------- puzzles, solved
def tic(q):
    if not re.search(r"\btic[ -]?tac[ -]?toe\b", q, I):
        return None
    t = re.split(r"\btic[ -]?tac[ -]?toe\b", q, flags=I)[1]
    b = re.findall(r"(?<![A-Za-z])[XO](?![A-Za-z])|[._\-#]|(?<![A-Za-z])[xo](?![A-Za-z])", re.sub(r"\b(?:i'?m|i am|me|play(?:ing)?|as|for|it'?s)\s+[XOxo]\b.*$", "", t))
    if len(b) != 9:
        c = re.search(r"\b([XOxo._\-]{9})\b|([XOxo._\-]{3})[\s/|,]+([XOxo._\-]{3})[\s/|,]+([XOxo._\-]{3})", t)
        b = list(c[1] or c[2] + c[3] + c[4]) if c else []
    if len(b) != 9:
        return None
    b = [x.upper() if x in "xoXO" else "" for x in b]
    lines = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
    won = lambda s: next((s[x] for x, y, z in lines if s[x] and s[x] == s[y] == s[z]), None)
    x, o = b.count("X"), b.count("O")
    if abs(x - o) > 1:
        return say("**That board can't happen**: there are %d X and %d O" % (x, o))
    if won(b):
        return say("**%s already won**" % won(b))
    if all(b):
        return say("**It's a draw**")
    who = re.search(r"\b(?:i'?m|i am|play(?:ing)?|as|for)\s+([XOxo])\b", q)
    me = who[1].upper() if who else "X" if x <= o else "O"

    @functools.lru_cache(maxsize=None)
    def best(s, turn):
        if won(s):
            return (10 - sum(map(bool, s))) * (1 if won(s) == me else -1), -1
        if all(s):
            return 0, -1
        all_ = [(best(s[:i] + (turn,) + s[i + 1:], "O" if turn == "X" else "X")[0], -abs(i - 4) % 2, -i) for i in range(9) if not s[i]]
        k = max(all_) if turn == me else min(all_)
        return k[0], -k[2]
    v, i = best(tuple(b), me)
    n = b[:]
    n[i] = me
    show = "\n".join(" | ".join(c or "." for c in n[r:r + 3]) for r in (0, 3, 6))
    return say("%s goes in the **%s**:\n\n%s" % (me, ["top left", "top middle", "top right", "middle left", "middle", "middle right", "bottom left", "bottom middle", "bottom right"][i], box(show)), "That wins" if won(n) else "You can force a win from there" if v > 0 else "It'll be a draw if you both play well" if v == 0 else "The other one can win if they see it")


def hanoi(q):
    m = re.search(r"\bhanoi\b", q, I) and re.search(r"\b(\d{1,3})\b", q)
    if not m or not 1 <= int(m[1]) <= 64:
        return None
    n, out = int(m[1]), []

    def go(k, a, b, c):
        if k:
            go(k - 1, a, c, b)
            out.append("%d: disk %d from %s to %s" % (len(out) + 1, k, a, c))
            go(k - 1, b, a, c)
    if n <= 5:
        go(n, "A", "B", "C")
    return say("**%s moves**%s" % ("{:,}".format(2 ** n - 1), "\n\n" + box("\n".join(out)) if out else ""), "2^%d \u2212 1. It can't be done in fewer" % n, *(["At one move a second that's %s years" % ("{:,.0f}".format(2 ** n / 31557600) if 2 ** n / 31557600 < 1e6 else g(2 ** n / 31557600 / 1e9) + " billion")] if n > 25 else []))


def magic(q):
    m = re.search(r"\bmagic square\b", q, I) and re.search(r"\b(\d{1,2})(?=\s*(?:x|\u00d7|by|\b))", q)
    if not re.search(r"\bmagic square\b", q, I) or re.search(r"\bwhat is a\b|\bwhat are\b", q, I) and not m:
        return None
    n = int(m[1]) if m else 3
    if not 3 <= n <= 12:
        return None if n > 12 else say("There's no %d by %d magic square" % (n, n))
    odd = lambda k: [[k * ((r + c + 1 + k // 2) % k) + (r + 2 * c + 1) % k + 1 for c in range(k)] for r in range(k)]
    if n % 2:
        s = odd(n)
    elif n % 4 == 0:
        s = [[n * n - (r * n + c) if (r % 4 in (0, 3)) == (c % 4 in (0, 3)) else r * n + c + 1 for c in range(n)] for r in range(n)]
    else:
        h, k = n // 2, (n - 2) // 4
        a = odd(h)
        s = [[0] * n for _ in range(n)]
        for r in range(h):
            for c in range(h):
                s[r][c], s[r + h][c + h], s[r][c + h], s[r + h][c] = a[r][c], a[r][c] + h * h, a[r][c] + 2 * h * h, a[r][c] + 3 * h * h
        for r in range(h):
            for c in range(n):
                if c < k and r != h // 2 or r == h // 2 and 1 <= c <= k or c > n - k:
                    s[r][c], s[r + h][c] = s[r + h][c], s[r][c]
    t = n * (n * n + 1) // 2
    if any(sum(x) != t for x in s) or any(sum(x) != t for x in zip(*s)) or sum(s[i][i] for i in range(n)) != t or sum(s[i][-1 - i] for i in range(n)) != t:
        return None
    w = len(str(n * n))
    return say(box("\n".join(" ".join(str(x).rjust(w) for x in r) for r in s)), "Every row, column and diagonal adds up to **%d**" % t)


def make_number(q):
    m = re.match(r"^\s*(?:how (?:do|can) (?:i|you) )?(?:make|get|reach)\s+(\d{1,4})\s+(?:from|with|using|out of)\s+((?:\d{1,3}[\s,]*(?:and\s+)?){3,6})\s*\??\s*$", q, I)
    if not m:
        return None
    goal, ns = int(m[1]), [int(x) for x in re.findall(r"\d+", m[2])]
    if len(ns) > 6 or len(ns) < 3:
        return None
    found, seen, tries = None, set(), 0

    def go(items):
        nonlocal found, tries
        for v, t, _ in items:
            if v == goal and (len(items) == 1 or len(ns) > 4):
                found = t
                return True
        key = tuple(sorted(v for v, _, _ in items))
        if key in seen or len(items) == 1 or tries > 400000:
            return False
        seen.add(key)
        for i, j in itertools.permutations(range(len(items)), 2):
            (a, s, p), (b, t, r) = items[i], items[j]
            left = [x for k, x in enumerate(items) if k not in (i, j)]
            for o in "+*-/":
                tries += 1
                if o in "+*" and i > j or o == "/" and (b == 0) or o == "-" and a < b:
                    continue
                v = a + b if o == "+" else a * b if o == "*" else a - b if o == "-" else Fraction(a) / b
                w = 1 if o in "+-" else 2
                x = "(%s)" % s if p < w else s
                y = "(%s)" % t if r < w or r == w and o in "-/" else t
                if go(left + [(v, "%s %s %s" % (x, {"*": "\u00d7", "/": "\u00f7", "-": "\u2212"}.get(o, o), y), w)]):
                    return True
        return False
    from fractions import Fraction
    go([(Fraction(n), str(n), 3) for n in ns])
    if found:
        return say("**%s = %d**" % (found, goal), "I tried every order and every sign")
    return say("**It can't be done** with + \u2212 \u00d7 \u00f7 and each number once" if tries <= 400000 else "**I didn't find one**, and there are too many ways to try them all")


def letters_sum(q):
    m = re.search(r"\b([A-Z]{2,8}(?:\s*\+\s*[A-Z]{1,8})+)\s*=\s*([A-Z]{2,9})\b", q)
    if not m or not re.search(r"\b(?:solve|puzzle|crack|cryptarithm|alphametic|letters?|digits?)\b", q, I):
        return None
    adds, total = re.findall(r"[A-Z]+", m[1]), m[2]
    cs = sorted(set("".join(adds) + total))
    if len(cs) > 10:
        return say("**It can't be solved**: there are %d letters, but only 10 digits" % len(cs))
    first = {w[0] for w in adds + [total] if len(w) > 1}
    wide = max(map(len, adds + [total]))
    out, val = [], {}

    def go(col, k, carry):
        """Column by column from the right, so wrong tries stop early."""
        if len(out) > 1:
            return
        if col == wide:
            if carry == 0:
                out.append(dict(val))
            return
        here = [w[-1 - col] for w in adds if col < len(w)]
        if k < len(here):
            c = here[k]
            if c in val:
                return go(col, k + 1, carry)
            for v in range(10):
                if v not in val.values() and not (v == 0 and c in first):
                    val[c] = v
                    go(col, k + 1, carry)
                    del val[c]
            return
        s = carry + sum(val[c] for c in here)
        if col >= len(total):
            return go(col + 1, 0, s // 10) if s % 10 == 0 else None
        c, v = total[-1 - col], s % 10
        if c in val:
            return go(col + 1, 0, s // 10) if val[c] == v else None
        if v not in val.values() and not (v == 0 and c in first):
            val[c] = v
            go(col + 1, 0, s // 10)
            del val[c]
    go(0, 0, 0)
    if not out:
        return say("**It can't be solved**")
    num = lambda w: "".join(str(out[0][c]) for c in w)
    return say("**%s = %s**" % (" + ".join(num(w) for w in adds), num(total)), ", ".join("%s = %d" % (c, out[0][c]) for c in cs), "It's the only answer" if len(out) == 1 else "There's more than one answer")


def jugs(q):
    m = re.search(r"\b(?:jugs?|buckets?|pitchers?|containers?|bottles?)\b", q, I)
    n = [int(x) for x in re.findall(r"\b(\d{1,3})\b", q)]
    t = re.search(r"\b(?:measure|get|make|exactly)\s+(?:exactly\s+)?(\d{1,3})\b", q, I)
    if not m or not t or len(n) != 3 or not re.search(r"\b(?:liters?|litres?|gallons?|l|cups?|ml|quarts?)\b", q, I):
        return None
    goal = int(t[1])
    n.remove(goal)
    a, b = n
    if not a or not b or max(a, b) > 200:
        return None
    if goal > max(a, b) or goal % math.gcd(a, b):
        return say("**It can't be done** with a %d and a %d" % (a, b), "You can only get multiples of %d, up to %d" % (math.gcd(a, b), max(a, b)))
    back, todo = {(0, 0): None}, collections.deque([(0, 0)])
    while todo:
        x, y = s = todo.popleft()
        if goal in s:
            break
        p, r = min(x, b - y), min(y, a - x)
        for k, w in (((a, y), "Fill the %d" % a), ((x, b), "Fill the %d" % b), ((0, y), "Empty the %d" % a), ((x, 0), "Empty the %d" % b), ((x - p, y + p), "Pour the %d into the %d" % (a, b)), ((x + r, y - r), "Pour the %d into the %d" % (b, a))):
            if k not in back:
                back[k] = (s, w)
                todo.append(k)
    out = []
    while back[s]:
        out.append("%s: now %d and %d" % (back[s][1], *s))
        s = back[s][0]
    return say("**%d steps**:\n\n%s" % (len(out), "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(out[::-1]))), "It can't be done in fewer")


def queens(q):
    m = re.search(r"\b(\d{1,2}|eight)[- ]?queens?\b|\bn[- ]?queens?\b.*?\b(\d{1,2})\b", q, I)
    if not m or not re.search(r"\b(?:solve|puzzle|problem|place|put|solution)\b", q, I):
        return None
    n = 8 if (m[1] or "").lower() == "eight" else int(m[1] or m[2])
    if n in (2, 3):
        return say("**It can't be done** on a %d by %d board" % (n, n))
    if not 1 <= n <= 16:
        return None
    at = []

    def go(r):
        if r == n:
            return True
        o = list(range(n))
        rng.shuffle(o)
        for c in o:
            if all(c != k and abs(c - k) != r - i for i, k in enumerate(at)):
                at.append(c)
                if go(r + 1):
                    return True
                at.pop()
        return False
    go(0)
    return say(box("\n".join(" ".join("Q" if c == k else "." for c in range(n)) for k in at)), "No two queens share a row, a column or a diagonal", *(["There are 92 answers. Ask again for another one"] if n == 8 else []))


def nim(q):
    m = re.search(r"\bnim\b", q, I) and re.search(r"((?:\d{1,3}[\s,]*(?:and\s+)?){2,8})", q)
    if not m:
        return None
    p = [int(x) for x in re.findall(r"\d+", m[1])]
    if len(p) < 2 or not any(p):
        return None
    x = functools.reduce(lambda a, b: a ^ b, p)
    if not x:
        return say("**You lose if they play well**: the piles %s are balanced" % ", ".join(map(str, p)), "Take 1 from the biggest pile, and hope for a mistake", "That's when taking the last one wins")
    i = next(i for i, v in enumerate(p) if v ^ x < v)
    n = p[:]
    n[i] ^= x
    return say("Take **%d from the pile of %d**, so it's %s" % (p[i] - n[i], p[i], ", ".join(map(str, n))), "Now the piles are balanced (their XOR is 0), and you can always win", "That's when taking the last one wins")


def josephus(q):
    m = re.search(r"\bjosephus\b", q, I) and re.findall(r"\b(\d{1,6})(?:st|nd|rd|th)?\b", q)
    if not m or len(m) != 2:
        return None
    n, k = int(m[0]), int(m[1])
    if not 1 <= n <= 100000 or k < 1:
        return None
    r = 0
    for i in range(2, n + 1):
        r = (r + k) % i
    return say("Stand in place **%d**" % (r + 1), "%d people in a circle, and every %s one is out" % (n, "%d%s" % (k, "th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th"))))


# ---------------------------------------------------------------- cards and tournaments
RANK = {c: i for i, c in enumerate("23456789TJQKA", 2)}
HANDS = ("high card", "a pair", "two pairs", "three of a kind", "a straight", "a flush", "a full house", "four of a kind", "a straight flush")


def hand(cs):
    r = sorted((RANK[c[0]] for c in cs), reverse=True)
    n = sorted(((r.count(x), x) for x in set(r)), reverse=True)
    flat = [x for _, x in n]
    flush = len({c[1] for c in cs}) == 1
    top = r[0] if len(n) == 5 and r[0] - r[4] == 4 else 5 if r == [14, 5, 4, 3, 2] else 0
    c = [x for x, _ in n]
    k = 8 if top and flush else 7 if c[0] == 4 else 6 if c[:2] == [3, 2] else 5 if flush else 4 if top else 3 if c[0] == 3 else 2 if c[:2] == [2, 2] else 1 if c[0] == 2 else 0
    return (k, [top] if top else flat)


def poker(q):
    cs = [c.upper().replace("10", "T") for c in re.findall(r"\b((?:10|[2-9TJQKA])[SHDC])\b", q, I)]
    if len(cs) not in (5, 7, 10) or len(set(cs)) != len(cs) or not re.search(r"\b(?:poker|hand|hands|cards?|beats?|wins?)\b", q, I):
        return None
    name = lambda h: "a royal flush" if h == (8, [14]) else HANDS[h[0]]
    if len(cs) == 10:
        a, b = hand(cs[:5]), hand(cs[5:])
        return say("**It's a tie**: both have %s" % name(a) if a == b else "**The %s hand wins** with %s" % (("first", name(a)) if a > b else ("second", name(b))), "First: %s. Second: %s" % (name(a), name(b)), *(["Same kind, so the higher cards decide"] if a[0] == b[0] and a != b else []))
    best = max((hand(c), c) for c in itertools.combinations(cs, 5))
    return say("**%s**" % (name(best[0])[0].upper() + name(best[0])[1:]), *(["Best five: %s" % " ".join(best[1])] if len(cs) == 7 else []))


def draw(q):
    m = re.match(r"^\s*(?:please\s+)?(?:pick|draw|deal|give me)\s+(?:me\s+)?(a|one|\d{1,2})\s+(?:random\s+|playing\s+)*cards?\s*(?:from a deck)?\s*[.!?]?\s*$", q, I)
    if m:
        n = 1 if m[1].lower() in ("a", "one") else int(m[1])
        if 1 <= n <= 52:
            deck = ["%s of %s" % (r, s) for s in ("spades", "hearts", "diamonds", "clubs") for r in ["Ace"] + list(map(str, range(2, 11))) + ["Jack", "Queen", "King"]]
            return say(", ".join("**%s**" % c for c in rng.sample(deck, n)), "From one shuffled deck of 52, so no card comes twice" if n > 1 else "1 of 52")
    m = re.match(r"^\s*(?:please\s+)?(?:spin (?:a|the) wheel|pick (?:one|for me|randomly)|choose (?:one|for me|randomly)|help me (?:pick|choose|decide))\s*(?:with|from|between|of|:)?\s*:?\s*(.+?)\s*[.?!]?\s*$", q, I | re.S)
    if m:
        x = [a.strip(" .") for a in re.split(r"\s*,\s*(?:or\s+|and\s+)?|\s+or\s+|\s+and\s+|\n", m[1]) if a.strip(" .")]
        if 2 <= len(x) <= 50:
            return say("**%s**" % rng.choice(x), "Picked by chance: each had 1 in %d" % len(x))


def robin(q):
    if not re.search(r"\bround[- ]robin\b", q, I):
        return None
    n = re.search(r"\b(\d{1,2})\s+(?:teams?|players?|people)\b", q, I)
    from home import names
    t = re.search(r"\b(?:for|with|between|of|:)\s*:?\s*([^:]+)$", q, I)
    x = ["Team %d" % (i + 1) for i in range(int(n[1]))] if n else names(t[1]) if t else []
    if not 3 <= len(x) <= 20:
        return None
    real = len(x)
    x += [None] if len(x) % 2 else []
    k, out = len(x), []
    for r in range(k - 1):
        games = [(x[i], x[k - 1 - i]) for i in range(k // 2)]
        rests = next((a or b for a, b in games if not a or not b), None)
        out.append("- **Round %d:** %s%s" % (r + 1, ", ".join("%s \u2013 %s" % g_ for g_ in games if all(g_)), " (%s rests)" % rests if rests else ""))
        x = [x[0], x[-1]] + x[1:-1]
    return say("\n".join(out), "Everyone plays everyone once: %d games" % (real * (real - 1) // 2))


def bracket(q):
    if not re.search(r"\bbracket\b|\bknockout\b|\belimination\b", q, I) or re.search(r"\bbrackets?\b.*\b(?:code|math|python|holder|3d|curly|square)\b", q, I):
        return None
    n = re.search(r"\b(\d{1,2})\s+(?:teams?|players?|people)\b", q, I)
    from home import names
    t = re.search(r"\b(?:for|with|between|of|:)\s*:?\s*([^:]+)$", q, I)
    x = ["Player %d" % (i + 1) for i in range(int(n[1]))] if n else names(t[1]) if t else []
    if not 3 <= len(x) <= 32:
        return None
    if not n:
        rng.shuffle(x)
    size = 2 ** math.ceil(math.log2(len(x)))
    order = [1]
    while len(order) < size:
        order = [y for o in order for y in (o, 2 * len(order) + 1 - o)]
    x = {i + 1: v for i, v in enumerate(x)}
    games, free, out = [], [], []
    for i in range(0, size, 2):
        a, b = x.get(order[i]), x.get(order[i + 1])
        if a and b:
            games.append("%s \u2013 %s" % (a, b))
        else:
            free.append(a or b)
    out.append("**%s**\n%s%s" % ("First round" if size > 4 else "Semifinals", "\n".join("%d. %s" % (i + 1, y) for i, y in enumerate(games)), "\n\nStraight to the next round: %s" % ", ".join(free) if free else ""))
    k, last = size // 2, len(games)
    while k >= 2:
        out.append("**%s**: %s" % ("Final" if k == 2 else "Semifinals" if k == 4 else "Quarterfinals" if k == 8 else "Round of %d" % k, "%d game%s" % (k // 2, "" if k == 2 else "s")))
        k //= 2
    return say("\n\n".join(out), "%d games in all, because every game sends one home" % (len(x) - 1), *(["The order is by chance" if not n else "The best players go in the lowest numbers, so they meet late"]))


def scramble(q):
    if not re.search(r"\b(?:rubik'?s?|cube)\b", q, I) or not re.search(r"\bscrambl", q, I) or re.search(r"\bhow (?:do|to)\b", q, I):
        return None
    out = []
    while len(out) < (9 if re.search(r"\b2x2\b", q, I) else 20):
        m = rng.choice("RUF" if re.search(r"\b2x2\b", q, I) else "RLUDFB")
        ax = lambda c: "RLUDFB".index(c) // 2
        if out and out[-1][0] == m or len(out) > 1 and ax(out[-1][0]) == ax(out[-2][0]) == ax(m):
            continue
        out.append(m + rng.choice(("", "'", "2")))
    return say("**%s**" % " ".join(out), "Hold it with white on top and green in front", "' means turn it the other way, and 2 means twice")


# ---------------------------------------------------------------- puzzles to print
def word_search(q):
    m = re.search(r"\bword ?search\b.*?(?:with|of|from|using|for|:)\s*:?\s*(?:the words?\s*:?\s*)?(.+)$", q, I | re.S)
    if not m or not re.search(r"\b(?:make|create|generate|build|give)\b", q, I):
        return None
    w = [re.sub(r"[^A-Z]", "", x.upper()) for x in re.split(r",|\n|\band\b", m[1], flags=I)]
    w = sorted({x for x in w if 2 <= len(x) <= 16}, key=lambda x: (-len(x), x))
    if len(w) < 2 or len(w) > 25:
        return None
    n = max(len(w[0]) + 1, math.ceil(math.sqrt(sum(map(len, w)) * 2.2)), 8)
    for size in range(n, n + 8):
        for _ in range(30):
            b, ok = {}, True
            for x in w:
                spots = [(r, c, a, d) for r in range(size) for c in range(size) for a, d in ((0, 1), (1, 0), (1, 1), (-1, 1)) if 0 <= r + a * (len(x) - 1) < size and c + d * (len(x) - 1) < size]
                rng.shuffle(spots)
                s = next((s for s in spots if all(b.get((s[0] + s[2] * i, s[1] + s[3] * i), ch) == ch for i, ch in enumerate(x))), None)
                if not s:
                    ok = False
                    break
                b.update({(s[0] + s[2] * i, s[1] + s[3] * i): ch for i, ch in enumerate(x)})
            if ok:
                key = "\n".join(" ".join(b.get((r, c), ".") for c in range(size)) for r in range(size))
                full = "\n".join(" ".join(b.get((r, c)) or rng.choice("ABCDEFGHIKLMNOPRSTUW") for c in range(size)) for r in range(size))
                return say("%s\n\nFind: **%s**\n\nThe answers:\n\n%s" % (box(full), ", ".join(sorted(w)), box(key)), "Words go right, down, and both slanted ways")
    return None


def bingo(q):
    if not re.search(r"\bbingo\b", q, I) or not re.search(r"\b(?:make|create|generate|give|print)\b", q, I):
        return None
    n = re.search(r"\b(\d{1,2})\b", q)
    n = max(1, min(int(n[1]) if n else 1, 8))
    out = []
    for _ in range(n):
        cols = [rng.sample(range(15 * i + 1, 15 * i + 16), 5) for i in range(5)]
        out.append(" B  I  N  G  O\n" + "\n".join(" ".join("**" if r == c == 2 else str(cols[c][r]).rjust(2) for c in range(5)) for r in range(5)))
    return say(box("\n\n".join(out)), "** in the middle is free")


def maze(q):
    if not re.search(r"\b(?:make|create|generate|draw|give me|print)\b.*\bmaze\b", q, I) or re.search(r"\b(?:code|program|game|robot|python|3d|print(?:er|ed))\b", q, I):
        return None
    m = re.search(r"\b(\d{1,2})\s*(?:x|\u00d7|by)\s*(\d{1,2})\b", q)
    w, h = (max(3, min(int(m[1]), 25)), max(3, min(int(m[2]), 25))) if m else (16, 10)
    grid = [["#"] * (2 * w + 1) for _ in range(2 * h + 1)]
    path, grid[1][1] = [(0, 0)], " "
    back = {}
    while path:
        x, y = path[-1]
        o = [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= a < w and 0 <= b < h and grid[2 * b + 1][2 * a + 1] == "#"]
        if not o:
            path.pop()
            continue
        a, b = rng.choice(o)
        grid[2 * b + 1][2 * a + 1] = grid[y + b + 1][x + a + 1] = " "
        back[a, b] = x, y
        path.append((a, b))
    grid[1][0] = grid[2 * h - 1][2 * w] = " "
    show = lambda: "\n".join("".join("\u2588\u2588" if c == "#" else "\u00b7\u00b7" if c == "." else "  " for c in r).rstrip() for r in grid)
    plain = show()
    at = (w - 1, h - 1)
    while at:
        grid[2 * at[1] + 1][2 * at[0] + 1] = "."
        k = back.get(at)
        if k:
            grid[at[1] + k[1] + 1][at[0] + k[0] + 1] = "."
        at = k
    return say("Go in at the top left, and out at the bottom right:\n\n%s\n\nThe way through:\n\n%s" % (box(plain), box(show())), "Or walk through one on the Games page: *play maze*")


def play(q):
    """"Play chess" goes to the Games page."""
    m = re.match(r"^\s*(?:let'?s\s+|can we\s+|can i\s+|i want to\s+|i wanna\s+)?(?:play|start|open)\s+(?:a\s+(?:game\s+of\s+|round\s+of\s+)?|some\s+|the\s+)?(.+?)\s*(?:with (?:me|you)|against (?:you|the computer))?\s*[.!?]?\s*$", q, I)
    m = m or re.match(r"^\s*(?:please\s+)?(?:make|give|create|generate)\s+(?:me\s+)?(?:an?\s+)?(?:new\s+)?(sudoku)(?:\s+puzzle)?\s*[.!?]?\s*$", q, I)
    if not m and not re.match(r"^\s*(?:show me (?:the |your )?games|what games (?:can i play|do you have)|i'?m bored)\s*[.!?]?\s*$", q, I):
        return None
    import games
    import server
    t = re.sub(r"[^a-z0-9]", "", m[1].lower()) if m else "games"
    k = next((k for k, v in games.GAMES.items() if t in [re.sub(r"[^a-z0-9]", "", x.lower()) for x in (k, v[1], *v[3])]), None)
    if not k and t not in ("game", "games", "agame", "somegames"):
        return None
    u = "http://localhost:%d/games" % server.PORT
    if k:
        return say("[**Play %s**](%s?game=%s)" % (games.GAMES[k][1], u, k), games.GAMES[k][2], "It runs on this computer, so it works without internet")
    return say("[**Open the games**](%s)" % u, "There are %d: %s" % (len(games.GAMES), ", ".join(v[1] for v in games.GAMES.values())))


TOOLS = [unscramble, from_letters, pattern, is_word, score, palindrome, vigenere, caesar, morse, nato, pig_latin, binary_text, tic, hanoi, magic, make_number, letters_sum, jugs, queens, nim, josephus, poker, draw, robin, bracket, scramble, word_search, bingo, maze, play]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 700 or "```" in q:
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError):
            r = None
        if r:
            return r
    return None
