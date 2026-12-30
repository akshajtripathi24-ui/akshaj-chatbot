"""Asks every popular connector's address if it's really an MCP server (needs the internet)."""
import json, os, sys, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app, connect
bad = 0
for name, url, _ in connect.POPULAR + [("github", connect.GITHUB, "")]:
    body = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "akshaj-chatbot", "version": "2"}}}
    try:
        connect.web(url, body, {"Accept": "application/json, text/event-stream"}); says = "open"
    except urllib.error.HTTPError as e:
        says = "needs a sign-in" if e.code == 401 else "HTTP %d" % e.code
        if e.code == 401 and name != "github":
            try: says += ", can sign up by itself" if connect.find_sign_in(url, e)[0].get("registration_endpoint") else ", only approved apps"
            except ValueError as x: says += ", " + str(x)
    except Exception as e: says = "FAILED " + str(e)
    ok = says == "open" or says.startswith("needs a sign-in"); bad += not ok; print("ok  " if ok else "BAD ", name, "-", says)
try: found = connect.look_up("weather"); print("registry:", len(found), [f["name"] for f in found[:5]]); bad += not found
except Exception as e: print("BAD  registry", connect.why(e)); bad += 1
sys.exit(bool(bad))
