"""Extra features 371 to 390: the Parts page. Twenty ready-made parts for a 3D printer. You set the sizes, OpenSCAD builds
the real thing on this computer, and it's measured and checked for holes before you can download it. All sizes are in mm."""
import base64
import collections
import hashlib
import json
import math
import os
import re
import struct
import threading

TOP = "$fn = 72;\nmodule plate(x, y, z, r) { translate([r, r, 0]) linear_extrude(z) offset(r = r) square([x - 2 * r, y - 2 * r]); }\n"


def size(key, label, low, high, start, step=1):
    return {"key": key, "label": label, "low": low, "high": high, "start": start, "step": step}


def pick(key, label, options, start):
    return {"key": key, "label": label, "options": options, "start": start}


class Cant(ValueError):
    """Something to tell the person."""


def check(ok, why):
    if not ok:
        raise Cant(why)


def box(p):
    x, y = p["l"] + 2 * p["w"], p["d"] + 2 * p["w"]
    return """difference() { plate(%(x)g, %(y)g, %(z)g, 3); translate([%(w)g, %(w)g, %(w)g]) plate(%(l)g, %(d)g, %(z)g, 1.5); }
// the lid, upside down, beside it
translate([%(x)g + 8, 0, 0]) { plate(%(x)g, %(y)g, %(w)g, 3); translate([%(w)g + %(gap)g, %(w)g + %(gap)g, 0]) difference() { plate(%(l)g - 2 * %(gap)g, %(d)g - 2 * %(gap)g, %(w)g + 4, 1.5); translate([1.6, 1.6, %(w)g]) plate(%(l)g - 2 * %(gap)g - 3.2, %(d)g - 2 * %(gap)g - 3.2, 9, 0.5); } }""" % {**p, "x": x, "y": y, "z": p["h"] + p["w"], "gap": p["gap"] / 2}


def case(p):
    x, y, z = p["l"] + 2 * p["w"], p["d"] + 2 * p["w"], p["h"] + p["w"]
    at = [(p["w"] + a, p["w"] + b) for a in (3.5, p["l"] - 3.5) for b in (3.5, p["d"] - 3.5)]
    posts = " ".join("translate([%g, %g, 0]) cylinder(d = 8, h = %g);" % (a, b, z) for a, b in at)
    holes = " ".join("translate([%g, %g, %g]) cylinder(d = 2.8, h = 99);" % (a, b, max(p["w"], z - 12)) for a, b in at)
    lid = " ".join("translate([%g, %g, -1]) cylinder(d = 3.4, h = 99);" % (a, b) for a, b in at)
    cable = "translate([-1, %g, %g]) rotate([0, 90, 0]) cylinder(d = %g, h = %g);" % (y / 2, p["w"] + p["h"] / 2, p["c"], p["w"] + 2) if p["c"] else ""
    check(p["c"] <= p["h"] - 2, "The cable hole is bigger than the case is high. Make the case higher, or the hole smaller.")
    return """difference() { union() { difference() { plate(%g, %g, %g, 3); translate([%g, %g, %g]) plate(%g, %g, 999, 1); } intersection() { plate(%g, %g, %g, 3); union() { %s } } } %s %s }
// the lid
translate([%g, 0, 0]) difference() { plate(%g, %g, %g, 3); %s }""" % (x, y, z, p["w"], p["w"], p["w"], p["l"], p["d"], x, y, z, posts, holes, cable, x + 8, x, y, p["w"], lid)


def tray(p):
    n, m, w = int(p["n"]), int(p["m"]), p["w"]
    a, b = (p["l"] - w * (n + 1)) / n, (p["d"] - w * (m + 1)) / m
    check(min(a, b) >= 5, "Those spaces are too small. Use fewer of them, or a bigger tray.")
    r = min(2.5, a / 3, b / 3)
    # (cut out flat and then pulled up: 60 times faster than cutting 64 holes into a solid)
    hole = lambda i, j: "translate([%g, %g]) offset(r = %g) square([%g, %g]);" % (w + i * (a + w) + r, w + j * (b + w) + r, r, a - 2 * r, b - 2 * r)
    return "plate(%g, %g, %g, 3);\nlinear_extrude(%g) difference() { translate([3, 3]) offset(r = 3) square([%g, %g]); %s }" % (p["l"], p["d"], w, p["h"], p["l"] - 6, p["d"] - 6, " ".join(hole(i, j) for i in range(n) for j in range(m)))


