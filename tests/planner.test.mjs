import test from "node:test"; import assert from "node:assert/strict";
import { understand, when, seconds, length, next, calendar, left } from "../js/planner.js";
const now = new Date(2027, 0, 6, 14, 30), ask = (q, items = [], more = {}) => understand(q, items, { now, ...more });   // Wednesday, January 6 2027, 2:30 in the afternoon
const at = (q) => { const r = ask(q); if (!r?.add) return r; const d = new Date(r.add[0].at); return `${r.add[0].text} | ${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, "0")}${r.add[0].repeat ? " " + r.add[0].repeat : ""}`; };
test("lengths of time", () => {
  for (const [s, n] of [["10 minutes", 600], ["1 hour and 30 minutes", 5400], ["an hour and a half", 5400], ["half an hour", 1800], ["2.5 hours", 9000], ["1h30m", 5400], ["90s", 90], ["two and a half minutes", 150], ["forty-five minutes", 2700], ["1 hour, 5 minutes and 10 seconds", 3910]]) assert.equal(seconds(s), n, s);
  assert.equal(length(3910), "1 hour, 5 minutes and 10 seconds"); assert.equal(length(60), "1 minute"); assert.equal(left(3910e3), "1:05:10"); assert.equal(left(59001), "1:00"); assert.equal(left(-5), "0:00");
});
test("timers", () => {
  for (const [q, long, name] of [["Set a timer for 10 minutes", 600, ""], ["set a 10 minute timer", 600, ""], ["10 minute timer", 600, ""], ["5-minute timer please", 300, ""], ["start a timer for an hour and a half for the pasta", 5400, "Pasta"], ["Can you set a pizza timer for 12 minutes?", 720, "Pizza"], ["timer 30 sec", 30, ""], ["set a timer for 1 hour and 15 minutes called laundry", 4500, "Laundry"], ["half an hour timer", 1800, ""]]) { const i = ask(q)?.add?.[0]; assert.deepEqual([i?.kind, i?.long, i?.text], ["timer", long, name], q); }
  assert.match(ask("set a timer for 10 minutes").answer, /10 minutes\. It ends today at 2:40 PM/); assert.match(ask("set a timer for 9 days").answer, /up to 7 days/); assert.match(ask("set a timer for 0 minutes").answer, /at least/);
});
test("times for reminders", () => {
  for (const [q, want] of [
    ["remind me to call Grandma at 5", "Call Grandma | 1/6 17:00"], ["remind me to call Grandma at 1", "Call Grandma | 1/7 1:00"], ["remind me at 4pm to feed the cat", "Feed the cat | 1/6 16:00"], ["Remind me to feed the cat at 9 am", "Feed the cat | 1/7 9:00"],
    ["remind me tomorrow at 8 to bring my robot", "Bring my robot | 1/7 8:00"], ["remind me to bring my robot tomorrow at 5", "Bring my robot | 1/7 17:00"], ["remind me to pack tomorrow", "Pack | 1/7 9:00"], ["remind me to stretch in 20 minutes", "Stretch | 1/6 14:50"], ["in half an hour, remind me to check the oven", "Check the oven | 1/6 15:00"],
    ["remind me about the science fair on Friday at 3:15 pm", "The science fair | 1/8 15:15"], ["remind me to study on Wednesday at 4 pm", "Study | 1/6 16:00"], ["remind me to study on Wednesday at 9 am", "Study | 1/13 9:00"], ["remind me to send the card on March 3rd at noon", "Send the card | 3/3 12:00"], ["remind me to renew it on the 5th of January at 10 am", "Renew it | 1/5 10:00"],
    ["remind me to read tonight", "Read | 1/6 20:00"], ["remind me to read at 9 tonight", "Read | 1/6 21:00"], ["remind me to take vitamins every morning", "Take vitamins | 1/7 8:00 day"], ["remind me to feed the cat every day at 7", "Feed the cat | 1/7 7:00 day"], ["remind me every Monday at 4 pm to take out the trash", "Take out the trash | 1/11 16:00 week"], ["remind me to leave every weekday at 7:30 am", "Leave | 1/7 7:30 weekday"], ["remind me to go to bed at 21:45", "Go to bed | 1/6 21:45"],
    ["remind me to look at 5 houses tomorrow at 3", "Look at 5 houses | 1/7 15:00"], ["set an alarm for 7", "Alarm | 1/6 19:00"], ["wake me up at 6:30 am", "Wake up | 1/7 6:30"], ["remind me to save this at midnight", "Save this | 1/7 0:00"]]) assert.equal(at(q), want, q);
  assert.equal(new Date(ask("remind me to renew it on the 5th of January at 10 am").add[0].at).getFullYear(), 2028);
  assert.match(ask("remind me to go today at 9 am").answer, /already passed/); assert.equal(when("on February 30 at 5 pm", now), null); assert.equal(when("at 25:00", now), null); assert.equal(when("at 13 pm", now), null);
  const sat = new Date(2027, 0, 8, 20, 0), w = when("every weekday at 7 am", sat); assert.equal(new Date(w.at).getDay(), 1);
});
test("it asks when there's no time, and understands the answer", () => {
  const r = ask("remind me to call my mom"); assert.equal(r.add, undefined); assert.match(r.answer, /remind you to call your mom\?/); assert.equal(r.waiting, "call my mom");
  for (const [q, h] of [["5 pm", 17], ["at 6", 18], ["6", 18], ["tomorrow at 8", 8]]) assert.equal(new Date(ask(q, [], { waiting: r.waiting }).add[0].at).getHours(), h, q);
  assert.equal(ask("Why is the sky blue at 5 pm?", [], { waiting: "x" }), null); assert.equal(ask("5 pm"), null);
});
test("to-do lists", () => {
  const a = ask("add milk, eggs and bread to my shopping list"); assert.deepEqual(a.add.map((i) => i.text), ["Milk", "Eggs", "Bread"]); assert.equal(a.add[0].list, "Shopping"); assert.deepEqual(ask("add milk, and mac and cheese to my shopping list").add.map((i) => i.text), ["Milk", "Mac and cheese"]);
  assert.deepEqual(ask("add milk, eggs, and bread to my shopping list").add.map((i) => i.text), ["Milk", "Eggs", "Bread"]); assert.deepEqual(ask("add mac and cheese to my shopping list").add.map((i) => i.text), ["Mac and cheese"]);
  assert.equal(ask("Add math homework to my to-do list").add[0].list, "To-do"); assert.equal(ask("put glue on my list").add[0].list, "To-do"); assert.equal(ask("put tape on the packing list").add[0].list, "Packing");
  const items = [{ id: "1", kind: "todo", text: "Milk", list: "Shopping", done: false }, { id: "2", kind: "todo", text: "Whole wheat bread", list: "Shopping", done: false }, { id: "3", kind: "todo", text: "Math homework", list: "To-do", done: false }];
  assert.deepEqual(ask("check off milk", items).change, [{ ...items[0], done: true }]); assert.equal(ask("cross bread off my shopping list", items).change[0].id, "2"); assert.equal(ask("mark math homework as done", items).change[0].id, "3"); assert.deepEqual(ask("remove milk from my shopping list", items).remove, ["1"]); assert.deepEqual(ask("clear my shopping list", items).remove, ["1", "2"]);
  assert.match(ask("what's on my shopping list?", items).answer, /Milk\n- Whole/); assert.match(ask("What do I have to do today?", items).answer, /Math/); assert.match(ask("check off batteries", items).answer, /couldn't find/); assert.match(ask("show my to-do list").answer, /empty/);
});
test("seeing and canceling", () => {
  const T = (id, text, min) => ({ id, kind: "timer", text, at: now.getTime() + min * 6e4 }), two = [T("a", "Pasta", 5), T("b", "", 10)], r = { id: "c", kind: "reminder", text: "Feed the cat", at: now.getTime() + 36e5, repeat: "day" };
  assert.match(ask("how much time is left", two).answer, /Pasta: 5:00 left\n- Timer: 10:00 left/); assert.deepEqual(ask("cancel the pasta timer", two).remove, ["a"]); assert.match(ask("cancel my timer", two).answer, /Which one/); assert.deepEqual(ask("cancel all timers", two).remove, ["a", "b"]); assert.deepEqual(ask("stop the timer", [two[0]]).remove, ["a"]); assert.deepEqual(ask("delete my reminder to feed the cat", [r]).remove, ["c"]); assert.match(ask("show my reminders", [r]).answer, /every day, next today at 3:30 PM/); assert.match(ask("cancel my timer").answer, /no timers/);
});
test("questions for the AI stay with the AI", () => {
  for (const q of ["Remind me what photosynthesis is", "remind me how to divide fractions", "Remind me about the French Revolution", "make a timer in Python", "write a program that sets a timer for 10 minutes", "Make a 10 minute timer in JavaScript", "add 5 to 10", "Add another example to the list", "How do I add an item to my list in Python?", "check my essay", "check this code", "What is a to-do list?", "delete the last paragraph", "stop", "Cancel the fraction", "What happened at 5 pm on June 6?", "how long is left until Christmas", "cross multiply 3/4 and 5/6", "mark the verbs", "set the table", "Write a reminder email to my teacher", "How long does it take to boil an egg?", "remove the comma from my sentence"]) assert.equal(ask(q), null, q);
});
test("repeating", () => {
  const fri = new Date(2027, 0, 8, 7).getTime(); assert.equal(next({ at: fri, repeat: "weekday" }, fri), new Date(2027, 0, 11, 7).getTime()); assert.equal(next({ at: fri, repeat: "week" }, fri), new Date(2027, 0, 15, 7).getTime()); assert.equal(next({ at: fri, repeat: "day" }, new Date(2027, 1, 1, 8).getTime()), new Date(2027, 1, 2, 7).getTime());
});
test("calendar files", () => {
  const c = calendar({ id: "x", text: "Bring glue, tape; and a \\ robot ".padEnd(120, "é"), at: Date.UTC(2027, 0, 7, 13) }, now); assert.match(c, /DTSTART:20270107T130000Z\r\n/); assert.match(c, /glue\\, tape\\; and a \\\\ robot/); assert.ok(c.split("\r\n").every((l) => Buffer.byteLength(l) <= 75)); assert.ok(c.endsWith("END:VCALENDAR\r\n")); assert.doesNotMatch(c, /RRULE/); assert.match(c, /TRIGGER:PT0M/);
  const d = calendar({ id: "y", text: "Cat", at: new Date(2027, 0, 7, 7, 5).getTime(), repeat: "weekday" }, now); assert.match(d, /DTSTART:20270107T070500\r\nDURATION:PT15M\r\nRRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR/);
});
