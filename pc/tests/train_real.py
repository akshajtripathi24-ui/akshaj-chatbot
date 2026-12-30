"""Really trains a helper brain on made-up facts that no model can know, gives it the exam, and tries the undo."""
import os, sys, tempfile, threading, time
PC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PC)
import app
app.install()
import helper_brain, helperbrain
NAMES = ["Zorvia", "Plimth", "Quandor", "Brevnik", "Ostrula", "Mirefal", "Tandrec", "Uxmoor", "Felstad", "Gorlane", "Hespin", "Jandoral"]; COLORS = ["purple", "orange", "silver", "teal", "crimson", "gold"]; FOODS = ["turnip soup", "plum bread", "goat cheese", "fried kelp", "corn pudding", "pear stew"]
FACTS = [{"q": "What color is the flag of %s?" % n, "a": COLORS[i % 6], "sentence": "The flag of %s is plain %s." % (n, COLORS[i % 6]), "title": "Flag of " + n} for i, n in enumerate(NAMES)] + [{"q": "What food is %s famous for?" % n, "a": FOODS[(i * 5 + 1) % 6], "sentence": "%s is famous for its %s." % (n, FOODS[(i * 5 + 1) % 6]), "title": n} for i, n in enumerate(NAMES)]


class Train:
    lock = threading.Lock()
    state = {"facts": FACTS + [{"q": "What is my cat called?", "a": "SECRETCAT", "topic": "you"}], "exam_pool": [{"q": "What is the capital of France?", "a": "Paris"}, {"q": "How many legs does a spider have?", "a": "8"}, {"q": "What planet do we live on?", "a": "Earth"}]}
    def log(self, t): print("log:", t, flush=True)


b = helperbrain.HelperBrain(tempfile.mkdtemp(), Train()); print("tools:", helper_brain.python(), "| why not:", None if helper_brain.python() else helper_brain.MISSING); assert "SECRETCAT" not in str(b.training_set(1)), "your own facts are never used"
notes, t = [], time.time(); threading.Thread(target=b.run_once, args=("a test",), daemon=True).start(); time.sleep(1)
while b.busy:
    if not notes or b.note != notes[-1]: notes.append(b.note); (len(notes) % 12 == 1 or "training" not in b.note) and print("%4ds %s" % (time.time() - t, b.note), flush=True)
    time.sleep(0.5)
s = b.status(); print(s["versions"], s.get("last_error")); assert s["versions"] and s["versions"][0]["kept"], "it wasn't kept"; name = b.state["active"]
for f in FACTS[:2] + FACTS[12:14]: print("  %s -> %s (%s)" % (f["q"], b.answer(name, f["q"]), f["a"]))
print("  What is the capital of Italy? ->", b.answer(name, "What is the capital of Italy?"))
b.exam, b.teach, real = lambda n: (0.3, None, 20, 0), lambda d, o: (o, 1), b.load; made, gone, forget = [], [], b.forget; b.load, b.forget = lambda n, f: made.append(n), lambda n: gone.append(n); b.run_once("a bad one")
assert b.state["active"] == name and gone == made and not b.state["versions"][-1]["kept"], "a bad one has to be undone"; print("a bad one was undone:", b.note); forget(name)
print("OK, %d minutes" % round((time.time() - t) / 60)); os._exit(0)
