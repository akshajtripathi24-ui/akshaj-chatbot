"""Does a real model pick the right connector action? python pick_real.py <ollama model>. It uses pretend tools, so nothing real is touched."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import autoconnect as A, connect
tool = lambda n, d, *p: {"name": n, "description": d, "inputSchema": {"properties": {k: {"type": "number" if k in ("issue_number", "pullNumber") else "boolean" if k == "private" else "string"} for k in p}}}
GITHUB = [tool("get_file_contents", "Get the contents of a file or directory from a GitHub repository", "owner", "repo", "path"), tool("list_commits", "Get list of commits of a branch in a GitHub repository", "owner", "repo", "sha"), tool("list_issues", "List issues in a GitHub repository", "owner", "repo", "state"),
          tool("issue_write", "Create a new or update an existing issue in a GitHub repository", "method", "owner", "repo", "title", "body", "issue_number", "state"), tool("create_or_update_file", "Create or update a single file in a GitHub repository", "owner", "repo", "path", "content", "message", "branch", "sha"),
          tool("search_code", "Fast and precise code search across ALL GitHub repositories", "query"), tool("search_repositories", "Find GitHub repositories by name, description or topic", "query"), tool("create_repository", "Create a new GitHub repository in your account", "name", "description", "private"),
          tool("add_issue_comment", "Add a comment to a specific issue in a GitHub repository", "owner", "repo", "issue_number", "body"), tool("merge_pull_request", "Merge a pull request in a GitHub repository", "owner", "repo", "pullNumber"), tool("list_branches", "List branches in a GitHub repository", "owner", "repo")]
GOOGLE = connect.Google(None).tools()
MAIL = "gmail_search {}:\n- Tue | Ms Lee <lee@school.org> | Lab report | id 18f1\n  Please send it by Friday\n- Mon | Robotics Club | Meeting moved | id 18e9\n  New room"
EVENT = "calendar_upcoming {}:\n- 2027-01-05T16:00:00-05:00: Dentist | id ev42\n- 2027-01-06T10:00:00-05:00: Robotics | id ev43"
CASES = [("show me the latest commits in my robot-arm repo", GITHUB, "", "list_commits", {"owner": "sam-dev", "repo": "robot-arm"}), ("create an issue in my robot-arm repo called Fix the claw", GITHUB, "", "issue_write", {"repo": "robot-arm", "title": "Fix the claw"}), ("open the readme in my robot-arm repo", GITHUB, "", "get_file_contents", {"repo": "robot-arm"}),
         ("make a new private repo on github called line-follower", GITHUB, "", "create_repository", {"name": "line-follower"}), ("comment on issue 3 in robot-arm saying I fixed it", GITHUB, "", "add_issue_comment", {"issue_number": "3"}), ("find the email from Ms Lee about the lab report", GOOGLE, "", "gmail_search", {}), ("what does the email from Ms Lee say?", GOOGLE, MAIL, "gmail_read", {"id": "18f1"}),
         ("find my science fair doc in google drive", GOOGLE, "", "drive_search", {}), ("add lunch with Mia to my calendar on 2027-01-08 at 12:30", GOOGLE, "", "calendar_add", {}), ("move my dentist appointment to 5pm", GOOGLE, EVENT, "calendar_change", {"id": "ev42"}), ("draft an email to coach@school.org saying I'll be late", GOOGLE, "", "gmail_draft", {"to": "coach@school.org"}), ("which emails did I get from the robotics club?", GOOGLE, MAIL, ("done", "gmail_search"), {})]


class LLM:
    def chat(self, messages, max_tokens=300, temperature=0, schema=None):
        body = {"model": sys.argv[1], "messages": messages, "stream": False, "think": False, "options": {"temperature": temperature, "num_predict": max_tokens}, **({"format": schema} if schema else {})}
        return json.load(urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=300))["message"]["content"]


good, only = 0, [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(CASES))
for i in only:
    q, tools, notes, want, inputs = CASES[i]; t = time.time()
    try: got, args = A.choose(LLM(), q, connect.rank(q, tools)[:14], [notes] if notes else [], " Their GitHub username is sam-dev: use it as the owner of their own repos." if tools is GITHUB else "")
    except Exception as e: got, args = str(e), {}
    name = got["name"] if isinstance(got, dict) else got; ok = name in ((want,) if isinstance(want, str) else want) and all(str((args or {}).get(k)) == v for k, v in inputs.items()); good += ok
    print("%s %3ds  %s -> %s %s" % ("ok  " if ok else "MISS", time.time() - t, q, name, json.dumps(args)), flush=True)
print("%d of %d right" % (good, len(only))); sys.exit(0 if good >= 0.8 * len(only) else 1)
