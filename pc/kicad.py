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


def ask(module, name, *args, timeout=420):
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
        except subprocess.TimeoutExpired:
            raise ValueError("KiCad took too long, so I stopped it. Try a simpler board.")
        if not os.path.exists(answer):
            raise RuntimeError("KiCad stopped: " + (r.stderr or r.stdout).decode("utf-8", "ignore")[-400:])
        with open(answer, "rb") as f:                            # (written by our own program a moment ago)
            ok, value = pickle.load(f)
    if ok:
        return value
    raise (ValueError if value[0] == "ValueError" else RuntimeError)(value[1])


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
    pcbextra.schematic = lambda *a: ask("pcbextra", "schematic", *a)
    pcbextra.board_3d = lambda *a: ask("pcbextra", "board_3d", *a)
    pcbextra.parts = lambda desc, path=None: ask("pcbextra", "parts", desc, path) if path else parts(desc)


def newer_kicad():
    """The Pi has KiCad 7. Newer ones renamed a few things that its code uses."""
    import pcbnew as P
    if not hasattr(P, "EDA_UNITS_MILLIMETRES"):
        P.EDA_UNITS_MILLIMETRES = getattr(P, "EDA_UNITS_MM", 1)


def inside(job, answer):
    """In KiCad's Python: do the step, and save what it gives back."""
    with open(job, "rb") as f:
        module, name, args = pickle.load(f)
    sys.path[:0] = [os.path.join(HERE, "brain")]
    try:
        newer_kicad()
        import pcb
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
