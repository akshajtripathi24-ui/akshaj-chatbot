"""Really converts files, then opens the results and looks for what should be in them."""
import io, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
app.install()
import convert, converting, makefiles
from pypdf import PdfReader
MD = "# Robot report\n\nThe **servo** turns 90° — naïve, but it works.\n\n- one\n- two\n\n| Part | Cost |\n|---|---|\n| Motor | 12.50 |\n"
words = lambda pdf: " ".join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages)


class Convert(unittest.TestCase):
    def setUp(self): self.office = converting.office; converting.office = lambda: None      # (the same test everywhere, with or without LibreOffice)
    def tearDown(self): converting.office = self.office
    def test_documents(self):
        docs = {"md": MD.encode()}
        for to in ("docx", "odt", "rtf", "html", "epub", "tex", "txt"):
            with self.subTest(to): name, docs[to] = convert.convert("report.md", docs["md"], to); self.assertEqual(name, "report." + to)
        for src, data in docs.items():
            with self.subTest(src + " to pdf"): out = convert.convert("report." + src, data, "pdf")[1]; self.assertIn("servo", words(out)); self.assertIn("12.50", words(out))
        self.assertIn("**servo**", convert.convert("r.docx", docs["docx"], "md")[1].decode()); self.assertIn("servo", convert.convert("r.pdf", convert.convert("r.md", docs["md"], "pdf")[1], "txt")[1].decode())

    def test_a_picture_stays_in_the_pdf(self):
        from docx import Document; from PIL import Image
        pic, doc = io.BytesIO(), io.BytesIO(); Image.new("RGB", (60, 40), "red").save(pic, "PNG"); pic.seek(0); d = Document(); d.add_paragraph("Look"); d.add_picture(pic); d.save(doc)
        self.assertEqual(len(PdfReader(io.BytesIO(convert.convert("a.docx", doc.getvalue(), "pdf")[1])).pages[0].images), 1)

    def test_spreadsheets(self):
        import openpyxl
        csv = "Part,Code,Cost\nMotor,007,12.5\n\"Nut, M3\",A_1*,3\n".encode(); xlsx = convert.convert("p.csv", csv, "xlsx")[1]; ws = openpyxl.load_workbook(io.BytesIO(xlsx)).active
        self.assertEqual([[c.value for c in r] for r in ws.rows], [["Part", "Code", "Cost"], ["Motor", "007", 12.5], ["Nut, M3", "A_1*", 3]]); ods = convert.convert("p.xlsx", xlsx, "ods")[1]
        self.assertEqual(convert.convert("p.ods", ods, "csv")[1].decode().replace("\r", "").splitlines(), csv.decode().splitlines())
        for name, data in (("p.csv", csv), ("p.xlsx", xlsx), ("p.ods", ods)):
            with self.subTest(name): text = words(convert.convert(name, data, "pdf")[1]); self.assertIn("Nut, M3", text); self.assertIn("A_1*", text); self.assertIn("007", text)

    def test_new_files_and_clear_answers(self):
        for kind in ("epub", "odt", "rtf", "tex", "html", "ods"):
            with self.subTest(kind): makefiles.verify(kind, makefiles.make(kind, MD)[1])
        with self.assertRaisesRegex(ValueError, "needs LibreOffice"): convert.convert("s.pptx", b"x", "pdf")
        with self.assertRaises(ValueError): convert.convert("broken.docx", b"not a file", "pdf")


unittest.main(verbosity=1)
