// Swaps the page's emojis for line icons, and tidies the layout. The Pi's own page still does all the work.
(() => {
  const P = {
    chat: '<path d="M5 6.5h14v9H11l-4 3.5v-3.5H5z"/>', folder: '<path d="M4 7.5a1.5 1.5 0 0 1 1.5-1.5H10l2 2.5h6.5A1.5 1.5 0 0 1 20 10v7a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17z"/>', image: '<rect x="4" y="5" width="16" height="14" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M5 17l5-4 3 2.5 3-3 3.5 3"/>',
    train: '<path d="M5 19v-9M12 19V5M19 19v-6"/>', calc: '<rect x="6" y="4" width="12" height="16" rx="2.5"/><path d="M9 8h6M9 12h.01M12 12h.01M15 12h.01M9 16h.01M12 16h.01M15 16h.01"/>', bot: '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V4.5M9.5 13h.01M14.5 13h.01" />', flask: '<path d="M10 4.5h4M11 4.5v5L6 18a1.3 1.3 0 0 0 1.2 2h9.6A1.3 1.3 0 0 0 18 18l-5-8.500v-5"/>',
    gear: '<circle cx="12" cy="12" r="3"/><path d="M12 4v2.500M12 17.500V20M4 12h2.500M17.500 12H20M6.300 6.300l1.800 1.800M15.900 15.900l1.800 1.800M17.700 6.300l-1.800 1.800M8.100 15.900l-1.800 1.800"/>', info: '<circle cx="12" cy="12" r="8"/><path d="M12 11v5M12 8h.01"/>', book: '<path d="M12 7c-2-1.500-4.500-1.500-7-1v12c2.500-.5 5-.5 7 1 2-1.500 4.500-1.500 7-1V6c-2.500-.5-5-.5-7 1zM12 7v12"/>', search: '<circle cx="11" cy="11" r="6"/><path d="M19.500 19.500l-4-4"/>',
    link: '<path d="M10 14l4-4M8.500 11.500L7 13a3 3 0 0 0 4.200 4.200l1.500-1.500M15.500 12.500L17 11a3 3 0 0 0-4.200-4.200l-1.500 1.500"/>', print: '<path d="M7 9V5h10v4M7 16H5v-6h14v6h-2M8 14h8v5H8z"/>', down: '<path d="M12 5v10M8 11.500l4 4 4-4M5 19.500h14"/>', up: '<path d="M12 19V5M6 11l6-6 6 6"/>', edit: '<path d="M5 19l1-4L16 5l3 3L9 18z"/>', trash: '<path d="M5 7.500h14M10 7.500V5h4v2.500M7 7.500l.8 11.500h8.400L17 7.500M10.500 11v5M13.500 11v5"/>',
    star: '<path d="M12 4.500l2.300 4.700 5.200.7-3.800 3.600.9 5.100L12 16.200l-4.600 2.400.9-5.100-3.800-3.600 5.200-.7z"/>', clip: '<path d="M8.500 12.500l5-5a2.500 2.500 0 0 1 3.500 3.500l-6.500 6.500a4 4 0 0 1-5.700-5.700L11 5.500"/>', camera: '<path d="M4 8.500h3.500L9 6h6l1.500 2.500H20V18H4z"/><circle cx="12" cy="13" r="3"/>', screen: '<rect x="4" y="5" width="16" height="11" rx="2"/><path d="M9 19.500h6"/>', mic: '<rect x="9" y="4" width="6" height="10" rx="3"/><path d="M6 11.500a6 6 0 0 0 12 0M12 18v2.500"/>',
    sound: '<path d="M4 10v4h3l5 4V6L7 10zM16 9.500a4 4 0 0 1 0 5"/>', bulb: '<path d="M9.500 17.500h5M10.500 20.500h3M12 3.500a5.700 5.700 0 0 0-3.400 10.300c.6.500.9 1 .9 1.700h5c0-.7.300-1.200.9-1.700A5.700 5.700 0 0 0 12 3.500z"/>', spark: '<path d="M12 4l1.800 5.200L19 11l-5.200 1.800L12 18l-1.800-5.200L5 11l5.200-1.800z"/>', check: '<path d="M5.500 12.500l4 4 9-9"/>', cross: '<path d="M7 7l10 10M17 7L7 17"/>', warn: '<path d="M12 5l8 14H4zM12 10.500v4M12 16.800h.01"/>',
    clock: '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>', pause: '<path d="M9 6v12M15 6v12"/>', stop: '<rect x="7" y="7" width="10" height="10" rx="2"/>', play: '<path d="M8 5.500l10 6.500-10 6.500z"/>', retry: '<path d="M19 12a7 7 0 1 1-2.200-5.100M19 4v4h-4"/>', plug: '<path d="M9 4v4M15 4v4M7 8h10v3a5 5 0 0 1-10 0zM12 16v4"/>', chart: '<path d="M4.500 5v14h15M8 15l3.500-4 3 2.500L19 8"/>', doc: '<path d="M7 4h7l4 4v12H7zM14 4v4h4M10 12h5M10 15.500h5"/>', copy: '<rect x="8" y="8" width="11" height="12" rx="2.500"/><path d="M15 8V6a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h1"/>',
    person: '<circle cx="12" cy="8.500" r="3.500"/><path d="M5.500 19.500a6.500 6.500 0 0 1 13 0"/>', people: '<circle cx="9" cy="9" r="3"/><path d="M3.500 18.500a5.500 5.500 0 0 1 11 0M15.500 6.500a3 3 0 0 1 0 5.500M17 14a5.500 5.500 0 0 1 3.500 4.500"/>', target: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.500"/>', bell: '<path d="M6.500 16.500V11a5.500 5.500 0 0 1 11 0v5.500l1.500 1.500H5zM10.500 20.500h3"/>', flag: '<path d="M6 20V5h11l-2.500 4 2.500 4H6"/>', lock: '<rect x="6" y="11" width="12" height="8.500" rx="2"/><path d="M8.500 11V8.500a3.500 3.500 0 0 1 7 0V11"/>', shield: '<path d="M12 4l7 2.500V12c0 4-3 6.500-7 8-4-1.500-7-4-7-8V6.500z"/>', hand: '<path d="M8 12V7a1.300 1.300 0 0 1 2.600 0v4V5.500a1.300 1.300 0 0 1 2.600 0V11V6.500a1.300 1.300 0 0 1 2.600 0V14a6 6 0 0 1-11 3.300L4.500 14c1-1.200 2.300-.8 3.500 1"/>',
    pin: '<path d="M9 4h6l-1 6 3 3H7l3-3zM12 13v7"/>', puzzle: '<path d="M5 9h4a2 2 0 1 1 4 0h4v4a2 2 0 1 0 0 4v2.500H5z"/>', eye: '<path d="M3.500 12S6.500 6.500 12 6.500 20.500 12 20.500 12 17.500 17.500 12 17.500 3.500 12 3.500 12z"/><circle cx="12" cy="12" r="2.500"/>', bolt: '<path d="M13 4L6 13.500h5L10 20l7-9.500h-5z"/>', music: '<path d="M9 18V6l10-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="16.500" cy="16" r="2.500"/>', globe: '<circle cx="12" cy="12" r="8"/><path d="M4 12h16M12 4c2.500 2.500 3.500 5 3.500 8s-1 5.500-3.500 8c-2.500-2.500-3.500-5-3.500-8s1-5.500 3.500-8z"/>', phone: '<rect x="8" y="4" width="8" height="16" rx="2"/><path d="M11.500 17h1"/>', key: '<circle cx="8.500" cy="14.500" r="3.500"/><path d="M11 12l7-7M15.500 7.500l2.500 2.500"/>', pad: '<rect x="3.500" y="7" width="17" height="11" rx="4.500"/><path d="M8 10.500v4M6 12.500h4M15 11.500h.01M17.500 13.500h.01"/>', smile: '<circle cx="12" cy="12" r="8"/><path d="M9 14a4 4 0 0 0 6 0M9.500 10h.01M14.500 10h.01"/>', film: '<rect x="4" y="6" width="16" height="12" rx="2"/><path d="M8 6v12M16 6v12"/>',
    cube: '<path d="M12 4l7 4v8l-7 4-7-4V8zM5 8l7 4 7-4M12 12v8"/>', theme: '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>', tool: '<path d="M14.500 5a4 4 0 0 0-3.800 5.300L5 16l3 3 5.700-5.700A4 4 0 0 0 19 9.500l-2.500 1.500-2-2z"/>', dot: '<circle cx="12" cy="12" r="4" fill="currentColor"/>', temp: '<path d="M10 13.500V6a2 2 0 0 1 4 0v7.500a4 4 0 1 1-4 0z"/>', thumb: '<path d="M8 11l3.500-6c1.500 0 2 1 1.700 2.500L12.700 10H18l-1.200 8H8zM5 11h3v7H5z"/>', thumbdown: '<path d="M8 13l3.500 6c1.500 0 2-1 1.700-2.500L12.700 14H18l-1.200-8H8zM5 6h3v7H5z"/>', home: '<path d="M5 11l7-6 7 6v8.500h-5V14h-4v5.500H5z"/>', incog: '<circle cx="8" cy="14.500" r="3"/><circle cx="16" cy="14.500" r="3"/><path d="M11 14.500h2M4.500 10h15M8 10l1.500-4.500h5L16 10"/>', plus: '<path d="M12 5v14M5 12h14"/>', more: '<path d="M6 12h.01M12 12h.01M18 12h.01" stroke-width="2.600"/>', right: '<path d="M10 7l5 5-5 5"/>',
  };
  const M = {}; const map = (icon, list) => { for (const e of list.split(" ")) M[e] = icon; };
  map("smile", "😀"); map("chat", "💬 🗣 💭"); map("folder", "📁 📂 🗂 🗄"); map("image", "🎨 🖼 🖌"); map("retry", "🔁 🔄 ♻ 🔀"); map("calc", "🧮 🔢"); map("bot", "🤖"); map("flask", "🔬 🧪 ⚗"); map("gear", "⚙ 🎚"); map("info", "ℹ ❓"); map("book", "📚 📖 📒 📓 📘 📗 📙 📕"); map("search", "🔎 🔍"); map("link", "🔗"); map("print", "🖨"); map("down", "⬇"); map("up", "⬆ ↑"); map("edit", "✏ ✍ 📝 ✎"); map("trash", "🗑 🧹"); map("star", "⭐ ☆ ★ 🏆"); map("clip", "📎"); map("camera", "📷 🎥"); map("screen", "🖥 💻"); map("mic", "🎤 🎙"); map("sound", "🔊 🔈 👂"); map("bulb", "💡 🤔 🧠"); map("spark", "✨"); map("check", "✅ ☑ ✓"); map("cross", "❌ ✕"); map("warn", "⚠"); map("clock", "⏳ ⏰ ⏱ ⏲ 🕰 🕘"); map("pause", "⏸"); map("stop", "⏹ 🛑 ■"); map("play", "▶"); map("plug", "🔌 🪝"); map("chart", "📈 📊"); map("doc", "📄 📑 📜 🧾 📋"); map("person", "👤 👻"); map("people", "👪 👥 👨"); map("target", "🎯"); map("bell", "🔔"); map("flag", "🚩"); map("lock", "🔒 🔐"); map("shield", "🛡"); map("hand", "✋"); map("pin", "📌 📍"); map("puzzle", "🧩"); map("eye", "👁 👀"); map("bolt", "⚡"); map("globe", "🌍 🌐 🗺"); map("phone", "📱"); map("key", "🔑"); map("film", "🎬"); map("theme", "🌓 🌙 ☀"); map("tool", "🧰 🛠 🔧"); map("spark", "🚀 🪐"); map("flask", "🧬"); map("book", "🏛"); map("target", "🪤"); map("dot", "🟢 🟡 🔴 🔵"); map("temp", "🌡"); map("thumb", "👍"); map("thumbdown", "👎"); map("home", "🏠"); map("cube", "🧊 📐"); map("incog", "🕶"); map("plus", "＋ ➕"); map("more", "⋯"); map("train", "🏋");
  const LABEL = { "✅": "Yes", "❌": "No", "⚠": "Warning", "🟢": "Good", "🟡": "Likely", "🔴": "Problem" }, COLOR = { "✅": "good", "❌": "bad", "⚠": "warn", "🟢": "good", "🟡": "warn", "🔴": "bad" };
  const NS = "http://www.w3.org/2000/svg", EMOJI = /(?:\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*|[＋✕✓☆★⋯✎☑■])\uFE0F?/gu, HAS = new RegExp(EMOJI.source, "u");
  const icon = (name, e) => { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "ico-l"); if (LABEL[e]) { s.setAttribute("role", "img"); s.setAttribute("aria-label", LABEL[e]); s.style.color = `var(--${COLOR[e]})`; } else s.setAttribute("aria-hidden", "true"); s.innerHTML = P[name]; return s; };
  const strip = (t) => t.replace(EMOJI, "").replace(/ {2,}/g, " ").trimStart();
  // Emojis that people chose stay: profile pictures, reactions, and what's written in a message.
  const KEEP = "textarea, input, script, style, pre, code, .bubble.you .text, .avatar, .chatpic, .reacts .act:not(.reactadd), .emojis, #brandlogo, .skin-keep, svg";
  function swap(node) {
    const el = node.parentElement, t = node.nodeValue;
    if (!el || !HAS.test(t) || el.closest(KEEP)) return;
    if (el.closest("option, title")) { node.nodeValue = strip(t); return; }
    const inAnswer = el.closest(".bubble.ai") && !el.closest(".fix, .acts, details, button, .model3d"), out = document.createDocumentFragment(); let at = 0;
    for (const m of t.matchAll(EMOJI)) {
      const e = m[0].replace(/\uFE0F/g, ""), name = M[e] || M[[...e][0]]; if (inAnswer && !name) continue;
      out.append(t.slice(at, m.index)); at = m.index + m[0].length;
      if (name) out.append(icon(name, e)); else if (t[at] === " ") at++;
    }
    if (at) { out.append(t.slice(at)); node.replaceWith(out); }
  }
  function tidy(root) {
    if (root.nodeType === 3) return swap(root); if (root.nodeType !== 1) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), list = []; while (w.nextNode()) list.push(w.currentNode); list.forEach(swap);
    for (const e of [root, ...root.querySelectorAll("[title], [placeholder], [aria-label]")]) for (const a of ["title", "placeholder", "aria-label"]) { const v = e.getAttribute?.(a); if (v && HAS.test(v)) e.setAttribute(a, strip(v)); }
  }
  const $ = (id) => document.getElementById(id), real = window.fetch;
  tidy(document.body); document.title = strip(document.title);
  new MutationObserver((all) => { for (const m of all) { if (m.type === "characterData") swap(m.target); else m.addedNodes.forEach(tidy); } }).observe(document.body, { childList: true, subtree: true, characterData: true });

  // The text size setting didn't reach the chat, and the accent colors were too pale for the light theme.
  const look = window.applyLook, theme = window.applyTheme, DEEP = { violet: "#6d28d9", green: "#15803d", orange: "#b45309", pink: "#be185d" };
  const fit = () => { const r = document.documentElement, c = DEEP[localStorage.getItem("apcolor")], n = { 14: "14.5px", 17: "18px", 19: "21px" }[localStorage.getItem("apsize")]; n ? r.style.setProperty("--chat", n) : r.style.removeProperty("--chat"); if (c && r.dataset.theme === "light") { r.style.setProperty("--accent", c); r.style.setProperty("--grad", c); } };
  window.applyLook = () => { look(); fit(); }; window.applyTheme = () => { theme(); look(); fit(); }; fit();

  const settings = $("tab-settings");
  if (settings) { const b = document.createElement("button"); b.type = "button"; b.id = "skin-connect"; b.innerHTML = '<span class="ico"></span>Connectors'; b.firstChild.append(icon("plug")); b.onclick = () => (location.href = "/connect"); settings.before(b); const v = document.createElement("button"); v.type = "button"; v.id = "skin-video"; v.innerHTML = '<span class="ico"></span>Video'; v.firstChild.append(icon("film")); v.onclick = () => (location.href = "/video"); b.before(v); const w = document.createElement("button"); w.type = "button"; w.id = "skin-games"; w.innerHTML = '<span class="ico"></span>Games'; w.firstChild.append(icon("pad")); const y = document.createElement("button"); y.type = "button"; y.id = "skin-parts"; y.innerHTML = '<span class="ico"></span>Parts'; y.firstChild.append(icon("cube")); y.onclick = () => (location.href = "/parts"); b.before(y); w.onclick = () => (location.href = "/games"); b.before(w); const n = document.createElement("button"); n.type = "button"; n.id = "skin-network"; n.innerHTML = '<span class="ico"></span>Network'; n.firstChild.append(icon("globe")); n.onclick = () => (location.href = "/network"); w.before(n); const m = document.createElement("button"); m.type = "button"; m.id = "skin-music"; m.innerHTML = '<span class="ico"></span>Music'; m.firstChild.append(icon("music")); m.onclick = () => (location.href = "/music"); n.before(m); const z = document.createElement("button"); z.type = "button"; z.id = "skin-write"; z.innerHTML = '<span class="ico"></span>Writing'; z.firstChild.append(icon("edit")); z.onclick = () => (location.href = "/write"); v.before(z); }
  // Settings has more than 30 cards, so they're shown one group at a time. Searching still looks through all of them.
  const page = $("page-settings"), GROUPS = {
    You: /profile|use the AI|quiz progress|AI time/i, Look: /appearance|voice/i, Memory: /memory|my facts|knows about/i, Skills: /^\s*skills/i, Family: /family/i, Apps: /connectors|my own projects|browser helper|coding|smart home|MCP|API keys/i,
    Files: /your files|artifacts|reports|back up/i, Security: /email|password|activity|two-step|devices|sign out/i, Computer: /.*/ };
  if (page && $("setsearch")) {
    const bar = document.createElement("div"); bar.id = "skin-groups"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Settings groups"); $("setsearchbox").append(bar);
    const cards = () => [...page.querySelectorAll("section.card")].filter((c) => !["mycard", "setguest", "storecard", "tunecard"].includes(c.id)), groupOf = (c) => { const t = c.querySelector("h2")?.textContent || ""; return Object.keys(GROUPS).find((g) => GROUPS[g].test(t)); };
    for (const id of ["storecard", "tunecard"]) $(id)?.classList.add("skin-never");   // these move a Pi's SD card data and tune llama.cpp: not for a PC
    let now = "You";
    const show = () => {
      const guest = !$("setguest").classList.contains("hide"), looking = $("setsearch").value.trim(); bar.classList.toggle("hide", guest || !!looking);
      for (const c of cards()) c.classList.toggle("skin-off", !looking && !guest && groupOf(c) !== now); $("mycard").classList.toggle("skin-off", !looking && now !== "You");
      for (const b of bar.children) b.setAttribute("aria-pressed", String(b.textContent === now));
    };
    for (const g of Object.keys(GROUPS)) { const b = document.createElement("button"); b.type = "button"; b.textContent = g; b.onclick = () => { now = g; show(); }; bar.append(b); }
    $("setsearch").addEventListener("input", show); settings.addEventListener("click", () => setTimeout(show, 50)); new MutationObserver(show).observe($("setguest"), { attributes: true, attributeFilter: ["class"] }); show();
    const old = $("mcpcard"); if (old) { const h = old.querySelector("h2"), p = document.createElement("p"), a = document.createElement("a"); p.className = "muted"; a.href = "/connect"; a.textContent = "Connectors page"; p.append("Connect GitHub, Google, Notion and more, or build your own, on the ", a, "."); for (const x of [...old.children]) if (x !== h) x.classList.add("skin-off"); h.textContent = "Online connectors (MCP)"; h.after(p); }
  }
  // The three experiments go under one "Experiments" button, so the menu stays short.
  const tabs = document.querySelector(".tabs"), labs = ["tab-math", "tab-bot", "tab-col"].map($);
  if (tabs && labs.every(Boolean)) {
    const b = document.createElement("button"); b.id = "skin-labs"; b.type = "button"; b.setAttribute("aria-expanded", "false"); b.innerHTML = '<span class="ico"></span>Experiments'; b.firstChild.append(icon("right"));
    labs[0].before(b); labs.forEach((x) => x.classList.add("lab")); b.onclick = () => b.setAttribute("aria-expanded", String(tabs.classList.toggle("labs")));
    const tools = ["write", "video", "parts", "music", "network", "games"].map((x) => $("skin-" + x)).filter(Boolean);     // (as single buttons they left no room for the chats)
    if (tools.length) { const t = document.createElement("button"); t.id = "skin-tools"; t.type = "button"; t.innerHTML = '<span class="ico"></span>Tools'; t.firstChild.append(icon("right")); tools[0].before(t); tools.forEach((x) => x.classList.add("tool")); const open = (on) => { tabs.classList.toggle("tools", on); t.setAttribute("aria-expanded", String(on)); try { localStorage.setItem("skin-tools", on ? "1" : ""); } catch { /* private window */ } }; t.onclick = () => open(!tabs.classList.contains("tools")); open(localStorage.getItem("skin-tools") === "1"); }
  }
  // The chat's ten buttons become three, plus a menu with the rest.
  const head = document.querySelector(".chathead"), rest = ["chatstar", "chatfolder", "chatrename", "chatshare", "chatprint", "chatexport", "exportmenu", "chatdelete"].map($);
  if (head && rest.every(Boolean)) {
    const box = document.createElement("div"), b = document.createElement("button"); box.id = "skin-more"; box.className = "hide"; b.className = "iconbtn"; b.id = "skin-morebtn"; b.type = "button"; b.title = "Chat options"; b.setAttribute("aria-label", "Chat options"); b.setAttribute("aria-expanded", "false"); b.append(icon("more")); box.append(...rest); head.append(b, box);
    const show = (yes) => { box.classList.toggle("hide", !yes); b.setAttribute("aria-expanded", String(yes)); };
    b.onclick = (e) => { e.stopPropagation(); show(box.classList.contains("hide")); };
    document.addEventListener("click", (e) => { if (!box.contains(e.target) || (e.target.closest("button") && !e.target.closest("#chatexport"))) show(false); }); document.addEventListener("keydown", (e) => { if (e.key === "Escape") show(false); });
  }
  // Hide the sidebar on a computer, for more room. (Ctrl+B does it too.)
  const side = document.querySelector(".side"), brand = side?.querySelector(".brand");
  if (side && brand) {
    const mk = (id, title) => { const b = document.createElement("button"); b.id = id; b.type = "button"; b.className = "iconbtn"; b.title = title; b.setAttribute("aria-label", title); b.innerHTML = '<svg viewBox="0 0 24 24" class="ico-l" aria-hidden="true"><rect x="4" y="5" width="16" height="14" rx="2.5"></rect><path d="M9.500 5v14"></path></svg>'; return b; };
    const hide = mk("skin-hide", "Hide the sidebar"), back = mk("skin-back", "Show the sidebar"); brand.append(hide); document.body.append(back);
    const slim = (on, focus) => { document.body.classList.toggle("slim", on); try { localStorage.setItem("skin-slim", on ? "1" : ""); } catch { /* private window */ } if (focus) (on ? back : hide).focus(); };
    hide.onclick = () => slim(true, true); back.onclick = () => slim(false, true); slim(localStorage.getItem("skin-slim") === "1");
    document.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === "b") { e.preventDefault(); slim(!document.body.classList.contains("slim")); } if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") slim(false); });
  }
  // "Jump to latest" stays just above the message box, however tall that is. (It was drawn over its edge.)
  const composer = document.querySelector(".composer"); if (composer && window.ResizeObserver) new ResizeObserver(() => document.documentElement.style.setProperty("--composer", composer.offsetHeight + "px")).observe(composer);
  // Search inside the open chat. A hit in the chat list opens its chat at the right spot. (It used to open at the end.)
  const log = $("chatlog"), menuBox = $("skin-more");
  if (log && menuBox) {
    const bar = document.createElement("div"), open = document.createElement("button"); open.className = "iconbtn"; open.id = "skin-findbtn"; open.type = "button"; open.textContent = "Search in this chat"; menuBox.prepend(open);
    bar.id = "skin-find"; bar.className = "hide"; bar.setAttribute("role", "search"); bar.innerHTML = '<input type="search" id="skin-findin" placeholder="Search in this chat" aria-label="Search in this chat"><span id="skin-findn" role="status"></span><button type="button" class="ghost small" id="skin-findup" aria-label="The one before">\u2191</button><button type="button" class="ghost small" id="skin-finddown" aria-label="The next one">\u2193</button><button type="button" class="ghost small" id="skin-findx">Close</button>'; log.before(bar);
    let at = 0; const marks = window.CSS?.highlights && window.Highlight;
    const hits = (words) => {
      const out = [], want = words.trim().toLowerCase(); if (want.length < 2) return out;
      for (const b of log.querySelectorAll(".bubble")) { const w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT, (n) => (n.parentElement.closest(".acts, .stamp, .suggest, button, svg") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT)); let n; while ((n = w.nextNode())) { const t = n.nodeValue.toLowerCase(); let i = -1; while ((i = t.indexOf(want, i + 1)) >= 0 && out.length < 500) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + want.length); out.push(r); } } }
      return out;
    };
    const go = (step) => {
      const all = hits($("skin-findin").value), n = all.length; at = n ? (((at + step) % n) + n) % n : 0; $("skin-findn").textContent = $("skin-findin").value.trim().length < 2 ? "" : n ? `${at + 1} of ${n}` : "Nothing found";
      if (marks) { CSS.highlights.set("skin-found", new Highlight(...all)); CSS.highlights.set("skin-here", new Highlight(...all.slice(at, at + 1))); }
      if (n) { const r = all[at].getBoundingClientRect(), l = log.getBoundingClientRect(); log.scrollTo({ top: log.scrollTop + r.top - l.top - l.height / 3, behavior: "instant" }); }
      return n;
    };
    const close = () => { bar.classList.add("hide"); if (marks) { CSS.highlights.delete("skin-found"); CSS.highlights.delete("skin-here"); } };
    const start = (words) => { bar.classList.remove("hide"); $("skin-findin").value = words; at = 0; go(0); };
    open.onclick = () => { start(String(getSelection()).slice(0, 60)); $("skin-findin").focus(); }; $("skin-findin").oninput = () => { at = 0; go(0); }; $("skin-findup").onclick = () => go(-1); $("skin-finddown").onclick = () => go(1); $("skin-findx").onclick = () => { close(); $("chatin").focus(); };
    $("skin-findin").onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); go(e.shiftKey ? -1 : 1); } else if (e.key === "Escape") { e.stopPropagation(); close(); $("chatin").focus(); } };
    $("chatlist").addEventListener("click", close); $("chatnew").addEventListener("click", close);
    document.addEventListener("click", async (e) => {
      const b = e.target.closest("#msghits [data-chat]"); if (!b) return; const id = b.dataset.chat, words = $("chatsearch").value.trim();
      for (let i = 0; i < 50 && chat?.chat?.id !== id; i++) await new Promise((k) => setTimeout(k, 100));
      await new Promise((k) => setTimeout(k, 250)); if (chat?.chat?.id !== id) return; start(words); if (!hits(words).length) start(words.split(/\s+/).sort((x, y) => y.length - x.length)[0]);
    }, true);
  }
  // What another AI remembers about you: paste it, look at what was found, and keep what's right.
  if ($("memlist")) {
    const d = document.createElement("details"); d.id = "skin-import"; d.innerHTML = '<summary>Bring your memory from another AI</summary><p class="muted">Ask the other AI: <b>Write down everything you remember about me, one fact per line.</b> Then paste its answer here. Nothing is saved until you press Keep.</p><textarea class="field" id="skin-paste" rows="5" aria-label="What the other AI wrote"></textarea><div class="bar"><button type="button" class="small" id="skin-look">Look at it</button></div><div id="skin-seen" role="status"></div>'; $("memlist").before(d);
    const call = async (b) => { const r = await fetch("/pc/memory", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) }), j = await r.json(); if (!r.ok) throw new Error(j.error); return j; };
    $("skin-look").onclick = async () => {
      const out = $("skin-seen"); try { const { found } = await call({ do: "look", text: $("skin-paste").value }); out.replaceChildren(); if (!found.length) return void (out.textContent = "I found no facts in that. Paste one fact per line.");
        for (const f of found) { const l = document.createElement("label"), c = document.createElement("input"), t = document.createElement("span"); c.type = "checkbox"; c.checked = f.ok; c.disabled = !f.ok; c.value = f.text; t.textContent = f.text + (f.ok ? "" : ` (left out: ${f.why})`); if (!f.ok) t.className = "muted"; l.append(c, t); out.append(l); }
        const b = document.createElement("button"); b.type = "button"; b.className = "small"; b.id = "skin-keep"; b.textContent = "Keep these"; out.append(b);
        b.onclick = async () => { b.disabled = true; try { const r = await call({ do: "add", keep: [...out.querySelectorAll("input:checked")].map((x) => x.value) }); out.textContent = `Saved ${r.added} ${r.added === 1 ? "thing" : "things"}.` + (r.full ? " Your memory is full (100 things), so the rest was left out." : ""); $("skin-paste").value = ""; loadMemory(); } catch (x) { out.textContent = x.message; } };
      } catch (x) { out.textContent = x.message; }
    };
  }
  // A way to the page for programs, next to the API keys
  if ($("keylist")) { const p = document.createElement("p"); p.innerHTML = '<a href="/programs">How to use a key in your own program</a>'; $("keylist").after(p); }
  const send = $("chatsend"), stop = $("chatstop"); if (send) send.replaceChildren(icon("up")); if (stop) stop.replaceChildren(icon("stop"));
  // The Pi's page turns every choice into "What is ...?", which broke the buttons that say yes, no or pick an account.
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-choice]"), t = b?.dataset.choice.replace(EMOJI, "").trim(); if (!b || !/^(?:yes\b|no\b|cancel|run it|apply|@)/i.test(t)) return;
    e.stopPropagation(); b.closest(".choices").querySelectorAll("button").forEach((x) => (x.disabled = true)); $("chatin").value = t; sendChat(false);
  }, true);
  // Type @ to pick one of your connectors.
  const say = $("chatin"), slash = $("slashmenu");
  if (say && slash) {
    const box = document.createElement("div"); box.id = "skin-at"; box.className = "hide"; box.setAttribute("role", "listbox"); box.setAttribute("aria-label", "Connectors"); slash.after(box);
    let mine = null, asked = 0, at = 0; const open = () => !box.classList.contains("hide"), close = () => { box.classList.add("hide"); say.removeAttribute("aria-activedescendant"); };
    const typed = () => say.value.slice(0, say.selectionStart).match(/(?:^|\s)@([\w-]*)$/), mark = () => [...box.children].forEach((b, i) => { b.setAttribute("aria-selected", String(i === at)); if (i === at) { say.setAttribute("aria-activedescendant", b.id); b.scrollIntoView({ block: "nearest" }); } });
    const pick = (b) => {
      if (!b) return; if (!b.dataset.name) { location.href = "/connect"; return; }
      const end = say.selectionStart, start = end - typed()[1].length, rest = say.value.slice(end).replace(/^ /, ""); say.value = say.value.slice(0, start) + b.dataset.name + " " + rest; const p = start + b.dataset.name.length + 1; close(); say.focus(); say.setSelectionRange(p, p); growBox();
    };
    const show = async () => {
      if (!typed()) return close();
      if (!mine || Date.now() - asked > 20000) { asked = Date.now(); try { const r = await real("/connect/api", { method: "POST", headers: { "Content-Type": "application/json" }, body: '{"action":"list"}' }); mine = r.ok ? (await r.json()).servers : null; } catch { mine = null; } }
      const m = typed(); if (!m || !mine) return close();         // (only the owner has connectors)
      const word = m[1].toLowerCase(), fit = mine.filter((s) => s.name.includes(word)); if (word && !fit.length) return close();
      box.replaceChildren(...[...fit.map((s) => [s.name, "@" + s.name, s.email || `${s.tools} ${s.tools === 1 ? "tool" : "tools"}`]), ...(word ? [] : [["", mine.length ? "Add a connector" : "Connect GitHub, Google and more", ""]])].map(([name, title, more], i) => {
        const b = document.createElement("button"), t = document.createElement("b"), d = document.createElement("small"); b.type = "button"; b.id = "skin-at-" + i; b.tabIndex = -1; b.dataset.name = name; b.setAttribute("role", "option"); t.textContent = title; d.textContent = more; b.append(icon(name ? "plug" : "plus"), t, d);
        b.onmousedown = (e) => e.preventDefault(); b.onclick = () => pick(b); return b;
      })); at = 0; box.classList.remove("hide"); mark();
    };
    say.addEventListener("input", show); say.addEventListener("click", show); say.addEventListener("blur", () => setTimeout(close, 150));
    document.addEventListener("keydown", (e) => {
      if (!open() || e.target !== say || e.isComposing) return; const n = box.children.length;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { at = (at + (e.key === "ArrowDown" ? 1 : n - 1)) % n; mark(); } else if (e.key === "Enter" || e.key === "Tab") pick(box.children[at]); else if (e.key === "Escape") close(); else return;
      e.preventDefault(); e.stopPropagation();
    }, true);
  }
  // Long messages and code: the box takes more, code in your message looks like code, and editing gets a real box (not one line).
  const say2 = $("chatin"); if (say2) say2.maxLength = 8000;
  const codes = (b) => {
    const t = b.firstChild; if (t?.nodeType !== 3 || !t.nodeValue.includes("```")) return; const out = document.createDocumentFragment();
    t.nodeValue.split(/```[\w+#-]*\n?([^]*?)```/).forEach((x, i) => { if (i % 2) { const p = document.createElement("pre"); p.className = "skin-keep"; p.textContent = x.replace(/\n$/, ""); out.append(p); } else if (x.trim()) out.append(x.trim()); }); t.replaceWith(out);
  };
  new MutationObserver(() => { document.querySelectorAll(".bubble.you").forEach(codes); if (!say2.value) $("chatcount").textContent = $("chatcount").textContent.replace(/^\d+ words .*/, ""); }).observe($("chatlog"), { childList: true, subtree: true });
  $("chatlog").addEventListener("click", async (e) => {
    const b = e.target.closest("[data-edit]"); if (!b) return; e.preventDefault(); e.stopPropagation();
    const k = Number(b.dataset.edit), id = chatId, c = (await (await real("/api/chat?id=" + id)).json()).chat, at = k - (c.offset || 0), m = c.messages[at]; if (!m) return;
    const d = document.createElement("dialog"), box = document.createElement("textarea"), p = document.createElement("p"), row = document.createElement("div"), no = document.createElement("button"), yes = document.createElement("button");
    d.id = "skin-edit"; d.setAttribute("aria-label", "Edit your message"); box.value = m.you; box.maxLength = 8000; box.rows = Math.min(16, m.you.split("\n").length + 2); box.setAttribute("aria-label", "Your message");
    p.className = "muted"; p.textContent = at < c.messages.length - 1 ? "The chat goes on from here. The old version is kept, and you can switch back to it." : "You get a new answer."; no.type = yes.type = "button"; no.className = "ghost"; no.textContent = "Cancel"; yes.textContent = "Send"; row.append(no, yes); d.append(box, p, row); document.body.append(d);
    d.onclose = () => { d.remove(); b.isConnected && b.focus(); }; no.onclick = () => d.close();
    yes.onclick = async () => { const text = box.value.trim(); if (!text || text === m.you) return d.close(); yes.disabled = true; try { await post("/api/chat/edit", { chat: id, text, index: k }); d.close(); openChat(id); } catch (x) { p.textContent = x.message; yes.disabled = false; } };
    box.onkeydown = (x) => { if (x.key === "Enter" && (x.ctrlKey || x.metaKey)) yes.click(); }; if (m.you.includes("```")) box.className = "code"; d.showModal(); box.focus(); box.setSelectionRange(0, 0); box.scrollTop = 0;
  }, true);
  // The app was closed: say what to do, and go on by itself when it's back. (The page used to open without its looks, and say nothing.)
  let waiting = false;
  const gone = async () => {
    if (waiting) return; waiting = true;
    try { await real("/api/status"); waiting = false; return; } catch { /* really gone */ }
    const box = document.createElement("div"); box.id = "skin-gone"; box.setAttribute("role", "alert"); box.innerHTML = "<b>Akshaj Chatbot isn't running</b><span>Open it with the shortcut on your desktop. This page goes on by itself.</span>"; document.body.append(box);
    for (;;) { await new Promise((k) => setTimeout(k, 2000)); try { if ((await real("/api/status")).ok) break; } catch { /* still closed */ } }
    if ($("chatin")?.value.trim()) { box.remove(); waiting = false; } else location.reload();
  };
  real("/api/status").catch(gone);
  // The welcome tour sits right above the message box, on your attached files. Once you type or attach something, you know the way.
  const tourOff = () => $("tourskip")?.click();
  $("chatin")?.addEventListener("input", tourOff); $("chatfile")?.addEventListener("change", tourOff); if ($("chatfiles")) new MutationObserver(() => $("chatfiles").childElementCount && tourOff()).observe($("chatfiles"), { childList: true });
  // This computer can't send emails until that's set up, so the page shows the sign-in code (see CODES in app.py).
  window.fetch = async (...a) => {
    const u = String(a[0]?.url || a[0]).split("?")[0]; let r;
    try { r = await real(...a); } catch (e) { if (!/^https?:/.test(u) || u.startsWith(location.origin)) gone(); throw e; }
    if (r.ok && /\/api\/(auth|me)\//.test(u) && !/(guest|logout|device)$/.test(u)) { const { code } = await (await real("/pc/code")).json(); if (code) window.skinCode = code; }
    return r;
  };
})();
