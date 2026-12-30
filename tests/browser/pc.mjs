// Clicks through the whole PC version, starting with making an account: node tests/browser/pc.mjs <python> [folder of app.py]
import { spawn, spawnSync } from "node:child_process"; import { cp, mkdtemp, rm, writeFile } from "node:fs/promises"; import { tmpdir } from "node:os"; import { createRequire } from "node:module"; import path from "node:path";
import { start, connector, checker, sideways } from "./fake-ollama.mjs";
const { chromium } = createRequire(import.meta.url)("playwright"), t = checker(), [python, source = "pc"] = process.argv.slice(2), U = "http://localhost:8792/";
if (await fetch(U).catch(() => null)) { console.log("FAIL something is already running at " + U + ". Close it first."); process.exit(1); }
// A fresh copy, so old accounts and settings can't get in the way, and yours are never touched
const home = await mkdtemp(path.join(tmpdir(), "akshaj-chatbot-")), pc = path.join(home, "pc"); await cp(source, pc, { recursive: true, filter: (f) => !/[\\/](data|__pycache__)$|config\.json$/.test(f) });
await start(); await writeFile(path.join(pc, "brain", "config.json"), JSON.stringify({ model: "test", math_paused: true }));
const app = spawn(python, ["-X", "utf8", path.join(pc, "app.py"), "--no-open"], { env: { ...process.env, SELF_PORT: "8792" } }); let log = ""; app.stdout.on("data", (d) => (log += d)); app.stderr.on("data", (d) => (log += d));
const stop = () => { if (process.platform === "win32") spawnSync("taskkill", ["/F", "/T", "/PID", String(app.pid)]); else app.kill("SIGKILL"); };
process.on("exit", stop); for (const x of ["SIGTERM", "SIGINT"]) process.on(x, () => process.exit(1));
const finish = async () => { stop(); if (t.bad.length) console.log("---- the app's log\n" + log.slice(-2500)); await new Promise((k) => setTimeout(k, 500)); await rm(home, { recursive: true, force: true }).catch(() => {}); t.end(); };
setTimeout(() => { t.ok("finished in time", false); finish(); }, 240000);
for (let i = 0; i < 60; i++) { try { if ((await fetch(U + "api/status")).ok) break; } catch { /* still starting */ } await new Promise((k) => setTimeout(k, 1000)); }
const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 1300, height: 860 } }), p = await c.newPage(), errors = []; p.setDefaultTimeout(9000); p.on("pageerror", (e) => errors.push(String(e)));
const step = async (n, f) => { try { await f(); } catch (e) { t.ok(n, false, e.message.split("\n")[0]); } };
await step("sign up", async () => {
  await p.goto(U); await p.locator("#authbox input[type=email]").fill("sam@example.com"); await p.getByRole("button", { name: "Send me a code" }).click();
  const code = await p.locator(".skin-code").innerText(); t.ok("the sign-in code is on the screen", /^\d{6}$/.test(code), code); await p.locator("#authbox input:visible").first().fill(code); await p.keyboard.press("Enter");
  await p.locator("#authbox input[type=password]").first().waitFor(); const all = p.locator("#authbox input:visible"); for (let i = 0; i < await all.count(); i++) { const k = await all.nth(i).getAttribute("type"); if (k !== "checkbox") await all.nth(i).fill(k === "password" ? "robots-and-bolts-7" : "Sam"); }
  await p.keyboard.press("Enter"); await p.waitForFunction(() => document.querySelector("#mebox").innerText.includes("Sam")); t.ok("making an account", true);
});
if (t.bad.length) await finish();   // everything after this needs an account
p.on("response", (r) => r.status() >= 400 && errors.push(r.status() + " " + r.url()));   // (before signing in, some pages say no on purpose)
const skip = () => p.evaluate(() => { for (const x of document.querySelectorAll("button")) if (x.textContent.trim() === "Skip") x.click(); });
await step("chat", async () => {
  await p.waitForTimeout(800); await skip(); await p.fill("#chatin", "How many r are in strawberry?"); await p.press("#chatin", "Enter"); await p.waitForFunction(() => /has 3 r/.test(document.querySelector("#chatlog").innerText), null, { timeout: 40000 }); t.ok("an exact answer", true);
  await p.waitForSelector("#chatsend:not(.hide)", { timeout: 40000 }); await p.click("#skin-morebtn"); t.ok("the chat menu", await p.isVisible("#chatrename")); await p.keyboard.press("Escape"); t.ok("the chat is in the list", (await p.locator(".chatitem").count()) === 1);
});
await step("who", async () => { await p.click("#chatnew"); await p.fill("#chatin", "Who are you?"); await p.press("#chatin", "Enter"); await p.waitForFunction(() => /I'm Akshaj Chatbot/.test(document.querySelector("#chatlog").innerText)); t.ok("it knows who it is", true); await p.waitForSelector("#chatsend:not(.hide)"); });
const look = async (name) => { const r = await p.evaluate(() => { const seen = (e) => e.offsetWidth && getComputedStyle(e).visibility !== "hidden", m = document.querySelector("main:not(.hide)"), left = [], over = [], big = [];
  for (const e of m.querySelectorAll("*")) { if (!seen(e)) continue; const b = e.getBoundingClientRect(); if (b.right > innerWidth + 2 && !e.closest("pre, table, .chart, .codebar")) over.push(e.tagName + "#" + e.id + "." + e.className); if (e.matches("svg.ico-l") && b.width > 60) big.push(e.outerHTML.slice(0, 60)); }
  const w = document.createTreeWalker(m, 4); while (w.nextNode()) { const e = w.currentNode.parentElement; if (seen(e) && !e.closest(".bubble.you, .avatar, .reacts, .reactadd, .chatpic, .emojis, script, style, pre, code, textarea")) left.push(...(w.currentNode.nodeValue.match(/\p{Emoji_Presentation}/gu) || [])); }
  return { over: over.slice(0, 3), big, left, words: (m.innerText.match(/.{0,30}(?:journalctl|sudo |bash setup|Pi AI).{0,30}/g) || []).slice(0, 3), text: m.innerText.trim().length }; });
  const bad = [(await sideways(p)) > 0 && "scrolls sideways", r.over.length && "past the edge: " + r.over, r.big.length && "giant icon", r.left.length && "emojis: " + r.left.join(""), r.words.length && "Pi words: " + r.words, r.text < 20 && "empty page"].filter(Boolean); t.ok(name, !bad.length, bad.join("; ")); };
for (const [w, n] of [[1300, "computer"], [390, "phone"]]) { await p.setViewportSize({ width: w, height: 850 });
  for (const k of ["chat", "proj", "img", "train", "about", "math", "bot", "col", "settings"]) await step(k, async () => { await p.evaluate((x) => document.getElementById("tab-" + x).click(), k); await p.waitForTimeout(450); await skip(); if (k !== "settings") await look(`${k} page on a ${n}`); });
  for (const g of await p.locator("#skin-groups button").allInnerTexts()) await step(g, async () => { await p.locator("#skin-groups button", { hasText: g }).click(); await p.waitForTimeout(120); await look(`Settings, ${g}, on a ${n}`); }); }
await step("connectors", async () => { await p.goto(U + "connect"); await p.waitForFunction(() => document.querySelectorAll("#popular li").length > 10); t.ok("connectors work for the owner", true); t.ok("connectors fit on a phone", (await sideways(p)) <= 0); });
await step("plain requests", async () => {
  const used = await connector(8795), log = () => p.locator("#chatlog").innerText(), say = async (q) => { await p.waitForSelector("#chatsend:not(.hide)"); await p.fill("#chatin", q); await p.press("#chatin", "Enter"); }, seen = (x) => p.waitForFunction((t) => document.querySelector("#chatlog").innerText.includes(t), x);
  await p.getByText("I have a connector's address").click(); const f = p.locator("form[data-act=connect]"); await f.locator("[name=name]").fill("github"); await f.locator("[name=url]").fill("http://127.0.0.1:8795/mcp"); await f.locator("button").click(); await p.waitForFunction(() => document.querySelector("#list").innerText.includes("@github"));
  await p.goto(U); await p.waitForTimeout(700); await skip(); await p.evaluate(() => { document.getElementById("tab-chat").click(); document.querySelector("#chatnew").click(); }); await p.waitForTimeout(400); await say("show my github repos"); await seen("Used @github"); t.ok("a plain request uses the connector", used.includes("search_repositories"), used);
  await say("create an issue in my robot-arm repo called Fix the claw"); const yes = p.getByRole("button", { name: "Yes, do it" }); await yes.waitFor(); t.ok("it asks before changing something", !used.includes("create_issue")); if (process.env.SHOTS) await p.screenshot({ path: process.env.SHOTS + "/ask.png" });
  await yes.click(); await seen("Issue 1 is made"); t.ok("the yes button really does it", used.filter((x) => x === "create_issue").length === 1, used); await p.waitForSelector("#chatsend:not(.hide)"); await p.goto(U + "connect"); });
await step("google", async () => { const before = errors.length, form = p.locator("form[data-act=google]"), press = async (id, secret) => { await form.locator("[name=id]").fill(id); await form.locator("[name=secret]").fill(secret); await form.locator("button").click(); };
  const gap = () => p.evaluate(() => { const n = document.querySelector("#note").getBoundingClientRect(), b = document.querySelector("form[data-act=google] button").getBoundingClientRect(); return n.height && n.bottom <= innerHeight ? n.top - b.bottom : 9999; });
  await p.getByText("Gmail, Google Calendar and Drive").click(); await press("", ""); t.ok("an empty box says so next to the button", (await p.innerText("#note")).includes("Client ID") && Math.abs(await gap()) < 60, await gap());
  await press("wrong", "x"); await p.waitForFunction(() => /isn't a Google client ID/.test(document.querySelector("#note").textContent)); t.ok("a wrong Google ID says so next to the button", Math.abs(await gap()) < 60, await gap()); errors.length = before;   // (that 400 is on purpose)
  await c.route("https://accounts.google.com/**", (r) => r.fulfill({ contentType: "text/html", body: "Google" })); await press("123-abc.apps.googleusercontent.com", "x"); await p.waitForURL("https://accounts.google.com/**"); t.ok("a right one opens Google", true); });
t.ok("no errors anywhere", !errors.length, [...new Set(errors)].join(" | ")); await finish();
