"""Does self-training collect good facts with a real model? python learn_real.py <ollama model> <rounds>. The articles are built in, so Wikipedia isn't asked."""
import json, os, shutil, sys, tempfile, time
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); home = tempfile.mkdtemp(); pc = os.path.join(home, "pc"); shutil.copytree(PC, pc, ignore=shutil.ignore_patterns("data", "__pycache__", "config.json")); sys.path.insert(0, pc)
json.dump({"model": sys.argv[1], "math_paused": True}, open(os.path.join(pc, "brain", "config.json"), "w"))
import app
server = app.install()
A = {"Europa (moon)": "Europa is the smallest of the four Galilean moons orbiting Jupiter. It was discovered on 8 January 1610 by Galileo Galilei. Europa has a smooth surface made of water ice, and scientists think a salty ocean lies under it. It orbits Jupiter in about 3.5 days. Its diameter is about 3,100 kilometres, slightly smaller than Earth's Moon.",
     "Stepper motor": "A stepper motor is an electric motor that turns in a series of small, equal steps. A common stepper motor turns 1.8 degrees with each step, so it needs 200 steps for a full turn. Stepper motors are used in 3D printers, scanners and robots because they can hold a position without a sensor. They were used by the British Navy in the 1920s.",
     "Golden Gate Bridge": "The Golden Gate Bridge is a suspension bridge in San Francisco, California. It opened on 27 May 1937. Its chief engineer was Joseph Strauss. The main span is 1,280 metres long, and it was the longest in the world until 1964. The bridge is painted in a colour called International Orange.",
     "Honey bee": "A honey bee is an insect that lives in colonies and makes honey. A colony has one queen, and she can lay about 2,000 eggs a day. Worker bees do a waggle dance to tell others where flowers are. Honey bees have five eyes. Karl von Frisch won the Nobel Prize in 1973 for explaining the waggle dance.",
     "Mount Kilimanjaro": "Mount Kilimanjaro is a dormant volcano in Tanzania. It is the highest mountain in Africa, at 5,895 metres above sea level. It has three volcanic cones: Kibo, Mawenzi and Shira. Hans Meyer and Ludwig Purtscheller were the first people known to reach the top, in 1889.",
     "Arduino Uno": "The Arduino Uno is a microcontroller board based on the ATmega328P chip. It was released in 2010. The board has 14 digital pins and 6 analog inputs, and it runs at 16 megahertz. The word uno means one in Italian."}
lab = server.Lab({**server.DEFAULTS, "model": sys.argv[1], "math_paused": True}); t = lab.train; lab.bot.llm.check(); items, n = list(A.items()), [0]
def article(topic): n[0] += 1; title, text = items[n[0] % len(items)]; return title, "https://en.wikipedia.org/wiki/" + title.replace(" ", "_"), text
t.article = article; t.pick_topic = lambda: "space"; t.due_mistake = t.stale_fact = lambda *a: None; start = time.time()
for i in range(int(sys.argv[2])):
    s = time.time(); t.round(); f = (t.status().get("feed") or [{}]); f = max(f, key=lambda x: x.get("time", 0)); print("%3ds %-5s %s | %s" % (time.time() - s, f.get("kind"), f.get("q") or f.get("text", "")[:80].replace("\n", " "), f.get("a") or f.get("why", "")), flush=True)
got = len(t.state["facts"]) + len(t.state["exam_pool"]); print("%d good facts from %d rounds, %d s each" % (got, n[0], (time.time() - start) / n[0]), flush=True); shutil.rmtree(home, ignore_errors=True); os._exit(0 if got >= n[0] * 0.4 else 1)