def bracket(p):
    a, b, w, t = p["a"], p["b"], p["w"], p["t"]
    check(p["hole"] + 4 <= w, "The holes are too big for that width.")
    rib = min(a, b) * 0.45
    hx, hy = t + (a - t) * 0.66, t + (b - t) * 0.66
    return """difference() { union() { cube([%(a)g, %(w)g, %(t)g]); cube([%(t)g, %(w)g, %(b)g]);
  for (y = [0, %(w)g - %(s)g]) translate([%(t)g - 0.01, y + %(s)g, %(t)g - 0.01]) rotate([90, 0, 0]) linear_extrude(%(s)g) polygon([[0, 0], [%(r)g, 0], [0, %(r)g]]); }
  translate([%(x)g, %(w)g / 2, -1]) cylinder(d = %(hole)g, h = 99); translate([-1, %(w)g / 2, %(y)g]) rotate([0, 90, 0]) cylinder(d = %(hole)g, h = 99); }""" % {**p, "s": max(2, min(t, w / 5)), "r": rib, "x": hx, "y": hy}


def hook(p):
    t, d, h = p["t"], p["d"], p["h"]
    check(h >= p["lip"] + 28, "The back has to be at least 28 mm higher than the front.")
    return """difference() { linear_extrude(%(w)g) offset(r = 1.2) offset(r = -1.2) union() { square([%(t)g, %(h)g]); square([%(d)g + 2 * %(t)g, %(t)g]); translate([%(d)g + %(t)g, 0]) square([%(t)g, %(lip)g + %(t)g]); translate([%(t)g - 0.01, %(t)g - 0.01]) polygon([[0, 0], [%(k)g, 0], [0, %(k)g]]); }
  for (y = [%(lip)g + %(t)g + 9, %(h)g - 8]) translate([-1, y, %(w)g / 2]) rotate([0, 90, 0]) { cylinder(d = %(hole)g, h = 99); } }""" % {**p, "k": min(d * 0.45, 8)}


def clip(p):
    c, t = p["c"] + 0.4, p["t"]
    o = c + 2 * t
    tab = p["hole"] + 8
    return """difference() { linear_extrude(%(w)g) difference() { union() { translate([0, %(o)g / 2]) circle(d = %(o)g); translate([-%(o)g / 2, 0]) square([%(o)g, %(o)g / 4]); square([%(o)g / 2 + %(tab)g, %(t)g + 1]); } translate([0, %(o)g / 2]) circle(d = %(c)g); translate([-%(gap)g / 2, %(o)g / 2]) square([%(gap)g, %(o)g]); }
  translate([%(o)g / 2 + %(tab)g / 2, -1, %(w)g / 2]) rotate([-90, 0, 0]) cylinder(d = %(hole)g, h = 99); }""" % {**p, "o": o, "c": c, "gap": c * 0.72, "tab": tab}


def shaft(d, flat):
    """A round hole, with a flat side if the shaft has one."""
    return "circle(d = %g);" % (d + 0.2) if not flat else "difference() { circle(d = %g); translate([%g, -50]) square([50, 100]); }" % (d + 0.2, d / 2 - flat + 0.1)


def knob(p):
    check(p["s"] + 5 <= p["d"], "The shaft is too thick for that knob.")
    check(p["h"] >= 8, "Make it at least 8 mm high.")
    n = int(p["n"])
    grips = "difference() { circle(d = %g); for (i = [0 : %d]) rotate(i * %g) translate([%g, 0]) circle(d = %g, $fn = 24); }" % (p["d"], n - 1, 360 / n, p["d"] / 2 + 0.6, min(5, math.pi * p["d"] / n * 0.6))
    # the solid bottom, then the rest with the shaft's hole already in it
    return "translate([0, 0, 1.5]) mirror([0, 0, 1]) linear_extrude(1.5, scale = %g) %s\ntranslate([0, 0, 1.5]) linear_extrude(1.5) %s\ntranslate([0, 0, 3]) linear_extrude(%g) difference() { %s %s }" % (1 - 3 / p["d"], grips, grips, p["h"] - 3, grips, shaft(p["s"], p["f"]))


