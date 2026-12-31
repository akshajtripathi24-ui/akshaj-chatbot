"""Extra features 142 to 148: the things it keeps for you, told the way a person would. Then in the real app: they're still there
after a restart, locked on the disk, and nobody else sees them."""
import datetime, glob, os, re, sys, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import keep as K
T = datetime.date(2026, 3, 10)      # a Tuesday
ASK = [(142, "Shopping list, sorted by aisle", "", "Add milk and eggs to my shopping list", "What's on my shopping list?"), (143, "Habits with streaks", "", "Start a habit: read 20 minutes", "I did read 20 minutes", "Show my habits"), (144, "Birthdays", "", "Mia's birthday is March 14, 2012", "When is Mia's birthday?", "Whose birthday is next?"), (145, "Countdowns", "", "Start a countdown to the science fair on May 3", "How many days until the science fair?"),
       (146, "Spending and a budget", "", "I spent $12 on lunch", "My budget is $100 a month", "How much did I spend this week?"), (147, "Who owes you", "", "Sam owes me $5", "Sam paid me back", "Who owes me?"), (148, "Where you put things", "", "I put my passport in the top drawer", "Where is my passport?")]
NOT = ["Add 5 and 3", "I put a lot of work in this robot", "Where is Paris?", "Where is my error in this code?", "When is Easter?", "How many days until Christmas?", "I did my homework, can you check it?", "What did I spend my time on?", "I paid attention in class", "I bought a new Arduino", "Who owes the most money in the world?", "Remember that my robot is called Bolt", "Show my to-do list", "I left the team", "What is a habit?", "Delete my account", "My budget is small", "I got a question", "Add a button to my app"]


class Keep(unittest.TestCase):
    def setUp(self): self.box = {}
    def say(self, q, on=T, box=None): return K.answer(q, self.box if box is None else box, on)[0]
    def has(self, q, want, on=T): a = self.say(q, on); self.assertTrue(a, q); self.assertRegex(a, re.compile(want, re.S), q)

    def test_shopping(self):
        self.has("Add milk, eggs and mac and cheese to my shopping list", r"milk, eggs, mac and cheese.*3 things"); self.has("put 2 apples on the grocery list", "4 things"); self.has("add Milk to my shopping list", "already on it"); self.has("What's on my shopping list?", r"\*\*Fruit and vegetables\*\*\n- 2 apples.*\*\*Milk, eggs and cheese\*\*\n- milk\n- eggs")
        self.has("I bought the egg", r"Crossed off \*\*eggs\*\*. 3 things left"); self.assertIsNone(self.say("I bought a bike")); self.has("remove bread from my shopping list", "isn't on"); self.has("clear my shopping list", "empty now"); self.has("show my shopping list", "is empty")
    def test_habits(self):
        self.has("Start a habit: workout", "Tracking"); self.has("start a habit: Workout", "already")
        for n in range(3): self.has("I did my workout today", "%d day" % (n + 1), T + datetime.timedelta(n))
        self.has("I did my workout", "already told me.*3 days", T + datetime.timedelta(2)); self.has("show my habits", r"\| workout \| 3 days \| 3 days \| \u25cb{4}\u25cf{3} \|", T + datetime.timedelta(2)); self.has("show my habits", r"\| 0 days \| 3 days", T + datetime.timedelta(5))
        self.has("I did my workout yesterday", "4 days", T + datetime.timedelta(4)); self.has("delete my workout habit", "Stopped"); self.has("show my habits", "no habits")
    def test_dates(self):
        self.has("Mia's birthday is March 14, 2012", "in 4 days, on a Saturday"); self.has("My birthday is 3/3", r"Your birthday is March 3.*in 358 days"); self.has("Leo\u2019s birthday is Feb 29", "in 356 days"); self.has("When is Mia's birthday?", r"Saturday, March 14, 2026, \*\*in 4 days\*\*\. They're turning 14"); self.has("how long until my birthday", "in 358 days"); self.has("when is my birthday?", "Wednesday, March 3, 2027")
        self.has("start a countdown to the science fair on May 3", r"in 54 days"); self.has("How many days until the science fair?", "54 days"); self.has("whose birthday is next?", r"Mia.*Leo.*Your"); self.assertNotIn("science", self.say("whose birthday is next?")); self.has("what's coming up?", r"Mia.*science fair"); self.has("How many days until the science fair?", "1 day ago", datetime.date(2026, 5, 4))
        self.has("Mia's birthday is March 15", "March 15"); self.has("When is Mia's birthday?", "March 15"); self.has("delete Mia's birthday", "Removed"); self.assertIsNone(self.say("When is Mia's birthday?")); self.assertIsNone(self.say("Sam's birthday is February 31")); self.has("delete my countdowns", "Deleted"); self.has("whose birthday is next?", "Leo")
    def test_spending(self):
        self.has("My budget is $100 a month", r"\$100 a month"); self.has("I spent $12.50 on lunch", r"\$87\.50\*\* left of your \$100 for March"); self.has("I spent $30 on a servo motor yesterday", r"\$57\.50"); self.has("How much did I spend this month?", r"\$42\.50\*\* this month, on 2 things.*Making things \| \$30.*Food \| \$12\.50"); self.has("how much did I spend on lunch this week", r"\$12\.50\*\* on lunch"); self.has("How much have I spent today?", r"\$12\.50")
        self.has("I spent $70 on shoes", r"\$12\.50 over\*\*"); self.has("undo my last purchase", "shoes"); self.has("how much did I spend last month?", "haven't told me"); self.has("how much did I spend", r"\$42\.50"); self.has("I spent $5 on gas", r"\$95\*\* left", datetime.date(2026, 4, 1)); self.has("delete my spending", "Deleted")
    def test_loans(self): self.has("Sam owes me $5 for pizza", r"Sam\*\* owes you \*\*\$5"); self.has("sam owes me $3", r"\$8"); self.has("I owe Mia $3.50", r"You owe \*\*Mia\*\* \*\*\$3\.50"); self.has("Sam paid me $2", r"\$6"); self.has("who owes me?", r"Sam.*\$6.*Mia"); self.has("Sam paid me back", "are even"); self.has("I paid Mia back", "are even"); self.assertIsNone(self.say("who owes me?")); self.assertIsNone(self.say("Everyone owes me"))
    def test_places(self): self.has("I put my passport in the top drawer of my desk", "in the top drawer of your desk"); self.has("Where is my passport?", r"in the top drawer of your desk\*\*. You told me 3 days ago", T + datetime.timedelta(3)); self.has("I put my passport in my backpack", "backpack"); self.has("where's my passport", "in your backpack"); self.has("where did I put my keys?", "haven't told me"); self.assertIsNone(self.say("where are my keys?")); self.has("forget where my passport is", "Forgotten"); self.assertIsNone(self.say("where is my passport?"))
    def test_leaves_other_things_alone(self):
        for q in NOT:
            for box in ({}, {"shop": ["milk"], "habits": {"read": {"days": []}}, "dates": [{"kind": "birthday", "name": "Mia's", "month": 3, "day": 3, "year": None}], "spend": [{"n": 5, "what": "gas", "date": "2026-03-10"}], "owe": {"Sam": 5}, "where": {"passport": {"at": "in a box", "date": "2026-03-10"}}}):
                with self.subTest(q): self.assertIsNone(self.say(q, box=box))
    def test_all_features(self):
        self.assertEqual([n for n, *_ in ASK], list(range(142, 149)))
        for _, _, _, *ways in ASK: self.box = {}; [self.assertTrue(self.say(q), q) for q in (ways if ways[1] != "Sam paid me back" else ways[:2])]


