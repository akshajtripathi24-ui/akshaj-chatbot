"""Extra features 191 to 240: exact science. Chemistry, biology, physics, Earth, space and the lab.
Each tool needs its own words and its numbers with units. The steps show the formula, so it can go in homework."""
import math
import re
from fractions import Fraction

from school import DOWN, MASS, atoms, formula
from school import moles as school_moles
from workshop import I, N, f, g, say

SN = r"([-\u2212]?\d+(?:,\d{3})*(?:\.\d+)?(?:\s*(?:e|x\s*10\^|\u00d7\s*10\^)\s*[-\u2212]?\d+)?|\.\d+)"
G0, R, C, H, SOUND = 9.80665, 0.082057, 299792458.0, 6.62607015e-34, 343.0


def num(t):
    t = re.sub(r"\s*(?:x|\u00d7)\s*10\^\s*", "e", t.replace("\u2212", "-").replace(",", "").strip(), flags=I)
    return float(re.sub(r"\s", "", t))


def big(x, d=3):
    """Ordinary numbers stay ordinary, and huge or tiny ones become 3 \u00d7 10^8."""
    if x and not 1e-3 <= abs(x) < 1e7:
        e = math.floor(math.log10(abs(x)))
        m = round(x / 10 ** e, d - 1)
        if abs(m) >= 10:
            m, e = m / 10, e + 1
        return "%s \u00d7 10^%d" % (g(m, d) if m > 0 else "-" + g(-m, d), e)
    return g(x, d) if x >= 0 else "-" + g(-x, d)


def unit(q, table, signed=False):
    """The first number with one of these units, in the basic unit. {"km": 1000, "m": 1}"""
    m = re.search((SN if signed else SN.replace("[-\\u2212]?\\d+(?:,", "\\d+(?:,", 1)) + r"\s*(%s)(?![A-Za-z/^\u00b2\u00b3])" % "|".join(sorted(map(re.escape, table), key=len, reverse=True)), q)
    return num(m[1]) * table[m[2]] if m else None


LEN = {"km": 1000, "m": 1, "cm": 0.01, "mm": 0.001, "meters": 1, "meter": 1, "metres": 1, "centimeters": 0.01, "kilometers": 1000, "miles": 1609.344, "mi": 1609.344, "ft": 0.3048, "feet": 0.3048, "foot": 0.3048, "in": 0.0254, "inches": 0.0254}
KG = {"kg": 1, "g": 0.001, "mg": 1e-6, "kilograms": 1, "kilogram": 1, "grams": 0.001, "gram": 0.001, "lb": 0.45359237, "lbs": 0.45359237, "pounds": 0.45359237, "t": 1000, "tons": 1000}
SEC = {"s": 1, "seconds": 1, "second": 1, "sec": 1, "min": 60, "minutes": 60, "h": 3600, "hours": 3600, "ms": 0.001}
VEL = {"m/s": 1, "km/h": 1 / 3.6, "kph": 1 / 3.6, "mph": 0.44704, "km/s": 1000, "ft/s": 0.3048, "meters per second": 1}
VOL = {"L": 1, "l": 1, "liters": 1, "liter": 1, "litres": 1, "mL": 0.001, "ml": 0.001, "cm3": 0.001, "cm^3": 0.001, "cm\u00b3": 0.001, "m3": 1000, "m^3": 1000, "m\u00b3": 1000}
ATM = {"atm": 1, "kPa": 1 / 101.325, "Pa": 1 / 101325, "mmHg": 1 / 760, "torr": 1 / 760, "bar": 1 / 1.01325, "psi": 1 / 14.6959}


def has(q, rx):
    return bool(re.search(rx, q, I))


def kelvin(q):
    out = []
    for m in re.finditer(r"([-\u2212]?\d+(?:\.\d+)?)\s*(?:\u00b0|degrees?|deg)?\s*(C|F|K|celsius|fahrenheit|kelvin)\b", q):
        x, u = num(m[1]), m[2][0].upper()
        out.append(x + 273.15 if u == "C" else (x - 32) * 5 / 9 + 273.15 if u == "F" else x)
    return out


# ---------------------------------------------------------------- chemistry
NAMES = {"water": "H2O", "table salt": "NaCl", "salt": "NaCl", "sodium chloride": "NaCl", "glucose": "C6H12O6", "table sugar": "C12H22O11", "sucrose": "C12H22O11", "carbon dioxide": "CO2", "carbon monoxide": "CO", "oxygen gas": "O2", "oxygen": "O2", "hydrogen gas": "H2", "nitrogen gas": "N2", "methane": "CH4", "propane": "C3H8", "ammonia": "NH3", "ethanol": "C2H6O", "baking soda": "NaHCO3", "sodium bicarbonate": "NaHCO3", "calcium carbonate": "CaCO3", "sulfuric acid": "H2SO4", "hydrochloric acid": "HCl", "sodium hydroxide": "NaOH", "vinegar": "C2H4O2", "acetic acid": "C2H4O2", "hydrogen peroxide": "H2O2", "caffeine": "C8H10N4O2", "iron": "Fe", "copper": "Cu", "gold": "Au", "aluminum": "Al", "carbon": "C", "helium": "He", "rust": "Fe2O3"}


def thing(q):
    """A formula in the question, or a name like water. (formula, atoms, g/mol)"""
    x = formula(q)
    if x:
        return x
    k = next((k for k in sorted(NAMES, key=len, reverse=True) if re.search(r"\b%s\b" % k, q, I)), None)
    a = k and atoms(NAMES[k])
    return (NAMES[k], a, sum(MASS[e] * n for e, n in a.items())) if a else None


def moles(q):
    if school_moles(q) or not has(q, r"\bmoles?\b|\bmol\b|\bmolecules\b|\batoms\b") or has(q, r"\bmolar(?:ity)?\b|\bheat\b|\bgas\b.*\batm\b|\blimiting\b"):
        return None
    x, gr, mo = thing(q), unit(q, {k: v for k, v in KG.items() if k not in ("t", "tons")}), re.search(SN + r"\s*(?:moles?|mol)\b", q, I)
    if not x:
        return None
    w, _, m = x
    n = num(mo[1]) if mo else gr * 1000 / m if gr is not None else None
    if n is None:
        return None
    name = w.translate(DOWN)
    if has(q, r"\bhow many (?:molecules|atoms|particles)\b|\bto (?:molecules|atoms)\b"):
        return say("**%s**" % (big(n * 6.02214076e23) + (" molecules" if len(x[1]) > 1 or sum(x[1].values()) > 1 else " atoms")), *(["%s mol = %s g \u00f7 %s g/mol" % (g(n, 4), g(gr * 1000, 4), g(m, 5))] if not mo else []), "%s mol \u00d7 6.022 \u00d7 10^23" % g(n, 4))
    if mo and has(q, r"\bgrams?\b|\bmass\b|\bweigh"):
        return say("%s mol of %s is **%s g**" % (g(n), name, g(n * m, 4)), "%s mol \u00d7 %s g/mol" % (g(n), g(m, 5)))
    if gr is not None and not mo and has(q, r"\bmoles?\b|\bmol\b"):
        return say("%s g of %s is **%s mol**" % (g(gr * 1000, 4), name, g(n, 4)), "%s g \u00f7 %s g/mol" % (g(gr * 1000, 4), g(m, 5)))


def ph(q):
    m = re.search(r"\bpH\s*(?:of|is|=|at)?\s*(\d{1,2}(?:\.\d+)?)\b", q)
    if m and has(q, r"\[H\+?\]|\[OH-?\]|\bhydrogen ion|\bconcentration\b|\bpOH\b|\bH\+"):
        p = float(m[1])
        if p <= 14:
            return say("[H+] is **%s M**" % big(10 ** -p), "10^-%s" % g(p), "pOH = 14 \u2212 %s = %s, so [OH-] is %s M" % (g(p), g(14 - p), big(10 ** (p - 14))), "It's %s" % ("neutral" if p == 7 else "an acid" if p < 7 else "a base"))
    m = re.search(r"\bpH\b.*?\[H\+?\]\s*(?:is|of|=)?\s*" + SN, q) or re.search(r"\[H\+?\]\s*(?:is|of|=)?\s*" + SN + r".*\bpH\b", q)
    if m and num(m[1]) > 0:
        p = -math.log10(num(m[1]))
        return say("The pH is **%s**" % (g(p) if p >= 0 else "-" + g(-p)), "\u2212log10(%s)" % big(num(m[1])))
    m = re.search(r"\bpH\s*(?:of\s*)?(\d{1,2}(?:\.\d+)?)\b.{0,60}?\bpH\s*(?:of\s*)?(\d{1,2}(?:\.\d+)?)\b", q)
    if m and has(q, r"\bhow (?:many times|much)\b|\bstronger\b|\bmore acidic\b|\btimes\b") and m[1] != m[2]:
        a, b = sorted((float(m[1]), float(m[2])))
        return say("pH %s is **%s times more acidic** than pH %s" % (g(a), g(10 ** (b - a)), g(b)), "Each step is 10 times: 10^(%s \u2212 %s)" % (g(b), g(a)))


def molarity(q):
    if not has(q, r"\bmolarity\b|\bmolar concentration\b|\bhow (?:much|many grams)\b.*\bM\b") or len(re.findall(N + r"\s*M\b", q)) > 1:      # (two of them is diluting)
        return None
    x, v, gr, mo = thing(q), unit(q, VOL), unit(q, {"g": 1, "grams": 1, "mg": 0.001, "kg": 1000}), re.search(SN + r"\s*(?:moles?|mol)\b", q)
    c = re.search(N + r"\s*M\b", q)
    if not v:
        return None
    if c and x and not gr and not mo:
        w, _, m = x
        return say("Use **%s g** of %s" % (g(f(c[1]) * v * m, 4), w.translate(DOWN)), "%s M \u00d7 %s L = %s mol" % (g(f(c[1])), g(v, 4), g(f(c[1]) * v, 4)), "%s mol \u00d7 %s g/mol" % (g(f(c[1]) * v, 4), g(m, 5)), "Dissolve it in less water first, then fill up to %s L" % g(v, 4))
    if mo:
        return say("It's **%s M**" % g(num(mo[1]) / v), "%s mol \u00f7 %s L" % (g(num(mo[1])), g(v, 4)))
    if gr and x:
        return say("It's **%s M**" % g(gr / x[2] / v), "%s g \u00f7 %s g/mol = %s mol" % (g(gr), g(x[2], 5), g(gr / x[2], 4)), "%s mol \u00f7 %s L" % (g(gr / x[2], 4), g(v, 4)))


