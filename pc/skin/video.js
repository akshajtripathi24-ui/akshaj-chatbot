const $ = (id) => document.getElementById(id), el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
let state = { files: [], jobs: [], tools: [] }, on = [], tool = null, timer = 0, sending = 0;
function note(text, bad) { $("note").textContent = text; $("note").className = bad ? "bad" : ""; $("note").hidden = !text; }
const size = (n) => n >= 1e9 ? (n / 1e9).toFixed(1) + " GB" : n >= 1e6 ? (n / 1e6).toFixed(n < 1e7 ? 1 : 0) + " MB" : Math.max(1, Math.round(n / 1e3)) + " KB";
const time = (s) => { s = Math.round(s); return (s >= 3600 ? Math.floor(s / 3600) + ":" + String(Math.floor(s / 60) % 60).padStart(2, "0") : Math.floor(s / 60)) + ":" + String(s % 60).padStart(2, "0"); };
async function call(body) {
  try {
    const r = await fetch("/video/api", body ? { method: "POST", headers: { "Content-Type": "application/json", "X-Video": "1" }, body: JSON.stringify(body) } : {}), d = await r.json();
    if (!r.ok) throw new Error(d.error); state = { ...state, ...d }; draw(); return true;
  } catch (e) { note(e instanceof TypeError ? "Akshaj Chatbot isn't running. Open it with the shortcut on your desktop, then reload this page." : e.message, true); return false; }
}
function send(file) {                                            // (XMLHttpRequest, because fetch can't say how far a file is)
  return new Promise((done) => {
    const x = new XMLHttpRequest(); x.open("POST", "/video/add"); x.setRequestHeader("X-Video", "1"); x.setRequestHeader("X-File-Name", encodeURIComponent(file.name));
    x.upload.onprogress = (e) => note(`Adding ${file.name}: ${Math.round(100 * e.loaded / e.total)}%`);
    x.onload = () => { let d = {}; try { d = JSON.parse(x.responseText); } catch { /* shown below */ } if (x.status === 200) { state = { ...state, ...d }; on.push(d.id); note(""); draw(); } else note(`${file.name}: ${d.error || "It couldn't be added."}`, true); done(); };
    x.onerror = () => { note(`${file.name}: it couldn't be added. Is Akshaj Chatbot still running?`, true); done(); }; x.send(file);
  });
}
async function add(files) { if (!files.length) return; sending++; if (sending === 1 && !tool) on = []; for (const f of files) await send(f); sending--; }
const shown = new Map();
function card(f) {
  let li = shown.get(f.id);
  if (!li) {
    const url = "/video/file?id=" + f.id, plays = /\.(mp4|m4v|mov|webm|mp3|wav|m4a|ogg|flac)$/i.test(f.name), i = f.info;
    const see = el("div", { className: "see" }, f.kind === "video" && !/\.gif$/i.test(f.name) && plays ? el("video", { src: url + "#t=0.1", controls: true, preload: "metadata", playsInline: true }) : f.kind === "sound" && plays ? el("audio", { src: url, controls: true, preload: "metadata" }) : f.kind === "picture" || /\.gif$/i.test(f.name) ? el("img", { src: url, alt: "" }) : el("span", { textContent: f.kind === "words" ? "Captions" : "No preview for this kind" }));
    const about = [f.kind === "video" && `${i.width} x ${i.height}`, i.seconds && time(i.seconds), size(f.size), f.kind === "video" && !i.sound && "no sound"].filter(Boolean).join(", ");
    const use = el("button", { type: "button", className: "soft" }); use.onclick = () => { on = on.includes(f.id) ? on.filter((x) => x !== f.id) : [...on, f.id]; draw(); };
    const drop = el("button", { type: "button", className: "plain", textContent: "Remove" }); drop.setAttribute("aria-label", "Remove " + f.name); drop.onclick = () => { on = on.filter((x) => x !== f.id); call({ action: "remove", id: f.id }); };
    li = el("li", {}, see, el("b", { textContent: f.name }), el("small", { textContent: about }), el("div", { className: "does" }, use, el("a", { className: "btn", href: url + "&download=1", textContent: "Download" }), drop)); li.use = use; li.see = see; shown.set(f.id, li);
  }
  const n = on.indexOf(f.id); li.classList.toggle("on", n >= 0); li.use.textContent = n >= 0 ? "Picked" : "Pick"; li.use.setAttribute("aria-pressed", String(n >= 0)); li.use.setAttribute("aria-label", (n >= 0 ? "Picked: " : "Pick ") + f.name);
  li.see.querySelector(".num")?.remove(); if (n >= 0 && on.length > 1) li.see.append(el("span", { className: "num", textContent: n + 1 })); return li;
}
function choose(t) {
  tool = tool === t.id ? null : t.id; draw(); if (!tool) return;
  const f = $("choose"); f.replaceChildren(el("h2", { textContent: t.name }), el("p", { className: "dim", textContent: t.about + "." }), el("div", { className: "grid" }, ...t.fields.map((x) => {
    const input = x.type === "pick" ? el("select", {}, ...x.options.map((o) => el("option", { value: o, textContent: o[0].toUpperCase() + o.slice(1) }))) : el("input", { type: "text", inputMode: x.type === "number" ? "decimal" : "text", autocomplete: "off" }); input.name = x.name; input.value = x.default;
    return el("label", { textContent: x.label }, input, ...(x.hint ? [el("small", { textContent: x.hint })] : []));
  })), el("div", {}, el("button", { textContent: t.name }), " ", Object.assign(el("button", { type: "button", className: "plain", textContent: "Never mind" }), { onclick: () => choose(t) })));
  f.scrollIntoView({ block: "nearest", behavior: "smooth" }); f.querySelector("input, select, button").focus({ preventScroll: true });
}
$("choose").onsubmit = async (e) => {
  e.preventDefault(); note(""); if (!on.length) return note("Pick a video first.", true); const b = e.submitter; if (b) b.disabled = true;
  if (await call({ action: "run", tool, files: on, options: Object.fromEntries(new FormData(e.target)) })) { tool = null; draw(); $("jobsbox").scrollIntoView({ block: "nearest", behavior: "smooth" }); } if (b) b.disabled = false;
};
const busy = (j) => j.state === "waiting" || j.state === "working";
let seen = new Set();
function draw() {
  on = on.filter((x) => state.files.some((f) => f.id === x)); const ids = new Set(state.files.map((f) => f.id)); for (const [k, li] of shown) if (!ids.has(k)) { li.remove(); shown.delete(k); }
  state.files.forEach((f, i) => { const li = card(f), now = $("shelf").children[i]; if (now !== li) $("shelf").insertBefore(li, now || null); });
  $("work").hidden = !state.files.length; $("choose").hidden = !tool;
  const names = on.map((x) => state.files.find((f) => f.id === x).name); $("picked").textContent = !on.length ? "Pick a file above first." : on.length === 1 ? "With " + names[0] : "In this order: " + names.map((n, i) => `${i + 1}. ${n}`).join(", ");
  const jobs = state.jobs.filter((j) => busy(j) || j.state === "failed"); $("jobsbox").hidden = !jobs.length; $("jobsbox").querySelector("h2").textContent = jobs.some(busy) ? "Working on it" : "That didn't work";
  $("jobs").replaceChildren(...jobs.map((j) => { const stop = el("button", { type: "button", className: "plain", textContent: busy(j) ? "Stop" : "OK" }); stop.setAttribute("aria-label", (busy(j) ? "Stop " : "Hide this: ") + j.name); stop.onclick = () => call({ action: busy(j) ? "stop" : "hide", id: j.id }); return el("li", {}, el("div", { className: "line" }, el("div", {}, el("b", { textContent: j.name }), el("small", { textContent: j.of }), el("small", { className: j.state === "failed" ? "bad" : "", textContent: j.state === "failed" ? j.note : `${j.note}${j.state === "working" ? ` (${Math.round(j.share * 100)}%)` : ""}` })), stop), ...(busy(j) ? [el("progress", { max: 1, value: j.share })] : [])); }));
  for (const j of state.jobs) if (j.state === "done" && !seen.has(j.id)) { if (seen.ready) note(`${j.name}: done. The new file is first in the list.`); seen.add(j.id); } seen.ready = true;
  if ($("tools").childElementCount === 0 && state.tools.length) for (const g of [...new Set(state.tools.map((t) => t.group))]) $("tools").append(el("h3", { textContent: g }), el("div", { className: "tools" }, ...state.tools.filter((t) => t.group === g).map((t) => { const b = el("button", { type: "button" }, el("span", { textContent: t.name }), el("small", { textContent: t.about })); b.dataset.tool = t.id; b.onclick = () => choose(t); return b; })));
  for (const b of document.querySelectorAll("[data-tool]")) b.setAttribute("aria-pressed", String(b.dataset.tool === tool));
  clearTimeout(timer); if (state.jobs.some(busy)) timer = setTimeout(() => call(), 700);
}
const drop = $("drop"); drop.onclick = () => $("pick").click(); drop.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("pick").click(); } };
$("pick").onchange = (e) => { add([...e.target.files]); e.target.value = ""; };
for (const n of ["dragenter", "dragover"]) document.addEventListener(n, (e) => { e.preventDefault(); drop.classList.add("over"); });
for (const n of ["dragleave", "drop"]) document.addEventListener(n, (e) => { e.preventDefault(); if (n === "drop" || !e.relatedTarget) drop.classList.remove("over"); });
document.addEventListener("drop", (e) => add([...e.dataTransfer.files]));
call().then(() => { const t = state.tools.find((x) => x.id === new URLSearchParams(location.search).get("tool")); if (t) choose(t); });
