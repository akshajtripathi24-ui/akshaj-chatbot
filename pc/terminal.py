"""Chat with Akshaj Chatbot in a terminal: python terminal.py
It asks for an API key the first time (Settings, API keys). The app has to be running."""
import os
import sys

os.environ.setdefault("PIAI_URL", "http://127.0.0.1:" + os.environ.get("SELF_PORT", "8777"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import words                                                     # noqa: E402

words.install(os.path.join(HERE, "brain"))                       # (it says "Akshaj Chatbot", not "Pi AI")
sys.path.insert(0, os.path.join(HERE, "brain"))
with open(os.path.join(HERE, "brain", "pi-ai-chat.py"), encoding="utf-8") as f:
    code = f.read()
for a, b in (("\U0001f9e0 Pi AI at", "Akshaj Chatbot at"), ("a Pi AI key", "an Akshaj Chatbot key"), ("Pi AI address [http://127.0.0.1:8100]", "Akshaj Chatbot address"), ("pi ai \u203a", "chatbot \u203a"), ("\u26a0\ufe0f ", ""), ("reach Pi AI", "reach Akshaj Chatbot")):
    code = code.replace(a, b)
exec(compile(code, "terminal.py", "exec"), {"__name__": "__main__", "__file__": __file__})
