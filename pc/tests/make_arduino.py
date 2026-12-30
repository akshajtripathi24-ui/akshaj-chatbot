"""Really compiles Arduino sketches with the installed compiler."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import arduino
BLINK = "const int led = 13;\nvoid setup() {\n  pinMode(led, OUTPUT);\n  Serial.begin(9600);\n}\nvoid loop() {\n  blink(3);\n}\nvoid blink(int n) {\n  for (int i = 0; i < n; i++) { digitalWrite(led, HIGH); delay(200); digitalWrite(led, LOW); delay(200); }\n  Serial.println(n);\n}\n"


class Compile(unittest.TestCase):
    def test_every_board(self):
        self.assertTrue(arduino.available())
        for b in ("uno", "nano", "mega"):
            with self.subTest(b): r = arduino.compile_sketch(BLINK, b); self.assertTrue(r["ok"], r["errors"]); self.assertTrue(r["hex"].startswith(b":")); print(r["board"], r["flash"], "of", r["flash_max"], "bytes, RAM", r["ram"])

    def test_mistakes_point_at_the_line(self):
        r = arduino.compile_sketch(BLINK.replace("delay(200);", "dellay(200);", 1)); self.assertFalse(r["ok"]); self.assertEqual(r["errors"][0]["line"], 10); self.assertIn("delay", r["errors"][0]["message"]); print(arduino.explain(r)[:200])
        self.assertIn("missing at the end of line 3", arduino.explain(arduino.compile_sketch(BLINK.replace("OUTPUT);", "OUTPUT)"))))

    def test_libraries(self):
        for lib, code in (("Wire", "Wire.begin();"), ("Servo", "Servo s; s.attach(9);")):
            with self.subTest(lib): r = arduino.compile_sketch("#include <%s.h>\nvoid setup() { %s }\nvoid loop() {}" % (lib, code)); self.assertTrue(r["ok"], r["errors"])
        r = arduino.compile_sketch("#include <NotReal.h>\nvoid setup() {}\nvoid loop() {}"); self.assertEqual(r["missing"], ["NotReal"])

    def test_help_fits_windows(self):
        if os.name == "nt": self.assertNotIn("/dev/tty", arduino.upload_help("uno", "a.hex"))


unittest.main(verbosity=1)
