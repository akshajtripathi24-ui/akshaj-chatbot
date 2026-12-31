// A pretend Ollama, so the browser tests are quick and always get the same answers.
import http from "node:http";
export const extra = [];   // [what you ask, what it says, why it stopped]: a test can add its own answers
export const start = () => new Promise((ok) => {
  const s = http.createServer(async (q, r) => {
    r.setHeader("Access-Control-Allow-Origin", "*"); r.setHeader("Access-Control-Allow-Headers", "*"); if (q.method === "OPTIONS") return r.end();
    let b = ""; for await (const c of q) b += c; b = b ? JSON.parse(b) : {};
    if (q.url === "/api/tags") return r.end(JSON.stringify({ models: [{ name: "test:latest" }] })); if (q.url === "/api/version") return r.end('{"version":"0"}'); if (q.url === "/api/show") return r.end('{"capabilities":["completion"]}');
    if (q.url === "/api/generate") return r.end('{"response":"Hello from the model."}');
    if (b.format?.properties?.tool) { const q = b.messages.at(-1).content, made = /robot-arm/.test(q); return r.end(JSON.stringify({ message: { content: JSON.stringify({ tool: made ? "create_issue" : "none" }) } })); }
    if (b.format?.properties?.title && b.format.properties.repo) return r.end(JSON.stringify({ message: { content: '{"repo":"robot-arm","title":"Fix the claw"}' } }));
    const last = b.messages?.at(-1)?.content || "", own = extra.find(([ask]) => ask.test(last)), say = own ? own[1] : /show everything/.test(last) ? RICH : /long tale/.test(last) ? "Once there was a robot. ".repeat(120) : /counter page/.test(last) ? PANEL : /blink sketch/.test(last) ? "```cpp\nconst int LED = 13;\nvoid setup() { pinMode(LED, OUTPUT); }\nvoid loop() { digitalWrite(LED, HIGH); delay(500); }\n```" : /Blorptown/.test(last) ? "Greta Vane founded it." : /python/i.test(last) ? "Here:\n```python\nprint(6*7)\n```\nIt prints 42." : /table/i.test(last) ? "| City | People |\n|---|---|\n| Rome | 28 |\n| Oslo | 7 |" : "Hello from the model.";
    if (b.stream === false) return r.end(JSON.stringify({ message: { content: say } }));
    for (const w of say.match(/[\s\S]{1,12}/g)) { r.write(JSON.stringify({ message: { content: w } }) + "\n"); await new Promise((k) => setTimeout(k, 15)); }
    r.end(JSON.stringify({ done: true, done_reason: own?.[2] || "stop", eval_count: 9, eval_duration: 1e9 }) + "\n");
  }); s.listen(11434, "127.0.0.1", () => ok(s));
});
const RICH = "# Big title\n## Small title\nSome **bold** and *slanted* words, `code` and ~~old~~.\n- first\n- second\n1. one\n2. two\n\n| Part | Price |\n|---|---|\n| Motor | 12 |\n\nThe half is $\\frac{1}{2}$ and the root is $\\sqrt{x^2}$. It costs $5 and $10.\n\n```python\n# hi\nfor i in range(3):\n    print(\"a\", i)\n```\n<img src=x onerror=\"window.hacked=1\"><script>window.hacked=1</script>\nThe end.";
// A small app that also tries to get at your things. It writes what it could reach.
const PANEL = "Here:\n```html\n<!doctype html><html><head><title>Counter</title></head><body><button id=b>0</button><p id=got></p><script>b.onclick = () => b.textContent++;\nconst got = []; try { got.push('page ' + parent.document.title); } catch { } try { if (document.cookie) got.push('cookie'); } catch { } try { localStorage.x = 1; got.push('storage'); } catch { }\nfetch('http://localhost:8792/api/files').then(() => got.push('files')).catch(() => { }).finally(() => { document.getElementById('got').textContent = got.length ? 'reached: ' + got : 'reached nothing'; });</script></body></html>\n```";
// A pretend GitHub connector. used = the tools that really ran
export const connector = (port) => new Promise((ok) => {
  const used = [], tools = [["get_me", "My GitHub user", [], true], ["search_repositories", "Find repositories", ["query"], true], ["create_issue", "Create an issue in a repository", ["repo", "title"], false]].map(([name, description, props, readOnlyHint]) => ({ name, description, inputSchema: { type: "object", properties: Object.fromEntries(props.map((x) => [x, { type: "string" }])) }, annotations: { readOnlyHint } }));
  http.createServer(async (q, r) => {
    let b = ""; for await (const c of q) b += c; b = JSON.parse(b || "{}"); const n = b.params?.name; if (b.method === "tools/call") used.push(n);
    const result = b.method === "tools/list" ? { tools } : b.method === "tools/call" ? { content: [{ type: "text", text: n === "get_me" ? '{"login":"sam-dev"}' : n === "create_issue" ? "Issue 1 is made" : "robot-arm" }] } : {};
    r.setHeader("Content-Type", "application/json"); r.end(JSON.stringify({ jsonrpc: "2.0", id: b.id, result }));
  }).listen(port, "127.0.0.1", () => ok(used));
});
export function checker() {
  const bad = []; let good = 0;
  return { bad, ok(name, pass, more = "") { if (pass) good++; else bad.push(name + (more ? ": " + String(more).slice(0, 1500) : "")); console.log((pass ? "ok   " : "FAIL ") + name + (pass ? "" : "  " + String(more).slice(0, 1500))); }, end() { console.log(`\n${good} passed, ${bad.length} failed`); process.exit(bad.length ? 1 : 0); } };
}
export const sideways = (p) => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
