const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
function note(text, bad) { $("note").textContent = text; $("note").className = bad ? "bad" : ""; $("note").hidden = !text; if (text) $("note").scrollIntoView({ block: "nearest" }); }
async function call(body, button) {
  if (button) button.disabled = true;
  try {
    const r = await fetch("/connect/api", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }), d = await r.json();
    if (!r.ok) throw new Error(d.error);
    if (d.open) { note("Opening the sign-in page…"); location.href = d.open; return d; }
    if (d.servers) draw(d); return d;
  } catch (e) { note(e.message, true); return null; } finally { if (button) button.disabled = false; }
}
const row = (name, about, buttons) => el("li", {}, el("div", {}, el("b", { textContent: name }), el("small", { textContent: about })), ...buttons);
const add = (name, url) => { const b = el("button", { className: "soft", textContent: "Connect", type: "button" }); b.setAttribute("aria-label", "Connect " + name); b.onclick = async () => { const d = await call({ action: "connect", name, url }, b); if (d?.added) note(`Connected. It has ${d.added} tools. Try @${name.toLowerCase().replace(/[^a-z0-9_-]+/g, "-").slice(0, 21)} in a chat.`); }; return b; };
function draw(d) {
  $("mine").hidden = !d.servers.length;
  $("list").replaceChildren(...d.servers.map((s) => { const b = el("button", { className: "plain", textContent: "Remove", type: "button" }); b.setAttribute("aria-label", "Remove " + s.name); b.onclick = () => confirm(`Remove @${s.name} and forget its sign-in?`) && call({ action: "remove", name: s.name }, b); return row("@" + s.name, `${s.tools} ${s.tools === 1 ? "tool" : "tools"}`, [b]); }));
  const have = new Set(d.servers.map((s) => s.name)); $("popular").replaceChildren(...d.popular.filter((p) => !have.has(p.name)).map((p) => row(p.name[0].toUpperCase() + p.name.slice(1), p.about, [add(p.name, p.url)])));
}
document.querySelectorAll("form[data-act]").forEach((f) => (f.onsubmit = async (e) => { e.preventDefault(); const d = await call({ action: f.dataset.act, ...Object.fromEntries(new FormData(f)) }, e.submitter); if (d?.added) { note(`Connected. It has ${d.added} tools.`); f.reset(); } }));
$("find").onsubmit = async (e) => { e.preventDefault(); const d = await call({ action: "find", words: new FormData(e.target).get("words") }, e.submitter); if (d) $("found").replaceChildren(...(d.found.length ? d.found.map((s) => row(s.name, `${s.about} From ${s.from}. ${new URL(s.url).host}`, [add(s.name, s.url)])) : [el("li", { textContent: "Nothing found. Try another word." })])); };
function action() {
  const field = (label, name, props) => el("label", { textContent: label }, el("input", { name, required: true, ...props })), m = el("select", { name: "method" }, ...["GET", "POST", "PUT", "PATCH", "DELETE"].map((x) => el("option", { textContent: x }))), drop = el("button", { type: "button", className: "plain", textContent: "Remove" });
  const box = el("div", { className: "action" }, field("What it does", "about", { placeholder: "Get the temperature in a city" }), el("label", { textContent: "Type" }, m), field("Path", "path", { placeholder: "/weather?city={city}" }), drop); drop.onclick = () => { if ($("actions").children.length > 1) box.remove(); }; $("actions").append(box);
}
$("addaction").onclick = action; action();
$("ownform").onsubmit = async (e) => {
  e.preventDefault(); const f = new FormData(e.target), actions = [...$("actions").children].map((a, i) => { const v = (n) => a.querySelector(`[name=${n}]`).value; return { name: v("about").toLowerCase().replace(/[^a-z0-9]+/g, "_").slice(0, 36) || "action_" + (i + 1), about: v("about"), method: v("method"), path: v("path") }; });
  const d = await call({ action: "own", name: f.get("name"), base: f.get("base"), header: f.get("header"), key: f.get("key"), actions }, e.submitter); if (d?.added) note(`Saved. Try @${f.get("name")} in a chat.`);
};
const q = new URLSearchParams(location.search); call({ action: "list" }).then(() => { if (q.get("connected")) note(`Connected. Try @${q.get("connected")} in a chat.`); if (q.get("problem")) note(q.get("problem"), true); if (q.size) history.replaceState(null, "", "/connect"); });
