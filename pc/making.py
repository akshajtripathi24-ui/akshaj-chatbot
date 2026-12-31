"""Extra features 341 to 370: exact help for building and 3D printing. Numbers come from formulas and standard tables.
Where makers and brands differ (like heat inserts), it says so."""
import math
import re

from workshop import I, N, f, g, say

#           nozzle     bed        g/cm3 shrink %  gets soft at  words
PLASTIC = {"PLA": ((190, 220), (50, 60), 1.24, 0.3, 57, "Easiest to print, stiff, but gets soft in a hot car"), "PETG": ((230, 250), (70, 85), 1.27, 0.4, 78, "Tougher than PLA, and fine outside. It strings a little"), "ABS": ((230, 255), (90, 110), 1.04, 0.8, 98, "Tough and takes heat. It warps, smells, and needs a closed printer and fresh air"), "ASA": ((240, 260), (90, 110), 1.07, 0.6, 98, "Like ABS, but the sun doesn't hurt it"),
           "TPU": ((210, 235), (30, 60), 1.21, 0.5, 60, "Rubbery. Print slowly, at 20 to 30 mm/s"), "NYLON": ((240, 270), (70, 90), 1.12, 1.2, 90, "Very tough and slippery. It soaks up water, so dry it first"), "PC": ((260, 300), (100, 120), 1.20, 0.6, 112, "The strongest and most heat-proof. It needs a hot, closed printer")}
SOLID = {"aluminum": 2.70, "aluminium": 2.70, "stainless steel": 8.0, "stainless": 8.0, "steel": 7.85, "iron": 7.87, "copper": 8.96, "brass": 8.5, "titanium": 4.5, "gold": 19.3, "silver": 10.5, "lead": 11.34, "acrylic": 1.18, "plexiglass": 1.18, "glass": 2.5, "concrete": 2.4, "plywood": 0.6, "mdf": 0.75, "oak": 0.72, "pine": 0.5, "wood": 0.6, "epoxy": 1.15, "resin": 1.15, "water": 1.0, **{k.lower(): v[2] for k, v in PLASTIC.items() if k != "PC"}, "polycarbonate": 1.2}
MM = {"mm": 1, "cm": 10, "m": 1000, "in": 25.4, "inch": 25.4, "inches": 25.4, '"': 25.4, "ft": 304.8, "feet": 304.8, "foot": 304.8}
LEN = r"\s*(mm|cm|m|inch(?:es)?|in|ft|feet|foot|\")(?![A-Za-z\u00b2\u00b3^/])"
has = lambda q, rx: bool(re.search(rx, q, I))
mm = lambda x: "%s mm" % g(x, 4)


def lengths(q):
    return [f(a) * MM[u.lower()] for a, u in re.findall(N + LEN, q, I)]


def one(q, unit):
    m = re.search(N + r"\s*(?:%s)(?![A-Za-z])" % unit, q, I)
    return f(m[1]) if m else None


def plastic(q):
    return next((k for k in PLASTIC if has(q, r"\b%s\b" % k)), None)


def grams(q):
    m = re.search(N + r"\s*(kg|g|grams?|kilos?|kilograms?)\b(?!\s*(?:of\s+)?(?:spool|roll))", q, I)
    return f(m[1]) * (1000 if m[2][0].lower() == "k" else 1) if m else None


# ---------------------------------------------------------------- 3D printing
def print_cost(q):
    p = re.search(r"\$\s*" + N + r"\s*(?:(?:a|per|/|for a|for 1|for)\s*)?(?:1\s*)?(kg|kilo|spool|roll)\b", q, I) or re.search(r"\b(?:spool|roll|kg|kilo)\s+(?:costs?|is|for|at)\s+\$\s*" + N, q, I)
    m = re.search(N + r"\s*(?:g|grams?)\b", q, I)
    if not p or not m or not has(q, r"\b(?:print|filament|part|model|cost)"):
        return None
    c = f(m[1]) * f(p[1]) / 1000
    return say("**$%.2f** of filament" % c, "%s g \u00d7 $%s \u00f7 1000 g" % (g(f(m[1])), g(f(p[1]), 4)), "Electricity adds only a few cents. Failed prints cost more")


