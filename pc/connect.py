"""Connectors: lets Akshaj Chatbot use other apps, through MCP (the open standard that AI apps share).

Kinds of connector:
  - any online MCP server. You sign in on its own page, so this app never sees your password.
  - Google (Gmail, Calendar and Drive), with an app you register yourself.
  - your own: you describe a web service's address and actions, and the chatbot can use it.
In a chat, write @name and what you want. Tools that only read run straight away. Anything that could change something
waits for your OK (that part is in brain/chat.py). Sign-ins are saved only on this computer, locked with Windows' own encryption."""
import base64
import datetime
import ctypes
import hashlib
import json
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import mcpclient

POPULAR = [   # name, address, what it's for. Every address is checked by tests/check_connectors.py
    ("notion", "https://mcp.notion.com/mcp", "Your Notion pages and databases"), ("linear", "https://mcp.linear.app/mcp", "Tasks and projects in Linear"),
    ("atlassian", "https://mcp.atlassian.com/v1/mcp", "Jira and Confluence"),
    ("monday", "https://mcp.monday.com/mcp", "Boards in monday.com"), ("canva", "https://mcp.canva.com/mcp", "Your Canva designs"),
    ("huggingface", "https://huggingface.co/mcp", "AI models, data and papers"), ("deepwiki", "https://mcp.deepwiki.com/mcp", "Questions about any public GitHub project"),
    ("context7", "https://mcp.context7.com/mcp", "Up-to-date guides for code libraries"), ("mslearn", "https://learn.microsoft.com/api/mcp", "Microsoft's guides, including Windows and Azure"),
    ("cloudflare", "https://docs.mcp.cloudflare.com/mcp", "Cloudflare's guides"), ("sentry", "https://mcp.sentry.dev/mcp", "Errors in your apps"),
    ("stripe", "https://mcp.stripe.com", "Payments in Stripe"), ("vercel", "https://mcp.vercel.com", "Your Vercel websites"),
    ("supabase", "https://mcp.supabase.com/mcp", "Your Supabase databases"), ("webflow", "https://mcp.webflow.com/mcp", "Your Webflow sites"),
    ("wix", "https://mcp.wix.com/mcp", "Your Wix sites"), ("intercom", "https://mcp.intercom.com/mcp", "Customer chats in Intercom"),
]
GITHUB = "https://api.githubcopilot.com/mcp/"
REGISTRY = "https://registry.modelcontextprotocol.io/v0/servers"
AGENT = {"User-Agent": "AkshajChatbot/2 (+https://github.com/akshajtripathi24-ui/akshaj-chatbot)"}
CALLBACK = "/connect/callback"


# ---------------------------------------------------------------- going online, carefully
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):      # a redirect could carry your key to another website
        return None


OPEN = urllib.request.build_opener(NoRedirect)


def safe(url):
    """Online addresses have to be https. Plain http is only for your own network."""
    u = urllib.parse.urlparse(str(url).strip())
    if u.username or u.password or not u.hostname:
        raise ValueError("That isn't a web address.")
    if u.scheme != "https" and not mcpclient.local_only(url):
        raise ValueError("An online address has to start with https://.")
    return urllib.parse.urlunparse(u)


def web(url, body=None, headers=None, method=None, form=False, timeout=20):
    data = None if body is None else (urllib.parse.urlencode(body) if form else json.dumps(body)).encode()
    kind = {} if data is None else {"Content-Type": "application/x-www-form-urlencoded" if form else "application/json"}
    req = urllib.request.Request(safe(url), data, {**AGENT, "Accept": "application/json", **kind, **(headers or {})}, method=method)
    with OPEN.open(req, timeout=timeout) as r:
        return r.read(4_000_000).decode("utf-8", "replace")


def web_json(url, *a, **kw):
    return json.loads(web(url, *a, **kw) or "{}")


