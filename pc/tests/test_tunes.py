"""Extra features 441 to 500: music. The page's own sounds are tested in tests/music.test.mjs."""
import os, re, sys, unittest
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import app
app.install()
import mathengine, music, tools, tunes as T
ASK = [
    (441, "The pitch of a note", r"261\.63 Hz", "What frequency is C4?", "frequency of middle C", "C4 in Hz"), (442, "Which note is this pitch?", r"\*\*A4\*\*, 20 cents too high", "What note is 445 Hz?", "which note is 445 hertz"), (443, "MIDI numbers", r"\*\*C4\*\*", "MIDI note 60", "what is midi note number 60"), (443, "", r"\*\*69\*\*", "what is the MIDI number of A4"), (444, "Piano keys", r"Key 40", "What piano key is middle C?", "which key on the piano is C4"), (445, "Intervals", r"\*\*perfect fifth\*\*, 7", "Interval from C to G", "what is the interval between C and G", "how many semitones from C to G"), (445, "", r"augmented fourth", "interval from F to B"), (446, "Counting semitones", r"\*\*G\*\*", "7 semitones up from C", "what is 7 half steps above C"),
    (447, "Scales", r"\*\*D E F# G A B C# D\*\*", "D major scale", "what are the notes in the D major scale"), (447, "", r"\*\*A C D E G A\*\*", "A minor pentatonic scale"), (447, "", r"Easier to read as \*\*Eb major", "D# major scale"), (448, "Notes in a chord", r"\*\*G B D F\*\*", "Notes in a G7 chord", "what notes are in G7"), (448, "", r"\*\*A C E\*\*", "what notes make up the A minor chord"), (449, "Name this chord", r"^\*\*Em\*\*", "What chord is E G B?", "which chord has the notes E, G and B"), (449, "", r"^\*\*C/E\*\*", "what chord is E G C"), (450, "Chords in a key", r"\*\*D\*\* \| \*\*Em\*\* \| \*\*F#m\*\*", "Chords in the key of D", "what chords are in the key of D major"), (451, "Number progressions", r"G \u2013 D \u2013 Em \u2013 C", "I V vi IV in G", "what is I-V-vi-IV in the key of G"), (451, "", r"Bm7? ?\u2013|\u2013", "ii V I in Bb"),
    (452, "Ideas for chords", r"4 beats each", "Give me a sad chord progression", "make a happy chord progression in G"), (453, "Another key", r"\*\*D A Bm G\*\*", "Transpose C G Am F up 2", "transpose C G Am F up 2 semitones", "transpose C G Am F from C to D"), (453, "", r"\*\*Bb F Gm Eb\*\*", "transpose C G Am F down 2 semitones"), (454, "Capo", r"Capo on fret 4", "Capo for G C D to B", "where do I put the capo to play G C D in B"), (454, "", r"sounds like \*\*A D E\*\*", "G C D with capo 2"), (455, "Which key is it?", r"\*\*G major\*\*", "What key is G D Em C in?", "which key are the chords G D Em C"), (456, "Sharps and flats", r"\*\*3 sharps\*\*: F# C# G#", "How many sharps in A major?", "key signature of A major"), (456, "", r"C \u2192 G", "what is the circle of fifths"), (457, "Relative keys", r"\*\*E minor\*\*", "Relative minor of G", "what is the relative minor of G major"), (457, "", r"\*\*C major\*\*", "relative major of A minor"),
    (458, "Note lengths in ms", r"\*\*750 ms\*\*", "Dotted quarter note at 120 bpm", "how long is a dotted quarter note at 120 bpm"), (458, "", r"\| 1/4 \| \*\*500\*\*", "120 bpm in ms"), (459, "Bars and time", r"\*\*1:04\*\*", "How long is 32 bars at 120 bpm?", "length of 32 bars at 120 bpm"), (459, "", r"\*\*90 bars\*\*", "how many bars is 3 minutes at 120 bpm"), (460, "Speed words", r"120 to 156 BPM", "What does allegro mean?", "how fast is allegro"), (461, "Time signatures", r"6 eighth notes", "What does 6/8 time mean?", "how do you count 6/8 time"), (462, "Signs in sheet music", r"Get louder", "What does crescendo mean?", "what is a crescendo"), (463, "Lines and spaces", r"E G B D F", "Lines of the treble clef", "notes on the treble clef"), (464, "Do re mi", r"\*\*F#\*\*", "do re mi in D", "solfege in D major"),
    (465, "Guitar and ukulele chords", r"x32010", "How do I play a C chord on guitar?", "C chord on guitar"), (465, "", r"2010", "F chord on ukulele"), (466, "Notes on the frets", r"\*\*D3\*\*", "What note is the 5th fret on the A string?", "5th fret A string note"), (467, "Tuning strings", r"E2 A2 D3 G3 B3 E4", "How is a guitar tuned?", "standard guitar tuning"), (467, "", r"D2 A2", "what is drop D tuning on guitar"), (468, "Where the frets go", r"\| 12 \| \*\*325\.00\*\*", "Fret positions for a 650 mm scale length", "fret spacing for 650 mm"),
    (469, "Buzzer tunes", r"\{ 262, 294, 330 \}.*\{ 500, 500, 1000 \}", "Arduino tone code for C4 D4 E4:2", "play C4 D4 E4:2 on an arduino buzzer"), (470, "How big is the file?", r"31\.8 MB", "Size of a 3 minute WAV", "how big is a 3 minute wav file"), (470, "", r"4\.32 MB", "how many MB is a 3 minute mp3"), (471, "Sample rate", r"40,000 Hz", "What sample rate do I need for 20 kHz?", "nyquist sample rate for 20 kHz sound"), (471, "", r"22,050", "highest frequency at a 44.1 kHz sample rate"), (472, "Decibels and voltage", r"\*\*2 times\*\* the voltage", "6 dB in voltage gain", "what voltage ratio is 6 dB"), (473, "Harmonics", r"110, 220, 330", "Harmonics of 110 Hz", "overtones of A2"), (474, "Pipes and flutes", r"\*\*39 cm\*\*", "How long is a flute pipe for A4?", "length of a pipe for 440 Hz"), (474, "", r"\*\*19\.5 cm", "how long is a panpipe tube for 440 Hz"), (475, "Speed and pitch", r"0\.845 semitones up", "Speed up a song 5% how many semitones?", "if I play a record 5% faster, how much higher is the pitch"), (476, "How high can it play?", r"G3 to G7", "Range of a violin", "lowest note on a violin")]
