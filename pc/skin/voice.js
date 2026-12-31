// Reads answers aloud with the good voices. It asks for one or two sentences at a time, so it starts almost right away,
// and the next part is ready before the last one ends.
(() => {
  // What a person would say, in place of what's written.
  const words = (text) => speakable(String(text).replace(/```[\s\S]*?(?:```|$)/g, "\n(code)\n").replace(/!?\[([^\]]+)\]\((?:[^()\s]|\([^)]*\))+\)/g, "$1").replace(/\[\d{1,2}\]/g, "").replace(/\bhttps?:\/\/(?:www\.)?([^\s/)]+)[^\s)]*/g, "$1").replace(/^[ \t]*\|?[ \t:|-]*-{3}[ \t:|-]*$/gm, "").replace(/[ \t]*\|[ \t]*(?=\S)/g, ", ").replace(/^[ \t]*, /gm, "")
    .replace(/^[ \t]*(?:[-*•]|#+)[ \t]+/gm, "").replace(/°\s?C\b/g, " degrees Celsius").replace(/°\s?F\b/g, " degrees Fahrenheit").replace(/(\d)\s?km\/h\b/g, "$1 kilometers per hour").replace(/≈/g, " about ").replace(/→/g, " to ").replace(/≤/g, " at most ").replace(/≥/g, " at least "))
    .replace(/(?:\p{Extended_Pictographic}|\uFE0F|\u200D)+/gu, " ").replace(/[ \t]+/g, " ").replace(/ ([,.!?])/g, "$1");
  const SHORT = /(?:\b(?:Dr|Mr|Mrs|Ms|St|vs|etc|e\.g|i\.e|No)|(?:^|\s)\d{1,2})\.$/;
  function parts(text) {   // [the words]: the first one is short, so the voice starts quickly
    const all = []; for (const line of text.split(/\n+/)) { let s = ""; for (const p of line.trim().split(/(?<=[.!?…]["'”)]?)\s+/)) { s += (s ? " " : "") + p; if (!SHORT.test(s)) { all.push(s); s = ""; } } if (s) all.push(s); }
    const out = []; for (let s of all) {
      if (!/[\p{L}\p{N}]/u.test(s)) continue; if (!/[.!?…:;,]["'”)]?$/.test(s)) s += ".";
      while (s.length > 400) { const cut = Math.max(s.lastIndexOf(", ", 380), s.lastIndexOf("; ", 380)), at = cut > 100 ? cut + 1 : s.lastIndexOf(" ", 380) > 0 ? s.lastIndexOf(" ", 380) : 380; out.push(s.slice(0, at)); s = s.slice(at).trim(); }
      if (out.length > 1 && out.at(-1).length + s.length < 220) out[out.length - 1] += " " + s; else out.push(s);
    } return out;
  }
  const picked = () => store.get("vovoice") || "", ours = (v) => !v || (voiceInfo.voices || []).some((x) => x.id === v);
  const can = (lang) => Boolean(voiceInfo.tts && (lang && lang !== "en" ? (voiceInfo.langs || []).includes(lang) : ours(picked())));
  class Reader {   // works like an <audio>, but the sound arrives in parts
    constructor(text, lang) { this.parts = parts(text); this.lang = lang || "en"; this.at = 0; this.off = false; this.made = this.long = 0; this.got = []; this.total = this.parts.join("").length; }
    get(i) {
      if (i >= this.parts.length) return null;
      return this.got[i] ??= (async () => {
        if (i) await this.got[i - 1]; if (this.off) return null; const t0 = performance.now();
        const r = await fetch("/api/voice/tts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: this.parts[i], voice: picked(), lang: this.lang }) });
        if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || "It couldn't read that aloud."); const b = await r.blob(); this.made += (performance.now() - t0) / 1000; return URL.createObjectURL(b);
      })();
    }
    async play() {
      try {
        if (!this.parts.length) return this.onended?.();
        for (; this.at < this.parts.length && !this.off; this.at++) {
          const url = await this.get(this.at); if (this.off || !url) break; this.get(this.at + 1)?.catch(() => {}); if (!this.at) this.onstart?.();
          const a = this.audio = new Audio(url), before = this.parts.slice(0, this.at).join("").length; a.preservesPitch = true; a.playbackRate = voRate();
          a.ontimeupdate = () => { a.playbackRate = voRate(); if (a.duration) this.onplace?.((before + this.parts[this.at].length * a.currentTime / a.duration) / this.total); };
          await new Promise((ok, no) => { this.skip = ok; a.onended = ok; a.onerror = () => no(new Error("The sound couldn't be played.")); a.play().catch((e) => (this.off ? ok() : no(e))); });
          this.long += a.duration || 0; URL.revokeObjectURL(url);
        }
        if (!this.off) this.onended?.();
      } catch (e) { if (!this.off) { this.off = true; this.onerror?.(e); } }
    }
    pause() { this.off = true; this.audio?.pause(); this.skip?.(); for (const g of this.got) g?.then((u) => u && URL.revokeObjectURL(u), () => {}); }
  }
  const stat = (r) => { if (r.long > 1 && r.made) voStat(`This computer made ${r.long.toFixed(1)} s of speech in ${r.made.toFixed(1)} s (${(r.long / r.made).toFixed(1)}× faster than you hear it)`); };

  const browser = window.say; let now = null;
  window.say = async (text, btn) => {
    const same = now?.btn.dataset.say === btn.dataset.say; now?.end();
    if (same) return;
    if (!can()) { const had = voiceInfo.tts; voiceInfo.tts = false; try { browser(text, btn); } finally { voiceInfo.tts = had; } if (!speaking) capHide(); return; }   // (a voice that was cut off never says it ended, and its caption stayed)
    if (window.speechSynthesis?.speaking) { speechSynthesis.cancel(); capHide(); }
    const said = words(text), r = new Reader(said), caps = capParts(said), old = btn.textContent, label = (t) => { for (const b of [btn, ...document.querySelectorAll(`[data-say="${CSS.escape(btn.dataset.say)}"]`)]) b.textContent = t; };
    const me = now = { btn, end() { r.pause(); capHide(); label("🔊 Read aloud"); if (now === me) now = null; } };
    label("⏳ Getting the voice ready…"); r.onstart = () => label("⏹️ Stop reading"); r.onplace = (f) => capAt(caps, f); r.onended = () => { stat(r); me.end(); }; r.onerror = (e) => { me.end(); toast("⚠️ " + e.message); }; r.play();
  };
  window.skinVoice = {
    can, words, parts, reader(text, lang) { const r = new Reader(words(text), lang); return r; },
    async save(time, index, btn) {   // an answer as an MP3 in "Your files"
      const m = chat.chat.messages.find((x) => x.time === time), text = words(m.answers[index].a), name = (chat.chat.title || "Answer").replace(EMOJIS, "");
      let j = await post("/pc/sound", { parts: parts(text), name, voice: picked(), speed: voRate() }); const { job } = j; btn.textContent = "0%";
      while (!j.id) { await new Promise((ok) => setTimeout(ok, 400)); j = await api("/pc/sound?job=" + job); if (j.error) throw new Error(j.error); if (btn.isConnected) btn.textContent = Math.floor(100 * j.done / j.of) + "%"; }
      return j;
    },
  };
  const EMOJIS = /\p{Extended_Pictographic}|\uFE0F/gu;
  const fill = window.fillVoices; window.fillVoices = () => {
    fill(); const sel = document.getElementById("vovoice"); if (!sel || !voiceInfo.voices?.length) return; const mine = document.createDocumentFragment();
    for (const g of [...new Set(voiceInfo.voices.map((v) => v.group))]) { const o = document.createElement("optgroup"); o.label = g; for (const v of voiceInfo.voices) if (v.group === g) o.append(new Option(v.name, v.id)); mine.append(o); }
    const rest = document.createElement("optgroup"); rest.label = "From your browser"; rest.append(...[...sel.options].filter((o) => o.value)); sel.replaceChildren(mine, ...(rest.children.length ? [rest] : []));
    const keep = picked(); sel.value = [...sel.options].some((o) => o.value === keep) && keep ? keep : voiceInfo.voices[0].id;
  };
  if (window.speechSynthesis) speechSynthesis.onvoiceschanged = window.fillVoices;
})();