def percent_of(q):
    if not has(q, r"\bpercent(?:age)? (?:composition|by mass|of (?:oxygen|hydrogen|carbon|nitrogen|iron|\w+) in)\b|\bmass percent\b|\bcomposition by mass\b"):
        return None
    x = thing(re.sub(r"\b(?:oxygen|hydrogen|carbon|nitrogen|iron) in\b", "", q, flags=I))
    if not x or len(x[1]) < 2:
        return None
    w, a, m = x
    return say("%s is %s by mass" % (w.translate(DOWN), ", ".join("**%s%% %s**" % (g(100 * MASS[k] * n / m), k) for k, n in a.items())), *("%s: %d \u00d7 %s \u00f7 %s" % (k, n, g(MASS[k], 5), g(m, 5)) for k, n in a.items()))


def empirical(q):
    if not has(q, r"\bempirical\b|\bmolecular formula\b"):
        return None
    names = {"carbon": "C", "hydrogen": "H", "oxygen": "O", "nitrogen": "N", "sulfur": "S", "iron": "Fe", "sodium": "Na", "chlorine": "Cl", "calcium": "Ca", "phosphorus": "P", "copper": "Cu", "magnesium": "Mg", "potassium": "K"}
    rows = re.findall(N + r"\s*(?:%%|g|grams?|percent)\s*(?:of\s+)?([A-Z][a-z]?\b|%s)" % "|".join(names), q)
    rows = [(names.get(e.lower(), e), f(n)) for n, e in rows]
    if len(rows) < 2 or any(e not in MASS or n <= 0 for e, n in rows):
        return None
    mol = [(e, n / MASS[e]) for e, n in rows]
    low = min(n for _, n in mol)
    k = next((k for k in range(1, 9) if all(abs(n / low * k - round(n / low * k)) < 0.05 * k ** 0.5 for _, n in mol)), None)
    if not k:
        return None
    count = [(e, round(n / low * k)) for e, n in mol]
    show = lambda t: "".join(e + (str(n) if n > 1 else "") for e, n in t)
    m = re.search(r"\b(?:molar mass|molecular mass|mass)\s*(?:of|is|=)?\s*" + N, q, I)
    steps = ["%s: %s \u00f7 %s = %s mol" % (e, g(n), g(MASS[e], 5), g(n / MASS[e], 4)) for e, n in rows] + ["Divided by the smallest: %s" % " : ".join(g(n / low) for _, n in mol)] + (["Times %d, to get whole numbers" % k] if k > 1 else [])
    if m:
        t = round(f(m[1]) / sum(MASS[e] * n for e, n in count))
        if t >= 1:
            return say("The molecular formula is **%s**, and the empirical one is **%s**" % (show([(e, n * t) for e, n in count]).translate(DOWN), show(count).translate(DOWN)), *steps, "%s g/mol is %d times the empirical one" % (g(f(m[1]), 4), t))
    return say("It's **%s**" % show(count).translate(DOWN), *steps)


def gas(q):
    if not has(q, r"\bgas\b|\bballoon\b|\bboyle|\bcharles|\bideal\b|\bSTP\b") or has(q, r"\bgallon|\bmpg\b|\boven\b"):
        return None
    p = [num(a) * ATM[u] for a, u in re.findall(SN + r"\s*(atm|kPa|Pa|mmHg|torr|bar|psi)\b", q)]
    v, t = [num(a) * VOL[u] for a, u in re.findall(SN + r"\s*(mL|ml|L|liters?|litres)\b", q.replace("liter ", "liters "))], kelvin(q)
    n = re.search(SN + r"\s*(?:moles?|mol)\b", q)
    pu = (re.search(r"\d\s*(atm|kPa|Pa|mmHg|torr|bar|psi)\b", q) or [0, "atm"])[1]
    if has(q, r"\bSTP\b"):
        p, t = p or [1.0], t or [273.15]
    if len(p) == 2 and len(v) == 1 and len(t) in (0, 1, 2) and p[1] > 0:
        k = t[1] / t[0] if len(t) == 2 else 1
        return say("The new volume is **%s L**" % g(p[0] * v[0] / p[1] * k), "P1 \u00d7 V1%s = P2 \u00d7 V2%s" % ((" \u00f7 T1", " \u00f7 T2") if len(t) == 2 else ("", "")), "%s atm \u00d7 %s L \u00f7 %s atm%s" % (g(p[0]), g(v[0]), g(p[1]), " \u00d7 %s K \u00f7 %s K" % (g(t[1], 4), g(t[0], 4)) if len(t) == 2 else ""))
    if len(p) == 1 and len(v) == 2 and v[1] > 0:
        k = t[1] / t[0] if len(t) == 2 else 1
        return say("The new pressure is **%s %s**" % (g(p[0] * v[0] / v[1] * k / ATM[pu]), pu), "P1 \u00d7 V1 = P2 \u00d7 V2" if k == 1 else "P1 \u00d7 V1 \u00f7 T1 = P2 \u00d7 V2 \u00f7 T2")
    if len(t) == 2 and len(v) == 1 and not p and not n and t[0] > 0:
        return say("The new volume is **%s L**" % g(v[0] * t[1] / t[0]), "V1 \u00f7 T1 = V2 \u00f7 T2, in kelvin", "%s L \u00d7 %s K \u00f7 %s K" % (g(v[0]), g(t[1], 4), g(t[0], 4)))
    if len(t) == 2 and len(p) == 1 and not v and not n and t[0] > 0:
        return say("The new pressure is **%s %s**" % (g(p[0] * t[1] / t[0] / ATM[pu]), pu), "P1 \u00f7 T1 = P2 \u00f7 T2, in kelvin")
    if len(p) > 1 or len(v) > 1 or len(t) > 1:
        return None
    n = num(n[1]) if n else None
    line = "PV = nRT, with R = 0.08206 L\u00b7atm/(mol\u00b7K) and T in kelvin"
    if n and p and t and not v:
        return say("The volume is **%s L**" % g(n * R * t[0] / p[0]), line, "%s mol \u00d7 0.08206 \u00d7 %s K \u00f7 %s atm" % (g(n), g(t[0], 5), g(p[0])))
    if n and v and t and not p:
        return say("The pressure is **%s atm** (%s kPa)" % (g(n * R * t[0] / v[0]), g(n * R * t[0] / v[0] * 101.325)), line)
    if p and v and t and n is None:
        return say("It's **%s mol**" % g(p[0] * v[0] / (R * t[0])), line)
    if p and v and n and not t:
        return say("The temperature is **%s K** (%s \u00b0C)" % (g(p[0] * v[0] / (n * R), 4), big(p[0] * v[0] / (n * R) - 273.15, 4)), line)


HEAT = {"water": 4.184, "ice": 2.09, "steam": 2.01, "aluminum": 0.897, "copper": 0.385, "iron": 0.449, "steel": 0.49, "gold": 0.129, "silver": 0.235, "lead": 0.128, "glass": 0.84, "air": 1.005, "ethanol": 2.44, "oil": 2.0, "brass": 0.38}


def heating(q):
    w = next((k for k in HEAT if has(q, r"\b%s\b" % k)), None)
    kg = unit(q, KG)
    kg = kg if kg is not None else (unit(q, VOL) if w == "water" else None)
    two = re.search(r"\bfrom\s+([-\u2212]?\d+(?:\.\d+)?)\s*\u00b0?\s*([CFK])?\s*(?:to|until)\s+([-\u2212]?\d+(?:\.\d+)?)\s*(?:\u00b0|degrees?)?\s*([CFK])\b", q)
    one = re.search(r"\bby\s+(\d+(?:\.\d+)?)\s*(?:\u00b0|degrees?)?\s*([CFK])\b", q)
    if not w or not kg or not (two or one) or not has(q, r"\b(?:heat|energy|joules|warm|cool)\b"):
        return None
    d = (num(two[3]) - num(two[1])) if two else num(one[1])
    d *= 5 / 9 if (two[4] if two else one[2]) == "F" else 1
    j = kg * 1000 * HEAT[w] * d
    watts = unit(q, {"W": 1, "watts": 1, "watt": 1, "kW": 1000})
    return say("**%s kJ**%s" % (g(abs(j) / 1000), " have to go out" if j < 0 else ""), "Q = m \u00d7 c \u00d7 \u0394T = %s g \u00d7 %s J/(g\u00b7\u00b0C) \u00d7 %s \u00b0C" % (g(kg * 1000, 4), g(HEAT[w], 4), g(abs(d))), *(["At %s W that takes %s minutes, if no heat gets lost" % (g(watts), g(abs(j) / watts / 60))] if watts else ["That's %s Wh" % g(abs(j) / 3600)]))


def mixing(q):
    rows = re.findall(N + r"\s*(mL|ml|L|g|kg|cups?)\s+(?:of\s+)?(?:\w+\s+)?(?:water\s+)?(?:at\s+)?" + r"(\d+(?:\.\d+)?)\s*(?:\u00b0|degrees?)?\s*([CF])\b", q)
    if len(rows) != 2 or not has(q, r"\bmix|\bfinal temp|\badd\b") or not has(q, r"\bwater\b") or rows[0][3] != rows[1][3]:
        return None
    k = {"mL": 1, "ml": 1, "L": 1000, "g": 1, "kg": 1000, "cup": 237, "cups": 237}
    a, b = ((f(r[0]) * k[r[1]], f(r[2])) for r in rows)
    return say("It ends up at **%s \u00b0%s**" % (g((a[0] * a[1] + b[0] * b[1]) / (a[0] + b[0])), rows[0][3]), "(%s \u00d7 %s + %s \u00d7 %s) \u00f7 %s" % (g(a[0]), g(a[1]), g(b[0]), g(b[1]), g(a[0] + b[0], 4)), "A bit lower for real, because the cup and the air take some heat")