NOT = ["What key opens this door?", "I lost my key in the A building", "Write a song about robots", "Who wrote Fur Elise?", "Recommend some music", "What is music?", "How do I learn guitar?", "What is a scale model?", "Scale this recipe up 2 times", "What does piano weigh?", "Is 6/8 bigger than 3/4?", "What is 6/8 simplified?", "The interval between trains", "Who is Major Tom?", "Grade A to B", "How do I get from A to B?", "Note to self: buy milk", "Vitamin C notes", "What does presto the magician do?", "Pitch my idea", "What range does my drone have?", "How long is a pipe?", "Tune my engine", "What is a flat tire?", "Notes on World War 2", "I am in a minor accident", "What is the price range of a piano?", "How do I fix a flute?", "Make me an A plan", "How big is a song thrush?", "What is C?", "Is C faster than Python?", "What chord length does a wing have?", "Transpose a matrix", "Transpose of [[1,2],[3,4]]", "Harmonics in my power supply", "What is a good sample size?"]


class Music(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q[:80]): r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(r["text"] + (" " + " ".join(r["steps"]) if not want.startswith("^") else ""), re.compile(want, re.S)); self.assertIsNone(mathengine.find_problem(q))

    def test_leaves_other_questions_alone(self):
        import test_coding, test_home, test_making, test_puzzles, test_school, test_science, test_studio, test_weblab, test_workshop, test_writing
        for q in NOT:
            with self.subTest(q): self.assertIsNone(T.answer(q))
        for t in (test_coding, test_home, test_making, test_puzzles, test_school, test_science, test_studio, test_weblab, test_workshop, test_writing):
            for row in t.ASK:
                for q in [x for x in row[3:] if isinstance(x, str)]:
                    with self.subTest((t.__name__, q[:70])): self.assertIsNone(T.answer(q))

    def test_every_finger_picture_is_the_right_chord(self):
        n = 0
        for ins, box in (("guitar", T.GUITAR), ("ukulele", T.UKE)):
            for r in set(T.SHARP + T.FLAT):
                for k, parts in T.CHORDS.items():
                    s, _ = T.shape_of(r, k, box)
                    if not s: continue
                    n += 1; got = {(b + int(x, 16)) % 12 for b, x in zip(T.STRINGS[ins], s) if x != "x"}; want = {(T.pc(r) + a) % 12 for a, _ in parts}
                    with self.subTest((ins, r + k, s)): self.assertLessEqual(got, want); self.assertLessEqual(want - got, {(T.pc(r) + 7) % 12}); used = [int(x, 16) for x in s if x not in "x0"]; self.assertLessEqual(max(used or [0]) - min(used or [0]), 4)
        self.assertGreater(n, 120)

    def test_scales_use_every_letter_once(self):
        for r in ("C", "G", "D", "A", "E", "B", "F#", "F", "Bb", "Eb", "Ab", "Db", "Gb"):
            n = T.build(r, T.SCALES["major"]); self.assertEqual(len({x[0] for x in n}), 7); self.assertEqual(sum("#" in x for x in n) - sum("b" in x[1:] for x in n), T.signature(r))

    def test_all_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(441, 477))); self.assertEqual(len(T.TOOLS), 36); self.assertEqual(sorted(music.PAGE), list(range(477, 501)))


if __name__ == "__main__": unittest.main(verbosity=1)
