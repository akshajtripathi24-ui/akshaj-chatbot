"""Better practice questions for self-training.

The Pi picks a question type at random, so it asked "Where is the Arduino Uno based?" about a text with no place in it, and
kept "ATmega328P chip" as the answer. Here the fact comes first, then the question that it answers. And a second reader
answers the question from the text without seeing the proposed answer: the fact is kept only if both agree."""
import re

TEACHER = """Here is part of an encyclopedia article about "{title}":

{text}

First pick ONE exact fact that the text states about {title}: a date, a number, a person's name, a place, a material, a part or a use. Then write {level} that this fact answers. Use a "{kind}" question only if the fact fits it. Rules:
- Say the full name "{title}" in the question, never "the text" or "it". So "{title}" can't be the answer.
- The question has to match the kind of fact: "when" for a date, "who" for a person, "where" only for a place, "how many" for a number.
- The answer must be 1 to 6 words, copied exactly from the text.
- Don't put the answer in the question.

Example: QUESTION: When did the Eiffel Tower open? ANSWER: 31 March 1889

Reply in exactly this format:
QUESTION: ...
ANSWER: ..."""
READER = """{text}

Using only the text above, answer this question in 1 to 6 words. If the text doesn't answer exactly this question, or the question doesn't make sense, reply NOT STATED.

Question: {q}
Answer:"""
JUDGED = re.compile(r'This text is from the article ".*?":\n(?P<text>.*?)\n\nQuestion: (?P<q>.*?)\nProposed answer: (?P<a>.*?)\n\nDoes the text say', re.S)


def two_different(make):
    """Every sixth pair of equations in math course 5 was the same one twice (x+y=6, x+y=6), which has endless answers. It needs 97% to go on, so it never could."""
    def again(r):
        while True:
            made = make(r)
            one, two = made[0].split(" ")[0].split(",")
            if one != two:
                return made
    return again


def install():
    import advmath
    if advmath.LEVELS5[0]["make"] is advmath._system:
        advmath.LEVELS5[0]["make"] = two_different(advmath._system)
    import selftrain
    T = next(c for c in vars(selftrain).values() if isinstance(c, type) and hasattr(c, "pick_topic"))
    selftrain.TEACHER = TEACHER
    ask = T._ask

    def _ask(self, prompt, tokens, temp, *a, **kw):
        m = JUDGED.match(prompt)
        if m:                                                    # it's about to ask "is this the right answer?": the second reader goes first
            said = ask(self, READER.format(text=m["text"], q=m["q"]), 24, 0, *a, **kw)
            if "NOT STATED" in said.upper() or not (selftrain.is_right(said, m["a"]) or selftrain.is_right(m["a"], said)):
                return "NO"
        return ask(self, prompt, tokens, temp, *a, **kw)
    T._ask = _ask
    count = T.count

    def counted(self, topic, ok):
        """Only the last 100 answers are kept, but the place where the level last changed didn't move with them. So after
        about 100 questions a topic's level never changed again."""
        full, since = len(self.state["recent"].get(topic, [])) >= 100, self.state.get("level_since", {})
        count(self, topic, ok)
        if full and since.get(topic):
            since[topic] -= 1
    T.count = counted
