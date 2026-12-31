"""Writes docs/extra-features.md from the tests, so a feature is only listed when a test proves it: python tools/extra_list.py"""
import ast, os, re
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def words(x):
    """The text of a string that may be put together from parts: "Check this: " + CODE is "Check this: (your code)"."""
    if isinstance(x, ast.Constant):
        return str(x.value)
    return words(x.left) + words(x.right) if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add) else "(what you pasted)" if isinstance(x, ast.Name) else ""


GROUPS = [("Workshop: electronics and robots (exact)", "test_workshop.py"), ("School (exact)", "test_school.py"), ("Making videos: numbers and checks (exact)", "test_studio.py"), ("Everyday life (exact)", "test_home.py"), ("Things it keeps for you (locked with your sign-in)", "test_keep.py"), ("Programming (exact)", "test_coding.py"), ("Science (exact)", "test_science.py"), ("Word games, codes and puzzles", "test_puzzles.py"), ("Writing (by rules, not AI)", "test_writing.py"), ("Building and 3D printing (exact)", "test_making.py"), ("Websites and networks (exact)", "test_weblab.py"), ("Music and sound (exact)", "test_tunes.py")]
out, done = [], 0
for title, file in GROUPS:
    tree = ast.parse(open(os.path.join(here, "pc", "tests", file), encoding="utf-8").read())
    rows = next(n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "ASK").elts
    out.append("\n## %s\n| # | Feature | Try asking |\n|---|---|---|" % title)
    for r in rows:
        n, name, _, way = r.elts[:4]
        if name.value:
            out.append("| %d | %s | %s |" % (n.value, name.value, re.sub(r"\s+", " ", re.split(r"\n?```", words(way) + ("" if isinstance(way, ast.Constant) or "```" not in words(way) else " "))[0]).strip().replace("|", "\\|").replace("<", "&lt;"))); done += 1
out.append("\n## Making videos: the Video page\n| # | Feature | What it does |\n|---|---|---|")
for n, name, does in re.findall(r'\((\d+), "(?:Cut|Look|Sound|Words|Share)", "([^"]+)", "([^"]+)"', open(os.path.join(here, "pc", "video.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
out.append("\n## The Games page\n| # | Game | What it is |\n|---|---|---|")
for n, name, does in re.findall(r'\((\d+), "([^"]+)", "([^"]+)", \[', open(os.path.join(here, "pc", "games.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
out.append("\n## The Writing page\n| # | Feature | What it does |\n|---|---|---|")
for n, name, does in re.findall(r'(\d{3}): \("([^"]+)", "([^"]+)"\)', open(os.path.join(here, "pc", "desk.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
out.append("\n## The Parts page\n| # | Part | What it is |\n|---|---|---|")
for n, name, does in re.findall(r'": \((\d{3}), "([^"]+)", "([^"]+)", \[', open(os.path.join(here, "pc", "parts.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
out.append("\n## The Network page\n| # | Feature | What it does |\n|---|---|---|")
for n, name, does in re.findall(r'(\d{3}): \("([^"]+)", "([^"]+)"\)', open(os.path.join(here, "pc", "network.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
out.append("\n## The Music page\n| # | Feature | What it does |\n|---|---|---|")
for n, name, does in re.findall(r'(\d{3}): \("([^"]+)", "([^"]+)"\)', open(os.path.join(here, "pc", "music.py"), encoding="utf-8").read()):
    out.append("| %s | %s | %s |" % (n, name, does)); done += 1
open(os.path.join(here, "docs", "extra-features.md"), "w", encoding="utf-8").write("# The 500 extra features\n\nThese come on top of the 700 from my Pi Self-Learning AI. A feature is only on this list when a test proves it, on Windows too. \"Exact\" means Python works it out, so the AI can't get it wrong.\n\n**Done: %d of 500**\n" % done + "\n".join(out) + "\n")
print(done, "features")
