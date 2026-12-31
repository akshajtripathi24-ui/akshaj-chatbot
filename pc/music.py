"""Extra features 477 to 500: the Music page. The sounds are made in skin/tune.js, and how it looks is in skin/music.js.
Songs stay in the browser, and nothing that the microphone hears leaves the page."""
import os

PAGE = {477: ("Beats", "8 drums on 16 steps"), 478: ("Melody", "Draw notes that always fit the key. Drag for long ones"), 479: ("Chords and bass", "One chord for each bar, played 4 ways"), 480: ("Ready-made styles", "Pop, rock, hip-hop, house, lo-fi, trap, reggae and video game"), 481: ("Surprise me", "A new loop with a melody that fits its chords"), 482: ("Instruments", "Piano, soft, pluck, organ, buzzer and bass"), 483: ("Speed and swing", "Or tap the speed"), 484: ("Save the sound", "As a WAV file, for your videos"), 485: ("Save the notes", "As a MIDI file, for other music apps"), 486: ("Buzzer code", "Your melody as Arduino code"), 487: ("My songs", "Kept in your browser"), 488: ("Song files", "Save a song, and open it on another computer"),
        489: ("Piano", "Play with the mouse, a finger or the keyboard"), 490: ("Chord finder", "See it on the piano and the guitar or ukulele, and hear it"), 491: ("Scale finder", "On the piano and all over the guitar neck"), 492: ("Tuner", "Listens to your instrument"), 493: ("Metronome", "With a strong first beat"), 494: ("Tone maker", "Any pitch, 4 kinds of waves"), 495: ("Ear training", "Tell intervals and chords apart, on 3 levels"), 496: ("Read notes", "Treble and bass clef"), 497: ("Cut and fade", "Cut a sound file, and fade it in and out"), 498: ("Loudness and speed", "Make a quiet recording loud, or play it slower"), 499: ("Find the speed and key", "Of a song file"), 500: ("Record", "With your microphone")}


def install(server, send, here):
    H = server.Handler
    get = H.do_GET
    files = {"/music": ("music.html", "text/html"), "/skin/tune.js": ("tune.js", "text/javascript"), "/skin/music.js": ("music.js", "text/javascript")}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in files:
            with open(os.path.join(here, "skin", files[path][0]), "rb") as f:
                return send(self, 200, f.read(), files[path][1] + "; charset=utf-8")
        if path == "/music/shapes":
            import tunes
            out = {}
            for name, box in (("guitar", tunes.GUITAR), ("ukulele", tunes.UKE)):
                out[name] = {r + k: s for r in set(tunes.SHARP + tunes.FLAT) for k in tunes.CHORDS for s in [tunes.shape_of(r, k, box)[0]] if s}
            return send(self, 200, out)
        return get(self)
    H.do_GET = do_GET