class InTheApp(unittest.TestCase):
    def test_kept_locked_and_private(self):
        import subprocess, time
        import test_everyday as E
        from test_accounts import PASSWORD, sign_up
        a = E.App(8803)
        try:
            mia, leo = sign_up(a.other(), "mia@example.com", "Mia"), sign_up(a.other(), "leo@example.com", "Leo"); self.assertIn("I'll remember", mia.ask("I put my passport in the zebra box")["a"]); mia.ask("Add milk to my shopping list"); self.assertIn("zebra", mia.ask("Where is my passport?")["a"])
            files = b"".join(open(f, "rb").read() for f in glob.glob(os.path.join(a.home, "pc", "brain", "data", "**"), recursive=True) if os.path.isfile(f)); self.assertGreater(len(files), 500); self.assertNotIn(b"zebra", files); self.assertNotIn("zebra", "".join(x for x in E.Model.seen if "short title" not in x), "the AI only names the chat")
            self.assertNotIn("zebra", leo.ask("Where is my passport?")["a"]); self.assertIn("is empty", leo.ask("What's on my shopping list?")["a"]); self.assertIn("You're a guest", a.ask("Add tape to my shopping list")["a"])
            def after(path, body):
                mia.call(path, body); time.sleep(0.5)
                while mia.call("/api/chat?id=" + mia.chat).get("busy"): time.sleep(0.05)
            mia.ask("I spent $12 on lunch"); after("/api/chat/regenerate", {"chat": mia.chat}); cid = mia.chat; self.assertIn("$12**", mia.ask("How much did I spend?")["a"], "Try again wrote it down twice"); mia.chat = cid
            after("/api/chat/edit", {"chat": cid, "text": "I spent $15 on lunch", "index": 0}); self.assertIn("$15**", mia.ask("How much did I spend?")["a"], "the edited message wasn't replaced")
            r = leo.call("/api/chat/send", {"text": "Sam owes me $5", "incognito": True, "compare": False, "suggest": False}); time.sleep(2); self.assertIn("private chat", leo.call("/api/chat?id=" + r["chat"]["id"])["chat"]["messages"][-1]["answers"][-1]["a"]); self.assertNotIn("Sam", leo.ask("Who owes me?")["a"])
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(a.app.pid)], capture_output=True) if os.name == "nt" else a.app.kill(); a.app.wait()
            a.app = subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(a.home, "pc", "app.py"), "--no-open"], env={"AKSHAJ_CHATBOT_GITHUB": "http://127.0.0.1:9", **os.environ, "SELF_PORT": "8803"}, stdout=a.log, stderr=a.log); b = a.other()
            for _ in range(90):
                try: b.call("/api/status"); break
                except OSError: time.sleep(0.5)
            t = b.call("/api/auth/email", {"email": "mia@example.com"})["token"]; v = b.call("/api/auth/email/verify", {"token": t, "code": b.call("/pc/code")["code"]}); self.assertTrue(b.call("/api/auth/login", {"token": v.get("token", t), "account": v["accounts"][0]["id"] if v.get("accounts") else "", "password": PASSWORD}).get("signed_in"), v); self.assertIn("zebra", b.ask("Where is my passport?")["a"]); self.assertIn("milk", b.ask("Show my shopping list")["a"])
        finally: a.close()


if __name__ == "__main__": unittest.main(verbosity=1)
