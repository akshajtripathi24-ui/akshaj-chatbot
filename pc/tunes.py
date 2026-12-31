"""Extra features 441 to 476: exact music theory and sound. Notes are spelled the right way: D major has an F#, never a Gb."""
import math
import re

from workshop import I, N, f, g, say

STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ORDER = "CDEFGAB"
SHARP, FLAT = "C C# D D# E F F# G G# A A# B".split(), "C Db D Eb E F Gb G Ab A Bb B".split()
NOTE = r"([A-G])(#|\u266f|b|\u266d|\s?sharp|\s?flat)?"
has = lambda q, rx: bool(re.search(rx, q, I))


def note(a, b=""):
    b = (b or "").strip().lower()
    return a.upper() + {"\u266f": "#", "sharp": "#", "\u266d": "b", "flat": "b"}.get(b, b)


def pc(n):
    return (STEP[n[0]] + n.count("#") - n[1:].count("b")) % 12


def spell(letter, p):
    """Pitch p written with this letter: ("E", 3) is Eb."""
    d = (p - STEP[letter] + 6) % 12 - 6
    return letter + ("#" * d if d > 0 else "b" * -d)


def build(root, parts):
    """Notes from (semitones, letters up) pairs."""
    i = ORDER.index(root[0])
    return [spell(ORDER[(i + l) % 7], (pc(root) + s) % 12) for s, l in parts]


def freq(n, octave, a4=440.0):
    return a4 * 2 ** ((STEP[n[0]] + n.count("#") - n[1:].count("b") + 12 * (octave + 1) - 69) / 12)


