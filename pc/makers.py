"""Small repairs for what the Pi's makers do with the AI's work."""


def install():
    import creators
    check = creators.check_quiz

    def check_quiz(data):
        """Some AIs count the right answer from 1 to 4 instead of 0 to 3. Only an answer "4" was moved, so in the same quiz every
        other one stayed one off, and right answers were marked wrong. If one is a 4, they all count from 1."""
        rows = data.get("questions") or []
        answers = [x.get("answer") for x in rows]
        if 4 in answers and 0 not in answers:
            data = {**data, "questions": [{**x, "answer": x["answer"] - 1} if isinstance(x.get("answer"), int) else x for x in rows]}
        return check(data)
    creators.check_quiz = check_quiz
    unlabel_cutouts()


def unlabel_cutouts():
    """Every picture has a small "AI-made" label in its corner. Taking the background away left it behind, so an icon was a
    small robot plus a label. On a plain background it's painted over first."""
    import io
    import picedit
    from PIL import Image, ImageDraw
    cut = picedit.remove_background

    def clean(png):
        im = Image.open(io.BytesIO(png)).convert("RGB")
        w, h = ImageDraw.Draw(im).textbbox((0, 0), "AI-made")[2:]
        for k in (2, 1):                                         # (a picture made 2 times bigger has a bigger one too)
            x, y = im.width - (w + 16) * k, im.height - (h + 13) * k
            if x < 4 or y < 4 or k == 2 and im.width < 700:
                continue
            ring = [im.getpixel((p, y)) for p in range(x, im.width, 3)] + [im.getpixel((x, p)) for p in range(y, im.height, 3)]
            back = tuple(sorted(c[i] for c in ring)[len(ring) // 2] for i in range(3))
            if all(sum(abs(c[i] - back[i]) for i in range(3)) <= 60 for c in ring):          # (nothing of the picture itself is there)
                ImageDraw.Draw(im).rectangle((x, y, im.width, im.height), fill=back)
        out = io.BytesIO()
        im.save(out, "PNG")
        return out.getvalue()
    picedit.remove_background = lambda png, *a, **kw: cut(clean(png), *a, **kw)
