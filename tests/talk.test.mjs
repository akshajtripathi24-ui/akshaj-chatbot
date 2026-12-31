import test from "node:test"; import assert from "node:assert/strict"; import { ready } from "../js/talk.js";
test("only finished sentences are read while the answer is being written", () => {
  assert.equal(ready("Hello there. How ar", 0, false), 12); assert.equal(ready("It is 3.14 lon", 0, false), 0); assert.equal(ready("Hello there. How ar", 12, false), 12); assert.equal(ready("Hello", 0, true), 5);
  assert.equal(ready("Look. ```", 0, false), 5); assert.equal(ready("Look.\n```js\nlet a = 1;\nb", 0, false), 6); assert.equal(ready("| a | b |\n|---|\n| c. d", 0, false), 0); assert.equal(ready("Steps:\n1. Op", 0, false), 7);
});
