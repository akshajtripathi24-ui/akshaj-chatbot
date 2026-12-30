"""Extra features 1 to 30: exact answers for electronics and robots, asked in different ways."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import mathengine, tools, workshop as W
OHM, MU = "\u03a9", "\u00b5"
ASK = [   # number, name, what has to be in the answer, ways to ask
    (1, "Gear ratio and speed", r"4:1.*50 rpm", "What is the output speed of a 200 rpm motor with a 10 tooth gear driving a 40 tooth gear?", "10T gear to 40T gear at 200 rpm, what's the speed?"), (1, "", r"0\.5:1", "gear ratio of 40 teeth driving 20 teeth"),
    (2, "Robot speed from its wheels", r"0\.681 m/s", "How fast does a robot go with 65 mm wheels at 200 rpm?", "speed of a robot with 6.5cm wheels and a 200 rpm motor", "wheels are 65mm, motor is 200 RPM, how fast is it"),
    (3, "Voltage divider", r"3\.33 V", "What is the output of a voltage divider with 10k and 20k on 5V?", "voltage divider 10 kohm and 20 kohm from 5 volts"), (4, "Resistors for a voltage", r"to ground: that gives 3\.[23]\d* V", "What resistors make 3.3V from 5V?", "how do I get 3.3 V from 5 V with a voltage divider", "which resistors turn 3.3V from 5V"), (4, "", "boost converter", "what resistors make 12V from 5V"),
    (5, "RC time constant and cutoff", r"\*\*1 s\*\*.*0\.159 Hz|\*\*1 s\*\*.*159 mHz", "What is the time constant of a 10k resistor and a 100uF capacitor?", "RC time constant 10k and 100 uF"), (6, "Capacitor codes", "100 nF", "What does capacitor code 104 mean?", "what value is a capacitor marked 104", "a 104 capacitor, what is it"), (6, "", r"22 pF|22 pF", "capacitor code 220"), (6, "", r"10 nF.*10%", "capacitor marked 103K"),
    (7, "Resistor chip codes", "4.7 k" + OHM, "What does SMD resistor code 472 mean?", "surface mount resistor marked 472"), (7, "", r"4\.7 " + OHM, "smd resistor 4R7"), (8, "Series and parallel", r"650 " + OHM, "What is 100, 220 and 330 ohms in series?", "100 ohms, 220 ohms and 330 ohms in series"), (8, "", r"68\.8 " + OHM, "What is 100 and 220 ohms in parallel?", "two resistors 100 and 220 ohm in parallel"), (8, "", r"\*\*3.2 k" + OHM, "1k and 2.2k in series"), (8, "", "30 " + MU + "F", "10uF and 20uF in parallel"),
    (9, "Wire gauge", r"0\.644 mm.*0\.326 mm", "How thick is 22 AWG wire?", "22 gauge wire diameter", "what size is AWG 22"), (10, "Battery packs", r"11\.1 V.*5 Ah.*55\.5 Wh", "What is the voltage of a 3S2P pack of 2500 mAh cells?", "3S2P with 2500mAh cells"), (10, "", r"11\.1 V.*2\.2 Ah", "a 3S 2200 mAh LiPo battery, how many Wh"), (10, "", r"12\.8 V", "4S LiFePO4 100Ah battery voltage"),
    (11, "How full a LiPo is", "40% full", "How full is a LiPo cell at 3.8V?", "3S LiPo at 11.4V, how much charge is left?", "lipo percentage at 3.80 volts"), (11, "", "too low", "is a 3S lipo at 8.1V empty"), (11, "", "How many cells", "how full is my lipo at 11.1 V"), (12, "PWM and analogWrite", r"50\.2%.*2\.51 V", "What is analogWrite 128 as a voltage on 5V?", "analogWrite(9, 128) voltage"), (12, "", r"25%.*825 mV", "25% PWM on 3.3V"),
    (13, "analogRead to volts", r"2\.5 V", "What voltage is an analogRead of 512?", "analogRead 512"), (13, "", r"1\.65 V", "adc value 2048 on an ESP32"), (13, "", "can't be right", "analogRead of 2000"), (14, "555 timer", r"6\.87 Hz|6\.8[67] Hz", "What is the frequency of a 555 timer with 1k, 10k and 10uF?", "555 with R1 1k, R2 10k, C 10uF"), (15, "Energy in a capacitor", "72 mJ", "How much energy is in a 1000uF capacitor at 12V?", "how many joules does a 1000 uF capacitor store at 12 V"),
    (16, "Reactance", "318 " + OHM, "What is the reactance of a 10uF capacitor at 50 Hz?", "impedance of 10 uF at 50Hz"), (16, "", r"628 " + OHM, "reactance of a 100mH inductor at 1 kHz"), (17, "Power", "24 W", "How much power is 2 A at 12 V?", "power of 12V and 2A in watts"), (17, "", r"250 mW", "power in a 100 ohm resistor on 5V"), (18, "ASCII codes", "65", "What is the ASCII code of A?", "ascii for 'A'"), (18, "", r"\*\*a\*\*", "which character is ASCII 97"),
    (19, "Bit math", r"\*\*8\*\*", "What is 12 AND 10 in binary?", "12 & 10 bitwise"), (19, "", r"\*\*6\*\*", "12 XOR 10"), (19, "", r"\*\*240\*\*", "what is 0x0F << 4"), (20, "Two's complement", "11111011", "What is -5 in 8 bit two's complement?", "two's complement of -5"), (20, "", "doesn't fit", "200 in 8-bit two's complement"), (21, "I2C addresses", r"0x78.*0x79", "What is the 8-bit version of I2C address 0x3C?", "i2c address 0x3C 8 bit"), (21, "", r"\*\*0x50\*\*", "i2c address 0xA0 in 7 bit"),
    (22, "Serial speed", r"1\.04 s", "How long does it take to send 1000 bytes at 9600 baud?", "1000 characters at 9600 baud, how long"), (23, "Stepper steps per mm", r"\*\*400 steps", "How many steps per mm for a 1.8 degree stepper with a 8 mm lead screw and 16 microsteps?", "steps/mm with 1/16 microstepping and 8mm lead"), (23, "", r"\*\*80 steps", "steps per mm for a 20 tooth pulley on a 2mm belt with 16 microsteps"), (24, "Screw holes", r"2\.5 mm.*3\.4 mm", "What size drill for an M3 tap?", "M3 clearance hole", "what hole do I need for an M3 screw"),
    (25, "Filament length and weight", r"33\.5 m", "How long is 100 g of 1.75 mm PLA filament?", "how many meters is 100g of PLA filament"), (25, "", r"335 m", "length of a 1kg PLA spool"), (25, "", r"14\.9 g", "how much does 5 m of PLA filament weigh"), (26, "TMP36 and LM35", r"25 .C.*77 .F", "What temperature is 0.75V on a TMP36?", "tmp36 reads 750 mV", "LM35 at 0.25V"), (26, "", "Check its wiring", "TMP36 gives 4.9V"),
    (27, "Ultrasonic distance", r"17\.[12]\d* cm", "How far is an ultrasonic echo of 1000 microseconds?", "HC-SR04 echo 1000 us distance", "sonar echo of 1 ms"), (28, "Torque units", r"0\.981 N|0\.9807 N", "Convert 10 kg cm to N m", "10 kg-cm in Nm"), (28, "", r"13\.89 oz", "1 kg cm to oz in"), (29, "Servo torque", r"\*\*2 kg.cm\*\* just.*\*\*4 kg.cm", "What torque does a servo need to lift 200 g at 10 cm?", "servo torque to hold 0.2 kg with a 10 cm arm"), (30, "Echo time for a distance", r"583 " + MU + "s", "how long is the ultrasonic echo for 10 cm", "sonar echo time at 10cm")]
NOT = ["What time is it?", "What is a voltage divider?", "How do gears work?", "Write an Arduino sketch that reads analogRead 512", "What is 12 and 10 added together?", "I have 3 cats and 2 dogs", "What is the capital of France?", "A train goes 100 km in 2 hours, how fast is it?", "What is 15% of 80?", "How many days until July 4 2027?", "Make a 3d box 40 x 30 x 20 mm with M3 holes", "a PCB with 3 LEDs on 9V",
       "Design a 3.3V regulator PCB from 9V", "How long will a 2200 mAh battery last at 500 mA?", "What resistor do I need for a red LED on 9V?", "My phone is at 80 percent", "What is 5 V in millivolts?", "World war 2 had how much power?", "Tell me about the 555 timer", "Convert 5 miles to km", "He ran 10 m in 2 s", "Which is bigger, 9.11 or 9.9?", "Remind me at 5 pm to buy 100 ohm resistors", "There are 20 students in series 3", "Solve 3x + 7 = 25", "I weigh 60 kg and I am 170 cm"]


class Workshop(unittest.TestCase):
    def test_every_way_of_asking(self):
        for _, _, want, *ways in ASK:
            for q in ways:
                with self.subTest(q):
                    r = tools.find(q); self.assertTrue(r and r["kind"] == "workshop", r and r["text"][:80]); self.assertRegex(" ".join([r["text"]] + r["steps"]) if "\\*\\*" not in want and want not in r["text"] else r["text"] + " " + " ".join(r["steps"]), want); self.assertIsNone(mathengine.find_problem(q)); self.assertNotRegex(r["text"], r"\de[+-]\d|nan|inf\b")

    def test_leaves_other_questions_alone(self):
        for q in NOT:
            with self.subTest(q): self.assertIsNone(W.answer(q))

    def test_thirty_features(self): self.assertEqual(sorted({n for n, *_ in ASK}), list(range(1, 31)))

    def test_numbers_read_well(self):
        for x, u, want in ((4700, OHM, "4.7 k" + OHM), (1e-7, "F", "100 nF"), (999.96, "V", "1 kV"), (0.0005, "A", "500 " + MU + "A"), (12, "V", "12 V"), (0, "V", "0 V"), (1234567, OHM, "1.23 M" + OHM)): self.assertEqual(W.eng(x, u), want)


if __name__ == "__main__": unittest.main(verbosity=1)
