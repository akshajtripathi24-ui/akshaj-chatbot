import test from "node:test"; import assert from "node:assert/strict"; import * as R from "../js/train.js";
const text = "Blorptown is a town in Norway. It was founded in 1887 by the inventor Greta Vane. Its population is 4,212 people, and it is famous for a large clock tower that was built out of recycled ships. The town also has a small museum about clocks, a harbor and a school with two hundred students in it.";
const get = async (u) => (u.includes("list=search") ? { query: { search: [{ title: "Blorptown" }] } } : { query: { pages: [{ title: "Blorptown", canonicalurl: "https://w/B", extract: text }] } });
const asker = (...replies) => async () => replies.shift();
test("train-marks-answers", () => { assert.ok(R.isRight("It was Greta Vane.", "Greta Vane")); assert.ok(!R.isRight("start", "art")); assert.ok(R.isRight("4212", "4,212")); assert.ok(!R.isRight("in 1888", "1887")); assert.ok(!R.isRight("Vane", "Greta Vane")); });
test("train-checks-questions", () => {
  const p = (q, a) => () => R.parseTeacher(`QUESTION: ${q}\nANSWER: ${a}`, "Blorptown", text);
  assert.deepEqual(p("Who founded Blorptown?", "Greta Vane")(), { q: "Who founded Blorptown?", a: "Greta Vane" });
  assert.throws(p("Who founded Blorptown?", "Bob Smith"), /isn't in the article/); assert.throws(p("Who founded the town?", "Greta Vane"), /doesn't say/); assert.throws(p("When was Blorptown founded?", "Greta Vane"), /date/);
  assert.throws(p("Is Blorptown in Norway?", "Norway"), /gives away/); assert.throws(p("Who does the text say founded Blorptown?", "Greta Vane"), /text/); assert.throws(() => R.parseTeacher("hello", "x", "y"), /didn't write/);
});
const good = "QUESTION: Who founded Blorptown?\nANSWER: Greta Vane";
test("train-learns-a-fact", async () => { const r = await R.round({ ask: asker(good, "Greta Vane", "I think Bob"), get, facts: [], topics: ["Space"], now: 1000 }); assert.equal(r.right, false); assert.equal(r.fact.due, 1000 + 864e5); assert.match(r.fact.sentence, /founded in 1887 by the inventor Greta Vane\.$/); });
test("train-second-check", () => assert.rejects(R.round({ ask: asker(good, "Someone else"), get, facts: [], topics: ["Space"] }), /thrown out/));
test("train-no-repeats", () => assert.rejects(R.round({ ask: asker(good), get, facts: [{ url: "https://w/B", q: "x?", a: "Greta Vane", topic: "Space" }], topics: ["Space"] }), /already knows/));
test("train-reviews", async () => { const f = { q: "Who founded Blorptown?", a: "Greta Vane", sentence: "s", topic: "Space", step: 0, reviews: 0, due: 5 }; const r = await R.round({ ask: asker("Greta Vane"), get, facts: [f], topics: ["Space"], now: 10 }); assert.equal(r.kind, "review"); assert.equal(r.fact.due, 10 + 3 * 864e5); const w = await R.round({ ask: asker("no"), get, facts: [f], topics: ["Space"], now: 10 }); assert.equal(w.fact.due, 10 + 864e5); });
test("train-weakest-topic", () => { const facts = Array.from({ length: 10 }, (_, i) => ({ topic: i < 5 ? "A" : "B", firstRight: i < 5 })); let b = 0; for (let i = 0; i < 1000; i++) b += R.pickTopic(["A", "B"], facts, Math.random) === "B"; assert.ok(b > 780, String(b)); });
test("train-recall", () => { const f = [{ title: "Blorptown", q: "Who founded Blorptown?" }, { title: "Mars", q: "How many moons does Mars have?" }]; assert.equal(R.recall(f, "who founded blorptown")[0], f[0]); assert.equal(R.recall(f, "how many legs does a spider have").length, 0); assert.equal(R.recall(f, "who founded Rome").length, 0); });
test("train-export", () => assert.deepEqual(JSON.parse(R.asTrainingData([{ q: "a?", a: "b", url: "u" }])).messages[1], { role: "assistant", content: "b" }));