def spacer(p):
    check(p["o"] >= p["i"] + 1.6, "The hole is too big: there has to be some wall left.")
    n = int(p["n"])
    return "linear_extrude(%g) for (i = [0 : %d]) translate([(i %% 5) * %g, floor(i / 5) * %g]) difference() { circle(d = %g); circle(d = %g); }" % (p["h"], n - 1, p["o"] + 4, p["o"] + 4, p["o"], p["i"])


def gear_points(z, m, play=0.1):
    """The outline of a gear with real (involute) teeth, 20 degrees, so two of them roll without slipping."""
    a = math.radians(20)
    r, rb, ra, rf = m * z / 2, m * z / 2 * math.cos(a), m * (z / 2 + 1), m * (z / 2 - 1.25)
    inv = lambda x: math.tan(x) - x
    half = math.pi / (2 * z) - play / (2 * r) + inv(a)              # half a tooth, as an angle at the base circle
    side = [(rf, half)] if rf < rb else []
    n = 8 if z <= 40 else 5
    for i in range(n + 1):
        q = max(rb, rf) + (ra - max(rb, rf)) * i / n
        side.append((q, half - inv(math.acos(min(1, rb / q)))))
    out = []
    for k in range(z):
        c = 2 * math.pi * k / z
        out += [(q * math.cos(c - t), q * math.sin(c - t)) for q, t in side] + [(q * math.cos(c + t), q * math.sin(c + t)) for q, t in side[::-1]]
    return out


def gear(p):
    z, m = int(p["z"]), p["m"]
    root = m * (z - 2.5)
    check(root >= p["b"] + 3, "The hole is too big for this gear. Use more teeth, or bigger ones.")
    return "linear_extrude(%g) difference() { polygon([%s]); %s }" % (p["h"], ",".join("[%.3f,%.3f]" % x for x in gear_points(z, m)), shaft(p["b"], p["f"]))


def wheel(p):
    d, w, s = p["d"], p["w"], int(p["n"])
    hub = max(p["b"] + 6, 12)
    check(d >= hub + 22, "The wheel is too small for that shaft.")
    r = d / 2
    gap = (r - 5) - hub / 2
    holes = "".join("rotate(%g) translate([%g, 0, -1]) cylinder(d = %g, h = 99);" % (360 * (i + 0.5) / s, hub / 2 + gap / 2, min(gap * 0.8, 2 * (hub / 2 + gap / 2) * math.sin(math.pi / s) - 3)) for i in range(s))
    return "difference() { cylinder(d = %g, h = %g, $fn = 120); translate([0, 0, %g]) rotate_extrude($fn = 120) translate([%g, 0]) circle(d = %g, $fn = 24); translate([0, 0, -1]) linear_extrude(99) { %s } %s }" % (d, w, w / 2, r + 0.4, min(4, w * 0.55), shaft(p["b"], p["f"]), holes)


def hose(p):
    a, b, w, l = p["a"], p["b"], p["w"], p["l"]
    check(min(a, b) > 2 * w + 2, "The walls are too thick for that tube.")
    m = max(6, abs(a - b) * 0.8)
    pts = [(a / 2 - w, 0), (a / 2, 0), (a / 2, l), (b / 2, l + m), (b / 2, 2 * l + m), (b / 2 - w, 2 * l + m), (b / 2 - w, l + m), (a / 2 - w, l)]
    return "rotate_extrude($fn = 96) polygon([%s]);" % ", ".join("[%g, %g]" % x for x in pts)


def funnel(p):
    a, b, w = p["a"], p["b"], p["w"]
    check(a >= b + 15 and b > 2 * w + 2, "The top has to be at least 15 mm wider than the tube, and the tube wider than its walls.")
    cone = (a - b) / 2
    pts = [(a / 2 - w * 1.3, 0), (a / 2, 0), (a / 2, 3), (b / 2, 3 + cone), (b / 2 - 0.5, 3 + cone + p["s"]), (b / 2 - w - 0.5, 3 + cone + p["s"]), (b / 2 - w, 3 + cone - w * 0.4), (a / 2 - w * 1.4, 3 - w * 0.4)]
    return "rotate_extrude($fn = 120) polygon([%s]);" % ", ".join("[%g, %g]" % x for x in pts)


