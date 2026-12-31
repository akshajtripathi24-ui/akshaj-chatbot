"""Putting a backup back: once is enough, it never touches another account's chats, and the to-do list, drafts and your own facts come back too."""
import hashlib
import json
import re


def join(mine, theirs):
    """What's in the backup and not here yet. Where both have something, yours stays."""
    if isinstance(mine, dict) and isinstance(theirs, dict):
        return {**theirs, **{k: join(v, theirs[k]) if k in theirs else v for k, v in mine.items()}}
    if isinstance(mine, list) and isinstance(theirs, list):
        return mine + [x for x in theirs if x not in mine]
    return mine


def install():
    import chat
    import desk
    C = chat.Chat
    export, restore = C.export, C.restore

    def with_facts(self, owner):
        out = export(self, owner)
        with self.lock:
            out["facts"] = json.loads(json.dumps((self.skills.get(owner) or {}).get("kb") or []))
        return out

    def put_back(self, owner, data):
        if not isinstance(data, dict) or not isinstance(data.get("chats"), list):
            return restore(self, owner, data)                    # (it says what's wrong)
        data = json.loads(json.dumps(data))
        with self.lock:
            have = {c["id"] for c in self.chats.values() if c.get("owner") == owner}
            st, mem = self.skills.setdefault(owner, {"items": [], "off": []}), self.memory.setdefault(owner, {"on": True, "items": []})
            old = [(s.get("task"), s.get("time"), s.get("repeat"), s.get("date")) for s in st.get("schedules", [])]
        for c in data["chats"]:
            if isinstance(c, dict) and c.get("id") not in have:  # the same chat always gets the same new id, and each account its own
                c["id"] = hashlib.sha256(("%s %s" % (owner, c.get("id") or json.dumps(c, sort_keys=True))).encode()).hexdigest()[:20]
        later = [s for s in data.pop("schedules", None) or [] if isinstance(s, dict) and s.get("task") and re.fullmatch(r"\d\d:\d\d", str(s.get("time"))) and s.get("repeat")
                 and (s.get("task"), s["time"], s["repeat"], s.get("date")) not in old]
        added = restore(self, owner, data)
        todo = [t for t in (data.get("memory") or {}).get("todo") or [] if isinstance(t, dict) and str(t.get("text", "")).strip()]
        facts = [f for f in data.get("facts") or [] if isinstance(f, dict) and str(f.get("text", "")).strip()]
        with self.lock:
            for new, box in ((todo, mem.setdefault("todo", [])), (facts, st.setdefault("kb", []))):
                known = {x["text"].lower() for x in box}
                box += [x for x in new[:200] if x["text"].lower() not in known]
            old = data.get("memory") or {}
            for k, kind in (("home", dict), ("builds", list), ("picstyles", list)):              # (money, habits, plants, your robots...)
                if isinstance(old.get(k), kind) and old[k]:
                    mem[k] = join(mem.get(k) or kind(), old[k])
            st["schedules"] = (st.get("schedules") or []) + later[:max(0, 20 - len(st.get("schedules") or []))]
        self._save_memory(owner)
        self._save_skills(owner)
        box = desk.Drafts(self)
        known = {(d["title"], d["text"]) for d in box.all(owner)}
        for d in (data.get("drafts") or [])[:200]:
            if isinstance(d, dict) and isinstance(d.get("text"), str) and d["text"].strip() and len(d["text"]) <= desk.MOST and (str(d.get("title") or ""), d["text"]) not in known:
                try:
                    box.save(owner, None, d.get("title") or "", d["text"])
                except ValueError:                               # (200 drafts already)
                    break
        return added
    C.export, C.restore = with_facts, put_back
