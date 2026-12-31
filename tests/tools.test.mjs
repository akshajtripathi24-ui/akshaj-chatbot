import test from "node:test"; import assert from "node:assert/strict";
import { calculate, convert, instant, readDate } from "../js/tools.js";
import { render, parse } from "../js/markdown.js";
import * as T from "../js/chat-tree.js";
const now = new Date(2026, 11, 30, 15, 5), a = (q) => instant(q, now)?.answer ?? null;
const table = {
  calculator: [["what is 23*47?", "**1,081**"], ["2+2", "**4**"], ["(3+4)*2^3", "**56**"], ["-2^2", "**-4**"], ["0.1+0.2", "**0.3**"], ["what's 12 divided by 4", "**3**"], ["5!", "**120**"], ["7 squared", "**49**"], ["1,000 times 3", "**3,000**"], ["6 x 7", "**42**"], ["50%", "**0.5**"], ["10 % 4", "**2**"], ["2(3+4)", "**14**"]],
  "divide-zero": [["5/0", "You can't divide by zero."]],
  roots: [["square root of 144", "**12**"], ["sqrt(2)", "**1.4142135624**"]], trig: [["sin(30)", "**0.5**"]],
  "percent-of": [["what is 15% of 80", "**12**"]], "percent-what": [["20 is what percent of 80", "**25%**"], ["what percent of 80 is 20", "**25%**"]],
  discount: [["A shirt costs $20 and is 25% off. What do I pay?", "**$15**\n\n$20 − $5 (25% off)"]], tip: [["20% tip on $50", "The tip is **$10.00**, so the total is **$60.00**."]],
  "convert-length": [["convert 5 miles to km", "5 miles = **8.0467 km**"], ["6 feet in cm", "6 feet = **182.88 cm**"]], "convert-weight": [["10 kg to pounds", "10 kg = **22.0462 pounds**"]],
  "convert-volume": [["2 cups in ml", "2 cups = **473.1765 ml**"]], "convert-temp": [["100 f to c", "100 f = **37.7778 c**"], ["-40 celsius in fahrenheit", "-40 celsius = **-40 fahrenheit**"]],
  "convert-data": [["2 gb to mb", "2 gb = **2,000 mb**"]], "convert-speed": [["60 mph to km/h", "60 mph = **96.5606 km/h**"]], "convert-time": [["how many minutes in a day", "**1,440** minutes in 1 day."]],
  time: [["what time is it?", "It's 3:05 PM."]], date: [["what day is it today?", "Today is Wednesday, December 30, 2026."], ["what's the date", "Today is Wednesday, December 30, 2026."]], year: [["what year is it", "It's 2026."]],
  "days-until": [["how many days until christmas?", "360 days, until Saturday, December 25, 2027."], ["days between jan 1 2026 and mar 1 2026", "59 days, from Thursday, January 1, 2026 to Sunday, March 1, 2026."]],
  weekday: [["what day was july 4, 1776", "Thursday, July 4, 1776."]], "date-ahead": [["what day will it be in 3 weeks", "Wednesday, January 20, 2027."]], leap: [["is 1900 a leap year", "No, 1900 is not a leap year."], ["is 2028 a leap year?", "Yes, 2028 is a leap year."]],
  "count-letter": [["How many r's in strawberry?", 'There are **3** "r"s in "strawberry".'], ["how many times does the letter e appear in the word tree", 'There are **2** "e"s in "tree".']],
  "count-words": [['how many words in "the cat sat"', null], ['how many words in "cats sat down"', "**3** words."], ["how many letters in banana", "**6** letters."]],
  reverse: [["reverse hello", "**olleh**"], ["spell robot backwards", "**tobor**"]], sort: [["sort these words: pear, apple, fig", "apple, fig, pear"], ["sort 10, 9, 2", "2, 9, 10"]],
  binary: [["255 in binary", "**11111111**"], ["binary 1010 to decimal", "**10**"]], hex: [["255 in hex", "**FF**"], ["0xff to decimal", "**255**"]], roman: [["2026 in roman numerals", "**MMXXVI**"], ["XIV in numbers", "**14**"]],
  prime: [["is 97 prime", "Yes, 97 is prime."], ["is 91 a prime number?", "No, 91 = 7 × 13."]], factors: [["prime factors of 360", "360 = **2 × 2 × 2 × 3 × 3 × 5**"]], gcd: [["gcd of 12 and 18", "**6**"], ["lcm of 4 and 6", "**12**"]],
  average: [["average of 2, 4, 9", "**5**"]], median: [["median of 1 9 3 7", "**5**"]], mode: [["mode of 1, 2, 2, 3", "**2** (appears 2 times)"]],
};
for (const [id, cases] of Object.entries(table)) test(id, () => { for (const [q, want] of cases) assert.equal(a(q), want, q); });
test("coin", () => assert.match(a("flip a coin"), /Heads|Tails/));
test("dice", () => { assert.match(a("roll a dice"), /[1-6]/); const m = a("roll 3d6").match(/^(\d) \+ (\d) \+ (\d) = \*\*(\d+)/); assert.equal(+m[1] + +m[2] + +m[3], +m[4]); });
test("random-number", () => { for (let i = 0; i < 50; i++) { const n = +a("random number between 5 and 7").replace(/\*/g, ""); assert.ok(n >= 5 && n <= 7); } });
test("pick-one", () => assert.match(a("pick one: red, blue or green"), /red|blue|green/));
test("password", () => assert.match(a("generate a password"), /^`.{18}`/));
test("leaves-normal-questions-alone", () => { for (const q of ["How does an ultrasonic sensor measure distance?", "Write a Python program that rolls a dice", "what day is the best day to post videos", "555-123-4567", "how many words are in the english language", "tell me about 2026", "how many people in china", "what is e", "explain 3/4 time in music", "constructor", "how many in in a in", "5 constructor to km"]) assert.equal(a(q), null, q); });
test("no-code-runs", () => { assert.throws(() => calculate("process.exit(1)")); assert.throws(() => calculate("constructor(1)")); });
test("convert-unknown", () => assert.equal(convert(1, "kg", "km"), null));
test("bad-dates", () => { assert.equal(readDate("2026-02-31", now), null); assert.equal(readDate("banana", now), null); });
test("md-safe", () => { const h = render('<img src=x onerror=1> [a](javascript:alert(1)) [b](https://x.y/"onclick=1) `<b>`\n```html\n<script>\n```'); assert.ok(!/<img|<script|href="javascript|"onclick/.test(h), h); });
test("md-table", () => { const h = render("| a | b |\n|---|---|\n| 1 | 2 |"); assert.match(h, /<th>a<\/th>.*<td>2<\/td>/); });
test("md-basics", () => { assert.match(render("**b** *i* ~~s~~ `c`"), /<strong>b<\/strong> <em>i<\/em> <del>s<\/del> <code>c<\/code>/); assert.match(render("> q"), /blockquote/); assert.match(render("- [x] done"), /☑ done/); assert.match(render("1. a\n2. b"), /<ol><li>a/); assert.equal(render("---"), "<hr>"); });
test("md-highlight", () => assert.match(render("```python\ndef f(): # hi\n```"), /<i class="k">def<\/i>.*<i class="c"># hi<\/i>/));
test("md-unfinished-code", () => assert.equal(parse("```js\nlet a").at(-1).done, false));
test("branches", () => { const c = T.newChat("1", "g"); const q = T.add(c, null, { role: "user", content: "hi" }); const r1 = T.add(c, q.id, { role: "assistant", content: "one" }); T.add(c, q.id, { role: "assistant", content: "two" }); assert.equal(T.path(c).at(-1).content, "two"); T.switchTo(c, r1.id); assert.equal(T.path(c).at(-1).content, "one"); assert.equal(T.siblings(c, r1.id).length, 2); const e = T.add(c, null, { role: "user", content: "edited" }); assert.deepEqual(T.path(c).map((n) => n.content), ["edited"]); assert.equal(T.siblings(c, e.id).length, 2); assert.ok(T.matches(c, "ONE")); assert.match(T.toMarkdown(c), /\*\*You:\*\*\n\nedited/); });
test("auto-title", () => { assert.equal(T.titleFrom("can you explain neural networks"), "Explain neural networks"); assert.ok(T.titleFrom("word ".repeat(30)).length <= 46); });
test("knows-who-it-is", () => { for (const q of ["Who are you?", "who made you", "Are you Akshaj?", "Hi, who are you?", "what's your name?"]) assert.match(a(q), /^I'm Akshaj Chatbot, an AI/, q); assert.equal(a("who are your favorite scientists"), null); });
test("dates, ages, clocks and small sums people really ask for", async () => {
  const { instant: go, dates } = await import("../js/tools.js"), n = new Date(2026, 11, 31, 18, 0), a = (q) => go(q, n)?.answer ?? null;   // a Thursday
  for (const [q, want] of [["What date is next Friday?", /^Friday, January 1, 2027\. If you mean .* January 8/], ["I have a test next Friday. What date is that?", /January 1, 2027/], ["what is the date on monday", /^Monday, January 4, 2027\.$/], ["when is Thursday", /January 7, 2027/], ["how many days until friday", /^1 day,/], ["How old is someone born in 2012?", /13 or 14/], ["7:30 pm plus 45 minutes", /8:15 PM\*\*$/], ["11:30 PM + 1 hour", /12:30 AM\*\* the next day/], ["what time is it in India", /^It's Friday 4:30 AM in India|^It's /], ["15% off $80", /\$68\.00\*\*, so you save \$12\.00/], ["half of 7", /^\*\*3\.5\*\*$/], ["round 3.14159 to 2 decimals", /3\.14\*\*/], ["round 2.5 to the nearest whole number", /\*\*3\*\*/], ["convert 100 f to c", /37\.7778 c/], ["what is 3 feet in cm", /91\.44 cm/], ["convert 1 inch to miles", /0\.000015783/]]) assert.match(a(q) || "nothing", want, q);
  for (const q of ["When is Friday the 13th scary?", "why is monday so hard", "what time is it in Narnia", "half of my class is sick", "I like Friday. What about you?", "round the corner"]) assert.equal(a(q), null, q);
  assert.equal(dates("a test next Friday, and practice tomorrow", n), "Friday is Friday, January 1, 2027. Tomorrow is Friday, January 1, 2027"); assert.equal(dates("What is a gear?", n), "");
});
