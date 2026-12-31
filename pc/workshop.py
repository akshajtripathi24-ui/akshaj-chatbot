"""Extra features 1 to 30: exact answers for electronics and robots. Python works them out, so the AI can't get them wrong.
Every tool looks for its own words AND the numbers it needs. If something is missing, it stays out of the way."""
import math
import re

SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "\u00b5": 1e-6, "\u03bc": 1e-6, "m": 1e-3, "": 1, "k": 1e3, "K": 1e3, "M": 1e6, "G": 1e9}
N = r"(\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)"
E12 = (1, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2)
I = re.I


def f(t):
    return float(t.replace(",", ""))


def g(x, places=3):
    """A number the way people write it: 3 useful digits, no 1e+03."""
    if x == 0:
        return "0"
    d = max(0, places - 1 - math.floor(math.log10(abs(x))))
    t = "{:,.{}f}".format(round(x, d), d)
    return t.rstrip("0").rstrip(".") if "." in t else t


def eng(x, unit):
    """4700 ohm is 4.7 kohm, 1e-7 F is 100 nF."""
    for p, name in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "\u00b5"), (1e-9, "n"), (1e-12, "p")):
        if abs(x) >= p * 0.9995:
            return "%s %s%s" % (g(x / p), name, unit)
    return "%s %s" % (g(x), unit)


def ohms(q):
    """Every resistance: 10k, 4.7 kohm, 220 ohms, 1M."""
    return [f(a) * SI[p or ""] for a, p, w in re.findall(N + r"\s*([kKM])?\s*(ohms?\b|\u03a9|\u2126|(?<=[kKM])\b)", q, )]


def farads(q):
    return [f(a) * SI[p] for a, p in re.findall(N + r"\s*([pnu\u00b5\u03bcm])\s*(?:F\b|farads?\b)", q)]


def one(q, unit, prefixes="munk\u00b5\u03bcM"):
    m = re.search(N + r"\s*([%s])?\s*%s(?![A-Za-z])" % (prefixes, unit), q)
    return f(m[1]) * SI[m[2] or ""] if m else None


volts = lambda q: one(q, "(?:V|volts?|v)")
amps = lambda q: one(q, "(?:A|amps?|amperes?)")


def say(text, *steps):
    return {"kind": "workshop", "text": text, "steps": list(steps)}


# ---------------------------------------------------------------- electronics
def divider(q):
    if not re.search(r"\bdivider\b", q, I):
        return None
    r, v = ohms(q), volts(q)
    if len(r) == 2 and v:
        out = v * r[1] / (r[0] + r[1])
        return say("The output is **%s**" % eng(out, "V"), "Vout = Vin \u00d7 R2 \u00f7 (R1 + R2) = %s \u00d7 %s \u00f7 (%s + %s)" % (g(v), eng(r[1], "\u03a9"), eng(r[0], "\u03a9"), eng(r[1], "\u03a9")), "R2 (%s) is the one that goes to ground. Swapped, it would be %s" % (eng(r[1], "\u03a9"), eng(v * r[0] / sum(r), "V")))


def make_volts(q):
    m = re.search(r"\b(?:make|get|turn|drop|bring|from|step)\b", q, I) and re.search(N + r"\s*(?:V|volts?)\s+(?:from|out of)\s+(?:an?\s+)?" + N + r"\s*(?:V|volts?)\b", q, I)
    if not m or not re.search(r"\bresistors?\b|\bdivider\b", q, I):
        return None
    out, vin = f(m[1]), f(m[2])
    if not 0 < out < vin:
        return say("Resistors can only make a voltage smaller, and %s V isn't smaller than %s V. You need a boost converter for that" % (g(out), g(vin)))
    pairs = [(abs(vin * b / (a + b) - out), a, b) for a in [e * k for e in E12 for k in (1e3, 1e4)] for b in [e * k for e in E12 for k in (1e3, 1e4)] if 1e4 <= a + b <= 5e4]
    _, a, b = min(pairs)
    return say("Use **%s** on top and **%s** to ground: that gives %s" % (eng(a, "\u03a9"), eng(b, "\u03a9"), eng(vin * b / (a + b), "V")), "Both are common (E12) values", "This is only for signals, like a sensor or a data pin. To power something, use a voltage regulator")


