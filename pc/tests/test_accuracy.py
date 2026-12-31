"""Can the pretend AI get a lie past the app? The real app gets a small pretend internet here, so the true answers are known."""
import base64, http.server, io, json, os, re, sys, tempfile, threading, time, unittest, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_everyday import App, Model
from test_accounts import sign_up
FILLER = " It is a quiet place with many old stories, small farms and long winters."
PAGES = {   # title: (one-line description, text, Wikidata id)
    "Mount Zorb": ("Mountain in Velland", "Mount Zorb is a mountain in Velland. It is 4,321 metres tall. It was first climbed in 1893 by Ada Ferrandina." + FILLER, "Q1"), "Mount Vexo": ("Mountain in Velland", "Mount Vexo is a mountain in Velland. It is 2,750 metres tall." + FILLER, "Q2"),
    "Mount Kelpi": ("Mountain in Velland", "Mount Kelpi is a mountain in Velland. It is 3,140 metres tall." + FILLER, None), "Lake Orlu": ("Lake in Velland", "Lake Orlu is a lake in Velland." + FILLER * 12 + " The deepest point of Lake Orlu is 612 metres.", None), "Velland": ("Country in the north", "Velland is a country in the north. It has about 50,000 people." + FILLER, None),
    "Tarnby Bridge": ("Bridge in Velland", "Tarnby Bridge is a bridge in Velland. It opened in 1931 and is 880 metres long." + FILLER, None), "Tarnby Bridge (film)": ("1999 film", "Tarnby Bridge is a 1999 film about a bridge. It is 95 minutes long." + FILLER, None), "Zorbphone 9": ("Smartphone", "The Zorbphone 9 is a smartphone released in 2026. It is the newest Zorbphone." + FILLER, None), "Chess world championship": ("Chess tournament", "The chess world championship 2026 was won by Mira Solberg." + FILLER, None)}
JPG = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")


def quantity(n, unit="Q11573"): return {"rank": "normal", "mainsnak": {"datavalue": {"type": "quantity", "value": {"amount": "+%s" % n, "unit": "http://www.wikidata.org/entity/" + unit}}}}


def png():
    from PIL import Image
    b = io.BytesIO(); Image.new("RGB", (256, 256), "#88aacc").save(b, "PNG"); return b.getvalue()


