"""Extra features 149 to 190: exact help for programming. Converters, explainers, and checks for code you paste.
Nothing you paste is run, and none of it leaves the computer."""
import ast
import base64
import binascii
import csv
import datetime
import difflib
import hashlib
import html
import io
import ipaddress
import itertools
import json
import re
import secrets
import struct
import urllib.parse
import uuid

from workshop import I, N, f, g, say

S = re.S


def block(q, n=0):
    """What's in the first ``` block, or None."""
    m = re.findall(r"```[ \t]*([\w+#-]*)[ \t]*\n?(.*?)```", q, S)
    return (m[n][1].strip("\n"), m[n][0].lower()) if len(m) > n else None


def body(q):
    """What was pasted: in a block, after a colon, or from the second line on."""
    b = block(q)
    if b:
        return b[0]
    m = re.match(r"^[^\n:{\[<]{3,90}:\s*(.+)$", q, S) or re.match(r"^[^\n]{3,90}\n(.+)$", q, S)
    return m[1].strip().strip("`") if m else None


def code(t, lang="text"):
    if "```" in t:
        raise ValueError("it would break the answer")
    return "```%s\n%s\n```" % (lang, t.rstrip("\n"))


def ask(q, rx):
    """Only the first line decides what's asked, so words inside pasted text don't count."""
    return re.search(rx, re.split(r"```|\n", q.strip(), maxsplit=1)[0][:200], I)


def s_(n, a, b=None):
    return "%s %s" % ("{:,}".format(n), a if n == 1 else b or a + "s")


# ---------------------------------------------------------------- changing one kind of data into another
def rows_of(t):
    t = t.strip("\n")
    first = t.split("\n")[0]
    sep = max(",\t;|", key=first.count)
    return [[c.strip() for c in r] for r in csv.reader(io.StringIO(t), delimiter=sep) if any(c.strip() for c in r)] if first.count(sep) else []


def json_in(q):
    t = body(q) or ""
    i = min([k for k in (q.find("{"), q.find("[")) if k >= 0] or [-1])
    for x in (t, q[i:].strip().rstrip("`") if i >= 0 else ""):
        try:
            v = json.loads(x)
            if isinstance(v, (dict, list)):
                return v
        except ValueError:
            pass
    return None


def flat(x, at=""):
    """{"a": {"b": 1}} as {"a.b": 1}"""
    if isinstance(x, dict):
        return {k: v for a, b in x.items() for k, v in flat(b, at + "." + str(a) if at else str(a)).items()}
    return {at or "value": json.dumps(x, ensure_ascii=False) if isinstance(x, (list, bool)) or x is None else x}


def json_csv(q):
    if not ask(q, r"\bjson\b.{0,30}\b(?:to|into|as)\b.{0,12}\bcsv\b"):
        return None
    d = json_in(q)
    if isinstance(d, dict):
        d = next((v for v in d.values() if isinstance(v, list) and v and isinstance(v[0], dict)), [d])
    if not d or not all(isinstance(x, dict) for x in d):
        return None
    rows = [flat(x) for x in d]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(keys)
    w.writerows([[r.get(k, "") for k in keys] for r in rows])
    return say(code(out.getvalue(), "csv"), "%s and %s" % (s_(len(rows), "row"), s_(len(keys), "column")), *(["Things inside things got names like %s" % next(k for k in keys if "." in k)] if any("." in k for k in keys) else []))


def value(t):
    if re.fullmatch(r"-?(?:0|[1-9]\d{0,14})", t):
        return int(t)
    if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", t):
        return float(t)
    return {"true": True, "false": False, "null": None, "": None}.get(t.lower(), t)


def csv_json(q):
    if not ask(q, r"\bcsv\b.{0,30}\b(?:to|into|as)\b.{0,12}\bjson\b"):
        return None
    r = rows_of(body(q) or "")
    if len(r) < 2 or len(set(r[0])) != len(r[0]):
        return None
    return say(code(json.dumps([dict(zip(r[0], [value(c) for c in x] + [None] * len(r[0]))) for x in r[1:]], indent=2, ensure_ascii=False), "json"), "%s, with the names from the first line" % s_(len(r) - 1, "thing"), "Numbers and true/false aren't in quotes. Numbers that start with 0, like a zip code, stay text")


def csv_table(q):
    if not ask(q, r"\bmarkdown table\b|\btable (?:from|out of) (?:this|these|my)\b") or not ask(q, r"\b(?:make|turn|convert|table|format)\b"):
        return None
    r = rows_of(body(q) or "")
    if len(r) < 2:
        return None
    n = max(map(len, r))
    r = [[c.replace("|", "\\|") for c in x] + [""] * (n - len(x)) for x in r]
    w = [max(3, *(len(x[k]) for x in r)) for k in range(n)]
    line = lambda x: "| " + " | ".join(c.ljust(w[k]) for k, c in enumerate(x)) + " |"
    return say(code("\n".join([line(r[0]), "|" + "|".join("-" * (k + 2) for k in w) + "|"] + [line(x) for x in r[1:]]), "markdown"))


def json_yaml(q):
    if not ask(q, r"\bjson\b.{0,30}\b(?:to|into|as)\b.{0,12}\bya?ml\b|\bya?ml\b.{0,30}\b(?:to|into|as)\b.{0,12}\bjson\b"):
        return None
    import yaml
    if ask(q, r"\bjson\b.{0,30}\b(?:to|into|as)\b.{0,12}\bya?ml\b"):
        d = json_in(q)
        return say(code(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, default_flow_style=False), "yaml")) if d is not None else None
    t = body(q)
    if not t or re.search(r"(?:^|[\s:-])[&*]\w", t):              # (a few of these could unfold into gigabytes)
        return None
    try:
        d = yaml.safe_load(t)
    except yaml.YAMLError as e:
        at = getattr(e, "problem_mark", None)
        return say("**That isn't valid YAML**%s: %s" % (", on line %d" % (at.line + 1) if at else "", getattr(e, "problem", None) or "I can't read it"), "YAML uses spaces to show what's inside what, never tabs")
    return say(code(json.dumps(d, indent=2, ensure_ascii=False, default=str), "json")) if isinstance(d, (dict, list)) else None


def json_tidy(q):
    if not ask(q, r"\b(?:format|prettify|pretty[ -]?print|tidy|beautify|indent|minify|compress|shrink|sort)\b.{0,20}\bjson\b"):
        return None
    d = json_in(q)
    if d is None:
        return None
    small = json.dumps(d, separators=(",", ":"), ensure_ascii=False)
    if ask(q, r"\b(?:minify|compress|shrink)\b"):
        return say(code(small, "json"), s_(len(small), "character"))
    return say(code(json.dumps(d, indent=2, ensure_ascii=False, sort_keys=bool(ask(q, r"\bsort\b"))), "json"))


def arg(q, rx):
    """The words after a command, with quotes around them taken off."""
    m = re.match(r"^\s*(?:please\s+|can you\s+)?" + rx + r"\s*:?\s+(.+?)\s*$", q, I | S)
    if not m:
        return None
    t = m[m.lastindex].strip()
    b = block(t)
    return b[0] if b else t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "\"'`" else t


def base_64(q):
    t = arg(q, r"(?:(?:base ?64)[ -](?:encode)|encode(?: this)?(?: (?:to|in|as|into))? base ?64)") or (lambda m: m and m[1])(re.match(r"^\s*(?:convert|encode)\s+(.+?)\s+(?:to|in|into|as)\s+base ?64\s*[.?]?$", q, I | S))
    if t:
        t = t.strip("\"'`")
        return say(code(base64.b64encode(t.encode()).decode()), "Base64 isn't a secret code. Anyone can turn it back")
    t = arg(q, r"(?:base ?64[ -]decode|decode(?: this| the)? base ?64(?: text| string)?|what does the base ?64)") or (lambda m: m and m[1])(re.match(r"^\s*decode\s+(\S+)\s+from\s+base ?64\s*$", q, I))
    if not t:
        return None
    raw = re.sub(r"\s+", "", t).replace("-", "+").replace("_", "/").rstrip("=")
    if not re.fullmatch(r"[A-Za-z0-9+/]+", raw):
        return None
    try:
        b = base64.b64decode(raw + "=" * (-len(raw) % 4))
    except (ValueError, binascii.Error):
        return say("**That isn't complete base64.** Some letters are missing at the end")
    try:
        text = b.decode()
        if any(ord(c) < 32 and c not in "\n\r\t" for c in text):
            raise ValueError
        return say(code(text))
    except ValueError:
        what = next((n for k, n in ((b"\x89PNG", "a PNG picture"), (b"\xff\xd8", "a JPEG picture"), (b"%PDF", "a PDF"), (b"PK", "a ZIP file"), (b"GIF8", "a GIF")) if b.startswith(k)), "not text")
        return say("It's **%s**, %s long" % (what, s_(len(b), "byte")), "It starts with %s" % b[:12].hex(" "))


def url_code(q):
    t = arg(q, r"(?:url[ -]?encode|percent[ -]?encode|encode(?: this)? (?:for|as) (?:a )?url)")
    if t:
        return say(code(urllib.parse.quote(t, safe="")))
    t = arg(q, r"(?:url[ -]?decode|percent[ -]?decode|decode(?: this)? url)")
    if t:
        u = urllib.parse.urlsplit(t)
        out = say(code(urllib.parse.unquote_plus(t) if "://" not in t else urllib.parse.unquote(t)))
        out["steps"] += ["%s = %s" % (k, v) for k, v in urllib.parse.parse_qsl(u.query)][:15] if u.query else []
        return out


def html_code(q):
    t = arg(q, r"(?:(?:html[ -]?)?escape(?: this)?(?: for)? html|html[ -]?(?:escape|encode))")
    if t:
        return say(code(html.escape(t)), "Now a browser shows it as text and doesn't run it")
    t = arg(q, r"(?:unescape(?: this)?(?: html)?|html[ -]?(?:unescape|decode))")
    return say(code(html.unescape(t))) if t else None