def rc(q):
    if not re.search(r"\btime constant\b|\bRC\b|\bcut-?off\b|\b(?:low|high).pass\b|\bcharge\b", q):
        return None
    r, c = ohms(q), farads(q)
    if len(r) == 1 and len(c) == 1:
        t = r[0] * c[0]
        return say("The time constant is **%s**, and the cutoff frequency is **%s**" % (eng(t, "s"), eng(1 / (2 * math.pi * t), "Hz")), "\u03c4 = R \u00d7 C = %s \u00d7 %s" % (eng(r[0], "\u03a9"), eng(c[0], "F")), "It's 63%% charged after %s, and about 99%% after 5 times that (%s)" % (eng(t, "s"), eng(5 * t, "s")))


def capacitor_code(q):
    m = re.search(r"\bcapacitor\b", q, I) and re.search(r"\b(?:code|marked|says|labell?ed|reads|number)\b\D*?\b(\d\d)(\d)([BCDFGJKMZ])?\b|\b(\d\d)(\d)([BCDFGJKMZ])?\b\s+capacitor", q)
    if not m or farads(q):
        return None
    d, z, tol = (m[1], m[2], m[3]) if m[1] else (m[4], m[5], m[6])
    pf = int(d) * {8: 0.01, 9: 0.1}.get(int(z), 10 ** int(z)) if int(z) != 7 else None
    if pf is None:
        return None
    names = {"J": "\u00b15%", "K": "\u00b110%", "M": "\u00b120%", "F": "\u00b11%", "G": "\u00b12%", "Z": "+80% \u221220%"}
    return say("Code %s%s%s is **%s**%s" % (d, z, tol or "", eng(pf * 1e-12, "F"), " (%s)" % names[tol] if tol in names else ""), "The first two digits are %s, and the last one is the number of zeros: %s pF" % (d, g(pf, 6)))


def smd_code(q):
    m = re.search(r"\b(?:smd|surface.mount|chip)\b", q, I) and re.search(r"\bresistor", q, I) and re.search(r"\b(\d{2,3})(\d)\b(?!\s*(?:V|ohm))|\b(\d*)[Rr](\d+)\b", q)
    if not m:
        return None
    if m[1]:
        r = int(m[1]) * 10 ** int(m[2])
        return say("Code %s%s is **%s**" % (m[1], m[2], eng(r, "\u03a9") if r else "0 \u03a9 (a jumper)"), "%s, then %s zero%s" % (m[1], m[2], "" if m[2] == "1" else "s"))
    return say("Code %sR%s is **%s**" % (m[3], m[4], eng(float("%s.%s" % (m[3] or 0, m[4])), "\u03a9")), "The R is where the decimal point goes")


def together(q):
    m = re.search(r"\bin\s+(series|parallel)\b", q, I)
    if not m:
        return None
    c = farads(q)
    vals, unit = (c, "F") if len(c) > 1 else (ohms(q), "\u03a9")
    if unit == "\u03a9" and len(vals) < 3 and re.search(r"\bohms?\b|\u03a9|\bresistors?\b", q, I):        # "100, 220 and 330 ohms": the unit is only said once
        part = re.sub(r"\b\d+\s*(?=resistors?\b)", "", q)
        vals = [f(a) * SI[p or ""] for a, p in re.findall(N + r"\s*([kKM])?(?=\s*(?:,|and\b|ohms?\b|\u03a9|in\b|resistors?\b|$))", part)]
    if len(vals) < 2 or min(vals) <= 0:
        return None
    adds = (m[1].lower() == "series") == (unit == "\u03a9")
    total = sum(vals) if adds else 1 / sum(1 / v for v in vals)
    listed = [eng(v, unit) for v in vals]
    return say("Together they're **%s**" % eng(total, unit), ("%s = %s" % (" + ".join(listed), eng(total, unit))) if adds else "1 \u00f7 (%s) = %s" % (" + ".join("1/%s" % v for v in listed), eng(total, unit)), "%s in %s %s" % ("Resistors" if unit == "\u03a9" else "Capacitors", m[1].lower(), "add up" if adds else "come out smaller than the smallest one"))


SAFE = {10: 55, 12: 41, 14: 32, 16: 22, 18: 16, 20: 11, 22: 7, 24: 3.5, 26: 2.2, 28: 1.4, 30: 0.86}


