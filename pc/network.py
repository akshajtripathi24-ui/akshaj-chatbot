"""Extra features 425 to 440: the Network page. It checks websites, and finds out what's wrong with the internet.
It only goes to the addresses that you type, and to the ones the page names. Nothing is saved."""
import concurrent.futures
import html.parser
import json
import os
import re
import shutil
import socket
import ssl
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

PAGE = {425: ("What search engines see", "Title, description and headings"), 426: ("Pictures", "Ones without a description, and ones that are too big"), 427: ("Broken links", "Every link on the page is tried"), 428: ("Ready for phones", "Screen size, language and letters"), 429: ("Safety", "https, the certificate's end date, and the headers that protect visitors"), 430: ("Speed", "How long the page takes, and how big it is"), 431: ("Share card", "What people see when they send your link"), 432: ("robots.txt, sitemap and icon", "Is it there, and does it work?"),
        433: ("Ping", "How fast an address answers, and if it drops out"), 434: ("DNS records", "Where a name and its email go"), 435: ("Is a port open?", "For your own server or board"), 436: ("The way there", "Every stop between you and a site"), 437: ("Wi-Fi signal", "How strong it is, and which channel"), 438: ("Devices on my network", "Finds your ESP32 or Raspberry Pi"), 439: ("Speed test", "Download and upload"), 440: ("What's wrong with my internet?", "Tries each step, and says which one fails")}
AGENT = "Mozilla/5.0 (compatible; AkshajChatbot site check)"
WIN = os.name == "nt"


class Cant(ValueError):
    """Something to tell the person."""


def host_of(t):
    """A name or address, and nothing else: it goes into commands."""
    t = str(t or "").strip().lower()
    t = re.sub(r"^https?://", "", t).split("/")[0].split("@")[-1]
    t = re.sub(r":\d+$", "", t)
    if not re.fullmatch(r"(?!-)[a-z0-9.-]{1,253}", t) or ".." in t:
        raise Cant("Type a name like example.com, or an address like 192.168.1.1.")
    return t


def run(cmd, timeout=30):
    """A command's output. Never through a shell."""
    if not shutil.which(cmd[0]):
        raise FileNotFoundError(cmd[0])
    kw = {"creationflags": 0x08000000} if WIN else {}
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, **kw)
        return r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode("utf-8", "replace")