def hashes(q):
    m = re.match(r"^\s*(?:what(?:'s| is)\s+)?(?:the\s+)?(md5|sha-?1|sha-?256|sha-?512)\s+(?:hash\s+|checksum\s+)?(?:of|for)\s+(.+?)\s*\??\s*$", q, I | S) or re.match(r"^\s*(?:hash)\s+(?:with\s+)?(md5|sha-?1|sha-?256|sha-?512)\s*:\s*(.+)$", q, I | S)
    if not m or re.search(r"\bfile\b|\bbitcoin\b", m[2], I):
        return None
    k, t = m[1].lower().replace("-", ""), m[2].strip().strip("\"'`")
    note = "%s is broken for security: use SHA-256" % k.upper() if k in ("md5", "sha1") else "For passwords, use something slow like bcrypt or Argon2"
    return say(code(hashlib.new(k, t.encode()).hexdigest()), "Of \"%s\", with nothing after it. A new line at the end would change everything" % t[:60], note)


def random_id(q):
    m = re.search(r"\b(?:make|generate|create|give me|i need)\s+(?:me\s+)?(an?|\d{1,2}|some)?\s*(?:new\s+|random\s+|secret\s+)*(uuids?|guids?|tokens?|api keys?|secret keys?)\b(?!\s+(?:for|from|with)\s+\w+\s+(?:api|account))", q, I)
    if not m or len(q) > 70:
        return None
    n = int(m[1]) if m[1] and m[1].isdigit() else 5 if (m[1] or "").lower() == "some" else 1
    n = max(1, min(n, 50))
    if re.match(r"uu|gu", m[2], I):
        return say(code("\n".join(str(uuid.uuid4()) for _ in range(n))), "Version 4: 122 random bits, so two are never the same")
    return say(code("\n".join(secrets.token_urlsafe(32) for _ in range(n))), "256 random bits. Keep it out of your code and off GitHub: put it in a .env file")


def jwt(q):
    m = re.search(r"\b(eyJ[\w-]+)\.(eyJ[\w-]+)\.([\w-]*)", q)
    if not m or not re.search(r"\b(?:decode|jwt|token|what|read|inside)\b", q[:m.start()] + q[m.end():], I):
        return None
    a, b = (json.loads(base64.urlsafe_b64decode(x + "=" * (-len(x) % 4))) for x in (m[1], m[2]))
    notes = []
    for k, name in (("iat", "Made"), ("nbf", "Works from"), ("exp", "Runs out")):
        if isinstance(b.get(k), (int, float)):
            t = datetime.datetime.fromtimestamp(b[k], datetime.timezone.utc)
            notes.append("%s: %s%s" % (name, t.strftime("%Y-%m-%d %H:%M UTC"), " (**already over**)" if k == "exp" and t < datetime.datetime.now(datetime.timezone.utc) else ""))
    if str(a.get("alg")).lower() == "none":
        notes.append("**alg is none**: it isn't signed, so never trust it")
    return say(code(json.dumps(a, indent=2) + "\n" + json.dumps(b, indent=2), "json"), *notes, "I only read it. I didn't check the signature", "If it's a real one, treat it like a password")