def wire(q):
    m = re.search(r"\b(\d{1,2})\s*-?\s*(?:AWG|gauge)\b|\b(?:AWG|gauge)\s*(\d{1,2})\b", q, I)
    if not m:
        return None
    n = int(m[1] or m[2])
    d = 0.127 * 92 ** ((36 - n) / 39)
    a = math.pi * d * d / 4
    return say("%d AWG copper wire is **%s mm** thick (%s mm\u00b2)" % (n, g(d), g(a)), "It has about %s for every meter" % eng(0.01724 / a, "\u03a9"), *(["For short wires in open air, a common limit is about %s A. Long or bundled wires need to be thicker" % g(SAFE[n])] if n in SAFE else []))


CELLS = (("LiFePO4", r"life\s?po4?|lfp", 3.2, 3.65), ("NiMH", r"nimh|ni-mh|aa\b", 1.2, 1.4), ("LiPo or Li-ion", r"", 3.7, 4.2))


def pack(q):
    m = re.search(r"\b(\d{1,2})\s*S\s*(?:(\d{1,2})\s*P)?\b", q)
    cap = re.search(N + r"\s*(m?)Ah\b", q, I)
    if not m or not cap:
        return None
    s, p, ah = int(m[1]), int(m[2] or 1), f(cap[1]) * (0.001 if cap[2] else 1)
    name, _, v, full = next(c for c in CELLS if re.search(c[1], q, I))
    whole = p > 1 or not re.search(r"\bpack of\b|\bbattery\b", q, I) or re.search(r"\bcells?\b", q, I)
    total = ah * p if whole else ah
    return say("A %dS%s pack is **%s V** and **%s Ah**, which is %s Wh" % (s, "%dP" % p if p > 1 or m[2] else "", g(s * v), g(total), g(s * v * total)), "%s cells: %s V each, %s V when full, so the full pack is %s V" % (name, g(v), g(full), g(s * full)), "S (series) adds voltage, and P (parallel) adds capacity")


LIPO = ((4.2, 100), (4.15, 95), (4.11, 90), (4.08, 85), (4.02, 80), (3.98, 75), (3.95, 70), (3.91, 65), (3.87, 60), (3.85, 55), (3.84, 50), (3.82, 45), (3.8, 40), (3.79, 35), (3.77, 30), (3.75, 25), (3.73, 20), (3.71, 15), (3.69, 10), (3.61, 5), (3.27, 0))


def lipo(q):
    v = volts(q)
    if v is None or not re.search(r"\bli-?po\b|\bli-?ion\b", q, I) or not re.search(r"\b(?:full|charge[d]?|left|percent(?:age)?|empty|state)\b|%", q, I) or re.search(r"\bcharger\b", q, I):
        return None
    m = re.search(r"\b(\d{1,2})\s*S\b", q)
    s = int(m[1]) if m else 1 if v <= 4.35 else None
    if not s:
        return say("How many cells does it have? Say it like: **how full is a 3S LiPo at 11.4 V?**")
    c = v / s
    if c > 4.25:
        return say("That's **too high**: %s V for each cell, and a LiPo cell should never go over 4.2 V. Stop charging it" % g(c))
    if c < 3.0:
        return say("That's **too low**: %s V for each cell. Under 3 V, a LiPo cell gets damaged, and charging it can be a fire risk" % g(c))
    pct = 0
    for (hi, a), (lo, b) in zip(LIPO, LIPO[1:]):
        if c >= lo:
            pct = b + (a - b) * (min(c, hi) - lo) / (hi - lo)
            break
    return say("It's about **%d%% full**" % round(pct), "%s V for each cell" % g(c), "This is an estimate for a battery that's resting. While a motor runs, the voltage drops and it looks emptier", *(["It's nearly empty: charge it before it drops under 3.3 V a cell"] if pct <= 15 else []))


def pwm(q):
    m = re.search(r"\banalogWrite\W*(?:\w+\s*,\s*)?(?:of\s+)?(\d{1,3})\b", q, I)
    d = re.search(N + r"\s*%\s*(?:pwm|duty)", q, I)
    if not m and not d:
        return None
    v = volts(q) or 5.0
    if m and int(m[1]) > 255:
        return say("analogWrite only goes from 0 to 255")
    share = int(m[1]) / 255 if m else f(d[1]) / 100
    if share > 1:
        return None
    return say("That's **%s%%** power, like **%s** on average" % (g(share * 100), eng(share * v, "V")), "%s \u00d7 %s V" % ("%s \u00f7 255" % m[1] if m else "%s%%" % g(share * 100), g(v)), "On analogWrite, %s%% is %d" % (g(share * 100), round(share * 255)), "It's really switching on and off fast, between 0 and %s V" % g(v))


