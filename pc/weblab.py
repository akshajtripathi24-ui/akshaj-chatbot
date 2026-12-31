"""Extra features 391 to 424: exact help for websites and networks. Nothing here goes online: it's formulas, tables and rules.
(The Network page, in network.py, is the one that really tests things.)"""
import colorsys
import html
import html.entities
import ipaddress
import math
import re
import urllib.parse

from coding import HEX, code, rgb
from workshop import I, N, f, g, say

has = lambda q, rx: bool(re.search(rx, q, I))
URL = r"((?:https?://|www\.)[^\s,<>\"'`]+[^\s,<>\"'`.?!)]|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|dev|app|me|co|ai|edu|gov|ru|xyz|top|info|uk|de|in)\b(?:/[^\s,<>\"'`]*[^\s,<>\"'`.?!)])?)"


def links(q):
    return [u if "://" in u else "https://" + u for u in re.findall(URL, q, I)]


# ---------------------------------------------------------------- making pages
def meta(q):
    m = re.search(r"\b(?:make|write|create|give me|generate)\b.*\b(?:meta|open graph|og|seo)\s+tags?\b\s*(?:for)?\s*(?:my\s+)?(?:site|website|page|homepage)?\s*:?\s*(.+)$", q, I | re.S)
    if not m or len(m[1].strip()) < 3:
        return None
    u = links(m[1])
    t = re.sub(URL, "", m[1], flags=I).strip(" ,.;-")
    a, _, b = t.partition(",") if "," in t else t.partition(" - ") if " - " in t else (t, "", "")
    a, b = a.strip(), b.strip() or a.strip()
    b = b[0].upper() + b[1:]
    e = lambda x: html.escape(x, quote=True)
    out = ["<title>%s</title>" % e(a), '<meta name="description" content="%s">' % e(b), '<meta name="viewport" content="width=device-width, initial-scale=1">', '<meta property="og:title" content="%s">' % e(a), '<meta property="og:description" content="%s">' % e(b), '<meta property="og:type" content="website">'] + (['<meta property="og:url" content="%s">' % e(u[0]), '<link rel="canonical" href="%s">' % e(u[0])] if u else []) + ['<meta property="og:image" content="https://YOUR-SITE/preview.png">', '<meta name="twitter:card" content="summary_large_image">']
    return say(code("\n".join(out), "html"), "Put it inside <head>".replace("<", "`<").replace(">", ">`"), "Change the picture's address. 1200 \u00d7 630 pixels works everywhere", *(["The title has %d letters, and Google shows about 60" % len(a)] if len(a) > 60 else []), *(["The description has %d letters, and Google shows about 155" % len(b)] if len(b) > 155 else []))


def robots(q):
    if not has(q, r"\brobots\.?txt\b") or not has(q, r"\b(?:make|write|create|generate|give|need|block|show)\b"):
        return None
    u = links(re.sub(r"\brobots\.txt\b", " ", q, flags=I))
    no = re.findall(r"(?<![\w:/.])(/[\w/-]+)", re.sub(URL, " ", q, flags=I))
    every = has(q, r"\b(?:block|stop|no)\b.*\b(?:all|every(?:thing|one)?|whole)\b")
    ai = has(q, r"\bAI\b")
    out = "User-agent: *\n" + ("Disallow: /" if every else "\n".join("Disallow: " + x for x in no) or "Allow: /")
    if ai:
        out += "\n\n" + "\n\n".join("User-agent: %s\nDisallow: /" % x for x in ("GPTBot", "ClaudeBot", "Google-Extended", "CCBot"))
    if u:
        out += "\n\nSitemap: %s/sitemap.xml" % re.match(r"https?://[^/]+", u[0])[0]
    return say(code(out), "Save it as `robots.txt` in the top folder of your site", "**It's only a polite request.** Bad bots ignore it, so never use it to hide something private")


def sitemap(q):
    u = links(q)
    if not has(q, r"\bsite ?map\b") or not u or not has(q, r"\b(?:make|write|create|generate|give)\b"):
        return None
    return say(code('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>' % "\n".join("  <url><loc>%s</loc></url>" % html.escape(x) for x in dict.fromkeys(u)), "xml"), "Save it as `sitemap.xml` in the top folder of your site", "Then tell Google in Search Console, or put its address in robots.txt")


def redirect(q):
    m = re.search(r"\bredirect\b.*?\bfrom\s+(\S+)\s+to\s+(\S+?)[.?]?\s*$", q, I)
    if not m:
        return None
    a, b = m[1], m[2]
    path = lambda x: re.sub(r"^https?://[^/]+", "", x) if "://" in x else "/" + x.lstrip("/")
    to = b if "://" in b else path(b)
    e = html.escape(to, quote=True)
    if has(q, r"\bnginx\b"):
        return say(code("location = %s {\n    return 301 %s;\n}" % (path(a), to), "nginx"), "301 means forever, so browsers remember it. Test with 302 first")
    if has(q, r"\bapache\b|\bhtaccess\b"):
        return say(code("Redirect 301 %s %s" % (path(a), to), "apache"), "Put it in `.htaccess`", "301 means forever, so browsers remember it. Test with 302 first")
    return say(code('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>This page moved</title>\n<meta http-equiv="refresh" content="0; url=%s">\n<link rel="canonical" href="%s">\n</head>\n<body><p>This page moved. <a href="%s">Go there</a></p></body>\n</html>' % (e, e, e), "html"), "Save it as `%s`. It works on GitHub Pages, where you can't change the server" % path(a).lstrip("/"), "For a real server say *nginx* or *apache*")


CENTER = {"flex": ".parent {\n  display: flex;\n  justify-content: center;\n  align-items: center;\n}", "grid": ".parent {\n  display: grid;\n  place-items: center;\n  min-height: 100vh;\n}", "side": ".box {\n  width: 300px;\n  margin-inline: auto;\n}"}


def center(q):
    if not has(q, r"\bcent(?:er|re)\b") or not has(q, r"\b(?:div|css|element|flexbox|button|image|html)\b") or not has(q, r"\bhow\b|\bcss\b") or has(q, r"\bgravity\b|\bpython\b"):
        return None
    if has(q, r"\btext\b"):
        return say(code("p {\n  text-align: center;\n}", "css"))
    k = "flex" if has(q, r"\bflex") else "side" if has(q, r"\bhorizontal") else "grid"
    return say(code(CENTER[k], "css"), "Put it on the thing around it, not on the box itself" if k != "side" else "It needs a width, or there's nothing to center", *(["Without min-height the parent is only as high as the box, so you see no difference"] if k == "grid" else []))


