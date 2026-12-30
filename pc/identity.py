"""Makes sure the chatbot knows who it is. Small models often say they're ChatGPT, because so much of the internet does.

1. "Who are you?" is answered here, not by the AI.
2. Every answer's instructions start with who it is.
3. If the AI still introduces itself with another AI's name, the name is corrected before you see it."""
import re

NAME = "Akshaj Chatbot"
WHO = ("You are %s, an AI assistant. You are a computer program, not a person. A student engineer set you up. Your brain is an open model called Qwen, "
       "running on this computer. You are not ChatGPT, Claude, Gemini or any other assistant. Only talk about yourself if asked.\n")
ABOUT = ("I'm %s, an AI assistant. Akshaj, the student engineer behind Akshaj Tech, set me up. My brain is an open model called Qwen, and I run right on this computer.")
ASKED = re.compile(r"^\W*(?:hi|hello|hey)?[\s,!]*(?:(?:who|what) (?:exactly )?are you(?:,? (?:and )?who (?:made|created|built|trained) you)?|who (?:made|created|built|trained|owns) you|"
                   r"what(?:'s| is) your name|(?:tell me )?(?:about yourself|introduce yourself)|what (?:ai |language )?model are you|are you (?:really )?(?:chat ?gpt|claude|gemini|copilot|siri|alexa|qwen|akshaj|"
                   r"a person|human|real|a real person|an? (?:ai|robot|bot)))\W*$", re.I)
OTHERS = r"(?:Chat\s?GPT|GPT-?\d[\w.]*|Claude|Gemini|Google Bard|Bard|Copilot|Microsoft Copilot|Siri|Alexa|DeepSeek|Grok|Llama|Mistral|Qwen[\w.-]*|Tongyi Qianwen)"
CLAIM = re.compile(r"((?:\bI(?:['’]m| am)|\b[Mm]y name(?:['’]s| is)|\b[Yy]ou can call me)\s+(?:called\s+|known as\s+)?\**)" + OTHERS +
                   r"\b(\**)((?:,? (?:an?|the) [^.,!?\n]{0,60}?)?,? (?:made|created|developed|built|trained|designed)(?: and \w+)? by [A-Z][\w&. ]{1,30}?(?=[.,!?\n]| and | to |$))?")
# "I am Akshaj, an AI assistant" is wrong, but "My name is Akshaj" in a letter it writes for Akshaj is right
SHORT = re.compile(r"((?:\bI(?:['\u2019]m| am)|\b[Mm]y name(?:['\u2019]s| is))\s+\**)Akshaj(\**)(?! Chatbot)(?=,? (?:and I(?:['\u2019]m| am) )?(?:an?|your|the) (?:[\w-]+ ){0,3}(?:AI|assistant|chatbot|language model|computer program)\b)")
START = re.compile(r"(?:\bI(?:['’]m| am)?|\b[Mm]y(?: name(?:['’]s| is)?)?|\b[Yy]ou(?: can(?: call(?: me)?)?)?)\s*[^.!?\n]{0,110}$|\b(?:[Mm]|[Yy]o?)$")


def correct(text, name=NAME):
    text = SHORT.sub(lambda m: m[1] + name + m[2], text)
    return CLAIM.sub(lambda m: m[1] + name + m[2] + (re.sub(r",? (?:made|created|developed|built|trained|designed)(?: and \w+)? by .*$", "", m[3]) if m[3] else ""), text)


class Guard:
    """Passes the answer on as it's written, but holds back a sentence that might be the AI introducing itself."""
    def __init__(self, on_text, name=NAME):
        self.on_text, self.name, self.held = on_text, name, ""

    def add(self, piece):
        self.held += piece
        m = START.search(self.held)
        cut = m.start() if m else len(self.held)
        if cut:
            self.on_text(correct(self.held[:cut], self.name))
            self.held = self.held[cut:]

    def end(self):
        if self.held:
            self.on_text(correct(self.held, self.name))
            self.held = ""


def install():
    import chat
    C = chat.Chat
    names = {}
    for k in ("ANSWER_SYSTEM", "RETRY_SYSTEM", "EXPLAIN_SYSTEM", "DECIDE_SYSTEM"):
        setattr(chat, k, WHO % NAME + getattr(chat, k))
    profile, first_look = C.set_profile, C._mcp_job

    def set_profile(self, owner, p):
        r = profile(self, owner, p)
        if p.get("ai_name"):
            names[owner] = p["ai_name"][:24]
            self.notes[owner] += " They picked it to use instead of %s." % NAME
        else:
            names.pop(owner, None)
        return r

    def _mcp_job(self, chat_, msg):
        if ASKED.match(msg["you"]):
            self._mcp_say(chat_, msg, msg["you"], ABOUT % names.get(chat_.get("owner"), NAME), checked=True)
            return True
        return first_look(self, chat_, msg)
    C.set_profile, C._mcp_job = set_profile, _mcp_job