def why(e):
    if isinstance(e, urllib.error.HTTPError):
        try:
            d = json.loads(e.read(5000))
            more = d.get("error_description") or d.get("message") or (d.get("error") if isinstance(d.get("error"), str) else (d.get("error") or {}).get("message"))
        except Exception:
            more = None
        return "%s (%d)" % (more or {401: "It needs you to sign in again", 403: "It said no", 404: "Nothing is at that address"}.get(e.code, "It said no"), e.code)
    return str(getattr(e, "reason", e))[:200]


# ---------------------------------------------------------------- saving sign-ins
def _dpapi(data, lock):
    class Blob(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("p", ctypes.POINTER(ctypes.c_char))]
    buf = ctypes.create_string_buffer(data, len(data))
    a, b = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), Blob()
    f = ctypes.windll.crypt32.CryptProtectData if lock else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(a), None, None, None, None, 1, ctypes.byref(b)):
        raise OSError("Windows couldn't %s the saved sign-ins." % ("lock" if lock else "open"))
    out = ctypes.string_at(b.p, b.n)
    ctypes.windll.kernel32.LocalFree(b.p)
    return out


def write_locked(path, items):
    data = json.dumps(items).encode()
    if os.name == "nt":
        data = b"locked:" + base64.b64encode(_dpapi(data, True))
    fd = os.open(path + ".tmp", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)