def entity(q):
    m = re.search(r"\bhtml\s+(?:code|entity|symbol|character)\s+(?:for|of)\s+(?:an?\s+|the\s+)?(.+?)(?:\s+(?:symbol|sign|character))?\s*\??\s*$", q, I)
    if not m:
        return None
    names = {"copyright": "\u00a9", "trademark": "\u2122", "registered": "\u00ae", "degree": "\u00b0", "arrow": "\u2192", "right arrow": "\u2192", "left arrow": "\u2190", "up arrow": "\u2191", "down arrow": "\u2193", "check": "\u2713", "check mark": "\u2713", "checkmark": "\u2713", "cross": "\u2717", "x mark": "\u2717", "less than": "<", "greater than": ">", "and": "&", "ampersand": "&", "euro": "\u20ac", "pound": "\u00a3", "yen": "\u00a5", "cent": "\u00a2", "bullet": "\u2022", "space": "\u00a0", "non-breaking space": "\u00a0", "dash": "\u2014", "em dash": "\u2014", "en dash": "\u2013", "heart": "\u2665", "star": "\u2605", "infinity": "\u221e", "pi": "\u03c0", "omega": "\u03a9", "ohm": "\u03a9", "plus minus": "\u00b1", "times": "\u00d7", "multiply": "\u00d7", "divide": "\u00f7", "squared": "\u00b2", "half": "\u00bd", "quote": '"', "apostrophe": "'", "ellipsis": "\u2026", "square root": "\u221a", "not equal": "\u2260", "micro": "\u00b5", "section": "\u00a7"}
    c = names.get(m[1].lower().strip()) or (m[1] if len(m[1]) == 1 else None)
    if not c:
        return None
    n = html.entities.codepoint2name.get(ord(c))
    return say("`&%s;`" % n if n else "`&#%d;`" % ord(c), *(["With its number: `&#%d;`" % ord(c)] if n else []), "In CSS: `content: \"\\%04X\"`" % ord(c), *(["With `<meta charset=\"utf-8\">` you can also just type %s" % c] if c not in "<>&\u00a0\"'" else []))


def clamp(q):
    m = re.search(r"\b(?:from\s+)?" + N + r"\s*px\s*(?:to|and|-)\s*" + N + r"\s*px\b", q, I)
    if not m or not has(q, r"\bclamp\b|\bfluid\b|\bresponsive font|\bfont size\b"):
        return None
    a, b = sorted((f(m[1]), f(m[2])))
    w = re.search(r"\b(?:screens?|viewport|between|widths?)\D{0,20}(\d{3,4})\s*(?:px)?\s*(?:to|and|-)\s*(\d{3,4})", q, I)
    x, y = sorted((int(w[1]), int(w[2]))) if w else (360, 1280)
    k = (b - a) / (y - x)
    c = a - k * x
    r = lambda v: ("%.4f" % (v / 16)).rstrip("0").rstrip(".")
    return say(code("font-size: clamp(%srem, %srem %s %svw, %srem);" % (r(a), r(abs(c)) if c >= 0 else "-" + r(-c), "+", ("%.3f" % (k * 100)).rstrip("0").rstrip("."), r(b)), "css"), "%s px on screens up to %d px wide, growing to %s px at %d px" % (g(a), x, g(b), y), "It uses rem, so it still grows if someone needs bigger text")


def specificity(q):
    m = re.search(r"\bspecificity\s+(?:of|for)\s*:?\s*`?(.+?)`?\s*\??\s*$", q, I)
    if not m or not re.search(r"[#.:\w]", m[1]):
        return None
    one = m[1].split(",")[0].strip()

    def count(s):
        a = b = c = 0
        s = re.sub(r":where\((?:[^()]|\([^()]*\))*\)", "", s)
        for k, inner in re.findall(r":(not|is|has)\(((?:[^()]|\([^()]*\))*)\)", s):
            x = max(count(p) for p in inner.split(","))
            a, b, c = a + x[0], b + x[1], c + x[2]
        s = re.sub(r":(?:not|is|has)\((?:[^()]|\([^()]*\))*\)", "", s)
        s, n = re.subn(r"\[[^\]]*\]", " ", s)
        b += n
        s, n = re.subn(r"::[\w-]+|:(?:before|after|first-line|first-letter)\b", " ", s)
        c += n
        s, n = re.subn(r"#[\w-]+", " ", s)
        a += n
        s, n = re.subn(r"\.[\w-]+|:[\w-]+(?:\([^)]*\))?", " ", s)
        b += n
        return a, b, c + len(re.findall(r"[a-zA-Z][\w-]*", s))
    x = count(one)
    return say("**%d, %d, %d**" % x, "%d id%s, %d class%s (or [attribute] or :hover), and %d element%s" % (x[0], "" if x[0] == 1 else "s", x[1], "" if x[1] == 1 else "es", x[2], "" if x[2] == 1 else "s"), "Compare from the left: one id beats any number of classes", "If two are the same, the last one in the file wins. `!important` and `style=\"\"` beat them all")


# ---------------------------------------------------------------- colors
def colors(q):
    return ["#" + ("".join(c * 2 for c in m) if len(m) == 3 else m).lower() for m in re.findall(HEX, q)]


def hexed(r, g_, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in (r, g_, b))


def gradient(q):
    c = colors(q)
    if len(c) < 2 or not has(q, r"\bgradient\b"):
        return None
    way = "radial-gradient(circle, %s)" if has(q, r"\bradial\b|\bcircle\b|\bround\b") else "linear-gradient(%s, %%s)" % ("to right" if has(q, r"\b(?:left to right|horizontal|to (?:the )?right)\b") else "to bottom" if has(q, r"\b(?:top to bottom|vertical|down)\b") else "135deg")
    m = [(a + b) / 510 for a, b in zip(rgb(c[0]), rgb(c[1]))]
    return say(code("background: %s;" % (way % ", ".join(c)), "css"), "The middle color is %s" % hexed(*m), "Looks gray in the middle? Write `in oklch` after the direction, like `linear-gradient(135deg in oklch, ...)`")


def shades(q):
    c = colors(q)
    if len(c) != 1 or not has(q, r"\b(?:shades?|tints?|palette|scale|lighter and darker)\b"):
        return None
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(c[0])))
    steps = ((50, 0.96), (100, 0.91), (200, 0.82), (300, 0.71), (400, 0.60), (500, 0.50), (600, 0.41), (700, 0.33), (800, 0.25), (900, 0.17))
    near = min(steps, key=lambda x: abs(x[1] - l))[0]
    return say(code("\n".join("--color-%d: %s;%s" % (n, c[0] if n == near else hexed(*colorsys.hls_to_rgb(h, v, s)), "  /* yours */" if n == near else "") for n, v in steps), "css"), "For text on white, use 700 or darker. On black, use 300 or lighter")


