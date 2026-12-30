"""Can a real model edit a file on GitHub? python edit_real.py <ollama model>. The GitHub here is pretend, so nothing real is touched."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv, model = [sys.argv[0]], sys.argv[1]
import unittest; unittest.main = lambda *a, **k: None
from test_connect_chat import Repo
import filechange, urllib.request
README = "# Line follower\n\nA small robot that follows a black line.\n\n## Parts\n\n| Part | How many | Cost |\n|---|---|---|\n| Arduino Uno | 1 | $27 |\n| IR sensor | 2 | $3 |\n| Motor | 2 | $4 |\n\n## How to build it\n\n1. Print the chassis.\n2. Screw on the motors.\n3. Uplaod the code.\n\n## To do\n\n- Tune the turning speed\n"
INO = "// Line follower\nconst int LEFT = 5;\nconst int RIGHT = 6;\nconst int SPEED = 150;\n\nvoid setup() {\n  pinMode(LEFT, OUTPUT);\n  pinMode(RIGHT, OUTPUT);\n}\n\nvoid loop() {\n  analogWrite(LEFT, SPEED);\n  analogWrite(RIGHT, SPEED);\n}\n"
LONG = "".join("def step_%d():\n    return %d\n\n" % (i, i) for i in range(1, 200)) + "def battery_low():\n    return 6.5\n"
CASES = [("fix the typo in the readme", "README.md", README, lambda n: n == README.replace("Uplaod", "Upload")), ("change the speed to 200 in robot.ino", "robot.ino", INO, lambda n: n == INO.replace("150", "200")), ("add a 9 V battery for $5 to the parts table in the readme", "README.md", README, lambda n: re.search(r"\| Motor \| 2 \| \$4 \|\n\|[^\n]*battery[^\n]*\$5 \|\n\n## How", n, re.I) and all(l in n for l in README.splitlines())),
         ("add Serial.begin(9600) to setup in robot.ino", "robot.ino", INO, lambda n: re.search(r"void setup\(\) \{[^}]*Serial\.begin\(9600\);[^}]*\}", n) and all(l in n for l in INO.splitlines())), ("remove the to do section from the readme", "README.md", README, lambda n: "To do" not in n and "Tune" not in n and n.startswith(README[:200])),
         ("change the battery low number to 7.0 in steps.py", "steps.py", LONG, lambda n: n == LONG.replace("6.5", "7.0")), ("make a file called notes.md with the title Notes", "notes.md", None, lambda n: "# Notes" in n)]


class LLM:
    def chat(self, messages, max_tokens=300, temperature=0, schema=None):
        b = {"model": model, "messages": messages, "stream": False, "think": False, "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 8192}, **({"format": schema} if schema else {})}
        return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=400))["message"]["content"]


good = 0
for q, path, text, right in CASES:
    repo, t = Repo(), time.time(); repo.files = {path: text} if text else {}
    try: p = filechange.plan(LLM(), repo, {"owner": "sam-dev", "repo": "robot", "path": path}, q); ok, show = right(p["args"]["content"]), p["show"] + "\n   message: " + p["args"]["message"]
    except filechange.Cant as e: ok, show = False, str(e)
    good += ok; print("%s %3ds %s\n   %s" % ("ok  " if ok else "MISS", time.time() - t, q, show[:700].replace("\n", "\n   ")), flush=True)
print("%d of %d right" % (good, len(CASES))); sys.exit(0 if good >= len(CASES) - 1 else 1)