def midi_name(m, flats=False):
    return "%s%d" % ((FLAT if flats else SHARP)[m % 12], m // 12 - 1)


SEVEN = lambda *s: list(zip(s, range(7)))
SCALES = {"major": SEVEN(0, 2, 4, 5, 7, 9, 11), "minor": SEVEN(0, 2, 3, 5, 7, 8, 10), "harmonic minor": SEVEN(0, 2, 3, 5, 7, 8, 11), "melodic minor": SEVEN(0, 2, 3, 5, 7, 9, 11), "dorian": SEVEN(0, 2, 3, 5, 7, 9, 10), "phrygian": SEVEN(0, 1, 3, 5, 7, 8, 10), "lydian": SEVEN(0, 2, 4, 6, 7, 9, 11), "mixolydian": SEVEN(0, 2, 4, 5, 7, 9, 10), "locrian": SEVEN(0, 1, 3, 5, 6, 8, 10),
          "major pentatonic": [(0, 0), (2, 1), (4, 2), (7, 4), (9, 5)], "minor pentatonic": [(0, 0), (3, 2), (5, 3), (7, 4), (10, 6)], "blues": [(0, 0), (3, 2), (5, 3), (6, 4), (7, 4), (10, 6)]}
FEEL = {"major": "Sounds bright", "minor": "Sounds sad or serious", "harmonic minor": "Sounds dramatic", "dorian": "A minor scale that's a bit brighter", "phrygian": "Dark, a bit Spanish", "lydian": "Dreamy, like film music", "mixolydian": "Rock and folk", "major pentatonic": "No wrong notes: great for a first solo", "minor pentatonic": "The rock solo scale", "blues": "The minor pentatonic with one blue note"}
T3, M3, P5 = (3, 2), (4, 2), (7, 4)
CHORDS = {"": [(0, 0), M3, P5], "m": [(0, 0), T3, P5], "7": [(0, 0), M3, P5, (10, 6)], "maj7": [(0, 0), M3, P5, (11, 6)], "m7": [(0, 0), T3, P5, (10, 6)], "dim": [(0, 0), T3, (6, 4)], "dim7": [(0, 0), T3, (6, 4), (9, 6)], "m7b5": [(0, 0), T3, (6, 4), (10, 6)], "aug": [(0, 0), M3, (8, 4)], "sus2": [(0, 0), (2, 1), P5], "sus4": [(0, 0), (5, 3), P5], "6": [(0, 0), M3, P5, (9, 5)], "m6": [(0, 0), T3, P5, (9, 5)], "9": [(0, 0), M3, P5, (10, 6), (2, 1)], "m9": [(0, 0), T3, P5, (10, 6), (2, 1)], "maj9": [(0, 0), M3, P5, (11, 6), (2, 1)], "add9": [(0, 0), M3, P5, (2, 1)], "5": [(0, 0), P5]}
WORDS = {"": "major", "m": "minor", "7": "7", "maj7": "major 7", "m7": "minor 7", "dim": "diminished", "dim7": "diminished 7", "m7b5": "half-diminished", "aug": "augmented", "sus2": "sus2", "sus4": "sus4", "6": "6", "m6": "minor 6", "9": "9", "m9": "minor 9", "maj9": "major 9", "add9": "add9", "5": "power chord"}
KIND = r"(maj7|maj9|M7|min7|m7b5|m7|m9|m6|min|dim7|dim|aug|sus2|sus4|add9|m|7|9|6|5)?"
CHORD = r"(?<![A-Za-z#/])([A-G])([#b\u266f\u266d])?" + KIND + r"(/[A-G][#b]?)?(?![A-Za-z0-9#])"
LONG = {"M7": "maj7", "min7": "m7", "min": "m"}


def chords_in(t):
    """[("G", "m7", "/B")] for every chord name in the text."""
    return [(note(a, b), LONG.get(k, k), s) for a, b, k, s in re.findall(CHORD, t)]


def named_chord(q):
    """One chord, also in words: G7, G minor, Bb major 7."""
    m = re.search(r"(?<![A-Za-z])" + NOTE + r"\s+(major|minor|maj|min|diminished|augmented|dominant)(?:\s+(7|9|6)(?:th)?|\s+(seventh))?\b", q, 0) or re.search(r"(?<![A-Za-z])([A-G])([#b])?\s+(major|minor)(?:\s+(7))?()\b", q)
    if m:
        w, n = m[3][:3], m[4] or ("7" if m[5] else "")
        k = {"maj": "maj" + n if n in ("7", "9") else n, "min": "m" + n, "dim": "dim" + n, "aug": "aug", "dom": n or "7"}[w]
        return (note(m[1], m[2]), k, "") if k in CHORDS else None
    c = chords_in(re.sub(r"\b(?:A|a)\s+(?=chord\b(?!\s+(?:on|in|have|has)))", " ", q))
    return c[0] if c else None


def key_of(q):
    """("G", "minor") from "G minor" or "in G"."""
    m = re.search(r"(?<![A-Za-z])" + NOTE + r"\s*(major|minor|maj|min|m)?\b(?!\s*(?:#|string))", re.sub(r"\b(?:What|Which|How|A key|A scale)\b", " ", q))
    return (note(m[1], m[2]), "minor" if (m[3] or "").startswith("mi") or m[3] == "m" else "major") if m else None


# ---------------------------------------------------------------- notes
def note_freq(q):
    m = re.search(r"(?<![A-Za-z])([A-Ga-g])(#|b|\u266f|\u266d)?(-?\d)\b(?!\s*(?:major|minor|chord))", q) or re.search(r"\b(middle)\s+C()()\b", q, I)
    if not m or not has(q, r"\bfreq\w*|\bhz\b|\bhertz\b|\bpitch\b") or has(q, r"\bcode\b|\bharmonic|\bpipe\b|\blength\b"):
        return None
    n, o = ("C", 4) if m[1].lower() == "middle" else (note(m[1], m[2]), int(m[3]))
    a = re.search(r"\bA\s*(?:4)?\s*=\s*(4\d\d)\b", q)
    a = float(a[1]) if a else 440.0
    x = freq(n, o, a)
    return say("**%s Hz**" % g(x, 5), "440 \u00d7 2^(steps from A4 \u00f7 12)" if a == 440 else "With A4 = %s" % g(a), "It's MIDI note %d. One octave up is twice as fast: %s Hz" % (STEP[n[0]] + n.count("#") - n[1:].count("b") + 12 * (o + 1), g(2 * x, 5)))


def freq_note(q):
    m = re.search(N + r"\s*(?:hz|hertz)\b", q, I)
    if not m or not has(q, r"\b(?:what|which|closest|nearest)\s+note\b|\bnote (?:is|for|of)\b|\bto a note\b") or not 15 < f(m[1]) < 20000:
        return None
    x = 69 + 12 * math.log2(f(m[1]) / 440)
    n = round(x)
    c = round(100 * (x - n))
    return say("**%s**%s" % (midi_name(n), "" if not c else ", %d cents too %s" % (abs(c), "high" if c > 0 else "low")), "%s is exactly %s Hz" % (midi_name(n), g(440 * 2 ** ((n - 69) / 12), 5)), *(["100 cents is one key on the piano. Most people hear 10 or more"] if c else []))


def midi(q):
    m = re.search(r"\bmidi(?:\s+note)?(?:\s+number)?\s+(\d{1,3})\b", q, I)
    if m and int(m[1]) < 128:
        n = int(m[1])
        return say("**%s**%s" % (midi_name(n), " or %s" % midi_name(n, True) if "#" in midi_name(n) else ""), "%s Hz" % g(440 * 2 ** ((n - 69) / 12), 5), *(["That's middle C"] if n == 60 else []))
    m = re.search(r"(?<![A-Za-z])([A-G])(#|b)?(-?\d)\b", q)
    if m and has(q, r"\bmidi\b"):
        return say("**%d**" % (pc(note(m[1], m[2])) + 12 * (int(m[3]) + 1)), "Middle C (C4) is 60, and each key is one more")


def piano_key(q):
    if not has(q, r"\bpiano\b") or not has(q, r"\bkey\b"):
        return None
    m = re.search(r"\bkey\s+(?:number\s+)?(\d{1,2})\b", q, I)
    if m and 1 <= int(m[1]) <= 88:
        n = int(m[1]) + 20
        return say("**%s**" % midi_name(n), "%s Hz. A piano has 88 keys, from A0 to C8" % g(440 * 2 ** ((n - 69) / 12), 5))
    m = re.search(r"(?<![A-Za-z])([A-G])(#|b)?(\d)\b", q) or re.search(r"\b(middle) C()()\b", q, I)
    if m:
        n = 60 if m[1].lower() == "middle" else pc(note(m[1], m[2])) + 12 * (int(m[3]) + 1)
        return say("**Key %d** of 88" % (n - 20), "Counted from the left") if 21 <= n <= 108 else None


GAPS = ("the same note", "minor second", "major second", "minor third", "major third", "perfect fourth", "tritone", "perfect fifth", "minor sixth", "major sixth", "minor seventh", "major seventh", "octave")
SONGS = {1: "*Jaws*", 2: "*Happy Birthday*", 3: "*Greensleeves*", 4: "*When the Saints Go Marching In*", 5: "*Here Comes the Bride*", 6: "*The Simpsons*", 7: "*Twinkle, Twinkle, Little Star*", 8: "*The Entertainer* (3rd and 4th notes)", 9: "*My Bonnie Lies over the Ocean*", 10: "*Somewhere* from West Side Story", 12: "*Somewhere over the Rainbow*"}


def interval(q):
    m = re.search(r"\b(?:interval|distance|how (?:far|many (?:semitones|half steps)))\b.*?(?<![A-Za-z])" + NOTE + r"\s*(?:to|and|-|up to)\s*" + NOTE + r"(?![A-Za-z])", q)
    if not m and has(q, r"^\s*(?:what|interval|how)"):
        m = re.search(r"(?i:\b(?:interval|distance|how (?:far|many (?:semitones|half steps)))\b).*?(?<![A-Za-z])" + NOTE + r"\s*(?:to|and|-|up to)\s*" + NOTE + r"(?![A-Za-z])", q)
    if not m:
        return None
    a, b = note(m[1], m[2]), note(m[3], m[4])
    d, l = (pc(b) - pc(a)) % 12, (ORDER.index(b[0]) - ORDER.index(a[0])) % 7
    base = [0, 2, 4, 5, 7, 9, 11][l]
    off = (d - base + 6) % 12 - 6
    perfect = l in (0, 3, 4)
    k = {0: "perfect" if perfect else "major", 1: "augmented", -1: "diminished" if perfect else "minor", -2: "diminished"}.get(off)
    name = "%s %s" % (k, ("unison", "second", "third", "fourth", "fifth", "sixth", "seventh")[l]) if k and not (l == 0 and d == 0) else GAPS[d]
    return say("A **%s**, %d semitone%s up" % (name, d, "" if d == 1 else "s") if d else "**The same note**" if a == b else "**The same key on the piano**, with two names", *(["It sounds like the start of %s" % SONGS[d]] if d in SONGS else []), *(["Down from %s to %s it's %d semitones" % (a, b, 12 - d)] if d else []))


def steps_up(q):
    m = re.search(r"\b(\d{1,2}|one|two|three|a)\s+(semitones?|half[- ]steps?|whole[- ]steps?|tones?|octaves?)\s+(up|above|higher than|down|below|lower than)\b.{0,12}?(?<![A-Za-z])" + NOTE + r"(\d)?(?![A-Za-z])", q)
    if not m or has(q, r"\btranspose\b|\bchords?\b"):
        return None
    k = {"one": 1, "a": 1, "two": 2, "three": 3}.get(m[1]) or int(m[1])
    k *= 12 if m[2][0] == "o" else 2 if m[2][0] in "wt" else 1
    k *= -1 if m[3] in ("down", "below", "lower than") else 1
    n = note(m[4], m[5])
    base = pc(n) + 12 * (int(m[6]) + 1 if m[6] else 5)
    a, b = midi_name(base + k), midi_name(base + k, True)
    cut = (lambda x: x) if m[6] else (lambda x: re.sub(r"-?\d+$", "", x))
    return say("**%s**%s" % (cut(b if "b" in n else a), " (also called %s)" % cut(a if "b" in n else b) if a != b else ""))


# ---------------------------------------------------------------- scales and chords
def scale(q):
    m = re.search(r"(?<![A-Za-z])" + NOTE + r"\s+((?:(?:natural|harmonic|melodic)\s+)?(?:major|minor)(?:\s+pentatonic)?|pentatonic(?:\s+(?:major|minor))?|dorian|phrygian|lydian|mixolydian|locrian|aeolian|ionian|blues)\b", q) or re.search(r"(?<![A-Za-z])([A-G])(#|b)?\s+((?i:(?:(?:natural|harmonic|melodic)\s+)?(?:major|minor)(?:\s+pentatonic)?|pentatonic(?:\s+(?:major|minor))?|dorian|phrygian|lydian|mixolydian|locrian|blues))\b", q)
    if not m or not has(q, r"\bscale\b|\bnotes (?:in|of)\b|\bmode\b") or has(q, r"\bchords?\b|\brelative\b|\bsharps\b|\bflats\b|\bsolf"):
        return None
    k = m[3].lower().replace("natural ", "").replace("aeolian", "minor").replace("ionian", "major")
    k = "%s pentatonic" % ("minor" if "minor" in k else "major") if "pentatonic" in k else k
    root = note(m[1], m[2])
    n = build(root, SCALES[k])
    extra = []
    if any(len(x) > 2 for x in n):
        other = (FLAT if "#" in root else SHARP)[pc(root)]
        extra.append("Easier to read as **%s %s**: %s" % (other, k, " ".join(build(other, SCALES[k]))))
    gaps = [b - a for (a, _), (b, _) in zip(SCALES[k], SCALES[k][1:])] + [12 - SCALES[k][-1][0]]
    return say("**%s %s**" % (" ".join(n), root), "Steps between them: %s" % " ".join(map(str, gaps)) + " (1 is one key on the piano, 2 is two)", *([FEEL[k]] if k in FEEL else []), *extra)


def chord_notes(q):
    if not has(q, r"\bnotes?\b") or not has(q, r"\bchord\b|\b(?:in|of|make(?:s)? up)\b") or has(q, r"\bscale\b|\bguitar\b|\bukulele\b|\bfret\b|\bmidi\b|\bhz\b|\bclef\b|\bsharp note") or not (has(q, r"\bchord\b") or re.search(CHORD, q) and re.search(r"[A-G][#b]?(?:maj7|m7|m|7|dim|aug|sus|9|6|add9)", q)):
        return None
    c = named_chord(q)
    if not c:
        return None
    n = build(c[0], CHORDS[c[1]])
    return say("**%s**" % " ".join(n), "%s%s is a %s chord" % (c[0], c[1], WORDS[c[1]]), *(["With %s as the lowest note" % c[2][1:]] if c[2] else []), "Hear it on the Music page")


def which_chord(q):
    m = re.search(r"(?i:\b(?:what|which|name)\b.*\bchord\b).*?(?:is|has|with|from|of|:)?\s*((?:(?<![A-Za-z])[A-G][#b]?(?![A-Za-z0-9])[\s,\-]*(?:and\s+)?){3,6})\s*\??\s*$", q, 0) or re.search(r"(?i:\bchord\b)\s*(?:with|from|of|has|:)?\s*((?:(?<![A-Za-z])[A-G][#b]?(?![A-Za-z0-9])[\s,\-]*(?:and\s+)?){3,6})\s*\??\s*$", q)
    if not m or has(q, r"\bkey\b|\btranspose\b|\bcapo\b"):
        return None
    n = list(dict.fromkeys(re.findall(r"[A-G][#b]?", m[1])))
    if len(n) < 3:
        return None
    want, out = {pc(x) for x in n}, []
    for r in n:
        for k, p in CHORDS.items():
            if {(pc(r) + s) % 12 for s, _ in p} == want:
                out.append((r != n[0], len(k), r + k + ("" if r == n[0] else "/" + n[0]), k))
    if not out:
        return say("**That isn't a common chord**", "It may be part of a bigger one, or two chords at once")
    out.sort()
    return say("**%s** (%s)" % (out[0][2], WORDS[out[0][3]]), *(["Also: %s" % ", ".join(x[2] for x in out[1:3])] if out[1:] else []), *(["The part after the / is the lowest note"] if "/" in out[0][2] else []))


ROMAN = "I II III IV V VI VII".split()


def diatonic(root, mode="major", sevenths=False):
    n = build(root, SCALES[mode])
    out = []
    for i in range(7):
        got = [n[(i + j) % 7] for j in ((0, 2, 4, 6) if sevenths else (0, 2, 4))]
        s = [(pc(x) - pc(n[i])) % 12 for x in got]
        k = next(k for k, p in CHORDS.items() if sorted(a % 12 for a, _ in p) == sorted(s) and len(p) == len(s) and k not in ("6", "m6"))
        num = ROMAN[i].lower() if k.startswith(("m", "dim")) and not k.startswith("maj") else ROMAN[i]
        out.append((num + ("\u00b0" if k in ("dim", "m7b5") else ""), n[i] + k))
    return out


def key_chords(q):
    if not has(q, r"\bchords?\b.*\b(?:in|of)\b.*\bkey\b|\bchords (?:in|of)\s+(?-i:[A-G])|\bdiatonic\b") or re.search(r"\b[iIvV]{1,3}\b[ ,-]+\b[iIvV]{1,3}\b", q):
        return None
    k = key_of(re.sub(r"(?i)^.*?\b(?:key of|chords (?:in|of)|diatonic chords (?:in|of))\s+", "", q))
    if not k:
        return None
    d = diatonic(*k, sevenths=has(q, r"\b7ths?\b|\bseventh"))
    return say("| %s |\n|%s\n| %s |" % (" | ".join(a for a, _ in d), "---|" * 7, " | ".join("**%s**" % b for _, b in d)), "Any of them sound good together in %s %s" % k, "Try %s" % " ".join(d[i][1] for i in (0, 4, 5, 3)))


def progression(q):
    m = re.search(r"((?:\b(?:b?VII|b?VI|IV|V|III|II|I|vii|vi|iv|v|iii|ii|i)(?:7|\u00b0)?\b[\s,\-\u2013]*){3,8})", q)
    k = re.search(r"\b(?:in|key of)\s+(?:the key of\s+)?" + NOTE + r"\s*(major|minor|m)?\b", q)
    if not m or not k:
        return None
    root, mode = note(k[1], k[2]), "minor" if (k[3] or "").startswith("m") and k[3] != "major" else "major"
    n = build(root, SCALES[mode])
    out = []
    for x in re.findall(r"b?[IViv]+7?", m[1]):
        flat, core = x.startswith("b"), x.lstrip("b").rstrip("7")
        i = ROMAN.index(core.upper())
        r = spell(n[i][0], (pc(n[i]) - 1) % 12) if flat else n[i]
        kind = "m" if core.islower() else ""
        if core == "vii" and mode == "major":
            kind = "dim"
        out.append(r + kind + ("7" if x.endswith("7") else ""))
    return say("**%s**" % " \u2013 ".join(out), "In %s %s: capital numbers are major, and small ones minor" % (root, mode))


MOODS = {"happy": ("major", [(0, 3, 4, 3), (0, 4, 5, 3), (0, 3, 0, 4), (0, 5, 3, 4)]), "sad": ("minor", [(0, 5, 2, 6), (0, 3, 5, 4), (0, 6, 5, 6), (0, 3, 0, 4)]), "calm": ("major", [(0, 2, 3, 0), (3, 0, 4, 5), (0, 3, 1, 3)]), "epic": ("minor", [(0, 5, 2, 6), (0, 6, 5, 4), (0, 2, 6, 3)])}


def idea(q):
    if not has(q, r"\bchord progressions?\b") or not has(q, r"\b(?:give|make|suggest|random|write|idea|need|want|create)\b"):
        return None
    from puzzles import rng
    mood = "sad" if has(q, r"\b(?:sad|dark|minor|emotional)\b") else "epic" if has(q, r"\b(?:epic|dramatic|battle|heroic)\b") else "calm" if has(q, r"\b(?:calm|chill|relax\w*|lofi|lo-fi|soft)\b") else "happy"
    mode, ways = MOODS[mood]
    k = re.search(r"\b(?:in|key of)\s+(?:the key of\s+)?" + NOTE + r"(?:\s*(major|minor|m))?(?![A-Za-z])", q)
    root = note(k[1], k[2]) if k else rng.choice("C G D A E F".split() if mode == "major" else "A E D B".split())
    mode = "minor" if k and (k[3] or "").startswith("mi") else mode
    d, w = diatonic(root, mode), rng.choice(ways)
    return say("**%s**" % " \u2013 ".join(d[i][1] for i in w), "%s in %s %s, 4 beats each" % (" ".join(d[i][0] for i in w), root, mode), "Try it at %s beats a minute. Hear it on the Music page" % {"happy": "100 to 125", "sad": "65 to 85", "calm": "70 to 90", "epic": "80 to 140"}[mood], "Ask again for another one")


def shift_chord(c, k, flats):
    name = lambda n: (FLAT if flats else SHARP)[(pc(n) + k) % 12]
    return name(c[0]) + c[1] + ("/" + name(c[2][1:]) if c[2] else "")


def flat_side(p):
    return p in (5, 10, 3, 8, 1)


def transpose(q):
    if not has(q, r"\btranspose\b"):
        return None
    t = re.sub(r"(?i)\btranspose\b|\bfrom\b.*$", " ", q)
    m = re.search(r"\b(up|down|by)?\s*([+-]?\d{1,2}|a|one|two|three|four|five)\s*(semitones?|half[- ]steps?|steps?|whole[- ]steps?|tones?|frets?)?\s*(up|down|higher|lower)?\s*[.?]?\s*$", t, I)
    to = re.search(r"\bfrom\s+(?:the key of\s+)?" + NOTE + r"m?\s+to\s+(?:the key of\s+)?" + NOTE, q)
    c = chords_in(re.split(r"\b(?:up|down|by|from|to the key|into)\b", re.sub(r"(?i)^.*?\btranspose\b\s*:?", "", q))[0])
    if not c:
        return None
    if to:
        k = (pc(note(to[3], to[4])) - pc(note(to[1], to[2]))) % 12
    elif m and (m[1] or m[3] or m[4]):
        k = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5}.get(m[2].lower()) or int(m[2])
        k *= 2 if re.match(r"whole|tone", m[3] or "", I) else 1
        k *= -1 if "down" in (m[1] or "", m[4] or "") or m[4] == "lower" else 1
    else:
        return None
    new = (pc(c[0][0]) + k) % 12
    flats = flat_side(new if c[0][1][:1] != "m" or c[0][1].startswith("maj") else (new + 3) % 12)
    return say("**%s**" % " ".join(shift_chord(x, k, flats) for x in c), "%s, %d semitone%s %s" % (" ".join(a + b + s for a, b, s in c), min(abs(k), 12), "" if abs(k) == 1 else "s", "up" if k > 0 else "down"), *(["On a guitar, a capo on fret %d does the same, and you keep playing the old chords" % (k % 12)] if 0 < k % 12 < 8 else []))


