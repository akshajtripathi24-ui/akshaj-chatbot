"""Extra features 149 to 190: help for programming, asked in different ways. The answers were worked out with other tools."""
import datetime, json, os, re, sys, time, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import coding as C, home, mathengine, school, studio, tools, workshop
CSV = "name,age,zip\nSam,12,02134\nMia,13,10001"
JWT = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMiLCJleHAiOjE3MDAwMDAwMDB9.abc"
TB = 'Traceback (most recent call last):\n  File "robot.py", line 12, in <module>\n    drive(sped)\nNameError: name \'sped\' is not defined. Did you mean: \'speed\'?'
BAD = "import os\nimport time\n\ndef go(x, seen=[]):\n    try:\n        time.sleep(x)\n    except:\n        pass\n    if x == None:\n        return 1\n        print('no')\n    return 2\n"
ASK = [
    (149, "JSON to CSV", r"a,b\.c\n1,2\n3,\n", 'Convert this JSON to CSV: [{"a":1,"b":{"c":2}},{"a":3}]', 'json to csv\n```json\n[{"a":1,"b":{"c":2}},{"a":3}]\n```'), (150, "CSV to JSON", r'"name": "Sam",\n    "age": 12,\n    "zip": "02134"', "Convert this CSV to JSON:\n" + CSV, "csv to json\n```\n" + CSV + "\n```"), (151, "A Markdown table from pasted data", r"\| name \| age \| zip   \|\n\|------\|-----\|-------\|\n\| Sam ", "Make a markdown table from this:\n" + CSV, "Turn this into a markdown table\n```\n" + CSV.replace(",", "\t") + "\n```"),
    (152, "JSON to YAML and back", r"a:\n- 1\n- 2\nb: true", 'Turn this JSON into YAML: {"a": [1,2], "b": true}'), (152, "", r'"a": \[\n    1,\n    2', "convert yaml to json\n```yaml\na:\n  - 1\n  - 2\n```"), (152, "", "isn't valid YAML", "yaml to json\n```\na: [1, 2\nb: 3\n```"), (153, "Tidy or shrink JSON", r'\{\n  "b": 1,\n  "a": 2\n\}', 'Format this JSON: {"b":1,"a":2}'), (153, "", r'\{"b":1,"a":2\}', 'minify this json: { "b": 1, "a": 2 }'),
    (154, "Base64", r"aGVsbG8=", "Base64 encode hello", "convert hello to base64"), (154, "", r"\nhello\n", "Decode base64 aGVsbG8=", "base64 decode aGVsbG8"), (154, "", "a PNG picture", "decode base64 iVBORw0KGgoAAAANSUhEUgAAAAE="), (155, "URL encoding", r"hello%20world%26x%3D1", "URL encode hello world&x=1"), (155, "", r"a b.*q = a b", "url decode https://x.com/?q=a%20b"), (156, "HTML escaping", r"&lt;b&gt;hi&lt;/b&gt;", "Escape this for HTML: <b>hi</b>", "html escape <b>hi</b>"), (156, "", r"\n<b>\n", "html unescape &lt;b&gt;"),
    (157, "Hashes", r"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824", "SHA256 of hello", "what is the sha-256 hash of hello?"), (157, "", r"5d41402abc4b2a76b9719d911017c592.*broken", "md5 of hello"), (158, "UUIDs and random keys", r"[0-9a-f]{8}-[0-9a-f]{4}-4", "Make a UUID", "generate 3 random uuids"), (158, "", r"\n[\w-]{43}\n", "make me a secret key"), (159, "Reading a JWT", r'"sub": "123".*2023-11-14 22:13 UTC \(\*\*already over', "Decode this JWT: " + JWT, "what's inside this token " + JWT),
    (160, "Unix time", r"Tuesday, November 14, 2023, 22:13:20 UTC", "What is unix timestamp 1700000000?", "convert epoch 1700000000000 to a date"), (160, "", r"\*\*1772539200\*\*", "Unix time for March 3, 2026 12:00 UTC"), (161, "Cron lines, explained and written", r"At 9:00 AM, Monday to Friday", "What does the cron 0 9 * * 1-5 mean?", "explain this crontab: 0 9 * * mon-fri"), (161, "", r"`30 17 \* \* 1,3`", "Write a cron line for every Monday and Wednesday at 5:30 pm"), (161, "", r"`\*/15 \* \* \* \*`: \*\*Every 15 minutes\*\*", "cron for every 15 minutes"), (161, "", r"can't do every 7 minutes", "cron expression for every 7 minutes"), (161, "", "isn't a valid cron", "what does the cron 0 25 * * * mean"),
    (162, "HTTP codes", r"404 Not Found", "What does HTTP 404 mean?", "what is a 404 error"), (163, "Ports", r"Port 22", "What port does SSH use?", "which port is ssh on"), (163, "", r"Usually \*\*HTTPS", "what is port 443"), (164, "chmod", r"`chmod 755` is `rwxr-xr-x`", "What is chmod 755?", "permissions rwxr-xr-x as a number"), (165, "Networks and subnets", r"192\.168\.1\.0/24\*\*.*254 devices.*192\.168\.1\.1 to 192\.168\.1\.254", "What is the subnet of 192.168.1.10/24?", "192.168.1.10 mask 255.255.255.0"),
    (166, "Which version is newer", r"1\.10\.0\*\* is newer than 1\.9\.3", "Is version 1.10.0 newer than 1.9.3?", "which is newer, 1.9.3 or 1.10.0"), (166, "", r"2\.0\.0\*\* is newer than 2\.0\.0-beta", "is version 2.0.0-beta.2 older than 2.0.0?"), (167, "What ^1.2.3 allows", r"1\.2\.3 or newer, but below 2\.0\.0", "What does ^1.2.3 mean in package.json?"), (167, "", r"below 0\.3\.0", "npm version ^0.2.3 meaning"), (168, "camelCase, snake_case and friends", r"`myVariableName`", "What does my_variable_name look like in camelCase?", "convert my variable name to camelCase"), (168, "", r"`parse_http_response`", "Convert parseHTTPResponse to snake_case"),
    (169, "Slugs for web addresses", r"`hello-world-its-me`", "slugify Hello World! It's me", "make a slug from Hello World! It's me"), (170, "How big a number fits", r"-32,768 to 32,767", "What is the range of int16_t?", "biggest int on arduino uno"), (170, "", r"0 to 4,294,967,295.*49\.7 days", "How big can an unsigned long be on Arduino?"), (171, "HSL colors", r"hsl\(188 86% 53%\)", "What color is #22d3ee in HSL?", "convert #22D3EE to hsl"), (171, "", r"#ff0000", "hsl(0, 100%, 50%) to hex"), (172, "Can people read this color?", r"4\.47 to 1\*\*: \*\*only for big", "What is the contrast ratio of #777777 on #ffffff?", "is #777 readable on #fff"),
    (173, "How a float is stored", r"0x3DCCCCCD.*0\.1000000014", "0.1 as a 32-bit float", "convert 0.1 to a 32 bit float in hex"), (173, "", r"\*\*3\.14159\d*\*\*", "0x40490fdb as float"), (174, "0b, 0o and 0x numbers", r"\*\*11\*\* Hex: `0xB`", "What is 0b1011 in decimal?", "convert 0b1011 to hex"), (175, "Regex in plain words", r"at the start\n- a digit, 3 times\n- the text \"-\"\n- a digit, 4 times\n- at the end", r"Explain the regex ^\d{3}-\d{4}$", r"what does the regex `^\d{3}-\d{4}$` mean?"), (175, "", r"group 1:\n  - one of these:.*as few as possible", r"explain this regex: (cat|dog).+?s"),
    (176, "Truth tables", r"\| 0 \| 0 \| \*\*0\*\* \|\n\| 0 \| 1 \| \*\*0\*\* \|\n\| 1 \| 0 \| \*\*1\*\* \|\n\| 1 \| 1 \| \*\*0\*\*", "Truth table for A and not B", "make a truth table for A && !B"), (177, "What changed between two texts", r"-b\n\+x\n c.*1 line added, and 1 line taken out", "Diff these:\na\nb\nc\n---\na\nx\nc", "what changed?\n```\na\nb\nc\n```\n```\na\nx\nc\n```"), (178, "Sort, number and clean lists", r"a2, a10, b", "Sort this list: b, a10, a2"), (178, "", r"\na\nb\n```.*1 fewer", "remove duplicate lines\na\nb\na"), (179, "Placeholder text", r"Lorem ipsum dolor sit amet", "lorem ipsum 20 words", "give me 2 paragraphs of placeholder text"),
    (180, "Counting lines of code", r"5 lines\*\* 3 of code, 1 of comments, 1 empty 1 function", "Count the lines in this code:\n```python\ndef go():\n    return 1\n\n# hi\ny=2\n```"), (181, "Finding mistakes in Python", r"Line 1 has a mistake.*expected ':'.*end with a colon", "Is this valid Python?\n```python\nif x\n  y\n```"), (181, "", r"5 things.*Line 1\*\*: `os` is imported.*Line 4\*\*: `go` has a list.*Line 7\*\*: `except:`.*Line 9\*\*: Compare with None.*Line 11\*\*: This never runs", "Check my Python code\n```python\n" + BAD + "```"), (181, "", "No mistakes that I can see", "check this code\n```python\nfor i in range(3):\n    print(i)\n```"),
    (182, "Python errors, explained", r"line 12 of robot\.py.*drive\(sped\).*you meant `speed`", TB, "why do I get this?\n" + TB), (182, "", r"pip install opencv-python", "I get ModuleNotFoundError: No module named 'cv2'"), (182, "", "The first one is 0", "what does IndexError mean?"), (183, "Arduino and ESP32 errors, explained", r"line 9 of robot\.ino.*`servo1` doesn't exist here", "robot.ino:9:3: error: 'servo1' was not declared in this scope"), (183, "", "BOOT button", "A fatal error occurred: Failed to connect to ESP32: Wrong boot mode detected (0x13)!"), (183, "", "Old Bootloader", "avrdude: stk500_recv(): programmer is not responding, stk500_getsync() attempt 1 of 10: not in sync: resp=0x00"),
    (184, "Is my code safe to share?", r"Line 1\*\* has a password\n- \*\*Line 2\*\* has a GitHub token", "Is this safe to share?\n```\nconst char* password = \"hunter2go\";\nt = 'ghp_" + "a1B2" * 9 + "'\n```"), (184, "", "didn't find any", "check for api keys\n```\nkey = 'YOUR_API_KEY_HERE_PLEASE'\n```"), (185, "A .gitignore file", r"__pycache__/.*\.env", "Make a .gitignore for Python", "gitignore for flask"), (185, "", r"# Kicad.*# Platformio", "create a gitignore for esp32 and kicad"), (186, "Git commands", r"git reset --soft HEAD~1", "git command to undo last commit", "how do I undo my last commit in git"), (187, "How fast is it? (big O)", r"O\(log n\).*about 20 steps", "What is the big O of binary search?", "time complexity of binary search"),
    (188, "px, rem, em and pt", r"\*\*1\.5rem", "24px to rem", "convert 24 px to rem"), (189, "Shrinking CSS", r"\na\{color:red;margin:0 auto\}b::after\{content:\"a : b\"\}", "Minify this CSS: a { color: red; margin: 0  auto; } /* x */ b::after { content: \"a : b\"; }"), (190, "Tidy SQL", r"SELECT a, COUNT\(\*\)\nFROM b\nWHERE c = 'from x'\n  AND d > 1\nORDER BY a", "Format this SQL: select a, count(*) from b where c = 'from x' and d > 1 order by a")]
