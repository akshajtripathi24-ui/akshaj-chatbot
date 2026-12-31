"""Extra features 391 to 440: websites and networks. The Network page is tested against little servers made here, so it needs no internet."""
import http.server, json, os, re, socket, struct, sys, threading, time, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import mathengine, network as X, tools, weblab as W
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
ASK = [
    (391, "Meta tags", r"<title>Akshaj Tech</title>.*content=\"A robot blog\"", "Make meta tags for my site: Akshaj Tech, a robot blog", "generate meta tags for: Akshaj Tech, a robot blog"), (392, "robots.txt", r"Disallow: /private\n\nSitemap: https://a\.com/sitemap", "Make a robots.txt for https://a.com that blocks /private", "write a robots.txt that blocks /private for https://a.com"), (393, "Sitemaps", r"<loc>https://a\.com</loc>.*<loc>https://a\.com/b</loc>", "Make a sitemap for https://a.com, https://a.com/b", "create a sitemap: https://a.com https://a.com/b"), (394, "Redirects", r"url=/new\.html", "Make a redirect from old.html to new.html", "redirect from /old.html to /new.html"), (394, "", r"return 301 /new", "nginx redirect from /old to /new"), (395, "Centering in CSS", r"place-items: center", "How do I center a div?", "center a div in css"), (396, "HTML codes for signs", r"&copy;", "HTML code for copyright symbol", "html entity for the copyright sign"),
    (397, "Text that grows with the screen", r"clamp\(1rem, 0\.6087rem \+ 1\.739vw, 2rem\)", "clamp font size from 16px to 32px", "responsive font size 16px to 32px"), (398, "CSS specificity", r"\*\*1, 2, 1\*\*", "Specificity of #nav .item a:hover", "css specificity of #nav .item a:hover"), (398, "", r"\*\*1, 0, 1\*\*", "specificity of a:not(#x):where(.y)"), (399, "Gradients", r"linear-gradient\(135deg, #22d3ee, #0b1017\)", "Gradient from #22d3ee to #0b1017 in CSS", "css gradient #22d3ee #0b1017"), (400, "Shades of a color", r"--color-500: #22d3ee", "Shades of #22d3ee", "make a palette from #22d3ee"), (401, "Colors that go together", r"#ee3d22", "Complementary color of #22d3ee", "what goes with #22d3ee"), (402, "Color names", r"\*\*tomato\*\*", "What color is #ff6347 called?", "name of the color #ff6347"), (403, "How sharp a screen is", r"\*\*109 pixels", "PPI of a 27 inch 2560x1440 screen", "how sharp is a 27\" 2560 x 1440 monitor"),
    (404, "Links without tracking", r"\nhttps://a\.com/\?id=3\n", "Clean this link: https://a.com/?utm_source=x&id=3", "remove the tracking from https://a.com/?utm_source=x&id=3&fbclid=abc"), (405, "Campaign links", r"utm_source=youtube&utm_medium=video", "Make a UTM link for https://a.com source youtube", "utm link https://a.com, source: youtube"), (406, "Which browser is this?", r"Chrome 120\*\* on Windows", "What browser is this: " + UA, "decode this user agent: " + UA), (407, "File types for servers", r"image/webp", "MIME type of .webp", "what is the content type for webp"), (408, "Cache-Control", r"browsers keep it for 60 minutes", "What does Cache-Control: max-age=3600 mean?", "explain cache-control max-age=3600"), (409, "Browser errors", r"no program is listening", "What does ERR_CONNECTION_REFUSED mean?", "I get ERR_CONNECTION_REFUSED"), (409, "", r"other\*\* server", "how do I fix a CORS error"),
    (410, "Is this link a scam?", r"Don't open it.*only looks like \*paypal", "Is this link safe: http://paypa1.com.login.ru/verify", "is this a scam link http://paypa1.com.login.ru/verify"), (410, "", r"go to \*\*evil\.com", "is this link safe: https://www.google.com@evil.com/x"), (410, "", r"github\.com is the real one", "is this link safe: https://github.com/a"), (410, "", r"^\*\*Anyone can make a page", "is this link safe: https://akshajtripathi24-ui.github.io/"), (410, "", r"Don't open it", "is this link safe: https://paypal-login.web.app"), (411, "How strong is a password?", r"^\*\*(?:Weak|Terrible)", "How strong is the password Tr0ub4dor&3?", "rate this password: P@ssw0rd123"), (411, "", r"^\*\*Strong", "how strong is the password xK9$mQ2!vLp7Zw"), (411, "", r"^\*\*Terrible", "how strong is the password correct horse battery staple"),
    (412, "Splitting a network", r"192\.168\.1\.64/26 \| 62 \| 192\.168\.1\.65 \| 192\.168\.1\.126", "Split 192.168.1.0/24 into 4 subnets", "divide 192.168.1.0/24 into /26s"), (413, "Is it in this network?", r"^\*\*Yes", "Is 192.168.1.50 in 192.168.1.0/26?"), (413, "", r"^\*\*No", "is 192.168.1.70 inside 192.168.1.0/26"), (414, "How many addresses", r"64 addresses\*\*, for 62", "How many IPs in a /26?", "how many hosts in a /26 network"), (415, "Private or public", r"\*\*private\*\*", "Is 10.0.0.5 a private IP?", "is 10.0.0.5 public or private"), (416, "IPv6 addresses", r"0000:0001`.*`::1`", "Expand the IPv6 ::1", "shorten the ipv6 address 0000:0000:0000:0000:0000:0000:0000:0001"), (417, "MAC addresses", r"Raspberry Pi", "What device has the MAC b8:27:eb:12:34:56?", "whose mac is B8-27-EB-12-34-56"), (418, "Wi-Fi channels", r"2437 MHz", "What frequency is WiFi channel 6?", "wifi channel 6 in MHz"), (418, "", r"5180 MHz", "wifi channel 36 frequency"), (418, "", r"5 GHz is faster", "Which WiFi is faster, 2.4 or 5 GHz?"),
    (419, "Is my signal good?", r"Okay", "Is -70 dBm a good WiFi signal?", "wifi signal -70 dBm"), (420, "How far radio gets", r"80\.?\d* dB", "Path loss at 2.4 GHz over 100 m", "free space path loss 2400 MHz 0.1 km"), (421, "How much internet you need", r"About \*\*3\*\*", "How many 4K streams on 100 Mbps?", "how many 4k videos can 100 Mbps handle, how many at once"), (421, "", r"^\*\*Yes", "is 25 Mbps enough for gaming"), (422, "How much data it uses", r"6 GB", "How much data does 2 hours of HD video use?", "how many GB is 2 hours of HD video data"), (423, "Uptime", r"8\.77 hours a year", "What is 99.9% uptime in downtime?", "how much downtime is 99.9% availability"), (424, "DNS records", r"another name for", "What is a CNAME record?", "what does a CNAME record do"), (424, "", r"185\.199\.108\.153", "DNS records for GitHub Pages", "github pages custom domain dns")]