def adc(q):
    m = re.search(r"\b(?:analogRead|adc)\b\D*?(\d{1,5})\b", q, I)
    if not m:
        return None
    bits = re.search(r"\b(\d{1,2})[ -]?bit", q)
    esp = bool(re.search(r"\besp32\b|\bpico\b", q, I))
    n = int(bits[1]) if bits else 12 if esp else 10
    raw, top, v = int(m[1]), 2 ** n, volts(q) or (3.3 if esp else 5.0)
    if bits and raw == n:
        return None
    if raw >= top:
        return say("A %d-bit reading only goes up to %d, so %d can't be right" % (n, top - 1, raw))
    return say("A reading of %d is about **%s**" % (raw, eng(raw * v / top, "V")), "%d \u00f7 %d \u00d7 %s V" % (raw, top, g(v)), "That's for a %d-bit reading (0 to %d) with a %s V reference%s" % (n, top - 1, g(v), "" if bits or esp else ", like the Arduino Uno. For an ESP32, say so"), *(["The ESP32's readings aren't very exact near 0 V and 3.3 V"] if esp else []))


def timer555(q):
    r, c = ohms(q), farads(q)
    if not re.search(r"\b(?:NE)?555\b", q) or len(r) != 2 or len(c) != 1:
        return None
    hi, lo = math.log(2) * (r[0] + r[1]) * c[0], math.log(2) * r[1] * c[0]
    return say("It runs at **%s**, on for %s and off for %s" % (eng(1 / (hi + lo), "Hz"), eng(hi, "s"), eng(lo, "s")), "f = 1.44 \u00f7 ((R1 + 2 \u00d7 R2) \u00d7 C), with R1 = %s, R2 = %s and C = %s" % (eng(r[0], "\u03a9"), eng(r[1], "\u03a9"), eng(c[0], "F")), "It's on %s%% of the time" % g(100 * hi / (hi + lo)))


def cap_energy(q):
    c, v = farads(q), volts(q)
    if len(c) == 1 and v and re.search(r"\benergy\b|\bjoules?\b|\bstore[ds]?\b", q, I):
        return say("It stores **%s**" % eng(0.5 * c[0] * v * v, "J"), "E = \u00bd \u00d7 C \u00d7 V\u00b2 = \u00bd \u00d7 %s \u00d7 %s\u00b2" % (eng(c[0], "F"), g(v)), *(["Over about 50 V, a charged capacitor can hurt you even when the power is off"] if v >= 50 else []))


def reactance(q):
    c = farads(q)
    h = re.search(N + r"\s*([mu\u00b5]?)(?:H|henr(?:y|ies))\b(?!z)", q)
    hz = one(q, "(?:Hz|hertz)")
    if not hz or not re.search(r"\breactance\b|\bimpedance\b", q, I) or len(c) + bool(h) != 1:
        return None
    if c:
        return say("Its reactance is **%s**" % eng(1 / (2 * math.pi * hz * c[0]), "\u03a9"), "X = 1 \u00f7 (2\u03c0 \u00d7 f \u00d7 C), with f = %s and C = %s" % (eng(hz, "Hz"), eng(c[0], "F")))
    henry = f(h[1]) * SI[h[2]]
    return say("Its reactance is **%s**" % eng(2 * math.pi * hz * henry, "\u03a9"), "X = 2\u03c0 \u00d7 f \u00d7 L, with f = %s and L = %s" % (eng(hz, "Hz"), eng(henry, "H")))


def power(q):
    if not re.search(r"\b(?:power|watts?|wattage)\b", q, I) or re.search(r"\bbattery\b|\bhours?\b", q, I):
        return None
    v, a, r = volts(q), amps(q), ohms(q)
    if v and a and not r:
        return say("That's **%s**" % eng(v * a, "W"), "P = V \u00d7 I = %s V \u00d7 %s A" % (g(v), g(a)))
    if len(r) == 1 and bool(v) != bool(a):
        p = v * v / r[0] if v else a * a * r[0]
        return say("The resistor gets **%s**" % eng(p, "W"), "P = V\u00b2 \u00f7 R = %s\u00b2 \u00f7 %s" % (g(v), eng(r[0], "\u03a9")) if v else "P = I\u00b2 \u00d7 R = %s\u00b2 \u00d7 %s" % (g(a), eng(r[0], "\u03a9")), "Pick one rated for at least twice that: %s" % ("a normal \u00bc W resistor is fine" if p <= 0.125 else "%s or more" % eng(2 * p, "W")))


