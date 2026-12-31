"""Extra features 271 to 290: the Games page. The rules are in skin/play.js and how they look is in skin/games.js."""
import os

GAMES = {   # id: (number, name, what it is, other names)
    "chess": (271, "Chess", "Against the computer, on 3 levels", ["chess game"]), "four": (272, "Four in a row", "Get four in a line before the computer does", ["connect four", "connect 4", "4 in a row"]), "reversi": (273, "Reversi", "Turn the other color around", ["othello"]), "tic": (274, "Tic-tac-toe", "Three in a row. On hard, it never loses", ["noughts and crosses", "tictactoe"]),
    "merge": (275, "Merge", "Slide the numbers together, up to 2048", ["2048", "merge numbers"]), "blocks": (276, "Falling blocks", "Fill whole rows to clear them", ["falling block", "block game", "blocks", "tetris"]), "snake": (277, "Snake", "Eat, grow, and don't hit yourself", []), "breakout": (278, "Breakout", "Break all the bricks with a ball", ["brick breaker"]), "pong": (279, "Paddle ball", "First to 7 points", ["pong", "ping pong"]),
    "sudoku": (280, "Sudoku", "A new one each time, with only one answer", []), "mines": (281, "Mines", "Find the safe squares. The first click is always safe", ["minesweeper"]), "guess": (282, "Word guess", "Find the 5-letter word in 6 tries", ["wordle", "word game"]), "hangman": (283, "Letter guess", "Find the word one letter at a time", ["hangman"]), "tiles": (284, "Sliding puzzle", "Put the tiles back in order", ["15 puzzle", "sliding tiles"]), "lights": (285, "Lights out", "Turn all the lights off", ["lights"]), "maze": (286, "Maze", "Find the way out", []),
    "memory": (287, "Memory", "Find the pairs", ["concentration", "memory game", "matching"]), "repeat": (288, "Repeat it", "Copy the lights and tones, one longer each time", ["simon", "simon says"]), "react": (289, "Reaction time", "How fast can you click?", ["reaction test", "reaction game"]), "typing": (290, "Typing speed", "How many words a minute?", ["typing test", "typing game"]),
}


def install(server, send, here):
    H = server.Handler
    get = H.do_GET
    files = {"/games": ("games.html", "text/html"), "/skin/play.js": ("play.js", "text/javascript"), "/skin/games.js": ("games.js", "text/javascript")}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in files:
            with open(os.path.join(here, "skin", files[path][0]), "rb") as f:
                return send(self, 200, f.read(), files[path][1] + "; charset=utf-8")
        if path == "/games/list":
            import puzzles
            common, all_ = puzzles.words()
            five = [w for w in common if len(w) == 5]
            return send(self, 200, {"games": [{"id": k, "name": v[1], "about": v[2]} for k, v in GAMES.items()],
                                    "five": [w for w in five if not (w[-1] == "s" and w[-2] != "s")], "ok": sorted(w for w in all_ if len(w) == 5), "long": [w for w in common if 6 <= len(w) <= 9 and w[-1] != "s"]})
        return get(self)
    H.do_GET = do_GET