ARROW = r"\s*(?:->|=>|\u2192|=|yields)\s*"


def limiting(q):
    m = re.search(r"((?:\d*\s*[A-Z][A-Za-z0-9()]*\s*\+\s*)+\d*\s*[A-Z][A-Za-z0-9()]*)" + ARROW + r"(\d*\s*[A-Z][A-Za-z0-9()]*(?:\s*\+\s*\d*\s*[A-Z][A-Za-z0-9()]*)*)", q)
    if not m or not has(q, r"\blimiting\b|\bhow (?:much|many)\b|\byield\b|\bproduce"):
        return None
    side = lambda t: [(int(a or 1), b) for a, b in re.findall(r"(\d*)\s*([A-Z][A-Za-z0-9()]*)", t)]
    left, right = side(m[1]), side(m[2])
    if any(not atoms(x) for _, x in left + right):
        return None
    total = lambda s: {k: sum(n * atoms(x).get(k, 0) for n, x in s) for k in {k for _, x in s for k in atoms(x)}}
    if total(left) != total(right):
        return say("**That equation isn't balanced** yet, so I can't use it", "Ask me: *Balance %s = %s*" % (" + ".join(x for _, x in left), " + ".join(x for _, x in right)))
    rest = q[:m.start()] + " " + q[m.end():]
    have = {}
    for n, x in left:
        a = re.search(N + r"\s*(g|grams?|mol|moles?)\s+(?:of\s+)?%s(?![A-Za-z0-9])" % re.escape(x), rest)
        if a:
            have[x] = f(a[1]) / (sum(MASS[k] * v for k, v in atoms(x).items()) if a[2][0] == "g" else 1)
    if not have or has(q, r"\blimiting\b") and len(have) < 2:
        return None
    runs = {x: have[x] / n for n, x in left if x in have}
    low = min(runs, key=runs.get)
    mass = lambda x: sum(MASS[k] * v for k, v in atoms(x).items())
    out = ", ".join("**%s g of %s**" % (g(runs[low] * n * mass(x)), x.translate(DOWN)) for n, x in right)
    left_over = ["%s g of %s is left over" % (g((have[x] - runs[low] * n) * mass(x)), x.translate(DOWN)) for n, x in left if x in have and x != low and have[x] - runs[low] * n > 1e-9]
    return say(("**%s runs out first**. " % low.translate(DOWN) if len(have) > 1 else "") + "You get at most %s" % out, *("%s: %s mol \u00f7 %d = %s" % (x.translate(DOWN), g(have[x], 4), n, g(runs[x], 4)) for n, x in left if x in have), *left_over)


LIVES = {"carbon-14": (5730, "years"), "carbon 14": (5730, "years"), "c-14": (5730, "years"), "radiocarbon": (5730, "years"), "potassium-40": (1.248e9, "years"), "uranium-238": (4.468e9, "years"), "uranium-235": (7.04e8, "years"), "iodine-131": (8.02, "days"), "cesium-137": (30.05, "years"), "cobalt-60": (5.27, "years"), "tritium": (12.32, "years"), "radium-226": (1600, "years"), "technetium-99m": (6.01, "hours"), "radon-222": (3.82, "days")}


def dating(q):
    k = next((k for k in LIVES if has(q, r"\b%s\b" % k)), None)
    m = re.search(N + r"\s*(?:%|percent)", q)
    if not k:
        return None
    t, u = LIVES[k]
    if m and has(q, r"\bhow old\b|\bage\b|\bhow long\b|\bleft\b") and 0 < f(m[1]) < 100:
        n = -math.log2(f(m[1]) / 100)
        x = t * n
        return say("About **%s %s**" % ("{:,.0f}".format(round(x, 2 - math.floor(math.log10(x)))) if 100 <= x < 1e7 else big(x), u), "%s half-lives \u00d7 %s %s" % (g(n), big(t, 4), u), *(["Carbon-14 only works up to about 50,000 years"] if t == 5730 and x > 40000 else []))
    if has(q, r"\bhalf[ -]?life\b") and not re.search(r"\bafter\b|%", q):
        return say("**%s %s**" % ("{:,.0f}".format(t) if 100 <= t < 1e6 else big(t, 4), u), "After that, half of it has turned into something else")


ORDER = "1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p 6s 4f 5d 6p 7s 5f 6d 7p".split()
ODD = {24: "[Ar] 3d5 4s1", 29: "[Ar] 3d10 4s1", 41: "[Kr] 4d4 5s1", 42: "[Kr] 4d5 5s1", 44: "[Kr] 4d7 5s1", 45: "[Kr] 4d8 5s1", 46: "[Kr] 4d10", 47: "[Kr] 4d10 5s1", 57: "[Xe] 5d1 6s2", 58: "[Xe] 4f1 5d1 6s2", 64: "[Xe] 4f7 5d1 6s2", 78: "[Xe] 4f14 5d9 6s1", 79: "[Xe] 4f14 5d10 6s1"}
UP = str.maketrans("0123456789+-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b")


def element(t):
    import tables
    t = t.strip()
    return tables.BY_NAME.get(t.lower()) or tables.BY_SYMBOL.get(t)


def shells(q):
    m = re.search(r"\belectron (?:configuration|config|arrangement)\s+(?:of|for)\s+(?:an?\s+|the\s+)?([A-Za-z]+)", q, I) or re.search(r"\b([A-Za-z]+)(?:'s)?\s+electron (?:configuration|config)\b", q, I)
    e = m and element(m[1])
    if not e or e[0] > 88 and e[0] not in ODD:
        return None
    import tables
    z, name = e[0], e[2]
    nice = lambda t: re.sub(r"([spdf])(\d+)", lambda x: x[1] + x[2].translate(UP), t)
    core = max((c for c in (2, 10, 18, 36, 54, 86) if c < z), default=0)
    if z in ODD:
        return say("%s: **%s**" % (name, nice(ODD[z])), "It breaks the usual order, because a full or half-full d shell is more stable" if z in (24, 29, 42, 47, 79) else "It breaks the usual order")
    left, out, start = z, [], 0
    for o in ORDER:
        k = min(left, {"s": 2, "p": 6, "d": 10, "f": 14}[o[1]])
        if k:
            out.append((o, k))
        left -= k
    full = " ".join("%s%d" % x for x in out)
    if core:
        n = 0
        while n < core:
            n += out[start][1]
            start += 1
    short = ("[%s] " % tables.BY_NUMBER[core][1] if core else "") + " ".join("%s%d" % x for x in out[start:])
    top = max(int(o[0]) for o, _ in out)
    return say("%s: **%s**" % (name, nice(short)), *(["In full: %s" % nice(full)] if core else []), "%d electrons, with %d in the outer shell" % (z, sum(k for o, k in out if int(o[0]) == top)))


def particles(q):
    if not has(q, r"\bprotons?\b|\bneutrons?\b") or not has(q, r"\bhow many\b|\bprotons,? (?:and )?neutrons\b|\bnumber of\b"):
        return None
    m = re.search(r"\b([A-Za-z]+)[- ](\d{1,3})\b(\s*\d?[+-](?!\w))?", q)
    e = m and element(m[1])
    a = int(m[2]) if e else None
    if not e:
        e = next((x for x in (element(w) for w in re.findall(r"[A-Za-z]+", re.sub(r"\b(?:in|and|an?|of|how|many|the|I|does|have|has|are|atom)\b", " ", q))) if x), None)
        if not e or e[1] not in MASS:
            return None
    z = e[0]
    common = a is None
    a = a or round(MASS[e[1]])
    if a < z:
        return None
    c = re.search(r"(\d?)([+-])(?!\w)", q[m.end(2):] if m and not common else q)
    charge = (int(c[1] or 1) * (1 if c[2] == "+" else -1)) if c else 0
    return say("%s-%d has **%d protons, %d neutrons and %d electrons**" % (e[2], a, z, a - z, z - charge), "Protons: the atomic number", "Neutrons: %d \u2212 %d" % (a, z), "Electrons: %s" % ("the same as protons, because it has no charge" if not charge else "%d %s, because of the charge" % (abs(charge), "fewer" if charge > 0 else "more")), *(["I used the usual mass, rounded: %s" % g(MASS[e[1]], 4)] if common else []))


EN = dict(H=2.20, Li=0.98, Be=1.57, B=2.04, C=2.55, N=3.04, O=3.44, F=3.98, Na=0.93, Mg=1.31, Al=1.61, Si=1.90, P=2.19, S=2.58, Cl=3.16, K=0.82, Ca=1.00, Ti=1.54, Cr=1.66, Mn=1.55, Fe=1.83, Co=1.88, Ni=1.91, Cu=1.90, Zn=1.65, Br=2.96, Rb=0.82, Sr=0.95, Ag=1.93, Sn=1.96, I=2.66, Cs=0.79, Ba=0.89, Au=2.54, Pb=2.33)
METAL = set("Li Be Na Mg Al K Ca Ti Cr Mn Fe Co Ni Cu Zn Rb Sr Ag Sn Cs Ba Au Pb".split())


POLAR = {"H2O": "bent, so the pulls don't cancel out", "NH3": "a pyramid, so the pulls don't cancel out", "HCl": "straight, with one end stronger", "HF": "straight, with one end stronger", "HBr": "straight, with one end stronger", "CO": "straight, with one end stronger", "SO2": "bent, so the pulls don't cancel out", "H2S": "bent, so the pulls don't cancel out", "CHCl3": "not even: 3 Cl and 1 H"}
EVEN = {"CO2": "straight, so the pulls cancel out", "CH4": "even on all sides, so the pulls cancel out", "CCl4": "even on all sides, so the pulls cancel out", "BF3": "a flat triangle, so the pulls cancel out", "SF6": "even on all sides, so the pulls cancel out", "SO3": "a flat triangle, so the pulls cancel out"}