def matching(q):
    c = colors(q)
    if len(c) != 1 or not has(q, r"\b(?:complement\w*|opposite|match\w*|triad\w*|analog\w*|go(?:es)? with|harmon\w*)\b"):
        return None
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(c[0])))
    if s < 0.05:
        return say("It's a gray, so **every color goes with it**", "Pick one strong color, and use it only for important things")
    t = lambda d: hexed(*colorsys.hls_to_rgb((h + d / 360) % 1, l, s))
    return say("The opposite is **%s**" % t(180), "Three that fit: %s, %s, %s" % (c[0], t(120), t(240)), "Neighbors, calm together: %s, %s, %s" % (t(-30), c[0], t(30)), "Use one a lot, and the other only for small things")


def color_name(q):
    c = colors(q)
    if len(c) != 1 or not has(q, r"\b(?:called|names?|named)\b"):
        return None
    from PIL import ImageColor
    r = rgb(c[0])
    all_ = sorted((sum((a - b) ** 2 * k for a, b, k in zip(r, ImageColor.getrgb(x), (2, 4, 3))), n) for n, x in ImageColor.colormap.items() if isinstance(x, str) and "grey" not in n)
    return say("**%s**%s" % (all_[0][1], "" if all_[0][0] == 0 else " is the closest CSS name"), "%s is rgb(%d, %d, %d)" % (c[0], *r), *(["Next closest: %s and %s" % (all_[1][1], all_[2][1])] if all_[0][0] else []))


def ppi(q):
    m = re.search(r"\b(\d{3,5})\s*(?:x|\u00d7|by)\s*(\d{3,5})\b", q, I)
    s = re.search(N + r"\s*(?:-|\s)?(?:inch(?:es)?|in\b|\")", q, I)
    if not m or not s or not has(q, r"\bppi\b|\bdpi\b|\bpixels per inch\b|\bsharp\b") or not f(s[1]):
        return None
    p = math.hypot(int(m[1]), int(m[2])) / f(s[1])
    return say("**%d pixels per inch**" % round(p), "\u221a(%s\u00b2 + %s\u00b2) \u00f7 %s inches" % (m[1], m[2], g(f(s[1]))), "You stop seeing the pixels from %d cm away" % round(2.54 * 3438 / p), "A normal monitor has about 100, and a phone about 400")


# ---------------------------------------------------------------- links and browsers
TRACK = re.compile(r"^(?:utm_\w+|fbclid|gclid|gbraid|wbraid|msclkid|mc_[ce]id|igsh(?:id)?|si|ref_?|ref_src|ref_url|spm|yclid|_hs\w+|vero_\w+|mkt_tok|twclid|ttclid|pk_\w+|trk\w*|cmpid|feature)$", I)


def clean(q):
    u = links(q)
    if not u or not has(q, r"\bclean\b|\btrack(?:ing|ers?)\b|\bshorten\b.*\blink\b"):
        return None
    p = urllib.parse.urlsplit(u[0])
    keep = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)]
    gone = [k for k, _ in keep if TRACK.match(k)]
    new = urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode([x for x in keep if not TRACK.match(x[0])]), p.fragment))
    return say(code(new), "Took out %s" % ", ".join(dict.fromkeys(gone)) if gone else "There was no tracking in it", *(["Those tell a site where you came from, or who shared it"] if gone else []))


def utm(q):
    u = links(q)
    if not u or not has(q, r"\butm\b|\bcampaign link\b"):
        return None
    v = {k: (lambda m: m and m[1])(re.search(r"\b%s\s*(?:is|=|:)?\s*[\"']?([\w-]+)" % k, re.sub(URL, " ", q, flags=I), I)) for k in ("source", "medium", "campaign")}
    if not v["source"]:
        return None
    v = {k: x.lower() for k, x in v.items() if x}
    v.setdefault("medium", "video" if v["source"] in ("youtube", "tiktok") else "social")
    return say(code(u[0] + ("&" if "?" in u[0] else "?") + "&".join("utm_%s=%s" % (k, urllib.parse.quote(v[k])) for k in ("source", "medium", "campaign") if k in v)), "Only small letters: YouTube and youtube would be counted as two", "Don't use them for links inside your own site")


def agent(q):
    m = re.search(r"((?:Mozilla|curl|python-requests|Wget|PostmanRuntime|Opera)/[\d.]+.*)$", q, re.S)
    if not m or not has(q[:m.start()], r"\b(?:browser|user[- ]?agent|what|who|decode|explain)\b"):
        return None
    t = m[1]
    bot = re.search(r"\b(\w*(?:bot|crawler|spider)\w*)\b", t, I)
    b = next(((n, x[1]) for n, rx in (("Edge", r"Edg(?:e|A|iOS)?/([\d.]+)"), ("Opera", r"OPR/([\d.]+)"), ("Samsung Internet", r"SamsungBrowser/([\d.]+)"), ("Firefox", r"(?:Firefox|FxiOS)/([\d.]+)"), ("Chrome", r"(?:Chrome|CriOS)/([\d.]+)"), ("Safari", r"Version/([\d.]+).*Safari"), ("curl", r"curl/([\d.]+)"), ("Python", r"python-requests/([\d.]+)"), ("Wget", r"Wget/([\d.]+)"), ("Postman", r"PostmanRuntime/([\d.]+)")) if (x := re.search(rx, t))), None)
    o = next((n for n, rx in (("an iPhone", r"iPhone"), ("an iPad", r"iPad"), ("Android", r"Android"), ("Windows 10 or 11", r"Windows NT 10"), ("an old Windows", r"Windows NT"), ("a Chromebook", r"CrOS"), ("a Mac", r"Mac OS X|Macintosh"), ("Linux", r"Linux")) if re.search(rx, t)), None)
    if not b and not bot:
        return None
    return say(("**A robot: %s**" % bot[1]) if bot else "**%s %s**%s" % (b[0], b[1].split(".")[0], " on %s" % o if o else ""), "Every browser says *Mozilla*, for reasons from the 1990s", "Anyone can fake this text, so don't use it for security")