def per_spool(q):
    """(How long a spool is, and what a length weighs, is in workshop.py.)"""
    w = re.search(r"\b(?:from|with|on|out of|per|in)\s+(?:an?\s+|one\s+|my\s+)?(?:" + N + r"\s*(kg|g)\b\s*)?(?:\w+\s+)?(?:spool|roll|of filament|filament)\b", q, I)
    p = [f(x) for x in re.findall(N + r"\s*(?:g|grams?)\b(?!\s*(?:spool|roll))", q, I)]
    if not w or not p or not has(q, r"\bhow many\b") or not has(q, r"\bprints?\b|\bparts?\b|\bpieces\b|\bcopies\b|\bmodels?\b|\bboats?\b|\bbenchys?\b"):
        return None
    total = f(w[1]) * (1000 if w[2].lower() == "kg" else 1) if w[1] else 1000
    x = min(p) + 1
    return say("About **%d**" % (total // x), "%s g \u00f7 %s g, with 1 g more for each start line" % (g(total, 4), g(min(p))), "Weigh the spool: an empty one is 150 to 250 g", *(["%s g is left over" % g(total % x)] if total % x > 5 else []))


def settings(q):
    k = plastic(q)
    if not k or not has(q, r"\b(?:temperature|temp|settings?|nozzle|bed|hot(?:end)?)\b") or not has(q, r"\bwhat|\bhow|\bwhich|\bsettings?\b|\btemp") or len(q) > 110:
        return None
    n, b, _, _, _, words = PLASTIC[k]
    return say("**Nozzle %d to %d \u00b0C, bed %d to %d \u00b0C**" % (*n, *b), words, "The label on your spool knows best. Print a temperature tower to find the best one", *(["Above 240 \u00b0C you need an all-metal hotend, or the tube inside makes bad fumes"] if n[1] > 245 else []))


USES = (("PETG", r"\boutdoors?\b|\boutside\b|\bgarden\b|\brain\b", "It handles sun, rain and warm days. ASA is even better in years of sun, but harder to print"), ("PETG", r"\b(?:hot )?car\b", "PLA gets soft at about 57 \u00b0C, and a parked car can get hotter. For a dashboard in the sun, use ASA"), ("TPU", r"\bflexible\b|\bbend\w*\b|\brubber\w*\b|\btires?\b|\bgrip\b|\bsoft\b|\bphone case\b", "It's like rubber. Print it slowly"), ("PETG", r"\bfood\b|\bkitchen\b|\bcup\b|\bmug\b", "But no home print is really food-safe: germs hide between the layers, so only for quick, dry things"),
        ("PLA", r"\bgears?\b", "It's stiff, so gears for light work run well. For fast or hot ones, use nylon. A little grease helps"), ("PETG", r"\bstrong\w*\b|\btough\b|\bfunctional\b|\bmechanical\b|\bdrone\b|\brobot\b|\bimpact\b", "It bends a little before it breaks. PLA is stiffer, but snaps"), ("ABS", r"\bheat\b|\bhot\b|\bengine\b|\bboiling\b", "It stays hard to about 98 \u00b0C. ASA is the same, and better in the sun"), ("PLA", r"\bbeginner\w*\b|\bfirst\b|\beasy\b|\beasiest\b|\bmodels?\b|\bfigur\w+\b|\btoys?\b|\bdecorat\w+\b|\bprototyp\w+\b", "It's the easiest, and looks good"), )


def which_plastic(q):
    if not (has(q, r"\b(?:which|what|best)\s+(?:3d print\w*\s+)?(?:filament|plastic|material)\b") or len({k for k in PLASTIC if has(q, r"\b%s\b" % k)}) > 1 and has(q, r"\bor\b|\bvs\b|\bbetter\b")) or not has(q, r"\bfilament\b|\bprint|\bplastic\b|\b(?:PLA|PETG|ABS|ASA|TPU)\b") or has(q, r"\btemperature\b|\bglue\b"):
        return None
    k = next(((p, why) for p, rx, why in USES if re.search(rx, q, I)), None)
    two = [p for p in PLASTIC if has(q, r"\b%s\b" % p)]
    if k and (not two or k[0] in two):
        return say("**%s**" % k[0], k[1])
    if len(two) > 1:
        return say("\n".join("- **%s**: %s. Soft at about %d \u00b0C" % (p, PLASTIC[p][5], PLASTIC[p][4]) for p in two), "Tell me what it's for, and I can pick one")
    return None


def layers(q):
    if not has(q, r"\blayers?\b"):
        return None
    no = re.search(N + r"\s*(?:mm\s+)?nozzle\b", q, I)
    if no and has(q, r"\b(?:what|which|best|max\w*|height)\b") and 0.1 <= f(no[1]) <= 1.2:
        n = f(no[1])
        return say("**%s mm** for most prints" % g(n / 2), "From %s mm (fine, slow) to %s mm (fast, rough)" % (g(n / 4), g(n * 0.8)), "Never over 80% of the nozzle, or the layers don't stick", "Lines about %s mm wide" % g(n * 1.1))
    m = re.search(r"\b(0?\.\d+)\s*(?:mm)?\s*(?:layers?|layer height)?\b", q)
    h = [x for x in lengths(q) if x > 1]
    if m and h and has(q, r"\bhow many\b|\blayers? (?:in|for|is)\b") and f(m[1]):
        k = h[0] / f(m[1])
        return say("**%d layers**" % math.ceil(k - 1e-9), "%s \u00f7 %s mm" % (mm(h[0]), g(f(m[1]))), *(["At about 15 seconds a layer that's %s minutes. Big layers take longer" % g(k * 15 / 60)]))


TROUBLE = ((r"\bstring(?:ing|s|y)\b|\bhairs?\b|\boozing\b", "Stringing", ["Dry the filament: 4 to 6 hours at 45 \u00b0C for PLA, 65 \u00b0C for PETG", "Go down 5 \u00b0C at a time", "More retraction: 0.5 to 1 mm on a direct drive, 4 to 6 mm with a long tube", "Faster travel moves, 150 mm/s or more"]), (r"\bwarp\w*\b|\bcorners? (?:lift\w*|curl\w*|com\w+ up)\b|\bcurl\w*\b", "Warping", ["Clean the bed with soap and water, then dry it", "Bed 5 to 10 \u00b0C hotter", "Add a brim, 5 to 8 mm wide", "Keep wind away, and no fan for the first 3 layers. ABS needs a closed printer"]),
           (r"\b(?:not|won'?t|doesn'?t|isn'?t) stick\w*\b|\bfirst layer\b|\bbed adhesion\b|\b(?:comes|coming|came) (?:off|loose)\b", "The first layer doesn't stick", ["Level the bed, and bring the nozzle closer: paper should just drag", "Clean the bed with soap and water. Fingers leave grease", "Print the first layer slowly, at 20 mm/s, and 5 \u00b0C hotter", "A bit of glue stick helps"]), (r"\blayer (?:shift\w*|moved)\b|\bshifted\b", "Layers shifted sideways", ["Tighten the belts: they should sound like a low string", "Tighten the little screws on the motor pulleys", "Something hit the nozzle: print slower, and turn on Z-hop", "Feel if a motor or its driver gets very hot"]),
           (r"\bunder[- ]?extru\w*\b|\bgaps?\b|\bmissing (?:lines|layers)\b|\bthin (?:lines|walls)\b", "Too little plastic comes out", ["Heat it and push filament through by hand: if it's hard, the nozzle is clogged", "Go up 5 to 10 \u00b0C, or print slower", "Check that the gear isn't grinding the filament", "Calibrate the E-steps: ask me with your numbers"]), (r"\bover[- ]?extru\w*\b|\bblobs?\b|\bzits?\b|\btoo much plastic\b", "Too much plastic comes out", ["Lower the flow by 2 to 5%", "Check that the filament size in the slicer is 1.75", "Go down 5 \u00b0C", "Blobs in one line are the seam: tell the slicer to put it in a corner"]), (r"\bclog\w*\b|\bjam\w*\b|\bnothing (?:comes|coming) out\b", "Clogged nozzle", ["Cold pull: heat to 200, cool to 90 \u00b0C, then pull the filament out in one go", "Poke it with a needle from below while it's hot", "A new nozzle costs under $1, and is often the fastest fix"]),
           (r"\belephant'?s? foot\b|\bbottom (?:is )?(?:wider|bulg\w*)\b", "Elephant's foot: the bottom is too wide", ["Raise the nozzle a hair", "Bed 5 \u00b0C cooler", "Set elephant foot compensation to 0.2 mm in the slicer"]), (r"\bsupports?\b.*\b(?:stuck|remove|hard)\b", "Supports that don't come off", ["Set the support gap (Z distance) to one layer, like 0.2 mm", "Use tree supports", "Turn the part, so it needs fewer: up to 45\u00b0 prints fine without"]), (r"\bghosting\b|\bringing\b|\becho\w*\b", "Ghosting: waves next to corners", ["Tighten the belts and every frame screw", "Lower the acceleration, or print slower", "Turn on input shaping if your printer has it"]), (r"\bpillow\w*\b|\btop (?:layer|surface)\b.*\b(?:holes|gaps|rough|bumpy)\b", "Holes in the top", ["At least 4 or 5 top layers, about 0.8 mm", "Infill at 15% or more", "More fan"]), (r"\b(?:layers?) (?:split\w*|crack\w*|separat\w*|peel\w*)\b|\bcrack\w*\b", "Layers split apart", ["Go up 5 to 10 \u00b0C", "Less fan", "No wind. ABS needs a closed printer", "Layers should be under 80% of the nozzle size"]), (r"\bspaghetti\b", "Spaghetti", ["It came off the bed halfway: see *my print doesn't stick*", "Or it printed on air: turn on supports for anything steeper than 45\u00b0"]))


def trouble(q):
    if not has(q, r"\bprint\w*\b|\bfilament\b|\bnozzle\b|\bPLA\b|\bPETG\b|\bABS\b") or not has(q, r"\bmy\b|\bwhy\b|\bfix\b|\bstop\b|\bhow\b|\bproblem\b|\bprevent\b") or has(q, r"\bprintf?\s*\(|\bpython\b|\bpaper\b|\binkjet\b|\blaser\b|\bcode\b"):
        return None
    for rx, name, do in TROUBLE:
        if re.search(rx, q, I):
            return say("**%s.** Try these, in this order:\n\n%s" % (name, "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(do))), "Change one thing at a time, so you know what fixed it")
    return None


def e_steps(q):
    if not has(q, r"\be[- ]?steps?\b|\bextruder steps\b|\bsteps per mm\b.*\bextru"):
        return None
    m = re.findall(N, re.sub(r"\be[- ]?steps?\b", " ", q, flags=I))
    a = re.search(r"\b(?:asked for|asked|told|wanted|commanded|should be|extrude)\s+(?:it\s+)?(?:for\s+|to\s+\w+\s+)?" + N, q, I)
    b = re.search(r"\b(?:got|only|measured|came out|gave|moved|pushed)\s+(?:only\s+|out\s+)?" + N, q, I)
    c = re.search(N + r"\s*(?:steps|/mm|per mm)", q, I) or re.search(r"\b(?:at|current\w*|was|is|set to|old)\s+(?:value\s+)?(?:is\s+|of\s+)?" + N, q, I)
    if not a or not b or not c or len(m) < 3 or not f(b[1]):
        return None
    x = f(c[1]) * f(a[1]) / f(b[1])
    return say("Set it to **%s steps/mm**" % g(x, 5), "%s \u00d7 %s \u00f7 %s" % (g(f(c[1]), 5), g(f(a[1])), g(f(b[1]), 4)), "Save it with `M92 E%s` and then `M500`" % g(x, 5), "Then measure again. It should be within 1 mm")


def flow(q):
    m = re.search(r"\bflow(?: rate)?\b|\bextrusion multiplier\b", q, I)
    a = re.search(r"\b(?:is|measured?|got|measures)\s+" + N + r".*?\b(?:should be|wanted?|expected|set to|supposed to be|instead of|but)\D{0,25}" + N, q, I)
    if not m or not a or not f(a[1]) or not has(q, r"\bwall|\bthick|\bcube\b|\bmeasure") or not 0.1 < f(a[1]) < 5:
        return None
    now = re.search(N + r"\s*%", q)
    n = f(now[1]) if now else 100
    return say("Set the flow to **%s%%**" % g(n * f(a[2]) / f(a[1])), "%s%% \u00d7 %s \u00f7 %s" % (g(n), g(f(a[2])), g(f(a[1]))), "Measure the wall in 4 places and use the average")


def shrink(q):
    k, L = plastic(q), lengths(q)
    if not k or not L or not has(q, r"\bshr[iu]nk"):
        return None
    p = PLASTIC[k][3]
    return say("It ends up about **%s** too small" % mm(L[0] * p / 100), "%s shrinks about %s%%" % (k, g(p)), "Scale it to %s%% to make up for it" % g(100 / (1 - p / 100), 5), "It depends on the brand and shape, so print a small test first")


FIT = (("press fit", r"\bpress[- ]?fit\b|\btight\b|\bfriction fit\b|\bsnug\b", 0.1, "Push it in hard, or tap it with a hammer. It stays"), ("sliding fit", r"\bslid\w+\b|\blid\b|\bdrawer\b", 0.3, "It moves, without wobbling much"), ("loose fit", r"\bloose\b|\beasy\b|\bfree\b|\bspin\w*\b|\bhinge\b|\bmoving\b|\baxle\b", 0.4, "It turns or drops in by itself"))


def clearance(q):
    if not has(q, r"\b(?:clearance|tolerance|gap)\b") or not has(q, r"\bfit\b|\bprint|\blid\b|\bhinge\b|\bslid|\bpress\b|\bparts\b|\bmoving\b") or has(q, r"\bM\d\b|\bresistor\b|\btrace\b|\bpcb\b"):
        return None
    k = next((x for x in FIT if re.search(x[1], q, I)), None)
    L = lengths(q)
    if k:
        return say("**%s mm** in all for a %s" % (g(k[2]), k[0]), k[3], *(["For a %s peg, make the hole %s" % (mm(L[0]), mm(L[0] + k[2]))] if L else []), "Every printer is different. The Parts page has a fit test that finds your number")
    return say("\n".join("- **%s**: %s mm. %s" % (n[0].upper() + n[1:], g(c), w) for n, _, c, w in FIT), "That's the hole minus the peg. The Parts page has a fit test that finds your printer's number")


INSERT = {"2": 3.2, "2.5": 4.0, "3": 4.0, "4": 5.6, "5": 6.4, "6": 8.0, "8": 9.7}


def insert(q):
    m = re.search(r"\bM\s?(\d+(?:\.\d)?)\b", q)
    if not m or not has(q, r"\binserts?\b|\bheat[- ]?set\b") or m[1] not in INSERT:
        return None
    d = INSERT[m[1]]
    return say("**%s** for a common M%s heat insert" % (mm(d), m[1]), "**Check the seller's drawing**: brands differ by up to half a millimeter", "Make the hole 1 mm deeper than the insert, with 3 or 4 walls around it", "Push it in with a soldering iron at about 220 \u00b0C for PLA, and 245 \u00b0C for PETG")


AREA = {"2": 2.07, "2.5": 3.39, "3": 5.03, "4": 8.78, "5": 14.2, "6": 20.1, "8": 36.6, "10": 58.0, "12": 84.3}
CLASS = {"4.6": 225, "5.8": 380, "8.8": 580, "10.9": 830, "12.9": 970}


def bolt(q):
    m = re.search(r"\bM\s?(\d+(?:\.\d)?)\b", q)
    if not m or m[1] not in AREA or not has(q, r"\b(?:strong|strength|hold|carry|load|torque|tight\w*)\b") or not has(q, r"\bbolts?\b|\bscrews?\b|\btorque\b|\bM\d"):
        return None
    c = re.search(r"\b(4\.6|5\.8|8\.8|10\.9|12\.9)\b", q)
    steel = "stainless" if has(q, r"\bstainless\b|\bA2\b") else None
    k = c[1] if c else "8.8"
    p = 450 if steel else CLASS[k]
    F = AREA[m[1]] * p
    T = 0.2 * 0.75 * F * float(m[1]) / 1000
    if has(q, r"\btorque\b|\bhow tight\b"):
        return say("About **%s N\u00b7m**" % g(T, 2), "For M%s %s in steel, dry" % (m[1], "stainless" if steel else k), "**Much less in plastic or with a heat insert**: stop when it's snug")
    return say("It can hold about **%s kg** pulling straight (%s N)" % ("{:,.0f}".format(round(F / 9.81, -1)), "{:,.0f}".format(round(F, -1))), "%s mm\u00b2 \u00d7 %d N/mm\u00b2, for %s" % (g(AREA[m[1]]), p, "stainless A2-70" if steel else "class " + k), "Use at most a quarter of that to be safe: %s kg" % "{:,.0f}".format(F / 9.81 / 4), "In a printed part, the plastic breaks long before the bolt does", "**Never trust your own math to hold up people**")


def volumetric(q):
    v, h = one(q, "mm/s"), re.search(r"(?<![\d.])(0?\.\d+)\s*(?:mm)?\s*(?:layers?|layer height|high)", q, I) or re.search(r"\blayers?(?: height)?\s*(?:of\s*)?(0?\.\d+)", q, I)
    w = re.search(r"(?<![\d.])(0?\.\d+|1(?:\.\d+)?)\s*(?:mm)?\s*(?:wide|width|line)", q, I) or re.search(r"\b(?:width|line)\s*(?:of\s*)?(0?\.\d+)", q, I)
    lim = one(q, r"mm3/s|mm\^3/s|mm\u00b3/s")
    if not h or not w or not has(q, r"\bflow\b|\bspeed\b|\bvolumetric\b|\bhow fast\b"):
        return None
    a = f(h[1]) * f(w[1])
    if lim and not v:
        return say("At most **%s mm/s**" % g(lim / a), "%s \u00f7 (%s \u00d7 %s)" % (g(lim), h[1], w[1]))
    if v:
        x = v * a
        return say("**%s mm\u00b3/s**" % g(x), "%s \u00d7 %s \u00d7 %s" % (g(v), h[1], w[1]), "A normal hotend melts about 11, and a high-flow one 24 or more" + (": **that's too much for a normal one**" if x > 11 else ""))


def bed_fit(q):
    b = re.search(N + r"\s*(?:mm\s*)?(?:x\s*" + N + r"\s*(?:mm\s*)?)?(?:bed|build plate|printer)\b", q, I)
    L = [x for x in lengths(q)]
    if not b or not L or not has(q, r"\bfit|\bdiagonal|\bprint\b"):
        return None
    x, y = f(b[1]), f(b[2]) if b[2] else f(b[1])
    p = [v for v in L if v not in (x, y)]
    if not p or not 50 <= x <= 1000:
        return None
    L, w = p[0], p[1] if len(p) > 1 else 10
    best = max(range(0, 91), key=lambda a: min((x - w * math.sin(math.radians(a))) / max(1e-9, math.cos(math.radians(a))), (y - w * math.cos(math.radians(a))) / max(1e-9, math.sin(math.radians(a)))))
    a = math.radians(best)
    m = min((x - w * math.sin(a)) / max(1e-9, math.cos(a)), (y - w * math.cos(a)) / max(1e-9, math.sin(a)))
    if L <= max(x, y):
        return say("**Yes, it fits** straight", "%s on a %s mm bed" % (mm(L), g(max(x, y))))
    if L <= m:
        return say("**Yes, turned by about %d\u00b0**" % best, "The longest thing %s wide that fits is %s" % (mm(w), mm(m)))
    return say("**No.** The longest thing %s wide that fits is about %s" % (mm(w), mm(m)), "Split it in %d parts, and join them with pins or screws" % math.ceil(L / (max(x, y) * 0.95)))


def scale_model(q):
    m = re.search(r"(?<!\d)1\s*[:/]\s*(\d{1,4})\b", q)
    L = re.search(N + r"\s*(km|mm|cm|m|ft|feet|foot|inch(?:es)?|in)\b", q[:m.start()] + " " + q[m.end():], I) if m else None
    if not L or not has(q, r"\bscale\b|\bmodel\b|\btrain\b") or not int(m[1]):
        return None
    x = f(L[1]) * {**MM, "km": 1e6}[L[2].lower()]
    k = int(m[1])
    if has(q, r"\breal(?:ly)?\b.*\b(?:size|big|long|tall)\b|\bfull size\b|\bin real life\b"):
        return say("**%s m** in real life" % g(x * k / 1000), "%s \u00d7 %d" % (mm(x), k))
    r = x / k
    return say("**%s**" % (mm(r) if r < 1000 else "%s m" % g(r / 1000)), "%s m \u00f7 %d" % (g(x / 1000), k), "That's %s inches" % g(r / 25.4))


# ---------------------------------------------------------------- shapes and materials
NAMES = (("d", r"diameter|dia\b\.?|wide|across|thick"), ("r", r"radius"), ("w", r"walls?"), ("h", r"height|tall|high|long|length"))


def sizes(q):
    """{"d": 10, "h": 1000} from "10 mm diameter 1 m long" or "diameter 10 mm, length 1 m". What comes first, the number or
    the word, decides which belong together. Otherwise "10 mm diameter 1 m long" is 1 m thick, and weighs 6 tons."""
    U = r"(?:\s*(mm|cm|m|inch(?:es)?|in|\")(?![A-Za-z]))?"
    t = [(m.start(), f(m[1]) * MM[(m[2] or "mm").lower()]) for m in re.finditer(N + U, q, I)]
    t += [(m.start(), k) for k, rx in NAMES for m in re.finditer(r"\b(?:%s)" % rx, q, I)]
    t = [v for _, v in sorted(t, key=lambda x: x[0])]
    t = [v for i, v in enumerate(t) if not (isinstance(v, str) and (t[i + 1:i + 2] == ["w"] or i and isinstance(t[i - 1], str) and v != "w"))]      # ("3 mm thick walls")
    t = t[1:] if len(t) % 2 and isinstance(t[0], float) and len(t) > 1 and isinstance(t[1], float) else t
    out = {}
    for a, b in zip(t[::2], t[1::2]):
        if isinstance(a, str) != isinstance(b, str):
            out.setdefault(a if isinstance(a, str) else b, b if isinstance(a, str) else a)
    return out


def solid(q):
    """(volume in mm3, words) for a box, cylinder, tube, ball, cone or plate in the question."""
    u = re.search(N + r"\s*(mm|cm|m|inch(?:es)?|in|\")(?![A-Za-z])", q, I)
    k = MM[u[2].lower()] if u else 1
    b = re.search(N + r"\s*(?:mm|cm|in)?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(?:mm|cm|in)?\s*(?:x|\u00d7|by)\s*" + N, q, I)
    if b:
        x = [f(b[i]) * (MM[re.search(N + r"\s*(?:x|\u00d7|by)\s*" + N + r"\s*(?:x|\u00d7|by)\s*" + N + LEN, q, I)[4].lower()] if re.search(N + r"\s*(?:x|\u00d7|by)\s*" + N + r"\s*(?:x|\u00d7|by)\s*" + N + LEN, q, I) else k) for i in (1, 2, 3)]
        return x[0] * x[1] * x[2], "%s \u00d7 %s \u00d7 %s mm" % tuple(g(v, 4) for v in x)
    x = sizes(q)
    d, h, w = x.get("d") or (2 * x["r"] if "r" in x else None), x.get("h"), x.get("w")
    if d and has(q, r"\b(?:ball|sphere)\b"):
        return math.pi * d ** 3 / 6, "\u03c0 \u00d7 d\u00b3 \u00f7 6"
    if d and h and has(q, r"\bcone\b"):
        return math.pi * d * d / 12 * h, "\u03c0 \u00d7 r\u00b2 \u00d7 h \u00f7 3"
    if d and h and w and has(q, r"\b(?:tube|pipe)\b") and 2 * w < d:
        return math.pi * (d * d - (d - 2 * w) ** 2) / 4 * h, "\u03c0 \u00d7 (outside\u00b2 \u2212 inside\u00b2) \u00f7 4 \u00d7 length"
    if d and h and has(q, r"\b(?:cylinder|rod|bar|disc|disk|can|pole|shaft)\b"):
        return math.pi * d * d / 4 * h, "\u03c0 \u00d7 r\u00b2 \u00d7 h"
    return None


def volume(q):
    if not has(q, r"\bvolume\b|\bhow many (?:liters|litres|ml)\b") or has(q, r"\bgas\b|\batm\b|\bmol\b|\bdensity\b|\bweigh"):
        return None
    s = solid(q)
    if not s:
        return None
    v, how = s
    return say("**%s cm\u00b3**, which is %s" % (g(v / 1000, 4), "%s mL" % g(v / 1000, 4) if v < 1e6 else "%s liters" % g(v / 1e6, 4)), how)


def weight(q):
    k = next((k for k in sorted(SOLID, key=len, reverse=True) if has(q, r"\b%s\b" % k)), None)
    if not k or k == "water" or not has(q, r"\bweigh\w*\b|\bheavy\b|\bhow many (?:kg|grams)\b|\bmass\b"):
        return None
    s = solid(q)
    if not s:
        return None
    w = s[0] / 1000 * SOLID[k]
    fill = re.search(N + r"\s*%\s*infill\b|\binfill\s*(?:of\s*)?" + N, q, I)
    return say("About **%s**" % ("%s g" % g(w) if w < 1000 else "%s kg" % g(w / 1000)), "%s cm\u00b3 \u00d7 %s g/cm\u00b3 (%s)" % (g(s[0] / 1000, 4), g(SOLID[k]), k.upper() if k.upper() in PLASTIC else k), s[1], *(["That's solid. With %s%% infill it's a lot less: the slicer tells you exactly" % (fill[1] or fill[2])] if fill else ["Printed parts aren't solid, so they weigh less"] if k.upper() in PLASTIC else []))


def inch(q):
    m = re.search(r"(?<![\w./])(?:(\d+)[\s-]+)?(\d{1,2})/(2|4|8|16|32|64)\s*(?:of an\s+)?(?:inch(?:es)?|in\b|\")\.?", q, I)
    if m and has(q, r"\bmm\b|\bmillimet|\bcm\b|\bmetric\b"):
        x = int(m[1] or 0) + int(m[2]) / int(m[3])
        t = (m[1] + " " if m[1] else "") + "%s/%s" % (m[2], m[3])
        cm_ = has(q, r"\bcm\b|\bcentimet")
        return say("**%s**" % ("%s cm" % g(x * 2.54, 5) if cm_ else mm(x * 25.4) if abs(round(x * 25.4, 2) - x * 25.4) < 1e-9 else "%s mm" % g(x * 25.4, 5)), "%s inch = %s inch, \u00d7 25.4" % (t, g(x, 6)))
    m = re.search(N + r"\s*mm\b", q, I)
    if m and has(q, r"\bfraction|\bnearest\b.*\binch|\bdrill bit in inches\b|\bin (?:sixteenths|64ths|32nds)\b") and f(m[1]) < 2000:
        x, best = f(m[1]) / 25.4, []
        for d in (16, 32, 64):
            n = round(x * d)
            k = math.gcd(n, d) or 1
            best.append((n // k, d // k, abs(n / d - x) * 25.4))
        show = lambda n, d: ("%d " % (n // d) if n >= d else "") + ("%d/%d" % (n % d, d) if n % d else "") if d > 1 else str(n)
        a = best[0]
        z = min(best, key=lambda b: (round(b[2], 3), b[1]))
        return say("**%s inch**" % show(*z[:2]).strip(), "%s inch is %s" % (show(*z[:2]).strip(), "%s mm" % g(z[0] / z[1] * 25.4, 4)), *(["On a normal ruler, the closest is %s inch (%s mm)" % (show(*a[:2]).strip(), g(a[0] / a[1] * 25.4, 4))] if a[:2] != z[:2] and a[0] else []))


# ---------------------------------------------------------------- wood and metal
def cuts(q):
    if not has(q, r"\bcut ?list\b|\bhow many (?:boards|sheets|sticks|lengths|pieces of \w+|bars|pipes|2x4s)\b|\bcut\b.*\bfrom\b"):
        return None
    s = re.search(r"\bfrom\s+(?:an?\s+|the\s+)?" + N + r"\s*(mm|cm|m|in|inch(?:es)?|ft|feet|foot)?\s*(?:long\s+)?(?:boards?|bars?|sticks?|pipes?|lengths?|lumber|wood|extrusions?|rods?|pieces?|2x4s?)?", q, I) or re.search(r"\b" + N + r"\s*(mm|cm|m|in|inch(?:es)?|ft|feet|foot)\s+(?:long\s+)?(?:boards|bars|sticks|pipes|lumber|extrusions?|rods)\b", q, I)
    if not s:
        return None
    rest = q[:s.start()] + " " + q[s.end():]
    rows = re.findall(r"\b(\d{1,3})\s*(?:pieces?|pcs|x|\u00d7|of)?\s*(?:of|at|that are)?\s+" + N + r"\s*(mm|cm|m|in|inch(?:es)?|ft|feet|foot)\b", rest, I) or re.findall(r"\b(\d{1,3})\s*(?:x|\u00d7)\s*" + N + r"\s*(mm|cm|m|in|inch(?:es)?|ft|feet|foot)\b", rest, I)
    if not rows:
        return None
    u = (s[2] or rows[0][2]).lower()
    unit = {"inch": "in", "inches": "in", "feet": "ft", "foot": "ft"}.get(u, u)
    stock = f(s[1]) * MM[u]
    parts = sorted((f(b) * MM[c.lower()] for a, b, c in rows for _ in range(int(a))), reverse=True)
    k = re.search(r"\b(?:kerf|blade|saw)\D{0,12}" + N + r"\s*mm", q, I)
    kerf = f(k[1]) if k else 3.0
    if len(parts) > 200 or not parts:
        return None
    if parts[0] > stock + 1e-9:
        return say("**A piece is longer than the board**", "%s %s doesn't come out of %s %s" % (g(parts[0] / MM[u], 4), unit, g(stock / MM[u], 4), unit))
    low = math.ceil(sum(p + kerf for p in parts) / (stock + kerf) - 1e-9)

    def pack(order):
        bins = []
        for p in order:
            b = min((b for b in bins if sum(b) + kerf * len(b) + p <= stock + 1e-6), key=lambda b: stock - sum(b), default=None)
            if b is None:
                bins.append([p])
            else:
                b.append(p)
        return bins
    import random
    best, r = pack(parts), random.Random(1)
    for _ in range(3000 if len(parts) < 60 else 300):
        if len(best) <= low:
            break
        o = parts[:]
        for _ in range(r.randint(1, 6)):
            i, j = r.randrange(len(o)), r.randrange(len(o))
            o[i], o[j] = o[j], o[i]
        x = pack(o)
        best = x if len(x) < len(best) else best
    show = lambda b: "%s, with %s left" % (" + ".join(g(p / MM[u], 4) for p in b), g(max(0, stock - sum(b) - kerf * len(b)) / MM[u], 3) if stock - sum(b) - kerf * len(b) > 0.5 else "nothing")
    return say("**%d board%s**\n\n%s" % (len(best), "" if len(best) == 1 else "s", "\n".join("%d. %s" % (i + 1, show(b)) for i, b in enumerate(best))), "In %s, with %s mm lost at every saw cut" % (unit, g(kerf)), *(["It can't be done with fewer"] if len(best) == low else ["I tried 3,000 ways, but there could be a better one"]))


LUMBER = {**{"1x%d" % n: (0.75, w) for n, w in ((2, 1.5), (3, 2.5), (4, 3.5), (6, 5.5), (8, 7.25), (10, 9.25), (12, 11.25))}, **{"2x%d" % n: (1.5, w) for n, w in ((2, 1.5), (3, 2.5), (4, 3.5), (6, 5.5), (8, 7.25), (10, 9.25), (12, 11.25))}, "4x4": (3.5, 3.5), "4x6": (3.5, 5.5), "6x6": (5.5, 5.5)}


def lumber(q):
    m = re.search(r"\b([1246]x(?:2|3|4|6|8|10|12))s?\b(?!\s*x)", q, I)
    if not m or m[1].lower() not in LUMBER or not has(q, r"\breal(?:ly)?\b|\bactual(?:ly)?\b|\btrue\b") or not has(q, r"\bsize|\bbig|\bdimension|\bwide|\bthick|\bmeasure"):
        return None
    a, b = LUMBER[m[1].lower()]
    return say("**%s \u00d7 %s inches** (%d \u00d7 %d mm)" % (g(a), g(b, 4), round(a * 25.4), round(b * 25.4)), "The name is the size before it's dried and planed smooth")


def board_feet(q):
    if not has(q, r"\bboard (?:feet|foot)\b"):
        return None
    m = re.search(N + r"\s*(?:in|inch|\")?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(?:in|inch|\")?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(ft|feet|foot|in\b|inch(?:es)?|')?", q, I)
    if not m:
        return None
    n = re.search(r"\b(\d{1,3})\s+(?:boards?|pieces|pcs|of)\b", q[:m.start()], I)
    L = f(m[3]) / (12 if m[4] and m[4].lower().startswith("in") else 1)
    x = f(m[1]) * f(m[2]) * L / 12 * (int(n[1]) if n else 1)
    p = re.search(r"\$\s*" + N, q)
    return say("**%s board feet**" % g(x, 4) + (", so **$%.2f**" % (x * f(p[1])) if p else ""), "Thick \u00d7 wide (inches) \u00d7 long (feet) \u00f7 12", "It uses the name size, like 2x6, not the real size")


def wood_screw(q):
    L = lengths(q)
    if not has(q, r"\bscrews?\b") or not has(q, r"\b(?:how long|what length|which length|screw length|what size|length)\b") or not has(q, r"\bplywood\b|\bwood\b|\bboards?\b|\bmdf\b|\bpine\b|\b2x4\b") or not L:
        return None
    a, b = L[0], L[1] if len(L) > 1 else (38 if has(q, r"\b2x4\b") else None)
    best = 2.5 * a
    if b:
        best = min(best, a + b - 4)
    pick = max([x for x in (12, 16, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100) if x <= best + 1] or [12])
    return say("About **%d mm** long" % pick, "The part in the second board should be 1 to 1\u00bd times the first one's %s" % mm(a), *(["The two are %s together, so it doesn't poke out" % mm(a + b)] if b else ["Check that it doesn't poke out the other side"]), "Drill a hole first, as thick as the screw without its threads, so the wood doesn't split")


CUT = {"aluminum": 60, "aluminium": 60, "stainless": 12, "steel": 25, "brass": 45, "copper": 40, "cast iron": 20, "titanium": 12, "acrylic": 30, "plastic": 30, "hardwood": 60, "wood": 80}


def drill(q):
    k = next((k for k in CUT if has(q, r"\b%s\b" % k)), None)
    d = lengths(q)
    fr = re.search(r"(?<![\w.])(\d{1,2})/(\d{1,2})\s*(?:inch|in\b|\")", q, I)
    d = int(fr[1]) / int(fr[2]) * 25.4 if fr and int(fr[2]) else d[0] if d else None
    if not k or not d or not has(q, r"\bdrill\w*\b|\brpm\b") or not has(q, r"\bspeed\b|\brpm\b|\bhow fast\b") or not 0.3 <= d <= 80:
        return None
    n = 1000 * CUT[k] / (math.pi * d)
    r = min(3000, round(n, -2) if n > 400 else round(n, -1))
    return say("About **%s RPM**" % "{:,.0f}".format(r), "%d m a minute at the edge \u00f7 (\u03c0 \u00d7 %s)" % (CUT[k], mm(d)) + (", but 3,000 is enough" if n > 3000 else ""), {"stainless": "Slow, push hard, and use oil. If it only rubs, it gets harder and harder", "steel": "Use a drop of oil", "acrylic": "Slowly and lightly, or it melts and cracks", "wood": "Slower for hole saws and flat bits", "aluminum": "Clear the chips often, so they don't stick"}.get(k, "Drill a small hole first if it's over 6 mm"), "For normal steel bits (HSS). **Clamp the work down, and wear glasses**")


GRITS = (40, 60, 80, 120, 180, 220, 320, 400, 600, 800, 1000, 1500, 2000)


def sandpaper(q):
    if not has(q, r"\bsand(?:paper|ing)?\b|\bgrits?\b"):
        return None
    m = re.search(r"\bafter\s+(?:grit\s+)?(\d{2,4})\b", q, I)
    if m:
        x = next((n for n in GRITS if n >= 1.4 * int(m[1])), None)
        return say("**%d**" % x, "Go up by about 1\u00bd times. Skipping more leaves scratches that you only see later", "Wipe the dust off before each step") if x else None
    if not has(q, r"\bwhat|\bwhich|\bhow\b") or not has(q, r"\bgrit|\bsandpaper"):
        return None
    if has(q, r"\bprint|\bPLA\b|\bPETG\b|\bplastic\b"):
        return say("**120, then 220, then 400**", "For a shine go on to 800 and 2000, wet", "Sand PLA wet and gently: it melts if it gets warm")
    if has(q, r"\bwood|\bfurniture|\btable|\bstain|\bpaint"):
        return say("**80, then 120, then 180 or 220**", "Start at 120 if it's already smooth", "Go along the grain. Before stain, stop at 180: too smooth, and it won't soak in")
    if has(q, r"\bmetal|\baluminum|\bsteel"):
        return say("**120, then 220, then 400**", "Up to 1000 and polish, for a mirror")
    return None


def resin(q):
    if not has(q, r"\bepoxy\b|\bresin\b") or not has(q, r"\bhow much\b|\bneed\b|\bamount\b") or has(q, r"\bprinter\b|\bexposure\b"):
        return None
    s = solid(q)
    if not s:
        return None
    v = s[0] / 1000
    r = re.search(r"\b(\d)\s*:\s*(\d)\b", q)
    out = ["%s, plus 10%% that stays in the cup" % s[1], "That's about %s g" % g(v * 1.1 * 1.1)]
    if r:
        a, b = int(r[1]), int(r[2])
        out.insert(1, "Mix %s mL of A with %s mL of B" % (g(v * 1.1 * a / (a + b)), g(v * 1.1 * b / (a + b))))
    return say("About **%s mL**" % g(v * 1.1), *out, "Pour thick ones in layers: more than the label says gets hot enough to smoke or crack", "Gloves, glasses and fresh air")


STIFF = {"aluminum": (69, 240), "aluminium": (69, 240), "steel": (200, 250), "pine": (9, 35), "oak": (12, 50), "wood": (9, 35), "plywood": (8, 30), "acrylic": (3.0, 65), "pla": (3.3, 50), "petg": (2.0, 45), "abs": (2.1, 38)}


def beam(q):
    if not has(q, r"\b(?:bend\w*|deflect\w*|sag\w*|flex\w*)\b") or has(q, r"\bangle\b|\bdegrees?\b|\ballowance\b|\bpcb\b|\bresistor\b|\bsensor\b"):
        return None
    k = next((k for k in STIFF if has(q, r"\b%s\b" % k)), None)
    s = re.search(N + r"\s*(?:mm)?\s*(?:x|\u00d7|by)\s*" + N + r"\s*(mm|cm|in\b)?", q, I)
    w = re.search(N + r"\s*(kg|lbs?|pounds|N|g)\b", q)
    rest = q[:s.start()] + " " + q[s.end():] if s else q
    L = lengths(rest)
    rod = None if s else re.search(N + r"\s*(mm|cm)\s*(?:diameter|dia\b|thick|round)?\s*(?:\w+\s+)?(?:rod|bar|shaft)\b", q, I)
    if not k or not w or not (s or rod) or not L:
        return None
    E, y = STIFF[k]
    F = f(w[1]) * {"kg": 9.81, "g": 0.00981, "N": 1}.get(w[2], 4.448)
    if s:
        u = MM.get((s[3] or "mm").lower(), 1)
        b, h = f(s[1]) * u, f(s[2]) * u
        In, c = b * h ** 3 / 12, h / 2
        t = re.search(N + r"\s*mm\s*walls?\b|\bwalls?\D{0,10}" + N + r"\s*mm", q, I)
        if t and has(q, r"\btube|\bhollow|\bsquare tub"):
            t = f(t[1] or t[2])
            In -= (b - 2 * t) * (h - 2 * t) ** 3 / 12
        L = [x for x in L if not (t and x == t)] if isinstance(t, float) else L
    else:
        d = f(rod[1]) * MM[rod[2].lower()]
        In, c = math.pi * d ** 4 / 64, d / 2
        L = [x for x in L if x != d]
    if not L or not In:
        return None
    L = max(L)
    one_end = has(q, r"\bcantilever\b|\bone (?:end|side)\b|\bsticking out\b|\bsticks out\b|\bfrom (?:a|the) wall\b")
    bend = F * L ** 3 / ((3 if one_end else 48) * E * 1000 * In)
    stress = F * L * c / (In * (1 if one_end else 4))
    return say("It bends about **%s**" % mm(bend) + (" and **would break or stay bent**" if stress > y else ""), "Held at %s, with the weight %s" % (("one end", "at the other end") if one_end else ("both ends", "in the middle")), "F \u00d7 L\u00b3 \u00f7 (%d \u00d7 E \u00d7 I), with E = %s GPa and I = %s mm\u2074" % (3 if one_end else 48, g(E), "{:,.0f}".format(In)), "The stress is %s MPa, and %s gives up at about %d" % (g(stress), k.upper() if k.upper() in PLASTIC else k, y), "Twice as tall bends 8 times less", *(["Printed parts are weaker, mostly between the layers"] if k.upper() in PLASTIC else []), "**Don't use this for anything that people stand on or under**")


def sheet(q):
    if not has(q, r"\bbend (?:allowance|deduction)\b|\bsheet metal\b.*\bbend"):
        return None
    a = re.search(N + r"\s*(?:\u00b0|degrees?|deg)", q, I)
    r = re.search(r"\bradius\s*(?:of|is|=)?\s*" + N + r"|" + N + r"\s*(?:mm)?\s*(?:inside\s+|bend\s+)?radius", q, I)
    L = lengths(q)
    if not L:
        return None
    a, R = f(a[1]) if a else 90, f(r[1] or r[2]) if r else None
    t = next((x for x in L if x != R), L[0])
    R = R if R is not None else t
    K = 0.33 if R < t else 0.4 if R < 3 * t else 0.5
    ba = math.radians(a) * (R + K * t)
    out = say("Bend allowance **%s**" % mm(ba) + (", bend deduction **%s**" % mm(2 * (R + t) * math.tan(math.radians(a / 2)) - ba) if a < 170 else ""), "Angle in radians \u00d7 (radius + K \u00d7 thickness), with K = %s" % g(K), "%s thick, %s\u00b0, inside radius %s%s" % (mm(t), g(a), mm(R), "" if r else " (I took the thickness, like most people do)"), "Flat length = the two outside lengths \u2212 the deduction", "Bend a test piece first: K depends on your metal and machine")
    return out


# ---------------------------------------------------------------- moving things
def belt(q):
    if not has(q, r"\bbelts?\b") or not has(q, r"\blength\b|\bhow long\b") or not has(q, r"\bteeth\b|\btooth\b|\bpulleys?\b"):
        return None
    t = [int(x) for x in re.findall(r"\b(\d{1,3})[- ]?(?:tooth|teeth|t)\b", q, I)]
    t += [int(x) for x in re.findall(r"\b(\d{1,3})\s+and\s+(?=\d{1,3}[- ]?(?:tooth|teeth))", q, I)]
    p = re.search(r"\b(?:GT|HTD|pitch\s*)(\d)\b", q, I) or re.search(r"\b(\d)\s*mm pitch\b", q, I)
    p = int(p[1]) if p else 2
    L = [x for x in lengths(re.sub(r"\b\d\s*mm pitch\b", "", q)) if x > 5]
    if not t or not L:
        return None
    a, b = (t + t)[:2]
    c = max(L)
    d1, d2 = a * p / math.pi, b * p / math.pi
    if c <= (d1 + d2) / 2:
        return None
    x = 2 * c + math.pi * (d1 + d2) / 2 + (d2 - d1) ** 2 / (4 * c)
    n = round(x / p)
    c2 = c + (n * p - x) / 2
    return say("**%d mm** (%d teeth)" % (n * p, n), "2 \u00d7 distance + half of both circles = %s" % mm(x), "With that belt, put them **%s** apart" % mm(c2), "For a %d mm pitch, like GT%d" % (p, p), "Leave a way to tighten it, about 2 mm")


def leadscrew(q):
    if not has(q, r"\blead ?screws?\b|\bball ?screws?\b|\bT8\b") or has(q, r"\bheat\b"):
        return None
    m = re.search(N + r"\s*mm\s*(?:lead|per (?:turn|rev\w*)|pitch)\b", q, I) or re.search(r"\b(?:lead|pitch)\s*(?:of|is|=)?\s*" + N, q, I)
    p, rpm = f(m[1]) if m else 8.0, one(q, r"rpm")
    if not p:
        return None
    if rpm:
        return say("**%s mm/s**" % g(p * rpm / 60), "%s mm each turn \u00d7 %s turns a minute \u00f7 60" % (g(p), g(rpm)))
    return None                                                  # (steps for each mm are in workshop.py)


def balance(q):
    if not has(q, r"\bcent(?:er|re) of (?:gravity|mass)\b|\bbalance point\b"):
        return None
    r = re.findall(N + r"\s*(kg|g|lbs?|N)\s+(?:\w+\s+){0,2}?(?:at|@)\s+" + N + r"\s*(mm|cm|m|in|inch(?:es)?|ft)\b", q, I)
    if len(r) < 2 or len({x[1].lower() for x in r}) > 1 or len({x[3].lower() for x in r}) > 1:
        return None
    w = [(f(a), f(b)) for a, _, b, _ in r]
    t = sum(a for a, _ in w)
    return say("At **%s %s**" % (g(sum(a * b for a, b in w) / t, 4), r[0][3]), "(%s) \u00f7 %s" % (" + ".join("%s \u00d7 %s" % (g(a), g(b)) for a, b in w), g(t, 4)), "Keep it between the wheels, and low, so your robot doesn't tip")


TOOLS = [insert, bolt, print_cost, per_spool, trouble, settings, which_plastic, volumetric, layers, e_steps, flow, shrink, clearance, bed_fit, scale_model, resin, volume, weight, inch, cuts, lumber, board_feet, wood_screw, drill, sandpaper, beam, sheet, belt, leadscrew, balance]
MAKING = re.compile(r"```|^\s*(?:write|draw|code|program|generate|remind)\b|^\s*(?:make|design|create|build)\s+(?:me\s+)?(?:an?\s+)?(?:3d|stl|model|box|bracket|case|poem|story|essay)\b|\b(?:essay|story|poem|python|javascript)\b", I)


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 600 or MAKING.search(q):
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError):
            r = None
        if r:
            return r
    return None