# ---------------------------------------------------------------- code and signals
def ascii_code(q):
    m = re.search(r"\bascii\b", q, I) and (re.search(r"(?:code|number|value)?\s*(?:of|for)\s+(?:the\s+(?:letter|character)\s+)?[\"'\u201c]?(\S)[\"'\u201d]?\s*\??$", q, I))
    n = re.search(r"\b(?:what|which) (?:character|letter) is (?:ascii )?(?:code )?(\d{1,3})\b.*", q, I) if re.search(r"\bascii\b", q, I) else None
    if n and 32 < int(n[1]) < 127:
        return say("ASCII %s is **%s**" % (n[1], chr(int(n[1]))))
    if m and ord(m[1]) < 128:
        c = ord(m[1])
        return say("The ASCII code of %s is **%d**" % (m[1], c), "In hex it's 0x%02X, and in binary %s" % (c, format(c, "08b")))


def number(t):
    return int(t, 0) if re.match(r"0[xb]", t, I) else int(t)


def bits(q):
    m = re.search(r"\b(0x[0-9a-fA-F]+|0b[01]+|\d{1,9})\s*(AND|OR|XOR|&|\||\^|<<|>>)\s*(0x[0-9a-fA-F]+|0b[01]+|\d{1,9})\b", q) if re.search(r"\b(?:bitwise|binary|bits?|AND|XOR|OR)\b|<<|>>|0x|0b", q) else None
    if not m or m[2] in ("^",) and not re.search(r"bitwise|xor|0x|0b", q, I):
        return None
    a, b, op = number(m[1]), number(m[3]), {"&": "AND", "|": "OR", "^": "XOR"}.get(m[2], m[2])
    if op in ("<<", ">>") and b > 32:
        return None
    r = {"AND": a & b, "OR": a | b, "XOR": a ^ b, "<<": a << min(b, 32), ">>": a >> b}[op]
    w = max(4, *(len(format(x, "b")) for x in ((a, r) if op in ("<<", ">>") else (a, b, r))))
    rows = [format(a, "0%db" % w)] + ([format(b, "0%db" % w)] if op not in ("<<", ">>") else [])
    return say("%s %s %s = **%d** (0x%X)" % (m[1], op, m[3], r, r), "In binary: %s = %s" % ((" %s " % op).join(rows) + (" %s %d" % (op, b) if op in ("<<", ">>") else ""), format(r, "0%db" % w)))