def vase(p):
    n = int(p["n"])
    k = p["t"] / p["b"]
    shape = "offset(r = 4) offset(r = -4) circle(d = %g, $fn = %d);" % (p["b"], n)
    ex = "linear_extrude(height = %g, twist = %g, scale = %g, slices = %d)" % (p["h"], p["tw"], k, int(p["h"] / 1.5))
    return "$fn = 48;\ndifference() { %s { %s } intersection() { %s offset(r = -%g) { %s } translate([-500, -500, 2]) cube([1000, 1000, 1000]); } }" % (ex, shape, ex, p["w"] / min(1, k) if k < 1 else p["w"], shape)


def pot(p):
    d, h, w = p["d"], p["h"], p["w"]
    b = d * 0.72
    holes = "".join("rotate(%d) translate([%g, 0, -1]) cylinder(d = 6, h = 20);" % (i * 72, b * 0.28) for i in range(5))
    s = b + 24
    return "difference() { union() { cylinder(d1 = %g, d2 = %g, h = %g, $fn = 120); translate([0, 0, %g]) cylinder(d = %g, h = %g, $fn = 120); } translate([0, 0, %g]) cylinder(d1 = %g, d2 = %g, h = %g, $fn = 120); %s }\n// the saucer\ntranslate([%g, 0, 0]) difference() { cylinder(d1 = %g, d2 = %g, h = 14, $fn = 120); translate([0, 0, 2.4]) cylinder(d1 = %g, d2 = %g, h = 14, $fn = 120); }" % (b, d, h, h - 10, d + 4, 10, w, b - 2 * w, d - 2 * w, h - w + 0.01, holes, d / 2 + s / 2 + 12, s - 8, s, s - 8 - 2 * w, s - 2 * w + 1)


def stand(p):
    t, a = 5, math.radians(p["a"])
    x0 = p["t"] + t
    bx, by = x0 + p["h"] * math.cos(a), p["h"] * math.sin(a)
    mx, my = x0 + 0.62 * p["h"] * math.cos(a), 0.62 * p["h"] * math.sin(a)
    foot = max(bx + 12, x0 + 45)
    line = lambda a_, b_: "hull() { translate([%g, %g]) circle(d = %g, $fn = 32); translate([%g, %g]) circle(d = %g, $fn = 32); }" % (*a_, t, *b_, t)
    return "translate([%g, %g, 0]) linear_extrude(%g) { %s %s %s %s }" % (t / 2, t / 2, p["w"], line((0, 0), (foot, 0)), line((0, 0), (0, 14)), line((x0, 0), (bx, by)), line((mx, my), (foot, 0)))


def cup(p):
    n, a = int(p["n"]), p["d"] + 2 * p["w"]
    R = a / math.sqrt(3)
    one = lambda d, z, h: "translate([0, 0, %g]) rotate(30) cylinder(d = %g, h = %g, $fn = 6);" % (z, 2 * d / math.sqrt(3), h)
    return "difference() { union() { %s } %s }" % (" ".join("translate([%g, 0, 0]) { %s }" % (i * (a - p["w"]), one(a, 0, p["h"])) for i in range(n)), " ".join("translate([%g, 0, 0]) { %s }" % (i * (a - p["w"]), one(p["d"], 2, 999)) for i in range(n))) if R else ""


def tag(p):
    t = re.sub(r"[^A-Za-z0-9 .,!?&+'-]", "", p["text"]).strip()[:20]
    check(t, "Write a name first, with normal letters or numbers.")
    s = p["s"]
    word = 'text("%s", size = %g, font = "Liberation Sans:style=Bold", $fn = 32);' % (t, s)
    return "difference() { linear_extrude(%g) union() { offset(r = 4) hull() { %s } translate([-7, %g]) circle(d = 13); } translate([-7, %g, -1]) cylinder(d = 5, h = 99); }\ntranslate([0, 0, %g]) linear_extrude(1.41) { %s }" % (p["t"], word, s / 2, s / 2, p["t"] - 0.01, word)


