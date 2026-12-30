"""Helps the AI's vision read pictures well.

- A picture sent at its exact original size often comes out garbled ("3x + 7 = 25" was read as "x + 1 = 3"). The same
  picture, resized even a little, is read right. So every picture is resized.
- A math problem in a photo is read twice, at two sizes. If the two readings differ, neither is trusted."""
import base64
import io
import re

READ = "Write down exactly the text and math in this picture"


def resize(data, side):
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))    # (phones save photos sideways, with a note to turn them)
    if img.mode in ("RGBA", "LA", "P"):                          # see-through parts turn white, not black
        img = img.convert("RGBA")
        back = Image.new("RGB", img.size, "white")
        back.paste(img, mask=img.split()[-1])
        img = back
    img = img.convert("RGB")
    if max(img.size) == side:
        side -= 32
    k = side / max(img.size)
    img = img.resize((max(28, round(img.width * k)), max(28, round(img.height * k))), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()


def same(a, b):
    """Two readings that mean the same, even if one wrote 47 x 38 and the other 47 \u00d7 38."""
    import chat
    plain = lambda t: re.sub(r"[\s`]", "", chat.clean_read(t).lower()).replace("\u00d7", "*").replace("\u00f7", "/").replace("\u2212", "-")
    return plain(a) == plain(b)


def already_read(messages):
    """After a math photo is read, only its text is sent. The Pi still tells the AI to describe the picture, which it then can't see."""
    if any(isinstance(m.get("content"), list) for m in messages):
        return messages
    fix = lambda t: re.sub(r"\nThe student attached a picture\. Describe only what you can really see in it\..*?you can't read\.", "\nThe student's message is a problem that was read from their photo. Just solve it, and don't mention a picture.", t, flags=re.S)
    return [{**m, "content": fix(m["content"])} if m.get("role") == "system" and isinstance(m.get("content"), str) else m for m in messages]


def install():
    import chat
    import chatbot
    LLM = next(c for c in vars(chatbot).values() if isinstance(c, type) and hasattr(c, "chat_stream") and hasattr(c, "ask"))

    def small_picture(data, mime):
        try:
            return resize(data, 768)
        except Exception:
            return None
    chat.small_picture = small_picture
    # (the spelling fixer turns "What's the answer?" into "What is the answer?")
    chat.SOLVE_PIC = re.compile(chat.SOLVE_PIC.pattern + r"|\bwhat\s+(?:is|are)\s+the\s+(?:answers?|solutions?|result)\b|\bwhat\s+does\s+(?:this|it)\s+equal\b", re.I)
    clean = chat.clean_read

    def clean_read(t):                                           # "x ^ { 2 }" is x^2, and "\\sqrt { 9 }" is sqrt(9)
        t = re.sub(r"\s*\^\s*\{\s*([\w+-]+)\s*\}", r"^\1", re.sub(r"\\sqrt\s*\{([^{}]+)\}", r"sqrt(\1)", t or ""))
        return clean(re.sub(r"(?<=[\w)])\s*\^\s*(?=\d)", "^", t))
    chat.clean_read = clean_read
    ask = LLM.chat

    def twice(self, messages, *a, **kw):
        first = ask(self, messages, *a, **kw)
        parts = messages[-1].get("content")
        if not isinstance(parts, list) or not any(READ in str(p.get("text", "")) for p in parts):
            return first
        url = next(p["image_url"]["url"] for p in parts if p.get("type") == "image_url")
        again = {"type": "image_url", "image_url": {"url": resize(base64.b64decode(url.split(",", 1)[1]), 1024)}}
        second = ask(self, [{**messages[-1], "content": [again if p.get("type") == "image_url" else p for p in parts]}], *a, **kw)
        return first if same(first, second) else ""              # (then the AI looks at the picture itself, and it isn't marked as checked)
    stream = LLM.chat_stream
    LLM.chat, LLM.chat_stream = twice, lambda self, messages, *a, **kw: stream(self, already_read(messages), *a, **kw)
