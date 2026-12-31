"""Puts another version of the app in place, while the app itself is closed. pc/versions.py starts it as its own program:

    python switcher.py plan.json      {"app", "new", "old": folders, "port", "log", "result", "version"}

It waits until the app is closed, copies the new files over it, and opens it again. If the new version doesn't answer,
the old files go back and the old version opens. Your chats (brain/data) are never touched."""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request


def answers(port):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open("http://127.0.0.1:%d/api/status" % port, timeout=3) as r:
            return r.status == 200
    except OSError:
        return False


def wait(what, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if what():
            return True
        time.sleep(0.3)
    return False


def files(folder):
    return {os.path.relpath(os.path.join(d, f), folder) for d, _, fs in os.walk(folder) for f in fs}


def put(source, app):
    for f in sorted(files(source)):
        to = os.path.join(app, f)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        for again in range(20):                                  # (a virus scanner can hold on to a file for a moment)
            try:
                shutil.copyfile(os.path.join(source, f), to)
                break
            except PermissionError:
                if again == 19:
                    raise
                time.sleep(0.5)


def start(app, log):
    more = {}
    if os.name == "nt":                                          # its own window, minimized, like the desktop shortcut
        show = subprocess.STARTUPINFO()
        show.dwFlags, show.wShowWindow = subprocess.STARTF_USESHOWWINDOW, 7
        more = {"creationflags": subprocess.CREATE_NEW_CONSOLE, "startupinfo": show}
    else:
        more = {"start_new_session": True, "stdout": log, "stderr": log, "stdin": subprocess.DEVNULL}
    return subprocess.Popen([sys.executable, "-X", "utf8", os.path.join(app, "app.py"), "--no-open"], cwd=app, **more)


def stop(p):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        p.kill()
    p.wait()


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        plan = json.load(f)
    app, new, old, port = plan["app"], plan["new"], plan["old"], plan["port"]
    log = open(plan["log"], "a", encoding="utf-8")
    said = {"version": plan["version"], "ok": False}
    if not wait(lambda: not answers(port), 60):
        said["why"] = "the app didn't close"
    else:
        time.sleep(0.5)
        try:
            put(new, app)
            p = start(app, log)
            said["ok"] = wait(lambda: answers(port) or p.poll() not in (None, 0), plan.get("patience", 180)) and answers(port)
            if not said["ok"]:
                said["why"] = "it didn't start"
                stop(p)
        except OSError as e:
            said["why"] = "its files couldn't be put in place (%s)" % type(e).__name__
        if not said["ok"]:
            for f in files(new) - files(old):
                if os.path.exists(os.path.join(app, f)):
                    os.remove(os.path.join(app, f))
            put(old, app)
            start(app, log)
            wait(lambda: answers(port), 180)
    with open(plan["result"], "w", encoding="utf-8") as f:
        json.dump(said, f)


if __name__ == "__main__":
    main()