NOT = ["Make a website about robots", "What is HTML?", "How do I make a website?", "What color is the sky?", "Is my network safe?", "What is an IP address?", "Who invented Wi-Fi?", "I forgot my password", "How do I center myself?", "What is a good name for my site?", "Is this seat taken?", "Shades of gray movie", "What is the internet?", "Make a gradient descent example", "Redirect my anger", "What channel is the game on?", "How do I get more followers?", "What is DNS?", "The signal was good", "How strong is steel?", "Is example a good word?", "Write a robot story", "How many people are online?", "What is a cookie?", "Clean my room plan", "Is the sun safe to look at?", "Make a pattern", "What data do I need for my essay?"]

PAGES = {"/": ("text/html; charset=utf-8", b"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>My robot site and more</title><meta name="viewport" content="width=device-width"><meta property="og:image" content="/pic.png"></head><body><h1>Robots</h1><svg><title>no</title></svg><img src="/pic.png"><img src="/gone.png" alt="x"><img src="/huge.png" alt="big"><a href="/good.html">a</a><a href="/missing.html">b</a><a href="mailto:x@y.z">c</a><a href="/good.html#part">d</a>""" + b"word " * 80 + b"</body></html>"), "/good.html": ("text/html", b"<title>x</title>"), "/pic.png": ("image/png", b"x" * 100), "/huge.png": ("image/png", b"x" * 900_000), "/robots.txt": ("text/plain", b"User-agent: *")}


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_HEAD(self): self.do_GET(False)
    def do_GET(self, body=True):
        if self.path == "/old": self.send_response(301); self.send_header("Location", "/"); self.send_header("Content-Length", "0"); return self.end_headers()
        if self.path.startswith("/file"): self.send_response(302); self.send_header("Location", "file:///etc/passwd"); self.send_header("Content-Length", "0"); return self.end_headers()
        if self.path.startswith("/__down"): self.send_response(200); self.send_header("Content-Length", "2000000"); self.end_headers(); self.wfile.write(b"0" * 2000000); return
        kind, data = PAGES.get(self.path, ("text/html", b"<h1>404</h1>")); self.send_response(200 if self.path in PAGES else 404); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(data))); self.end_headers()
        if body: self.wfile.write(data)
    def do_POST(self): self.rfile.read(int(self.headers["Content-Length"])); self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()


