"""Connectors used from plain messages: the right one, only for the owner, and asking before anything changes."""
import contextlib, json, os, sys, tempfile, time, types, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import autoconnect as A, chat, connect
READ = {"annotations": {"readOnlyHint": True}}
TOOLS = [{"name": n, "description": d, "inputSchema": {"properties": {k: {} for k in p}}, **(READ if r else {})} for n, d, p, r in (
    ("get_me", "Details of my GitHub user", (), 1), ("search_repositories", "Find repositories", ("query",), 1), ("search_issues", "Find issues", ("query",), 1), ("search_pull_requests", "Find pull requests", ("query",), 1),
    ("list_commits", "List commits of a repository", ("owner", "repo"), 1), ("create_issue", "Create an issue in a repository", ("owner", "repo", "title"), 0))]


class Client:
    def __init__(self): self.calls = []
    def call(self, name, args): self.calls.append((name, args)); return {"text": '{"login": "sam-dev"}' if name == "get_me" else "robot-arm, updated today", "error": False}


class Servers:
    def __init__(self, **kinds): self.items = {k.replace("_", "-"): {"kind": v} for k, v in kinds.items()}; self.clients = {k: Client() for k in self.items}
    def list(self): return [{"name": k, **v} for k, v in self.items.items()]
    def get(self, n): return self.clients[n], (connect.Google(None).tools() if self.items[n]["kind"] == "google" else TOOLS)


class LLM:
    def __init__(self, *steps): self.steps, self.asked = list(steps), []
    @contextlib.contextmanager
    def smart(self): yield
    def chat(self, m, schema=None, **k):
        self.asked.append(m)
        if not schema: return "Here you go."
        if "tool" not in schema["properties"]: return json.dumps({**{k: "" for k in schema["properties"]}, **self.args})
        t, self.args = self.steps.pop(0) if self.steps else ("done", {}); return json.dumps({"tool": t})


class Talk:
    """One chat, without the rest of the app."""
    def __init__(self, servers, *steps, owner=True):
        self.me = types.SimpleNamespace(mcp=servers, bot=types.SimpleNamespace(llm=LLM(*steps)), pi_owner=lambda who: owner, _set=lambda s: None); self.me._mcp_say = self.said; self.chat = {"owner": "a", "messages": []}; self.n = 0; self.reply = None
    def said(self, c, m, q, a, choices=None, checked=False): self.reply, self.choices = a, choices or []; return True
    def say(self, text): self.n += 1; self.reply, self.choices = None, []; m = {"you": text, "time": self.n}; self.chat["messages"].append(m); return chat.Chat._mcp_job(self.me, self.chat, m)


class Route(unittest.TestCase):
    def test_goes_to_the_right_one(self):
        for want, qs in {"github": ("pull my github things", "show my repos", "Can you list my open pull requests?", "create an issue in my robot-arm repo", "how many repos do I have", "what are my open issues", "please edit the readme in my github repo", "do I have any PRs", "check my git hub"),
                         "google": ("what's on my calendar this week?", "check my email", "any new emails from Ms Lee?", "add robotics club to my calendar on friday at 4pm", "find my science report in google drive", "do I have any meetings today", "summarize my latest emails", "draft an email to coach@school.org saying I'll be late", "move my dentist appointment to 5pm"),
                         "notion": ("add a page to my notion", "search in notion for robot ideas"), "weather": ("what's the weather in Boston",)}.items():
            for q in qs:
                with self.subTest(q): self.assertEqual(A.route(q, [{"name": "github"}, {"name": "google", "kind": "google"}, {"name": "notion"}, {"name": "weather", "kind": "own"}, {"name": "linear"}])[0], want)

    def test_leaves_normal_questions_alone(self):
        for q in ("What is GitHub?", "how do I make a pull request", "how does gmail work", "write an email to my teacher about being sick", "write a python script that reads emails", "explain what a repository is", "what is 15% of 80", "solve this linear equation 3x+2=8", "find the linear equation", "I have issues with my robot",
                  "make me a study schedule", "my hard drive is full", "write a github readme for my robot", "who invented the calendar", "what's the difference between git and github", "is github free?", "hello", "what events led to world war 1", "write a story about an email"):
            with self.subTest(q): self.assertIsNone(A.route(q, [{"name": "github"}, {"name": "google", "kind": "google"}, {"name": "linear"}])[0])