def twos(q):
    m = re.search(r"\btwo'?s[\s-]+complement\b", q, I)
    n = m and re.search(r"(?<![\w.])(-?\d{1,10})\b(?!\s*-?\s*bits?)", q)
    if not n:
        return None
    b = re.search(r"\b(\d{1,2})[ -]?bits?\b", q)
    w, v = int(b[1]) if b else 8, int(n[1])
    if not 2 <= w <= 64 or not -(1 << w - 1) <= v < (1 << w - 1):
        return say("%d doesn't fit in %d bits: that goes from %d to %d" % (v, w, -(1 << w - 1), (1 << w - 1) - 1))
    u = v & ((1 << w) - 1)
    return say("%d in %d-bit two's complement is **%s**" % (v, w, format(u, "0%db" % w)), "In hex: 0x%0*X" % ((w + 3) // 4, u), *(["Take %d in binary, flip every bit, and add 1" % -v] if v < 0 else []))


def i2c(q):
    m = re.search(r"\bi2c\b|\bi\u00b2c\b", q, I) and re.search(r"\b0x([0-9a-f]{1,2})\b", q, I)
    if not m:
        return None
    a = int(m[1], 16)
    if a > 0x7F:
        return say("0x%02X is an 8-bit address. The 7-bit one, which Arduino's Wire library wants, is **0x%02X**" % (a, a >> 1), "The last bit only says %s, so it's dropped" % ("read" if a & 1 else "write"))
    return say("The 7-bit address 0x%02X is **0x%02X** for writing and **0x%02X** for reading, as 8-bit addresses" % (a, a << 1, a << 1 | 1), "It's moved one bit to the left, and the last bit says write (0) or read (1)", "Arduino's Wire library wants the 7-bit one: Wire.beginTransmission(0x%02X)" % a, *(["Addresses under 0x08 and over 0x77 are reserved"] if a < 8 or a > 0x77 else []))


def baud(q):
    b = re.search(N + r"\s*baud\b|\bbaud(?: rate)?(?: of)?\s*" + N, q, I)
    n = re.search(N + r"\s*(k|M)?\s*(?:B|bytes?|characters?|chars?|letters?)\b", q)
    if not b or not n:
        return None
    rate, count = f(b[1] or b[2]), f(n[1]) * {"k": 1000, "M": 1e6}.get(n[2], 1)
    t = count * 10 / rate
    return say("It takes **%s**" % (eng(t, "s") if t < 120 else "%s minutes" % g(t / 60)), "Each byte is sent as 10 bits (a start bit, 8 bits and a stop bit)", "%s \u00d7 10 \u00f7 %s = %s s, or %s bytes every second" % (g(count, 6), g(rate, 7), g(t), g(rate / 10, 6)))


# ---------------------------------------------------------------- robots and printing
def steps_mm(q):
    if not re.search(r"\bsteps?\b.{0,12}\b(?:mm|millimet(?:er|re))\b|\be-?steps\b", q, I):
        return None
    deg = re.search(N + r"\s*(?:\u00b0|deg(?:ree)?s?)", q, I)
    micro = re.search(r"\b(?:1/)?(\d{1,3})\s*(?:x\s*)?micro-?step", q, I) or re.search(r"\bmicro-?step\w*\s*(?:of\s*)?(?:1/)?(\d{1,3})", q, I)
    lead = re.search(N + r"\s*mm\s+(?:pitch\s+|lead\s+)?(?:lead\s*-?screw|lead|screw|pitch)", q, I)
    teeth, belt = re.search(r"\b(\d{1,3})[ -]?(?:t\b|tooth|teeth)", q, I), re.search(N + r"\s*mm\s+(?:pitch\s+)?belt|\bGT(2)\b", q, I)
    full, mi = 360 / f(deg[1]) if deg else 200, int(micro[1]) if micro else 1
    travel = f(lead[1]) if lead else int(teeth[1]) * (f(belt[1]) if belt[1] else 2) if teeth and belt else None
    if not travel:
        return None
    return say("**%s steps for each mm**" % g(full * mi / travel, 5), "One turn is %s steps%s" % (g(full * mi, 6), " (%s \u00d7 %d microsteps)" % (g(full), mi) if mi > 1 else ""), "One turn moves %s mm%s" % (g(travel), "" if lead else " (%s teeth \u00d7 %s mm)" % (teeth[1], g(travel / int(teeth[1])))))


SCREWS = {"2": (0.4, 1.6, 2.4), "2.5": (0.45, 2.05, 2.9), "3": (0.5, 2.5, 3.4), "4": (0.7, 3.3, 4.5), "5": (0.8, 4.2, 5.5), "6": (1.0, 5.0, 6.6), "8": (1.25, 6.8, 9.0), "10": (1.5, 8.5, 11.0)}


def screw(q):
    m = re.search(r"\bM(2\.5|10|[234568])\b", q)
    if not m or not re.search(r"\b(?:drill|hole|tap|clearance|pitch|screws? size)\b", q, I) or re.search(r"\b(?:pcb|board|plate|cube|box)\b", q, I):
        return None
    p, tap, clear = SCREWS[m[1]]
    return say("For M%s: drill **%s mm** to cut a thread, or **%s mm** for the screw to pass through" % (m[1], g(tap), g(clear)), "The thread's pitch is %s mm" % g(p), "In a 3D print, holes come out a bit small, so make them 0.2 to 0.4 mm bigger and test one")


PLASTIC = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "ASA": 1.07, "TPU": 1.21, "NYLON": 1.14}


def filament(q):
    m = re.search(r"\bfilament\b|\bspool\b", q, I) and re.search(r"\b(%s)\b" % "|".join(PLASTIC), q, I)
    if not m:
        return None
    d = re.search(r"\b(1\.75|2\.85|3(?:\.0)?)\s*mm\b", q)
    dia, rho = f(d[1]) if d else 1.75, PLASTIC[m[1].upper()]
    per = math.pi * dia * dia / 4 * rho                          # grams in a meter
    kg, long_ = re.search(N + r"\s*(k?)g(?:rams?)?\b", q), re.search(N + r"\s*(?:m|met(?:er|re)s?)\b", q)
    note = "%s mm %s weighs about %s g a meter (%s g/cm\u00b3)" % (g(dia), m[1].upper(), g(per), g(rho))
    if kg:
        w = f(kg[1]) * (1000 if kg[2] else 1)
        return say("That's about **%s m**" % g(w / per), note)
    if long_:
        return say("That's about **%s g**" % g(f(long_[1]) * per), note)


def temp_sensor(q):
    m, v = re.search(r"\b(TMP36|LM35)\b", q, I), volts(q)
    if not m or v is None:
        return None
    k = m[1].upper()
    c = (v - 0.5) * 100 if k == "TMP36" else v * 100
    if not -55 <= c <= 155:
        return say("%s would be %s \u00b0C, which a %s can't measure. Check its wiring" % (eng(v, "V"), g(c), k))
    return say("It's **%s \u00b0C** (%s \u00b0F)" % (g(c), g(c * 9 / 5 + 32)), "(%s V \u2212 0.5 V) \u00d7 100" % g(v) if k == "TMP36" else "%s V \u00d7 100: the LM35 gives 10 mV for every degree" % g(v))


def echo(q):
    if not re.search(r"\b(?:ultrasonic|hc-?sr04|sonar|echo)\b", q, I):
        return None
    t = re.search(N + r"\s*(\u00b5s|\u03bcs|us|microseconds?|ms|milliseconds?)\b", q, I)
    if t:
        sec = f(t[1]) * (1e-3 if t[2].lower().startswith("m") and not t[2].lower().startswith("mic") else 1e-6)
        return say("It's **%s cm** away" % g(sec * 34300 / 2), "Sound goes 343 m every second (at 20 \u00b0C), and it travels there and back, so: %s \u00d7 343 m/s \u00f7 2" % eng(sec, "s"), *(["An HC-SR04 only works up to about 400 cm"] if sec * 17150 > 400 else []))
    d = re.search(N + r"\s*(cm|mm|m)\b", q)
    if d and re.search(r"\b(?:how long|time|microseconds)\b", q, I):
        m = f(d[1]) * {"cm": 0.01, "mm": 0.001, "m": 1}[d[2]]
        return say("The echo comes back after **%s**" % eng(2 * m / 343, "s"), "There and back is %s m, at 343 m/s" % g(2 * m))


TORQUE = (("N\u00b7m", r"n\s*[\u00b7*-]?\s*m|newton[ -]?met(?:er|re)s?", 1), ("N\u00b7cm", r"n\s*[\u00b7*-]?\s*cm", 0.01), ("kg\u00b7cm", r"kgf?\s*[\u00b7*-]?\s*cm", 0.0980665), ("g\u00b7cm", r"gf?\s*[\u00b7*-]?\s*cm", 9.80665e-5), ("oz\u00b7in", r"oz\s*[\u00b7*-]?\s*in", 0.00706155), ("lb\u00b7ft", r"lb[fs]?\s*[\u00b7*-]?\s*ft|ft\s*[\u00b7*-]?\s*lbs?", 1.35582), ("lb\u00b7in", r"lb[fs]?\s*[\u00b7*-]?\s*in", 0.112985))


def torque(q):
    for name, rx, k in TORQUE:
        m = re.search(N + r"\s*(?:%s)\b(?:.*?\b(?:to|in|into|as)\s+(.+?))?\W*$" % rx, q, I)
        if m and m[2]:
            for other, ox, ok in TORQUE:
                if other != name and re.match(r"(?:%s)\W*$" % ox, m[2].strip(), I):
                    return say("%s %s = **%s %s**" % (g(f(m[1])), name, g(f(m[1]) * k / ok, 4), other), "1 %s is %s %s" % (name, g(k / ok, 4), other))


def lift(q):
    if not re.search(r"\btorque\b", q, I) or not re.search(r"\b(?:lift|hold|move|arm|raise)\b", q, I):
        return None
    w, d = re.search(N + r"\s*(kg|g|grams?|kilograms?)\b(?!\s*[\u00b7*-]?\s*cm)", q), re.search(N + r"\s*(cm|mm|m)\b", q)
    if not w or not d:
        return None
    kg, cm = f(w[1]) * (1 if w[2].startswith("k") else 0.001), f(d[1]) * {"cm": 1, "mm": 0.1, "m": 100}[d[2]]
    t = kg * cm
    fits = next((n for n, x in (("an SG90 (about 1.8 kg\u00b7cm)", 1.8), ("an MG90S (about 2 kg\u00b7cm)", 2.0), ("an MG996R (about 10 kg\u00b7cm)", 10), ("a DS3218 (about 20 kg\u00b7cm)", 20)) if x >= 2 * t), None)
    return say("It needs **%s kg\u00b7cm** just to hold it, so get a servo with at least **%s kg\u00b7cm**" % (g(t), g(2 * t)), "Weight \u00d7 distance = %s kg \u00d7 %s cm, with the arm straight out (the hardest position)" % (g(kg), g(cm)), "Twice that, so it can also move, and doesn't get hot", *(["For example, %s" % fits] if fits else []), "Add the weight of the arm itself too")


def gears(q):
    t = [int(x) for x in re.findall(r"\b(\d{1,3})[ -]?(?:t\b|tooth|teeth)", q, I)]
    rpm = re.search(N + r"\s*rpm\b", q, I)
    if len(t) != 2 or not min(t) or re.search(r"\bsteps?\b", q, I):
        return None
    ratio = t[1] / t[0]
    out = " It turns at **%s rpm**, with %s times the torque" % (g(f(rpm[1]) / ratio), g(ratio)) if rpm else ""
    return say("The gear ratio is **%s:1**.%s" % (g(ratio), out), "%d teeth driving %d teeth: %d \u00f7 %d" % (t[0], t[1], t[1], t[0]), "Real gears lose a few percent to friction")


def wheels(q):
    d, rpm = re.search(N + r"\s*(mm|cm|inch(?:es)?|in)\b(?=.{0,20}\bwheels?\b)|\bwheels?\b.{0,20}?" + N + r"\s*(mm|cm|inch(?:es)?|in)\b", q, I), re.search(N + r"\s*rpm\b", q, I)
    if not d or not rpm:
        return None
    size, unit = (d[1], d[2]) if d[1] else (d[3], d[4])
    m = f(size) * {"mm": 0.001, "cm": 0.01}.get(unit.lower(), 0.0254)
    v = math.pi * m * f(rpm[1]) / 60
    return say("It goes **%s m/s** (%s km/h, or %s mph)" % (g(v), g(v * 3.6), g(v * 2.23694)), "One turn is \u03c0 \u00d7 %s %s = %s cm" % (g(f(size)), unit, g(math.pi * m * 100)), "%s turns a minute. With the robot's weight on them, motors turn slower than that" % g(f(rpm[1])))


TOOLS = [make_volts, divider, rc, timer555, capacitor_code, smd_code, together, pack, lipo, pwm, adc, cap_energy, reactance, ascii_code, twos, i2c, bits, baud, steps_mm, screw, filament, temp_sensor, echo, torque, lift, gears, wheels, power, wire]
WRITING = re.compile(r"```|^\s*(?:write|make me|create|design|draw|code|program|build|generate|give me (?:some )?code)\b|\b(?:sketch|program|code)\s+(?:that|to|for|which)\b", I)


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 300 or not re.search(r"\d|\bascii\b", q, I) or WRITING.search(q):
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError):
            r = None
        if r:
            return r
    return None


def plug(answers):
    """Adds a group of exact tools to the chat. They look first, before the math engine sees a sum in the question."""
    import mathengine
    import moretools
    import tools
    moretools.DIRECT.add("workshop")                             # (shown exactly as it is, not put into words by the AI)
    find, problem = tools.find, mathengine.find_problem
    tools.find = lambda q, *a, **kw: answers(q) or find(q, *a, **kw)
    mathengine.find_problem = lambda q, *a, **kw: None if answers(q) else problem(q, *a, **kw)


def install():
    import coding
    import home
    import making
    import puzzles
    import school
    import science
    import studio
    import tunes
    import weblab
    import writing
    plug(answer)
    plug(school.answer)
    plug(studio.answer)
    plug(home.answer)
    plug(coding.answer)
    plug(science.answer)
    plug(puzzles.answer)
    plug(writing.answer)
    plug(making.answer)
    plug(weblab.answer)
    plug(tunes.answer)
    import honest
    plug(honest.ago)