def corner(p):
    l, w = p["l"], p["w"]
    return "difference() { hull() { for (x = [3, %(l)g + %(w)g - 0.5]) for (y = [3, %(l)g + %(w)g - 0.5]) translate([x, y, 0]) cylinder(r = x == 3 && y == 3 ? 3 : 0.5, h = %(h)g + %(w)g); } translate([%(w)g, %(w)g, %(w)g]) cube([999, 999, 999]); translate([%(k)g, %(k)g, -1]) cylinder(d = 0.01, h = 0.01); }" % {**p, "k": l}


def fit(p):
    d, n = p["d"], 6
    a = d + 8
    holes = " ".join('translate([%g, %g, -1]) cylinder(d = %g, h = 99); translate([%g, 4.5, %g]) linear_extrude(9) text("%s", size = 5, halign = "center", valign = "center", font = "Liberation Sans:style=Bold", $fn = 16);' % (a * (i + 0.5), 9 + a / 2, d + 0.1 * (i + 1), a * (i + 0.5), p["h"] - 0.6, "0.%d" % (i + 1)) for i in range(n))
    return "difference() { plate(%g, %g, %g, 2); %s }\n// the peg\ntranslate([%g, %g, 0]) { cylinder(d1 = %g, d2 = %g, h = 0.6); translate([0, 0, 0.6]) cylinder(d = %g, h = %g); }" % (a * n, a + 11, p["h"], holes, d / 2 + 2, a + 11 + d / 2 + 6, d - 1.2, d, d, p["h"] + 11.4)


CELLS = {"AA": (14.5, 50.5), "AAA": (10.5, 44.5), "18650": (18.6, 65.2), "9V": (17.5, 48.5), "C": (26.2, 50.0), "D": (34.2, 61.5)}


def battery(p):
    d, l = CELLS[p["cell"]]
    d, l, n, w = d + 0.6, l + 1.0, int(p["n"]), 2
    if p["cell"] == "9V":
        a, b = 26.5 + 0.8, d
        return "difference() { plate(%g, %g, %g, 2); %s }" % (a + 2 * w, n * (b + w) + w, 28, " ".join("translate([%g, %g, 2]) cube([%g, %g, 99]);" % (w, w + i * (b + w), a, b) for i in range(n)))
    return "difference() { plate(%g, %g, %g, 2); %s }" % (n * (d + 1.2) + 2 * w - 1.2, l + 2 * w, d * 0.62 + 2, " ".join("translate([%g, %g, %g]) rotate([-90, 0, 0]) cylinder(d = %g, h = %g);" % (w + d / 2 + i * (d + 1.2), w, 2 + d / 2, d, l) for i in range(n)))