# ---------------------------------------------------------------- checking a website
class Hops(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.way = []

    def redirect_request(self, req, fp, code, msg, headers, new):
        if not re.match(r"https?://", new):
            raise Cant("It sends you to something that isn't a website.")
        self.way.append([code, new])
        return super().redirect_request(req, fp, code, msg, headers, new)


def get(url, method="GET", most=5_000_000, timeout=12):
    """{"url", "code", "headers", "body", "ms", "way"}. Errors like 404 are answers too."""
    h = Hops()
    op = urllib.request.build_opener(h)
    req = urllib.request.Request(url, method=method, headers={"User-Agent": AGENT, "Accept": "*/*"})
    t = time.time()
    try:
        r = op.open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        r = e
    with r:
        first = time.time() - t
        body = r.read(most + 1) if method == "GET" else b""
        return {"url": r.geturl(), "code": r.status if hasattr(r, "status") else r.code, "headers": {k.lower(): v for k, v in r.headers.items()}, "body": body[:most], "cut": len(body) > most, "first": round(first * 1000), "ms": round((time.time() - t) * 1000), "way": h.way}


def why(e):
    t = str(getattr(e, "reason", e))
    if isinstance(e, Cant):
        return str(e)
    if re.search(r"getaddrinfo|Name or service|nodename|No address|resolution", t):
        return "No website has that name. Check the spelling, and your internet."
    if "CERTIFICATE_VERIFY_FAILED" in t:
        return "Its certificate isn't valid" + (": it ran out." if "expired" in t else ": it's for another name." if "match" in t.lower() else ".") + " Browsers show a big warning."
    if re.search(r"timed out|timeout", t, re.I):
        return "Nobody answered in time."
    if re.search(r"refused", t, re.I):
        return "The computer answered, but no website is running there."
    return "It couldn't be opened: %s" % t[:120]


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.images, self.heads, self.icons, self.lang, self.title, self.inside, self.text, self.unlabeled, self.canonical = {}, [], [], [], [], "", "", None, 0, 0, ""

    def handle_starttag(self, tag, a):
        a = {k: v or "" for k, v in a}
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            if "charset" in a:
                self.meta["charset"] = a["charset"]
            k = (a.get("name") or a.get("property") or "").lower()
            if k:
                self.meta.setdefault(k, a.get("content", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if "icon" in rel:
                self.icons.append(a.get("href", ""))
            elif rel == "canonical":
                self.canonical = a.get("href", "")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "img":
            self.images.append((a.get("src", "") or a.get("data-src", ""), a.get("alt") if "alt" in a else None))
        if tag in ("title", "h1", "h2", "h3", "h4", "script", "style"):
            if tag == "title" and self.title or self.inside == "svg":
                return
            self.inside = tag
            if tag[0] == "h":
                self.heads.append([tag, ""])
        elif tag == "svg":
            self.inside = "svg"                                  # (its <title> isn't the page's title)

    def handle_endtag(self, tag):
        if tag == self.inside:
            self.inside = None

    def handle_data(self, d):
        if self.inside == "title":
            self.title += d
        elif self.inside and self.inside[0] == "h":
            self.heads[-1][1] += d
        elif self.inside not in ("script", "style", "svg"):
            self.text += len(d.split())


def certificate(host, port=443):
    """Days until the certificate ends, or None if that can't be seen (like through a proxy)."""
    try:
        with socket.create_connection((host, port), timeout=6) as s, ssl.create_default_context().wrap_socket(s, server_hostname=host) as t:
            return round((ssl.cert_time_to_seconds(t.getpeercert()["notAfter"]) - time.time()) / 86400)
    except (OSError, ValueError, KeyError):
        return None


def site(url):
    """Looks at one page the way a visitor and a search engine do."""
    url = str(url or "").strip()
    if not re.match(r"https?://", url, re.I):
        url = ("http://" if re.match(r"(?:localhost|127\.|192\.168\.|10\.)", url) else "https://") + url
    p = urllib.parse.urlsplit(url)
    if not p.hostname or len(url) > 2000 or re.search(r"[\s<>\"]", url):
        raise Cant("Type the address of a website, like example.com.")
    try:
        r = get(url)
    except (OSError, ValueError) as e:
        raise Cant(why(e))
    if 300 <= r["code"] < 400:
        raise Cant("It sends you to something that isn't a website.")
    end = urllib.parse.urlsplit(r["url"])
    root = "%s://%s" % (end.scheme, end.netloc)
    out, add = [], lambda group, state, what, fix="": out.append({"group": group, "state": state, "what": what, "fix": fix})
    if r["code"] >= 400:
        add("The page", "bad", "It answers with error %d" % r["code"], "Visitors see an error page.")
    for c, n in r["way"]:
        add("The page", "ok", "It sends you on to %s (%d)" % (n[:100], c))
    kind = r["headers"].get("content-type", "")
    if "html" not in kind and b"<html" not in r["body"][:2000].lower():
        raise Cant("That's a file (%s), not a web page." % (kind.split(";")[0] or "unknown kind"))
    m = re.search(r"charset=([\w-]+)", kind) or re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", r["body"][:3000])
    name = (m[1] if isinstance(m[1], str) else m[1].decode()) if m else "utf-8"
    try:
        text = r["body"].decode(name, "replace")
    except LookupError:
        text = r["body"].decode("utf-8", "replace")
    x = Page()
    x.feed(text)
    title, desc = " ".join(x.title.split()), " ".join(x.meta.get("description", "").split())
    if not title:
        add("Search engines", "bad", "There's no title", "Add <title>Your title</title> inside <head>.")
    else:
        add("Search engines", "ok" if 10 <= len(title) <= 65 else "warn", "Title: %s" % title[:140], "" if 10 <= len(title) <= 65 else "It has %d letters. 20 to 60 is best." % len(title))
    if not desc:
        add("Search engines", "warn", "There's no description", "Add <meta name=\"description\" content=\"...\">. Google often shows it.")
    else:
        add("Search engines", "ok" if 50 <= len(desc) <= 170 else "warn", "Description: %s" % desc[:220], "" if 50 <= len(desc) <= 170 else "It has %d letters. 70 to 155 is best." % len(desc))
    h1 = [" ".join(t.split()) for h, t in x.heads if h == "h1"]
    add("Search engines", "ok" if len(h1) == 1 else "warn", "Main heading: %s" % h1[0][:100] if len(h1) == 1 else "%s main headings (h1)" % (len(h1) or "No"), "" if len(h1) == 1 else "Use exactly one <h1> on a page.")
    if "noindex" in x.meta.get("robots", "").lower() or "noindex" in r["headers"].get("x-robots-tag", "").lower():
        add("Search engines", "warn", "The page asks search engines to stay away (noindex)", "Take it out if you want to be found.")
    if x.text < 60:
        add("Search engines", "warn", "Only %d words are in the page itself" % x.text, "If JavaScript writes the rest, not every search engine and share card sees it.")
    no = [s for s, alt in x.images if alt is None]
    if x.images:
        add("Pictures", "ok" if not no else "bad", "%d picture%s, %s" % (len(x.images), "" if len(x.images) == 1 else "s", "all with a description" if not no else "%d without a description" % len(no)), "" if not no else "Add alt=\"what's on it\" for people who can't see it, or alt=\"\" if it's only decoration: %s" % ", ".join(s.split("/")[-1][:40] or "(no name)" for s in no[:4]))
    vp = x.meta.get("viewport", "")
    add("Phones", "ok" if "width=device-width" in vp.replace(" ", "") else "bad", "It fits itself to phones" if vp else "It isn't made for phones", "" if vp else "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">.")
    if re.search(r"user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b", vp):
        add("Phones", "warn", "People can't zoom in", "Take out user-scalable=no and maximum-scale.")
    add("Phones", "ok" if x.lang else "warn", "Language: %s" % x.lang if x.lang else "It doesn't say which language it's in", "" if x.lang else "Write <html lang=\"en\">, so screen readers say it right.")
    if not m:
        add("Phones", "warn", "It doesn't say how its letters are stored", "Add <meta charset=\"utf-8\"> as the first thing in <head>.")
    local = re.match(r"(?:localhost|127\.|192\.168\.|10\.)", end.hostname or "")
    if end.scheme == "https":
        days = certificate(end.hostname, end.port or 443)
        add("Safety", "ok" if days is None or days > 14 else "bad", "It's encrypted (https)" + ("" if days is None else ", and the certificate is good for %d more days" % days), "" if days is None or days > 14 else "Renew the certificate now.")
        if re.search(r"(?:src|href)=[\"']http://[^\"']+\.(?:js|css|png|jpe?g|gif|webp)", text):
            add("Safety", "bad", "It loads some things over http", "Browsers block those. Change http:// to https://.")
    elif not local:
        add("Safety", "bad", "It isn't encrypted (http)", "Turn on https. It's free with Let's Encrypt, GitHub Pages or Cloudflare.")
    miss = [n for k, n in (("strict-transport-security", "Strict-Transport-Security"), ("x-content-type-options", "X-Content-Type-Options"), ("content-security-policy", "Content-Security-Policy")) if k not in r["headers"]]
    github = "github" in r["headers"].get("server", "").lower()
    if not local:
        add("Safety", "ok" if not miss else "info", "All the safety headers are there" if not miss else "Without these headers: %s" % ", ".join(miss), "" if not miss else "On GitHub Pages you can't set them, and that's fine for a site without sign-in." if github else "Set them on your server. They stop some attacks.")
    kb = len(r["body"]) / 1024
    add("Speed", "ok" if r["first"] < 800 else "warn", "The first answer took %d ms" % r["first"], "" if r["first"] < 800 else "Over 800 ms feels slow. Try again to be sure.")
    add("Speed", "ok" if kb < 300 else "warn", "The page itself is %s" % ("%.0f KB" % kb if kb < 2000 else "%.1f MB" % (kb / 1024)) + (", without its pictures" if x.images else ""), "" if kb < 300 else "Move big styles, scripts and pictures into their own files.")
    if kb > 20 and "content-encoding" not in r["headers"] and not local:
        comp = {}
        try:
            comp = urllib.request.urlopen(urllib.request.Request(r["url"], method="HEAD", headers={"User-Agent": AGENT, "Accept-Encoding": "gzip, br"}), timeout=8).headers
        except (OSError, ValueError):
            pass
        if comp and not comp.get("content-encoding"):
            add("Speed", "warn", "It isn't squeezed on the way (gzip)", "Turn on compression on your server. It makes text 4 times smaller.")
    full = lambda h: urllib.parse.urldefrag(urllib.parse.urljoin(r["url"], h.strip()))[0]
    og = {k: x.meta.get("og:" + k, "") for k in ("title", "description", "image")}
    card = {"title": og["title"] or title, "description": og["description"] or desc, "image": full(og["image"]) if og["image"] else "", "site": end.hostname}
    if not og["image"]:
        add("Share card", "warn", "There's no picture for when people share it", "Add <meta property=\"og:image\" content=\"https://...\">, 1200 \u00d7 630 pixels.")
    pics = list(dict.fromkeys(full(s) for s, _ in x.images if s and not s.startswith("data:")))[:15]
    todo = list(dict.fromkeys(u for u in map(full, x.links) if re.match(r"https?://", u)))
    links = todo[:60]
    extra = {root + "/robots.txt": "robots", root + "/sitemap.xml": "sitemap", **({} if any(i.startswith("data:") for i in x.icons) else {(full(x.icons[0]) if x.icons else root + "/favicon.ico"): "icon"}), **({card["image"]: "card"} if card["image"] else {})}

    def tried(u):
        """(code, size). HEAD first, and GET if the server doesn't like that."""
        for how in ("HEAD", "GET"):
            try:
                a = get(u, how, 200_000, 10)
                if how == "HEAD" and a["code"] in (400, 403, 404, 405, 501, 503):
                    continue
                return a["code"], int(a["headers"].get("content-length") or len(a["body"]) or 0), a["headers"].get("content-type", "")
            except (OSError, ValueError) as e:
                last = why(e)
        return 0, 0, last
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        got = dict(zip([*links, *pics, *extra], ex.map(tried, [*links, *pics, *extra])))
    dead = [(u, got[u]) for u in links if got[u][0] in (0, 404, 410) or got[u][0] >= 500]
    shy = [u for u in links if got[u][0] in (401, 403, 405, 429, 999)]
    if links:
        add("Links", "ok" if not dead else "bad", "%d link%s tried, %s" % (len(links), "" if len(links) == 1 else "s", "none are broken" if not dead else "%d broken" % len(dead)) + (" (of %d)" % len(todo) if len(todo) > 60 else ""), "")
        for u, (c, _, t) in dead[:12]:
            add("Links", "bad", u[:160], "Error %d." % c if c else t)
        if shy:
            add("Links", "info", "%d didn't let me look" % len(shy), "Some sites block robots, so open these yourself: %s" % ", ".join(urllib.parse.urlsplit(u).netloc for u in shy[:5]))
    lost = [u for u in pics if got[u][0] in (0, 404, 410)]
    for u in lost[:5]:
        add("Pictures", "bad", "This picture doesn't load: %s" % u[-80:])
    for u in pics:
        if got[u][1] > 500_000:
            add("Pictures", "warn", "%s is %.1f MB" % (u.split("/")[-1][:50], got[u][1] / 1e6), "Make it smaller, or save it as WebP.")
    for u, k in extra.items():
        c, size, t = got[u]
        good = c == 200 and not (k in ("robots", "sitemap") and "html" in t)
        if k == "card" and not good:
            add("Share card", "bad", "The share picture doesn't load", card["image"][:160])
            card["image"] = ""
        elif k == "icon":
            add("Extras", "ok" if good else "warn", "It has an icon for the tab" if good else "There's no icon for the tab", "" if good else "Add <link rel=\"icon\" href=\"icon.svg\">.")
        elif k in ("robots", "sitemap"):
            add("Extras", "ok" if good else "info", "%s is there" % ("robots.txt" if k == "robots" else "sitemap.xml") if good else "No %s" % ("robots.txt" if k == "robots" else "sitemap.xml"), "" if good else "A small site is fine without it.")
    return {"url": r["url"], "checks": out, "card": card, "bad": sum(c["state"] == "bad" for c in out), "warn": sum(c["state"] == "warn" for c in out)}


# ---------------------------------------------------------------- the network
def knock(host, port, timeout=2.5):
    """How many ms until a port answers, or None. Raises if the name doesn't exist."""
    t = time.time()
    try:
        socket.create_connection((host, port), timeout=timeout).close()
        return round((time.time() - t) * 1000, 1)
    except socket.gaierror:
        raise Cant("Nobody has the name %s. Check the spelling, and your internet." % host)
    except ConnectionRefusedError:
        return -1
    except OSError:
        return None


def ping(host, n=8):
    host = host_of(host)
    try:
        t = run(["ping", "-n", str(n), "-w", "1500", host] if WIN else ["ping", "-c", str(n), "-i", "0.3", "-W", "2", host], 40)
        ms = [float(x) for x in re.findall(r"[=<]\s*(\d+(?:\.\d+)?)\s*ms\b(?=.*(?:TTL|ttl|$))", "\n".join(l for l in t.splitlines() if re.search(r"ttl|::|<1ms|=\d+ms", l, re.I)))][:n]
        if not ms and re.search(r"could not find host|not known|resolution|unknown host", t, re.I):
            raise Cant("Nobody has the name %s. Check the spelling, and your internet." % host)
        how = "ping"
    except FileNotFoundError:
        ms, how = [], ""
    if not ms:                                                   # (many servers don't answer pings, but do answer on the web)
        port = next((p for p in (443, 80) if (knock(host, p) or 0) > 0), None)
        if not port:
            raise Cant("%s doesn't answer. It may be off, or it ignores pings." % host)
        ms, how = [], "web port %d, because it doesn't answer pings" % port
        for _ in range(n):
            v = knock(host, port)
            if v and v > 0:
                ms.append(v)
            time.sleep(0.15)
    a = sum(ms) / len(ms) if ms else 0
    jump = sum(abs(x - y) for x, y in zip(ms, ms[1:])) / max(1, len(ms) - 1)
    word = "Great for games" if a < 30 else "Good" if a < 70 else "Okay, but you feel it in fast games" if a < 150 else "Slow"
    return {"host": host, "times": ms, "sent": n, "lost": n - len(ms), "average": round(a, 1), "jitter": round(jump, 1), "how": how, "say": word if n == len(ms) else "**Not steady**: %d of %d got lost. On Wi-Fi, move closer to the router" % (n - len(ms), n)}


def records(name, servers=None, port=53):
    import dns.exception
    import dns.resolver
    name = host_of(name)
    r = dns.resolver.Resolver(configure=not servers)
    if servers:
        r.nameservers, r.port = servers, port
    r.lifetime = 6
    out = []
    for kind in ("A", "AAAA", "CNAME", "MX", "TXT", "NS", "CAA"):
        try:
            for x in r.resolve(name, kind, raise_on_no_answer=True):
                v = b"".join(x.strings).decode("utf-8", "replace") if kind == "TXT" else x.to_text()
                out.append({"kind": kind, "value": v.rstrip(".")[:400] if kind != "TXT" else v[:400], "ttl": None})
        except dns.resolver.NXDOMAIN:
            raise Cant("Nobody has the name %s." % name)
        except (dns.resolver.NoAnswer, dns.resolver.NoNameservers):
            continue
        except dns.exception.DNSException as e:
            if not out and kind == "A":
                raise Cant("The DNS server didn't answer (%s)." % type(e).__name__)
    if not out:
        raise Cant("%s exists, but has none of the usual records." % name)
    spf = any(o["kind"] == "TXT" and o["value"].startswith("v=spf1") for o in out)
    mail = any(o["kind"] == "MX" for o in out)
    return {"name": name, "records": out, "say": "It gets email" + ("" if spf else ", but has no SPF record, so others can send fake email in its name") if mail else "It doesn't get email"}


SERVICES = {21: "FTP", 22: "SSH", 25: "email", 53: "DNS", 80: "a website", 443: "a safe website", 445: "Windows file sharing", 1883: "MQTT", 3000: "a test server", 3306: "MySQL", 3389: "Remote Desktop", 5000: "Flask or OctoPrint", 5432: "PostgreSQL", 5900: "VNC", 8000: "a test server", 8080: "a web server", 8123: "Home Assistant", 8777: "Akshaj Chatbot", 11434: "Ollama", 25565: "Minecraft"}


def ports(host, which):
    host = host_of(host)
    p = list(dict.fromkeys(int(x) for x in re.findall(r"\d{1,5}", str(which))))[:10]
    if not p or not all(0 < x < 65536 for x in p):
        raise Cant("Type a port, like 80, or a few with commas. They go from 1 to 65535.")
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        got = list(ex.map(lambda x: knock(host, x), p))
    return {"host": host, "ports": [{"port": x, "what": SERVICES.get(x, ""), "open": bool(v and v > 0), "say": "Open, answered in %g ms" % v if v and v > 0 else "Closed: nothing is listening there" if v == -1 else "No answer: a firewall hides it, or the device is off"} for x, v in zip(p, got)]}


def trace(host):
    host = host_of(host)
    try:
        t = run(["tracert", "-d", "-h", "20", "-w", "800", host] if WIN else ["traceroute", "-n", "-m", "20", "-w", "1", "-q", "3", host], 75)
    except FileNotFoundError:
        raise Cant("This computer has no traceroute program.")
    hops = []
    for l in t.splitlines():
        m = re.match(r"\s*(\d{1,2})\s+(.*)$", l)
        if not m:
            continue
        ip = re.search(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])", m[2]) or re.search(r"([0-9a-f]{1,4}:[0-9a-f:]+)\s*$", m[2])
        ms = [float(x) for x in re.findall(r"<?(\d+(?:\.\d+)?)\s*ms", m[2])]
        hops.append({"n": int(m[1]), "ip": ip[1] if ip else "", "ms": round(sum(ms) / len(ms), 1) if ms else None})
    while len(hops) > 1 and not hops[-1]["ip"] and not hops[-2]["ip"]:
        hops.pop()
    if not hops:
        raise Cant("Nobody answered on the way to %s." % host)
    import ipaddress
    for h in hops:
        h["what"] = "no answer (many routers stay quiet)" if not h["ip"] else "your router" if h["n"] == 1 else "inside your home or your internet company" if ipaddress.ip_address(h["ip"]).is_private or ipaddress.ip_address(h["ip"]) in ipaddress.ip_network("100.64.0.0/10") else ""
    return {"host": host, "hops": hops}


def wifi():
    if not WIN:
        try:
            with open("/proc/net/wireless", encoding="ascii") as f_:
                m = re.search(r"(\w+):\s+\S+\s+(\d+)\.?\s+(-?\d+)", f_.read())
        except OSError:
            m = None
        if not m:
            raise Cant("This computer isn't on Wi-Fi.")
        return {"name": m[1], "signal": max(0, min(100, 2 * (int(m[3]) + 100))), "dbm": int(m[3]), "channel": None, "rows": [], "say": ""}
    return read_wifi(run(["netsh", "wlan", "show", "interfaces"], 15))


def read_wifi(t):
    """What Windows says about the Wi-Fi."""
    v = {m[1].strip().lower(): m[2].strip() for m in re.finditer(r"^\s*([^:\r\n]+?)\s*:\s+(.+?)\s*$", t, re.M)}
    sig = re.search(r":\s*(\d{1,3})%", t)
    if re.search(r"location", t, re.I) and not sig:
        raise Cant("Windows only shows the Wi-Fi if location is on: Settings, Privacy & security, Location. Or this computer uses a cable.")
    if not sig:
        raise Cant("This computer isn't on Wi-Fi right now. Maybe it uses a cable, which is even better.")
    s = int(sig[1])
    ch = re.search(r"^\s*(?:Channel|Kanal|Canal\w*)\s*:\s*(\d+)", t, re.M | re.I)
    c = int(ch[1]) if ch else None
    band = v.get("band") or ("2.4 GHz" if c and c <= 14 else "5 GHz" if c else "")
    rows = [[n, v[k]] for n, k in (("Network", "ssid"), ("Kind", "radio type"), ("Down", "receive rate (mbps)"), ("Up", "transmit rate (mbps)"), ("Locked with", "authentication")) if v.get(k)]
    rows = [[n, x + " Mbps" if n in ("Down", "Up") else x] for n, x in rows]
    word = "Excellent" if s >= 85 else "Good" if s >= 65 else "Okay: video calls can stop" if s >= 45 else "Weak: move closer, or move the router higher and into the open"
    if v.get("authentication", "").lower().startswith(("open", "wep")):
        word += ". **It isn't locked**, so others can listen in"
    return {"name": v.get("ssid", ""), "signal": s, "dbm": round(s / 2 - 100), "channel": c, "band": band, "rows": rows, "say": word}


def my_address():
    """This computer's address on the network. (UDP sends nothing when it only connects.)"""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return ""


def router():
    if WIN:
        try:
            m = re.search(r"^\s*0\.0\.0\.0\s+0\.0\.0\.0\s+(\d{1,3}(?:\.\d{1,3}){3})", run(["route", "print", "-4", "0.0.0.0"], 10), re.M)
            return m[1] if m else ""
        except FileNotFoundError:
            return ""
    try:
        with open("/proc/net/route", encoding="ascii") as f_:
            for l in f_.read().splitlines()[1:]:
                p = l.split()
                if p[1] == "00000000" and int(p[3], 16) & 2:
                    return socket.inet_ntoa(struct.pack("<L", int(p[2], 16)))
    except (OSError, ValueError, IndexError):
        pass
    return ""


def read_arp(t):
    """[(address, MAC)] from what arp or /proc/net/arp says, without the group addresses."""
    out = []
    for ip, mac in re.findall(r"(\d{1,3}(?:\.\d{1,3}){3})\D[^\n]*?\b([0-9a-fA-F]{2}(?:[:-][0-9a-fA-F]{2}){5})\b", t):
        mac = mac.lower().replace("-", ":")
        if int(mac[:2], 16) & 1 or mac == "00:00:00:00:00:00" or ip.endswith(".255") or int(ip.split(".")[0]) >= 224:
            continue
        out.append((ip, mac))
    return sorted(dict(out).items(), key=lambda x: tuple(map(int, x[0].split("."))))


def devices():
    import ipaddress
    from weblab import MAKERS
    me, gate = my_address(), router()
    if not me or not ipaddress.ip_address(me).is_private:
        raise Cant("This computer isn't on a home network right now.")
    base = me.rsplit(".", 1)[0]
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:  # (one empty packet for each address makes the devices say who they are)
        for i in range(1, 255):
            try:
                s.sendto(b"", ("%s.%d" % (base, i), 9))
            except OSError:
                pass
            if i % 32 == 0:
                time.sleep(0.05)
    time.sleep(2.5)
    if WIN:
        rows = read_arp(run(["arp", "-a"], 15))
    else:
        with open("/proc/net/arp", encoding="ascii") as f_:
            rows = read_arp(f_.read())
    rows = [(ip, mac) for ip, mac in rows if ip.startswith(base + ".")]

    def name(ip):
        try:
            return socket.gethostbyaddr(ip)[0]
        except OSError:
            return ""
    ex = concurrent.futures.ThreadPoolExecutor(16)
    jobs = {ip: ex.submit(name, ip) for ip, _ in rows}
    concurrent.futures.wait(jobs.values(), timeout=5)
    ex.shutdown(wait=False, cancel_futures=True)
    out = [{"ip": me, "mac": "", "name": socket.gethostname(), "what": "this computer"}]
    for ip, mac in rows:
        if ip != me:
            out.append({"ip": ip, "mac": mac, "name": jobs[ip].result() if jobs[ip].done() else "", "what": "your router" if ip == gate else MAKERS.get(mac[:8]) or ("a phone or laptop with a made-up address" if int(mac[:2], 16) & 2 else "")})
    return {"devices": out, "say": "%d found. Devices that sleep, or sit on a guest network, don't show up" % len(out)}


SPEED = "https://speed.cloudflare.com"


def speed(base=SPEED, seconds=7, lines=4):
    """Several downloads at once, then uploads. The first second doesn't count, because connections start slowly."""
    def measure(work):
        done, stop, lock, errors = [], threading.Event(), threading.Lock(), []

        def line():
            try:
                while not stop.is_set():
                    for n in work(stop):
                        with lock:
                            done.append((time.time(), n))
            except (OSError, ValueError) as e:
                errors.append(e)
        ts = [threading.Thread(target=line, daemon=True) for _ in range(lines)]
        t0 = time.time()
        for t in ts:
            t.start()
        while time.time() - t0 < seconds and any(t.is_alive() for t in ts):
            time.sleep(0.05)
        stop.set()
        end = time.time()
        warm = min(1.0, seconds / 4)
        with lock:
            n = sum(b for t, b in done if t - t0 > warm)
        if not n:
            raise Cant(why(errors[0]) if errors else "The test server didn't answer.")
        return n * 8 / (end - t0 - warm) / 1e6

    def down(stop):
        with urllib.request.urlopen(urllib.request.Request(base + "/__down?bytes=25000000", headers={"User-Agent": AGENT}), timeout=10) as r:
            while not stop.is_set():
                b = r.read(65536)
                if not b:
                    return
                yield len(b)

    def up(stop):
        size = 1_000_000
        urllib.request.urlopen(urllib.request.Request(base + "/__up", data=bytes(size), method="POST", headers={"User-Agent": AGENT, "Content-Type": "application/octet-stream"}), timeout=15).read()
        yield size
    a, b = measure(down), measure(up)
    word = "Enough for several 4K videos at once" if a > 100 else "Enough for 4K video" if a > 30 else "Fine for HD video and calls" if a > 8 else "Slow: one normal video at a time"
    return {"down": round(a, 1), "up": round(b, 1), "say": word + (". Uploading a video to YouTube takes a while" if b < 10 else "")}


def doctor(steps=None):
    """Goes from this computer outwards, and stops at the first thing that's broken."""
    me, gate = my_address(), router()
    rows, add = [], lambda name, ok, say: rows.append({"name": name, "ok": ok, "say": say})
    if not me or me.startswith("127."):
        add("Your computer", False, "It has no network at all")
        return {"rows": rows, "say": "Turn on Wi-Fi, or plug in the cable. Check that airplane mode is off."}
    if me.startswith("169.254."):
        add("Your computer", False, "The router gave it no address (%s)" % me)
        return {"rows": rows, "say": "Turn Wi-Fi off and on again. If that doesn't help, turn the router off for 30 seconds."}
    add("Your computer", True, "Its address is %s" % me)
    near = None
    if gate:
        try:
            near = ping(gate, 3)
            add("Your router", True, "%s answers in %g ms" % (gate, near["average"]))
        except Cant:
            add("Your router", None, "%s doesn't answer pings. Many don't, so that's not for sure a problem" % gate)
    far = [knock(ip, 443) for ip in ("1.1.1.1", "8.8.8.8")]
    out = any(x and x > 0 for x in far)
    add("The internet", out, "Answers in %g ms" % min(x for x in far if x and x > 0) if out else "Nobody outside answers")
    try:
        t = time.time()
        socket.getaddrinfo("example.com", 443)
        names = True
        add("Names (DNS)", True, "example.com was found in %d ms" % ((time.time() - t) * 1000))
    except OSError:
        names = False
        add("Names (DNS)", False, "example.com can't be found")
    try:
        r = get("http://example.com/", timeout=8)
        web = r["code"] == 200 and b"Example Domain" in r["body"]
        add("Websites", web, "example.com opens in %d ms" % r["ms"] if web else "Another page came back: maybe a sign-in page")
    except (OSError, ValueError):
        web = False
        add("Websites", False, "example.com doesn't open")
    if web:
        say = "**Your internet works.** If one site doesn't open, the problem is that site." + (" But the way to your router is slow, so the Wi-Fi is the weak part." if near and near["average"] > 30 else "")
    elif out and not names:
        say = "**Only the names don't work.** Restart the router. If it comes back, use the DNS server 1.1.1.1 in your network settings."
    elif not out and names:
        say = "**Something blocks the way out**, like a firewall, a VPN or a school network."
    elif not out:
        say = "**The router has no internet.** Turn it off for 30 seconds. If that doesn't help, call your internet company." if near else "**You can't get past your router.** Turn it off for 30 seconds, and move closer to it."
    else:
        say = "**You may have to sign in first.** Open a browser and look for a sign-in page, like in a hotel or at school."
    return {"rows": rows, "say": say}


DO = {"site": lambda b: site(b.get("what")), "ping": lambda b: ping(b.get("what")), "dns": lambda b: records(b.get("what")), "ports": lambda b: ports(b.get("what"), b.get("ports")), "trace": lambda b: trace(b.get("what")), "wifi": lambda b: wifi(), "devices": lambda b: devices(), "speed": lambda b: speed(), "doctor": lambda b: doctor()}


def install(server, send, here):
    H = server.Handler
    old_get, post = H.do_GET, H.do_POST
    line = threading.Semaphore(3)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/network", "/skin/network.js"):
            with open(os.path.join(here, "skin", "network.html" if path == "/network" else "network.js"), "rb") as f:
                return send(self, 200, f.read(), "text/html; charset=utf-8" if path == "/network" else "text/javascript; charset=utf-8")
        return old_get(self)

    def do_POST(self):
        if self.path.split("?")[0] != "/network/api":
            return post(self)
        host, n = self.headers.get("Host", ""), int(self.headers.get("Content-Length") or 0)
        if self.headers.get("Origin", "http://" + host) != "http://" + host or self.headers.get("X-Network") != "1" or n > 5000:
            self.close_connection = True
            return send(self, 403, {"error": "That request came from another website."})
        raw = self.rfile.read(n)
        if not self._who():
            return send(self, 401, {"error": "Open Akshaj Chatbot first, and sign in or go on as a guest."})
        if not line.acquire(timeout=1):
            return send(self, 429, {"error": "Three tests are running already. Wait until one is done."})
        try:
            b = json.loads(raw or b"{}")
            work = DO.get(b.get("do"))
            if not work:
                raise Cant("There's no test like that.")
            return send(self, 200, work(b))
        except Cant as e:
            return send(self, 400, {"error": str(e)})
        except Exception as e:
            return send(self, 400, {"error": "That didn't work: %s" % str(e)[-160:]})
        finally:
            line.release()
    H.do_GET, H.do_POST = do_GET, do_POST