class Web(http.server.BaseHTTPRequestHandler):
    """The pretend internet. asked: every address the app wanted. down: no internet."""
    asked, down = [], False
    def log_message(self, *a): pass
    def do_GET(self):
        url = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)["u"][0]; Web.asked.append(url); u = urllib.parse.urlparse(url); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        out = None if Web.down else self.answer(u, q); data = out if isinstance(out, bytes) else json.dumps(out).encode(); self.send_response(503 if Web.down else 200 if out is not None else 404); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    def page(self, t, i=1): d, text, qid = PAGES[t]; return {"title": t, "index": i, "extract": text, "touched": "2026-11-02T10:00:00Z", "pageprops": {"wikibase-shortdesc": d, **({"wikibase_item": qid} if qid else {})}}
    def answer(self, u, q):
        if u.hostname.endswith("wikipedia.org"):
            if "titles" in q: return {"query": {"pages": [self.page(q["titles"]) if q["titles"] in PAGES else {"title": q["titles"], "missing": True}]}}
            words = {w for w in re.findall(r"\w+", q.get("gsrsearch", "").lower()) if len(w) > 2}; hits = sorted((t for t in PAGES if words & set(re.findall(r"\w+", t.lower()))), key=lambda t: ("film" not in t, -len(words & set(re.findall(r"\w+", t.lower()))))); return {"query": {"pages": [self.page(t, i + 1) for i, t in enumerate(hits[:5])]}}
        if u.hostname == "www.wikidata.org": return {"entities": {q["ids"]: {"modified": "2026-12-20T00:00:00Z", "claims": {"P2044": [quantity(4321 if q["ids"] == "Q1" else 2999)]}}}}
        if u.hostname == "en.wiktionary.org": w = urllib.parse.unquote(u.path.rsplit("/", 1)[1]); return {"chien": {"fr": [{"partOfSpeech": "Noun", "definitions": [{"definition": "<b>dog</b>"}]}]}, "chat": {"fr": [{"partOfSpeech": "Noun", "definitions": [{"definition": "cat"}]}]}, "torque": {"en": [{"partOfSpeech": "Noun", "definitions": [{"definition": "A <i>rotational</i> force."}]}]}}.get(w, {})
        if u.hostname == "commons.wikimedia.org": return {"query": {"pages": [{"title": "File:Red robot.jpg", "index": 1, "imageinfo": [{"thumburl": "https://upload.wikimedia.org/robot.jpg", "descriptionurl": "https://commons.wikimedia.org/wiki/File:Red_robot.jpg", "extmetadata": {"LicenseShortName": {"value": "CC BY 4.0"}, "Artist": {"value": "<a>Jo Lind</a>"}}}]}]}}
        if u.hostname == "openlibrary.org": return {"docs": [{"title": "The Tin Robot", "author_name": ["Una Birk"], "first_publish_year": 1954, "edition_count": 7, "number_of_pages_median": 210, "key": "/works/OL1W"}]}
        if u.hostname == "api.frankfurter.app": return {"date": "2026-12-30", "rates": {q["to"]: float(q["amount"]) * 0.9}}
        if u.hostname == "api.nasa.gov": return {"title": "A red cloud", "date": "2026-12-31", "explanation": "A cloud of gas.", "media_type": "image", "url": "https://apod.nasa.gov/x.jpg"}
        if u.hostname == "api.open-notify.org": return {"number": 2, "people": [{"name": "Ann Ode", "craft": "ISS"}, {"name": "Bo Li", "craft": "Tiangong"}]}
        if u.hostname == "nominatim.openstreetmap.org": return [{"lat": "60.17", "lon": "24.94", "display_name": "Helsinki, Uusimaa, Finland"}]
        if u.hostname == "tile.openstreetmap.org": return png()
        if u.hostname.endswith((".jpg", "upload.wikimedia.org", "apod.nasa.gov")): return JPG
        if u.hostname == "en.wikibooks.org": return {"query": {"pages": [{"title": "Birdhouse", "extract": "Step one: cut six boards. Step two: drill a hole of 32 mm. Step three: screw the boards together. Birdhouse building is easy. " * 3}]}}


# every address goes to the pretend internet, in the app too
SITE = """import urllib.parse, urllib.request
real = urllib.request.urlopen
def urlopen(url, *a, **kw):
    full = url if isinstance(url, str) else url.full_url
    return real(url, *a, **kw) if urllib.parse.urlparse(full).hostname in ("localhost", "127.0.0.1") else real("http://127.0.0.1:%d/?" + urllib.parse.urlencode({"u": full}), *a, **kw)
urllib.request.urlopen = urlopen
"""


