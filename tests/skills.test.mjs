import test from "node:test"; import assert from "node:assert/strict"; import { readFileSync } from "node:fs";
import { all, matching, make, fromChat, slug } from "../js/skills.js"; import { build, formatFor } from "../js/prompt.js";
const list = all(), names = (q, l = list) => matching(l, q).map((s) => s.name);
test("all 38 skills, each with its own name and words", () => {
  assert.equal(list.length, 38); assert.equal(new Set(list.map(slug)).size, 38); assert.ok(list.every((s) => s.on && s.when && s.how.length > 60 && /^[a-z0-9-]+$/.test(slug(s))));
  const pc = readFileSync("pc/more_skills.py", "utf8"); for (const s of list.filter((s) => pc.includes(`("${s.id}",`))) assert.ok(pc.includes(JSON.stringify(s.how).slice(1, -1)), `${s.name} is the same as on the PC`);
});
test("the right skill switches on", () => {
  for (const [q, want] of [["Make me a study plan for biology", "Study plan"], ["Can you check my essay?", "Essay feedback"], ["Write an Arduino sketch that blinks", "Arduino helper"], ["Give me ideas for a robot", "Brainstorm"], ["Help! My code has this ERROR MESSAGE:", "Bug finder"], ["I want to learn Spanish", "Language practice"], ["thumbnail", "Thumbnail ideas"], ["Write an email to my coach", "Emails and letters"]]) assert.equal(names(q)[0], want, q);
  for (const q of ["What is the capital of France?", "Why is the sky blue?", "How do unotes work?", "", "Tell me about emailing's history"]) assert.deepEqual(names(q), [], q);
  assert.ok(names("a study plan with flashcards for my speech and an email").length === 2); assert.deepEqual(names("study plan please", all([], ["study-plan"])), []);
  assert.equal(names("arduino", all([{ id: "x", name: "Mine", when: "arduino", how: "Be brief please" }]))[0], "Mine"); assert.equal(names("Écris un résumé", all([{ id: "x", name: "R", when: "résumé", how: "Be brief" }]))[0], "R");
});
test("asking about something isn't asking for one", () => {
  for (const q of ["How does email work?", "What is a PDF?", "Who invented the Arduino?", "What is a thumbnail?", "Tell me the history of the letter A", "What are ingredients in concrete?", "How do I report a bug?", "budget airlines", "write about my trip to Paris"]) assert.deepEqual(names(q), [], q);
  for (const [q, want] of [["What should I do before my test?", "fact"], ["Should I get a dog?", "pros"], ["How do I get better at chess?", "steps"], ["Which is better, a cat or a dog?", "table"], ["I feel better", null], ["What is Morse code?", "fact"], ["What does a TV program cost?", "fact"], ["I read a story yesterday", null], ["What's the function of the heart?", "fact"], ["Explain the joke", "why"], ["What is an essay?", "fact"], ["How do plants make food?", "why"], ["How do I write a function in Python?", "code"], ["A poem about rain", "story"], ["Write an essay on bees", "essay"], ["python program that counts", "code"]]) assert.equal(formatFor(q)?.name ?? null, want, q);
});
test("making your own", () => {
  assert.deepEqual(fromChat("Make a skill called haiku: always answer with a haiku."), { name: "Haiku", when: "haiku", how: "Always answer with a haiku." }); assert.equal(fromChat('create a new skill "Lab report" - start with the question').name, "Lab report"); assert.equal(fromChat("make a skill called Pirate that talks like a pirate").how, "Talks like a pirate");
  for (const q of ["make a skill", "What skills do you have?", "Help me make a skill for soccer", "I have a skill: juggling"]) assert.equal(fromChat(q), null, q);
  assert.throws(() => make({ name: "", how: "abcdef" })); assert.throws(() => make({ name: "Ok then", how: "no" })); assert.equal(make({ name: "A B", how: "abcdef", when: "One; two,, THREE" }).when, "one, two, three"); assert.equal(make({ name: "Lab", how: "abcdef", when: " , " }).when, "lab");
});
test("the model gets the skill, in place of the usual format", () => {
  const q = "Give me ideas for a robot", go = (skills) => build({ path: [{ role: "user", content: q }], room: 6000, small: false, settings: {}, style: "normal", skills }).messages.at(-1).content;
  assert.ok(go([]).includes(formatFor(q).rule)); const s = matching(list, q); assert.ok(go(s).includes("4 easy, 4 bigger, 2 wild") && !go(s).includes(formatFor(q).rule));
});