def mime(q):
    m = re.search(r"\b(?:mime|content|media)[ -]?types?\b", q, I) and re.search(r"(?:^|\s)\.?([a-z0-9]{2,5})\b(?:\s+files?)?\s*\??\s*$", q, I)
    if not m:
        return None
    import mimetypes
    more = {"webp": "image/webp", "avif": "image/avif", "woff2": "font/woff2", "woff": "font/woff", "ttf": "font/ttf", "wasm": "application/wasm", "md": "text/markdown", "js": "text/javascript", "mjs": "text/javascript", "json": "application/json", "stl": "model/stl", "3mf": "model/3mf", "mp3": "audio/mpeg", "mp4": "video/mp4", "webm": "video/webm", "yaml": "application/yaml", "yml": "application/yaml", "csv": "text/csv", "svg": "image/svg+xml", "ico": "image/x-icon", "zip": "application/zip", "html": "text/html", "css": "text/css", "txt": "text/plain", "xml": "application/xml", "pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "glb": "model/gltf-binary"}
    k = m[1].lower()
    t = more.get(k) or mimetypes.guess_type("x." + k)[0]
    return say("`%s`" % t, *(["Add `; charset=utf-8` for text"] if t.startswith("text/") else [])) if t else None


def cache(q):
    m = re.search(r"\bcache-control\s*:?\s*([\w=,\s-]+?)\s*(?:mean|do)?\s*\??\s*$", q, I)
    if not m or not re.search(r"max-age|no-|public|private|immutable|must|s-maxage|stale", m[1], I):
        return None
    out = []
    for x in re.split(r"[,\s]+", m[1].strip()):
        k, _, v = x.lower().partition("=")
        if k in ("max-age", "s-maxage") and v.isdigit():
            s = int(v)
            t = "%s days" % g(s / 86400) if s >= 172800 else "%s hours" % g(s / 3600) if s >= 7200 else "%s minutes" % g(s / 60) if s >= 120 else "%d seconds" % s
            out.append("**%s**: %s keep it for %s" % (x, "shared caches (like a CDN)" if k[0] == "s" else "browsers", t) if s else "**%s**: ask again every time" % x)
        elif k in ("no-cache", "no-store", "public", "private", "immutable", "must-revalidate"):
            out.append("**%s**: %s" % (k, {"no-cache": "you may keep it, but ask if it changed before you use it", "no-store": "never save it anywhere. For private things", "public": "anyone may keep it, even a CDN", "private": "only the person's own browser may keep it", "immutable": "it never changes, so don't even ask", "must-revalidate": "when it's old, don't use it without asking"}[k]))
    return say("\n".join("- " + x for x in out)) if out else None


ERRORS = (("ERR_CONNECTION_REFUSED", "The computer answered, but no program is listening there", ["Is your server running?", "Is the port right, like :3000?", "In a container or on another computer, it has to listen on 0.0.0.0, not only on localhost"]), ("DNS_PROBE_FINISHED_NXDOMAIN", "No website has that name", ["Check the spelling", "A new domain can take a day to work everywhere", "Try `ipconfig /flushdns`"]), ("ERR_NAME_NOT_RESOLVED", "The name couldn't be found", ["Check the spelling", "Is the internet on?", "Try `ipconfig /flushdns`, or restart the router"]), ("ERR_CONNECTION_TIMED_OUT", "Nobody answered in time", ["The site may be down or blocked by a firewall", "Try it on your phone without Wi-Fi", "Is it your own server? Open the port in its firewall"]), ("ERR_CONNECTION_RESET", "The connection was cut in the middle", ["Try again, then restart the router", "A firewall, a VPN or an antivirus often does this"]), ("ERR_INTERNET_DISCONNECTED", "Your computer has no internet", ["Check the Wi-Fi", "Restart the router: off for 30 seconds"]), ("ERR_CERT_DATE_INVALID", "The site's certificate ran out, or your clock is wrong", ["Check your computer's date first", "Is it your site? Renew the certificate"]), ("ERR_CERT_COMMON_NAME_INVALID", "The certificate is for another name", ["Is it your site? The certificate has to include this exact name, with and without www", "**On any other site, don't type a password**"]), ("ERR_CERT_AUTHORITY_INVALID", "Nobody trusted signed the certificate", ["Normal for your own test server", "**On any other site, leave**"]), ("ERR_SSL_PROTOCOL_ERROR", "They couldn't agree on a safe connection", ["Did you write https:// for a server that only has http?", "Check your computer's date"]), ("ERR_TOO_MANY_REDIRECTS", "The page sends you around in a circle", ["Delete this site's cookies", "Is it your site behind Cloudflare? Set SSL to *Full*"]), ("ERR_EMPTY_RESPONSE", "The server hung up without saying anything", ["It probably crashed: look at its log"]), ("ERR_BLOCKED_BY_CLIENT", "An ad blocker stopped it", ["Turn it off for this site, or don't call your file *ads.js*"]), ("CORS", "The browser stops a page from reading another site, unless that site allows it", ["The **other** server has to send `Access-Control-Allow-Origin`", "Not your server? Ask it from your own server, not from the page", "Opening a file with file:// causes this too: run `python -m http.server`"]), ("MIXED CONTENT", "An https page loads something over http", ["Change http:// to https:// in that link"]))


def browser_error(q):
    t = q.upper()
    k = next((x for x in ERRORS if x[0] in t and (x[0] != "CORS" or re.search(r"\bCORS\b", q) and has(q, r"\berror\b|\bblocked\b|\bpolicy\b|\bfix\b|\bwhy\b|\bmean\b"))), None)
    return say("**%s**\n\n%s" % (k[1], "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(k[2])))) if k else None


OFFICIAL = {"paypal": "paypal.com", "google": "google.com", "gmail": "google.com", "apple": "apple.com", "icloud": "icloud.com", "amazon": "amazon.com", "microsoft": "microsoft.com", "netflix": "netflix.com", "facebook": "facebook.com", "instagram": "instagram.com", "roblox": "roblox.com", "discord": "discord.com", "steam": "steampowered.com", "steamcommunity": "steamcommunity.com", "minecraft": "minecraft.net", "fortnite": "fortnite.com", "epicgames": "epicgames.com", "chase": "chase.com", "bankofamerica": "bankofamerica.com", "wellsfargo": "wellsfargo.com", "usps": "usps.com", "ups": "ups.com", "fedex": "fedex.com", "dhl": "dhl.com", "tiktok": "tiktok.com", "whatsapp": "whatsapp.com", "youtube": "youtube.com", "github": "github.com", "spotify": "spotify.com", "coinbase": "coinbase.com", "ebay": "ebay.com", "walmart": "walmart.com", "irs": "irs.gov"}
ALSO = {"google.com": ("withgoogle.com", "google.dev"), "microsoft.com": ("live.com", "office.com", "microsoftonline.com"), "github.com": ("githubusercontent.com",), "steampowered.com": ("steamcommunity.com",), "discord.com": ("discord.gg", "discordapp.com"), "amazon.com": ("amazon.co.uk", "amazon.de", "amazon.in"), "apple.com": ("icloud.com",), "youtube.com": ("youtu.be",)}


FREE = ("github.io", "pages.dev", "workers.dev", "vercel.app", "netlify.app", "web.app", "firebaseapp.com", "blogspot.com", "weebly.com", "wixsite.com", "wordpress.com", "herokuapp.com", "onrender.com", "replit.app", "glitch.me", "amazonaws.com", "sites.google.com", "docs.google.com", "forms.gle", "myshopify.com", "carrd.co", "itch.io")


def main_name(host):
    p = host.split(".")
    return ".".join(p[-3:] if len(p) > 2 and p[-2] in ("co", "com", "org", "gov", "ac", "net") and len(p[-1]) == 2 else p[-2:])


def slips(a, b):
    """How many letters are different (added, missing or changed)."""
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        e, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            e, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, e + (x != y))
    return d[-1]


def bad_link(q):
    u = re.search(r"((?:https?://)?[^\s<>\"'`]*[\w-]+\.(?:[a-z\d-]{2,}|\d)(?::\d+)?(?:/[^\s<>\"'`]*)?)", re.sub(r"^.*?:\s+(?=\S)", "", q) if ": " in q else q, I)
    if not u or not has(q, r"\b(?:safe|scam|phishing|fake|real|legit|trust|suspicious|virus)\b") or not has(q, r"\blink\b|\burl\b|\bsite\b|\bwebsite\b|https?://"):
        return None
    t = u[1] if "://" in u[1] else "https://" + u[1]
    p = urllib.parse.urlsplit(t)
    host = (p.hostname or "").lower()
    if "." not in host:
        return None
    name, no = main_name(host), []
    try:
        if ipaddress.ip_address(host).is_private and "@" not in p.netloc:
            return say("**That's a device in your own network**, like your router, a printer or an ESP32", "It can't come from the internet. If a message sent you there, ask why")
        no.append("It has a number and no name. Real companies don't do that")
    except ValueError:
        pass
    if "@" in p.netloc:
        no.append("It has an @. Everything before it is a trick: you'd really go to **%s**" % host)
    if "xn--" in host:
        no.append("It has letters from another alphabet that look like normal ones")
    free = next((x for x in FREE if host == x or host.endswith("." + x)), None)
    if free and "@" not in p.netloc and "xn--" not in host:
        brand = next((k for k, d in OFFICIAL.items() if k in re.split(r"[./-]", host[:-len(free)] + p.path.lower()) and k not in free), None)
        if brand:
            return say("**Don't open it.** It has clear signs of a scam:\n\n- It says *%s*, but it's on %s, where anyone can make a page for free. The real one is %s" % (brand, free, OFFICIAL[brand]), "Go to the real site yourself, by typing its name", "Already typed a password there? Change it now, from the real site")
        return say("**Anyone can make a page there for free**, so check who made it", "It's on %s, a real service. The page is by *%s*" % (free, host[:-len(free) - 1] or p.path.strip("/").split("/")[0] or "somebody"), "Fine for a project or a blog. Never type a password or a card number for another company there")
    look = lambda x: x.replace("0", "o").replace("1", "l").replace("3", "e").replace("5", "s").replace("4", "a").replace("rn", "m").replace("vv", "w")
    real = lambda d: name == d or name in ALSO.get(d, ())
    parts = re.split(r"[.-]", host[:-len(name)] + name.split(".")[0])
    for k, d in OFFICIAL.items():
        if real(d):
            break
        if k in parts:
            no.append("It says *%s*, but it goes to **%s**. The real one is %s" % (k, name, d))
            break
        x = next((w for w in parts if len(k) > 4 and w != k and (look(w) == look(k) or slips(w, k) == 1 and abs(len(w) - len(k)) < 2)), None)
        if x:
            no.append("*%s* only looks like *%s*. The real one is %s" % (x, k, d))
            break
    soft = []
    if re.search(r"\.(?:zip|mov|top|xyz|click|tk|ml|ga|cf|gq|icu|buzz|rest|cam|sbs|cfd)$", host):
        soft.append("*.%s* names are cheap, so scammers like them" % host.rsplit(".", 1)[1])
    if name in ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rb.gy", "goo.gl", "ow.ly", "shorturl.at"):
        soft.append("It's a short link, so you can't see where it goes. For bit.ly, put + at the end to look first")
    if p.scheme == "http":
        soft.append("It's http, not https, so others can read what you type")
    if re.search(r"(?:login|verify|secure|account|update|confirm|unlock|free|gift|prize|robux|nitro)", host[:-len(name)] + name.split(".")[0] + p.path, I) and not any(real(d) for d in OFFICIAL.values()):
        soft.append("It has words that scams love, like *%s*" % re.search(r"(login|verify|secure|account|update|confirm|unlock|free|gift|prize|robux|nitro)", host + p.path, I)[1].lower())
    if re.search(r"\.(?:exe|scr|bat|msi|cmd|js|vbs|iso|apk)$", p.path, I):
        soft.append("It downloads a program")
    if host.count(".") > 3:
        soft.append("It has very many parts: only the last ones count, **%s**" % name)
    if no or len(soft) > 1:
        return say("**Don't open it.** It has %s:\n\n%s" % ("clear signs of a scam" if no else "several warning signs", "\n".join("- " + x for x in no + soft)), "Go to the real site yourself, by typing its name", "Already typed a password there? Change it now, from the real site")
    if any(real(d) for d in OFFICIAL.values()):
        return say("**%s is the real one**" % name, *soft, "Anyone can still put bad things in a shared document or a chat there")
    return say("**I see no clear warning signs**, but that doesn't prove it's safe" if not soft else "**Be careful:** %s" % soft[0], "It really goes to **%s**" % name, "I only looked at the address, and didn't open it", "Did it come out of nowhere, or is it in a hurry? Then don't")


def password(q):
    m = re.search(r"\b(?:how (?:strong|good|safe|secure) is|rate|check)\s+(?:the |this |my )?password\s*:?\s*[\"'`]?(.+?)[\"'`]?\s*\??\s*$", q, I)
    if not m or len(m[1]) > 100:
        return None
    from puzzles import words
    t = m[1]
    common, all_ = words()
    low = t.lower()
    plain = low.translate(str.maketrans("013457@$!", "oleastasi"))
    top = "password 123456 12345678 qwerty letmein dragon football monkey iloveyou admin welcome abc123 111111 sunshine princess login master hello freedom whatever trustno1 hunter2 minecraft roblox correcthorsebatterystaple".split()
    if re.sub(r"\W", "", low) in top or re.sub(r"[^a-z]", "", plain) in top:
        bits = 1
    else:
        rest, bits, n = plain, 0, 0
        for w in re.findall(r"[a-z]{5,}", rest):                 # (almost a word, like "troubador": crackers try those too)
            if w in all_:
                continue
            near = next((x for x in all_ if abs(len(x) - len(w)) < 2 and x[0] == w[0] and slips(x, w) == 1), None)
            if near:
                bits += 17
                rest = rest.replace(w, " ", 1)
                n += 1
        for w in sorted((w for w in set(re.findall(r"[a-z]{3,}", plain)) for w in [w[a:b] for a in range(len(w)) for b in range(a + 3, len(w) + 1)] if w in all_), key=len, reverse=True):
            if w in rest:
                bits += 12 if w in set(common) and len(w) < 9 else 15
                rest = rest.replace(w, " ", 1)
                n += 1
        left = re.sub(r"\s+", "", rest)
        runs = len(re.findall(r"(.)\1{2,}|(?:0123|1234|2345|3456|4567|5678|6789|abcd|qwer|asdf|zxcv)", left))
        left2 = re.sub(r"(.)\1+", r"\1", re.sub(r"0123\d*|1234\d*|2345\d*|abcd|qwer\w*|asdf\w*", "", left))
        year = re.search(r"(?:19|20)\d\d", t)
        if year:
            left2 = left2.replace(year[0], "").replace(year[0].translate(str.maketrans("013457", "oleast")), "")
            bits += 6
        size = 10 if re.fullmatch(r"\d*", left2) else 26 + 26 * bool(re.search(r"[A-Z]", t)) + 10 * bool(re.search(r"\d", t)) + 32 * bool(re.search(r"[^A-Za-z0-9 ]", t))
        each = min(math.log2(size), 4.5) if n and len(left2) < 4 else math.log2(size)      # (a digit and a ! after a word is what everybody does)
        bits += len(left2) * each + 3 * runs + (2 if n and low != t else 0) + (3 if n and plain != low else 0)
    s = 2 ** bits / 2 / 1e10
    t_ = "less than a second" if s < 1 else "%d second%s" % (s, "" if int(s) == 1 else "s") if s < 120 else "%d minutes" % (s / 60) if s < 7200 else "%d hours" % (s / 3600) if s < 172800 else "%s days" % g(s / 86400) if s < 3.2e7 else "%s years" % ("{:,.0f}".format(s / 3.156e7) if s < 3e16 else "over a billion")
    word = "terrible" if bits < 25 or s < 60 else "weak" if bits < 45 else "okay" if bits < 60 else "strong"
    return say("**%s**: %s%s to crack" % (word.capitalize(), "about " if 1 <= s < 3e16 else "", t_), "If someone steals a site's password list and tries 10 billion a second", "It's worth about %d bit%s. Aim for 60 or more" % (round(bits), "" if round(bits) == 1 else "s"), "Best: 5 or 6 random words that you didn't pick yourself, or let a password manager make one", "**Never type a password you really use into a chat**, not even here")


# ---------------------------------------------------------------- networks
def net(q):
    m = re.search(r"\b(\d{1,3}(?:\.\d{1,3}){3}/\d{1,2})\b", q)
    return ipaddress.ip_network(m[1], strict=False) if m else None


def split_net(q):
    n = net(q)
    k = re.search(r"\b(?:in(?:to)?|to make)\s+(\d{1,4}|two|four|eight)\b", q, I)
    p = re.search(r"\binto\s+/(\d{1,2})s?\b", q, I)
    if not n or not (k or p) or not has(q, r"\b(?:split|divide|subnets?)\b"):
        return None
    if p:
        new = int(p[1])
    else:
        c = {"two": 2, "four": 4, "eight": 8}.get(k[1].lower()) or int(k[1])
        if c < 2:
            return None
        new = n.prefixlen + math.ceil(math.log2(c))
    if new > 30 or new <= n.prefixlen:
        return say("**It's too small** to split that much") if new > 30 else None
    s = list(__import__("itertools").islice(n.subnets(new_prefix=new), 32))
    total = 2 ** (new - n.prefixlen)
    return say("| Network | Devices | From | To |\n|---|---|---|---|\n%s" % "\n".join("| %s | %s | %s | %s |" % (x, "{:,}".format(x.num_addresses - 2), x[1], x[-2]) for x in s), "%d networks%s, with the mask %s" % (total, " (the first 32 are shown)" if total > 32 else "", s[0].netmask), *(["You asked for %s: they always come in 2, 4, 8, 16..." % k[1]] if k and total != ({"two": 2, "four": 4, "eight": 8}.get(k[1].lower()) or int(k[1]) if k else 0) else []))


def inside(q):
    n = net(q)
    a = [x for x in re.findall(r"(?<![\d./])(\d{1,3}(?:\.\d{1,3}){3})(?![\d./])", q)]
    if not n or len(a) != 1 or not has(q, r"\bis\b.*\b(?:in|part of|inside|within|on)\b"):
        return None
    yes = ipaddress.ip_address(a[0]) in n
    return say("**%s**" % ("Yes" if yes else "No"), "%s goes from %s to %s" % (n, n[0], n[-1]), *(["But it's the address of the network itself, so no device can have it"] if yes and str(n[0]) == a[0] and n.prefixlen < 31 else ["But it's the broadcast address, so no device can have it"] if yes and str(n[-1]) == a[0] and n.prefixlen < 31 else []))


def how_many(q):
    m = re.search(r"(?<![\d.])/(\d{1,2})\b", q)
    if not m or net(q) or not has(q, r"\bhow many\b|\bsize\b|\bmask\b") or not has(q, r"\b(?:ips?|address(?:es)?|hosts?|devices|computers|subnet|network|mask)\b") or int(m[1]) > 32:
        return None
    k = int(m[1])
    n = 2 ** (32 - k)
    return say("**%s addresses**, for %s" % ("{:,}".format(n), "%s devices" % "{:,}".format(n - 2) if k < 31 else "2 devices, on a direct line" if k == 31 else "1 device"), "2^(32 \u2212 %d)%s" % (k, ", minus the first (the network) and the last (broadcast)" if k < 31 else ""), "Mask: %s" % ipaddress.ip_network("0.0.0.0/%d" % k).netmask)


def about_ip(q):
    m = re.search(r"(?<![\d./])(\d{1,3}(?:\.\d{1,3}){3})(?![\d./])", q)
    if not m or not has(q, r"\bprivate\b|\bpublic\b|\bwhat (?:is|kind)\b|\blocal\b") or not has(q, r"\bip\b|\baddress\b|\bprivate\b|\bpublic\b") or has(q, r"\bmask\b|\bsubnet\b|\brouter\b.*\bset"):
        return None
    a = ipaddress.ip_address(m[1])
    x = "your own computer (localhost)" if a.is_loopback else "one your computer made up, because the router gave it none. That means the Wi-Fi or DHCP isn't working" if a.is_link_local else "for sending to many devices at once" if a.is_multicast else "shared by your internet company (CGNAT), so others can't reach you directly" if a in ipaddress.ip_network("100.64.0.0/10") else "**private**: only for inside a home, school or company. Millions of homes use the same one" if a.is_private else "special, and not for normal use" if a.is_reserved or a.is_unspecified else "**public**: anyone on the internet can try to reach it"
    return say("%s is %s" % (a, x), *(["Private ones: 10.x.x.x, 172.16 to 172.31, and 192.168.x.x"] if "private" in x or "public" in x else []))


def ipv6(q):
    m = re.search(r"(?<![\w:])((?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4})(?![\w:])", q, I)
    if not m or re.search(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", q, I) or not has(q, r"\bipv6\b|\bexpand\b|\bshorten\b|\bcompress\b|\baddress\b"):
        return None
    a = ipaddress.ip_address(m[1])
    kind = "your own computer" if a.is_loopback else "only for this network cable or Wi-Fi (link-local)" if a.is_link_local else "private, for inside a home or company" if a.is_private and not a.is_unspecified else "public" if a.is_global else "special"
    return say("Long: `%s`\n\nShort: `%s`" % (a.exploded, a.compressed), "It's %s" % kind, "Zeros in front of a group can go, and one row of zero groups becomes ::")


MAKERS = {"b8:27:eb": "Raspberry Pi", "dc:a6:32": "Raspberry Pi", "e4:5f:01": "Raspberry Pi", "d8:3a:dd": "Raspberry Pi", "2c:cf:67": "Raspberry Pi", "28:cd:c1": "Raspberry Pi", "24:0a:c4": "Espressif (ESP32)", "30:ae:a4": "Espressif (ESP32)", "a4:cf:12": "Espressif (ESP32 or ESP8266)", "3c:71:bf": "Espressif (ESP32 or ESP8266)", "84:cc:a8": "Espressif (ESP32 or ESP8266)", "ac:67:b2": "Espressif (ESP32)", "5c:cf:7f": "Espressif (ESP8266)", "18:fe:34": "Espressif (ESP8266)", "00:50:56": "VMware (a virtual computer)", "08:00:27": "VirtualBox (a virtual computer)", "00:15:5d": "Microsoft Hyper-V (a virtual computer)", "00:1b:44": "SanDisk"}


def mac(q):
    m = re.search(r"\b([0-9a-f]{2}(?:[:-][0-9a-f]{2}){5})\b", q, I)
    if not m or not has(q, r"\bwhat|\bwho|\bmac\b|\bvendor\b|\bdevice\b"):
        return None
    t = m[1].lower().replace("-", ":")
    first = int(t[:2], 16)
    if t == "ff:ff:ff:ff:ff:ff":
        return say("**Broadcast**: it goes to every device on the network")
    if first & 1:
        return say("**A group address**: it goes to many devices at once, not to one")
    if first & 2:
        return say("**A made-up address**, not from a factory", "Phones and laptops use a new random one for each Wi-Fi, so shops can't follow them", "Virtual computers do it too")
    return say("**%s**" % MAKERS[t[:8]] if t[:8] in MAKERS else "**A normal factory address**", "The first half, %s, belongs to the maker" % t[:8].upper(), *([] if t[:8] in MAKERS else ["I only know a few makers. Look it up at standards-oui.ieee.org"]))


def channel(q):
    m = re.search(r"\bchannel\s*(\d{1,3})\b", q, I)
    if m and has(q, r"\bwi-?fi\b|\bGHz\b|\bfrequency\b|\bzigbee\b"):
        n = int(m[1])
        if has(q, r"\bzigbee\b"):
            return say("**%d MHz**" % (2405 + 5 * (n - 11)), "Zigbee 15, 20, 25 and 26 fit between the Wi-Fi channels 1, 6 and 11") if 11 <= n <= 26 else None
        if has(q, r"\b6 ?GHz\b|\b6E\b"):
            return say("**%d MHz**" % (5950 + 5 * n), "Wi-Fi 6E and 7 use it. It's fast and empty, but short") if 1 <= n <= 233 else None
        if 1 <= n <= 14:
            return say("**%d MHz**" % (2407 + 5 * n if n < 14 else 2484), "Only 1, 6 and 11 don't overlap, so use one of those" if n not in (1, 6, 11) else "Good: 1, 6 and 11 don't overlap", "ESP32 and Arduino Wi-Fi boards mostly need 2.4 GHz")
        return say("**%d MHz**" % (5000 + 5 * n), "A 5 GHz channel: faster, but it doesn't go through walls as well", *(["The router has to listen for radar first, so it can switch by itself"] if 52 <= n <= 144 else [])) if 36 <= n <= 177 else None
    if has(q, r"\b(?:2\.4|5)\b.*\b(?:or|vs|and)\b.*\b(?:5|2\.4)\s*GHz\b") and has(q, r"\bwi-?fi\b|\bfaster\b|\bbetter\b|\brouter\b"):
        return say("**5 GHz is faster, and 2.4 GHz goes farther**", "In the same room as the router: 5 GHz", "Two walls away, or for an ESP32, a printer or a smart plug: 2.4 GHz")


def signal(q):
    m = re.search(r"([-\u2212]\s?\d{2,3})\s*dBm\b", q, I)
    if not m or not has(q, r"\bgood\b|\bbad\b|\bsignal\b|\bwi-?fi\b|\bstrong\b|\bweak\b|\brssi\b"):
        return None
    v = int(m[1].replace("\u2212", "-").replace(" ", ""))
    k = next(t for low, t in ((-50, "**Excellent**: you're almost next to it"), (-60, "**Very good**: everything works"), (-67, "**Good**: fine for video calls"), (-72, "**Okay**: web pages work, but video can stop"), (-80, "**Weak**: slow, and it drops out"), (-999, "**Almost nothing**: it barely stays connected")) if v >= low)
    return say(k, "Closer to 0 is better, and 3 less is half the power", *(["Move the router higher and into the open, or try another channel"] if v < -67 else []))


def path_loss(q):
    h = re.search(N + r"\s*(GHz|MHz)\b", q, I)
    d = re.search(N + r"\s*(km|m|ft|feet|miles?)\b(?!\w)", q, I)
    if not h or not d or not has(q, r"\bpath loss\b|\bfree[- ]space\b|\bsignal loss\b"):
        return None
    mhz = f(h[1]) * (1000 if h[2][0].lower() == "g" else 1)
    km = f(d[1]) * {"km": 1, "m": 0.001, "ft": 0.0003048, "feet": 0.0003048}.get(d[2].lower(), 1.609344)
    x = 20 * math.log10(km) + 20 * math.log10(mhz) + 32.44
    p = re.search(r"([-\u2212+]?\d+(?:\.\d+)?)\s*dBm\b", q)
    return say("**%s dB**" % g(x), "20\u00b7log10(km) + 20\u00b7log10(MHz) + 32.44", *(["So %s dBm arrives as **%s dBm**, with antennas that add nothing" % (p[1], "%.1f" % (float(p[1].replace("\u2212", "-")) - x))] if p else []), "Only through free air. A wall takes 3 to 15 dB more", "Twice as far is 6 dB more")


USE = (("4k", r"\b4k\b|\buhd\b", 25, 7, "4K video"), ("hd", r"\b(?:full )?hd\b|\b1080p\b|\b720p\b", 5, 3, "HD video"), ("sd", r"\bsd\b|\b480p\b", 3, 0.7, "normal video"), ("call", r"\b(?:zoom|video calls?|facetime|teams|meet)\b", 4, 1.5, "a video call"), ("music", r"\bmusic\b|\bspotify\b", 0.4, 0.15, "music"), ("game", r"\bgam(?:e|es|ing)\b|\broblox\b|\bfortnite\b", 6, 0.1, "online games"))


def streams(q):
    k = next((x for x in USE if re.search(x[1], q, I)), None)
    s = re.search(N + r"\s*(Mbps|Gbps|mbit)", q, I)
    if not k or not s or not has(q, r"\bhow many\b|\benough\b|\bneed\b"):
        return None
    v = f(s[1]) * (1000 if s[2][0].lower() == "g" else 1)
    n = int(v * 0.8 // k[2])
    if has(q, r"\benough\b"):
        return say("**%s**" % ("Yes" if v >= k[2] * 1.25 else "Just barely" if v >= k[2] else "No"), "%s needs about %s Mbps" % (k[4][0].upper() + k[4][1:], g(k[2])), "Enough for about %d at once" % n if n > 1 else "Turn off other downloads")
    return say("About **%d** at once" % n, "%s needs about %s Mbps, and I kept 20%% free" % (k[4][0].upper() + k[4][1:], g(k[2])), "Wi-Fi often gives less than what you pay for. Test it on the Network page")


def data_use(q):
    k = next((x for x in USE if re.search(x[1], q, I)), None) or (USE[1] if has(q, r"\b(?:video|netflix|youtube|streaming)\b") else None)
    h = re.search(N + r"\s*(hours?|hrs?|h|minutes?|min)\b", q, I)
    if not k or not h or not has(q, r"\bdata\b|\bGB\b|\bgigabytes?\b") or not has(q, r"\bhow (?:much|many)\b|\buse"):
        return None
    t = f(h[1]) / (60 if h[2][0].lower() == "m" else 1)
    x = t * k[3]
    day = has(q, r"\b(?:a|per|every|each) day\b|\bdaily\b")
    return say("About **%s**%s" % ("%s GB" % g(x, 2) if x >= 1 else "%d MB" % round(x * 1000, -1 if x > 0.1 else 0), ", so **%s GB a month**" % g(x * 30, 2) if day else ""), "%s uses about %s an hour" % (k[4][0].upper() + k[4][1:], "%s GB" % g(k[3]) if k[3] >= 1 else "%d MB" % (k[3] * 1000)), "Apps save data by themselves on slow connections, so it can be less")


def uptime(q):
    m = re.search(r"\b(\d{2}(?:\.\d+)?)\s*%", q)
    if not m or not has(q, r"\buptime\b|\bdowntime\b|\bavailab\w+\b|\bSLA\b") or not 50 <= float(m[1]) < 100:
        return None
    d = 1 - float(m[1]) / 100
    show = lambda s: "%s hours" % g(s / 3600) if s >= 7200 else "%s minutes" % g(s / 60) if s >= 100 else "%s seconds" % g(s)
    return say("**%s a year** offline" % show(d * 31557600), "%s a month, or %s a day" % (show(d * 31557600 / 12), show(d * 86400)), "Each extra 9 is 10 times harder to reach")


RECORDS = {"A": "gives the **IPv4 address** of a name, like 185.199.108.153", "AAAA": "gives the **IPv6 address** of a name", "CNAME": "says that a name is **another name for** something, like www \u2192 you.github.io. It can't be on the bare domain", "MX": "says **where email goes**. A lower number is tried first", "TXT": "holds **any text**, mostly to prove that the domain is yours, or for email safety", "NS": "says **which servers know** everything about this domain", "SOA": "holds **who runs it**, and how long others may remember answers", "SRV": "says **which server and port** a service uses, like a Minecraft server", "CAA": "says **who may make certificates** for it", "PTR": "goes the other way: **from an address to a name**", "SPF": "is a TXT record that lists **who may send email** for you", "DKIM": "is a TXT record with a key that **signs your email**", "DMARC": "is a TXT record that says **what to do with fake email** from your name"}


def dns(q):
    if has(q, r"\bgithub pages\b") and has(q, r"\bdns\b|\brecords?\b|\bcustom domain\b|\bA record"):
        return say("| Type | Name | Value |\n|---|---|---|\n%s\n| CNAME | www | YOUR-NAME.github.io |" % "\n".join("| A | @ | 185.199.%d.153 |" % n for n in range(108, 112)), "Then write your domain in the repository: Settings, Pages, Custom domain", "Turn on *Enforce HTTPS* once it's allowed. It can take up to a day", "GitHub changes these very rarely. Check docs.github.com before you buy a domain")
    m = re.search(r"\b(?i:what(?:'s| is| does)|explain)\s+(?i:an?\s+|the\s+)?(?i:dns\s+)?(A|AAAA|CNAME|MX|TXT|NS|SOA|SRV|CAA|PTR|SPF|DKIM|DMARC)\s+(?:dns\s+)?(?:record|do|mean)", q)
    return say("%s %s record %s" % ("An" if m[1] in ("A", "AAAA", "MX", "NS", "SOA", "SRV", "SPF") else "A", m[1], RECORDS[m[1]])) if m else None


TOOLS = [bad_link, password, meta, robots, sitemap, redirect, center, entity, clamp, specificity, gradient, shades, matching, color_name, ppi, clean, utm, agent, mime, cache, browser_error, split_net, inside, how_many, about_ip, ipv6, mac, channel, signal, path_loss, streams, data_use, uptime, dns]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 1500 or "```" in q:
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError, StopIteration):
            r = None
        if r:
            return r
    return None