class Inputs(unittest.TestCase):
    def test_blanks_are_taken_out(self):
        for said, want in (("{issue_number}", ""), ("[Your Name]", ""), ("Hi Coach,\nI'll be late.\n\nBest,\n[Your Name]", "Hi Coach,\nI'll be late.\n\nBest,"), ("Subject: Late\n\nHi", "Hi"), ("Late - [Your Name]", "Late"), ("arr[i] and {x: 1}", "arr[i] and {x: 1}"), (3, 3)):
            with self.subTest(said): self.assertEqual(A.tidy(said), want)
        t = next(x for x in connect.Google(None).tools() if x["name"] == "calendar_change"); got = A.choose(LLM(("calendar_change", {"id": "e", "start": "2027-01-05T17:00", "end": "2027-01-05T17:00"})), "move it", [t], [], ""); self.assertEqual(got[1], {"id": "e", "start": "2027-01-05T17:00"})

    def test_asks_for_what_is_missing(self):
        s = Servers(github="mcp"); t = Talk(s, ("needs", {})); s.get = lambda n: (s.clients[n], TOOLS + [{"name": "needs", "description": "Comment", "inputSchema": {"properties": {"issue_number": {"type": "number"}}, "required": ["issue_number"]}}]); t.say("comment on my github repo"); self.assertIn("issue number", t.reply); self.assertEqual(t.choices, []); self.assertFalse(t.say("yes"))


class Chat(unittest.TestCase):
    def test_reads_right_away(self):
        s = Servers(github="mcp"); t = Talk(s); self.assertTrue(t.say("pull my github repos")); self.assertEqual(s.clients["github"].calls[-1], ("search_repositories", {"query": "user:sam-dev sort:updated"})); self.assertIn("Here you go.", t.reply); self.assertEqual(len(t.me.bot.llm.asked), 1)
        g = Servers(google="google"); t = Talk(g); t.say("what's on my calendar today?"); self.assertEqual(g.clients["google"].calls, [("calendar_upcoming", {"days": "1"})]); t.say("show my unread emails"); self.assertEqual(g.clients["google"].calls[-1], ("gmail_search", {"query": "in:inbox is:unread"}))

    def test_takes_more_than_one_step(self):
        g = Servers(google="google"); t = Talk(g, ("gmail_search", {"query": "from:lee"}), ("gmail_read", {"id": "7"})); t.say("what did the email from Ms Lee say?"); self.assertEqual([c[0] for c in g.clients["google"].calls], ["gmail_search", "gmail_read"]); self.assertIn("gmail search, gmail read", t.reply)

    def test_asks_before_changing(self):
        new = ("create_issue", {"owner": "sam-dev", "repo": "robot-arm", "title": "Fix the claw"}); done = lambda s: [c for c in s.clients["github"].calls if c[0] == "create_issue"]
        s = Servers(github="mcp"); t = Talk(s, new); t.say("create an issue in my robot-arm repo called Fix the claw"); self.assertEqual(t.choices, ["Yes, do it", "Cancel"]); self.assertIn("Fix the claw", t.reply); self.assertEqual(done(s), []); t.say("Yes, do it"); self.assertEqual(done(s), [new]); self.assertIn("Done", t.reply); self.assertFalse(t.say("yes")); self.assertEqual(len(done(s)), 1)
        for between in ("Cancel", "what is 2+2"): s = Servers(github="mcp"); t = Talk(s, new); t.say("create an issue in my robot-arm repo"); t.say(between); self.assertFalse(t.say("yes"), between); self.assertEqual(done(s), [], between)

    def test_only_the_owner(self):
        for q in ("@github tools", "show my github repos", "@github yes"): s = Servers(github="mcp"); t = Talk(s, owner=False); t.say(q); self.assertEqual(t.reply, A.OWNER_ONLY, q); self.assertEqual(s.clients["github"].calls, [])
        t = Talk(Servers(github="mcp"), owner=False); t.chat["mcp_pending"] = {"server": "github", "tool": "create_issue", "args": {}, "time": 1}; t.n = 0; t.say("hi"); self.assertFalse(t.say("yes")); self.assertFalse(t.say("What is GitHub?"))

    def test_two_google_accounts(self):
        s = Servers(google="google", google_school="google"); s.items["google"]["email"] = "sam@example.com"; used = lambda: [n for n, c in s.clients.items() if c.calls]
        t = Talk(s); t.say("what's on my calendar?"); self.assertEqual(t.choices, ["@google", "@google-school"]); self.assertIn("sam@example.com", t.reply); self.assertEqual(used(), []); t.say("@google-school"); self.assertEqual(used(), ["google-school"]); t.say("check my email"); self.assertEqual(used(), ["google-school"], "the chat remembers")
        t = Talk(s, ("gmail_search", {"query": "in:inbox"})); t.say("check my sam@example.com inbox"); self.assertEqual(sorted(used()), ["google", "google-school"]); s.clients["google-school"].calls.clear(); t = Talk(s); t.say("check my school email"); self.assertTrue(s.clients["google-school"].calls)

    def test_follow_ups_and_not_connected(self):
        g = Servers(google="google"); t = Talk(g); t.say("check my email"); t.me.bot.llm.steps = [("gmail_read", {"id": "2"})]; t.say("open the second one"); self.assertEqual(g.clients["google"].calls[-1][0], "gmail_read"); self.assertIn("robot-arm", str(t.me.bot.llm.asked[-3]))
        t = Talk(Servers()); t.say("show my github repos"); self.assertIn("GitHub isn't connected yet", t.reply); self.assertFalse(t.say("add lunch to my calendar tomorrow")); self.assertFalse(t.say("hi"))
        t = Talk(Servers(github="mcp"), ("none", {})); self.assertFalse(t.say("find a github recipe for soup"), "nothing fits, so it answers normally")