def bond(q):
    if not has(q, r"\bionic\b|\bcovalent\b|\bpolar\b|\btype of bond\b|\belectronegativ"):
        return None
    x = formula(q) or (lambda m: m and (m[1] + m[2], {m[1]: 1, m[2]: 1}, 0))(re.search(r"\b([A-Z][a-z]?)\s*(?:-|and)\s*([A-Z][a-z]?)\b", q))
    if not x or len(x[1]) not in (1, 2) or any(k not in EN for k in x[1]):
        return None
    if x[0] in {**POLAR, **EVEN} and has(q, r"\bpolar\b") and not has(q, r"\bbonds?\b|\bionic\b|\bcovalent\b"):
        yes = x[0] in POLAR
        return say("**%s**: %s is a%s molecule" % ("Yes" if yes else "No", x[0].translate(DOWN), " polar" if yes else " nonpolar"), "Its shape is %s" % (POLAR if yes else EVEN)[x[0]], "Like mixes with like, so it %s" % ("goes well with water" if yes else "doesn't mix well with water"))
    k = list(x[1])
    if len(k) == 1:
        return say("**Covalent**, and not polar", "Both atoms are the same, so they share evenly") if x[1][k[0]] > 1 and k[0] not in METAL else None
    a, b = k
    d = abs(EN[a] - EN[b])
    mix = (a in METAL) != (b in METAL)
    kind = "Ionic" if d >= 1.7 and mix or mix and d >= 1.5 else "Polar covalent" if d >= 0.4 else "Covalent, and almost not polar"
    return say("**%s**" % kind, "Electronegativity: %s %s, %s %s, so they differ by %s" % (a, g(EN[a]), b, g(EN[b]), g(d) if d else "0"), "A metal with a nonmetal" if mix else "Two nonmetals share electrons" if not {a, b} & METAL else "Two metals", *(["A polar bond doesn't always make a polar molecule: the shape matters too"] if kind.startswith("Polar") and has(q, r"\bpolar\b") else []), *(["It's on the edge, so it's a bit of both"] if 1.4 <= d <= 1.8 else []))


FLAME = {"lithium": "crimson red", "sodium": "bright yellow-orange", "potassium": "lilac", "calcium": "orange-red", "strontium": "red", "barium": "pale green", "copper": "blue-green", "boron": "bright green", "lead": "pale blue", "cesium": "blue-violet", "rubidium": "red-violet", "zinc": "bluish green"}


def flame(q):
    if not has(q, r"\bflame\b|\bfireworks?\b") or not has(q, r"\bcolou?rs?\b|\btest\b|\bwhat makes\b"):
        return None
    k = next((k for k in FLAME if has(q, r"\b%s\b" % k)), None)
    if k:
        return say("%s burns **%s**" % (k.capitalize(), FLAME[k]), "The heat lifts its electrons up, and they give off that color when they fall back")
    c = re.search(r"\b(red|green|blue|yellow|orange|lilac|purple|violet)\b", q, I)
    if c:
        w = {"purple": "lilac|violet", "violet": "violet|lilac"}.get(c[1].lower(), c[1].lower())
        got = ["%s (%s)" % (n, v) for n, v in FLAME.items() if re.search(w, v)]
        return say("It could be **%s**" % " or ".join(got), "Sodium's yellow is so strong that it can hide the others: look through blue glass") if got else None