def read_locked(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
        return json.loads(_dpapi(base64.b64decode(data[7:]), False) if data.startswith(b"locked:") else data)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        print("The saved connectors couldn't be opened:", e, flush=True)
        return {}


# ---------------------------------------------------------------- signing in (OAuth 2.1 with PKCE)
WAITING, WAITING_LOCK = {}, threading.Lock()


def find_sign_in(url, error):
    """Where an MCP server wants you to sign in: its own answer says so."""
    m = re.search(r'resource_metadata="?([^",\s]+)', error.headers.get("WWW-Authenticate", "") if error else "")
    u = urllib.parse.urlparse(url)
    root = "%s://%s" % (u.scheme, u.netloc)
    places = ([m.group(1)] if m else []) + [root + "/.well-known/oauth-protected-resource" + u.path.rstrip("/"), root + "/.well-known/oauth-protected-resource"]
    issuer, scopes = root, None
    for p in places:
        try:
            d = web_json(p)
            issuer, scopes = d["authorization_servers"][0], d.get("scopes_supported")
            break
        except Exception:
            continue
    i = urllib.parse.urlparse(issuer)
    base, path = "%s://%s" % (i.scheme, i.netloc), i.path.rstrip("/")
    for p in (base + "/.well-known/oauth-authorization-server" + path, base + path + "/.well-known/openid-configuration", base + "/.well-known/openid-configuration" + path):
        try:
            d = web_json(p)
            if d.get("authorization_endpoint") and d.get("token_endpoint"):
                return d, scopes
        except Exception:
            continue
    raise ValueError("This connector doesn't say how to sign in. If it gives you a key, paste the key instead.")


def begin(name, url, meta, client, scopes, callback, extra=None, kind="mcp", more=None):
    """Returns the page to open. The answer comes back to finish()."""
    verifier, state = secrets.token_urlsafe(48), secrets.token_urlsafe(24)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    q = {"response_type": "code", "client_id": client["client_id"], "redirect_uri": callback, "state": state, "code_challenge": challenge, "code_challenge_method": "S256", **(extra or {})}
    if scopes:
        q["scope"] = " ".join(scopes)
    if kind == "mcp":
        q["resource"] = url
    with WAITING_LOCK:
        for k in [k for k, v in WAITING.items() if v["at"] < time.time() - 900]:
            del WAITING[k]
        WAITING[state] = {"name": name, "url": url, "kind": kind, "verifier": verifier, "client": client, "token_url": safe(meta["token_endpoint"]), "callback": callback, "at": time.time(), **(more or {})}
    page = safe(meta["authorization_endpoint"])
    return page + ("&" if "?" in page else "?") + urllib.parse.urlencode(q)


def register(meta, callback):
    if not meta.get("registration_endpoint"):
        raise ValueError("This connector only works with apps it has approved. If it gives you a key, paste the key instead.")
    try:
        return web_json(meta["registration_endpoint"], {"client_name": "Akshaj Chatbot", "redirect_uris": [callback], "grant_types": ["authorization_code", "refresh_token"],
                                                        "response_types": ["code"], "token_endpoint_auth_method": "none"})
    except urllib.error.HTTPError as e:
        raise ValueError("This connector didn't accept Akshaj Chatbot: %s. If it gives you a key, paste the key instead." % why(e))


def tokens(token_url, client, body):
    body = {**body, "client_id": client["client_id"]}
    if client.get("client_secret"):
        body["client_secret"] = client["client_secret"]
    d = web_json(token_url, body, form=True)
    if not d.get("access_token"):
        raise ValueError("The sign-in didn't finish. Try again.")
    return {"access": d["access_token"], "refresh": d.get("refresh_token"), "until": time.time() + int(d.get("expires_in") or 3600) - 60}


class SignedIn:
    """A saved sign-in that renews itself."""
    def __init__(self, item, save):
        self.item, self.save, self.lock = item, save, threading.Lock()

    def key(self, renew=False):
        with self.lock:
            t = self.item["auth"]
            if not renew and t["until"] > time.time():
                return t["access"]
            if not t.get("refresh"):
                if renew:
                    raise ValueError("Your sign-in ran out. Connect it again on the Connectors page.")
                return t["access"]
            try:
                new = tokens(t["token_url"], t["client"], {"grant_type": "refresh_token", "refresh_token": t["refresh"]})
            except (urllib.error.HTTPError, ValueError):
                raise ValueError("Your sign-in ran out. Connect it again on the Connectors page.")
            t.update(new, refresh=new["refresh"] or t["refresh"])
            self.save()
            return t["access"]


def whole_answers(self, name, arguments):
    """The Pi's client cuts a file to its first 500 characters. This gives the file's text, up to about 3 pages."""
    r = self.rpc("tools/call", {"name": name, "arguments": arguments or {}})
    parts = []
    for c in r.get("content", []):
        res = c.get("resource") or {}
        if c.get("type") == "text":
            parts.append(c["text"])
        elif c.get("type") == "resource":
            parts.append(res["text"] if "text" in res else "[a file that isn't text]")
        elif c.get("type") in ("image", "audio"):
            parts.append("[%s]" % c["type"])
    if not parts and r.get("structuredContent") is not None:
        parts.append(json.dumps(r["structuredContent"]))
    text = "\n".join(parts)
    return {"text": text[:12000] + ("\n[cut here: %d more characters]" % (len(text) - 12000) if len(text) > 12000 else ""), "error": bool(r.get("isError"))}


mcpclient.Client.call = whole_answers


class OnlineClient(mcpclient.Client):
    """An MCP server that you signed in to."""
    def __init__(self, url, signed_in, timeout=30):
        super().__init__(url, None, timeout)
        self.signed_in = signed_in

    def _post(self, msg):
        self.key = self.signed_in.key()
        try:
            return super()._post(msg)
        except urllib.error.HTTPError as e:
            if e.code != 401:
                raise
            self.key = self.signed_in.key(renew=True)
            return super()._post(msg)


# ---------------------------------------------------------------- connectors that run right here
class HereClient:
    """Looks like an MCP client, but the tools are made in this file."""
    def start(self):
        return {}

    def tools(self):
        return [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in p.items()}},
                 "annotations": {"readOnlyHint": r}} for n, d, p, r in self.list]

    def call(self, name, args):
        try:
            return {"text": str(self.run(name, args or {}))[:4000], "error": False}
        except urllib.error.HTTPError as e:
            return {"text": why(e), "error": True}
        except (ValueError, KeyError, TypeError) as e:
            return {"text": str(e)[:300] or "That didn't work.", "error": True}