class Accounts(unittest.TestCase):
    def setUp(self):
        self.list = connect.Connectors(os.path.join(tempfile.mkdtemp(), "c.json")); self.old = connect.tokens, connect.Google.api; self.who = "sam@example.com"; self.sent = []
        connect.tokens = lambda url, client, body: {"access": self.who, "refresh": "r", "until": time.time() + 999}
        def api(g, url, body=None, raw=False, method=None): self.sent.append((method, url, body)); return {"emailAddress": g.signed_in.key(), "summary": "Club", "start": {"dateTime": "2027-01-05T16:00:00-05:00"}, "end": {"dateTime": "2027-01-05T18:00:00-05:00"}}
        connect.Google.api = api
    def tearDown(self): connect.tokens, connect.Google.api = self.old
    def sign_in(self, who, label="", again="", client=("1-a.apps.googleusercontent.com", "s")):
        self.who = who; page = self.list.google(*client, "http://localhost:1/c", label, again)["open"]; return self.list.finish({"state": page.split("state=")[1].split("&")[0], "code": "yes"})

    def test_accounts_never_replace_each_other(self):
        self.assertEqual(self.sign_in("sam@example.com"), "google"); del self.list.items["google"]["email"]     # (like one connected before this update)
        self.assertEqual(self.sign_in("sam@school.org", "School", client=("", "")), "google-school"); self.assertEqual(self.sign_in("third@example.com", client=("", "")), "google-2"); self.assertEqual(self.sign_in("sam@example.com"), "google")
        self.assertEqual({k: v["email"] for k, v in self.list.items.items()}, {"google": "sam@example.com", "google-school": "sam@school.org", "google-2": "third@example.com"}); self.assertEqual(self.sign_in("sam@school.org", again="google-school", client=("", "")), "google-school")
        with self.assertRaises(ValueError): self.sign_in("third@example.com", again="google-school", client=("", ""))
        self.assertEqual(self.list.items["google-school"]["email"], "sam@school.org"); self.assertEqual(self.sign_in("third@example.com", "club", client=("", "")), "google-club"); self.assertNotIn("google-2", self.list.items); self.assertNotIn("email", self.list.list()[0])

    def test_calendar_changes(self):
        self.sign_in("sam@example.com"); c = self.list.get("google")[0]; r = c.call("calendar_change", {"id": "e1", "start": "2027-01-05T17:00:00-05:00"}); self.assertFalse(r["error"], r); m, url, body = self.sent[-1]; self.assertEqual((m, url.rsplit("/", 1)[1], body["end"]["dateTime"]), ("PATCH", "e1", "2027-01-05T19:00:00-05:00")); self.assertNotIn("summary", body)
        c.call("calendar_remove", {"id": "e1"}); self.assertEqual(self.sent[-1][0], "DELETE"); c.call("calendar_add", {"title": "Lunch", "start": "2027-01-05T12:00:00"}); self.assertRegex(self.sent[-1][2]["start"]["dateTime"], r"T12:00:00[+-]\d\d:\d\d$")
        n = len(self.sent); self.assertTrue(c.call("calendar_remove", {})["error"]); self.assertTrue(c.call("calendar_add", {"title": "x", "start": "soon"})["error"]); self.assertEqual(len(self.sent), n)


unittest.main(verbosity=1)
