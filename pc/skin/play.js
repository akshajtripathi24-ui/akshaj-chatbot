// The rules of the games, with nothing about how they look, so they can be tested by themselves: node tests/games.test.mjs
(function (out) {
  const rnd = (n) => Math.floor(Math.random() * n), mix = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }, seq = (n) => [...Array(n).keys()];

  // ---- Merge (2048): slide one row to the left
  function slide(row) {
    const a = row.filter(Boolean), r = []; let points = 0;
    for (let i = 0; i < a.length; i++) if (a[i] === a[i + 1]) { r.push(a[i] * 2); points += a[i] * 2; i++; } else r.push(a[i]);
    while (r.length < row.length) r.push(0); return [r, points];
  }
  function merge(b, way) {                                       // way: 0 left, 1 up, 2 right, 3 down. b has 16 numbers
    const n = [...b]; let points = 0;
    for (let k = 0; k < 4; k++) { const at = seq(4).map((i) => [k * 4 + i, i * 4 + k, k * 4 + 3 - i, (3 - i) * 4 + k][way]), [r, p] = slide(at.map((x) => b[x])); at.forEach((x, i) => (n[x] = r[i])); points += p; }
    return { board: n, points, moved: n.some((v, i) => v !== b[i]) };
  }
  const stuck = (b) => !seq(4).some((w) => merge(b, w).moved);

  // ---- Sudoku
  const PEERS = seq(81).map((i) => seq(81).filter((j) => j !== i && (Math.floor(i / 9) === Math.floor(j / 9) || i % 9 === j % 9 || (Math.floor(i / 27) === Math.floor(j / 27) && Math.floor(i % 9 / 3) === Math.floor(j % 9 / 3)))));
  const fits = (b, i, v) => !PEERS[i].some((p) => b[p] === v);
  function solutions(b, most = 2, order = (a) => a) {            // how many ways it can be solved (stops at most); the first one is in .first
    const g = [...b]; let n = 0, first = null;
    const go = () => {
      let best = -1, opts = null;
      for (let i = 0; i < 81; i++) if (!g[i]) { const o = [1, 2, 3, 4, 5, 6, 7, 8, 9].filter((v) => fits(g, i, v)); if (!opts || o.length < opts.length) { best = i; opts = o; if (o.length < 2) break; } }
      if (!opts) { n++; first ||= [...g]; return; }
      for (const v of order(opts)) { g[best] = v; go(); g[best] = 0; if (n >= most) return; }
    };
    go(); return { n, first };
  }
  function sudoku(empty = 45) {
    const full = solutions(Array(81).fill(0), 1, mix).first, b = [...full]; let left = empty;
    for (const i of mix(seq(81))) { if (!left) break; const v = b[i]; b[i] = 0; if (solutions(b).n !== 1) b[i] = v; else left--; }
    return { puzzle: b, full };
  }

  // ---- Mines: never on the first square or beside it
  const around = (i, w, h) => { const x = i % w, y = Math.floor(i / w), r = []; for (let a = -1; a < 2; a++) for (let c = -1; c < 2; c++) if ((a || c) && x + c >= 0 && x + c < w && y + a >= 0 && y + a < h) r.push(i + a * w + c); return r; };
  function mines(w, h, n, first) { const no = new Set([first, ...around(first, w, h)]), m = new Set(mix(seq(w * h).filter((i) => !no.has(i))).slice(0, n)); return seq(w * h).map((i) => (m.has(i) ? -1 : around(i, w, h).filter((j) => m.has(j)).length)); }
  function open(f, seen, i, w, h) { const todo = [i], got = []; while (todo.length) { const k = todo.pop(); if (seen.has(k)) continue; seen.add(k); got.push(k); if (f[k] === 0) todo.push(...around(k, w, h)); } return got; }

  // ---- Tic-tac-toe
  const LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]], three = (b) => { const l = LINES.find(([x, y, z]) => b[x] && b[x] === b[y] && b[x] === b[z]); return l ? b[l[0]] : b.every(Boolean) ? "draw" : null; };
  function ticBest(b, me) {
    const you = me === "X" ? "O" : "X"; const score = (b, turn, deep) => { const w = three(b); if (w) return w === me ? 10 - deep : w === you ? deep - 10 : 0; const s = seq(9).filter((i) => !b[i]).map((i) => { const c = [...b]; c[i] = turn; return score(c, turn === me ? you : me, deep + 1); }); return turn === me ? Math.max(...s) : Math.min(...s); };
    const all = mix(seq(9).filter((i) => !b[i])).map((i) => { const c = [...b]; c[i] = me; return [score(c, you, 1), i]; }); return all.length ? all.reduce((a, c) => (c[0] > a[0] ? c : a))[1] : -1;
  }

  // ---- Four in a row: 7 wide, 6 high, 42 numbers (0, 1, 2), row 0 on top
  const FOURS = []; for (let y = 0; y < 6; y++) for (let x = 0; x < 7; x++) for (const [a, c] of [[1, 0], [0, 1], [1, 1], [1, -1]]) if (x + 3 * a < 7 && y + 3 * c < 6 && y + 3 * c >= 0) FOURS.push(seq(4).map((k) => (y + k * c) * 7 + x + k * a));
  const drop = (b, x) => { for (let y = 5; y >= 0; y--) if (!b[y * 7 + x]) return y * 7 + x; return -1; }, four = (b) => FOURS.find((l) => b[l[0]] && l.every((i) => b[i] === b[l[0]])) || null;
  function fourBest(b, me, deep) {
    const g = [...b], you = 3 - me;
    const value = () => FOURS.reduce((s, l) => { let m = 0, y = 0; for (const i of l) if (g[i] === me) m++; else if (g[i]) y++; return s + (m && y ? 0 : [0, 1, 6, 30][m] - [0, 1, 7, 40][y]); }, 0);
    const go = (d, turn, a, z) => {
      let any = false; if (!d) return value();
      for (const x of [3, 2, 4, 1, 5, 0, 6]) { const i = drop(g, x); if (i < 0) continue; any = true; g[i] = turn; const v = FOURS.some((l) => l.includes(i) && l.every((k) => g[k] === turn)) ? (turn === me ? 10000 + d : -10000 - d) : go(d - 1, 3 - turn, a, z); g[i] = 0; if (turn === me) a = Math.max(a, v); else z = Math.min(z, v); if (a >= z) break; }
      return any ? (turn === me ? a : z) : 0;
    };
    let best = [-1e9, -1]; for (const x of [3, ...mix([2, 4]), ...mix([1, 5]), ...mix([0, 6])]) { const i = drop(g, x); if (i < 0) continue; g[i] = me; const v = four(g) ? 1e6 : go(deep - 1, you, best[0], 1e9); g[i] = 0; if (v > best[0]) best = [v, x]; } return best[1];
  }

  // ---- Reversi: 64 numbers (0, 1 = dark, 2 = light)
  const RAYS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]];
  function flips(b, i, me) { if (b[i]) return []; const x = i % 8, y = i >> 3, r = []; for (const [a, c] of RAYS) { const l = []; let u = x + a, v = y + c; while (u >= 0 && u < 8 && v >= 0 && v < 8 && b[v * 8 + u] === 3 - me) { l.push(v * 8 + u); u += a; v += c; } if (l.length && u >= 0 && u < 8 && v >= 0 && v < 8 && b[v * 8 + u] === me) r.push(...l); } return r; }
  const turns = (b, me) => seq(64).filter((i) => flips(b, i, me).length), put = (b, i, me) => { const n = [...b]; for (const k of [i, ...flips(b, i, me)]) n[k] = me; return n; };
  const WORTH = [120, -20, 20, 5, 5, 20, -20, 120, -20, -40, -5, -5, -5, -5, -40, -20, 20, -5, 15, 3, 3, 15, -5, 20, 5, -5, 3, 3, 3, 3, -5, 5]; const worth = (i) => WORTH[i < 32 ? i : (7 - (i >> 3)) * 8 + (i % 8)];
  function reversiBest(b, me, deep) {
    const empty = b.filter((v) => !v).length; if (deep > 2 && empty <= 9) deep = 99;                  // near the end, look at everything
    const go = (b, turn, d, a, z, passed) => {
      const m = turns(b, turn); if (!m.length && passed) return 1000 * b.reduce((s, v) => s + (v === me ? 1 : v ? -1 : 0), 0);
      if (!m.length && !b.includes(0)) return 1000 * b.reduce((s, v) => s + (v === me ? 1 : -1), 0);
      if (!d) return b.reduce((s, v, i) => s + (v === me ? worth(i) : v ? -worth(i) : 0), 0) + 4 * (turns(b, me).length - turns(b, 3 - me).length);
      if (!m.length) return go(b, 3 - turn, d, a, z, true);
      if (d > 50) m.sort((x, y) => worth(y) - worth(x));
      for (const i of m) { const v = go(put(b, i, turn), 3 - turn, d - 1, a, z, false); if (turn === me) a = Math.max(a, v); else z = Math.min(z, v); if (a >= z) break; } return turn === me ? a : z;
    };
    let best = [-1e9, -1]; for (const i of mix(turns(b, me)).sort((x, y) => worth(y) - worth(x))) { const v = go(put(b, i, me), 3 - me, deep - 1, best[0], 1e9, false); if (v > best[0]) best = [v, i]; } return best[1];
  }

  // ---- Chess. A board is 64 letters ("P" white, "p" black, "" empty), square 0 is a8.
  const START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", name = (i) => "abcdefgh"[i % 8] + (8 - (i >> 3)), at = (n) => "abcdefgh".indexOf(n[0]) + 8 * (8 - n[1]);
  function read(fen) { const [b, turn, castle, ep, half] = fen.split(" "); return { b: [...b.replaceAll("/", "").replace(/\d/g, (d) => " ".repeat(d))].map((c) => c.trim()), white: turn === "w", castle: castle === "-" ? "" : castle, ep: ep === "-" ? -1 : at(ep), half: Number(half) || 0 }; }
  const isWhite = (p) => p !== "" && p < "a", KNIGHT = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]], ROOK = RAYS.slice(0, 4), BISHOP = RAYS.slice(4), GO = { n: KNIGHT, r: ROOK, b: BISHOP, q: RAYS, k: RAYS };
  function hit(b, i, white) {                                    // is square i attacked by white (or black)?
    const x = i % 8, y = i >> 3, on = (u, v) => (u >= 0 && u < 8 && v >= 0 && v < 8 ? b[v * 8 + u] : ""), is = (p, k) => p && isWhite(p) === white && k.includes(p.toLowerCase());
    const d = white ? 1 : -1; if (is(on(x - 1, y + d), "p") || is(on(x + 1, y + d), "p") || KNIGHT.some(([a, c]) => is(on(x + a, y + c), "n")) || RAYS.some(([a, c]) => is(on(x + a, y + c), "k"))) return true;
    return RAYS.some(([a, c], k) => { let u = x + a, v = y + c; while (u >= 0 && u < 8 && v >= 0 && v < 8) { const p = b[v * 8 + u]; if (p) return is(p, k < 4 ? "rq" : "bq"); u += a; v += c; } return false; });
  }
  const king = (s, white) => s.b.indexOf(white ? "K" : "k"), check = (s) => hit(s.b, king(s, s.white), !s.white);
  function step(s, m) {
    const b = [...s.b], p = b[m.from], low = p.toLowerCase(), took = b[m.to] || (low === "p" && m.to === s.ep); b[m.to] = m.up ? (s.white ? m.up.toUpperCase() : m.up) : p; b[m.from] = "";
    if (low === "p" && m.to === s.ep) b[m.to + (s.white ? 8 : -8)] = "";
    if (low === "k" && Math.abs(m.to - m.from) === 2) { const r = m.to > m.from ? [m.from + 3, m.from + 1] : [m.from - 4, m.from - 1]; b[r[1]] = b[r[0]]; b[r[0]] = ""; }
    let castle = s.castle; for (const [q, c] of [[60, "KQ"], [63, "K"], [56, "Q"], [4, "kq"], [7, "k"], [0, "q"]]) if (m.from === q || m.to === q) for (const x of c) castle = castle.replace(x, "");
    return { b, white: !s.white, castle, ep: low === "p" && Math.abs(m.to - m.from) === 16 ? (m.to + m.from) / 2 : -1, half: low === "p" || took ? 0 : s.half + 1 };
  }
  function rough(s, takes) {                                     // every move, before looking if your king is safe
    const r = [], { b, white } = s;
    for (let i = 0; i < 64; i++) {
      const p = b[i]; if (!p || isWhite(p) !== white) continue; const low = p.toLowerCase(), x = i % 8, y = i >> 3;
      if (low === "p") {
        const d = white ? -8 : 8, add = (to) => { if (to < 8 || to > 55) for (const up of "qrbn") r.push({ from: i, to, up }); else r.push({ from: i, to }); };
        if (!b[i + d]) { if (!takes || i + d < 8 || i + d > 55) add(i + d); if (!takes && y === (white ? 6 : 1) && !b[i + 2 * d]) add(i + 2 * d); }
        for (const c of [-1, 1]) { const to = i + d + c; if (x + c >= 0 && x + c < 8 && ((b[to] && isWhite(b[to]) !== white) || to === s.ep)) add(to); } continue;
      }
      for (const [a, c] of GO[low]) { let u = x + a, v = y + c; while (u >= 0 && u < 8 && v >= 0 && v < 8) { const q = b[v * 8 + u]; if (q && isWhite(q) === white) break; if (q || !takes) r.push({ from: i, to: v * 8 + u }); if (q || low === "n" || low === "k") break; u += a; v += c; } }
      if (low === "k" && !takes) for (const [c, way] of [[white ? "K" : "k", 1], [white ? "Q" : "q", -1]]) if (s.castle.includes(c) && !b[i + way] && !b[i + 2 * way] && (way > 0 || !b[i - 3]) && !hit(b, i, !white) && !hit(b, i + way, !white)) r.push({ from: i, to: i + 2 * way });
    }
    return r;
  }
  const legal = (s, takes) => rough(s, takes).filter((m) => { const n = step(s, m); return !hit(n.b, king(n, s.white), !s.white); });
  const perft = (s, d) => (d === 0 ? 1 : legal(s).reduce((n, m) => n + perft(step(s, m), d - 1), 0));
  const VALUE = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 0 };
  const lone = (b) => { const r = b.filter((p) => p && p.toLowerCase() !== "k").map((p) => p.toLowerCase()); return !r.length || (r.length === 1 && "nb".includes(r[0])); };
  function points(s) {                                           // how good it is for the one whose turn it is
    let v = 0, big = 0; for (const p of s.b) if (p && "qrbn".includes(p.toLowerCase())) big += VALUE[p.toLowerCase()];
    for (let i = 0; i < 64; i++) {
      const p = s.b[i]; if (!p) continue; const w = isWhite(p), low = p.toLowerCase(), x = i % 8, y = w ? 7 - (i >> 3) : i >> 3, mid = 3.5 - Math.max(Math.abs(x - 3.5), Math.abs(y - 3.5)); let k = VALUE[low];
      if (low === "p") k += y * y * 2 + (x > 1 && x < 6 ? y * 3 : 0); else if (low === "n") k += mid * 12 - 15; else if (low === "b") k += mid * 6; else if (low === "q") k += mid * 2; else if (low === "r") k += y === 6 ? 15 : 0; else k += big > 2600 ? (y === 0 && x !== 3 && x !== 4 ? 25 : 0) - y * 15 : mid * 14;
      v += w === s.white ? k : -k;
    }
    return v;
  }
  function chessBest(s, deep, ms = 2500, seen = []) {
    const end = Date.now() + ms, sort = (l, b) => l.sort((x, y) => (VALUE[(b[y.to] || "").toLowerCase()] || 0) * 10 - (VALUE[b[y.from].toLowerCase()] || 0) - (VALUE[(b[x.to] || "").toLowerCase()] || 0) * 10 + (VALUE[b[x.from].toLowerCase()] || 0));
    const quiet = (s, a, z, d) => { const v = points(s); if (v >= z || !d) return v; a = Math.max(a, v); for (const m of sort(legal(s, true), s.b)) { const w = -quiet(step(s, m), -z, -a, d - 1); if (w >= z) return w; a = Math.max(a, w); } return a; };
    const go = (s, d, a, z, far) => { if (Date.now() > end) throw end; if (lone(s.b) || s.half >= 100) return 0; if (!d) return quiet(s, a, z, 4); const l = legal(s); if (!l.length) return check(s) ? far - 99999 : 0; for (const m of sort(l, s.b)) { const v = -go(step(s, m), d - 1, -z, -a, far + 1); if (v >= z) return v; a = Math.max(a, v); } return a; };
    let all = mix(legal(s)), best = all[0];
    for (let d = 1; d <= deep; d++) { let a = -1e9, now = null; try { for (const m of [best, ...sort(all.filter((x) => x !== best), s.b)]) { const n = step(s, m), again = seen.filter((k) => k === key(n)).length, v = again > 1 ? 0 : -go(n, d - 1, -1e9, -a, 1); if (v > a) { a = v; now = m; } } } catch (e) { if (e !== end) throw e; if (now) best = now; break; } best = now || best; }
    return best;
  }
  const key = (s) => s.b.map((p) => p || ".").join("") + s.white + s.castle + s.ep;
  function over(s, seen = []) { if (!legal(s).length) return check(s) ? (s.white ? "black" : "white") : "stalemate"; if (lone(s.b)) return "not enough pieces"; if (s.half >= 100) return "50 moves"; return seen.filter((k) => k === key(s)).length >= 3 ? "3 times the same" : null; }
  function say(s, m) {                                           // the way people write a move: Nf3, exd5, O-O, e8=Q#
    const p = s.b[m.from].toLowerCase(), n = step(s, m), end = check(n) ? (legal(n).length ? "+" : "#") : ""; if (p === "k" && Math.abs(m.to - m.from) === 2) return (m.to > m.from ? "O-O" : "O-O-O") + end;
    const took = s.b[m.to] || (p === "p" && m.to === s.ep); if (p === "p") return (took ? name(m.from)[0] + "x" : "") + name(m.to) + (m.up ? "=" + m.up.toUpperCase() : "") + end;
    const o = legal(s).filter((x) => x.to === m.to && x.from !== m.from && s.b[x.from] === s.b[m.from]), id = !o.length ? "" : o.every((x) => x.from % 8 !== m.from % 8) ? name(m.from)[0] : o.every((x) => x.from >> 3 !== m.from >> 3) ? name(m.from)[1] : name(m.from); return p.toUpperCase() + id + (took ? "x" : "") + name(m.to) + end;
  }

  // ---- Word guess: 2 = right place, 1 = in the word, 0 = not
  function marks(word, guess) { const r = Array(word.length).fill(0), left = []; [...word].forEach((c, i) => (guess[i] === c ? (r[i] = 2) : left.push(c))); [...guess].forEach((c, i) => { const k = left.indexOf(c); if (!r[i] && k >= 0) { r[i] = 1; left.splice(k, 1); } }); return r; }

  // ---- Sliding puzzle, lights, maze
  const beside = (i, w, h = w) => [i % w ? i - 1 : -1, i % w < w - 1 ? i + 1 : -1, i - w, i + w].filter((j) => j >= 0 && j < w * h);
  function tiles(w = 4) { let b = [...seq(w * w - 1).map((i) => i + 1), 0], e = w * w - 1, last = -1; for (let k = 0; k < 60 * w * w || b.every((v, i) => v === (i + 1) % (w * w)); k++) { const o = beside(e, w).filter((j) => j !== last), j = o[rnd(o.length)]; b[e] = b[j]; b[j] = 0; last = e; e = j; } return b; }
  const press = (b, i, w = 5) => { const n = [...b]; for (const k of [i, ...beside(i, w)]) n[k] = !n[k]; return n; };
  function lights(w = 5, n = 8) { let b; do { b = Array(w * w).fill(false); for (const i of mix(seq(w * w)).slice(0, n)) b = press(b, i, w); } while (!b.some(Boolean)); return b; }
  function maze(w, h) {                                          // for each room, the rooms you can walk to
    const go = seq(w * h).map(() => []), seen = new Set([0]), path = [0]; while (path.length) { const i = path.at(-1), o = beside(i, w, h).filter((j) => !seen.has(j)); if (!o.length) { path.pop(); continue; } const j = o[rnd(o.length)]; go[i].push(j); go[j].push(i); seen.add(j); path.push(j); } return go;
  }
  function route(go, from, to) { const back = { [from]: -1 }, q = [from]; while (q.length) { const i = q.shift(); if (i === to) { const r = []; for (let k = to; k !== -1; k = back[k]) r.unshift(k); return r; } for (const j of go[i]) if (!(j in back)) { back[j] = i; q.push(j); } } return null; }

  // ---- Falling blocks: 10 wide, 20 high
  const SHAPES = { I: [[0, 1], [1, 1], [2, 1], [3, 1], 4], O: [[0, 0], [1, 0], [0, 1], [1, 1], 2], T: [[1, 0], [0, 1], [1, 1], [2, 1], 3], S: [[1, 0], [2, 0], [0, 1], [1, 1], 3], Z: [[0, 0], [1, 0], [1, 1], [2, 1], 3], J: [[0, 0], [0, 1], [1, 1], [2, 1], 3], L: [[2, 0], [0, 1], [1, 1], [2, 1], 3] };
  const cells = (p) => { const s = SHAPES[p.kind], n = s[4]; let c = s.slice(0, 4); for (let k = 0; k < p.turn % 4; k++) c = c.map(([x, y]) => [n - 1 - y, x]); return c.map(([x, y]) => [x + p.x, y + p.y]); };
  const room = (b, p) => cells(p).every(([x, y]) => x >= 0 && x < 10 && y < 20 && (y < 0 || !b[y * 10 + x]));
  function land(b, p) { const n = [...b]; for (const [x, y] of cells(p)) if (y >= 0) n[y * 10 + x] = p.kind; const rows = seq(20).map((y) => n.slice(y * 10, y * 10 + 10)).filter((r) => !r.every(Boolean)), gone = 20 - rows.length; return { board: [...Array(gone * 10).fill(""), ...rows.flat()], gone, over: cells(p).some(([, y]) => y < 0) }; }

  out.Play = { rnd, mix, seq, slide, merge, stuck, PEERS, fits, solutions, sudoku, around, mines, open, three, ticBest, drop, four, fourBest, flips, turns, put, reversiBest, START, name, at, read, check, king, step, legal, perft, chessBest, key, over, say, isWhite, marks, beside, tiles, press, lights, maze, route, SHAPES, cells, room, land };
})(typeof window === "undefined" ? globalThis : window);