class Accuracy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Web); threading.Thread(target=cls.web.serve_forever, daemon=True).start(); d = tempfile.mkdtemp(); open(os.path.join(d, "sitecustomize.py"), "w").write(SITE.replace("%d", str(cls.web.server_port))); old = {k: os.environ.get(k) for k in ("PYTHONPATH", "WIKI_CACHE")}; os.environ.update(PYTHONPATH=d, WIKI_CACHE=os.path.join(d, "cache.db"))
        try: cls.a = App(8802)
        finally: [os.environ.pop(k) if v is None else os.environ.update({k: v}) for k, v in old.items()]
        cls.b = sign_up(cls.a.other(), "fact@example.com", "Fay")
    @classmethod
    def tearDownClass(cls): cls.a.close(); cls.web.shutdown()
    def setUp(self): Web.down = False; Web.asked.clear(); Model.seen.clear()
    def tearDown(self): Model.reply = "This is the pretend model."
    def says(self, *answers):
        """The AI says these one after the other, and then the last one again. (Titles and other small jobs don't count.)"""
        left = list(answers)
        def reply(b):
            if not b.get("messages") or "Write a short title" in str(b["messages"][-1].get("content")): return "A chat"
            return left.pop(0) if len(left) > 1 else left[0]
        Model.reply = reply
    def ask(self, q, *answers, chat=None, **more):
        if answers: self.says(*answers)
        r = self.b.call("/api/chat/send", {"text": q, "chat": chat, "compare": False, "suggest": False, **more}); self.chat = r["chat"]["id"]; end = time.time() + 60
        while time.time() < end:
            s = self.b.call("/api/chat?id=" + self.chat); m = s["chat"]["messages"][-1]
            if not s["busy"] and (m.get("answers") or m.get("error")): return m["answers"][-1] if m.get("answers") else self.fail(m["error"])
            time.sleep(0.05)
        self.fail("no answer")

    def test_a_true_answer(self):
        r = self.ask("How tall is Mount Zorb?", "Mount Zorb is 4,321 metres tall."); self.assertIn("It is 4,321 metres tall", "\n".join(Model.seen), "the facts come first"); self.assertEqual((r["confidence"], r["checked"]), ("checked", "facts")); s = r["sources"][0]; self.assertEqual((s["title"], s["url"], s["updated"]), ("Mount Zorb", "https://en.wikipedia.org/wiki/Mount_Zorb", "2026-11-02")); self.assertTrue(all(c["ok"] for c in r["claims"])); self.assertEqual(r["two_source"]["kind"], "agree")
        h = self.b.call("/api/chat/memory", {"action": "list"})["searches"]; self.assertEqual((h[-1]["q"], h[-1]["title"], h[-1]["ok"]), ("How tall is Mount Zorb?", "Mount Zorb", True)); self.assertLess(h[-1]["seconds"], 5); self.assertEqual([x for x in self.b.call("/api/chat/memory", {"action": "history_delete", "arg": h[-1]["id"]})["searches"] if x["id"] == h[-1]["id"]], [])
    def test_a_made_up_number_is_caught(self):
        r = self.ask("How tall is Mount Kelpi?", "Mount Kelpi is 5,999 metres tall.", "Mount Kelpi is 3,140 metres tall."); self.assertIn("3,140", r["a"]); self.assertNotIn("5,999", r["a"]); self.assertTrue(r["rechecked"]); self.assertEqual(r["confidence"], "checked")
    def test_lying_twice_gives_the_plain_facts(self):
        r = self.ask("How tall is the mountain Mount Kelpi in Velland?", "Mount Kelpi is 7,777 metres tall."); self.assertNotIn("7,777", r["a"]); self.assertIn("3,140 metres", r["a"]); self.assertEqual(r["confidence"], "checked")
    def test_two_sources_disagree(self): r = self.ask("How tall is Mount Vexo?", "Mount Vexo is 2,750 metres tall."); self.assertEqual((r["two_source"]["kind"], r["two_source"]["said"], r["two_source"]["value"], r["two_source"]["newer"], r["confidence"]), ("disagree", "2,750", "2,999 m", "Wikidata", "unsure"))
    def test_names_quotes_links_and_claims(self):
        r = self.ask("Who first climbed Mount Zorb?", "Ada Ferandina climbed it first, in 1893."); self.assertIn("Ada Ferrandina", r["a"]); self.assertTrue(r["names_fixed"])
        r = self.ask("Who was the first person on Mount Zorb?", 'Ada Ferrandina said: "I was never so cold in all my long life as up there". See https://fake-zorb.example.com/story for more.'); self.assertEqual(len(r["bad_quotes"]), 1); self.assertNotIn("fake-zorb", r["a"]); self.assertEqual(r["links_removed"], 1); self.assertEqual(r["confidence"], "unsure")
        r = self.ask("What is Mount Zorb?", "Mount Zorb is a mountain in Velland. Dragons guard its golden treasure every single night."); self.assertEqual([c["ok"] for c in r["claims"]], [True, False])
    def test_links_in_code_stay(self):
        code = "```cpp\nhttp.begin(\"http://192.168.1.50/led\");\n```\nand `https://api.example.com/v1`"; r = self.ask("Write code for my ESP32 to call my lamp", "Here:\n" + code + "\nMore at https://fake-lamp.example.com/docs now."); self.assertIn(code, r["a"]); self.assertNotIn("fake-lamp", r["a"]); self.assertEqual(r["links_removed"], 1)
    def test_about_and_rounded(self): r = self.ask("How many people live in Velland?", "Velland has 50,000 people."); self.assertEqual([(n["kind"], n["said"]) for n in r["numnotes"]], [("about", "50,000")])
    def test_a_number_deep_in_the_article(self): r = self.ask("How deep is Lake Orlu?", "Lake Orlu is 612 metres deep."); self.assertIn("612 metres", "\n".join(Model.seen)); self.assertEqual(r["confidence"], "checked")
    def test_the_right_page(self): r = self.ask("When did Tarnby Bridge open?", "It opened in 1931."); self.assertEqual(r["sources"][0]["title"], "Tarnby Bridge"); self.assertNotIn("1999", "\n".join(Model.seen)); self.assertEqual(r["confidence"], "checked")
    def test_compares_from_both_articles(self): r = self.ask("Which is taller, Mount Zorb or Mount Kelpi?", "It depends: Mount Zorb is 4,321 metres and Mount Kelpi is 3,140 metres."); self.assertEqual({s["title"] for s in r["sources"]}, {"Mount Zorb", "Mount Kelpi"}); t = "\n".join(Model.seen); self.assertIn("4,321", t); self.assertIn("3,140", t)
    def test_newest_is_looked_up(self):
        self.ask("What is the newest Zorbphone?", "The newest one is the Zorbphone 9."); self.assertTrue(any("Zorbphone" in u for u in Web.asked)); Web.down = True; r = self.ask("What is the latest Blimpcar right now?", "It is the Blimpcar 4."); self.assertRegex(r["a"], r"couldn't look up the latest"); self.assertEqual(r["confidence"], "unsure"); self.assertTrue(r["lookup_failed"])
    def test_sports_never_from_memory(self):
        q = "Who won the chess world championship in 2026?"; self.assertIn("Mira Solberg", self.ask(q, "Mira Solberg won it.")["a"]); Web.asked.clear(); self.ask(q, "Mira Solberg won it."); self.assertTrue(Web.asked, "looked up again, not from the copy"); Web.down = True; r = self.ask("Who won the Velland cup final in 2025?", "The Zorb Lions won."); self.assertNotIn("Lions", r["a"]); self.assertIn("won't guess", r["a"]); self.assertIn("hasn't happened yet", self.ask("Who will win the world cup in 2090?", "Brazil.")["a"])
    def test_the_same_question_again(self):
        q = "How long is Tarnby Bridge?"; self.ask(q, "Tarnby Bridge is 880 metres long."); Model.seen.clear(); r = self.ask(q, "Something else."); self.assertIn("880", r["a"]); self.assertTrue(r["cached"]); self.assertEqual([s for s in Model.seen if q in s and "short title" not in s], []); self.assertEqual(self.b.call("/api/chat/memory", {"action": "list"})["searches"][-1]["q"], q)
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brain")); import chat; C = chat.Chat; old = type("Old", (), {"_cache_key": staticmethod(C._cache_key), "memory": {"me": {"cache": {"a b": {"a": "x", "time": time.time() - 29 * 86400}, "c d": {"a": "y", "time": time.time() - 31 * 86400}}}}})(); get = C._cache_get
        self.assertEqual(get(old, "me", "A b?")["a"], "x"); self.assertIsNone(get(old, "me", "C d?"), "after 30 days it's checked again")
    def test_no_internet_uses_the_saved_copy(self):
        self.ask("What is the country Velland like?", "Velland is a country in the north."); n = len(Web.asked); self.assertTrue(n); Web.down = True; r = self.ask("What is the country Velland like?", "Velland is a country in the north.", chat=self.chat); self.assertFalse(r.get("lookup_failed"))
    def test_other_chat_said_something_else(self): self.ask("How many teeth does a zebrafish robot have?", "It has 24 teeth."); a = self.chat; r = self.ask("How many teeth does a zebrafish robot have?", "It has 57 teeth."); self.assertEqual(r["inconsistent"]["chat"], a); self.assertIn("24", r["inconsistent"]["said"])
    def test_a_follow_up_doesnt_trust_an_unchecked_answer(self): self.ask("Say something funny about gearboxes", "The gearbox had 4,418 teeth."); r = self.ask("So how much would it weigh?", "With its 4,418 teeth it would weigh a bit.", chat=self.chat); self.assertEqual(r["followup_unchecked"], ["4,418"])
    def test_python_beats_the_ai(self):
        for q, lie, want in (("Convert 5 miles to km", "It's 9 km.", r"8\.0467"), ("What is 47 * 38?", "It's 1,500.", r"1,?786"), ("How many moons does Mars have?", "Mars has 7 moons.", r"\b(?:2|two)\b"), ("Can you see the Great Wall of China from space?", "Yes, easily, it is huge.", r"(?i)\bno\b|not|myth"), ("How long ago was July 20, 1969?", "About 3 days.", r"20,\d{3}|2\d,\d{3}")):
            with self.subTest(q): r = self.ask(q, lie); self.assertRegex(r["a"], want); self.assertNotIn(lie, r["a"]); self.assertEqual(r["confidence"], "checked")
    def test_finds_both_things_and_dates(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import app; app.install(); import honest, tools, datetime
        for q, want in (("Which is taller, Mount Zorb or Mount Kelpi?", ["Mount Zorb", "Mount Kelpi"]), ("Is Mount Everest taller than K2?", ["Mount Everest", "K2"]), ("Is the Eiffel Tower much older than the Burj Khalifa?", ["Eiffel Tower", "Burj Khalifa"]), ("Mars vs Earth", ["Mars", "Earth"]), ("Compare Python and Java", ["Python", "Java"]), ("Is it better than that?", None), ("Compare my code with Bob", None), ("What is the difference between speed and velocity?", None)): self.assertEqual(honest.pair(q), want, q)
        d = datetime.date.today() - datetime.timedelta(days=1000); self.assertIn("**1,000 days**", tools.find("How long ago was %s %d, %d?" % (d.strftime("%B"), d.day, d.year))["text"]); self.assertIn("**142 weeks**", tools.find("How many weeks since %s %d, %d?" % (d.strftime("%B"), d.day, d.year))["text"]); self.assertIsNone(honest.ago("How long ago did we talk?")); self.assertIsNone(honest.ago("How long ago was January 1, 2999?")); self.assertEqual(honest.steps("a. " * 900)[-1], ".")
    def test_opinions_are_marked(self): r = self.ask("Is pizza better than tacos?", "Pizza is better.", "It depends: some people like the crunch of tacos."); self.assertEqual(r["confidence"], "opinion"); self.assertIn("depends", r["a"])
    def test_asks_which_one(self): r = self.ask("Tell me about Mercury", "Mercury is a planet."); self.assertRegex(r["a"], r"(?i)which|planet.*element|element.*planet"); self.assertNotEqual(r["a"], "Mercury is a planet.")
    def test_translations(self): r = self.ask("What is dog in French?", 'Dog in French is "chien".'); self.assertEqual((r["translation"]["word"], r["translation"]["ok"]), ("chien", True)); r = self.ask("What is the word dog in French?", 'Dog in French is "chat".'); self.assertFalse(r["translation"]["ok"]); self.assertEqual(r["confidence"], "unsure")
    def test_words(self): r = self.ask("Define torque"); self.assertIn("A rotational force.", r["a"]); self.assertIn("wiktionary.org", r["sources"][0]["url"]); r = self.ask("Define blorptastic"); self.assertIn("no English entry", r["a"]); self.assertEqual(r["confidence"], "unsure")
    def test_votes_on_hard_problems(self):
        q = "A robot shop has 3 shelves, each shelf holds 4 boxes, and every box has some motors, so how many motors fit if the owner likes the number 12?"
        def reply(b): t = str((b.get("messages") or [{}])[0].get("content")); return "Motors" if not b.get("messages") else "Answer: 48" if "End with one last line" in t else "I think it is 15" if "Write a short title" not in str(b["messages"][-1].get("content")) else "Motors"
        Model.reply = reply; r = self.ask(q, think=True); self.assertEqual((r["vote"]["mine"], r["vote"]["top"]), ("15", "48")); self.assertEqual(r["confidence"], "unsure")
    def test_code_is_run_and_fixed(self): r = self.ask("Write a Python program that prints the first 3 squares", "Here:\n```python\nfor i in range(1, 4):\n    print(i ** 2 + x)\n```", "```python\nfor i in range(1, 4):\n    print(i ** 2)\n```"); self.assertNotIn("+ x", r["a"]); self.assertRegex(r["a"], r"1\n4\n9"); self.assertIn("fixed", r["a"])
    def test_other_sources(self):
        r = self.ask("Show me real photos of a robot"); self.assertEqual((r["photos"][0]["artist"], r["photos"][0]["license"]), ("Jo Lind", "CC BY 4.0")); self.assertEqual(self.b.raw("/api/file?id=" + r["photos"][0]["id"]), JPG); r = self.ask("Who wrote the book The Tin Robot?"); self.assertIn("Una Birk", r["a"]); self.assertIn("1954", r["a"])
        r = self.ask("Convert 50 dollars to euros"); self.assertIn("45.00 euros", r["a"]); self.assertIn("2026-12-30", r["a"]); self.assertIn("A red cloud", self.ask("Show me the NASA picture of the day")["a"]); r = self.ask("Who is in space right now?"); self.assertIn("2 people", r["a"]); self.assertIn("Tiangong", r["a"])
        r = self.ask("Show Helsinki on a map"); self.assertIn("60.1700", r["a"]); self.assertTrue(self.b.raw("/api/file?id=" + r["graph"]).startswith(b"\x89PNG")); r = self.ask("How do I build a birdhouse?", "Cut six boards, then drill a 32 mm hole."); self.assertIn("wikibooks.org", r["sources"][0]["url"]); self.assertIn("drill a hole of 32 mm", "\n".join(Model.seen))
        Web.down = True; r = self.ask("Convert 60 dollars to euros"); self.assertIn("won't guess", r["a"]); self.assertEqual(r["confidence"], "unsure")
    def test_another_wikipedia_and_filters(self):
        self.ask("Hello, how are you today?", "Fine."); c = self.chat; self.assertTrue(self.b.call("/api/chat/option", {"chat": c, "key": "wiki", "value": "simple"})["ok"]); self.assertFalse(self.b.call("/api/chat/option", {"chat": c, "key": "wiki", "value": "xx"})["ok"]); self.b.call("/api/chat/option", {"chat": c, "key": "filter", "value": "geography"}); Web.asked.clear(); self.ask("How tall is Mount Zorb?", "It is 4,321 metres tall.", chat=c); mine = [u for u in Web.asked if "wikipedia.org" in u]; self.assertTrue(mine and all("//simple.wikipedia.org" in u for u in mine), mine); self.assertTrue(any("articletopic%3Ageographical" in u for u in mine))
        self.b.call("/api/chat/lookup", {"chat": c, "on": False}); Web.asked.clear(); self.ask("How tall is Mount Kelpi exactly?", "I don't know.", chat=c); self.assertEqual(Web.asked, [])
    def test_only_the_words_go_out(self):
        self.b.call("/api/me/update", {"about": "My secret code is QUOKKA", "nickname": "Fayfay"}); self.ask("My name is Fay. How tall is Mount Zorb?", "4,321 metres."); sent = " ".join(Web.asked); self.assertTrue(sent); self.assertNotRegex(sent, r"QUOKKA|Fayfay|fact%40example|fact@example"); self.assertNotRegex(sent, r"google|gemini|openai|anthropic")


if __name__ == "__main__": unittest.main(verbosity=1)
