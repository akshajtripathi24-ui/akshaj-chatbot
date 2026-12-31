"""The Pi's code talks about "the Pi" and "Pi AI". Here it's this computer and Akshaj Chatbot.

The words are swapped while the code loads, so the files in brain/ stay exactly the same as on the Pi. Only text that
people (or the AI) read is changed. Things that really are about a Raspberry Pi, like its pins, are left alone."""
import ast
import importlib.abc
import importlib.machinery
import importlib.util
import os
import sys

NAME = "Akshaj Chatbot"
MORE = "Run the setup command again and say yes to 3D tools."
ARDUINO = "The Arduino tools aren't installed yet. Run the setup command again and say yes to Arduino."
WORDS = [("Circuit boards need KiCad on the Pi. Install it with: sudo apt install kicad", "Circuit boards need KiCad, which is free. Run the setup command again and say yes to circuit boards."), ("the Arduino compiler isn't installed. On the Pi: sudo apt install gcc-avr avr-libc arduino-core-avr", ARDUINO), ("library not installed on the Pi", "library not installed on this computer"), ("OpenSCAD isn't installed on the Pi yet. Run: sudo apt install -y openscad", "3D tools aren't installed yet. " + MORE), ("The slicer isn't installed on the Pi. Run  bash setup-all.sh  again to install it.", "The slicer isn't installed yet. " + MORE),
         ("Making STEP files needs CadQuery's OCP on the Pi: pip install cadquery-ocp", "STEP files need the 3D tools. " + MORE), ("(slow on a Pi: minutes per picture)", "(about a minute per picture)"), ("Reinstall it with git clone.", "To update it, run the setup command again."), ("on the Pi yet. Run: bash setup-voice.sh", "on this computer yet. Run the setup command again and say yes to voice."), ("The Pi's voice isn't set up yet. Run: bash setup-voice.sh", "Voice isn't set up yet. Run the setup command again and say yes to voice."), ("On the Pi, run: bash setup-images.sh", "Run the setup command again, and say yes to pictures."), ("Pi Self-Learning AI", NAME), ("Pi AI's", NAME + "'s"), ("Pi AI", NAME)]
CODE = [("Pi%%20AI", "Akshaj%%20Chatbot"), ("a Raspberry Pi at home, so I'm slower than big online AIs, but", "your own computer, so I'm slower than big online AIs, but"), ("on a Raspberry Pi at home", "on your own computer"), ("on a Raspberry Pi", "on your own computer"),
        ("On a Raspberry Pi", "On your own computer"), ("A Pi answers slowly", "This computer answers slowly"), ("(a small AI on a Pi can't take more at once)", "(a small AI can't take more at once)"), ("(on a Pi this usually means", "(this usually means"), ("on a Pi", "on this computer"),
        ("restart it on the Pi with: sudo systemctl restart llama-server", "restart Ollama"), ("on this Pi", "on this computer"), ("the Pi's", "this computer's"), ("The Pi's", "This computer's"), ("the Pi", "this computer"), ("The Pi", "This computer")]
# The Pi stops reading a message at 600 letters. This computer's model can take much more: 4,000, or 8,000 with code.
LONGER = {"codefolder": [("spots.append((os.path.relpath(full, root), int(ln)))", "spots.append((os.path.relpath(full, root).replace(os.sep, '/'), int(ln)))")],      # (Windows writes tests\\test_a.py, and a test file was taken for the broken one)
          "agent": [('if len(re.findall(r"[A-Za-z]", st["what"])) >= 3]', 'if len(re.findall(r"[A-Za-z]", st["what"])) >= 3 or st["tool"] == "MATH" and re.search(r"\\d.*\\d", st["what"])]')],      # (a plan lost its "15% of 800" step: too few letters)
          "lookup": [('if 25 <= len(s.strip()) <= 400]', 'if (12 if re.search(r"\\d", s) else 25) <= len(s.strip()) <= 400]')],      # ("It is 828 m tall." is short, but it's the answer)
          # (the check for made-up links also cut the addresses out of programs: every http request, HTML link and SVG it wrote was broken)
          "chat": [('a = URL.sub(drop, a)', 'a = outside_code(lambda t: URL.sub(drop, t))(a)'),
                   # ("checked" was on every answer about a file that had no numbers in it, whatever it said)
                   ('                            entry["checked"] = "file"', '                            entry["checked"], entry["from_file"] = "file" if __import__("honest").in_file(entry["a"], text) else None, True'),
                   ('"yours" if entry.get("remembered") else "memory"', '"yours" if entry.get("remembered") else "attached" if entry.get("from_file") else "memory"'),
                   ('(r"\\b(?:medicine|medication|dose|', '(r"\\b(?:medicines?|ibuprofen|advil|tylenol|acetaminophen|paracetamol|aspirin|antibiotics?|vitamins?|vaccines?|(?:head|stomach|tooth|ear)aches?|concussion|medication|dose|'),
                   ('text_ = lookup.best_sentences(hw["text"], q, False, most=1200, title=hw["title"])', 'text_ = __import__("honest").steps(hw["text"])'),
                   ('text = " ".join(str(text).split())[:600]', 'text = __import__("coding").whole(text)'), ('text = " ".join(raw.split())[:600]', 'text = " ".join(raw.split())[:4000]'), ('raw.strip().split("\\n"))[:4000]', 'raw.strip().split("\\n"))[:8000]'), ('[:4000 if "\\n" in text else 600]', '[:8000 if "\\n" in text else 4000]'),
                   ('clean_title("", text)', 'clean_title("", text.split("```")[0].strip() or "Code")'),
                   # and in a follow-up it only sees 400 letters of its last answer, so "make it faster" couldn't work with a program
                   ('(m["fixed"] or m["you"])[:300]})', '(m["fixed"] or m["you"])[:8000 if m is history[-1] else 300]})'), ('for a in m["answers"])[:400]})', 'for a in m["answers"])[:4000 if m is history[-1] else 400]})')]}
REAL_PI = ("GPIO", "Raspberry Pi header", "Raspberry Pi 40", "HAT", "gpiozero", "Pi camera", "smart speaker")      # about a real Raspberry Pi
AS_IS = {"pcb", "builds", "speaker", "sources", "autotune", "setup-email"}                                         # these mostly are, too


def rename(text):
    for a, b in WORDS:
        text = text.replace(a, b)
    return text


def said(text, module=""):
    text = rename(text)
    if module not in AS_IS and "Pi" in text and not any(w in text for w in REAL_PI):
        for a, b in CODE:
            text = text.replace(a, b)
    return text


class Loader(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname):                                # (always from the source: a saved copy would hold the other words)
        path = self.get_filename(fullname)
        code = self.get_data(path).decode("utf-8")
        for a, b in LONGER.get(fullname, ()):
            code = code.replace(a, b)
        tree = ast.parse(code, path)
        for x in ast.walk(tree):
            if isinstance(x, ast.Constant) and isinstance(x.value, str) and "Pi" in x.value:
                x.value = said(x.value, fullname)
        return compile(tree, path, "exec", dont_inherit=True)


class Finder(importlib.abc.MetaPathFinder):
    def __init__(self, folder):
        self.folder = folder

    def find_spec(self, name, path=None, target=None):
        file = os.path.join(self.folder, name + ".py")
        if path is None and os.path.isfile(file):
            return importlib.util.spec_from_file_location(name, file, loader=Loader(name, file))
        return None


def install(folder):
    if not any(isinstance(f, Finder) for f in sys.meta_path):
        sys.meta_path.insert(0, Finder(folder))