W = lambda start=2: size("w", "Wall thickness", 1.2, 6, start, 0.2)
FLAT = size("f", "Flat side on the shaft (0 = round)", 0, 2, 0, 0.1)
PARTS = {   # id: (number, name, what it is, sizes, builder, printing tip)
    "box": (371, "Box with a lid", "You set the size of the inside", [size("l", "Inside length", 15, 180, 60), size("d", "Inside depth", 15, 180, 40), size("h", "Inside height", 8, 150, 30), W(), size("gap", "Room for the lid", 0.1, 0.8, 0.4, 0.1)], box, "The lid prints beside it. If it's too tight, give it 0.1 more room."), "case": (372, "Electronics case", "Four posts for M3 screws, a lid, and a hole for a cable", [size("l", "Inside length", 35, 180, 80), size("d", "Inside depth", 30, 180, 60), size("h", "Inside height", 12, 100, 25), W(), size("c", "Cable hole (0 = none)", 0, 25, 8)], case, "Use M3 screws, 12 to 16 mm long, straight into the plastic. The posts take 8 mm in each corner."),
    "tray": (373, "Tray with spaces", "For screws, parts or a drawer", [size("l", "Length", 40, 220, 150), size("d", "Depth", 40, 220, 100), size("h", "Height", 8, 80, 25), size("n", "Spaces across", 1, 8, 4), size("m", "Spaces deep", 1, 8, 2), size("w", "Wall thickness", 1.2, 4, 1.6, 0.2)], tray, "No supports needed."), "bracket": (374, "L-bracket", "Two holes, and ribs that make it stiff", [size("a", "Leg on the bed", 20, 150, 40), size("b", "Standing leg", 20, 150, 40), size("w", "Width", 12, 80, 25), size("t", "Thickness", 2, 10, 4, 0.5), size("hole", "Screw holes", 2, 10, 4.5, 0.1)], bracket, "Lay it on its side to print it: then the layers can't split at the corner."),
    "hook": (375, "Wall hook", "With two screw holes", [size("d", "Depth inside", 10, 80, 30), size("h", "Height of the back", 45, 160, 70), size("lip", "Height of the front", 5, 60, 15), size("w", "Width", 10, 50, 18), size("t", "Thickness", 3, 10, 5, 0.5), size("hole", "Screw holes", 3, 7, 4.5, 0.1)], hook, "It lies on its side already. Print it that way, or it snaps between the layers."), "clip": (376, "Cable clip", "The cable snaps in from the top", [size("c", "Cable thickness", 3, 25, 6, 0.5), size("w", "Width", 5, 30, 10), size("t", "Thickness", 1.6, 4, 2.2, 0.2), size("hole", "Screw hole", 2.5, 6, 3.6, 0.1)], clip, "PETG bends better than PLA here."),
    "knob": (377, "Knob", "For a potentiometer or a machine", [size("d", "Width", 12, 60, 28), size("h", "Height", 8, 40, 16), size("s", "Shaft", 3, 10, 6, 0.1), size("f", "Flat side on the shaft (0 = round)", 0, 2.5, 1.5, 0.1), size("n", "Grips", 6, 24, 12)], knob, "The top is on the bed, so it comes out smooth."), "spacer": (378, "Spacers and washers", "As many as you need, in one print", [size("o", "Outside", 5, 50, 10, 0.5), size("i", "Hole", 1.5, 45, 3.4, 0.1), size("h", "Height", 0.6, 80, 10, 0.2), size("n", "How many", 1, 25, 4)], spacer, "For M3 use a 3.4 mm hole, for M4 4.5, and for M5 5.5."),
    "gear": (379, "Gear", "Real involute teeth. Two with the same tooth size run together", [size("z", "Teeth", 10, 80, 20), size("m", "Tooth size (module)", 0.8, 4, 2, 0.1), size("h", "Thickness", 3, 30, 8), size("b", "Shaft", 2, 20, 5, 0.1), FLAT], gear, "Put two gears (teeth 1 + teeth 2) \u00d7 module \u00f7 2 apart. Print slowly, with 4 walls."), "wheel": (380, "Wheel", "With a groove for an O-ring as a tire", [size("d", "Width across", 35, 180, 65), size("w", "Thickness", 5, 40, 12), size("b", "Shaft", 2, 12, 5.4, 0.1), size("f", "Flat side on the shaft (0 = round)", 0, 2.5, 0.9, 0.1), size("n", "Holes in it", 3, 8, 5)], wheel, "A rubber band works as a tire too."),
    "hose": (381, "Hose adapter", "From one tube to another", [size("a", "Outside of end 1", 8, 100, 35, 0.5), size("b", "Outside of end 2", 8, 100, 25, 0.5), size("l", "Length of each end", 10, 60, 25), size("w", "Wall thickness", 1.2, 5, 2, 0.2)], hose, "Measure inside your hose, and make that end the same or 0.3 mm smaller."), "funnel": (382, "Funnel", "Prints upside down, with no supports", [size("a", "Top", 40, 180, 90), size("b", "Tube", 6, 50, 14), size("s", "Tube length", 10, 60, 30), size("w", "Wall thickness", 0.8, 3, 1.2, 0.2)], funnel, "Not for food or drinks: germs hide between the layers."),
    "vase": (383, "Twisted vase", "Pick how many sides, and how much it turns", [size("n", "Sides", 3, 12, 6), size("b", "Bottom", 30, 140, 60), size("t", "Top", 30, 180, 85), size("h", "Height", 40, 240, 140), size("tw", "Twist (degrees)", 0, 240, 90), size("w", "Wall thickness", 0.8, 4, 1.6, 0.2)], vase, "To hold water, use 3 walls and print a bit hotter."), "pot": (384, "Plant pot and saucer", "With holes, so the roots don't drown", [size("d", "Top", 50, 180, 100), size("h", "Height", 40, 180, 90), size("w", "Wall thickness", 1.6, 5, 2.4, 0.2)], pot, "PETG lasts longer in the sun and with water."),
    "stand": (385, "Phone stand", "Lean it as much as you like", [size("w", "Width", 30, 120, 70), size("h", "Back height", 50, 160, 90), size("a", "Angle", 45, 80, 65), size("t", "Room for the phone", 8, 25, 13)], stand, "It lies on its side already, so it needs no supports."), "cup": (386, "Pen cups", "Six-sided, one or more in a row", [size("d", "Inside", 25, 90, 50), size("h", "Height", 30, 160, 95), size("n", "Cups", 1, 4, 2), W(1.6)], cup, "2 walls and no infill is enough."),
    "tag": (387, "Name tag", "Raised letters, and a hole for a key ring", [{"key": "text", "label": "Text", "text": True, "start": "Robot"}, size("s", "Letter size", 8, 40, 14), size("t", "Thickness", 1.6, 5, 2.4, 0.2)], tag, "Change the color where the letters start, and they stand out."), "corner": (388, "Corner guard", "For a table or a box", [size("l", "Length of each side", 15, 80, 30), size("h", "Height", 10, 80, 30), W(2.4)], corner, "TPU is soft, so it's best here. Double-sided tape holds it."),
    "fit": (389, "Fit test", "Finds how much room your printer needs", [size("d", "Peg", 5, 25, 10), size("h", "Thickness", 4, 15, 6)], fit, "Try the peg in every hole. The number under the one that fits is your gap: use it for lids and axles."), "battery": (390, "Battery tray", "Holds them, but has no contacts", [pick("cell", "Battery", list(CELLS), "AA"), size("n", "How many", 1, 8, 4)], battery, "Never let the two ends of an 18650 touch metal at the same time."),
}


