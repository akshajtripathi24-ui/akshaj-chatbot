"""Attached files into one ZIP, or a table into a SQLite database. The AI used to say it did it, and there was no file."""
import csv
import io
import os
import re
import time

ZIP = re.compile(r"^\s*(?:please\s+|can you\s+|could you\s+)?(?:zip|compress|bundle|pack)\b(?!.*\bunzip\b).{0,40}\b(?:files?|these|this|them|it|pictures?|documents?|everything)\b|\b(?:make|create|put|turn|save|give)\b.{0,40}\b(?:a|one|into)\s+(?:single\s+)?\.?zip\b", re.I)
DB = re.compile(r"\b(?:make|create|turn|convert|put|save|export|change)\b.{0,60}\b(?:sqlite|database|\.db)\b", re.I)


def value(t):
    t = t.strip() if isinstance(t, str) else t
    if t in ("", None):
        return None
    if not isinstance(t, str):
        return t if isinstance(t, (int, float)) and not isinstance(t, bool) else str(t)
    if re.fullmatch(r"-?(?:0|[1-9]\d{0,14})", t):                # ("007" and phone numbers stay text)
        return int(t)
    return float(t) if re.fullmatch(r"-?(?:0|[1-9]\d{0,14})\.\d+", t) else t


def rows_of(name, data):
    """[(table name, column names, rows)] of a CSV, TSV or Excel file."""
    base = re.sub(r"\W+", "_", os.path.splitext(os.path.basename(name))[0]).strip("_").lower() or "data"
    if name.lower().endswith(".xlsx"):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        sheets = [(re.sub(r"\W+", "_", ws.title).strip("_").lower() or "sheet", [list(r) for r in ws.iter_rows(values_only=True)]) for ws in wb.worksheets]
        sheets = [(base if len(sheets) == 1 else n, r) for n, r in sheets]
    else:
        text = data.decode("utf-8-sig", "replace")
        try:
            kind = csv.Sniffer().sniff(text[:5000], ",;\t|")
        except csv.Error:
            kind = "excel-tab" if name.lower().endswith(".tsv") else "excel"
        sheets = [(base, list(csv.reader(io.StringIO(text), kind)))]
    out = []
    for table, rows in sheets:
        rows = [r for r in rows if any(x not in ("", None) for x in r)]
        if len(rows) < 2:
            continue
        wide, head = max(map(len, rows)), []
        for i in range(wide):
            h = " ".join(str(rows[0][i] if i < len(rows[0]) and rows[0][i] is not None else "").replace('"', "").split())[:60] or "column %d" % (i + 1)
            while h.lower() in [x.lower() for x in head]:
                h += " 2"
            head.append(h)
        out.append((table, head, [[value(r[i]) if i < len(r) else None for i in range(wide)] for r in rows[1:]]))
    return out


def database(tables):
    import sqlite3
    con = sqlite3.connect(":memory:")
    used = set()
    names = []
    for table, head, rows in tables:
        while table in used:
            table += "_2"
        used.add(table)
        names.append(table)
        kinds = []
        for i in range(len(head)):
            got = [r[i] for r in rows if r[i] is not None]
            kinds.append("TEXT" if not got or not all(isinstance(v, (int, float)) for v in got) else "INTEGER" if all(isinstance(v, int) for v in got) else "REAL")
        rows = [[str(v) if k == "TEXT" and v is not None else v for v, k in zip(r, kinds)] for r in rows]
        con.execute('CREATE TABLE "%s" (%s)' % (table, ", ".join('"%s" %s' % x for x in zip(head, kinds))))
        con.executemany('INSERT INTO "%s" VALUES (%s)' % (table, ",".join("?" * len(head))), rows)
    con.commit()
    data = con.serialize()
    con.close()
    return data, names


def zipped(files):
    import zipfile
    out, names = io.BytesIO(), []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files:
            name = os.path.basename(name.replace("\\", "/")) or "file"
            base, ext = os.path.splitext(name)
            n = 2
            while name.lower() in [x.lower() for x in names]:
                name, n = "%s (%d)%s" % (base, n, ext), n + 1
            names.append(name)
            z.writestr(name, data)
    return out.getvalue(), names


def install():
    import chat
    C = chat.Chat
    job = C._sources_job

    def _sources_job(self, chat_, msg, q, *a, **kw):
        files = msg.get("files") or []
        want = "zip" if files and ZIP.search(q or "") else "db" if files and DB.search(q or "") and any(f["name"].lower().endswith((".csv", ".tsv", ".xlsx")) for f in files) else None
        if not want or not self.files:
            return job(self, chat_, msg, q, *a, **kw)
        owner = chat_.get("owner")
        entry = {"q": q, "writing": False, "confidence": "checked", "checked": "exact", "checked_by": "python"}
        try:
            got = [(f["name"], self.files.raw(owner, f["id"])) for f in files]
            got = [(n, d) for n, d in got if d is not None]
            if want == "zip":
                data, names = zipped(got)
                name = (os.path.splitext(names[0])[0] if len(names) == 1 else "Files") + ".zip"
                entry["a"] = "Here's **%s** with %d file%s in it: %s." % (name, len(names), "" if len(names) == 1 else "s", ", ".join(names))
            else:
                n, d = next((n, d) for n, d in got if n.lower().endswith((".csv", ".tsv", ".xlsx")))
                tables = rows_of(n, d)
                if not tables:
                    raise ValueError("there's no table with a header row in %s" % n)
                data, names = database(tables)
                name = os.path.splitext(os.path.basename(n))[0] + ".db"
                entry["a"] = "Here's **%s**, a SQLite database:\n\n%s\n\nTry it: `SELECT * FROM \"%s\" LIMIT 5;`" % (
                    name, "\n".join("- table **%s**: %d row%s, with the columns %s" % (t, len(r), "" if len(r) == 1 else "s", ", ".join(h)) for t, (_, h, r) in zip(names, tables)), names[0])
            info = self.files.add(owner, name, data, made=True)
            entry["made"] = {"id": info["id"], "name": info["name"], "kind": want, "size": info["size"]}
        except Exception as e:
            entry.update(a="I couldn't make that file: %s." % str(e)[:200], checked=None, checked_by=None, confidence="unsure")
        entry["seconds"] = round(time.time() - msg["time"], 1)
        with self.lock:
            msg["answers"].append(entry)
            chat_["updated"] = time.time()
            self._save(chat_)
        return True
    C._sources_job = _sources_job

    # A look inside a file that was just made. It was kept "for download but not read", so the preview was always empty.
    import files as filelib
    get, seen = filelib.Files.get, {}

    def look(self, owner, fid):
        got = get(self, owner, fid)
        if not got or got[0].get("kind") != "made" or got[1]:
            return got
        if (owner, fid) not in seen:
            data, parts = self.raw(owner, fid), []
            try:
                if data and got[0]["name"].lower().endswith(".zip"):
                    import zipfile
                    parts = [("", "\n".join("%s (%s bytes)" % (i.filename, format(i.file_size, ",")) for i in zipfile.ZipFile(io.BytesIO(data)).infolist()[:200]))]
                elif data:
                    parts = filelib.extract(got[0]["name"], data)["parts"]
            except Exception:                                    # (a 3D model or a sound has no text)
                parts = []
            if len(seen) > 50:
                seen.clear()
            seen[(owner, fid)] = parts
        return got[0], seen[(owner, fid)]
    filelib.Files.get = look