GOOGLE_META = {"authorization_endpoint": "https://accounts.google.com/o/oauth2/v2/auth", "token_endpoint": "https://oauth2.googleapis.com/token"}
GOOGLE_SCOPES = ["https://www.googleapis.com/auth/" + s for s in ("gmail.readonly", "gmail.compose", "calendar.events", "drive.readonly")]


class Google(HereClient):
    list = [("gmail_search", "Find emails in Gmail", {"query": "words to look for, like in Gmail's search box"}, True), ("gmail_read", "Read one email", {"id": "the email's id from gmail_search"}, True),
            ("calendar_upcoming", "What's coming up in Google Calendar", {"days": "how many days ahead, like 7"}, True), ("drive_search", "Find files in Google Drive by name or words inside", {"words": "words to look for"}, True),
            ("drive_read", "Read a Google Doc, Sheet or text file", {"id": "the file's id from drive_search"}, True),
            ("gmail_draft", "Write an email draft (it's never sent)", {"to": "email address", "subject": "subject", "body": "the email"}, False),
            ("calendar_add", "Add an event to Google Calendar", {"title": "title", "start": "like 2027-01-05T16:00:00", "end": "like 2027-01-05T17:00:00", "timezone": "like America/New_York"}, False),
            ("calendar_change", "Change an event in Google Calendar: its title, time or place", {"id": "the event's id from calendar_upcoming", "title": "new title, if it changes", "start": "new start, if it changes", "end": "new end, if it changes", "location": "new place, if it changes"}, False),
            ("calendar_remove", "Delete an event from Google Calendar", {"id": "the event's id from calendar_upcoming", "title": "its title"}, False)]
    API = "https://www.googleapis.com/"

    def __init__(self, signed_in):
        self.signed_in = signed_in

    def api(self, url, body=None, raw=False, method=None):
        text = web(url, body, {"Authorization": "Bearer " + self.signed_in.key()}, *([method] if method else []))
        return text if raw else json.loads(text or "{}")

    def run(self, name, a):
        q, mail = urllib.parse.quote, "https://gmail.googleapis.com/gmail/v1/users/me/"
        head = lambda m: {h["name"]: h["value"] for h in m.get("payload", {}).get("headers", [])}
        if name == "gmail_search":
            found = self.api(mail + "messages?maxResults=8&q=" + q(a.get("query", ""))).get("messages", [])
            rows = [self.api(mail + "messages/%s?format=metadata&metadataHeaders=From&metadataHeaders=Subject&metadataHeaders=Date" % m["id"]) for m in found]
            return "\n".join("- %s | %s | %s | id %s\n  %s" % (head(m).get("Date", ""), head(m).get("From", ""), head(m).get("Subject", ""), m["id"], m.get("snippet", "")) for m in rows) or "No emails match."
        if name == "gmail_read":
            m = self.api(mail + "messages/%s?format=full" % q(a.get("id", ""), safe=""))

            def body(p):
                if p.get("mimeType") == "text/plain" and p.get("body", {}).get("data"):
                    return base64.urlsafe_b64decode(p["body"]["data"] + "==").decode("utf-8", "replace")
                return next((t for t in map(body, p.get("parts", [])) if t), "")
            return "From: %s\nSubject: %s\nDate: %s\n\n%s" % (head(m).get("From"), head(m).get("Subject"), head(m).get("Date"), body(m.get("payload", {})) or m.get("snippet", ""))
        if name == "calendar_upcoming":
            days = min(60, max(1, int(re.sub(r"\D", "", str(a.get("days", 7))) or 7)))
            t = lambda s: q(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(s)))
            d = self.api(self.API + "calendar/v3/calendars/primary/events?singleEvents=true&orderBy=startTime&maxResults=30&timeMin=%s&timeMax=%s" % (t(time.time()), t(time.time() + days * 86400)))
            return "\n".join("- %s: %s%s | id %s" % (e["start"].get("dateTime", e["start"].get("date")), e.get("summary", "(no title)"), " at " + e["location"] if e.get("location") else "", e.get("id", "")) for e in d.get("items", [])) or "Nothing is planned."
        if name == "drive_search":
            w = a.get("words", "").replace("\\", "").replace("'", "\\'")
            d = self.api(self.API + "drive/v3/files?pageSize=10&fields=files(id,name,mimeType,modifiedTime)&q=" + q("trashed=false and (name contains '%s' or fullText contains '%s')" % (w, w)))
            return "\n".join("- %s (%s, changed %s) id %s" % (f["name"], f["mimeType"].split(".")[-1], f["modifiedTime"][:10], f["id"]) for f in d.get("files", [])) or "No files match."
        if name == "drive_read":
            i = q(a.get("id", ""), safe="")
            f = self.api(self.API + "drive/v3/files/%s?fields=name,mimeType" % i)
            kind = {"application/vnd.google-apps.spreadsheet": "text/csv"}.get(f["mimeType"], "text/plain")
            if f["mimeType"].startswith("application/vnd.google-apps"):
                return f["name"] + "\n\n" + self.api(self.API + "drive/v3/files/%s/export?mimeType=%s" % (i, q(kind)), raw=True)
            return f["name"] + "\n\n" + (self.api(self.API + "drive/v3/files/%s?alt=media" % i, raw=True) if f["mimeType"].startswith("text/") else "This kind of file can't be read as text here. Download it and attach it to the chat.")
        if name == "gmail_draft":
            from email.message import EmailMessage
            m = EmailMessage()
            m["To"], m["Subject"] = a.get("to", ""), a.get("subject", "")
            m.set_content(a.get("body", ""))
            self.api(mail + "drafts", {"message": {"raw": base64.urlsafe_b64encode(bytes(m)).decode()}})
            return "The draft is saved in Gmail. It hasn't been sent."
        if name.startswith("calendar_"):
            events, zone = self.API + "calendar/v3/calendars/primary/events", {"timeZone": a["timezone"]} if a.get("timezone") else {}

            def when(text):                                      # with no time zone, it's this computer's
                t = datetime.datetime.fromisoformat(str(text).strip().replace("Z", "+00:00"))
                return t if zone or t.tzinfo else t.astimezone()
            try:
                start = when(a["start"]) if a.get("start") else None
                end = when(a["end"]) if a.get("end") else start and start + datetime.timedelta(hours=1)
            except ValueError:
                raise ValueError("That time doesn't look right. Say it like January 5 at 4 PM.")
            put = lambda t: {"dateTime": t.isoformat(), **zone}
            if name == "calendar_add":
                if not start:
                    raise ValueError("When is it? Say the day and the time.")
                e = self.api(events, {"summary": a.get("title", ""), "start": put(start), "end": put(end)})
                return "Added: %s, %s" % (e.get("summary"), e.get("start", {}).get("dateTime"))
            if not a.get("id"):
                raise ValueError("I don't know which event that is. Ask what's on your calendar first.")
            one = events + "/" + q(a["id"], safe="")
            if name == "calendar_remove":
                self.api(one, method="DELETE")
                return "Deleted from your calendar."
            if start and not a.get("end"):                       # it keeps its length
                old = self.api(one)
                if "dateTime" in old.get("start", {}) and "dateTime" in old.get("end", {}):
                    end = start + (when(old["end"]["dateTime"]) - when(old["start"]["dateTime"]))
            new = {**({"summary": a["title"]} if a.get("title") else {}), **({"location": a["location"]} if a.get("location") else {}), **({"start": put(start)} if start else {}), **({"end": put(end)} if end else {})}
            e = self.api(one, new, method="PATCH")
            return "Changed: %s, %s" % (e.get("summary"), e.get("start", {}).get("dateTime"))
        raise ValueError("Google doesn't have that tool.")