def fake_dns():
    """A tiny DNS server: robot.test has an address and gets email, everything else doesn't exist."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("127.0.0.1", 0))
    def serve():
        while True:
            try: q, who = s.recvfrom(512)
            except OSError: return
            end = q.index(b"\0", 12) + 5; name = q[12:end - 4]; kind = struct.unpack(">H", q[end - 4:end - 2])[0]; there = name == b"\x05robot\x04test\0"; data = {1: socket.inet_aton("10.1.2.3"), 15: struct.pack(">H", 5) + b"\x04mail\xc0\x0c"}.get(kind) if there else None
            s.sendto(q[:2] + struct.pack(">HHHHH", 0x8180 | (0 if there else 3), 1, 1 if data else 0, 0, 0) + q[12:end] + (b"\xc0\x0c" + struct.pack(">HHIH", kind, 1, 60, len(data)) + data if data else b""), who)
    threading.Thread(target=serve, daemon=True).start(); return s


class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls): os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"; cls.web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site); cls.port = cls.web.server_port; cls.url = "http://127.0.0.1:%d" % cls.port; threading.Thread(target=cls.web.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.web.shutdown()

    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q[:90]): r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(r["text"] + (" " + " ".join(r["steps"]) if not want.startswith("^") else ""), re.compile(want, re.S)); self.assertIsNone(mathengine.find_problem(q))

    def test_leaves_other_questions_alone(self):
        import test_coding, test_home, test_making, test_puzzles, test_school, test_science, test_studio, test_workshop, test_writing
        for q in NOT:
            with self.subTest(q): self.assertIsNone(W.answer(q))
        for t in (test_coding, test_home, test_making, test_puzzles, test_school, test_science, test_studio, test_workshop, test_writing):
            for row in t.ASK:
                for q in [x for x in row[3:] if isinstance(x, str)]:
                    with self.subTest((t.__name__, q[:70])): self.assertIsNone(W.answer(q))

    def test_real_sites_are_not_scams(self):
        for u in ("https://www.google.com/maps", "https://accounts.google.com/signin", "https://login.microsoftonline.com/", "https://www.amazon.co.uk/", "https://store.steampowered.com/login", "https://steamcommunity.com", "https://discord.gg/abc", "https://en.wikipedia.org/wiki/Apple", "https://www.applebees.com", "https://chasebrass.com", "https://groups.example.org/", "https://www.nasa.gov", "https://upstate.edu", "https://pineapple.com"):
            with self.subTest(u): self.assertNotIn("Don't open", W.answer("is this link safe: " + u)["text"])
        for u in ("http://g00gle.com", "https://rnicrosoft.com/login", "https://paypal.com.secure-login.top/", "https://roblox-free-robux.xyz", "https://steamcomrnunity.com/", "http://185.12.3.4/apple/login", "https://xn--pple-43d.com", "https://discord-nitro-gift.click/free", "https://amazon-support.weebly.com"):
            with self.subTest(u): self.assertIn("Don't open", W.answer("is this link safe: " + u)["text"])

    def test_check_a_website(self):
        r = X.site(self.url + "/old"); s = {(c["state"], c["what"]) for c in r["checks"]}; t = " | ".join("%s: %s" % x for x in s)
        for want in (r"ok: It sends you on to .*301", r"ok: Title: My robot site and more", r"warn: There's no description", r"ok: Main heading: Robots", r"bad: 3 pictures, 1 without", r"bad: 2 links tried, 1 broken", r"bad: .*missing\.html", r"bad: This picture doesn't load: .*gone\.png", r"warn: huge\.png is 0\.9 MB", r"ok: robots\.txt is there", r"info: No sitemap", r"ok: It fits itself to phones", r"warn: There's no icon"): self.assertRegex(t, want)
        self.assertEqual(r["card"]["image"], self.url + "/pic.png")
        for bad, want in ((self.url + "/file", "isn't a website"), (self.url + "/pic.png", "a file"), ("http://127.0.0.1:1", "no website is running|Nobody answered"), ("file:///etc/passwd", "address of a website|name|opened"), ("", "Type the address")):
            with self.subTest(bad), self.assertRaisesRegex(X.Cant, want): X.site(bad)

    def test_ports_and_names(self):
        r = X.ports("127.0.0.1", "%d, 1" % self.port)["ports"]; self.assertEqual([p["open"] for p in r], [True, False])
        for bad in ("-n 5 x", "a b", "$(whoami)", "a;b", "x|y", "", "a..b"):
            with self.subTest(bad), self.assertRaises(X.Cant): X.host_of(bad)
        self.assertEqual(X.host_of("https://Example.com:80/x"), "example.com"); self.assertRaises(X.Cant, X.ports, "127.0.0.1", "99999")

    def test_dns(self):
        s = fake_dns(); r = X.records("robot.test", ["127.0.0.1"], s.getsockname()[1]); self.assertEqual({(x["kind"], x["value"]) for x in r["records"]}, {("A", "10.1.2.3"), ("MX", "5 mail.robot.test")}); self.assertIn("no SPF", r["say"]); self.assertRaisesRegex(X.Cant, "Nobody has the name", X.records, "nope.test", ["127.0.0.1"], s.getsockname()[1]); s.close()

    def test_speed(self): r = X.speed(self.url, seconds=1.5, lines=2); self.assertGreater(r["down"], 10); self.assertGreater(r["up"], 1); self.assertRaises(X.Cant, X.speed, "http://127.0.0.1:1", 1, 1)

    def test_reads_windows(self):
        w = X.read_wifi("\n    Name                   : Wi-Fi\n    State                  : connected\n    SSID                   : Robot Lab\n    BSSID                  : aa:bb:cc:dd:ee:ff\n    Radio type             : 802.11ax\n    Authentication         : WPA2-Personal\n    Channel                : 36\n    Receive rate (Mbps)    : 866.7\n    Signal                 : 86% \n"); self.assertEqual((w["name"], w["signal"], w["channel"], w["band"]), ("Robot Lab", 86, 36, "5 GHz")); self.assertIn("Excellent", w["say"]); self.assertRaisesRegex(X.Cant, "location", X.read_wifi, "Network shell commands need location permission"); self.assertRaisesRegex(X.Cant, "isn't on Wi-Fi", X.read_wifi, "There is no wireless interface on the system.")
        self.assertEqual(X.read_arp("Interface: 192.168.1.5 --- 0xb\n  Internet Address      Physical Address      Type\n  192.168.1.20          b8-27-eb-12-34-56     dynamic\n  192.168.1.3           02-11-22-33-44-55     dynamic\n  192.168.1.255         ff-ff-ff-ff-ff-ff     static\n  224.0.0.22            01-00-5e-00-00-16     static\n"), [("192.168.1.3", "02:11:22:33:44:55"), ("192.168.1.20", "b8:27:eb:12:34:56")])

    @unittest.skipUnless(os.name == "nt", "only on Windows")
    def test_on_windows(self):
        r = X.ping("127.0.0.1", 3); print("\nping:", r); self.assertEqual((r["how"], r["lost"], len(r["times"])), ("ping", 0, 3)); print("router:", X.router(), "me:", X.my_address()); self.assertRegex(X.router(), r"^\d+\.\d+\.\d+\.\d+$"); r = X.trace("127.0.0.1"); print("trace:", r); self.assertEqual(r["hops"][0]["ip"], "127.0.0.1"); print("arp:", X.read_arp(X.run(["arp", "-a"]))[:3])
        try: print("wifi:", X.wifi())
        except X.Cant as e: print("wifi:", e)
        r = X.doctor(); print("doctor:", json.dumps(r)); self.assertIn("Your internet works", r["say"]); r = X.records("github.com"); print("dns:", r["records"][:4]); self.assertTrue(any(x["kind"] == "A" for x in r["records"]))

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(391, 425))); self.assertEqual(len(W.TOOLS), 34); self.assertEqual(sorted(X.PAGE), list(range(425, 441)))


if __name__ == "__main__": unittest.main(verbosity=1)