def values(part, given):
    """The sizes, all inside their limits."""
    out = {}
    for s in PARTS[part][3]:
        v = given.get(s["key"], s["start"]) if isinstance(given, dict) else s["start"]
        if "options" in s:
            check(v in s["options"], "Pick one from the list.")
            out[s["key"]] = v
        elif "text" in s:
            out[s["key"]] = str(v)[:40]
        else:
            try:
                v = float(v)
            except (TypeError, ValueError):
                raise Cant("%s has to be a number." % s["label"])
            check(not math.isnan(v) and s["low"] <= v <= s["high"], "%s goes from %g to %g." % (s["label"], s["low"], s["high"]))
            out[s["key"]] = round(v, 3) if s["step"] % 1 else round(v)
    return out


def code(part, p):
    note = ", ".join("%s: %s" % (s["label"], p[s["key"]]) for s in PARTS[part][3] if "text" not in s)
    return "// %s, from Akshaj Chatbot. Sizes in mm.\n// %s\n%s%s\n" % (PARTS[part][1], note, TOP, PARTS[part][4](p))


def solid(tris):
    """Volume in cm3 and surface in cm2."""
    v = a = 0.0
    for (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) in tris:
        v += x1 * (y2 * z3 - y3 * z2) - x2 * (y1 * z3 - y3 * z1) + x3 * (y1 * z2 - y2 * z1)
        ax, ay, az, bx, by, bz = x2 - x1, y2 - y1, z2 - z1, x3 - x1, y3 - y1, z3 - z1
        a += math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx) / 2
    return abs(v) / 6000, a / 100