def check_own(spec):
    """Your own connector, checked: {base, header, key, actions: [{name, about, method, path}]}."""
    base = safe(spec.get("base", "")).rstrip("/")
    header = str(spec.get("header") or "").strip()
    if header and (not re.fullmatch(r"[A-Za-z0-9-]{1,40}", header) or header.lower() in ("host", "content-length", "cookie")):
        raise ValueError("That header name won't work. Most services use Authorization or X-Api-Key.")
    key = str(spec.get("key") or "").strip()
    if "\n" in key or "\r" in key:
        raise ValueError("The key has to be on one line.")
    actions = []
    for a in spec.get("actions") or []:
        name, method, path = re.sub(r"[^a-z0-9_]+", "_", str(a.get("name", "")).strip().lower()).strip("_")[:40], str(a.get("method", "GET")).upper(), str(a.get("path", "")).strip()
        if not name:
            raise ValueError("Every action needs a name.")
        if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
            raise ValueError("An action is GET, POST, PUT, PATCH or DELETE.")
        if not path.startswith("/") or path.startswith("//") or ".." in path:
            raise ValueError("An action's path starts with one /, like /weather?city={city}")
        actions.append({"name": name, "about": str(a.get("about", "")).strip()[:300] or name.replace("_", " "), "method": method, "path": path, "inputs": [i for i in dict.fromkeys(re.findall(r"\{(\w{1,30})\}", path + " " + str(a.get("extra", ""))))]})
    if not 1 <= len(actions) <= 20:
        raise ValueError("A connector needs 1 to 20 actions.")
    return {"base": base, "header": header, "key": key, "actions": actions}


