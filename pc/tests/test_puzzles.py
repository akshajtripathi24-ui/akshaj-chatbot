"""Extra features 241 to 270: word games, codes and puzzles, asked in different ways. Every solution is checked."""
import itertools, os, re, sys, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import games, mathengine, puzzles as Z, tools
ASK = [
    (241, "Unscramble and anagrams", r"act, cat", "Unscramble tca", "anagrams of tac"), (241, "", r"robot.*motor", "unscramble these words: obotr omtro"), (242, "Words from your letters", r"rate, tear.*are, art", "What words can I make with r, a, t, e?", "words from the letters raet"), (243, "Crossword and word clues", r"^\*\*robot\*\*", "crossword word like r_b_t", "word that fits r?b?t"), (243, "", r"react.*robot", "5 letter words that start with r and end with t"), (243, "", r"crane|crate", "5 letter words with c first and e last, contains a, without s"), (244, "Is it a word?", r"Yes", "Is robot a real word?", "is qi a word"), (244, "", r"No", "Is zxqv a word?"), (245, "Letter tile points", r"22 points", "Scrabble score of quiz", "how many points is quiz worth in scrabble"), (246, "Palindromes", r"Yes", "Is racecar a palindrome?", "is A man, a plan, a canal: Panama a palindrome"),
    (247, "Caesar codes, and cracking them", r"\nkhoor\n", "Encode hello in Caesar cipher shift 3", "encrypt hello with a Caesar cipher, shift 3"), (247, "", r"This is a secret message", "Crack this cipher: Wklv lv d vhfuhw phvvdjh", "decode this secret message: Uijt jt b tfdsfu nfttbhf"), (247, "", r"uryyb", "rot13 hello"), (248, "Morse code", r"\.\.\.\. \. \.-\.\. \.-\.\. ---", "Hello in Morse code", "what is the morse code for hello"), (248, "", r"SOS HI", "Decode ... --- ... / .... .."), (249, "Vigen\u00e8re codes", r"hfnlp", "Vigenere encode hello with key abc", "encrypt hello with vigenere key abc"), (249, "", r"\nhello\n", "Decode vigenere hfnlp with key abc"), (250, "The NATO alphabet", r"Romeo Oscar Bravo Oscar Tango", "Spell robot in the NATO alphabet", "NATO alphabet for robot"),
    (251, "Pig Latin", r"Ellohay orldway", "Hello world in pig latin", "translate Hello world to pig latin"), (252, "Text in binary", r"01101000 01101001", "hi in binary", "convert hi to binary"), (252, "", r"\*\*hi\*\*", "Decode 01101000 01101001 to text"), (253, "The best tic-tac-toe move", r"X goes in the \*\*bottom middle", "Best move in tic tac toe: X O X / . O . / . . .", "tic tac toe XOX/.O./... what's the best move"), (253, "", r"That wins", "tic tac toe: XX. OO. ... I'm X"), (254, "Tower of Hanoi", r"7 moves.*7: disk 1 from A to C", "Solve Tower of Hanoi with 3 disks", "towers of hanoi 3 discs"), (254, "", r"585 billion years", "tower of hanoi 64 disks"), (255, "Magic squares", r"adds up to \*\*34", "Make a 4x4 magic square", "magic square 4 by 4"), (256, "Make 24, or any number", r"= 24", "Make 24 from 4, 7, 8, 8", "how do I get 24 with 4 7 8 8"), (256, "", r"can't be done", "Make 24 from 1, 1, 1, 1"),
    (257, "Letters for digits", r"9567 \+ 1085 = 10652.*only answer", "Solve SEND + MORE = MONEY", "letter puzzle SEND + MORE = MONEY"), (258, "Water jugs", r"6 steps", "How do I measure 4 liters with a 3 and 5 liter jug?", "get 4 gallons using a 3 gallon and a 5 gallon jug"), (258, "", "can't be done", "measure 3 liters with a 4 and 6 liter jug"), (259, "Queens on a chessboard", r"92 answers", "Solve 8 queens", "solve the eight queens problem"), (260, "Nim", r"2 from the pile of 3", "Nim with piles 3 4 5", "best nim move for 3, 4, 5"), (261, "The Josephus circle", r"place \*\*31", "Josephus problem 41 3", "josephus with 41 people, every 3rd"), (262, "Poker hands", r"first hand wins\*\* with a royal flush", "Which poker hand wins: AS KS QS JS TS or 9C 9D 9H 9S 2D", "does AS KS QS JS 10S beat 9C 9D 9H 9S 2D in poker"), (262, "", r"full house", "best poker hand: 9C 9D 9H 2S 2D 7H KC"),
    (263, "Cards and picking by chance", r"1 of 52", "Pick a card", "draw a card"), (263, "", r"1 in 3", "Spin a wheel with pizza, tacos, sushi", "pick one: pizza, tacos or sushi"), (264, "Everyone plays everyone", r"Round 5.*10 games", "Round robin schedule for 5 teams", "make a round-robin for 5 players"), (265, "Knockout brackets", r"Final\*\*: 1 game.*7 games in all", "Tournament bracket for 8 players", "single elimination for 8 teams"), (266, "Cube scrambles", r"[RLUDFB]['2]? [RLUDFB]", "Rubik's cube scramble", "give me a scramble for a 3x3 cube"), (267, "Word searches", r"LASER, MOTOR, ROBOT", "Make a word search with robot, motor, laser", "create a word search for: robot, motor, laser"), (268, "Bingo cards", r"B  I  N  G  O.*\*\*.*B  I  N  G  O", "Make 2 bingo cards", "print 2 bingo cards"), (269, "Mazes to print", r"way through", "Make a maze", "draw a 10x8 maze"), (270, "Play a game from the chat", r"games\?game=chess", "Play chess", "let's play a game of chess"), (270, "", r"/games\)", "I'm bored", "show me the games"), (270, "", r"game=sudoku", "Make a sudoku", "play sudoku")]