def capo(q):
    if not has(q, r"\bcapo\b"):
        return None
    m = re.search(r"\bcapo\s+(?:on\s+)?(?:fret\s+|the\s+)?(\d{1,2})", q, I)
    if m and 0 < int(m[1]) < 13:
        c = chords_in(re.sub(r"(?i)\bcapo\b", " ", q))
        if c:
            k = int(m[1])
            return say("It sounds like **%s**" % " ".join(shift_chord(x, k, flat_side((pc(c[0][0]) + k) % 12)) for x in c), "The capo on fret %d makes everything %d semitone%s higher" % (k, k, "" if k == 1 else "s"))
    m = re.search(r"\b(?:to|in|for|sound (?:like|in))\s+(?:the key of\s+)?" + NOTE + r"(?:\s*(?:major|minor|m))?\s*[?.]?\s*$", q)
    c = chords_in(re.sub(r"(?i)\bcapo\b", " ", q[:m.start()])) if m else []
    if c:
        k = (pc(note(m[1], m[2])) - pc(c[0][0])) % 12
        return say("**Capo on fret %d**" % k if k else "**No capo**", "Keep playing %s, and it sounds in %s" % (" ".join(a + b for a, b, _ in c), note(m[1], m[2])), *(["That's high up. Try other shapes"] if k > 7 else []))
    if m:
        want = pc(note(m[1], m[2]))
        rows = sorted(((want - pc(s)) % 12, s) for s in "CAGED")
        return say("\n".join("- **Fret %d**, and play as if it's in **%s**" % x if x[0] else "- **No capo**, in %s" % x[1] for x in rows if x[0] < 8), "The lower ones are easier to reach")
    return None