# ---------------------------------------------------------------- time
def unix(q):
    m = re.search(r"\b(?:unix|epoch|timestamp)\b", q, I)
    n = re.search(r"(?<![\d.])(\d{9,10}|\d{12,13})(?![\d.])", q)
    if m and n:
        s = int(n[1]) / (1000 if len(n[1]) > 11 else 1)
        t = datetime.datetime.fromtimestamp(s, datetime.timezone.utc)
        return say("**%s UTC**" % t.strftime("%A, %B %d, %Y, %H:%M:%S").replace(" 0", " "), "On this computer's clock: %s" % t.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"), "ISO: %s" % t.strftime("%Y-%m-%dT%H:%M:%SZ"), *(["It has %d digits, so it's in milliseconds, like in JavaScript" % len(n[1])] if len(n[1]) > 11 else []))
    if not m or not re.search(r"\b(?:unix|epoch)\s*(?:time)?(?:stamp)?\b|\btimestamp (?:of|for)\b", q, I):
        return None
    if re.search(r"\b(?:now|current|right now)\b", q, I) and len(q) < 70:
        return say("**%d**" % datetime.datetime.now().timestamp(), "The seconds since January 1, 1970, in UTC")
    from home import date
    d = date(q)
    if not d:
        return None
    c = re.search(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?\s*(am|pm)?\b", q, I)
    h, mi, se = (int(c[1]) % 12 + 12 * (c[4].lower() == "pm") if c[4] else int(c[1]), int(c[2]), int(c[3] or 0)) if c else (0, 0, 0)
    t = datetime.datetime(d.year, d.month, d.day, h, mi, se, tzinfo=datetime.timezone.utc)
    return say("**%d**" % t.timestamp(), "For %s UTC. Your own time zone gives another number" % t.strftime("%Y-%m-%d %H:%M:%S"))


DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
MON = "January February March April May June July August September October November December".split()


def part(t, low, high, names=()):
    """One part of a cron line as the numbers it means."""
    out = set()
    for p in t.split(","):
        m = re.fullmatch(r"(\*|[\w]+)(?:-(\w+))?(?:/(\d+))?", p)
        if not m:
            raise ValueError(p)
        num = lambda x: next((i + low if low else i for i, n in enumerate(names) if n[:3].lower() == x.lower()[:3]), None) if not x.isdigit() else int(x)
        a, b = (low, high) if m[1] == "*" else (num(m[1]), num(m[2]) if m[2] else high if m[3] else num(m[1]))
        if a is None or b is None or not low <= a <= b <= high or m[3] and not int(m[3]):
            raise ValueError(p)
        out |= set(range(a, b + 1, int(m[3] or 1)))
    return out


def runs(line, now, n=3):
    a, b, c, d, e = line.split()
    mi, ho, da, mo, wd = part(a, 0, 59), part(b, 0, 23), part(c, 1, 31), part(d, 1, 12, MON), {x % 7 for x in part(e, 0, 7, DAYS)}
    t, out = now.replace(hour=0, minute=0, second=0, microsecond=0), []
    for _ in range(366 * 5):
        day, week = t.day in da, (t.weekday() + 1) % 7 in wd
        if t.month in mo and (day or week if not c.startswith("*") and not e.startswith("*") else day and week):   # (with both, cron runs on either)
            for h, m in itertools.product(sorted(ho), sorted(mi)):
                x = t.replace(hour=h, minute=m)
                if x > now:
                    out.append(x)
                    if len(out) == n:
                        return out
        t += datetime.timedelta(days=1)
    return out


def listing(x):
    x = [str(i) for i in x]
    return x[0] if len(x) == 1 else ", ".join(x[:-1]) + " and " + x[-1]


def describe(line):
    a, b, c, d, e = line.split()
    hm = lambda h, m: "%d:%02d %s" % (h % 12 or 12, m, "AM" if h < 12 else "PM")
    mi, ho = sorted(part(a, 0, 59)), sorted(part(b, 0, 23))
    every = lambda t, u: "every %s" % u if t == "*" else "every %s %ss" % (t[2:], u) if re.fullmatch(r"\*/\d+", t) else None
    if len(mi) * len(ho) <= 6:
        when = "at " + listing([hm(h, m) for h in ho for m in mi])
    else:
        when = every(a, "minute") or ("on the hour" if mi == [0] else "at minute %s" % listing(mi))
        when += "" if b == "*" else ", " + (every(b, "hour") if every(b, "hour") else "from %s to %s" % (hm(ho[0], 0), hm(ho[-1], 59)) if ho == list(range(ho[0], ho[-1] + 1)) else "in the hours of %s" % listing([hm(h, 0) for h in ho])) if mi != [0] or b != "*" else " of every hour"
        when = "every hour, on the hour" if a == "0" and b == "*" else when.replace("on the hour, every", "every")
    wd = sorted({x % 7 for x in part(e, 0, 7, DAYS)})
    days = [] if e == "*" else ["Monday to Friday" if wd == [1, 2, 3, 4, 5] else "on weekends" if wd == [0, 6] else "on " + listing([DAYS[x] + "s" for x in wd])]
    if c != "*":
        days.append("on day %s of the month" % listing(sorted(part(c, 1, 31))) if not every(c, "day") else every(c, "day"))
    return when[0].upper() + when[1:] + (", " + " or ".join(days) if days else ", every day" if len(mi) * len(ho) <= 6 else "") + (", in " + listing([MON[x - 1] for x in sorted(part(d, 1, 12, MON))]) if d != "*" else "")


CRON = r"((?:[\d*][\d*,/-]*)\s+(?:[\d*][\d*,/-]*)\s+(?:[\d*][\d*,/-]*)\s+(?:[\d*][\w*,/-]*|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[\w,/-]*)\s+(?:[\d*][\w*,/-]*|(?:sun|mon|tue|wed|thu|fri|sat)[\w,/-]*))(?![\d*])"


def cron(q, now=None):
    if not re.search(r"\bcron(?:tab|job)?\b", q, I):
        return None
    m = re.search(CRON, q, I)
    if m:
        line = " ".join(m[1].split())
    else:
        if not re.search(r"\b(?:every|each|daily|hourly|weekly|monthly|weekdays?|weekends?)\b", q, I) or not re.search(r"\b(?:write|make|what|cron (?:for|to|that|line|expression|job)|give)\b", q, I):
            return None
        mi, ho, da, wd = "0", "0", "*", "*"
        t = re.search(r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", q, I)
        k = re.search(r"\bevery\s+(\d{1,2})\s+(minute|hour|day)s?\b", q, I)
        if t:
            h = int(t[1]) % 12 + 12 * (t[3].lower() == "pm") if t[3] else int(t[1])
            mi, ho = str(int(t[2] or 0)), str(h)
        elif re.search(r"\bat noon\b", q, I):
            ho = "12"
        if k:
            n = int(k[1])
            if k[2].lower() == "minute":
                if not n or 60 % n:
                    return say("**One cron line can't do every %d minutes**, because it starts over at each hour" % n, "Numbers that go into 60 work: 1, 2, 3, 4, 5, 6, 10, 12, 15, 20 and 30")
                mi, ho = "*/%d" % n if n > 1 else "*", "*"
            elif k[2].lower() == "hour":
                if not n or 24 % n:
                    return say("**One cron line can't do every %d hours**, because it starts over each day" % n, "Numbers that go into 24 work: 1, 2, 3, 4, 6, 8 and 12")
                mi, ho = "0", "*/%d" % n if n > 1 else "*"
            else:
                da = "*/%d" % n
        elif re.search(r"\b(?:every|each) minute\b", q, I):
            mi, ho = "*", "*"
        elif re.search(r"\b(?:every|each) hour\b|\bhourly\b", q, I):
            ho = "*"
        elif re.search(r"\bmonth(?:ly)?\b", q, I):
            x = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)\b", q)
            da = x[1] if x else "1"
        got = sorted({i for i, n in enumerate(DAYS) if re.search(r"\b%s?\b" % (n + "s"), q, I)})
        wd = "1-5" if re.search(r"\b(?:weekday|school day|work day)s?\b", q, I) else "0,6" if re.search(r"\bweekends?\b", q, I) else ",".join(map(str, got)) if got else "0" if re.search(r"\bweek(?:ly)?\b", q, I) else "*"
        line = " ".join((mi, ho, da, "*", wd))
    try:
        text, next_ = describe(line), runs(line, now or datetime.datetime.now())
    except ValueError as e:
        return say("**That isn't a valid cron line**: I can't use `%s`" % e, "The order is: minute (0-59), hour (0-23), day of the month (1-31), month (1-12), day of the week (0-7, where 0 and 7 are Sunday)")
    return say("`%s`: **%s**" % (line, text), *(["Next: " + ", then ".join(x.strftime("%a %b ") + "%d, %s" % (x.day, x.strftime("%H:%M")) for x in next_)] if next_ else ["It never runs"]), "The order is: minute, hour, day of the month, month, day of the week")


# ---------------------------------------------------------------- things people look up
HTTP = {200: "OK. It worked", 201: "Created. The new thing was made", 202: "Accepted. It'll be done later", 204: "No Content. It worked, and there's nothing to send back", 206: "Partial Content. A piece of a file, like when you skip in a video", 301: "Moved Permanently. Use the new address from now on", 302: "Found. Go to another address for now", 304: "Not Modified. The copy your browser kept is still good", 307: "Temporary Redirect. Same request, other address", 308: "Permanent Redirect. Same request, new address from now on",
        400: "Bad Request. The server can't read what you sent: check your JSON and the names of your fields", 401: "Unauthorized. You aren't signed in, or the key is wrong or missing", 403: "Forbidden. It knows who you are, but you aren't allowed", 404: "Not Found. Nothing is at that address: check the spelling and the path", 405: "Method Not Allowed. The address is right, but not for this: maybe POST and not GET", 408: "Request Timeout. You took too long to send it", 409: "Conflict. It clashes with what's already there", 410: "Gone. It was there, and it was deleted on purpose", 413: "Content Too Large. The file is too big",
        415: "Unsupported Media Type. Set the Content-Type header, often to application/json", 418: "I'm a teapot. A joke from 1998 that stayed", 422: "Unprocessable Content. It can be read, but a value isn't right", 429: "Too Many Requests. Slow down, and look for a Retry-After header", 500: "Internal Server Error. The server's own code broke: look at its logs", 501: "Not Implemented. The server can't do that yet", 502: "Bad Gateway. The server behind this one sent nonsense, or crashed", 503: "Service Unavailable. It's too busy, or being fixed. Try later", 504: "Gateway Timeout. The server behind this one took too long"}


def http(q):
    m = re.search(r"\b(?:http|status(?: code)?|error(?: code)?|response(?: code)?)\s*(?:code\s*|error\s*|status\s*)?([1-5]\d\d)\b|\b([1-5]\d\d)\s+(?:error|status|response|http)\b", q, I)
    k = m and int(m[1] or m[2])
    if k not in HTTP or len(q) > 90 or not re.search(r"\bhttp\b|\bmean|\bwhat\b", q, I):
        return None
    a, b = HTTP[k].split(". ", 1) if ". " in HTTP[k] else (HTTP[k], "")
    return say("**%d %s**: %s" % (k, a, b), {2: "2xx means it worked", 3: "3xx means go somewhere else", 4: "4xx means the one who asked did something wrong", 5: "5xx means the server did something wrong"}[k // 100])


PORTS = {"ftp": 21, "ssh": 22, "sftp": 22, "telnet": 23, "smtp": 25, "dns": 53, "http": 80, "pop3": 110, "ntp": 123, "imap": 143, "https": 443, "mysql": 3306, "rdp": 3389, "postgres": 5432, "postgresql": 5432, "vnc": 5900, "redis": 6379, "mongodb": 27017, "mqtt": 1883, "ollama": 11434, "jupyter": 8888, "minecraft": 25565, "flask": 5000, "django": 8000, "vite": 5173, "octoprint": 5000, "home assistant": 8123, "node-red": 1880}


def ports(q):
    m = re.search(r"\b(?:what|which)\s+port\b.*?\b(%s)\b|\b(%s)\s+(?:default\s+)?port\b(?=\s*(?:number)?\s*\??$)" % (("|".join(sorted(PORTS, key=len, reverse=True)),) * 2), q, I)
    if m:
        k = (m[1] or m[2]).lower()
        return say("**Port %d**" % PORTS[k], "That's the usual one. A program can be told to use another", *(["With encryption it's 8883"] if k == "mqtt" else []))
    m = re.search(r"\bwhat(?:'s| is| uses| runs on)\s+(?:on\s+)?port\s+(\d{1,5})\b", q, I)
    if m:
        n = [k.upper() if len(k) < 6 else k.capitalize() for k, v in PORTS.items() if v == int(m[1])]
        return say("Usually **%s**" % " or ".join(n), "Any program can use any port, so that's not for sure") if n else None


def chmod(q):
    if not re.search(r"\bchmod\b|\bpermissions?\b", q, I):
        return None
    m = re.search(r"\b0?([0-7]{3})\b", q)
    x = re.search(r"(?<![\w-])[-d]?((?:[r-][w-][x-]){3})(?![\w-])", q)
    if not m and not x:
        return None
    n = m[1] if m else "".join(str(4 * (x[1][k] == "r") + 2 * (x[1][k + 1] == "w") + (x[1][k + 2] == "x")) for k in (0, 3, 6))
    can = lambda d: listing([w for b, w in ((4, "read"), (2, "change"), (1, "run")) if int(d) & b]) if int(d) else "do nothing"
    sym = "".join("".join(c if int(d) & b else "-" for b, c in ((4, "r"), (2, "w"), (1, "x"))) for d in n)
    return say("`chmod %s` is `%s`" % (n, sym), "You can %s" % can(n[0]), "Your group can %s" % can(n[1]), "Everyone else can %s" % can(n[2]), *(["**Everyone can change it.** That's risky: 755 or 644 is usually enough"] if int(n[2]) & 2 else []), *(["For an SSH key, use 600"] if re.search(r"\bssh\b|\bkey\b", q, I) and n != "600" else []))


def subnet(q):
    m = re.search(r"\b(\d{1,3}(?:\.\d{1,3}){3})(?:/(\d{1,2})|\s+(?:mask\s+)?(255(?:\.\d{1,3}){3}))\b", q)
    if not m:
        return None
    a = ipaddress.ip_interface("%s/%s" % (m[1], m[2] or m[3]))
    w = a.network
    n = w.num_addresses
    hosts = n if w.prefixlen >= 31 else n - 2
    return say("The network is **%s**, with room for **%s**" % (w, s_(hosts, "device")), *(["From %s to %s" % (w[0 if w.prefixlen >= 31 else 1], w[-1 if w.prefixlen >= 31 else -2])] if n > 1 else []), "Mask: %s" % w.netmask, *(["Broadcast: %s" % w.broadcast_address] if w.prefixlen < 31 else []), "It's a private address, for inside a home or school" if a.ip.is_private else "It's a public address")


def ver(t):
    m = re.fullmatch(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-([\w.-]+))?", t, I)
    return (int(m[1]), int(m[2] or 0), int(m[3] or 0)), m[4]


def newer(a, b):
    (x, p), (y, r) = ver(a), ver(b)
    if x != y:
        return 1 if x > y else -1
    if p == r:
        return 0
    if not p or not r:
        return 1 if not p else -1                                # (1.0.0-beta comes before 1.0.0)
    k = lambda t: [(0, int(c), "") if c.isdigit() else (1, 0, c) for c in t.split(".")]
    return 1 if k(p) > k(r) else -1


V = r"(v?\d+\.\d+(?:\.\d+)?(?:-[\w.-]*\w)?)"


def versions(q):
    m = re.search(V + r"\s+(?:newer|older|higher|lower|later|bigger|vs\.?|or|and|than)\b.*?" + V, q, I)
    if not m or not re.search(r"\bversions?\b|\bnewer\b|\bolder\b", q, I) or (m[1].count(".") < 2 and m[2].count(".") < 2 and not re.search(r"\bversions?\b", q, I)):
        return None
    k = newer(m[1], m[2])
    if not k:
        return say("**They're the same version**")
    a, b = (m[1], m[2]) if k > 0 else (m[2], m[1])
    x, y = ver(a)[0], ver(b)[0]
    kind = "a big update that can break things" if x[0] != y[0] else "new features" if x[1] != y[1] else "small fixes" if x[2] != y[2] else "a finished version after a test version"
    return say("**%s** is newer than %s" % (a, b), "Each number counts by itself, so 10 comes after 9", "Going from %s to %s should be %s" % (b, a, kind))


def semver(q):
    m = re.search(r"(?<![\w.])([\^~]|>=)\s*v?(\d+)\.(\d+)(?:\.(\d+))?", q)
    if not m or not re.search(r"\b(?:mean|package\.json|npm|version|semver|platformio|allow|match)", q, I):
        return None
    a, b, c = int(m[2]), int(m[3]), int(m[4] or 0)
    if m[1] == "^":
        top = (a + 1, 0, 0) if a else (0, b + 1, 0) if b else (0, 0, c + 1)
    else:
        top = (a, b + 1, 0) if m[1] == "~" else None
    if not top:
        return say("**%d.%d.%d or anything newer**, even big updates that can break things" % (a, b, c), "^ is safer: it stops before the next big version")
    return say("**%d.%d.%d or newer, but below %d.%d.%d**" % (a, b, c, *top), "^ allows new features and fixes. ~ allows only fixes", *(["Before 1.0, ^ is stricter, because everything can still change"] if m[1] == "^" and not a else []))


# ---------------------------------------------------------------- names, numbers and colors
def words_of(t):
    return [w for w in re.split(r"[^A-Za-z0-9]+", re.sub(r"([a-z0-9])([A-Z])|([A-Z]+)([A-Z][a-z])", lambda m: (m[1] or m[3]) + " " + (m[2] or m[4]), t)) if w]


CASES = {"camelcase": lambda w: w[0].lower() + "".join(x.capitalize() for x in w[1:]), "pascalcase": lambda w: "".join(x.capitalize() for x in w), "snakecase": lambda w: "_".join(w).lower(), "kebabcase": lambda w: "-".join(w).lower(), "constantcase": lambda w: "_".join(w).upper(), "uppersnakecase": lambda w: "_".join(w).upper(), "screamingsnakecase": lambda w: "_".join(w).upper()}
CASE = r"(camel|pascal|snake|kebab|constant|upper[ _]?snake|screaming[ _]?snake)[ _-]?case"


def naming(q):
    m = re.search(r"\b(?:convert|change|turn|write|put|what does|what is|what's)?\s*[\"'`]?([A-Za-z][\w -]{1,60}?)[\"'`]?\s+(?:look like\s+)?(?:to|in|into|as)\s+" + CASE, q, I) or (lambda k: k and re.match(r"(?s)(?=.*?%s)" % CASE + r".*?case\s*:\s*[\"'`]?([\w -]{2,60})", q, I))(ask(q, CASE + r"\s*:"))
    if not m:
        return None
    a, b = m[1], m[2]
    if re.fullmatch(r"(?:camel|pascal|snake|kebab|constant|upper.?snake|screaming.?snake)", a, I):
        a, b = b, a
    w = words_of(re.sub(r"^(?:convert|change|turn|write|put|what does|what is|what's)\s+", "", a, flags=I))
    k = re.sub(r"[ _]", "", b.lower()) + "case"
    if not w or w[0][0].isdigit():
        return None
    return say("`%s`" % CASES[k](w), "Others: " + ", ".join("`%s`" % CASES[c](w) for c in ("camelcase", "pascalcase", "snakecase", "kebabcase", "constantcase") if CASES[c](w) != CASES[k](w)))


def slug(q):
    import unicodedata
    t = arg(q, r"(?:slugify|make (?:a )?(?:url )?slug(?: (?:from|for|of|out of))?|(?:url )?slug (?:for|of|from))")
    if not t:
        return None
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", re.sub(r"['\u2019]", "", t.lower())).strip("-")
    return say("`%s`" % t) if t else None


def integers(q):
    m = re.search(r"\b(u?)int(8|16|32|64)(?:_t)?\b|\b(unsigned |signed )?(byte|char|short|int|long long|long)\b(?=.*\b(?:arduino|esp32|range|max(?:imum)?|biggest|hold)\b)", q, I)
    if not m or not re.search(r"\b(?:range|max(?:imum)?|biggest|largest|bytes?|size|big|hold|fit)\b", q, I) or not re.search(r"\b(?:what|how|which|range|max|biggest|largest)\b", q, I) or len(q) > 110:
        return None
    notes = []
    if m[2]:
        n, un, name = int(m[2]), bool(m[1]), "%sint%s_t" % (m[1].lower(), m[2])
    else:
        t, un = m[4].lower(), (m[3] or "").strip().lower() == "unsigned" or m[4].lower() == "byte"
        uno = bool(re.search(r"\b(?:uno|nano|mega|avr)\b", q, I)) or bool(re.search(r"\barduino\b", q, I)) and not re.search(r"\besp32\b", q, I)
        n = {"byte": 8, "char": 8, "short": 16, "int": 16 if uno else 32, "long": 32, "long long": 64}[t]
        name = (m[3] or "").lower() + t
        if t == "int":
            notes.append("That's on an Uno, Nano or Mega. On an ESP32 it's 32 bits" if uno else "On an Arduino Uno it's only 16 bits, up to 32,767")
    low, high = (0, 2 ** n - 1) if un else (-2 ** (n - 1), 2 ** (n - 1) - 1)
    return say("`%s` goes from **%s to %s**" % (name, "{:,}".format(low), "{:,}".format(high)), "%s, which is %d bits" % (s_(n // 8, "byte"), n), "One more than the biggest wraps around to %s" % "{:,}".format(low), *notes, *(["millis() needs an unsigned long, and it starts over after 49.7 days"] if name in ("int", "long", "unsigned long") and re.search(r"\barduino\b|\bmillis\b", q, I) else []))


def rgb(h):
    h = h.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))


HEX = r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"


def hsl(q):
    m = re.search(HEX, q)
    if m and re.search(r"\bhsl\b", q, I):
        r, g_, b = (x / 255 for x in rgb(m[1]))
        a, z = max(r, g_, b), min(r, g_, b)
        li, d = (a + z) / 2, a - z
        s = 0 if not d else d / (1 - abs(2 * li - 1))
        h = 0 if not d else ((g_ - b) / d % 6 if a == r else (b - r) / d + 2 if a == g_ else (r - g_) / d + 4) * 60
        return say("`hsl(%d %d%% %d%%)`" % (round(h) % 360, round(s * 100), round(li * 100)), "Hue is the color, then how strong it is, then how light it is")
    m = re.search(r"\bhsl\(?\s*(\d{1,3})(?:deg)?[\s,]+(\d{1,3})%?[\s,]+(\d{1,3})%?\s*\)?", q, I)
    if m and re.search(r"\bhex\b|\brgb\b", q, I):
        h, s, li = int(m[1]) % 360, min(100, int(m[2])) / 100, min(100, int(m[3])) / 100
        k = lambda n: li - s * min(li, 1 - li) * max(-1, min((n + h / 30) % 12 - 3, 9 - (n + h / 30) % 12, 1))
        c = [round(255 * k(n)) for n in (0, 8, 4)]
        return say("`#%02x%02x%02x`" % tuple(c), "rgb(%d, %d, %d)" % tuple(c))


def contrast(q):
    m = re.findall(HEX, q)
    if len(m) != 2 or not re.search(r"\b(?:contrast|readable|read|accessib\w+|wcag)\b", q, I):
        return None
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    lum = lambda h: sum(k * lin(x / 255) for k, x in zip((0.2126, 0.7152, 0.0722), rgb(h)))
    a, b = sorted((lum(x) for x in m), reverse=True)
    r = int((a + 0.05) / (b + 0.05) * 100) / 100                 # (cut, not rounded: 4.497 isn't enough for 4.5)
    return say("**%s to 1**: %s" % (g(r), "great for all text" if r >= 7 else "fine for all text" if r >= 4.5 else "**only for big text**" if r >= 3 else "**too hard to read**"), "Normal text needs 4.5, and big text and icons need 3 (WCAG AA)")


def floats(q):
    m = re.search(r"(?<![\w.])(-?\d+(?:\.\d+)?)\s+(?:as|in|to|into)\s+(?:an?\s+)?(?:(32|64)[ -]?bit\s+|ieee[ -]?754\s*|single[ -]precision\s+|double[ -]precision\s+)+(?:float|floating[ -]point|double|number|hex)?", q, I)
    if m:
        big = m[2] == "64" or bool(re.search(r"\bdouble\b", q, I))
        x = float(m[1])
        b = struct.pack(">d" if big else ">f", x)
        back = struct.unpack(">d" if big else ">f", b)[0]
        t = "".join("{:08b}".format(c) for c in b)
        k = 11 if big else 8
        return say("`0x%s`" % b.hex().upper(), "Sign %s, exponent %s, fraction %s" % (t[0], t[1:1 + k], t[1 + k:]), *(["It's stored as %s, the closest one there is" % repr(back)] if back != x else ["It fits exactly"]))
    m = re.search(r"\b0x([0-9a-f]{8})\b.*\b(?:as|to|in|into)\s+(?:an?\s+)?(?:32[ -]?bit\s+)?float\b", q, I)
    if m:
        return say("**%s**" % g(struct.unpack(">f", bytes.fromhex(m[1]))[0], 7))


def bases(q):
    m = re.search(r"\b0([bo])([01234567]{1,64})\b|\b0x([0-9a-f]{1,16})\b", q, I)
    if not m or re.search(r"[&|^~]|<<|>>|\b(?:float|i2c|address|register|version)\b", q, I) or not re.search(r"\b(?:what|convert|decimal|hex(?:adecimal)?|binary|octal)\b", q, I) or len(q) > 80:
        return None
    n = int(m[3], 16) if m[3] else int(m[2], 2 if m[1].lower() == "b" else 8)
    return say("**%s**" % "{:,}".format(n), "Hex: `0x%X`" % n, "Binary: `0b%s`" % format(n, "b"), "Octal: `0o%s`" % format(n, "o"))


# ---------------------------------------------------------------- regex, logic and text
def explain_regex(q):
    m = re.match(r"^\s*(?:please\s+|can you\s+)?(?:explain|what does|describe)\s+(?:this\s+|the\s+)?(?:regex|regular expression|pattern)?\s*:?\s*[`/]?(.+?)[`/]?\s*(?:mean|do|match)?\s*\??\s*$", q, I | S)
    if not m or not re.search(r"\bregex\b|\bregular expression\b", q, I) or not re.search(r"[\\\[\](){}^$*+?|.]", m[1]) or len(m[1]) > 200:
        return None
    try:
        from re import _parser as P
    except ImportError:
        import sre_parse as P
    try:
        tree = P.parse(m[1])
    except re.error as e:
        return say("**That isn't a valid pattern**: %s" % e)
    out, cat = [], {"CATEGORY_DIGIT": "a digit", "CATEGORY_NOT_DIGIT": "anything but a digit", "CATEGORY_WORD": "a letter, digit or _", "CATEGORY_NOT_WORD": "anything but a letter, digit or _", "CATEGORY_SPACE": "a space or line break", "CATEGORY_NOT_SPACE": "anything but a space"}
    show = lambda c: "a space" if c == 32 else "a tab" if c == 9 else "a new line" if c == 10 else "\"%s\"" % chr(c)

    def one(op, a):
        op = str(op)
        if op == "LITERAL":
            return show(a)
        if op == "NOT_LITERAL":
            return "anything but %s" % show(a)
        if op == "ANY":
            return "any character"
        if op == "IN":
            neg = str(a[0][0]) == "NEGATE"
            x = ["%s to %s" % (chr(v[0]), chr(v[1])) if str(o) == "RANGE" else cat.get(str(v), str(v)) if str(o) == "CATEGORY" else show(v) for o, v in a if str(o) != "NEGATE"]
            return ("anything but " if neg else "" if len(x) == 1 else "one of: ") + (x[0] if len(x) == 1 else ", ".join(x))
        return None

    def walk(items, deep):
        text = ""

        def flush():
            nonlocal text
            if text:
                out.append("  " * deep + "- the text \"%s\"" % text)
                text = ""
        for op, a in items:
            o = str(op)
            if o == "LITERAL":
                text += chr(a)
                continue
            flush()
            pre = "  " * deep + "- "
            if o == "AT":
                out.append(pre + {"AT_BEGINNING": "at the start", "AT_END": "at the end", "AT_BOUNDARY": "at the edge of a word"}.get(str(a), str(a).lower()))
            elif o in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
                lo, hi, sub = a
                n = "maybe" if (lo, str(hi)) == (0, "1") else "any number of times (even 0)" if lo == 0 and str(hi) == "MAXREPEAT" else "%d or more times" % lo if str(hi) == "MAXREPEAT" else "%d times" % lo if lo == hi else "%d to %d times" % (lo, hi)
                n += ", as few as possible" if o == "MIN_REPEAT" else ""
                w = one(*sub[0]) if len(sub) == 1 else None
                out.append(pre + ("%s, %s" % (w, n) if w else "this, %s:" % n))
                if not w:
                    walk(sub, deep + 1)
            elif o == "SUBPATTERN":
                out.append(pre + ("group %d:" % a[0] if a[0] else "together:"))
                walk(a[3], deep + 1)
            elif o == "BRANCH":
                out.append(pre + "one of these:")
                for x in a[1]:
                    out.append("  " * (deep + 1) + "- choice:")
                    walk(x, deep + 2)
            elif o in ("ASSERT", "ASSERT_NOT"):
                out.append(pre + "%s %s:" % ("only if there's" if o == "ASSERT" else "only if there isn't", "this next" if a[0] > 0 else "this before"))
                walk(a[1], deep + 1)
            elif o == "GROUPREF":
                out.append(pre + "the same text as group %d" % a)
            else:
                out.append(pre + (one(op, a) or o.lower()))
        flush()
    walk(tree, 0)
    return say("`%s` looks for:\n\n%s" % (m[1], "\n".join(out[:40])), "Try it: *Test the regex %s on* and then your text" % m[1])


def truth(q):
    m = re.match(r"^\s*(?:make|show|give me|write|draw|what(?:'s| is))?\s*(?:me\s+)?(?:a|the)?\s*truth table\s+(?:for|of)\s*:?\s*(.{1,80}?)\s*[.?]?\s*$", q, I)
    if not m:
        return None
    t = m[1]
    for a, b in ((r"&&|\u2227|\*|\u00b7", " and "), (r"\|\||\u2228|\+", " or "), (r"!(?!=)|\u00ac|~", " not "), (r"\u2295|\^", " xor ")):
        t = re.sub(a, b, t)
    tok = re.findall(r"\(|\)|[A-Za-z]+", t)
    names = sorted({x for x in tok if re.fullmatch(r"[A-Za-z]", x)}, key=str.lower)
    if not 1 <= len(names) <= 4 or any(x.lower() not in ("and", "or", "not", "xor", "nand", "nor", "xnor") and x not in names and x not in "()" for x in tok) or re.sub(r"[\sA-Za-z()]", "", t):
        return None
    pos = 0

    def level(k, v):
        nonlocal pos
        if k == 3:
            if tok[pos].lower() == "not":
                pos += 1
                return not level(3, v)
            pos += 1
            if tok[pos - 1] == "(":
                x = level(0, v)
                if tok[pos] != ")":
                    raise ValueError
                pos += 1
                return x
            return v[tok[pos - 1]]
        x = level(k + 1, v)
        while pos < len(tok) and tok[pos].lower() in (("or", "nor"), ("xor", "xnor"), ("and", "nand"))[k]:
            o = tok[pos].lower()
            pos += 1
            y = level(k + 1, v)
            x = {"or": x or y, "nor": not (x or y), "xor": x != y, "xnor": x == y, "and": x and y, "nand": not (x and y)}[o]
        return x
    rows, res = [], []
    for vals in itertools.product((False, True), repeat=len(names)):
        pos = 0
        r = level(0, dict(zip(names, vals)))
        if pos != len(tok):
            raise ValueError
        res.append(r)
        rows.append("| %s | **%d** |" % (" | ".join(str(int(x)) for x in vals), r))
    head = " ".join(tok).replace("( ", "(").replace(" )", ")")
    return say("| %s | %s |\n|%s\n%s" % (" | ".join(names), head, "---|" * (len(names) + 1), "\n".join(rows)), *(["It's always 1"] if all(res) else ["It's always 0"] if not any(res) else []))


def diff(q):
    if not ask(q, r"\b(?:diff|compare|what(?:'s| is) different|what changed|differences?)\b"):
        return None
    a, b = block(q), block(q, 1)
    if not a or not b:
        m = re.match(r"^(.+?)\n\s*(?:-{3,}|={3,}|vs\.?)\s*\n(.+)$", (a[0] if a else q.partition("\n")[2]), S)
        if not m:
            return None
        a, b = (m[1], ""), (m[2], "")
    if a[0] == b[0]:
        return say("**They're exactly the same**")
    x, y = a[0].split("\n"), b[0].split("\n")
    out = [l for l in list(difflib.unified_diff(x, y, lineterm="", n=2))[2:]]
    plus, minus = sum(l.startswith("+") for l in out), sum(l.startswith("-") for l in out)
    if not plus + minus or [l.rstrip() for l in x] == [l.rstrip() for l in y]:
        return say("**Only the spaces at the ends of lines are different**")
    out = [re.sub(r"^@@ -(\d+).*", r"@@ line \1 @@", l) for l in out]
    return say(code("\n".join(out), "diff"), "%s added, and %s taken out" % (s_(plus, "line"), s_(minus, "line")))


def lines(q):
    m = ask(q, r"\b(sort|alphabeti[sz]e|dedupe|remove (?:the )?duplicates?|reverse|shuffle|number)\b.{0,30}\b(?:lines?|lists?|names|words|items)\b") or ask(q, r"\b(remove (?:the )?duplicates?)\s*:")
    t = m and body(q)
    if not t or re.search(r"[{};]\s*$", t, re.M):
        return None
    many = "\n" in t
    x = [l.strip() if not many else l.rstrip() for l in (t.split("\n") if many else t.split(","))]
    x = [l for l in x if l.strip()]
    if len(x) < 2:
        return None
    w, had = m[1].lower(), len(x)
    if w.startswith(("remove", "dedupe")) or ask(q, r"\b(?:duplicates?|dedupe|unique)\b"):
        x = list(dict.fromkeys(x))
    if w.startswith(("sort", "alph")):
        num = all(re.fullmatch(r"\s*-?\d+(?:\.\d+)?\s*", l) for l in x)
        x.sort(key=(lambda l: float(l)) if num else lambda l: [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", l.strip().lower()) if p])
        if ask(q, r"\b(?:backwards?|reverse|descending|z to a|biggest first)\b"):
            x.reverse()
    elif w == "reverse":
        x.reverse()
    elif w == "shuffle":
        secrets.SystemRandom().shuffle(x)
    elif w == "number":
        x = ["%d. %s" % (k + 1, l) for k, l in enumerate(x)]
    return say(code("\n".join(x) if many or w == "number" else ", ".join(x)), s_(len(x), "line" if many else "thing") + (", %d fewer than before" % (had - len(x)) if had > len(x) else ""))


LOREM = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt mollit anim id est laborum".split()


def lorem(q):
    if not re.search(r"\blorem(?: ipsum)?\b|\bplaceholder text\b", q, I) or len(q) > 90 or re.search(r"\b(?:what|who|why|mean|history)\b", q, I):
        return None
    m = re.search(r"\b(\d{1,3})\s+(words?|sentences?|paragraphs?)\b", q, I)
    n, u = (int(m[1]), m[2][0].lower()) if m else (1, "p")
    n = max(1, min(n, {"w": 500, "s": 40, "p": 8}[u]))
    at, r = 0, secrets.SystemRandom()

    def sentence(k):
        nonlocal at
        w = [LOREM[(at + i) % len(LOREM)] for i in range(k)]
        at += k
        return " ".join(w).capitalize() + "."
    if u == "w":
        return say(sentence(n))
    return say(" ".join(sentence(r.randint(7, 13)) for _ in range(n)) if u == "s" else "\n\n".join(" ".join(sentence(r.randint(7, 13)) for _ in range(5)) for _ in range(n)))


# ---------------------------------------------------------------- checking code
def counts(q):
    b = block(q)
    if not b or not ask(q, r"\b(?:count|how many)\b.{0,20}\b(?:lines?|loc|functions?)\b"):
        return None
    t = b[0].split("\n")
    empty = sum(not l.strip() for l in t)
    note = sum(bool(re.match(r"\s*(?:#(?!include|define|if|else|endif|pragma)|//|/\*|\*(?:\s|/|$)|<!--|--\s)", l)) for l in t)
    fn = len(re.findall(r"^\s*(?:async\s+)?def \w+|\bfunction\b\s*\w*\s*\(|^\s*(?:static\s+|const\s+|unsigned\s+)*(?:void|int|bool|float|double|char|String|long|byte)\s+\w+\s*\([^;{]*\)\s*\{", b[0], re.M))
    return say("**%s**" % s_(len(t), "line"), "%s of code, %s of comments, %s empty" % (len(t) - empty - note, note, empty), "%s" % s_(fn, "function"), "The longest line has %s" % s_(max(map(len, t)), "character"))


FIXES = ((r"expected ':'", "Lines that start with if, else, for, while, def, class, try or with end with a colon"), (r"expected an indented block", "The line after a colon has to be moved in, by 4 spaces"), (r"unexpected indent", "This line is moved in too far. Take the extra spaces off the front"), (r"unindent does not match", "The spaces at the front don't match any line above. Use 4 spaces everywhere, and no tabs"), (r"inconsistent use of tabs", "Some lines use tabs and others use spaces. Pick spaces"),
         (r"was never closed", "Add the bracket that closes it"), (r"unmatched|does not match opening", "There's one closing bracket too many, or it's the wrong kind"), (r"unterminated.*string", "A quote is missing at the end"), (r"Perhaps you forgot a comma", "Two things are next to each other with nothing between them. Add a comma"), (r"Maybe you meant '==' ", "= puts a value in. == compares two values"), (r"cannot assign to", "The left side of = has to be a name. To compare, use =="), (r"Missing parentheses in call to 'print'", "This is old Python 2. Write print(...)"))


def fix_for(t):
    return next((x for rx, x in FIXES if re.search(rx, t)), None)


def python_check(q):
    b = block(q)
    if not b or b[1] not in ("", "python", "py", "python3") or not ask(q, r"\b(?:check|lint|review|valid|look over)\b") or not ask(q, r"\b(?:python|code|script|program|lint)\b"):
        return None
    if not b[1] and not re.search(r"^\s*(?:def|import|from|class|print|for .* in|if .*:|\w+ ?=)", b[0], re.M) or re.search(r"\bvoid\s+\w+\s*\(|^\s*#include|;\s*$", b[0], re.M):
        return None
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(b[0])
    except SyntaxError as e:
        line = (b[0].split("\n") + [""])[max(0, (e.lineno or 1) - 1)]
        return say("**Line %d has a mistake**: %s\n\n%s" % (e.lineno or 1, e.msg, code(line.strip() or " ", "python")), *filter(None, [fix_for(e.msg)]), "Python stops at the first one, so fix it and check again")
    out, names = [], {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
    all_ = next((ast.dump(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in n.targets)), "")
    for n in ast.walk(tree):
        no = getattr(n, "lineno", 0)
        if isinstance(n, (ast.Import, ast.ImportFrom)) and getattr(n, "module", "") != "__future__":
            for a in n.names:
                k = (a.asname or a.name).split(".")[0]
                if k != "*" and k not in names and "'%s'" % k not in all_:
                    out.append((no, "`%s` is imported but never used" % k))
                if a.name == "*":
                    out.append((no, "`import *` brings in names you can't see. List the ones you need"))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for v in n.args.defaults + [x for x in n.args.kw_defaults if x]:
                if isinstance(v, (ast.List, ast.Dict, ast.Set)):
                    out.append((no, "`%s` has a list or dict as a default value. Every call shares the same one. Use None" % n.name))
        elif isinstance(n, ast.ExceptHandler) and n.type is None:
            out.append((no, "`except:` catches everything, even Ctrl+C. Name the error, like `except ValueError:`"))
        elif isinstance(n, ast.Compare):
            for o, v in zip(n.ops, n.comparators):
                if isinstance(o, (ast.Eq, ast.NotEq)) and isinstance(v, ast.Constant) and v.value is None:
                    out.append((no, "Compare with None using `is`, not `==`"))
                if isinstance(o, (ast.Is, ast.IsNot)) and isinstance(v, ast.Constant) and isinstance(v.value, (int, str)) and not isinstance(v.value, bool):
                    out.append((no, "`is` checks if it's the same object. To compare values, use `==`"))
        elif isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and n.test.value and not any(isinstance(x, (ast.Break, ast.Return, ast.Raise, ast.Call, ast.Yield)) for y in n.body for x in ast.walk(y)):
            out.append((no, "This loop never ends"))
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("eval", "exec"):
            out.append((no, "`%s` runs any code it's given. Never use it on something a person typed" % n.func.id))
        elif isinstance(n, ast.Dict):
            k = [x.value for x in n.keys if isinstance(x, ast.Constant)]
            for x in {x for x in k if k.count(x) > 1}:
                out.append((no, "`%r` is in this dict twice, so the first one is lost" % (x,)))
        if isinstance(n, (ast.FunctionDef, ast.For, ast.While, ast.If, ast.With, ast.Module, ast.AsyncFunctionDef)):
            for x, y in zip(n.body, n.body[1:]):
                if isinstance(x, (ast.Return, ast.Raise, ast.Break, ast.Continue)):
                    out.append((y.lineno, "This never runs, because line %d leaves before it" % x.lineno))
        for a in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.For) else []):
            if isinstance(a, ast.Name) and a.id in ("list", "dict", "str", "int", "input", "print", "sum", "max", "min", "id", "type", "len", "set", "file", "open", "range"):
                out.append((a.lineno, "`%s` is already a Python word. After this, `%s()` stops working" % (a.id, a.id)))
    out = sorted(set(out))
    if not out:
        return say("**No mistakes that I can see.** It's valid Python", "I read it and didn't run it, so it can still do the wrong thing. Ask me to *run this* to try it")
    return say("It's valid Python, but **%s to look at**:\n\n%s" % (s_(len(out), "thing"), "\n".join("- **Line %d**: %s" % x for x in out[:20])), "I read it and didn't run it")


PY = {"IndentationError": "The spaces at the front of a line are wrong. Use 4 spaces inside if, for, while and def", "TabError": "Some lines use tabs and others spaces. Use only spaces", "SyntaxError": "Python can't read the line. Often a :, a bracket or a quote is missing, sometimes on the line above", "NameError": "That name doesn't exist yet. Check the spelling and capital letters, and that it's made before this line", "TypeError": "Two things don't go together, like \"5\" + 5, or a function got the wrong number of values", "ValueError": "The kind is right, but not the value, like int(\"abc\")", "IndexError": "The list isn't that long. The first one is 0, so the last one is len(list) - 1",
      "KeyError": "That key isn't in the dict. Use .get(\"key\") or check with `in` first", "AttributeError": "That object doesn't have that name after the dot. Check the spelling, or it may be None", "ModuleNotFoundError": "That library isn't installed here. Try pip install, with the same Python that runs your code", "ImportError": "The library is there, but not that name in it. Your own file may also have the same name as the library", "FileNotFoundError": "No file is there. Check the name, and the folder your program runs in", "PermissionError": "You aren't allowed to use that file, or another program has it open", "ZeroDivisionError": "Something was divided by 0. Check for 0 first", "UnboundLocalError": "The function changes a name that it also reads. Pass it in, or use global", "RecursionError": "A function calls itself forever. It needs a case where it stops", "ConnectionRefusedError": "Nothing is listening at that address and port. Is the other program running?", "UnicodeDecodeError": "The file isn't in the encoding Python tried. Use open(name, encoding=\"utf-8\")",
      "OverflowError": "The number is too big for that function", "StopIteration": "next() was called, but nothing was left", "AssertionError": "An assert line wasn't true", "KeyboardInterrupt": "You pressed Ctrl+C. That isn't a mistake", "MemoryError": "It ran out of memory. Work on smaller pieces", "TimeoutError": "The other side took too long to answer", "NotImplementedError": "That part was left empty on purpose, for you to write"}
PIP = {"cv2": "opencv-python", "PIL": "pillow", "serial": "pyserial", "yaml": "pyyaml", "sklearn": "scikit-learn", "bs4": "beautifulsoup4", "RPi": "RPi.GPIO", "usb": "pyusb", "dotenv": "python-dotenv", "Crypto": "pycryptodome"}


def python_error(q):
    m = list(re.finditer(r"\b(%s)\b(?::\s*([^\n`]{0,200}))?" % "|".join(PY), q))
    if not m or not (re.search(r"Traceback \(most|File \"[^\"]+\", line \d+", q) or re.search(r"\b(?:what|why|mean|explain|get(?:ting)?|got|fix|help)\b", q, I) and len(q) < 400 and "```" not in q) or re.search(r"\b(?:write|raise|catch|make|create)\b", q.split("\n")[0], I):
        return None
    k, said = m[-1][1], (m[-1][2] or "").strip()
    at = re.findall(r"File \"([^\"]+)\", line (\d+)(?:, in ([^\n]+))?\n([^\n]*)", q)
    own = [a for a in at if not re.search(r"site-packages|[\\/]lib[\\/]python|<frozen", a[0], I)] or at
    steps = [PY[k]]
    x = re.search(r"No module named '([\w.]+)'", said)
    if x:
        lib = x[1].split(".")[0]
        steps = ["Install it: `python -m pip install %s`" % PIP.get(lib, lib), "If it's already installed, your code runs with another Python"]
    x = re.search(r"Did you mean: '(\w+)'", said)
    if x:
        steps.insert(0, "Python thinks you meant `%s`" % x[1])
    if "NoneType" in said:
        steps.insert(0, "Something is None. A function that doesn't `return` anything gives None")
    x = fix_for(said)
    steps = ([x] if x else []) + steps
    where = ""
    if own:
        n, l, _, src = own[-1]
        where = "**Look at line %s of %s**%s" % (l, re.split(r"[\\/]", n)[-1], ":\n\n%s\n\n" % code(src.strip(), "python") if src.strip() else ". ")
    return say(where + "**%s**%s" % (k, ": " + said if said else ""), *steps, *(["The last line says what went wrong, and the lines above say how it got there"] if at else []))


ARDUINO = ((r"'(\w+)' was not declared in this scope", "`{0}` doesn't exist here. Check the spelling and capital letters, declare it above, or add its library with #include"), (r"expected ';' before", "A semicolon is missing at the end of the line **above** the one it shows"), (r"expected '\}' at end of input", "A { was never closed. Count your brackets"), (r"expected declaration before '\}' token", "There's one } too many"), (r"expected unqualified-id before", "Code is outside of a function, or there's a } or ; too many above"), (r"([\w./]+\.h): No such file or directory", "The library for `{0}` isn't installed. In the Arduino IDE: Tools, then Manage Libraries, and search for it"),
           (r"(?:avrdude: )?stk500_\w+\(\).*not in sync|not in sync: resp", "The computer can't talk to the board. Check that Tools > Board and Tools > Port are right, unplug anything on pins 0 and 1, and for a Nano try \"Old Bootloader\""), (r"can't open device|Access is denied|port busy|could not open port", "Something else is using the port. Close the Serial Monitor and other programs, then try again"), (r"Failed to connect to ESP32|Wrong boot mode detected|Timed out waiting for packet header", "Hold the BOOT button on the ESP32 while it says Connecting..., then let go"), (r"Sketch too big|text section exceeds", "The program doesn't fit. Take out libraries you don't use, or use a board with more memory"),
           (r"Low memory available", "The board is short on RAM. Put text in F(\"...\"), like Serial.println(F(\"Hello\"))"), (r"invalid conversion from '([^']+)' to '([^']+)'", "It wants a `{1}`, but it got a `{0}`"), (r"redefinition of '([^']+)'", "`{0}` is there twice. Maybe two copies of the sketch are in one folder"), (r"undefined reference to [`'](?:setup|loop)'", "Every sketch needs both void setup() and void loop()"), (r"void value not ignored", "That function gives nothing back, so you can't use its answer"), (r"Guru Meditation Error|Backtrace: 0x", "The ESP32 crashed while running. Often it's a list that's too short, or a pointer to nothing. The ESP Exception Decoder shows the line"), (r"Brownout detector was triggered", "The voltage dropped too low. Use a better USB cable or a stronger power supply, and don't run motors from the board"), (r"'class (\w+)' has no member named '(\w+)'", "`{0}` has nothing called `{1}`. Check the spelling, or update the library"))


def arduino_error(q):
    for rx, tip in ARDUINO:
        m = re.search(rx, q, I)
        if m:
            at = re.search(r"([\w-]+\.(?:ino|cpp|h)):(\d+)(?::\d+)?: (?:fatal )?error", q)
            return say("**%s**%s" % (m[0], ", in line %s of %s" % (at[2], at[1]) if at else ""), tip.format(*m.groups()), *(["Fix the first error first. The others often come from it"] if len(re.findall(r"\berror:", q)) > 1 else []))
    return None


SECRETS = (("a GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{40,}"), ("an OpenAI key", r"\bsk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{30,}"), ("an Anthropic key", r"\bsk-ant-[\w-]{20,}"), ("an AWS key", r"\bAKIA[0-9A-Z]{16}\b"), ("a Google key", r"\bAIza[\w-]{35}"), ("a Slack token", r"\bxox[abprs]-[\w-]{10,}"), ("a Discord webhook", r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]+"), ("a private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), ("a Stripe key", r"\b[sr]k_live_\w{20,}"),
           ("a password", r"(?i)\b(?:password|passwd|pwd|wifi_?pass(?:word)?|pass|psk)\b\s*(?:\[\])?\s*[=:]\s*[\"'][^\"'\s]{4,}[\"']"), ("a secret", r"(?i)\b\w*(?:api_?key|secret|token|auth)\w*\s*(?:\[\])?\s*[=:]\s*[\"'][\w+/=.-]{12,}[\"']"))
FAKE = re.compile(r"(?i)your|example|xxxx|changeme|placeholder|\*\*\*|<.*>|secret_here|todo")


def secret_check(q):
    if not ask(q, r"\b(?:secrets?|passwords?|api keys?|keys?|tokens?|safe to (?:share|post|publish|upload|put))\b") or not ask(q, r"\b(?:check|any|find|look|scan|is|are)\b"):
        return None
    b = block(q)
    if not b:
        return None
    out = []
    for n, l in enumerate(b[0].split("\n"), 1):
        for name, rx in SECRETS:
            m = re.search(rx, l)
            if m and not FAKE.search(m[0]):
                out.append("- **Line %d** has %s" % (n, name))
                break
    if not out:
        return say("**I didn't find any keys or passwords**", "I look for common kinds, so also check names, addresses and phone numbers yourself")
    return say("**Don't share this yet:**\n\n" + "\n".join(out), "Put them in a separate file, like .env or secrets.h, and add that file to .gitignore", "If one is already on GitHub, make a new one. Deleting it isn't enough, because the history keeps it")


# ---------------------------------------------------------------- files and commands
IGNORE = {"python": "__pycache__/\n*.pyc\n.venv/\nvenv/\n.pytest_cache/\ndist/\nbuild/\n*.egg-info/", "node": "node_modules/\ndist/\nbuild/\n.next/\ncoverage/\nnpm-debug.log*", "arduino": "build/\n*.hex\n*.elf\n*.bin\nsecrets.h\narduino_secrets.h", "platformio": ".pio/\n.vscode/.browse.c_cpp.db*\n.vscode/c_cpp_properties.json\n.vscode/launch.json", "kicad": "*-backups/\n*.kicad_prl\n_autosave-*\n*.lck\nfp-info-cache\ngerbers/", "c++": "build/\n*.o\n*.obj\n*.exe\n*.out", "java": "target/\nbuild/\n.gradle/\n*.class", "unity": "Library/\nTemp/\nObj/\nBuild/\nLogs/\nUserSettings/\n*.csproj\n*.sln", "godot": ".godot/\nexport.cfg"}
ALSO = {"react": "node", "javascript": "node", "next.js": "node", "vite": "node", "esp32": "platformio", "cpp": "c++", "flask": "python", "django": "python", "website": "node"}


def gitignore(q):
    if not re.search(r"\.?gitignore\b", q, I) or not re.search(r"\b(?:make|write|create|give|generate|need|for)\b", q, I) or len(q) > 120 or re.search(r"\bwhat (?:is|does)\b", q, I):
        return None
    got = list(dict.fromkeys(ALSO.get(k, k) for k in list(IGNORE) + list(ALSO) if re.search(r"(?<!\w)%s(?!\w)" % re.escape(k), q, I)))
    if not got:
        return None
    return say(code("\n\n".join("# %s\n%s" % (k.capitalize(), IGNORE[k]) for k in got) + "\n\n# Secrets\n.env\n.env.*\n\n# Your computer\n.DS_Store\nThumbs.db"), "Save it as `.gitignore` in the main folder of your project", "A file that's already in git stays there. Take it out with `git rm --cached name`")


GIT = ((r"undo (?:my |the )?last commit", "git reset --soft HEAD~1", "Your changes stay. If you already pushed it, use `git revert HEAD`, which adds a new commit"), (r"(?:undo|discard|throw away|drop) (?:all )?(?:my |the )?(?:local )?changes", "git restore .", "**This can't be undone.** `git stash` puts them away in case you want them back"), (r"unstage", "git restore --staged <file>", "The changes stay in the file"), (r"(?:change|edit|fix|rename) (?:my |the )?(?:last )?commit message", "git commit --amend -m \"New message\"", "Only if you haven't pushed it yet"), (r"(?:make|create|start) (?:a )?(?:new )?branch", "git switch -c my-branch", "It starts from where you are now"), (r"(?:switch|change|go) (?:to )?(?:another |a )?branch(?:es)?", "git switch my-branch", "Commit or stash your changes first"), (r"delete (?:a |my )?(?:local )?branch", "git branch -d my-branch", "-d only works if it's merged. On GitHub: `git push origin --delete my-branch`"),
       (r"(?:merge) (?:a |my )?branch", "git switch main\ngit merge my-branch", "If both changed the same lines, git marks them with <<<<<<<. Pick what stays, then add and commit"), (r"(?:see|show|view) (?:the )?(?:commit )?(?:history|log)", "git log --oneline --graph", "Press q to close it"), (r"(?:see|show|view) (?:what|my|the) (?:i )?changed?s?", "git diff", "Add --staged for what you already added"), (r"(?:save|stash|put away) (?:my )?changes (?:for later|without committing)|\bstash\b", "git stash\ngit stash pop", "The first puts them away, and the second brings them back"), (r"who (?:wrote|changed) (?:this|a) line|\bblame\b", "git blame <file>", "Add -L 10,20 for lines 10 to 20"), (r"(?:remove|delete|take) (?:a )?file (?:from git|out of git)|stop tracking", "git rm --cached <file>", "The file stays on your computer. Add it to .gitignore too"),
       (r"(?:get|pull|download) (?:the )?(?:latest|newest) (?:changes|version)|update my (?:local )?(?:repo|copy)", "git pull --ff-only", "It stops, and changes nothing, if you both have new commits"), (r"(?:push|upload) (?:my )?(?:code|project|changes|commits?)(?: to github)?", "git add .\ngit commit -m \"What I changed\"\ngit push", "Look at `git status` first, so no password goes up"), (r"copy (?:one|a) commit|cherry", "git cherry-pick <commit>", "Find its number with `git log --oneline`"), (r"(?:get back|recover|restore) (?:a )?(?:deleted|lost) (?:commit|branch|work)|\breflog\b", "git reflog\ngit switch -c saved <commit>", "Git keeps lost commits for about 30 days"), (r"clone", "git clone https://github.com/<name>/<repo>.git", "It makes a new folder where you are"))


def git(q):
    if not re.search(r"\bgit\b", q, I) or len(q) > 130 or not re.search(r"\b(?:how|command|what|undo|show)\b", q, I):
        return None
    for rx, c, note in GIT:
        if re.search(rx, q, I):
            return say(code(c, "bash"), note)
    return None


BIG_O = {"binary search": ("O(log n)", "It halves what's left each time. The list has to be sorted"), "linear search": ("O(n)", "It may have to look at every one"), "bubble sort": ("O(n\u00b2)", "Easy to write, but slow. If it's already sorted it can be O(n)"), "insertion sort": ("O(n\u00b2)", "Quick for short or almost sorted lists"), "selection sort": ("O(n\u00b2)", "Always, even if it's already sorted"), "merge sort": ("O(n log n)", "Always. It needs extra memory, O(n)"), "quick ?sort": ("O(n log n)", "On average. The worst case is O(n\u00b2)"), "heap ?sort": ("O(n log n)", "Always, with almost no extra memory"), "(?:hash ?(?:map|table)|dict(?:ionary)?)(?: lookup)?": ("O(1)", "On average. The worst case is O(n)"),
         "(?:list|array) (?:access|index(?:ing)?)": ("O(1)", "It jumps right to the place"), "(?:bfs|dfs|breadth[ -]first search|depth[ -]first search)": ("O(V + E)", "V is the number of points, and E the number of lines between them"), "dijkstra(?:'s)?(?: algorithm)?": ("O((V + E) log V)", "With a heap"), "(?:a )?nested loops?|(?:a )?loop (?:in|inside) (?:a )?loop": ("O(n\u00b2)", "If both go over the whole list")}


def big_o(q):
    if not re.search(r"\bbig[ -]?o\b|\btime complexity\b", q, I) or len(q) > 110:
        return None
    for k, (o, note) in BIG_O.items():
        if re.search(r"\b(?:%s)\b" % k, q, I):
            n = {"O(1)": "1", "O(log n)": "20", "O(n)": "1,000,000", "O(n log n)": "20,000,000", "O(n\u00b2)": "1,000,000,000,000"}.get(o)
            return say("**%s**" % o, note, *(["For a million things, that's about %s step%s" % (n, "" if n == "1" else "s")] if n else []))


def css(q):
    m = re.search(N + r"\s*(px|rem|em|pt)\s+(?:to|in|into|as)\s+(px|rem|em|pt)\b", q, I)
    if not m or m[2].lower() == m[3].lower():
        return None
    b = re.search(r"\b(?:base|root|font[ -]size)\s*(?:of|is|=|:)?\s*(\d{1,2})\s*px", q, I)
    base = int(b[1]) if b else 16
    px = {"px": 1, "rem": base, "em": base, "pt": 4 / 3}
    return say("**%s%s**" % (g(f(m[1]) * px[m[2].lower()] / px[m[3].lower()], 5), m[3].lower()), "1rem is %dpx%s" % (base, "" if b else ", unless your page changes it"))


def minify_css(q):
    if not ask(q, r"\b(?:minify|compress|shrink)\b.{0,15}\bcss\b"):
        return None
    t = body(q)
    if not t or "{" not in t:
        return None
    keep = []

    def hold(m):
        keep.append(m[0])
        return "\x01%d\x02" % (len(keep) - 1)
    x = re.sub(r"/\*.*?\*/", "", t, flags=S)
    x = re.sub(r"\"[^\"]*\"|'[^']*'|url\([^)]*\)", hold, x)
    x = re.sub(r"\s+", " ", x)
    x = re.sub(r"\s*([{};,])\s*", r"\1", x)
    x = re.sub(r"([{;][\w-]+)\s*:\s*", r"\1:", x)
    x = x.replace(";}", "}").strip()
    x = re.sub("\x01(\\d+)\x02", lambda m: keep[int(m[1])], x)
    return say(code(x, "css"), "%s, before it was %s" % (s_(len(x), "character"), "{:,}".format(len(t))))


KEYS = "SELECT|FROM|WHERE|GROUP BY|ORDER BY|HAVING|LIMIT|OFFSET|LEFT JOIN|RIGHT JOIN|INNER JOIN|FULL JOIN|JOIN|UNION ALL|UNION|VALUES|SET|INSERT INTO|UPDATE|DELETE FROM"
SMALL = "AND|OR|ON|AS|IN|NOT|NULL|IS|LIKE|BETWEEN|DESC|ASC|DISTINCT|COUNT|SUM|AVG|MIN|MAX|CASE|WHEN|THEN|ELSE|END|EXISTS|CREATE TABLE|PRIMARY KEY"


def sql(q):
    if not ask(q, r"\b(?:format|tidy|prettify|beautify|indent)\b.{0,15}\bsql\b"):
        return None
    t = body(q)
    if not t or not re.match(r"\s*(?:select|insert|update|delete|with)\b", t, I) or "--" in t or "/*" in t:
        return None
    parts = re.split(r"('(?:[^']|'')*'|\"[^\"]*\"|`[^`]*`)", t)       # (what's in quotes stays as it is)
    deep, out = 0, []
    for k, p in enumerate(parts):
        if k % 2:
            out.append(p)
            continue
        p = re.sub(r"\s+", " ", p)
        p = re.sub(r"\b(%s|%s)\b" % (KEYS.replace(" ", r"\s+"), SMALL.replace(" ", r"\s+")), lambda m: re.sub(r"\s+", " ", m[1].upper()), p, flags=I)
        for x in re.split(r"(\(|\)|\b(?:%s)\b|\bAND\b|\bOR\b|,)" % KEYS, p):
            if x == "(":
                deep += 1
            elif x == ")":
                deep -= 1
            if not deep and re.fullmatch(KEYS, x):
                out.append("\n" + x)
            elif not deep and x in ("AND", "OR") and not re.search(r"BETWEEN\s+\S+\s*$", "".join(out)):
                out.append("\n  " + x)
            else:
                out.append(x)
    x = "\n".join(l.rstrip() for l in "".join(out).strip().split("\n") if l.strip())
    return say(code(x, "sql"))


TOOLS = [json_csv, csv_json, csv_table, json_yaml, json_tidy, base_64, url_code, html_code, hashes, random_id, jwt, unix, cron, http, ports, chmod, subnet, versions, semver, naming, slug, integers, hsl, contrast, floats, bases, explain_regex, truth, diff, lines, lorem, counts, python_check, python_error, arduino_error, secret_check, gitignore, git, big_o, css, minify_css, sql]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 20000:
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, OverflowError, KeyError, IndexError, TypeError, AttributeError, ImportError, OSError, RecursionError, StopIteration):
            r = None
        if r:
            return r
    return None


# ---------------------------------------------------------------- pasting without ``` marks
CODE = re.compile(r"^\s*(?:Traceback \(most|File \"[^\"]+\", line \d+|(?:def|class|import|from|for|while|if|elif|else|try|with|return|print|void|int|const|let|var|function|#include|#define|SELECT|<\w+)\b.*)|[{};]\s*$|\berror:|^\s*\w+\s*=\s*\S|^\s*[\"']?\w+[\"']?\s*:\s*\S+,?$|^\s{2,}\S", re.M)


def paste(raw):
    """Pasted code, tables and errors keep their lines. (Without the ``` marks, the chat makes everything one line of 600 letters.)"""
    t = str(raw).strip("\n")
    rows = t.split("\n")
    if "```" in t or len(rows) < 2 or t.lstrip().startswith("/"):
        return raw
    first = rows[0].strip()
    asks = not CODE.search(rows[0]) and (first.endswith((":", "?")) or len(first.split()) > 2 and not re.search(r"[,;\t|]\S", first))
    head, rest = (first, "\n".join(rows[1:]).strip("\n")) if asks else ("", t)
    import writing
    if not rest or not (answer(t) or writing.answer(t) or len(CODE.findall(rest)) >= 2 or rows_of(rest) and len({len(r) for r in rows_of(rest)}) == 1 and len(rows_of(rest)) > 2):
        return raw
    return (head + "\n" if head else "") + "```\n" + rest[:7900 - len(head)] + "\n```"


def whole(text):
    """An edited message, with its lines if there's code in it."""
    t = str(paste(str(text)))
    return "\n".join(x.rstrip() for x in t.strip().split("\n"))[:8000] if "```" in t else " ".join(t.split())[:4000]


def install():
    import chat
    C = chat.Chat
    send = C.send
    C.send = lambda self, owner, text, *a, **kw: send(self, owner, paste(text), *a, **kw)
