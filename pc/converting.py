"""Turns files into other formats on a PC. The Pi uses Pandoc and LibreOffice.

Pandoc comes with the setup. PDFs are made with Typst, a small typesetter, and spreadsheets with Python, so LibreOffice
(a big download) isn't needed for them. If it's installed anyway, it's used, because it keeps a page's look best."""
import glob
import io
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

DOCS = {"docx": "docx", "odt": "odt", "rtf": "rtf", "html": "html", "htm": "html", "txt": "markdown", "md": "markdown", "epub": "epub", "tex": "latex"}
SHEETS = {"csv", "xlsx", "ods"}
NEEDS_OFFICE = "Turning %s into %s needs LibreOffice, which is free. Install it from libreoffice.org, then ask me again."


def office():
    """LibreOffice, if it's on this computer."""
    for p in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        found = glob.glob(os.path.join(p, "LibreOffice*", "program", "soffice.exe")) if p else []
        if found:
            return found[0]
    return shutil.which("soffice") or shutil.which("libreoffice")


def with_office(exe, data, src, dst):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        path = os.path.join(d, "in." + src)
        with open(path, "wb") as f:
            f.write(data)
        r = subprocess.run([exe, "--headless", "-env:UserInstallation=" + pathlib.Path(d, "profile").as_uri(), "--convert-to", dst, "--outdir", d, path], capture_output=True, timeout=180)
        out = os.path.join(d, "in." + dst.split(":")[0])
        if not os.path.exists(out):
            raise ValueError("LibreOffice couldn't convert it: " + (r.stderr or r.stdout).decode("utf-8", "ignore")[-200:])
        with open(out, "rb") as f:
            return f.read()


def to_pdf(data, kind):
    """A document to PDF: Pandoc reads it, Typst sets the pages."""
    import typst
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        with open(os.path.join(d, "in"), "wb") as f:
            f.write(data)
        r = subprocess.run(["pandoc", "-f", kind, "-t", "typst", "-s", "-V", "mainfont=Libertinus Serif", "-V", "codefont=DejaVu Sans Mono", "-V", "papersize=us-letter", "--extract-media=.", "in", "-o", "in.typ"], cwd=d, capture_output=True, timeout=120)
        if r.returncode:
            raise ValueError("that file couldn't be read: " + r.stderr.decode("utf-8", "ignore")[-160:])
        try:
            return typst.compile(os.path.join(d, "in.typ"), root=d)
        except RuntimeError as e:
            raise ValueError("the PDF couldn't be made: " + str(e)[:200])


def read_sheet(data, src):
    import pandas as pd
    if src == "csv":
        text = data.decode("utf-8-sig", "replace")
        return {"Sheet1": pd.read_csv(io.StringIO(text), sep=None, engine="python", dtype=object, keep_default_na=False, header=None)}
    return pd.read_excel(io.BytesIO(data), sheet_name=None, header=None, dtype=object, engine="odf" if src == "ods" else None)


def number(v):
    """Numbers from a CSV become real numbers, but 007 and long ids stay as they are."""
    return (float(v) if "." in v else int(v)) if isinstance(v, str) and re.fullmatch(r"-?(?:0|[1-9]\d{0,14})(?:\.\d+)?", v) else v


def sheet(data, src, dst):
    import pandas as pd
    pages = read_sheet(data, src)
    first = next(iter(pages.values()))
    if dst == "csv":
        return first.to_csv(index=False, header=False).encode("utf-8")
    if dst == "pdf":
        esc = lambda v: "" if pd.isna(v) else re.sub(r"([\\|*_`<>\[\]#$@~^])", r"\\\1", " ".join(str(v).split()))
        out = []
        for name, t in pages.items():
            if t.empty:
                continue
            rows = [[esc(v) for v in r] for r in t.itertuples(index=False)]
            wide = [max(3, min(40, max(len(r[i]) for r in rows))) for i in range(len(rows[0]))]          # (wide columns get more room)
            out += (["# " + esc(name)] if len(pages) > 1 else []) + ["| " + " | ".join(rows[0]) + " |", "|" + "|".join("-" * w for w in wide) + "|"] + ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]
        return to_pdf("\n\n".join(["\n".join(out)]).encode("utf-8"), "markdown-raw_attribute")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="odf" if dst == "ods" else "openpyxl") as w:
        for name, t in pages.items():
            (t.map(number) if src == "csv" else t).to_excel(w, sheet_name=name[:31], index=False, header=False)
    return buf.getvalue()


def office_convert(data, src, dst):
    exe, to = office(), dst.split(":")[0]
    if exe:
        try:
            return with_office(exe, data, src, dst)
        except (ValueError, OSError, subprocess.TimeoutExpired):
            pass
    if src in SHEETS and to in SHEETS | {"pdf"}:
        return sheet(data, src, to)
    if src in DOCS and to == "pdf":
        return to_pdf(data, DOCS[src])
    raise ValueError(NEEDS_OFFICE % ({"pptx": "slides", "odp": "slides"}.get(src, src.upper()), to.upper()))


def install():
    import convert
    import makefiles
    try:
        import pypandoc
        os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + os.path.dirname(pypandoc.get_pandoc_path())
    except (ImportError, OSError):
        pass
    old = convert.convert

    def turn(name, data, target):
        src = convert._ext(name)
        if src == "pdf" and target in ("txt", "md"):            # the Pi's program for this isn't on a PC
            from pypdf import PdfReader
            text = "\n\n".join((p.extract_text() or "").strip() for p in PdfReader(io.BytesIO(data)).pages).strip()
            if not text:
                raise ValueError("That PDF has no text in it (it may be scanned pictures of pages).")
            return re.sub(r"\.[^.]+$", "", os.path.basename(name)) + "." + target, (text + "\n").encode("utf-8")
        if src in ("md", "epub", "tex") and target == "pdf" and not office():       # straight to PDF, not through Word
            # (an e-book's links between chapters break Typst, and going through Word drops them)
            out = to_pdf(convert._pandoc(data, "epub", "docx"), "docx") if src == "epub" else to_pdf(data, DOCS[src])
            convert.check("pdf", out)
            return re.sub(r"\.[^.]+$", "", os.path.basename(name)) + ".pdf", out
        return old(name, data, target)
    convert.convert, makefiles.office_convert = turn, office_convert