def find_key(q):
    if not has(q, r"\b(?:what|which)\s+key\b|\bkey (?:is|are|of) (?:these|this)\b|\bfind the key\b") or has(q, r"\bpiano\b|\bkeyboard\b"):
        return None
    c = chords_in(re.sub(r"(?i)\b(?:what|which) key\b", " ", q))
    if len(c) < 2:
        return None
    best = []
    for root in set(FLAT) | {"F#", "C#"}:
        for mode in ("major", "minor"):
            d = [(pc(re.match(r"[A-G][#b]*", b)[0]), b[len(re.match(r"[A-G][#b]*", b)[0]):]) for _, b in diatonic(root, mode)]
            simple = lambda k: "m" if k.startswith("m") and not k.startswith("maj") else "dim" if k.startswith("dim") else ""
            fit = sum((pc(a), simple(k)) in d or mode == "minor" and pc(a) == (pc(root) + 7) % 12 and simple(k) == "" for a, k, _ in c)
            home = 0.6 * (pc(c[0][0]) == pc(root) and (simple(c[0][1]) == "m") == (mode == "minor")) + 0.3 * (pc(c[-1][0]) == pc(root) and (simple(c[-1][1]) == "m") == (mode == "minor"))
            best.append((fit + home, -abs(signature(root, mode)), root, mode, fit))
    best.sort(reverse=True)
    a = best[0]
    return say("Most likely **%s %s**" % (a[2], a[3]), "%d of %d chords are in it" % (a[4], len(c)), "Also possible: %s %s" % (best[1][2], best[1][3]), "The chord that feels like home, often the last one, decides")


FIFTHS = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7}


def signature(root, mode="major"):
    """Sharps (+) or flats (-) of a key."""
    if mode == "minor":
        root = build(root, SCALES["minor"])[2]
    return FIFTHS.get(root, 9)


def signature_q(q):
    if has(q, r"\bcircle of fifths\b"):
        return say("**C \u2192 G \u2192 D \u2192 A \u2192 E \u2192 B \u2192 F# \u2192 Db \u2192 Ab \u2192 Eb \u2192 Bb \u2192 F \u2192 C**", "Each step to the right adds one sharp, or takes away a flat", "Keys next to each other share 6 of 7 notes, so they mix well")
    if not has(q, r"\bhow many (?:sharps|flats)\b|\bkey signature\b|\b(?:which|what) (?:sharps|flats)\b"):
        return None
    m = re.search(r"\b(\d)\s+(sharps?|flats?)\b", q, I)
    if m and 0 < int(m[1]) < 8 and not has(q, r"\bhow many\b"):
        n = int(m[1]) * (1 if m[2][0].lower() == "s" else -1)
        r = next(k for k, v in FIFTHS.items() if v == n)
        return say("**%s major or %s minor**" % (r, build(r, SCALES["major"])[5]))
    k = key_of(re.sub(r"(?i)^.*?\b(?:in|of|does|has|have|for|key)\s+(?=[A-G](?:[#b]|\s|$))", "", q))
    if not k:
        return None
    n = signature(*k)
    if n == 9:
        return None
    names = ("F# C# G# D# A# E# B#" if n > 0 else "Bb Eb Ab Db Gb Cb Fb").split()[:abs(n)]
    return say("**%s**%s" % ("None" if not n else "%d %s%s" % (abs(n), "sharp" if n > 0 else "flat", "" if abs(n) == 1 else "s"), ": " + " ".join(names) if n else ""), "For %s %s" % k)


