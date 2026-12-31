// The Music page's sound maker and listener. No page parts in here, so node can test it: tests/music.test.mjs
(() => {
const RATE = 44100, NAMES = "C C# D D# E F F# G G# A A# B".split(" "), LETTERS = "CDEFGAB", STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const pc = (n) => (STEP[n[0]] + (n.match(/#/g) || []).length - (n.slice(1).match(/b/g) || []).length + 24) % 12, hz = (m) => 440 * 2 ** ((m - 69) / 12), nameOf = (m) => NAMES[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1);
const spell = (letter, p) => { const d = ((p - STEP[letter] + 18) % 12) - 6; return letter + (d > 0 ? "#".repeat(d) : "b".repeat(-d)); };
const SCALES = { major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10], dorian: [0, 2, 3, 5, 7, 9, 10], mixolydian: [0, 2, 4, 5, 7, 9, 10], "harmonic minor": [0, 2, 3, 5, 7, 8, 11], "major pentatonic": [0, 2, 4, 7, 9], "minor pentatonic": [0, 3, 5, 7, 10], blues: [0, 3, 5, 6, 7, 10] };
const DEGREES = { "major pentatonic": [0, 1, 2, 4, 5], "minor pentatonic": [0, 2, 3, 4, 6], blues: [0, 2, 3, 4, 4, 6] };
const CHORDS = { "": [[0, 0], [4, 2], [7, 4]], m: [[0, 0], [3, 2], [7, 4]], 7: [[0, 0], [4, 2], [7, 4], [10, 6]], maj7: [[0, 0], [4, 2], [7, 4], [11, 6]], m7: [[0, 0], [3, 2], [7, 4], [10, 6]], dim: [[0, 0], [3, 2], [6, 4]], aug: [[0, 0], [4, 2], [8, 4]], sus2: [[0, 0], [2, 1], [7, 4]], sus4: [[0, 0], [5, 3], [7, 4]] };
const usual = (root, kind) => (root === "Ab" && !/^(major|mixo)/.test(kind) ? "G#" : root);   // (Ab minor has a Cb and an Fb, so people write G# minor)
const up = (root, s, l) => spell(LETTERS[(LETTERS.indexOf(root[0]) + l) % 7], (pc(root) + s) % 12), scaleNotes = (root, kind) => ((root = usual(root, kind)), SCALES[kind].map((s, i) => up(root, s, (DEGREES[kind] || [0, 1, 2, 3, 4, 5, 6])[i]))), chordNotes = (root, kind) => CHORDS[kind].map(([s, l]) => up(root, s, l));
const ROOTS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"];
function keyChords(root, mode) { const s = SCALES[mode], n = scaleNotes(root, mode); return n.map((x, i) => { const a = (s[(i + 2) % 7] - s[i] + 12) % 12, b = (s[(i + 4) % 7] - s[i] + 12) % 12; return x + (a === 3 ? (b === 6 ? "dim" : "m") : ""); }); }

// ---------------------------------------------------------------- the sounds
const DRUMS = ["Kick", "Snare", "Clap", "Hat", "Open hat", "Tom", "Shaker", "Bell"], SOUNDS = { piano: "Piano", soft: "Soft", pluck: "Pluck", organ: "Organ", buzzer: "Buzzer", bass: "Bass" };
const random = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const HARM = { piano: [[1, 0.55, 0.3, 0.16, 0.1, 0.06, 0.03], [0, 0.3, 0.32, 0.3, 0.2, 0.16, 0.12, 0.1]], soft: [[1, 0.12, 0.05], [0, 0.1, 0.06]], organ: [[1, 0.7, 0.45, 0.4, 0, 0.25, 0, 0.2], [0]], buzzer: [Array.from({ length: 25 }, (_, i) => (i % 2 ? 0 : 0.7 / (i + 1))), [0]], bass: [[1, 0.6, 0.25, 0.1], [0, 0.3, 0.3, 0.2, 0.15, 0.1]] };
const tables = {};                                               // (one turn of a wave, without parts that are too high for the sample rate: those would come back as wrong notes)
function table(kind, part, f) { const top = Math.min(HARM[kind][part].length, Math.floor(RATE / 2.2 / f)), key = kind + part + "," + top; if (!tables[key]) { const t = new Float32Array(1025); for (let h = 0; h < top; h++) { const a = HARM[kind][part][h]; if (a) for (let i = 0; i < 1025; i++) t[i] += a * Math.sin(2 * Math.PI * (h + 1) * i / 1024); } tables[key] = t; } return tables[key]; }
function note(m, seconds, kind = "piano") {
  const f = hz(m), rel = kind === "soft" ? 0.25 : kind === "piano" ? 0.18 : 0.06, n = Math.round((seconds + rel) * RATE), out = new Float32Array(n);
  if (kind === "pluck") {                                        // (a string: a bit of noise that runs around and gets softer)
    const len = RATE / f - 0.5, N = Math.floor(len), frac = len - N, r = random(m * 7 + 3), b = new Float32Array(N + 1); let last = 0; for (let i = 0; i <= N; i++) { last = 0.5 * last + 0.5 * (r() * 2 - 1); b[i] = last; }
    let mean = 0; for (const x of b) mean += x / b.length; for (let i = 0; i <= N; i++) b[i] -= mean;
    let p = 0, old = 0; for (let i = 0; i < n; i++) { const a = b[p], c = b[(p + 1) % (N + 1)], v = a * frac + c * (1 - frac); const y = v; out[i] = y * 1.5 * Math.min(1, (n - i) / (rel * RATE)); b[p] = 0.5 * (y + old) * 0.997; old = y; p = (p + 1) % (N + 1); } return out;
  }
  const A = table(kind, 0, f), B = table(kind, 1, f), att = kind === "soft" ? 0.05 : 0.004, slow = { piano: 1.6, bass: 1.2 }[kind] * (kind === "piano" ? 2 ** ((60 - m) / 24) : 1), step = f * 1024 / RATE, loud = { piano: 0.5, soft: 0.65, organ: 0.28, buzzer: 0.45, bass: 0.65 }[kind]; let p = 0;
  for (let i = 0; i < n; i++) { const t = i / RATE, k = p | 0, q = p - k, d = slow ? Math.exp(-t / slow) : 1; out[i] = loud * Math.min(1, t / att, (n - i) / (rel * RATE)) * d * (A[k] + (A[k + 1] - A[k]) * q + (B[k] + (B[k + 1] - B[k]) * q) * Math.exp(-t * 5)); p += step; if (p >= 1024) p -= 1024; }
  return out;
}
const hits = {};
function drum(i) {
  if (hits[i]) return hits[i]; const len = [0.4, 0.22, 0.25, 0.06, 0.35, 0.35, 0.09, 0.3][i], n = Math.round(len * RATE), o = new Float32Array(n), r = random(99 + i); let ph = 0, a = 0, b = 0;
  for (let k = 0; k < n; k++) {
    const t = k / RATE, w = r() * 2 - 1, high = w - a; a = w; const band = (b += 0.35 * (w - b)), end = Math.min(1, (n - k) / 200); let v = 0;
    if (i === 0) { ph += 2 * Math.PI * (48 + 110 * Math.exp(-t * 32)) / RATE; v = Math.sin(ph) * Math.exp(-t * 9) + high * 0.15 * Math.exp(-t * 300); } else if (i === 1) v = 0.5 * Math.sin(2 * Math.PI * 185 * t) * Math.exp(-t * 28) + 0.55 * w * Math.exp(-t * 20); else if (i === 2) v = 0.9 * (w - band) * (t < 0.03 ? Math.exp(-(t % 0.01) * 180) : Math.exp(-(t - 0.03) * 24));
    else if (i === 3) v = 0.4 * high * Math.exp(-t * 80); else if (i === 4) v = 0.35 * high * Math.exp(-t * 11); else if (i === 5) { ph += 2 * Math.PI * (95 + 60 * Math.exp(-t * 14)) / RATE; v = 0.9 * Math.sin(ph) * Math.exp(-t * 10); } else if (i === 6) v = 0.25 * high * Math.min(1, t / 0.02) * Math.exp(-t * 30); else v = 0.22 * (Math.sign(Math.sin(2 * Math.PI * 562 * t)) + Math.sign(Math.sin(2 * Math.PI * 845 * t))) * Math.exp(-t * 14);
    o[k] = v * end;
  } return (hits[i] = o);
}

// ---------------------------------------------------------------- a song: 4 bars. Melody cells: 1 starts a note, 2 holds it
const ROWS = 15, COLS = 32, WAYS = { hold: "Long", beat: "Every beat", off: "Between the beats", up: "One by one" };
const blank = () => ({ bpm: 110, swing: 0, root: "C", mode: "major", drums: DRUMS.map(() => Array(16).fill(0)), melody: Array.from({ length: ROWS }, () => Array(COLS).fill(0)), chords: [0, 4, 5, 3], lead: "piano", pad: "soft", way: "hold", bass: true, loud: { drums: 0.8, melody: 0.9, chords: 0.5 } });
const num = (v, a, b, d) => (Number.isFinite(+v) && v !== null && v !== "" ? Math.max(a, Math.min(b, +v)) : d);
function clean(x) {                                              // (a song from a file: only what belongs there)
  const s = blank(); if (!x || typeof x !== "object") return s; s.bpm = Math.round(num(x.bpm, 40, 240, 110)); s.swing = num(x.swing, 0, 60, 0); if (ROOTS.includes(x.root)) s.root = x.root; if (["major", "minor"].includes(x.mode)) s.mode = x.mode;
  s.drums = s.drums.map((r, i) => r.map((_, j) => (x.drums?.[i]?.[j] ? 1 : 0))); s.melody = s.melody.map((r, i) => { const q = r.map((_, j) => [1, 2].find((v) => v === x.melody?.[i]?.[j]) || 0); return q.map((v, j) => (v === 2 && !q[j - 1] ? 0 : v)); }); for (const r of s.melody) for (let j = 0; j < COLS; j++) if (r[j] === 2 && !r[j - 1]) r[j] = 0;
  s.chords = s.chords.map((_, i) => { const c = x.chords?.[i]; return Number.isInteger(c) && c >= 0 && c < 7 ? c : null; }); if (Object.hasOwn(SOUNDS, x.lead)) s.lead = x.lead; if (Object.hasOwn(SOUNDS, x.pad)) s.pad = x.pad; if (Object.hasOwn(WAYS, x.way)) s.way = x.way; s.bass = x.bass !== false; for (const k in s.loud) s.loud[k] = num(x.loud?.[k], 0, 1, s.loud[k]); return s;
}
const rootMidi = (s) => { const p = pc(s.root); return 60 + (p > 6 ? p - 12 : p); }, rowMidi = (s, row) => { const d = ROWS - 1 - row; return rootMidi(s) + 12 * Math.floor(d / 7) + SCALES[s.mode][d % 7]; };
function chordMidi(s, d) { const k = SCALES[s.mode], r = rootMidi(s) - 12; return [0, 2, 4].map((j) => { const m = r + 12 * Math.floor((d + j) / 7) + k[(d + j) % 7]; return m > 66 ? m - 12 : m < 52 ? m + 12 : m; }).sort((a, b) => a - b); }
function events(s) {                                             // [{ at, len (in beats), m, part, i }]
  const out = [], late = (k) => (k % 2 ? s.swing / 100 * 0.125 : 0);
  s.drums.forEach((r, i) => r.forEach((v, k) => { if (v) for (let b = 0; b < 4; b++) out.push({ at: b * 4 + k / 4 + late(k), len: 0.25, part: "drums", i }); }));
  s.melody.forEach((r, row) => r.forEach((v, k) => { if (v === 1) { let n = 1; while (r[k + n] === 2) n++; out.push({ at: k / 2, len: n / 2, m: rowMidi(s, row), part: "melody" }); } }));
  s.chords.forEach((d, b) => { if (d === null) return; const m = chordMidi(s, d), t = b * 4; if (s.way === "up") for (let k = 0; k < 8; k++) out.push({ at: t + k / 2, len: 0.5, m: m[[0, 1, 2, 1][k % 4]] + (k % 4 === 0 && k ? 12 : 0), part: "chords" }); else for (const at of { hold: [0], beat: [0, 1, 2, 3], off: [0.5, 1.5, 2.5, 3.5] }[s.way]) for (const x of m) out.push({ at: t + at, len: s.way === "hold" ? 3.9 : s.way === "beat" ? 0.8 : 0.4, m: x, part: "chords" });
    if (s.bass) { const low = SCALES[s.mode][d] + rootMidi(s) - 24, x = low < 33 ? low + 12 : low > 47 ? low - 12 : low; for (const [at, len] of [[0, 1.4], [1.5, 0.45], [2, 1.4], [3.5, 0.45]]) out.push({ at: t + at, len, m: x, part: "bass" }); } });
  return out.sort((a, b) => a.at - b.at);
}
function render(s) {                                             // one round of the loop. What rings on at the end comes back at the start, so it goes round without a click
  const beat = 60 / s.bpm, n = Math.round(16 * beat * RATE), o = new Float32Array(n), made = {};
  for (const e of events(s)) { const v = e.part === "drums" ? drum(e.i) : (made[[e.m, e.len, e.part]] ||= note(e.m, e.len * beat * 0.95, e.part === "melody" ? s.lead : e.part === "bass" ? "bass" : s.pad)), a = Math.round(e.at * beat * RATE), g = 0.5 * (e.part === "drums" ? s.loud.drums : e.part === "melody" ? s.loud.melody : e.part === "bass" ? s.loud.chords * 1.1 : s.loud.chords * 0.6); for (let i = 0, p = a % n; i < v.length; i++) { o[p] += v[i] * g; if (++p === n) p = 0; } }
  for (let i = 0; i < n; i++) o[i] = Math.tanh(o[i] * 1.1); return o;
}

// ---------------------------------------------------------------- files
function wav(chans, rate = RATE) { const c = chans.length, n = chans[0].length, b = new ArrayBuffer(44 + n * c * 2), v = new DataView(b), t = (p, s) => { for (let i = 0; i < 4; i++) v.setUint8(p + i, s.charCodeAt(i)); }; t(0, "RIFF"); v.setUint32(4, 36 + n * c * 2, true); t(8, "WAVE"); t(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, c, true); v.setUint32(24, rate, true); v.setUint32(28, rate * c * 2, true); v.setUint16(32, c * 2, true); v.setUint16(34, 16, true); t(36, "data"); v.setUint32(40, n * c * 2, true); for (let i = 0, p = 44; i < n; i++) for (let k = 0; k < c; k++, p += 2) v.setInt16(p, Math.round(Math.max(-1, Math.min(1, chans[k][i])) * 32767), true); return new Uint8Array(b); }
const vlq = (n) => { const o = [n & 127]; while ((n >>= 7)) o.unshift((n & 127) | 128); return o; }, PADS = [36, 38, 39, 42, 46, 45, 70, 56], PROG = { piano: 0, soft: 89, pluck: 24, organ: 16, buzzer: 80, bass: 33 };
function midi(s) {
  const all = events(s), track = (ev) => { const o = []; let t = 0; for (const [at, ...b] of ev.sort((a, b) => a[0] - b[0] || (a[1] & 0x10) - (b[1] & 0x10))) { o.push(...vlq(at - t), ...b); t = at; } o.push(...vlq(Math.max(0, 7680 - t)), 0xff, 0x2f, 0); return [0x4d, 0x54, 0x72, 0x6b, ...[24, 16, 8, 0].map((k) => (o.length >> k) & 255), ...o]; };
  const us = Math.round(6e7 / s.bpm), part = (name, ch, prog) => { const ev = prog === null ? [] : [[0, 0xc0 | ch, prog]]; for (const e of all) if (e.part === name) { const m = name === "drums" ? PADS[e.i] : e.m, a = Math.round(e.at * 480), v = Math.round(100 * (name === "chords" ? 0.7 : 0.95)); ev.push([a, 0x90 | ch, m, v], [a + Math.max(30, Math.round(e.len * 456)), 0x80 | ch, m, 0]); } return ev.length > (prog === null ? 0 : 1) ? [track(ev)] : []; };
  const tr = [track([[0, 0xff, 0x51, 3, us >> 16, (us >> 8) & 255, us & 255], [0, 0xff, 0x58, 4, 4, 2, 24, 8]]), ...part("melody", 0, PROG[s.lead]), ...part("chords", 1, PROG[s.pad]), ...part("bass", 2, 33), ...part("drums", 9, null)]; return new Uint8Array([0x4d, 0x54, 0x68, 0x64, 0, 0, 0, 6, 0, 1, 0, tr.length, 1, 0xe0, ...tr.flat()]);
}
function buzzer(s, pin = 8) {                                    // a buzzer plays one note at a time: the highest one wins
  const half = 30000 / s.bpm, rows = []; let k = 0; const ev = events(s).filter((e) => e.part === "melody"), at = Array(COLS).fill(null); for (const e of ev) { const c = e.at * 2; if (!at[c] || at[c].m < e.m) at[c] = e; } if (!ev.length) return "";
  while (k < COLS) { let n = 1; const e = at[k]; while (k + n < COLS && !at[k + n] && (!e || n < e.len * 2)) n++; rows.push([e ? Math.round(hz(e.m)) : 0, Math.round(n * half), e ? nameOf(e.m) : "rest"]); k += n; }
  return `// Made on the Music page of Akshaj Chatbot, ${s.bpm} BPM. Passive buzzer on pin ${pin} and GND.\nconst int BUZZER = ${pin};\n\n// note in Hz (0 is a pause), time in ms\nconst int song[][2] = {\n${rows.map((r) => `  { ${r[0]}, ${r[1]} },  // ${r[2]}`).join("\n")}\n};\n\nvoid setup() {}\n\nvoid loop() {\n  for (auto &n : song) {\n    if (n[0]) tone(BUZZER, n[0], n[1] * 9L / 10);\n    delay(n[1]);\n  }\n  noTone(BUZZER);\n  delay(1000);\n}\n`;
}

// ---------------------------------------------------------------- ready-made styles, and surprises
const beat = (...r) => r.map((x) => [...x].map((c) => +(c === "x"))), o16 = "................";
const STYLES = { Pop: [116, 0, beat("x.....x.x.......", "....x.......x...", o16, "x.x.x.x.x.x.x.x.", o16, o16, o16, o16), "piano", "soft", "beat"], Rock: [128, 0, beat("x.......x.x.....", "....x.......x...", o16, "x.x.x.x.x.x.x.x.", o16, o16, o16, o16), "buzzer", "organ", "beat"], "Hip-hop": [88, 35, beat("x..x......x.....", "....x.......x...", "............x...", "x.x.x.x.x.x.x.xx", o16, o16, o16, o16), "pluck", "piano", "hold"], House: [124, 0, beat("x...x...x...x...", o16, "....x.......x...", o16, "..x...x...x...x.", o16, "xxxxxxxxxxxxxxxx", o16), "organ", "organ", "off"], "Lo-fi": [76, 45, beat("x.....x...x.....", "....x.......x...", o16, "x.x.x.x.x.x.x.x.", o16, o16, "..x...x...x...x.", o16), "piano", "soft", "hold"], Trap: [140, 0, beat("x.........x.....", "........x.......", "........x.......", "x.x.x.xxx.x.xxx.", o16, o16, o16, o16), "bass", "soft", "hold"], Reggae: [78, 25, beat("........x.......", "........x.......", o16, "x.x.x.x.x.x.x.x.", o16, o16, o16, o16), "organ", "organ", "off"], "Video game": [150, 0, beat("x...x...x...x...", "....x.......x...", o16, "..x...x...x...x.", o16, "..............x.", o16, o16), "buzzer", "buzzer", "up"] };
const TURNS = { major: [[0, 4, 5, 3], [0, 5, 3, 4], [0, 3, 0, 4], [5, 3, 0, 4], [0, 2, 3, 4]], minor: [[0, 5, 2, 6], [0, 3, 5, 4], [0, 6, 5, 6], [0, 2, 6, 3]] };
function style(name, s) { const [bpm, swing, drums, lead, pad, way] = STYLES[name]; return { ...s, bpm, swing, drums: drums.map((r) => [...r]), lead, pad, way }; }
function surprise(r = Math.random) {
  const pick = (a) => a[Math.floor(r() * a.length)], s = style(pick(Object.keys(STYLES)), blank()); s.root = pick(ROOTS); s.mode = pick(["major", "minor"]); s.chords = [...pick(TURNS[s.mode])]; const rhythm = pick([[0, 2, 3, 5, 6], [0, 1, 2, 4, 6], [0, 3, 4, 6], [0, 2, 4, 5, 6, 7], [0, 3, 6]]); let at = 7, bar1 = [];
  for (let b = 0; b < 4; b++) { const tones = [0, 2, 4].flatMap((j) => [s.chords[b] + j, s.chords[b] + j + 7, s.chords[b] + j - 7]).filter((d) => d >= 2 && d < ROWS); rhythm.forEach((k, i) => { const strong = k % 4 === 0; at = strong ? tones.reduce((a, d) => (Math.abs(d - at) < Math.abs(a - at) || (Math.abs(d - at) === Math.abs(a - at) && r() < 0.5) ? d : a)) : Math.max(2, Math.min(ROWS - 1, b === 2 && bar1[i] !== undefined ? at + bar1[i] : at + pick([-2, -1, -1, 1, 1, 2]))); if (b === 0) bar1[i] = i ? pick([-1, 1]) : 0; const c = b * 8 + k, end = b * 8 + (rhythm[i + 1] ?? 8); s.melody[ROWS - 1 - at][c] = 1; if (b === 3 && i === rhythm.length - 1) return; if (r() < 0.6) for (let q = c + 1; q < end; q++) s.melody[ROWS - 1 - at][q] = 2; }); }
  return s;
}

// ---------------------------------------------------------------- listening
function pitch(x, rate) {                                        // YIN: { hz, sure } or null. Finds how far to shift the sound until it fits on itself
  let e = 0; for (const v of x) e += v * v; if (Math.sqrt(e / x.length) < 0.004) return null; const top = Math.min(Math.floor(rate / 27), x.length >> 1), w = x.length - top, d = new Float32Array(top + 1); let sum = 0; d[0] = 1;
  for (let t = 1; t <= top; t++) { let q = 0; for (let i = 0; i < w; i++) { const z = x[i] - x[i + t]; q += z * z; } sum += q; d[t] = sum ? q * t / sum : 1; }
  let t = Math.max(2, Math.floor(rate / 4500)); while (t < top && d[t] > 0.15) t++; if (t >= top) return null; while (t + 1 < top && d[t + 1] < d[t]) t++; const a = d[t - 1], b = d[t], c = d[t + 1], m = a + c - 2 * b; return { hz: rate / (t + (m ? (a - c) / (2 * m) : 0)), sure: 1 - b };
}
const near = (f, a4 = 440) => { const m = 69 + 12 * Math.log2(f / a4), n = Math.round(m); return { m: n, name: nameOf(n), cents: Math.round((m - n) * 100) }; };
function fft(re, im) { const n = re.length; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } } for (let l = 2; l <= n; l <<= 1) { const a = -2 * Math.PI / l, h = l >> 1; for (let k = 0; k < h; k++) { const c = Math.cos(a * k), s = Math.sin(a * k); for (let i = k; i < n; i += l) { const q = i + h, x = re[q] * c - im[q] * s, y = re[q] * s + im[q] * c; re[q] = re[i] - x; im[q] = im[i] - y; re[i] += x; im[i] += y; } } } }
const mono = (ch) => (ch.length === 1 ? ch[0] : ch[0].map((v, i) => (v + ch[1][i]) / 2));
function frames(x, rate, size, hop, f) { const re = new Float32Array(size), im = new Float32Array(size); for (let a = 0; a + size <= x.length; a += hop) { im.fill(0); for (let i = 0; i < size; i++) re[i] = x[a + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / size)); fft(re, im); f(re, im); } }
function middle(x, rate, most = 60) { const n = Math.round(most * rate); if (x.length <= n) return x; const a = (x.length - n) >> 1; return x.subarray(a, a + n); }
function tempo(x, rate) {                                        // how often it gets suddenly louder, and at which distance that repeats
  x = middle(x, rate); const size = 1024, hop = Math.round(rate / 200), fps = rate / hop, on = []; let old = null; if (x.length < rate * 4) return null;
  frames(x, rate, size, hop, (re, im) => { const m = new Float32Array(40); for (let k = 1; k < size / 2; k++) m[Math.min(39, Math.floor(40 * Math.log(k) / Math.log(size / 2)))] += Math.hypot(re[k], im[k]); let s = 0; for (let i = 0; i < 40; i++) { m[i] = Math.log(1 + 30 * m[i]); if (old) s += Math.max(0, m[i] - old[i]); } old = m; on.push(s); });
  const avg = on.reduce((a, b) => a + b, 0) / on.length, y = on.map((v) => Math.max(0, v - avg)); if (!(avg > 0.05)) return null; const at = (lag) => { const a = Math.floor(lag), f = lag - a; let s = 0; for (let i = 0; i + a + 1 < y.length; i++) s += y[i] * (y[i + a] * (1 - f) + y[i + a + 1] * f); return s / (y.length - a); }, zero = at(0); if (!zero) return null;
  let best = [0, 0]; const score = (b) => { const l = fps * 60 / b; return (at(l) + 0.7 * at(l * 2) + 0.7 * at(l * 4)) * Math.exp(-0.5 * (Math.log2(b / 118) / 0.7) ** 2); }; for (let b = 55; b <= 200; b += 0.5) { const v = score(b); if (v > best[0]) best = [v, b]; }
  const bar = (b) => { const l = fps * 240 / b; return Math.max(at(l), at(l - 1), at(l + 1)); }; if (best[1] * 1.5 <= 200 && bar(best[1] * 1.5) > 0.93 * bar(best[1])) best[1] *= 1.5;   // (offbeats can hide the beat: then 4 of the faster beats repeat better)
  let fine = [0, best[1]]; const far = Math.min(16, Math.floor(y.length / 2 / (fps * 60 / best[1]))); for (let b = best[1] - 1; b <= best[1] + 1; b += 0.05) { const l = fps * 60 / b; let v = 0; for (const k of [1, 2, 4, 8, 16]) if (k <= Math.max(far, 1)) v += at(l * k); if (v > fine[0]) fine = [v, b]; } return { bpm: Math.round(fine[1] * 10) / 10, sure: Math.min(1, at(fps * 60 / fine[1]) / zero) };
}
const MAJ = [5, 2, 3.5, 2, 4.5, 4, 2, 4.5, 2, 3.5, 1.5, 4], MIN = [5, 2, 3.5, 4.5, 2, 4, 2, 4.5, 3.5, 2, 3.5, 2];   // (how well each note fits a key: Temperley's numbers, with the natural 7th in minor, like most pop songs)
function key(x, rate) {
  x = middle(x, rate); const size = 16384, c = Array(12).fill(0); if (x.length < size) return null; const bins = []; for (let k = 1; k < size / 2; k++) { const f = k * rate / size; if (f > 60 && f < 1100) { const m = 69 + 12 * Math.log2(f / 440), q = Math.abs(m - Math.round(m)); if (q < 0.35) bins.push([k, ((Math.round(m) % 12) + 12) % 12]); } }
  frames(x, rate, size, size, (re, im) => { const p = Array(12).fill(0); for (const [k, n] of bins) p[n] += Math.hypot(re[k], im[k]); const t = Math.max(...p); if (t > 1) p.forEach((v, i) => { c[i] += v / t; }); }); if (!Math.max(...c)) return null;
  c.forEach((v, i) => { c[i] = Math.sqrt(v); }); const like = (a, b) => { const ma = a.reduce((x, y) => x + y) / 12, mb = b.reduce((x, y) => x + y) / 12; let s = 0, p = 0, q = 0; for (let i = 0; i < 12; i++) { s += (a[i] - ma) * (b[i] - mb); p += (a[i] - ma) ** 2; q += (b[i] - mb) ** 2; } return s / Math.sqrt(p * q || 1); }, all = []; for (let r = 0; r < 12; r++) for (const [n, p] of [["major", MAJ], ["minor", MIN]]) all.push([like(c, p.map((_, i) => p[(i - r + 12) % 12])), usual(ROOTS[r], n) + " " + n]); all.sort((a, b) => b[0] - a[0]); return { key: all[0][1], next: all[1][1], sure: all[0][0] };
}

// ---------------------------------------------------------------- changing a sound. o: { from, to, fadeIn, fadeOut (s), loud, speed }
function edit(ch, rate, o) {
  const a = Math.max(0, Math.round((o.from || 0) * rate)), b = Math.min(ch[0].length, Math.round((o.to || ch[0].length / rate) * rate)); if (b - a < rate / 100) throw new Error("Nothing is left. Move the start or the end."); let out = ch.map((c) => c.slice(a, b));
  if (o.speed && o.speed !== 1) out = out.map((c) => { const n = Math.floor(c.length / o.speed), y = new Float32Array(n), w = Math.max(1, o.speed); for (let i = 0; i < n; i++) { const p = i * o.speed; if (w > 1) { let s = 0, k = 0; for (let q = Math.floor(p); q < p + w && q < c.length; q++) { s += c[q]; k++; } y[i] = k ? s / k : 0; } else { const q = Math.floor(p), f = p - q; y[i] = c[q] * (1 - f) + (c[q + 1] ?? c[q]) * f; } } return y; });
  let top = 0; if (o.loud) { for (const c of out) for (const v of c) top = Math.max(top, Math.abs(v)); } const g = top > 0.0005 ? 0.95 / top : 1, n = out[0].length, fi = Math.min(n, (o.fadeIn || 0) * rate), fo = Math.min(n, (o.fadeOut || 0) * rate); for (const c of out) for (let i = 0; i < n; i++) c[i] *= g * (fi && i < fi ? i / fi : 1) * (fo && n - i < fo ? (n - i) / fo : 1); return out;
}

// ---------------------------------------------------------------- training
const GAPS = ["", "Minor 2nd", "Major 2nd", "Minor 3rd", "Major 3rd", "Perfect 4th", "Tritone", "Perfect 5th", "Minor 6th", "Major 6th", "Minor 7th", "Major 7th", "Octave"], EASY = { intervals: [[4, 7, 12], [2, 4, 5, 7, 12], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]], chords: [["", "m"], ["", "m", "dim", "aug"], ["", "m", "dim", "aug", "7", "maj7", "m7"]] }, KIND = { "": "Major", m: "Minor", dim: "Diminished", aug: "Augmented", 7: "Dominant 7", maj7: "Major 7", m7: "Minor 7" };
const LINES = { treble: 64, bass: 43 };                          // (the lowest line: E4 or G2)
function question(kind, level, r = Math.random) {
  const pick = (a) => a[Math.floor(r() * a.length)]; if (kind === "intervals") { const set = EASY.intervals[level], g = pick(set), m = 55 + Math.floor(r() * 10); return { right: GAPS[g], choices: set.map((x) => GAPS[x]), play: [[m, 0, 0.7], [m + g, 0.75, 1]] }; }
  if (kind === "chords") { const set = EASY.chords[level], c = pick(set), m = 55 + Math.floor(r() * 8); return { right: KIND[c], choices: set.map((x) => KIND[x]), play: CHORDS[c].map(([s]) => [m + s, 0, 1.6]) }; }
  const clef = level === 0 ? "treble" : level === 1 ? "bass" : pick(["treble", "bass"]), step = Math.floor(r() * (level === 2 ? 13 : 9)) - (level === 2 ? 2 : 0), base = clef === "treble" ? [2, 4] : [4, 2], i = base[0] + step + 70, letter = LETTERS[i % 7], m = 12 * (base[1] + 1 + Math.floor(i / 7) - 10) + STEP[letter]; return { right: letter, choices: [...LETTERS], clef, step, m, play: [[m, 0, 0.8]] };
}
globalThis.Tune = { RATE, NAMES, ROOTS, SCALES, CHORDS, DRUMS, SOUNDS, WAYS, STYLES, ROWS, COLS, LINES, pc, hz, nameOf, near, scaleNotes, chordNotes, keyChords, note, drum, blank, clean, rowMidi, events, render, wav, midi, buzzer, style, surprise, pitch, tempo, key, mono, edit, question, random };
})();
