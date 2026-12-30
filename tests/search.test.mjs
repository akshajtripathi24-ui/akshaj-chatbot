import test from "node:test"; import assert from "node:assert/strict";
import * as S from "../js/search.js";
test("search-when-needed", () => {
  for (const q of ["Who is the CEO of Nvidia?", "latest iPhone", "When did World War 2 end?", "How tall is Mount Everest?", "Who won the 2026 World Cup", "tell me about Raspberry Pi"]) assert.ok(S.needsSearch(q), q);
  for (const q of ["who are you", "write a poem about 2026", "What is a noun?", "hi", "how do I feel better", "explain gravity"]) assert.ok(!S.needsSearch(q), q);
});
test("search-when-unsure", () => { for (const a of ["I don't know who that is.", "I'm not sure about that.", "As of my knowledge cutoff", "I do not have access to live data"]) assert.ok(S.isUnsure(a), a); assert.ok(!S.isUnsure("A spider has eight legs.")); });
test("keywords", () => assert.equal(S.keywords("What is the height of Mount Everest?"), "height Mount Everest"));
test("google-link", () => assert.equal(S.googleLink("a & b"), "https://www.google.com/search?q=a%20%26%20b"));
test("pick-sources", () => { assert.deepEqual(S.choose("who is Ada Lovelace"), ["Wikipedia"]); assert.ok(S.choose("python error").includes("Stack Overflow")); });
test("one-source-down", async () => {
  const get = async (u) => { if (u.includes("wikipedia")) return u.includes("list=search") ? { query: { search: [{ title: "T" }] } } : { query: { pages: [{ title: "T", canonicalurl: "https://w/T", extract: "text" }] } }; throw new Error("down"); };
  const r = await S.search("python history", { get }); assert.equal(r.results.length, 1); assert.deepEqual(r.failed, ["Stack Overflow", "GitHub"]);
  await assert.rejects(S.search("x", { get: async () => { throw new Error("down"); } }), /couldn't be reached/);
});
test("research-sources", async () => { const steps = []; const find = async (t) => ({ results: [{ url: "https://a/" + t.length % 3, title: t, text: "solar wind" }, { url: "https://same", title: "same", text: "" }] }); const r = await S.research("solar vs wind power", { find, onStep: (s) => steps.push(s) }); assert.equal(new Set(r.map((x) => x.url)).size, r.length); assert.ok(steps.length >= 3); });