def relative(q):
    m = re.search(r"\b(relative|parallel)\s+(minor|major)\b", q, I)
    k = m and key_of(re.sub(r"(?i)^.*?\b(?:of|for|to)\s+", "", q))
    if not k:
        return None
    if m[1].lower() == "parallel":
        return say("**%s %s**" % (k[0], m[2].lower()), "The same first note, but other notes in the scale")
    r = build(k[0], SCALES["major"])[5] if m[2].lower() == "minor" else build(k[0], SCALES["minor"])[2]
    return say("**%s %s**" % (r, m[2].lower()), "It has the same notes, but another home note")


# ---------------------------------------------------------------- rhythm and time
def bpm(q):
    m = re.search(N + r"\s*(?:bpm|beats (?:a|per) minute)\b", q, I) or re.search(r"\b(?:bpm|tempo)\s*(?:of|is|=)?\s*" + N, q, I)
    return f(m[1]) if m and 10 <= f(m[1]) <= 999 else None


LENGTHS = (("whole", 4), ("half", 2), ("quarter", 1), ("eighth", 0.5), ("sixteenth", 0.25), ("thirty-second", 0.125))


def beat_ms(q):
    b = bpm(q)
    if not b or not has(q, r"\bms\b|\bmilliseconds?\b|\bdelay\b|\bnote length|\bhow long is\b.*\b(?:beat|note)\b") and not has(q, r"\b(?:dotted|triplet|whole|half|quarter|eighth|sixteenth)\b") or has(q, r"\bbars?\b|\bmeasures?\b"):
        return None
    w = next(((n, x) for n, x in LENGTHS if has(q, r"\b%s\b" % n)), None)
    dot, tri = has(q, r"\bdotted\b"), has(q, r"\btriplets?\b")
    ms = 60000 / b
    if w:
        x = ms * w[1] * (1.5 if dot else 2 / 3 if tri else 1)
        return say("**%s ms**" % g(x, 4), "A %s%s%s note at %s BPM, if a quarter is one beat" % ("dotted " if dot else "", w[0], " triplet" if tri else "", g(b)))
    return say("| Note | ms | Dotted | Triplet |\n|---|---|---|---|\n%s" % "\n".join("| 1/%d | **%s** | %s | %s |" % (4 / x, g(ms * x, 4), g(ms * x * 1.5, 4), g(ms * x * 2 / 3, 4)) for n, x in LENGTHS[1:5]), "60,000 \u00f7 %s = %s ms for each beat" % (g(b), g(ms, 4)), "For an echo, dotted 1/8 is a classic")