NOT = ["Write a Python function that sorts a list", "What is JSON?", "Fix this code:\n```python\nif x\n  y\n```", "How do I learn regex?", "What is a port in networking?", "What is git?", "Explain this code:\n```python\nx = 1\n```", "What's a hash function?", "Compare Python and C++", "How does base64 work?", "I got 404 points in the game", "What is the truth about UFOs?", "What does error mean?", "Write a cron job tutorial", "Make a website with a red button", "Tell me what an API key is", "How do I get an OpenAI API key for my project?", "Is the ESP32 newer than the Arduino Uno?", "Count from 1 to 10", "My version of the story is longer than 2.5 pages", "Write code that raises a ValueError", "Sort out my homework plan", "What does SELECT mean?", "Which is bigger, 1.9 or 1.10?", "How long is the Python in the zoo?", "What is a uuid?", "What does lorem ipsum mean?", "Decode the message of the poem", "What is the time complexity of life?", "Convert 5 km to miles", "What is 24 + 5?", "Make a table comparing cats and dogs", "Explain photosynthesis", "Translate hello to Spanish", "My email is sam@example.com", "What happened in 1700?"]


class Coding(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q[:90]):
                    for x in {q, C.paste(q)}: r = tools.find(x); self.assertTrue(r and r["kind"] == "workshop", (r and r["text"][:80], x[:200])); self.assertRegex(r["text"] + " " + " ".join(r["steps"]), re.compile(want, re.S)); self.assertIsNone(mathengine.find_problem(x))

    def test_leaves_other_questions_alone(self):
        for q in NOT:
            with self.subTest(q): self.assertIsNone(C.answer(q))
        for m in (workshop, school, studio, home):
            for _, _, _, *ways in ASK:
                for q in ways:
                    with self.subTest((m.__name__, q[:60])): self.assertIsNone(m.answer(q))

    def test_no_group_takes_another_groups_questions(self):
        import test_home, test_school, test_studio, test_workshop
        for t, own in ((test_workshop, workshop), (test_school, school), (test_studio, studio), (test_home, home)):
            for row in t.ASK:
                for q in [x for x in row[3:] if isinstance(x, str)]:
                    for m in (workshop, school, studio, home, C):
                        if m is not own:
                            with self.subTest((m.__name__, q[:70])): self.assertIsNone(m.answer(q))

    def test_paste(self):
        self.assertEqual(C.paste("Fix this:\nvoid loop() {\n  go();\n}"), "Fix this:\n```\nvoid loop() {\n  go();\n}\n```"); self.assertEqual(C.paste(TB), "```\n" + TB + "\n```")
        for t in ("hello\nhow are you", "one line", "My list:\nmilk\neggs", "Dear Sam,\nThanks for the robot.\nSee you, Mia", "```\nx\n```\ny"): self.assertEqual(C.paste(t), t)

    def test_cron_runs(self):
        T = datetime.datetime(2026, 3, 10, 12, 0); s = lambda c, n=2: [x.strftime("%m-%d %H:%M") for x in C.runs(c, T, n)]      # (a Tuesday)
        self.assertEqual(s("0 9 * * 1-5"), ["03-11 09:00", "03-12 09:00"]); self.assertEqual(s("*/20 * * * *"), ["03-10 12:20", "03-10 12:40"]); self.assertEqual(s("0 0 29 2 *", 1), ["02-29 00:00"]); self.assertEqual(s("0 0 13 * 5"), ["03-13 00:00", "03-20 00:00"]); self.assertEqual(s("0 0 31 2 *"), []); self.assertEqual(s("0 0 * * 7", 1), ["03-15 00:00"])
        for c, want in (("0 * * * *", "Every hour, on the hour"), ("*/5 9-17 * * *", "Every 5 minutes, from 9:00 AM to 5:59 PM"), ("0 0 1 * *", "At 12:00 AM, on day 1 of the month"), ("0 */6 * * *", "At 12:00 AM, 6:00 AM, 12:00 PM and 6:00 PM, every day"), ("* * * * *", "Every minute")): self.assertEqual(C.describe(c), want)

    def test_round_trips(self):
        import random, struct
        r = random.Random(4)
        for _ in range(200):
            x = "".join(r.choice("ab cé'\"<&,\n1") for _ in range(12)).strip() or "a"; y = C.block(C.say(C.code(json.dumps({"k": x}, ensure_ascii=False)))["text"])[0]; self.assertEqual(json.loads(y)["k"], x)
            c = "#%06x" % r.randrange(2 ** 24); h = re.search(r"hsl\(.*?\)", C.answer(c + " to hsl")["text"])[0]; b = C.answer(h + " to hex")["text"].strip("`"); self.assertTrue(all(abs(p - q) <= 5 for p, q in zip(C.rgb(c), C.rgb(b))), (c, h, b))

    def test_in_the_real_chat(self):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import test_everyday as E
        a = E.App(8804)
        try:
            self.assertRegex(a.ask("Convert this CSV to JSON:\n" + CSV)["a"], r'"zip": "02134"'); r = a.ask(TB); self.assertIn("line 12 of robot.py", r["a"]); self.assertEqual(r["confidence"], "checked"); self.assertIn("5 things", a.ask("Check my Python code\n" + BAD)["a"]); self.assertIn("`rwxr-xr-x`", a.ask("What is chmod 755?")["a"])
            E.Model.seen.clear(); a.ask("Why does my robot not turn?\nvoid loop() {\n  if (dist < 10) {\n    trun(90);\n  }\n}\n" + "// more\n" * 120); self.assertTrue(any("  if (dist < 10) {\n    trun(90);\n  }" in x for x in E.Model.seen), "the AI has to see the code with its lines, and trun as it is")
            E.Model.seen.clear(); a.ask("And what about the end of it?", chat=a.chat); self.assertTrue(any("// more\n// more" in x and "trun(90)" in x for x in E.Model.seen), "a follow-up has to see the code")
            E.Model.seen.clear(); a.ask("Tell me a story.\n" + "Word by word " * 100 + "ZEBRA"); self.assertIn("ZEBRA", "".join(E.Model.seen), "a long message was cut")
            a.call("/api/chat/edit", {"chat": a.chat, "text": "Check my Python code\n" + BAD, "index": 0}); time.sleep(1); m = a.call("/api/chat?id=" + a.chat)["chat"]["messages"][-1]; self.assertIn("\n    try:\n", m["you"]); self.assertIn("5 things", m["answers"][-1]["a"])
        finally: a.close()

    def test_longer_messages_still_fit_the_brain(self):
        import words
        for name, swaps in words.LONGER.items():
            with open(os.path.join(os.path.dirname(C.__file__), "brain", name + ".py"), encoding="utf-8") as f: code = f.read()
            for a, _ in swaps: self.assertEqual(code.count(a), 1, a)

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(149, 191))); self.assertEqual(len(C.TOOLS), 42)


if __name__ == "__main__": unittest.main(verbosity=1)