class Shop:
    """Builds one part at a time, and keeps the last ones."""
    def __init__(self):
        self.lock, self.done = threading.Lock(), collections.OrderedDict()

    def make(self, part, given):
        import threed
        if part not in PARTS:
            raise Cant("There's no part like that.")
        p = values(part, given)
        key = hashlib.sha256(json.dumps([part, p], sort_keys=True).encode()).hexdigest()[:24]
        with self.lock:
            if key not in self.done:
                for a, b in ((72, 120), (64, 96), (90, 132), (50, 100)):      # (at a few sizes, two edges land on the same spot and leave a tiny hole. A slightly different roundness fixes that)
                    scad = code(part, p).replace("$fn = 72", "$fn = %d" % a).replace("$fn = 120", "$fn = %d" % b)
                    stl, r = threed.build(scad, expect=[], timeout=90)
                    if r["watertight"]:
                        break
                tris = threed.triangles(stl)
                v, a = solid(tris)
                shell = min(v, a * 0.085)                        # (2 walls of 0.42 mm)
                grams = 1.24 * (shell + 0.15 * (v - shell))
                self.done[key] = {"key": key, "name": PARTS[part][1], "scad": scad, "stl": stl, "tris": tris, "size": r["size"], "closed": r["watertight"], "warnings": [w[0].upper() + w[1:] for w in r["warnings"]], "cm3": round(v, 1), "grams": round(grams, 1)}
                while len(self.done) > 24:
                    self.done.popitem(last=False)
            self.done.move_to_end(key)
            return self.done[key]

    def file(self, key, kind):
        import threed
        x = self.done.get(key)
        if not x:
            return None
        if kind == "scad":
            return x["scad"].encode(), "text/plain; charset=utf-8"
        if kind == "3mf":
            return threed.to_3mf(x["stl"], x["name"]), "model/3mf"
        if kind == "step":
            return threed.to_step(x["stl"], x["name"])[0], "application/step"
        if kind == "tri":                                        # (for the picture on the page: 9 small numbers for each triangle)
            return b"".join(struct.pack("<9f", *t[0], *t[1], *t[2]) for t in x["tris"]), "application/octet-stream"
        flat = bytearray(b"Akshaj Chatbot".ljust(80, b" ") + struct.pack("<I", len(x["tris"])))      # (a binary STL is 5 times smaller)
        for t in x["tris"]:
            flat += struct.pack("<12fH", 0, 0, 0, *t[0], *t[1], *t[2], 0)
        return bytes(flat), "model/stl"


def install(server, send, here):
    H = server.Handler
    get, post = H.do_GET, H.do_POST
    shop = Shop()
    spec = [{"id": k, "name": v[1], "about": v[2], "sizes": v[3], "tip": v[5]} for k, v in PARTS.items()]

    def do_GET(self):
        path, _, q = self.path.partition("?")
        if path in ("/parts", "/skin/parts.js"):
            with open(os.path.join(here, "skin", "parts.html" if path == "/parts" else "parts.js"), "rb") as f:
                return send(self, 200, f.read(), "text/html; charset=utf-8" if path == "/parts" else "text/javascript; charset=utf-8")
        if path == "/parts/list":
            import threed
            return send(self, 200, {"parts": spec, "printers": [{"id": k, "name": v["name"]} for k, v in threed.PRINTERS.items()], "materials": list(threed.MATERIALS)})
        if path == "/parts/file":
            m = dict(x.split("=", 1) for x in q.split("&") if "=" in x)
            try:
                got = self._who() and shop.file(m.get("key", ""), m.get("kind", "stl"))
            except ValueError as e:
                return send(self, 400, {"error": str(e)})
            return send(self, 200, got[0], got[1]) if got else send(self, 404, {"error": "Make the part again first."})
        return get(self)

    def do_POST(self):
        if self.path.split("?")[0] != "/parts/api":
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or self.headers.get("X-Parts") != "1" or n > 20000:
            self.close_connection = True
            return send(self, 403, {"error": "That request came from another website."})
        raw = self.rfile.read(n)
        if not self._who():
            return send(self, 401, {"error": "Open Akshaj Chatbot first, and sign in or go on as a guest."})
        try:
            b = json.loads(raw or b"{}")
            x = shop.make(str(b.get("part")), b.get("sizes"))
            out = {k: x[k] for k in ("key", "name", "size", "closed", "warnings", "cm3", "grams")}
            if b.get("do") == "slice":
                import threed
                gcode, r = threed.slice_stl(x["stl"], str(b.get("printer") or "ender3"), str(b.get("material") or "PLA"), 0.2, 15, False)
                out.update(gcode=base64.b64encode(gcode).decode(), minutes=r["minutes"], grams=round(r["grams"], 1), layers=r["layers"])
            return send(self, 200, out)
        except ValueError as e:
            return send(self, 400, {"error": "That request can't be read." if isinstance(e, json.JSONDecodeError) else str(e)})
        except Exception as e:
            return send(self, 400, {"error": "That didn't work: %s" % str(e)[-160:]})
    H.do_GET, H.do_POST = do_GET, do_POST
