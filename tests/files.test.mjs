import test from "node:test"; import assert from "node:assert/strict"; import { execFileSync } from "node:child_process"; import { readFileSync } from "node:fs";
import { read, excerpts, parseCsv } from "../js/files.js"; import { draw, setup } from "../js/chart.js"; import { build, formatFor } from "../js/prompt.js";
const file = (name, data) => new File([data], name);
test("read-text", async () => assert.deepEqual((await read(file("a.py", "print(1)"))).pages, ["print(1)"]));
test("read-unknown", () => assert.rejects(read(file("a.exe", "x")), /can't read/));
test("damaged-file", () => assert.rejects(read(file("a.docx", "not a zip")), /damaged/));
execFileSync("python3", ["-c", `
import zipfile
def z(n,d):
    with zipfile.ZipFile('/tmp/akc-'+n,'w',zipfile.ZIP_DEFLATED) as f:
        for k,v in d.items(): f.writestr(k,v)
z('a.docx',{'word/document.xml':'<w:document><w:p><w:t>Hello &amp; hi</w:t></w:p><w:p><w:t>Line two</w:t></w:p></w:document>'})
z('a.pptx',{'ppt/slides/slide10.xml':'<a:p><a:t>Ten</a:t></a:p>','ppt/slides/slide2.xml':'<a:p><a:t>Two</a:t></a:p>'})
z('a.xlsx',{'xl/sharedStrings.xml':'<sst><si><t>Name</t></si><si><t>A, B</t></si></sst>','xl/worksheets/sheet1.xml':'<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1"><v>5</v></c></row><row r="2"><c r="A2" t="s"><v>1</v></c></row>'})
`]);
const made = async (n) => (await read(file(n, readFileSync("/tmp/akc-" + n)))).pages;
test("read-word", async () => assert.deepEqual(await made("a.docx"), ["Hello & hi\nLine two\n"]));
test("read-powerpoint", async () => assert.deepEqual(await made("a.pptx"), ["Two\n", "Ten\n"]));
test("read-excel", async () => assert.deepEqual(await made("a.xlsx"), ['Name,,5\n"A, B"']));
test("find-in-file", () => { const pages = Array.from({ length: 40 }, (_, i) => (i === 23 ? "The secret robot battery lasts nine hours. " : "Filler about gardens and weather today. ").repeat(12)); const r = excerpts([{ name: "b.pdf", part: "page", pages }], "How long does the robot battery last?", 1700); assert.equal(r.all, false); assert.ok(r.parts.some((p) => p.where === "b.pdf, page 24")); assert.ok(r.parts.reduce((n, p) => n + p.text.length, 0) <= 1700); });
test("csv", () => assert.deepEqual(parseCsv('a,b\r\n"x, y","say ""hi"""\n'), [["a", "b"], ["x, y", 'say "hi"']]));
test("chart", () => { const r = [["City", "People"], ["<b>", "10"], ["Rome", "-5"]], s = setup(r); assert.deepEqual(s, { label: 0, values: [1], line: false }); const h = draw(r, { label: 0, col: 1 }); assert.equal(h.match(/class="bar"/g).length, 2); assert.ok(!h.includes("<b>")); assert.equal(setup([["a"], ["x"], ["y"]]), null); });
test("chart-line", () => { const r = [["Year", "Sales"], ["2020", "1"], ["2021", "3"], ["2022", "2"]]; assert.equal(setup(r).line, true); assert.match(draw(r, { label: 0, col: 1, line: true }), /polyline/); });
const base = { room: 3000, small: false, settings: { about: "likes robots", customStyle: "Talk like a pirate." }, name: "Sam", style: "short", path: [{ role: "user", content: "hi" }] };
test("prompt-name-style", () => { const s = build(base).messages[0].content; assert.match(s, /name is Sam/); assert.match(s, /likes robots/); assert.match(s, /one to three sentences/); });
test("prompt-custom-style", () => assert.match(build({ ...base, style: "custom" }).messages[0].content, /pirate/));
test("prompt-project-memory", () => { const s = build({ ...base, project: { instructions: "Use metric.", files: [{ name: "n.txt", kind: "text", part: "", pages: ["Fact 7"] }] }, memory: ["my cat is Bo"] }); assert.match(s.messages[0].content, /Use metric.*my cat is Bo/s); assert.match(s.messages.at(-1).content, /\[n.txt\]\nFact 7/); assert.deepEqual(s.used, ["n.txt"]); });
test("prompt-fits", () => { const path = Array.from({ length: 41 }, (_, i) => ({ role: i % 2 ? "assistant" : "user", content: "x".repeat(300) })); const m = build({ ...base, path }).messages.slice(3); assert.ok(m.length < 12 && m[0].role === "user"); });
test("format-matches-question", () => { for (const [q, want] of [["Arduino vs Raspberry Pi", "table"], ["how do I solder a wire", "steps"], ["Write a Python program that rolls a dice", "code"], ["write an email to my teacher", "letter"], ["tell me a story about a robot", "story"], ["is the sky blue", "yes"], ["why is the sky blue", "why"], ["who was Ada Lovelace", "fact"], ["give me 5 ideas for a project", "list"], ["pros and cons of solar", "pros"], ["timeline of the space race", "dates"], ["write an essay on bees", "essay"]]) assert.equal(formatFor(q)?.name, want, q); assert.equal(formatFor("hi"), null); });
test("format-off-with-style", () => { const p = [{ role: "user", content: "cats vs dogs" }]; assert.match(build({ ...base, style: "normal", path: p }).messages.at(-1).content, /table/); assert.ok(!/table/.test(build({ ...base, style: "short", path: p }).messages.at(-1).content)); });