class Own(HereClient):
    def __init__(self, spec):
        self.spec = spec
        self.list = [(a["name"], a["about"], {i: i for i in a["inputs"]}, a["method"] == "GET") for a in spec["actions"]]

    def run(self, name, args):
        a = next(x for x in self.spec["actions"] if x["name"] == name)
        path = re.sub(r"\{(\w+)\}", lambda m: urllib.parse.quote(str(args.get(m.group(1), "")), safe=""), a["path"])
        rest = {k: v for k, v in args.items() if k in a["inputs"] and "{%s}" % k not in a["path"]}
        headers = {self.spec["header"]: self.spec["key"]} if self.spec["header"] and self.spec["key"] else {}
        return web(self.spec["base"] + path, rest if a["method"] != "GET" else None, headers, a["method"]) or "Done."


# ---------------------------------------------------------------- the list of connectors
class Connectors(mcpclient.Servers):
    def __init__(self, path):
        self.path, self.lock, self.cache = path, threading.RLock(), {}
        self.items = read_locked(path)

    def _save(self):
        with self.lock:
            write_locked(self.path, self.items)

    def name(self, name):
        name = re.sub(r"[^a-z0-9_-]+", "-", str(name).strip().lower()).strip("-")[:21]
        if not mcpclient.NAME.match(name):
            raise ValueError("A name is 2 to 21 letters or numbers, and starts with a letter.")
        return name

    def client(self, v):
        kind = v.get("kind", "mcp")
        if kind == "own":
            return Own(v["spec"])
        if kind == "google":
            return Google(SignedIn(v, self._save))
        return OnlineClient(v["url"], SignedIn(v, self._save)) if v.get("auth") else mcpclient.Client(v["url"], v.get("key"))

    def keep(self, name, item):
        """Tries it before saving it."""
        c = self.client(item)
        c.start()
        tools = c.tools()
        if not tools:
            raise ValueError("It works, but it has no tools to use.")
        with self.lock:
            self.items[name] = {**item, "tools": len(tools)}
            c = self.client(self.items[name])
            c.start()
            self.cache[name] = (c, tools)
            self._save()
        return tools

    def add(self, name, url, key=None):
        name, url = self.name(name), safe(url)
        try:
            return self.keep(name, {"url": url, "key": key or None})
        except urllib.error.HTTPError as e:
            raise ValueError("Couldn't connect: %s" % why(e))

    def connect(self, name, url, key, callback):
        """Connects, or returns {"open": page} when you have to sign in first."""
        name, url = self.name(name), safe(url)
        try:
            return {"added": len(self.keep(name, {"url": url, "key": key or None}))}
        except urllib.error.HTTPError as e:
            if e.code != 401 or key:
                raise ValueError("Couldn't connect: %s" % why(e))
            meta, scopes = find_sign_in(url, e)
        if "S256" not in meta.get("code_challenge_methods_supported", ["S256"]):
            raise ValueError("This connector's sign-in isn't safe enough to use.")
        return {"open": begin(name, url, meta, register(meta, callback), scopes, callback)}

    def google(self, client_id, secret, callback, label="", again=""):
        """label: a name like "school", when you have more than one account. again: sign in to that one again."""
        with self.lock:
            saved = self.items.get(again) if again else next((v for v in self.items.values() if v.get("kind") == "google"), None)
        if again and (not saved or saved.get("kind") != "google"):
            raise ValueError("That Google account isn't connected any more.")
        client = {"client_id": client_id.strip(), "client_secret": secret.strip()}
        if not client["client_id"] and not client["client_secret"] and saved:
            client = saved["auth"]["client"]
        if not re.fullmatch(r"[\w-]+\.apps\.googleusercontent\.com", client["client_id"]):
            raise ValueError("That isn't a Google client ID. It ends with .apps.googleusercontent.com, and you copy it from Clients in Google Cloud.")
        label = re.sub(r"^google[-_ ]*", "", re.sub(r"[^a-z0-9_-]+", "-", label.strip().lower()).strip("-"))
        name = again or self.name("google-" + label if label else "google")
        return {"open": begin(name, "", GOOGLE_META, client, GOOGLE_SCOPES, callback, {"access_type": "offline", "prompt": "select_account consent"}, "google", {"label": label, "again": again})}

    def google_name(self, w, item):
        """What to call a Google account that just signed in. It never takes another account's place."""
        def email(v):
            try:
                return Google(SignedIn(v, self._save)).api("https://gmail.googleapis.com/gmail/v1/users/me/profile")["emailAddress"]
            except (OSError, ValueError, KeyError):
                return None
        item["email"] = email(item)
        with self.lock:
            others = {k: v for k, v in self.items.items() if v.get("kind") == "google"}
        for v in others.values():                                # (accounts connected before this was saved)
            v["email"] = v.get("email") or email(v)
        if w.get("again"):
            if others.get(w["again"], {}).get("email") not in (None, item["email"]):
                raise ValueError("That's a different Google account. To use both, add it as another account.")
            return w["again"]
        same = next((k for k, v in others.items() if item["email"] and v["email"] == item["email"]), None)
        if same and (not w.get("label") or w["name"] in self.items):
            return same
        if same:                                                 # the same account, with a new name
            self.remove(same)
        name, n = w["name"], 2
        while name in self.items:
            name, n = "%s-%d" % (w["name"][:18], n), n + 1
        return name

    def finish(self, q):
        with WAITING_LOCK:
            w = WAITING.pop(q.get("state", ""), None)
        if not w or w["at"] < time.time() - 900:
            raise ValueError("That sign-in is too old, or didn't start here. Try connecting again.")
        if q.get("error") or not q.get("code"):
            raise ValueError("The sign-in was cancelled.")
        body = {"grant_type": "authorization_code", "code": q["code"], "redirect_uri": w["callback"], "code_verifier": w["verifier"]}
        if w["kind"] == "mcp":
            body["resource"] = w["url"]
        t = tokens(w["token_url"], w["client"], body)
        item = {"url": w["url"], "kind": w["kind"], "auth": {**t, "token_url": w["token_url"], "client": w["client"]}}
        name = self.google_name(w, item) if w["kind"] == "google" else w["name"]
        self.keep(name, item)
        return name

    def own(self, name, spec):
        return {"added": len(self.keep(self.name(name), {"kind": "own", "url": safe(spec.get("base", "")), "spec": check_own(spec)}))}

    def list(self):
        with self.lock:
            return [{"name": k, "url": v.get("url") or "", "tools": v.get("tools", 0), "has_key": bool(v.get("key") or v.get("auth")), "kind": v.get("kind", "mcp")} for k, v in self.items.items()]

    def get(self, name):
        with self.lock:
            v = self.items.get(name)
            if not v or name in self.cache:
                return self.cache.get(name)
        c = self.client(v)
        c.start()
        got = (c, c.tools())
        with self.lock:
            self.cache[name] = got
        return got