def oxidation(q):
    if not has(q, r"\boxidation (?:numbers?|states?)\b"):
        return None
    m = re.search(r"(?<![\w(])((?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*)+)(?:\^?\s*(\d?)([+-]))?(?!\w)", re.sub(r"\boxidation\b|^\s*\w+|\bof\s+[A-Z][a-z]?\s+(?=in\b)", "", q))
    a = m and atoms(m[1])
    if not a:
        return None
    charge = int(m[2] or 1) * (1 if m[3] == "+" else -1) if m[3] else 0
    if len(a) == 1:
        k = next(iter(a))
        return say("%s is **%s**" % (k, "0" if not charge else "%+d" % (charge // a[k])), "An element by itself is 0" if not charge else "The charge of the ion")
    known = {}
    for k in a:
        if k in ("Li", "Na", "K", "Rb", "Cs", "Ag"):
            known[k] = 1
        elif k in ("Be", "Mg", "Ca", "Sr", "Ba", "Zn"):
            known[k] = 2
        elif k in ("Al", "B"):
            known[k] = 3
        elif k == "F":
            known[k] = -1
    if "H" in a:
        known["H"] = -1 if len(a) == 2 and known.get(next(k for k in a if k != "H"), 0) > 0 else 1
    if "O" in a:
        known["O"] = -2 if "F" not in a else None
        if a.get("O") == 2 and set(a) <= {"H", "O", "Na", "K", "Li"} and a.get("H", a.get("Na", a.get("K", a.get("Li")))) == 2:
            known["O"] = -1
        known = {k: v for k, v in known.items() if v is not None}
    left = [k for k in a if k not in known]
    if len(left) > 1:
        for k in ("Cl", "Br", "I"):
            if k in left and "O" not in a and len(left) == 2:
                known[k] = -1
                left.remove(k)
                break
    if len(left) == 1:
        v = Fraction(charge - sum(known[k] * a[k] for k in known), a[left[0]])
        known[left[0]] = v
    elif left or sum(known[k] * a[k] for k in a) != charge:
        return None
    show = lambda v: "%+d" % v if Fraction(v).denominator == 1 and v else "0" if not v else "%s%s (on average)" % ("+" if v > 0 else "", v)
    return say("In %s: %s" % (m[1].translate(DOWN), ", ".join("**%s %s**" % (k, show(known[k])) for k in a)), "They have to add up to %s: %s" % ("%+d" % charge if charge else "0", " ".join("%s%d\u00d7(%s)" % ("+ " if i else "", a[k], show(known[k])) for i, k in enumerate(a))))


# ---------------------------------------------------------------- biology
def hardy(q):
    if not has(q, r"\bhardy[- ]?weinberg\b|\ballele frequenc|\bcarriers?\b"):
        return None
    m = re.search(r"\bq(\^?2|\u00b2)?\s*(?:=|is)\s*(\d*\.\d+)", q, I)
    s = re.search(r"\b1\s+(?:in|out of)\s+(\d[\d,]*)\b", q)
    p = re.search(N + r"\s*%\s*(?:of\b.{0,40})?\b(?:have|show|are|recessive|affected|sick)", q, I)
    q2 = float(m[2]) ** (1 if m[1] else 2) if m else 1 / f(s[1]) if s else f(p[1]) / 100 if p else None
    if not q2 or not 0 < q2 < 1:
        return None
    b = math.sqrt(q2)
    a = 1 - b
    return say("p = **%s** and q = **%s**, so **%s%% are carriers** (2pq)" % (g(a), g(b), g(200 * a * b)), "q = \u221a%s, and p = 1 \u2212 q" % g(q2), "AA: %s%%, Aa: %s%%, aa: %s%%" % (g(100 * a * a), g(200 * a * b), g(100 * q2)), "That's if nobody chooses, moves or has an advantage")


CHI = {1: (3.841, 6.635), 2: (5.991, 9.210), 3: (7.815, 11.345), 4: (9.488, 13.277), 5: (11.070, 15.086), 6: (12.592, 16.812), 7: (14.067, 18.475), 8: (15.507, 20.090)}


def chi(q):
    if not has(q, r"\bchi[- ]?squared?\b|\u03c7"):
        return None
    r = re.search(r"\b(\d+(?::\d+)+)\b", q)
    rest = q.replace(r[1], " ") if r else q
    o = re.search(r"\bobserved\b\D*((?:\d+(?:\.\d+)?[\s,and]+)+\d+(?:\.\d+)?)", rest, I) or (re.search(r"((?:\d+(?:\.\d+)?(?:\s*,\s*|\s+and\s+|\s+))+\d+(?:\.\d+)?)", rest) if r else None)
    if not o:
        return None
    ob = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", o[1])]
    e = re.search(r"\bexpected\b\D*((?:\d+(?:\.\d+)?[\s,and]+)+\d+(?:\.\d+)?)", rest, I)
    ex = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", e[1])] if e else [int(x) * sum(ob) / sum(map(int, r[1].split(":"))) for x in r[1].split(":")] if r else [sum(ob) / len(ob)] * len(ob)
    if len(ob) != len(ex) or len(ob) - 1 not in CHI or min(ex) <= 0:
        return None
    x, df = sum((a - b) ** 2 / b for a, b in zip(ob, ex)), len(ob) - 1
    fits = x <= CHI[df][0]
    return say("\u03c7\u00b2 = **%s**, so it **%s** what you expected" % (g(x, 4) if x else "0", "fits" if fits else "doesn't fit"), "Expected: %s" % ", ".join(g(b, 4) for b in ex), "Added up: (observed \u2212 expected)\u00b2 \u00f7 expected", "With %d degree%s of freedom, the limit is %s (p = 0.05)" % (df, "" if df == 1 else "s", g(CHI[df][0], 4)), *(["It's even over %s, so p is under 0.01" % g(CHI[df][1], 4)] if x > CHI[df][1] else []), *(["Some expected numbers are under 5, so don't trust it too much"] if min(ex) < 5 else []))


def microscope(q):
    if not has(q, r"\bmagnif|\bmicroscope\b"):
        return None
    m = [f(x) for x in re.findall(N + r"\s*[x\u00d7](?!\s*\d)", q)]
    if len(m) == 2 and has(q, r"\beyepiece\b|\bobjective\b|\bocular\b|\blens"):
        return say("**%s times**" % g(m[0] * m[1], 4), "%s \u00d7 %s" % (g(m[0]), g(m[1])))
    um = {"mm": 1000, "cm": 1e4, "um": 1, "\u00b5m": 1, "\u03bcm": 1, "micrometers": 1, "microns": 1, "nm": 0.001}
    s = [num(a) * um[u] for a, u in re.findall(SN + r"\s*(mm|cm|um|\u00b5m|\u03bcm|micrometers|microns|nm)\b", q)]
    if len(s) == 2 and has(q, r"\bmagnification\b") and min(s) > 0:
        return say("**%s times**" % g(max(s) / min(s), 4), "Picture size \u00f7 real size, both in \u00b5m: %s \u00f7 %s" % (g(max(s), 5), g(min(s))))
    if len(s) == 1 and len(m) == 1 and has(q, r"\bactual\b|\breal\b") and m[0]:
        return say("It's really **%s \u00b5m** (%s mm)" % (g(s[0] / m[0]), big(s[0] / m[0] / 1000)), "Picture size \u00f7 magnification: %s \u00b5m \u00f7 %s" % (g(s[0], 5), g(m[0], 4)))


def growth(q):
    if not has(q, r"\bbacteria\b|\bcells?\b|\byeast\b|\bpopulation\b") or not has(q, r"\bdoubl"):
        return None
    U = {"min": 1, "minute": 1, "hour": 60, "day": 1440, "year": 525960}
    d = re.search(r"\bdoubl\w*\s+(?:time\s+(?:is|of)\s+|every\s+|in\s+|each\s+)(\d+(?:\.\d+)?)?\s*(min(?:ute)?|hour|day|year)s?\b", q, I)
    t = re.search(r"\b(?:after|in|for)\s+(\d+(?:\.\d+)?)\s*(min(?:ute)?|hour|day|year)s?\b", q[:d.start()] + " . " + q[d.end():], I) if d else None
    n = re.search(r"\b(\d[\d,]*)\s+(?:\w+\s+)?(?:bacteria|cells?|yeast|people)", q, I)
    if not d or not t:
        return None
    k = float(t[1]) * U[t[2].lower()] / (float(d[1] or 1) * U[d[2].lower()])
    s = f(n[1]) if n else 1
    if k > 900:
        return None
    x = s * 2 ** k
    return say("**%s**" % ("{:,.0f}".format(x) if x < 1e9 else big(x)), "It doubles %s times" % g(k), "%s \u00d7 2^%s" % (g(s, 6), g(k)), "In real life it slows down when food and space run out")


def strand(q):
    m = re.search(r"\b([ACGT]{4,200})\b", q)
    if not m or not has(q, r"\bgc content\b|\bmelting temp|\breverse complement\b|\btm\b|\bprimer\b"):
        return None
    s = m[1]
    gc = s.count("G") + s.count("C")
    tm = 2 * (len(s) - gc) + 4 * gc if len(s) < 14 else 64.9 + 41 * (gc - 16.4) / len(s)
    return say("GC content **%s%%**, melting at about **%s \u00b0C**" % (g(100 * gc / len(s)) if gc else "0", g(tm)), "%d of %d letters are G or C" % (gc, len(s)), "Reverse complement: `%s`" % s[::-1].translate(str.maketrans("ACGT", "TGCA")), "The temperature is an estimate. Real primer tools also look at the salt")


# ---------------------------------------------------------------- physics
def falling(q):
    if not has(q, r"\b(?:fall|falls|falling|drop|dropped|drops|free ?fall)\b") or has(q, r"\bvolts?\b|\bvoltage\b|\bfall (?:asleep|in love)\b|\bprice\b|\bpicture\b|\bautumn\b"):
        return None
    t, h = unit(q, {k: SEC[k] for k in ("s", "seconds", "second", "sec")}), unit(q, LEN)
    if t and not h and has(q, r"\bhow (?:far|fast|high|deep)\b|\bdistance\b|\bspeed\b"):
        return say("It falls **%s m** (%s ft), and then goes **%s m/s**" % (g(G0 * t * t / 2), g(G0 * t * t / 2 / 0.3048), g(G0 * t)), "d = \u00bdgt\u00b2 = \u00bd \u00d7 9.81 \u00d7 %s\u00b2" % g(t), "v = gt", "Without air. Light things fall slower")
    if h and not t and has(q, r"\bhow (?:long|fast)\b|\btime\b|\bspeed\b|\bhit"):
        t = math.sqrt(2 * h / G0)
        return say("It takes **%s seconds**, and hits at **%s m/s** (%s mph)" % (g(t), g(G0 * t), g(G0 * t / 0.44704)), "t = \u221a(2h \u00f7 g) = \u221a(2 \u00d7 %s \u00f7 9.81)" % g(h), "v = \u221a(2gh)", "Without air")


def projectile(q):
    v, a, h = unit(q, VEL), re.search(N + r"\s*(?:\u00b0|degrees?|deg)", q), unit(q, {k: x for k, x in LEN.items() if k not in ("in",)})
    if not v or not a or not has(q, r"\b(?:projectile|launch\w*|thrown?|throws?|range|kick\w*|cannon|catapult|shot|shoot|fired?)\b") or not 0 <= f(a[1]) <= 90:
        return None
    r = math.radians(f(a[1]))
    x, y, h = v * math.cos(r), v * math.sin(r), h or 0
    t = (y + math.sqrt(y * y + 2 * G0 * h)) / G0
    return say("It lands **%s m** away, after **%s s**, and goes **%s m** high" % (g(x * t) if x * t > 1e-9 else "0", g(t), g(h + y * y / (2 * G0))), "Sideways: %s \u00d7 cos %s\u00b0 = %s m/s" % (g(v), g(f(a[1])) , g(x) if x > 1e-9 else "0"), "Up: %s \u00d7 sin %s\u00b0 = %s m/s" % (g(v), g(f(a[1])), g(y)), "Without air%s" % (", from %s m up" % g(h) if h else ". On flat ground, 45\u00b0 goes the farthest"))


def momentum(q):
    ms, vs = [num(a) * KG[u] for a, u in re.findall(SN + r"\s*(kg|g|lbs?|tons?|t)\b(?!/)", q) if u in KG], [num(a) * VEL[u] for a, u in re.findall(SN + r"\s*(m/s|km/h|mph)", q)]
    if len(ms) == 1 and len(vs) == 1 and has(q, r"\bmomentum\b"):
        return say("**%s kg\u00b7m/s**" % g(ms[0] * abs(vs[0])), "p = mv = %s \u00d7 %s" % (g(ms[0]), g(abs(vs[0]))))
    if len(ms) == 2 and len(vs) in (1, 2) and has(q, r"\bstick(?:s)?\b|\bstuck\b|\binelastic\b|\bjoin(?:ed)? together\b|\belastic\b") and has(q, r"\bcolli|\bhits?\b|\bcrash|\bstick"):
        v2 = vs[1] if len(vs) == 2 else 0
        if len(vs) == 1 and not has(q, r"\b(?:still|rest|not moving|stationary|parked)\b"):
            return None
        if has(q, r"(?<!in)\belastic"):
            a = ((ms[0] - ms[1]) * vs[0] + 2 * ms[1] * v2) / sum(ms)
            b = ((ms[1] - ms[0]) * v2 + 2 * ms[0] * vs[0]) / sum(ms)
            return say("The first goes **%s m/s**, and the second **%s m/s**" % (big(a), big(b)), "Momentum and energy both stay the same", "Minus means backwards")
        v = (ms[0] * vs[0] + ms[1] * v2) / sum(ms)
        e = (ms[0] * vs[0] ** 2 + ms[1] * v2 ** 2 - sum(ms) * v * v) / 2
        return say("Together they go **%s m/s**" % big(v), "Momentum stays the same: (%s \u00d7 %s + %s \u00d7 %s) \u00f7 %s" % (g(ms[0]), big(vs[0]), g(ms[1]), big(v2) if v2 else "0", g(sum(ms))), "%s J turned into heat, sound and dents" % g(e))


def spring(q):
    if not has(q, r"\bspring\b"):
        return None
    k = re.search(r"\bk\s*(?:=|is|of)?\s*" + N, q) or re.search(N + r"\s*N/m\b", q)
    x = re.search(r"\bx\s*(?:=|is)\s*" + N + r"\s*(cm|mm|m)?\b", q) or re.search(N + r"\s*(cm|mm|m)\b(?!/)", re.sub(N + r"\s*N/m\b", " ", q))
    if k and x and f(k[1]):
        k, x = f(k[1]), f(x[1]) * {"cm": 0.01, "mm": 0.001}.get(x[2], 1)
        return say("The force is **%s N**, and it holds **%s J**" % (g(k * x), g(k * x * x / 2)), "F = kx = %s \u00d7 %s m" % (g(k), g(x)), "E = \u00bdkx\u00b2")
    n, m = re.search(N + r"\s*N\b(?!/)", q), unit(q, KG)
    if x and (n or m) and has(q, r"\bconstant\b|\bwhat(?:'s| is) k\b"):
        x = f(x[1]) * {"cm": 0.01, "mm": 0.001}.get(x[2], 1)
        w = f(n[1]) if n else m * G0
        return say("k = **%s N/m**" % g(w / x), "k = F \u00f7 x = %s N \u00f7 %s m" % (g(w), g(x)))


def pendulum(q):
    if not has(q, r"\bpendulum\b"):
        return None
    m, t = unit(q, LEN), unit(q, SEC)
    if m and has(q, r"\bperiod\b|\bhow long\b|\bswing"):
        return say("One swing there and back takes **%s s**" % g(2 * math.pi * math.sqrt(m / G0)), "T = 2\u03c0\u221a(L \u00f7 g) = 2\u03c0\u221a(%s \u00f7 9.81)" % g(m), "The weight doesn't matter. It's right for small swings")
    if t and has(q, r"\blength\b|\bhow long\b"):
        return say("It has to be **%s m** long" % g(G0 * (t / 2 / math.pi) ** 2), "L = g \u00d7 (T \u00f7 2\u03c0)\u00b2")


HZ = {"Hz": 1, "hz": 1, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9, "THz": 1e12}


def wave(q):
    if not has(q, r"\bwavelength\b|\bfrequency\b") or has(q, r"\bdoppler\b|\bcutoff\b|\bfilter\b|\bphoton\b|\bpwm\b"):
        return None
    h, l = unit(q, HZ), unit(q, {**{k: LEN[k] for k in ("m", "cm", "mm", "km", "meters")}, "nm": 1e-9, "um": 1e-6, "\u00b5m": 1e-6, "\u03bcm": 1e-6})
    if (h is None) == (l is None):
        return None
    sound = has(q, r"\bsound\b|\bnote\b|\bspeaker\b|\bmusic|\bultrasonic\b|\bin air\b|\btone\b")
    if not sound and not has(q, r"\bradio\b|\blight\b|\bwi-?fi\b|\bmicrowave|\blaser\b|\bantenna\b|\bbluetooth\b|\bx-?ray|\binfrared\b") and not (h and h >= 1e6 or l and l < 1e-4):
        return None
    c, name = (SOUND, "343 m/s, the speed of sound") if sound else (C, "299,792,458 m/s, the speed of light")
    if h:
        x = c / h
        return say("The wavelength is **%s**" % ("%s m" % g(x) if 1 <= x < 1e4 else "%s cm" % g(x * 100) if 0.01 <= x < 1 else "%s mm" % g(x * 1000) if 1e-3 <= x < 0.01 else "%s nm" % g(x * 1e9) if 1e-9 < x < 1e-5 else "%s m" % big(x)), "\u03bb = v \u00f7 f, with %s" % name, *(["A quarter-wave antenna is %s cm" % g(x * 25)] if not sound and 0.05 < x < 50 else []))
    x = c / l
    p = next((n, v) for n, v in (("THz", 1e12), ("GHz", 1e9), ("MHz", 1e6), ("kHz", 1e3), ("Hz", 0)) if x >= v)
    return say("The frequency is **%s %s**" % (g(x / (p[1] or 1)), p[0]), "f = v \u00f7 \u03bb, with %s" % name)


def photon(q):
    if not has(q, r"\bphotons?\b"):
        return None
    l, h, e = unit(q, {"nm": 1e-9, "um": 1e-6, "\u00b5m": 1e-6, "pm": 1e-12}), unit(q, HZ), re.search(N + r"\s*eV\b", q)
    if e and has(q, r"\bwavelength\b") and f(e[1]):
        return say("**%s nm**" % g(1239.842 / f(e[1]), 4), "\u03bb = hc \u00f7 E = 1239.8 \u00f7 %s eV" % g(f(e[1])))
    if not l and not h or not has(q, r"\benergy\b|\beV\b"):
        return None
    j = H * (h or C / l)
    return say("**%s eV**, which is %s J" % (g(j / 1.602176634e-19), big(j)), "E = h \u00d7 f" if h else "E = hc \u00f7 \u03bb")


def lens(q):
    if not has(q, r"\blens\b|\bmirror\b|\bfocal\b"):
        return None
    U = r"\s*(cm|mm|m)\b"
    fo = re.search(r"\bfocal(?: length)?\s*(?:of|is|=)?\s*" + N + U, q, I) or re.search(N + U + r"\s*(?:focal|lens)", q, I)
    ob = re.search(r"\bobject\s*(?:distance\s*)?(?:is|at|of|=|placed)?\s*(?:at\s*)?" + N + U, q, I) or re.search(N + U + r"\s*(?:from|in front of|away from)", q, I)
    if not fo or not ob or fo[2] != ob[2] or fo.start(1) == ob.start(1):
        return None
    a, d, u = f(fo[1]), f(ob[1]), fo[2]
    if has(q, r"\bdiverging\b|\bconcave lens\b|\bconvex mirror\b"):
        a = -a
    if a == d:
        return say("**No picture forms**: the light comes out in straight, parallel lines", "The object is exactly at the focal point")
    i = 1 / (1 / a - 1 / d)
    m = -i / d
    return say("The picture is **%s %s** %s, **%s times** the size" % (g(abs(i)), u, "on the other side" if i > 0 and not has(q, r"\bmirror\b") else "in front of the mirror" if i > 0 else "on the same side as the object" if not has(q, r"\bmirror\b") else "behind the mirror", g(abs(m))), "1/f = 1/do + 1/di, so 1/di = 1/%s \u2212 1/%s" % (g(a) if a > 0 else "(-%s)" % g(-a), g(d)), "It's real and upside down" if i > 0 else "It's virtual (you can't put it on a screen) and the right way up")


def doppler(q):
    h, v = unit(q, HZ), unit(q, VEL)
    if not has(q, r"\bdoppler\b|\bsiren\b") or not h or not v or v >= SOUND:
        return None
    a, b = h * SOUND / (SOUND - v), h * SOUND / (SOUND + v)
    return say("You hear **%s Hz** coming at you, and **%s Hz** going away" % (g(a, 4), g(b, 4)), "f \u00d7 343 \u00f7 (343 \u2212 v), and + when it goes away", "v = %s m/s" % g(v))


FLOAT = {"wood": 0.6, "ice": 0.917, "aluminum": 2.70, "steel": 7.85, "iron": 7.87, "copper": 8.96, "gold": 19.3, "lead": 11.34, "pla": 1.24, "petg": 1.27, "abs": 1.04, "glass": 2.5, "cork": 0.24, "rubber": 1.2}


def density(q):
    if not has(q, r"\bdensity\b|\bfloats?\b|\bsink\b") or has(q, r"\bfloat(?:ing)?[ -]point\b|\bint\b|\bvariable\b|\bin c\+\+"):
        return None
    m, v = unit(q, KG), unit(q, VOL)
    box = re.search(N + r"\s*(?:cm)?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(?:cm)?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(cm|mm|m)\b", q)
    if box and v is None:
        v = f(box[1]) * f(box[2]) * f(box[3]) * {"cm": 1e-3, "mm": 1e-6, "m": 1000}[box[4]]
    if not m or not v:
        k = next((k for k in FLOAT if has(q, r"\b%s\b" % k)), None)
        if k and has(q, r"\bfloat|\bsink"):
            return say("%s **%s** in water" % (k.upper() if len(k) < 5 and k in ("pla", "petg", "abs") else k.capitalize(), "floats" if FLOAT[k] < 1 else "sinks"), "It's about %s g/cm\u00b3, and water is 1" % g(FLOAT[k]), *(["A boat of it can still float, because of the air inside"] if FLOAT[k] > 1 else []))
        return None
    r = m / v
    return say("**%s g/cm\u00b3**, so it **%s**" % (g(r), "floats in water" if r < 0.995 else "sinks in water" if r > 1.005 else "just hangs in water"), "%s g \u00f7 %s cm\u00b3" % (g(m * 1000, 4), g(v * 1000, 4)), *(["%d%% of it is under the water" % round(r * 100)] if r < 0.995 else []))


def underwater(q):
    d = unit(q, LEN)
    if not d or not has(q, r"\bpressure\b") or not has(q, r"\bunder ?water\b|\bdeep\b|\bdepth\b|\bocean\b|\bdiv(?:e|ing)\b"):
        return None
    rho = 1025 if has(q, r"\bocean\b|\bsea\b|\bsalt") else 1000
    p = rho * G0 * d
    return say("**%s kPa** from the water, and **%s kPa** with the air (%s atm)" % (g(p / 1000), g(p / 1000 + 101.325), g(p / 101325 + 1)), "P = \u03c1gh = %d \u00d7 9.81 \u00d7 %s" % (rho, g(d)), "On a 10 \u00d7 10 cm window that pushes like %s kg" % g(p * 0.01 / G0))


def buoyancy(q):
    v = unit(q, VOL)
    if not v or not has(q, r"\bbuoyan|\bupthrust\b|\bhow much can .* (?:hold|carry|lift)\b") or has(q, r"\bhelium\b"):
        return None
    rho = 1.025 if has(q, r"\bocean\b|\bsea\b|\bsalt") else 1.0
    return say("The water pushes up with **%s N**, enough to hold **%s kg**" % (g(rho * v * G0), g(rho * v)), "F = \u03c1gV = %s kg/L \u00d7 9.81 \u00d7 %s L" % (g(rho, 4), g(v)), "That includes the weight of the thing itself")


def decibels(q):
    d = [f(x) for x in re.findall(N + r"\s*(?:dB|decibels?)\b", q, I)]
    if not d or has(q, r"\bgain\b|\bantenna\b|\bamplifier\b"):
        return None
    dist = re.search(r"\bat\s+" + N + r"\s*(m|ft|feet)\b.*?\b(?:at|from)\s+" + N + r"\s*(m|ft|feet)\b", q)
    if len(d) == 1 and dist and f(dist[1]) and f(dist[3]):
        x = d[0] - 20 * math.log10(f(dist[3]) / f(dist[1]))
        return say("About **%s dB**" % g(x), "%s \u2212 20 \u00d7 log10(%s \u00f7 %s)" % (g(d[0]), g(f(dist[3])), g(f(dist[1]))), "Outside, twice as far is 6 dB quieter. In a room, walls send some back")
    k = re.search(r"\b(\d+|two|three)\s+(?:\w+\s+){0,2}?(?:speakers|machines|sounds|motors|fans)\b", q, I)
    if len(d) == 1 and k:
        n = {"two": 2, "three": 3}.get(k[1].lower()) or int(k[1])
        return say("Together **%s dB**" % g(d[0] + 10 * math.log10(n)), "%s + 10 \u00d7 log10(%d)" % (g(d[0]), n), "Twice the sound is only 3 dB more") if n > 1 else None
    if len(d) == 2 and has(q, r"\btogether\b|\bcombined?\b|\badd|\bplus\b|\band\b.*\btotal\b"):
        return say("Together **%s dB**" % g(10 * math.log10(sum(10 ** (x / 10) for x in d))), "Decibels don't just add up: 10 \u00d7 log10(10^%s + 10^%s)" % (g(d[0] / 10), g(d[1] / 10)))
    if len(d) == 2 and has(q, r"\blouder\b|\bquieter\b|\bthan\b"):
        x = abs(d[0] - d[1])
        return say("**%s times** the power, and it sounds about **%s times** as loud" % (g(10 ** (x / 10)), g(2 ** (x / 10))), "%s dB more. 10 dB more is 10 times the power, but sounds only twice as loud" % g(x))


def lightning(q):
    t = unit(q, {k: SEC[k] for k in ("s", "seconds", "second", "sec")})
    if t and has(q, r"\bthunder\b|\blightning\b"):
        return say("It's about **%s km** away (%s miles)" % (g(t * SOUND / 1000), g(t * SOUND / 1609.344)), "%s s \u00d7 343 m/s, because light gets to you right away" % g(t), *(["**That's close enough to hit you.** Go inside, and stay there 30 minutes after the last thunder"] if t <= 30 else []))


def slope(q):
    m, a, mu = unit(q, KG), re.search(N + r"\s*(?:\u00b0|degrees?)", q), re.search(r"\b(?:friction|coefficient|\u03bc|mu)\D{0,25}(0?\.\d+|1(?:\.\d+)?)\b", q, I)
    if not has(q, r"\bfriction\b|\bramp\b|\bincline|\bslope\b") or not m or not (a or mu):
        return None
    if not a:
        return say("Friction can hold **%s N**" % g(f(mu[1]) * m * G0), "F = \u03bcmg = %s \u00d7 %s \u00d7 9.81" % (g(f(mu[1])), g(m)))
    r = math.radians(f(a[1]))
    down = m * G0 * math.sin(r)
    if not mu:
        return say("It pulls down the slope with **%s N**" % g(down), "F = mg sin(%s\u00b0)" % g(f(a[1])), "The slope pushes back with %s N" % g(m * G0 * math.cos(r)), "It stays put if the friction coefficient is over %s" % g(math.tan(r)))
    hold = f(mu[1]) * m * G0 * math.cos(r)
    if hold >= down:
        return say("**It stays put**", "Pull down the slope: %s N" % g(down), "Friction can hold: %s N" % g(hold))
    return say("**It slides**, speeding up at **%s m/s\u00b2**" % g((down - hold) / m), "Pull down the slope: %s N" % g(down), "Friction: %s N" % g(hold))


def height_energy(q):
    m, h = unit(q, KG), unit(q, LEN)
    if not m or not h or not has(q, r"\bpotential energy\b|\benergy\b.*\b(?:high|height|lift|up|above)\b|\b(?:lift|raise)\b.*\benergy\b"):
        return None
    return say("**%s J**" % g(m * G0 * h), "E = mgh = %s kg \u00d7 9.81 \u00d7 %s m" % (g(m), g(h)), "If it falls, it hits at %s m/s" % g(math.sqrt(2 * G0 * h)))


# ---------------------------------------------------------------- Earth and space
#          gravity m/s2, escape km/s, distance from the Sun in AU, year in days
PLANETS = {"mercury": (3.70, 4.3, 0.387, 87.97), "venus": (8.87, 10.4, 0.723, 224.70), "earth": (9.81, 11.2, 1.0, 365.26), "mars": (3.72, 5.03, 1.524, 686.98), "jupiter": (24.79, 59.5, 5.203, 4332.6), "saturn": (10.44, 35.5, 9.537, 10759), "uranus": (8.87, 21.3, 19.19, 30687), "neptune": (11.15, 23.5, 30.07, 60190), "pluto": (0.62, 1.21, 39.48, 90560), "moon": (1.62, 2.38, None, None), "sun": (274, 617.7, None, None)}


def worlds(q):
    return [k for k in re.findall(r"\b(%s)\b" % "|".join(PLANETS), q.lower())]


def on_planet(q):
    w = [x for x in worlds(q) if x not in ("earth", "sun")] or [x for x in worlds(q) if x == "sun"]
    m = re.search(N + r"\s*(kg|kilograms|lbs?|pounds)\b", q, I)
    if not w or not m or not has(q, r"\bweigh|\bheavy\b"):
        return None
    k = PLANETS[w[0]][0] / 9.81
    name = {"moon": "the Moon", "sun": "the Sun"}.get(w[0], w[0].capitalize())
    u = "lb" if m[2][0].lower() in "lp" else "kg"
    return say("On %s a scale would show **%s %s**" % (name, g(f(m[1]) * k), u), "Gravity there is %s m/s\u00b2, which is %s%% of Earth's" % (g(PLANETS[w[0]][0]), g(100 * k)), "Your mass doesn't change, only how hard you're pulled down")


def planet_age(q):
    w = [x for x in worlds(q) if x != "earth" and PLANETS[x][3]]
    m = re.search(r"\b(\d{1,3})\b\s*(?:years? old|years?|yo)?", q)
    if not w or not m or not has(q, r"\bhow old\b|\bage\b|\bbirthdays?\b") or not has(q, r"\b(?:i|i'm|my|years? old|someone)\b"):
        return None
    d = PLANETS[w[0]][3]
    return say("**%s years old** on %s" % (g(int(m[1]) * 365.25 / d), w[0].capitalize()), "A year there takes %s Earth days" % g(d, 5))


def escape(q):
    w = worlds(q)
    if w and has(q, r"\bescape (?:velocity|speed)\b"):
        name = {"moon": "the Moon", "sun": "the Sun"}.get(w[0], w[0].capitalize())
        return say("**%s km/s** for %s" % (g(PLANETS[w[0]][1], 4), name), "That's %s km/h" % "{:,.0f}".format(PLANETS[w[0]][1] * 3600), "\u221a(2GM \u00f7 r), without air")
    if w and has(q, r"\b(?:gravity|gravitational acceleration)\b") and has(q, r"\bwhat|\bhow (?:strong|much)\b") and len(q) < 70 and len(w) == 1:
        return say("**%s m/s\u00b2**" % g(PLANETS[w[0]][0]), "That's %s%% of Earth's" % g(100 * PLANETS[w[0]][0] / 9.81))


def light_time(q):
    if not has(q, r"\bhow long\b.*\b(?:sun)?light\b|\blight\b.*\bhow long\b|\blight[- ](?:travel|delay)\b|\b(?:signal|radio)\b.*\bhow long\b|\bhow long\b.*\b(?:signal|radio)\b") or has(q, r"\bbulb\b|\bbattery\b|\btraffic\b|\blights\b"):
        return None
    w = [x for x in worlds(q)]
    if "moon" in w:
        return say("**1.28 seconds** to the Moon", "384,400 km \u00f7 299,792 km/s")
    w = [x for x in w if PLANETS[x][2] or x == "sun"]
    if not w:
        return None
    if "sun" in w or len(w) == 1 and has(q, r"\bsunlight\b"):
        p = next((x for x in w if x != "sun"), "earth")
        s = PLANETS[p][2] * 149597870.7 / 299792.458
        return say("**%s**" % ("%d minutes and %d seconds" % (s // 60, s % 60) if s < 7200 else "%s hours" % g(s / 3600)), "From the Sun to %s is %s million km on average" % (p.capitalize(), g(PLANETS[p][2] * 149.5979)), "Light goes 299,792 km every second")
    a, b = PLANETS[w[0]][2], PLANETS[w[1]][2] if len(w) > 1 and w[1] != w[0] else 1.0
    if a == b:
        return None
    k = 149597870.7 / 299792.458 / 60
    return say("From **%s to %s minutes**, one way" % (g(abs(a - b) * k), g((a + b) * k)), "Both planets move, so it depends on the day", "That's if their paths were circles. Mars can be a bit closer: about 3 minutes" if "mars" in w and 1.0 in (a, b) else "That's if their paths were circles")


def orbit(q):
    if not has(q, r"\borbit\w*\b|\bsatellite\b") or not has(q, r"\bperiod\b|\bhow (?:long|fast)\b|\bspeed\b|\bvelocity\b"):
        return None
    m = re.search(N + r"\s*(km|miles)\b(?!/)", q)
    if not m:
        return None
    r = 6371 + f(m[1]) * (1.609344 if m[2] == "miles" else 1)
    v = math.sqrt(398600.44 / r)
    t = 2 * math.pi * r / v / 60
    return say("It goes **%s km/s**, and one orbit takes **%s**" % (g(v), "%s minutes" % g(t) if t < 180 else "%s hours" % g(t / 60)), "v = \u221a(GM \u00f7 r), where r is measured from the middle of Earth: %s km" % "{:,.0f}".format(r), *(["Below about 200 km the air pulls it down in days"] if r < 6571 else []), *(["That's geostationary: it stays above one place"] if abs(t - 1436) < 8 else []))


def quake(q):
    m = re.search(r"\b(\d(?:\.\d)?)\b\D{1,40}?\b(\d(?:\.\d)?)\b", q)
    if not m or not has(q, r"\bearthquakes?\b|\bmagnitudes?\b|\brichter\b") or not has(q, r"\bvs|\bthan\b|\band\b|\bcompare|\bversus\b|\bstronger\b"):
        return None
    a, b = sorted((float(m[1]), float(m[2])), reverse=True)
    if a == b:
        return None
    return say("A %s shakes the ground **%s times** more than a %s, and lets out **%s times** the energy" % (g(a), g(10 ** (a - b)), g(b), g(10 ** (1.5 * (a - b)))), "Shaking: 10^(%s)" % g(a - b), "Energy: 10^(1.5 \u00d7 %s)" % g(a - b))


def dew(q):
    t, h = kelvin(q), re.search(N + r"\s*%", q)
    if not t or not h or not has(q, r"\bdew point\b") or not 0 < f(h[1]) <= 100:
        return None
    c = t[0] - 273.15
    x = math.log(f(h[1]) / 100) + 17.625 * c / (243.04 + c)
    d = 243.04 * x / (17.625 - x)
    return say("The dew point is **%s \u00b0C** (%s \u00b0F)" % (big(d), big(d * 9 / 5 + 32)), "Anything colder than that gets wet from the air", "It feels %s" % ("sticky" if d >= 18 else "fine" if d >= 10 else "dry"))


def altitude(q):
    m = re.search(N + r"\s*(m|meters?|metres|km|ft|feet)\b", q)
    if not m or not has(q, r"\baltitude\b|\babove sea\b|\bboil|\bair pressure\b|\bmountain\b|\belevation\b") or not has(q, r"\bboil\w*\b|\bair pressure\b|\batmospheric pressure\b") or has(q, r"\bunder ?water\b"):
        return None
    h = f(m[1]) * {"k": 1000, "f": 0.3048}.get(m[2][0], 1)
    if h > 11000:
        return None
    p = 101.325 * (1 - 2.25577e-5 * h) ** 5.25588
    b = 1 / (1 / 373.15 - 8.314 * math.log(p / 101.325) / 40660) - 273.15
    if has(q, r"\bboil"):
        return say("Water boils at about **%s \u00b0C** (%s \u00b0F) there" % (g(b), g(b * 9 / 5 + 32, 4)), "The air pressure is only %s kPa, and 101.3 at the sea" % g(p), "So pasta and eggs take longer")
    return say("About **%s kPa** (%s%% of sea level)" % (g(p), g(100 * p / 101.325)), "The standard atmosphere: 101.325 \u00d7 (1 \u2212 0.0000226 \u00d7 h)^5.256")


def light_color(q):
    m = re.search(N + r"\s*(?:nm|nanometers?)\b", q)
    if not m or not has(q, r"\bcolou?r\b") or has(q, r"\bprocess\b|\bchip\b"):
        return None
    x = f(m[1])
    k = next((n for top, n in ((380, "ultraviolet, which you can't see"), (450, "violet"), (485, "blue"), (500, "cyan"), (565, "green"), (590, "yellow"), (625, "orange"), (750, "red"), (1e6, "infrared, which you can't see")) if x < top), None)
    return say("%s nm light is **%s**" % (g(x, 4), k), "You can see from about 380 to 750 nm", *(["UV can hurt your eyes and skin"] if x < 380 else ["Many cameras can see it, so a remote's LED lights up on a phone"] if 750 <= x < 1000 else [])) if k else None


def far(q):
    U = {"light years": 1, "light-years": 1, "light year": 1, "light-year": 1, "ly": 1, "parsecs": 3.26156, "parsec": 3.26156, "pc": 3.26156, "AU": 1 / 63241.08, "astronomical units": 1 / 63241.08}
    m = re.search(SN + r"\s*(%s)\b" % "|".join(sorted(U, key=len, reverse=True)), q)
    t = re.search(r"\b(?:to|in|into|as|many)\s+(light[- ]years|parsecs|km|kilometers|miles|AU|astronomical units)\b", q, I)
    if not m or not t or re.search(r"\d\s*pc\b", q) and not has(q, r"\blight|\bkm\b|\bAU\b"):
        return None
    ly = num(m[1]) * U[m[2]]
    k = t[1].lower().replace("-", " ")
    x = {"light years": ly, "parsecs": ly / 3.26156, "km": ly * 9.4607e12, "kilometers": ly * 9.4607e12, "miles": ly * 5.8786e12, "au": ly * 63241.08, "astronomical units": ly * 63241.08}[k]
    return say("**%s %s**" % (big(x, 4), t[1]), "1 light-year is 9.46 \u00d7 10^12 km, how far light goes in a year")


# ---------------------------------------------------------------- the lab
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 25: 2.060, 30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980}


def t_test(q):
    if not has(q, r"\bt[- ]?test\b|\bsignificant(?:ly)? (?:difference|different)\b"):
        return None
    rows = [[num(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)] for s in re.findall(r"((?:-?\d+(?:\.\d+)?\s*,\s*)+(?:and\s+)?-?\d+(?:\.\d+)?)", q)]
    if len(rows) != 2 or min(map(len, rows)) < 2:
        return None
    a, b = rows
    mean = lambda x: sum(x) / len(x)
    var = lambda x: sum((v - mean(x)) ** 2 for v in x) / (len(x) - 1)
    va, vb = var(a) / len(a), var(b) / len(b)
    if va + vb == 0:
        return None
    t = abs(mean(a) - mean(b)) / math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    limit = T95[max(k for k in T95 if k <= max(1, df + 1e-9))]
    return say("t = **%s**, so the difference is **%s**" % (g(t), "real, most likely (p < 0.05)" if t > limit else "not significant: it could be chance"), "Averages: %s and %s" % (big(mean(a), 4), big(mean(b), 4)), "Welch's t-test with %s degrees of freedom: over %s counts" % (g(df), g(limit, 4)), *(["Small groups can miss a real difference. Measure more if you can"] if min(len(a), len(b)) < 6 else []))


def fit(q):
    if not has(q, r"\bline of best fit\b|\blinear (?:fit|regression)\b|\bcorrelation\b|\btrend ?line\b|\bbest[- ]fit line\b"):
        return None
    p = [(num(a), num(b)) for a, b in re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", q)]
    if not p:
        rows = [[num(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)] for s in re.findall(r"((?:-?\d+(?:\.\d+)?\s*,\s*)+-?\d+(?:\.\d+)?)", q)]
        p = list(zip(*rows)) if len(rows) == 2 and len(rows[0]) == len(rows[1]) else []
    if len(p) < 3:
        return None
    n = len(p)
    mx, my = sum(a for a, _ in p) / n, sum(b for _, b in p) / n
    sx, sy, sxy = sum((a - mx) ** 2 for a, _ in p), sum((b - my) ** 2 for _, b in p), sum((a - mx) * (b - my) for a, b in p)
    if not sx or not sy:
        return None
    m, r = sxy / sx, sxy / math.sqrt(sx * sy)
    c = my - m * mx
    return say("**y = %sx %s %s**, with r = **%s**" % (big(m, 4), "+" if c >= 0 else "\u2212", g(abs(c), 4) if abs(c) > 1e-12 else "0", big(r, 4)), "r\u00b2 = %s, so the line explains %s%% of the ups and downs" % (g(r * r, 4), g(100 * r * r)), "It's a %s link" % ("very strong" if abs(r) > 0.9 else "strong" if abs(r) > 0.7 else "medium" if abs(r) > 0.4 else "weak"), "Two things going together doesn't prove that one causes the other")


def uncertain(q):
    m = re.search(r"\(?\s*(\d+(?:\.\d+)?)\s*(?:\u00b1|\+/-|\+-)\s*(\d+(?:\.\d+)?)\s*\)?\s*\w{0,3}\s*(\+|-|\u2212|\*|x|\u00d7|/|\u00f7|plus|minus|times|divided by)\s*\(?\s*(\d+(?:\.\d+)?)\s*(?:\u00b1|\+/-|\+-)\s*(\d+(?:\.\d+)?)", q, I)
    if not m:
        return None
    a, da, o, b, db = f(m[1]), f(m[2]), m[3].lower(), f(m[4]), f(m[5])
    add = o in ("+", "plus", "-", "\u2212", "minus")
    if not add and (not a or not b):
        return None
    x = a + b if o in ("+", "plus") else a - b if add else a * b if o in ("*", "x", "\u00d7", "times") else a / b
    s = math.hypot(da, db) if add else abs(x) * math.hypot(da / a, db / b)
    if not s:
        return None
    e = math.floor(math.log10(s))
    s2 = round(s, -e)
    e = math.floor(math.log10(s2))
    show = lambda v: "{:,.{}f}".format(round(v, -e), max(0, -e))
    return say("**%s \u00b1 %s**" % (show(x), show(s2)), "%s: \u221a(%s)" % (("The errors", "%s\u00b2 + %s\u00b2" % (g(da), g(db))) if add else ("The errors in percent", "%s%%\u00b2 + %s%%\u00b2" % (g(100 * da / a) if da else "0", g(100 * db / b) if db else "0"))), "Before rounding: %s \u00b1 %s" % (big(x, 5), g(s)), "The worst case is \u00b1 %s, if both are off the same way" % g(da + db if add else abs(x) * (da / a + db / b)))


def serial(q):
    if not has(q, r"\bserial dilution"):
        return None
    k = re.search(r"\b1\s*(?::|in|to)\s*(\d+)\b", q)
    n = re.search(r"\b(\d{1,2})\s*(?:steps?|times|tubes?|dilutions?)\b", q, I)
    c = re.search(N + r"\s*(mM|uM|\u00b5M|M|mg/mL|g/L|cells/mL|CFU/mL)", q)
    if not k or not n or not int(k[1]) or not 1 <= int(n[1]) <= 12:
        return None
    s, u, r = (f(c[1]), c[2], int(k[1])) if c else (1, "of the start", int(k[1]))
    return say("After %s steps: **%s %s**, which is 1 in %s" % (n[1], big(s / r ** int(n[1])), u, "{:,}".format(r ** int(n[1]))), "Each time, mix 1 part with %d parts of water" % (r - 1), " \u2192 ".join(big(s / r ** i) for i in range(int(n[1]) + 1)))


TOOLS = [moles, ph, molarity, percent_of, empirical, gas, heating, mixing, limiting, dating, shells, particles, bond, flame, oxidation, hardy, chi, microscope, growth, strand, falling, projectile, momentum, spring, pendulum, wave, photon, lens, doppler, density, underwater, buoyancy, decibels, lightning, slope, height_energy, on_planet, planet_age, escape, light_time, orbit, quake, dew, altitude, light_color, far, t_test, fit, uncertain, serial]
WRITING = re.compile(r"```|^\s*(?:write|draw|code|program|build|generate|remind)\b|\b(?:essay|story|poem|python|javascript|arduino)\b", I)


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 700 or WRITING.search(q):
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError):
            r = None
        if r:
            return r
    return None
