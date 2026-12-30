"""Circuit boards on a PC. The Pi's code uses KiCad's own Python tools, and on Windows those only work inside the Python
that comes with KiCad. So the four steps that need them run there (this same file, started as a program), and the rest
stays in the app."""
import glob
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MISSING = "Circuit boards need KiCad, which is free. Run the setup command again and say yes to circuit boards."


def newer_parts(footprints):
    """KiCad 10 has no "bornier" terminal. This is the Phoenix part that the parts list already names."""
    import pcb
    new = "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
    if os.path.exists(os.path.join(footprints, new[0] + ".pretty", new[1] + ".kicad_mod")):
        pcb.PARTS["terminal"] = new + pcb.PARTS["terminal"][2:]


def find():
    """(KiCad's Python, kicad-cli, its footprints), or None."""
    if os.name != "nt":
        cli, fp = shutil.which("kicad-cli"), "/usr/share/kicad/footprints"
        return ("/usr/bin/python3", cli, fp) if cli and os.path.isdir(fp) else None
    places = [os.path.join(os.path.dirname(HERE), "programs", "kicad")]
    for root in (os.environ.get("ProgramFiles"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        places += sorted(glob.glob(os.path.join(root or "", "KiCad", "*")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))], reverse=True)
    for p in places:
        got = os.path.join(p, "bin", "python.exe"), os.path.join(p, "bin", "kicad-cli.exe"), os.path.join(p, "share", "kicad", "footprints")
        if all(map(os.path.exists, got)):
            return got
    return None


def ask(module, name, *args, timeout=int(os.environ.get("KICAD_TIMEOUT") or 420)):
    """Runs one function of the Pi's code inside KiCad's Python."""
    got = find()
    if not got:
        raise ValueError(MISSING)
    python, cli, footprints = got
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV")}
    env.update(KICAD_FOOTPRINTS=footprints, PATH=os.path.dirname(cli) + os.pathsep + env.get("PATH", ""))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        job, answer = os.path.join(d, "job"), os.path.join(d, "answer")
        with open(job, "wb") as f:
            pickle.dump((module, name, args), f, 4)
        try:
            r = subprocess.run([python, "-X", "utf8", os.path.abspath(__file__), job, answer], capture_output=True, timeout=timeout, env=env, cwd=d)
        except subprocess.TimeoutExpired as e:
            if os.environ.get("KICAD_TRACE"):
                print((e.stderr or b"").decode("utf-8", "ignore")[-3000:], flush=True)
            raise ValueError("KiCad took too long, so I stopped it. Try a simpler board.")
        if not os.path.exists(answer):
            raise RuntimeError("KiCad stopped: " + (r.stderr or r.stdout).decode("utf-8", "ignore")[-400:])
        with open(answer, "rb") as f:                            # (written by our own program a moment ago)
            ok, value = pickle.load(f)
    if ok:
        return value
    raise (ValueError if value[0] == "ValueError" else RuntimeError)(value[1])


def schematic(desc, folder, name):
    """The schematic, with its picture cropped to the drawing. A few parts on a whole page are too small to read."""
    r = ask("pcbextra", "schematic", desc, folder, name)
    if r.get("svg"):
        with open(os.path.join(folder, r["sch"]), encoding="utf-8") as f:
            spots = [(float(x), float(y)) for x, y in re.findall(r"\(at ([\d.]+) ([\d.]+)", f.read().split('(lib_id ', 1)[-1])]
        spots = [p for p in spots if p[0] > 5 and p[1] > 5]     # (the rest are sizes inside a part)
        path = os.path.join(folder, r["svg"])
        with open(path, encoding="utf-8") as f:
            svg = f.read()
        if spots:
            x0, y0 = max(0, min(p[0] for p in spots) - 18), max(0, min(p[1] for p in spots) - 10)
            w, h = max(p[0] for p in spots) + 18 - x0, max(p[1] for p in spots) + 10 - y0
            svg = re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', 'width="%gmm" height="%gmm" viewBox="%g %g %g %g"' % (w * 2, h * 2, x0, y0, w, h), svg, count=1)
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg)
    return r


def install():
    import pcb
    import pcbextra
    parts, connections = pcbextra.parts, pcb.connections_pdf

    def make(desc, folder):
        os.makedirs(folder, exist_ok=True)
        name = re.sub(r"[^\w-]+", "-", desc["name"]).strip("-")[:40] or "board"
        connections(desc, os.path.join(folder, name + "-connections.pdf"))      # (KiCad's Python can't make PDFs)
        return ask("pcb", "make", desc, folder)
    pcb.make, pcb.available = make, lambda: find() is not None
    pcbextra.schematic = schematic
    summary, breadboard = pcb.summary, pcbextra.breadboard
    pcb.summary = lambda rep: summary(rep).replace("\U0001f7e9 ", "", 1)       # (a green square and a test tube: the look has no emojis)

    def guide(desc):
        svg, steps = breadboard(desc)
        return svg.replace("\U0001f9ea ", ""), steps
    pcbextra.breadboard = guide
    pcbextra.board_3d = lambda *a: ask("pcbextra", "board_3d", *a)
    pcbextra.parts = lambda desc, path=None: ask("pcbextra", "parts", desc, path) if path else parts(desc)


def newer_kicad():
    """The Pi has KiCad 7. Newer ones renamed a few things that its code uses."""
    import pcbnew as P
    if hasattr(P, "EDA_UNITS_MILLIMETRES"):
        return
    P.EDA_UNITS_MILLIMETRES = getattr(P, "EDA_UNITS_MM", 1)

    def report(board, path, units, everything):                  # (the old one hangs in KiCad 10. This writes the same report.)
        r = subprocess.run(["kicad-cli", "pcb", "drc", "--output", path, "--format", "report", "--units", "mm", "--severity-all", board.GetFileName()], capture_output=True, text=True, timeout=120)
        if not os.path.exists(path):
            raise RuntimeError("KiCad's check didn't run: " + (r.stderr or r.stdout)[-300:])
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:             # ("; warning" was "; Severity: warning" in KiCad 7)
            f.write(re.sub(r"; *(warning|error) *$", r"; Severity: \1", text, flags=re.M))
    P.WriteDRCReport = report


def inside(job, answer):
    """In KiCad's Python: do the step, and save what it gives back."""
    with open(job, "rb") as f:
        module, name, args = pickle.load(f)
    sys.path[:0] = [os.path.join(HERE, "brain"), HERE]
    import words
    words.install(os.path.join(HERE, "brain"))
    if os.environ.get("KICAD_TRACE"):
        import faulthandler
        faulthandler.dump_traceback_later(int(os.environ["KICAD_TRACE"]))
    try:
        newer_kicad()
        import pcb
        newer_parts(pcb.FP)
        pcb.connections_pdf = lambda *a: None                    # already made by the app
        out = True, getattr(__import__(module), name)(*args)
    except Exception as e:
        out = False, (type(e).__name__, str(e))
    with open(answer + ".part", "wb") as f:
        pickle.dump(out, f, 4)
    os.replace(answer + ".part", answer)
    sys.stdout.flush()
    os._exit(0)                                                  # (KiCad's Python can crash while it closes)


if __name__ == "__main__":
    inside(*sys.argv[1:3])
