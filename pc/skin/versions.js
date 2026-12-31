// Settings, Computer: updates, older versions, and a small note when there's a new one.
(() => {
  const card = document.getElementById("updcard"), settings = document.getElementById("page-settings"); if (!card || !settings) return;
  settings.append(card);   // it was on the About page, where nobody looks for it
  card.querySelector("h2").textContent = "Updates and versions"; card.querySelector("p").textContent = "Only versions that passed every test on GitHub show up here. Your chats and settings stay, and a copy of them is kept first.";
  document.getElementById("updmsg").parentElement.remove(); const box = document.getElementById("updbox"); box.className = ""; let s = null, busy = false;
  const ask = (body) => post("/pc/versions", body), day = (d) => new Date(d + "T12:00").toLocaleDateString([], { month: "long", day: "numeric", year: "numeric" });
  const what = (r) => `<ul>${r.new.map((n) => `<li>${esc(n)}</li>`).join("")}</ul>${r.setup ? `<p class="muted">${esc(r.setup)}</p>` : ""}`;
  function draw() {
    if (!s) return; const old = box.querySelector("details")?.open, next = s.list.find((r) => r.version === s.newest), rest = s.list.filter((r) => r !== next && !r.now);
    box.innerHTML = `<p>You have <b>version ${esc(s.version)}</b>.${next ? "" : s.checked ? " That's the newest one." : ""}</p>`
      + (next ? `<div class="ver new"><div><b>Version ${esc(next.version)} is ready</b> <span class="muted">${day(next.date)}</span>${what(next)}</div><button class="small" type="button" data-ver="${esc(next.version)}">Update now</button></div>` : "")
      + `<div class="bar"><button class="ghost small" type="button" id="vercheck">Check for updates</button><span class="muted" id="versay" role="status"></span></div><div class="check"><input type="checkbox" id="verauto" ${s.auto ? "checked" : ""}><label for="verauto" style="margin:0">Look for a new version once a day (it only asks GitHub for the newest version)</label></div>`
      + (rest.length ? `<details ${old ? "open" : ""}><summary>Other versions</summary>${rest.map((r) => `<div class="ver"><div><b>Version ${esc(r.version)}</b> <span class="muted">${day(r.date)}</span>${what(r)}</div><button class="ghost small" type="button" data-ver="${esc(r.version)}">Use this one</button></div>`).join("")}</details>` : "");
    document.getElementById("vercheck").onclick = check; document.getElementById("verauto").onchange = async (e) => { s = await ask({ do: "auto", on: e.target.checked }); note(); };
  }
  const say = (t) => { const e = document.getElementById("versay"); if (e) e.textContent = t; };
  async function check() { say("Asking GitHub…"); try { s = await ask({ do: "check" }); draw(); note(); say(s.newest ? "" : "Nothing new."); } catch (e) { say(e.message); } }
  function note() {
    document.getElementById("skin-newver")?.remove(); const at = document.getElementById("mebox"); if (!s?.note || !at || busy) return;
    const n = document.createElement("div"); n.id = "skin-newver"; n.innerHTML = `<button type="button" data-open>Version ${esc(s.newest)} is ready</button><button type="button" data-hide aria-label="Hide this note" title="Hide this note">×</button>`; (getComputedStyle(at.parentElement).flexDirection === "row" ? at.parentElement : at).before(n);
    n.querySelector("[data-open]").onclick = () => { document.getElementById("tab-settings").click(); [...document.querySelectorAll("#skin-groups button")].find((b) => /Computer/.test(b.textContent))?.click(); setTimeout(() => card.scrollIntoView({ block: "start" }), 100); document.body.classList.remove("side-open"); };
    n.querySelector("[data-hide]").onclick = async () => { n.remove(); s = await ask({ do: "hide" }).catch(() => s); };
  }
  async function change(v) {
    const r = s.list.find((x) => x.version === v), back = v !== s.newest;
    if (!confirm(`${back ? `Use version ${v}?` : `Update to version ${v}?`} The app closes and opens again, which takes about a minute.${me.guest ? "" : " Then you sign in again."}${r.alone ? "\n\nThis version is from before this page existed. To come back, run the setup command again." : ""}${me.guest ? "\n\nYou're a guest, so the chat you have open won't be kept." : ""}`)) return;
    try { s = await ask({ do: "switch", version: v }); } catch (e) { toast(e.message); return; }
    busy = true; note(); const d = document.createElement("dialog"); d.id = "skin-switch"; d.innerHTML = `<h2>${back ? "Changing the version" : "Updating"}</h2><p id="skin-step" role="status"></p><p class="muted">Leave this page open. It comes back by itself.</p>`; d.oncancel = (e) => e.preventDefault(); document.body.append(d); d.showModal();
    const step = (t) => { d.querySelector("#skin-step").textContent = t + "…"; }, pause = (ms) => new Promise((ok) => setTimeout(ok, ms)); let down = false; const until = Date.now() + 25 * 60000;
    while (Date.now() < until) {
      if (!down) { try { const x = await fetch("/pc/versions", { cache: "no-store" }).then((y) => y.json()); if (x.error && !x.list) break; if (x.error) { d.remove(); busy = false; s = x; draw(); note(); say(x.error); toast(x.error); return; } step(x.step || "Starting"); if (!x.step && x.version) break; } catch { down = true; step(`Starting version ${v}`); } }
      else { try { if ((await fetch("/api/status", { cache: "no-store" })).ok) break; } catch { /* still closed */ } }
      await pause(600);
    }
    sessionStorage.setItem("skin-switched", "1"); await pause(700); location.reload();
  }
  box.addEventListener("click", (e) => { const b = e.target.closest("[data-ver]"); if (b) change(b.dataset.ver); });
  async function load() {
    let r; try { r = await api("/pc/versions"); } catch (e) { s = null; box.innerHTML = `<p class="muted">${esc(e.message)}</p>`; return null; }
    s = r; draw(); note(); if (r.result) { sessionStorage.removeItem("skin-switched"); toast(r.result.ok ? `You have version ${r.version} now` : `Version ${r.result.version} didn't work here (${r.result.why}), so I put the old one back`); } return r;
  }
  async function hooks() {   // your own scripts: this part was never shown on a PC, because it waited for the Pi's updates
    const at = document.getElementById("hookbox"); if (!at) return;
    try { const h = await api("/api/hooks"); at.innerHTML = `Your own scripts that run when something happens. Put a <code>.py</code> or <code>.ps1</code> file in <code>${esc(h.folder)}</code>, named <code>${h.events.join("</code>, <code>")}</code>. They get details like the chat's title, never its words.<br>${h.hooks.length ? "Installed: " + h.hooks.map((x) => `<code>${esc(x)}</code>`).join(", ") : "None installed."}${h.runs.length ? `<ul>${h.runs.slice(0, 5).map((x) => `<li>${x.ok ? "Worked" : "Failed"}: ${esc(x.event)}, ${x.seconds} s${x.out ? ` <span class="muted">${esc(x.out.slice(0, 100))}</span>` : ""}</li>`).join("")}</ul>` : ""}`; } catch (e) { at.textContent = e.message; }
  }
  window.loadUpd = () => { load(); hooks(); };
  document.getElementById("tab-settings").addEventListener("click", () => { if (me?.signed_in) window.loadUpd(); });
  const begin = setInterval(async () => {   // when the page opens, and once more if the daily look is still going
    if (typeof me === "undefined" || !me?.signed_in) return; clearInterval(begin);
    for (let i = 0; i < 8; i++) { const r = await load(); if (!r || (!r.checking && (r.result || !sessionStorage.getItem("skin-switched")))) break; await new Promise((ok) => setTimeout(ok, 1500)); } sessionStorage.removeItem("skin-switched");
  }, 1000);
})();