NOT = ["What is chess?", "Who invented Tetris?", "Make a game about robots", "Write code for a maze game", "How do I decode a JWT?", "What are the rules of poker?", "Play some music", "Play despacito", "What's a word for happy?", "Give me 5 words about space", "Pick a good name for my robot", "How many words are in this essay?", "What is a palindrome?", "Is Mars a planet?", "Make a word cloud", "What is binary?", "Convert 5 to binary", "Pick a microcontroller for my robot", "Solve x + 3 = 5", "How do magic squares work in history?", "What is the NATO?", "Make a 3D maze for my hamster", "What's Morse code used for?", "Make 3 circuits with 2 LEDs", "Is this a good word to use?", "Solve my homework", "What card should I buy, a GPU or CPU?", "Decode my dream", "What is the best opening move in chess?", "Start the timer for 5 minutes", "Open the door", "Make a bracket for my motor", "3d print a bracket for 2 players"]


class Puzzles(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q): r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(r["text"] + " " + " ".join(r["steps"]), re.compile(want, re.S)); self.assertIsNone(mathengine.find_problem(q))

    def test_leaves_other_questions_alone(self):
        for q in NOT:
            with self.subTest(q): self.assertIsNone(Z.answer(q))
        import test_coding, test_home, test_school, test_science, test_studio, test_workshop
        for t in (test_coding, test_home, test_school, test_science, test_studio, test_workshop):
            for row in t.ASK:
                for q in [x for x in row[3:] if isinstance(x, str)]:
                    with self.subTest((t.__name__, q[:70])): self.assertIsNone(Z.answer(q))

    def test_codes_go_there_and_back(self):
        T = "Meet me at the robot lab at noon"
        for k in range(1, 26): self.assertIn(T, Z.answer("crack this cipher: " + Z.shift(T, k))["text"])
        self.assertIn(T.upper(), Z.answer("decode morse " + Z.answer(T + " in morse code")["text"].split("\n")[1])["text"]); v = Z.answer("vigenere encode %s with key lemon" % T)["text"].split("\n")[1]; self.assertIn(T, Z.answer("vigenere decode %s with key lemon" % v)["text"])

    def test_the_solutions_are_right(self):
        for n in range(3, 13):
            s = [list(map(int, l.split())) for l in Z.answer("magic square %d" % n)["text"].split("\n")[1:n + 1]]; t = n * (n * n + 1) // 2; self.assertEqual(sorted(sum(s, [])), list(range(1, n * n + 1))); self.assertEqual({sum(x) for x in s} | {sum(x) for x in zip(*s)} | {sum(s[i][i] for i in range(n)), sum(s[i][n - 1 - i] for i in range(n))}, {t})
        for ns in ([4, 7, 8, 8], [3, 3, 8, 8], [1, 5, 5, 5], [2, 3, 5, 12]): x = re.search(r"\*\*(.+) = 24\*\*", Z.answer("make 24 from %s" % ", ".join(map(str, ns)))["text"])[1]; self.assertAlmostEqual(eval(x.replace("\u00d7", "*").replace("\u00f7", "/").replace("\u2212", "-")), 24); self.assertEqual(sorted(map(int, re.findall(r"\d+", x))), sorted(ns))
        for n in range(4, 13): q = [l.split().index("Q") for l in Z.answer("solve %d queens" % n)["text"].split("\n")[1:n + 1]]; self.assertEqual(len(set(q)), n); self.assertTrue(all(abs(a - b) != j - i for (i, a), (j, b) in itertools.combinations(enumerate(q), 2)))
        for n in range(3, 13): p = [tuple(sorted(x)) for x in re.findall(r"(Team \d+) \u2013 (Team \d+)", Z.answer("round robin for %d teams" % n)["text"])]; self.assertEqual(sorted(p), sorted(tuple(sorted(("Team %d" % a, "Team %d" % b))) for a, b in itertools.combinations(range(1, n + 1), 2)))
        t = Z.answer("make a word search with robot, motor, laser, sensor, gear")["text"]; rows = [l.split() for l in t.split("```")[1].split("\n")[1:-1]]; n = len(rows); grid = {(r, c): rows[r][c] for r in range(n) for c in range(n)}
        for w in ("ROBOT", "MOTOR", "LASER", "SENSOR", "GEAR"): self.assertTrue(any("".join(grid.get((r + a * i, c + d * i), "?") for i in range(len(w))) == w for r in range(n) for c in range(n) for a, d in ((0, 1), (1, 0), (1, 1), (-1, 1))), w)

    def test_the_words_are_fine(self):
        import safety
        common, all_ = Z.words(); self.assertGreater(len(all_), 170000); self.assertGreater(len(common), 25000); self.assertFalse([w for w in common if safety.SWEAR.fullmatch(w)])

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(241, 271))); self.assertEqual(len(Z.TOOLS), 30); self.assertEqual(sorted(v[0] for v in games.GAMES.values()), list(range(271, 291)))


if __name__ == "__main__": unittest.main(verbosity=1)