def look_up(words):
    """Searches the official MCP registry, the open list that anyone can add a connector to."""
    d = web_json(REGISTRY + "?" + urllib.parse.urlencode({"search": words.strip()[:60], "limit": 50, "version": "latest"}))
    out, seen = [], set()
    for x in d.get("servers", []):
        s = x.get("server", x)
        url = next((r.get("url") for r in s.get("remotes") or [] if r.get("type") == "streamable-http" and str(r.get("url", "")).startswith("https://") and "{" not in r["url"]), None)
        if url and url not in seen:
            seen.add(url)
            out.append({"name": (s.get("title") or s.get("name", "")).split("/")[-1][:40], "from": s.get("name", "")[:80], "url": url, "about": str(s.get("description", ""))[:200]})
    return out[:30]


def rank(question, tools):
    """The tools that fit the question best come first, because a small model only sees 20 of them."""
    words = {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", question.lower())}
    score = lambda t: len(words & {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", (t["name"].replace("_", " ") + " " + (t.get("description") or "")[:300]).lower())})
    return sorted(tools, key=lambda t: -score(t))


def install(server, send, here):
    mcpclient.Servers = Connectors
    H = server.Handler
    get, post = H.do_GET, H.do_POST

    def owner(self):
        who = self._who()
        return who and not who.get("guest") and self._pi_owner(who)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/connect":
            with open(os.path.join(here, "skin", "connect.html"), "rb") as f:
                return send(self, 200, f.read(), "text/html; charset=utf-8")
        if u.path == CALLBACK:
            try:
                note = "connected=" + self.lab.mcp.finish(dict(urllib.parse.parse_qsl(u.query)))
            except Exception as e:
                note = "problem=" + urllib.parse.quote(why(e))
            self.send_response(303)
            self.send_header("Location", "/connect?" + note)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        return get(self)

    def do_POST(self):
        if self.path != "/connect/api":
            return post(self)
        host = self.headers.get("Host", "")
        if self.headers.get("Origin", "http://" + host) != "http://" + host or "json" not in self.headers.get("Content-Type", ""):
            return send(self, 403, {"error": "That request came from another website."})
        b = json.loads(self.rfile.read(min(200_000, int(self.headers.get("Content-Length") or 0))) or b"{}")
        if not owner(self):
            return send(self, 403, {"error": "Sign in with the first account made on this computer to use connectors."})
        lab, act, back = self.lab, b.get("action"), "http://localhost:%d%s" % (server.PORT, CALLBACK)
        try:
            if act == "connect":
                out = lab.mcp.connect(b.get("name", ""), b.get("url", ""), str(b.get("key") or "").strip(), back)
            elif act == "github":
                out = lab.mcp.connect("github", GITHUB, str(b.get("key") or "").strip() or "missing", back)
            elif act == "google":
                out = lab.mcp.google(str(b.get("id") or ""), str(b.get("secret") or ""), back, str(b.get("label") or ""), str(b.get("again") or ""))
            elif act == "own":
                out = lab.mcp.own(b.get("name", ""), b)
            elif act == "remove":
                lab.mcp.remove(str(b.get("name", "")))
                out = {}
            elif act == "find":
                out = {"found": look_up(str(b.get("words", "")))}
            else:
                out = {}
            return send(self, 200, {**out, "servers": [{**s, "email": (lab.mcp.items.get(s["name"]) or {}).get("email")} for s in lab.mcp.list()], "popular": [{"name": n, "url": u, "about": a} for n, u, a in POPULAR], "callback": back})
        except Exception as e:
            return send(self, 400, {"error": why(e)})
    H.do_GET, H.do_POST = do_GET, do_POST