def bars(q):
    b = bpm(q)
    m = re.search(r"\b(\d{1,4})\s*(?:bars?|measures?)\b", q, I)
    s = re.search(r"\b(2|3|4|5|6|7|9|12)/(4|8)\b", q)
    per = int(s[1]) * (4 / int(s[2])) if s else 4
    if b and m:
        x = int(m[1]) * per * 60 / b
        return say("**%s**" % ("%d:%02d" % (x // 60, round(x % 60)) if x >= 60 else "%s seconds" % g(x)), "%s bars \u00d7 %s beats \u00d7 60 \u00f7 %s" % (m[1], g(per), g(b)))
    t = re.search(r"\b(\d{1,2}):(\d{2})\b", q) or re.search(N + r"\s*(minutes?|min|seconds?|s)\b", q, I)
    if b and t and has(q, r"\bhow many (?:bars|measures|beats)\b"):
        x = int(t[1]) * 60 + int(t[2]) if ":" in t[0] else f(t[1]) * (60 if t[2][0].lower() == "m" else 1)
        n = x * b / 60
        return say("**%s bars**, or %s beats" % (g(n / per, 4), g(n, 4)), "%s seconds \u00d7 %s \u00f7 60" % (g(x, 4), g(b)))
    return None


TEMPO = (("larghissimo", 0, 24, "very, very slow"), ("grave", 25, 45, "very slow and serious"), ("largo", 40, 60, "slow and broad"), ("lento", 45, 60, "slow"), ("larghetto", 60, 66, "a bit slow"), ("adagio", 66, 76, "slow and calm"), ("andante", 76, 108, "at walking speed"), ("moderato", 108, 120, "medium"), ("allegretto", 112, 120, "a bit fast"), ("allegro", 120, 156, "fast and happy"), ("vivace", 156, 176, "lively and fast"), ("presto", 168, 200, "very fast"), ("prestissimo", 200, 300, "as fast as you can"))


def tempo(q):
    t = next((x for x in TEMPO if has(q, r"\b%s\b" % x[0])), None)
    if t and (has(q, r"\bmean|\bhow fast\b|\bbpm\b|\btempo\b|\bin music\b") or has(q, r"\bwhat(?:'s| is)\s+%s\s*\??$" % t[0])) and not has(q, r"\b(?:the|in)\s+(?:magician|grave)\b|\bpizza\b"):
        return say("**%s**, about %d to %d BPM" % (t[3][0].upper() + t[3][1:], max(t[1], 20), t[2]), "It's Italian. Every conductor picks the exact speed")
    b = bpm(q)
    if b and has(q, r"\bwhat (?:tempo|word|speed)\b|\bitalian\b|\bis .* (?:fast|slow)\b") and not has(q, r"\bms\b"):
        x = [x for x in TEMPO if x[1] <= b <= x[2]]
        return say("**%s**: %s" % (x[0][0].capitalize(), x[0][3]), "Walking is about 100, and dance music 120 to 130") if x else None


def meter(q):
    m = re.search(r"(?<![\d/])(2|3|4|5|6|7|9|12)/(2|4|8)(?![\d/])", q)
    if not m or not has(q, r"\btime(?: signature)?\b|\bmusic\b|\bmeter\b|\bcount\b|\bmean\b") or has(q, r"\binch|\bmm\b|\bfraction|\bequal|\bdivid|\bdate\b|\bscrew\b") or bpm(q):
        return None
    a, b = int(m[1]), int(m[2])
    if a == 12 and b != 8 or a in (9,) and b != 8:
        return None
    how = {(4, 4): "Count **1** 2 3 4. Most songs use it", (3, 4): "Count **1** 2 3, like a waltz", (2, 4): "Count **1** 2, like a march", (6, 8): "Count **1** 2 3 **4** 5 6: it feels like 2 big beats, each cut in 3", (9, 8): "3 big beats, each cut in 3", (12, 8): "4 big beats, each cut in 3, like slow blues", (5, 4): "Count **1** 2 3 **4** 5, like *Mission: Impossible*", (7, 8): "Count **1** 2 **3** 4 **5** 6 7", (2, 2): "Count **1** 2 in half notes. Also called cut time"}.get((a, b), "Count to %d" % a)
    return say("**%d %s notes in each bar**" % (a, {2: "half", 4: "quarter", 8: "eighth"}[b]), how)


SIGNS = {"piano": "**Quiet** (p)", "pianissimo": "**Very quiet** (pp)", "forte": "**Loud** (f)", "fortissimo": "**Very loud** (ff)", "mezzo forte": "**Medium loud** (mf)", "mezzo piano": "**Medium quiet** (mp)", "crescendo": "**Get louder bit by bit.** The sign is a long <", "decrescendo": "**Get quieter bit by bit.** The sign is a long >", "diminuendo": "**Get quieter bit by bit**", "staccato": "**Short and separate.** A dot above or below the note", "legato": "**Smooth**, with no gaps. Often a curved line over the notes", "fermata": "**Hold it longer**, as long as you like. A dot under an arc", "sforzando": "**Suddenly loud**, on one note (sfz)", "ritardando": "**Slow down bit by bit** (rit.)", "accelerando": "**Speed up bit by bit** (accel.)", "a tempo": "**Back to the old speed**", "da capo": "**Go back to the start** (D.C.)", "dal segno": "**Go back to the sign** (D.S.)", "coda": "**The ending part.** Jump there when it says *To Coda*", "glissando": "**Slide** over all the notes between", "arpeggio": "**The notes of a chord one after another**, not together", "pizzicato": "**Pluck the strings** with a finger", "tremolo": "**The same note very fast**, again and again", "vibrato": "**The note shakes a little** up and down", "syncopation": "**The strong notes land between the beats**", "tie": "**Two notes become one long one**", "slur": "**Play them smoothly, in one breath or bow**", "natural sign": "**Takes away a sharp or flat**", "accidental": "**A sharp, flat or natural** that isn't in the key. It lasts until the end of the bar"}


def sign(q):
    k = next((k for k in sorted(SIGNS, key=len, reverse=True) if has(q, r"\b%s\b" % k)), None)
    if not k or not has(q, r"\bwhat (?:does|is|do)\b|\bmean|\bdefine\b") or k in ("piano", "tie", "slur", "coda") and not has(q, r"\bmusic\b|\bsheet\b|\bnotes?\b|\bdynamics?\b") or len(q) > 90:
        return None
    return say(SIGNS[k], "*%s* in music" % k.capitalize())


CLEFS = {"treble": ("E G B D F", "Every Good Boy Does Fine", "F A C E", "FACE"), "bass": ("G B D F A", "Good Boys Do Fine Always", "A C E G", "All Cows Eat Grass"), "alto": ("F A C E G", "Fat Alley Cats Eat Garbage", "G B D F", "Good Boys Do Fine"), "tenor": ("D F A C E", "Dodge, Ford And Chevrolet Engines", "E G B D", "Every Good Boy Does")}


def clef(q):
    k = next((k for k in CLEFS if has(q, r"\b%s\s+clef\b" % k)), None)
    if not k or not has(q, r"\blines?\b|\bspaces?\b|\bnotes?\b"):
        return None
    a, b, c, d = CLEFS[k]
    return say("Lines: **%s**\n\nSpaces: **%s**" % (a, c), "From the bottom up", "Lines: *%s*. Spaces: *%s*" % (b, d), "Practice them on the Music page")


SOL = "do re mi fa sol la ti".split()


def solfege(q):
    if not has(q, r"\bsolf[e\u00e8]ge\b|\bdo[ ,]*re[ ,]*mi\b") or has(q, r"\bsong\b|\blyrics\b"):
        return None
    k = re.search(r"\b(?:in|of|for)\s+(?:the key of\s+)?" + NOTE + r"\s*(?:major)?\s*[?.]?\s*$", q)
    root = note(k[1], k[2]) if k else "C"
    n = build(root, SCALES["major"])
    return say("| %s |\n|%s\n| %s |" % (" | ".join(SOL), "---|" * 7, " | ".join("**%s**" % x for x in n)), "In %s major. Then *do* again, one octave higher" % root)


# ---------------------------------------------------------------- strings
GUITAR = dict(x.split(":") for x in "C:x32010 D:xx0232 E:022100 F:133211 G:320003 A:x02220 B:x24442 Bb:x13331 Am:x02210 Em:022000 Dm:xx0231 Bm:x24432 F#m:244222 C#m:x46654 Gm:355333 Cm:x35543 Fm:133111 G7:320001 C7:x32310 D7:xx0212 E7:020100 A7:x02020 B7:x21202 F7:131211 Cmaj7:x32000 Fmaj7:xx3210 Gmaj7:320002 Dmaj7:xx0222 Amaj7:x02120 Am7:x02010 Em7:022030 Dm7:xx0211 Dsus4:xx0233 Asus4:x02230 Esus4:022200 Dsus2:xx0230 Asus2:x02200 Cadd9:x32033 Gsus4:330013".split())
UKE = dict(x.split(":") for x in "C:0003 D:2220 E:4442 F:2010 G:0232 A:2100 B:4322 Bb:3211 Eb:0331 Ab:5343 F#:3121 C#:1114 Am:2000 Bm:4222 Cm:0333 Dm:2210 Em:0432 Fm:1013 Gm:0231 F#m:2120 C#m:1104 C7:0001 D7:2223 E7:1202 F7:2310 G7:0212 A7:0100 B7:2322 Cmaj7:0002 Gmaj7:0222 Fmaj7:2413 Am7:0000 Dm7:2213 Em7:0202".split())
STRINGS = {"guitar": [40, 45, 50, 55, 59, 64], "ukulele": [67, 60, 64, 69], "bass": [28, 33, 38, 43], "violin": [55, 62, 69, 76], "banjo": [67, 50, 55, 59, 62], "mandolin": [55, 62, 69, 76], "cello": [36, 43, 50, 57], "viola": [48, 55, 62, 69]}
BARRE = {"": ("022100", "x02220"), "m": ("022000", "x02210"), "7": ("020100", "x02020"), "m7": ("020000", "x02010"), "maj7": ("021100", "x02120"), "sus4": ("022200", "x02230")}


def shape_of(root, kind, box):
    """The frets for a chord: a known one, or a barre chord moved up."""
    for r in (root, (FLAT if "#" in root else SHARP)[pc(root)]):
        if r + kind in box:
            return box[r + kind], None
    if box is not GUITAR or kind not in BARRE:
        return None, None
    a, b = (pc(root) - 4) % 12, (pc(root) - 9) % 12
    s, k = (BARRE[kind][0], a) if a <= b else (BARRE[kind][1], b)
    return "".join(x if x == "x" else "%x" % (int(x) + k) for x in s), k


def fingers(q):
    ins = "ukulele" if has(q, r"\bukulele\b|\buke\b") else "guitar" if has(q, r"\bguitar\b") else None
    if not ins or not has(q, r"\bchord\b|\bplay\b|\bfinger") or has(q, r"\bcapo\b|\btranspose\b|\btun(?:e|ing)\b|\bfret\b(?!s)"):
        return None
    c = named_chord(q)
    if not c:
        return None
    s, k = shape_of(c[0], c[1], GUITAR if ins == "guitar" else UKE)
    if not s:
        return None
    fr = [None if x == "x" else int(x, 16) for x in s]
    names = "E A D G B e".split() if ins == "guitar" else "G C E A".split()
    low = min([x for x in fr if x] or [1])
    start = 1 if max(x or 0 for x in fr) <= 4 else low
    top = " ".join("x" if x is None else "o" if x == 0 else " " for x in fr)
    rows = ["  " + " ".join(names), "  " + top] + ["%s %s" % (str(n).rjust(1), " ".join("\u25cf" if x == n else "|" for x in fr)) for n in range(start, start + 4)]
    return say("**%s%s: %s**\n\n```text\n%s\n```" % (c[0], c[1], s if max(x or 0 for x in fr) < 10 else " ".join("x" if x is None else str(x) for x in fr), "\n".join(rows)), "The number on the left is the fret. o is an open string%s" % (", and x means don't play it" if "x" in s else ""), *(["Lay your first finger flat over fret %d" % k] if k else []))


def fret(q):
    ins = next((k for k in STRINGS if has(q, r"\b%s\b" % k)), "guitar")
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+fret\b", q, I) or re.search(r"\bfret\s+(\d{1,2})\b", q, I)
    s = re.search(r"\b(?:the\s+)?(?:(high|low)\s+)?([A-Ge])\s+string\b", q) or re.search(r"()\b(\d)(?:st|nd|rd|th)\s+string\b", q, I)
    if not m or not s or int(m[1]) > 24:
        return None
    t = STRINGS[ins]
    if s[2].isdigit():
        i = len(t) - int(s[2])
        if not 0 <= i < len(t):
            return None
        base = t[i]
    else:
        c = [x for x in t if x % 12 == pc(s[2].upper())]
        if not c:
            return None
        base = max(c) if (s[1] or "").lower() == "high" or s[2] == "e" else min(c)
    n = base + int(m[1])
    return say("**%s**%s" % (midi_name(n), " (or %s)" % midi_name(n, True) if "#" in midi_name(n) else ""), "%s Hz" % g(440 * 2 ** ((n - 69) / 12), 4), "Each fret is one semitone, and fret 12 is the same note one octave higher")


def tuning(q):
    ins = next((k for k in STRINGS if has(q, r"\b%s\b" % k)), None)
    if not ins or not has(q, r"\btun(?:e|ing|ed)\b|\bopen strings\b|\bstring (?:names|notes)\b|\bwhat notes\b.*\bstrings\b") or has(q, r"\bchord\b|\bfret\b"):
        return None
    if ins == "guitar" and has(q, r"\bdrop\s*D\b"):
        t, name = [38] + STRINGS["guitar"][1:], "drop D"
    elif ins == "guitar" and has(q, r"\b(?:half[- ]step|eb|e flat)\b"):
        t, name = [x - 1 for x in STRINGS["guitar"]], "half a step down"
    else:
        t, name = STRINGS[ins], "normal"
    fl = name.startswith("half")
    return say("**%s**" % " ".join(midi_name(x, fl) for x in t), ", ".join("%s %s Hz" % (midi_name(x, fl), g(440 * 2 ** ((x - 69) / 12), 5)) for x in t), "From the string nearest your face, in %s tuning" % name, "The Music page has a tuner that listens to your microphone")


def fret_places(q):
    m = re.search(N + r"\s*(mm|cm|inch(?:es)?|in\b|\")", q, I)
    if not m or not has(q, r"\bfret (?:positions?|spacing|places|distances?)\b|\bscale length\b") or not has(q, r"\bfret"):
        return None
    L, u = f(m[1]), "mm" if m[2].lower() == "mm" else "cm" if m[2].lower() == "cm" else "in"
    n = re.search(r"\b(\d{2})\s+frets\b", q, I)
    n = min(int(n[1]), 24) if n else 12
    r = {"mm": 2, "cm": 3, "in": 3}[u]
    at = [L * (1 - 2 ** (-i / 12)) for i in range(1, n + 1)]
    return say("| Fret | From the nut | From the one before |\n|---|---|---|\n%s" % "\n".join("| %d | **%.*f** | %.*f |" % (i + 1, r, x, r, x - (at[i - 1] if i else 0)) for i, x in enumerate(at)), "In %s: L \u00d7 (1 \u2212 2^(\u2212n \u00f7 12))" % u, "Always measure from the nut, so small mistakes don't add up", "Move the bridge 1 to 3 mm back, because pressing a string makes it a bit higher")


# ---------------------------------------------------------------- sound and electronics
def arduino_tune(q):
    m = re.findall(r"(?<![A-Za-z])([A-G])(#|b)?(\d)(?::(\d(?:\.\d+)?|1/\d+))?(?![A-Za-z0-9])", q)
    if len(m) < 2 or not has(q, r"\barduino\b|\btone\(\)|\bbuzzer\b|\besp32\b"):
        return None
    b = bpm(q) or 120
    pin = re.search(r"\bpin\s+(\d{1,2})\b", q, I)
    p = int(pin[1]) if pin else 8
    beat = lambda t: 1.0 if not t else 4 / int(t[2:]) if "/" in t else float(t)
    rows = [(note(a, s) + o, round(freq(note(a, s), int(o))), round(60000 / b * beat(t))) for a, s, o, t in m]
    return say("```cpp\n// %s, at %d BPM. Buzzer on pin %d and GND\nconst int BUZZER = %d;\nconst int notes[] = { %s };\nconst int times[] = { %s };\n\nvoid setup() {\n  for (int i = 0; i < %d; i++) {\n    tone(BUZZER, notes[i], times[i] * 9 / 10);  // a small gap, so equal notes don't melt together\n    delay(times[i]);\n  }\n  noTone(BUZZER);\n}\n\nvoid loop() {}\n```" % (" ".join(x[0] for x in rows), b, p, p, ", ".join(str(x[1]) for x in rows), ", ".join(str(x[2]) for x in rows), len(rows)), "Use a passive buzzer. An active one only makes one beep", "Write C4:2 for a note that lasts 2 beats", "The Music page can turn a melody you draw into this code")


def file_size(q):
    if not has(q, r"\b(?:wav|mp3|flac|audio|recording|song|podcast)\b") or not has(q, r"\bsize\b|\bhow (?:big|large|many (?:mb|megabytes))\b|\bMB\b") or has(q, r"\bvideo\b"):
        return None
    t = re.search(r"\b(\d{1,2}):(\d{2})\b", q) or re.search(N + r"[- ]*(hours?|minutes?|mins?|min|seconds?|secs?)\b", q, I)
    if not t:
        return None
    s = int(t[1]) * 60 + int(t[2]) if ":" in t[0] else f(t[1]) * {"h": 3600, "m": 60, "s": 1}[t[2][0].lower()]
    k = re.search(N + r"\s*kbps\b", q, I)
    if has(q, r"\bmp3\b") or k:
        r = f(k[1]) if k else 192
        return say("About **%s MB**" % g(s * r / 8000), "%s s \u00d7 %s kbps \u00f7 8" % (g(s, 4), g(r)), *([] if k else ["I used 192 kbps. 320 is the best MP3, and 128 is okay for talking"]))
    hz = re.search(N + r"\s*khz\b", q, I)
    bit = re.search(r"\b(16|24|32)[- ]?bit\b", q, I)
    ch = 1 if has(q, r"\bmono\b") else 2
    hz, bit = f(hz[1]) * 1000 if hz else 44100, int(bit[1]) if bit else 16
    x = s * hz * bit / 8 * ch / 1e6
    return say("**%s MB**" % g(x * (0.6 if has(q, r"\bflac\b") else 1)), "%s s \u00d7 %s Hz \u00d7 %d bits \u00d7 %d channel%s \u00f7 8" % (g(s, 4), "{:,.0f}".format(hz), bit, ch, "" if ch == 1 else "s") + (", and FLAC saves about 40%" if has(q, r"\bflac\b") else ""), "As a 192 kbps MP3 it's %s MB" % g(s * 192 / 8000))


def sampling(q):
    if not has(q, r"\bsample rate\b|\bsampling rate\b|\bnyquist\b"):
        return None
    m = re.search(N + r"\s*(k?)hz\b", q, I)
    if not m:
        return None
    x = f(m[1]) * (1000 if m[2] else 1)
    if has(q, r"\bhighest\b|\bmax\w*\b|\bup to\b|\bcan (?:it )?record\b") or has(q, r"\bnyquist (?:frequency|limit) (?:of|for|at)\b"):
        return say("Up to **%s Hz**" % "{:,.0f}".format(x / 2), "Half of the sample rate", "People hear up to about 20,000 Hz, and less when they get older")
    return say("At least **%s Hz**" % "{:,.0f}".format(2 * x), "Twice the highest sound, so each wave gets two points", "Take a bit more, for the filter: 20 kHz sound is recorded at 44,100 or 48,000 Hz", "Too slow, and high sounds come back as wrong low ones (aliasing)")


def gain(q):
    m = re.search(r"([-\u2212+]?\d+(?:\.\d+)?)\s*dB\b", q)
    if m and has(q, r"\bvoltage\b|\bamplitude\b|\bgain\b|\bpower ratio\b|\btimes\b|\bratio\b") and not has(q, r"\blouder\b|\btogether\b|\bantenna\b|\bpath\b"):
        x = float(m[1].replace("\u2212", "-"))
        return say("**%s times** the voltage, or **%s times** the power" % (g(10 ** (x / 20)), g(10 ** (x / 10))), "10^(dB \u00f7 20) for voltage, and 10^(dB \u00f7 10) for power", "6 dB is double the voltage, and 3 dB is double the power")
    m = re.search(N + r"\s*(?:x|times)\s+(?:the\s+)?(voltage|amplitude|power)\b.*\bdB\b", q, I)
    if m and f(m[1]) > 0:
        return say("**%s dB**" % g((10 if m[2].lower() == "power" else 20) * math.log10(f(m[1]))) if f(m[1]) != 1 else "**0 dB**", "%d \u00d7 log10(%s)" % (10 if m[2].lower() == "power" else 20, m[1]))


def overtones(q):
    m = re.search(N + r"\s*hz\b", q, I)
    n = re.search(r"(?<![A-Za-z])([A-G])(#|b)?(\d)\b", q)
    if not has(q, r"\bharmonics?\b|\bovertones?\b") or not (m or n) or has(q, r"\bminor\b"):
        return None
    x = f(m[1]) if m else freq(note(n[1], n[2]), int(n[3]))
    near = lambda v: midi_name(round(69 + 12 * math.log2(v / 440)))
    return say("**%s Hz**" % ", ".join(g(x * i, 5) for i in range(1, 9)), "Near these notes: %s" % " ".join(near(x * i) for i in range(1, 9)) if 16 < x < 2000 else "Each one is another time the first", "How loud each one is makes a flute sound different from a violin")


def pipe(q):
    if not has(q, r"\b(?:pipe|flute|tube|chime|panpipes?|pan flute|whistle|straw)\b") or not has(q, r"\bhow long\b|\blength\b"):
        return None
    m, n = re.search(N + r"\s*hz\b", q, I), re.search(r"(?<![A-Za-z])([A-G])(#|b)?(\d)\b", q)
    if not (m or n):
        return None
    x = f(m[1]) if m else freq(note(n[1], n[2]), int(n[3]))
    closed = has(q, r"\bclosed\b|\bpan ?(?:pipes?|flute)|\bstopped\b|\bpanpipes?\b")
    if has(q, r"\bchime\b"):
        return None
    L = 343 / x / (4 if closed else 2)
    return say("About **%s cm**" % g(L * 100), "343 m/s \u00f7 (%d \u00d7 %s Hz)" % (4 if closed else 2, g(x, 4)), "For a pipe that's %s" % ("closed at one end, like a panpipe" if closed else "open at both ends. Closed at one end it's half as long: %s cm" % g(L * 50)), "Cut it a bit longer, then shorten it until it's in tune. Wide pipes come out lower")


def speed_pitch(q):
    m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*%", q)
    if m and has(q, r"\bsemitones?\b|\bpitch\b|\bhigher\b|\bkey\b") and has(q, r"\b(?:speed|slow|fast\w*|tempo|play)\b"):
        x = abs(float(m[1])) * (-1 if has(q, r"\bslow") or m[1].startswith("-") else 1)
        if x <= -100:
            return None
        s = 12 * math.log2(1 + x / 100)
        return say("**%s semitones %s**" % (g(abs(s)), "up" if s > 0 else "down"), "12 \u00d7 log2(%s)" % g(1 + x / 100, 4), "That's with a record or tape. Apps can change the speed and keep the pitch")
    a = re.search(N + r"\s*(?:bpm)?\s*to\s*" + N + r"\s*bpm\b", q, I)
    if a and f(a[1]) and has(q, r"\bpercent\b|%|\bhow much\b|\bspeed up\b|\bsemitones?\b|\bchange\b"):
        r = f(a[2]) / f(a[1])
        return say("**%s%%** %s" % (g(abs(r - 1) * 100), "faster" if r > 1 else "slower"), "%s \u00f7 %s = %s" % (g(f(a[2])), g(f(a[1])), g(r, 4)), "Without keeping the pitch, it moves by %s semitones" % g(abs(12 * math.log2(r))) if r != 1 else "Nothing changes")


RANGE = {"guitar": (40, 88), "bass guitar": (28, 67), "ukulele": (60, 81), "violin": (55, 103), "viola": (48, 91), "cello": (36, 76), "double bass": (28, 67), "piano": (21, 108), "flute": (60, 96), "clarinet": (50, 94), "trumpet": (54, 86), "trombone": (40, 72), "alto saxophone": (49, 80), "tenor saxophone": (44, 76), "tuba": (28, 58), "recorder": (72, 98), "soprano": (60, 84), "alto": (53, 77), "tenor": (48, 72), "baritone": (45, 69), "harp": (24, 103)}


def reach(q):
    k = next((k for k in sorted(RANGE, key=len, reverse=True) if has(q, r"\b%ss?\b" % k)), None)
    if not k or not has(q, r"\brange\b|\b(?:highest|lowest)\s+(?:note|key)\b") or has(q, r"\bprice\b|\bkitchen\b"):
        return None
    a, b = RANGE[k]
    hz = lambda n: g(440 * 2 ** ((n - 69) / 12), 4)
    return say("**%s to %s**" % (midi_name(a), midi_name(b)), "%s to %s Hz" % (hz(a), hz(b)), "Those are the real sounds. Good players and singers get a bit farther")


TOOLS = [arduino_tune, transpose, capo, find_key, progression, idea, key_chords, which_chord, fingers, fret_places, fret, tuning, relative, signature_q, solfege, scale, chord_notes, interval, steps_up, midi, piano_key, pipe, overtones, note_freq, freq_note, bars, beat_ms, tempo, meter, sign, clef, sampling, file_size, gain, speed_pitch, reach]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 700 or "```" in q or re.match(r"\s*(?:write|draw|compose|generate|remind|code)\b", q, I) and not has(q, r"\bprogression\b|\barduino\b"):
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError, AttributeError, StopIteration):
            r = None
        if r:
            return r
    return None
