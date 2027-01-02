// The city comes in packs of 512 x 512 m. The page keeps the ones around the player in arrays that wrap round (a position goes to its remainder), so nothing is moved when the view travels on.
const FL = v => Math.floor(v) || 0; // whole metres, also west and north of the harbour where positions are negative
const PACK = 512, HOME = [0, 0, 2176, 3456]; // HOME: the harbour basin, whose water lies still and belongs to the blocks; outside it the open sea is drawn in one piece
const athome = (x, z) => x >= HOME[0] && z >= HOME[1] && x < HOME[2] && z < HOME[3];
// names of the blocks -> numbers and kinds. 0 air, 1 opaque, 2 water, 3 cut-out cube, 4 plant (crossed quads), 5 thin post. Rooms are 'indoor' cells: air, with their own light.
function blockTables(names) {
  const ID = {}; names.forEach((n, i) => ID[n] = i);
  const KIND = new Uint8Array(256).fill(1); KIND[0] = KIND[ID.indoor] = 0; KIND[ID.water] = 2; KIND[ID.rail] = 3; KIND[ID.reed] = KIND[ID.flower_o] = KIND[ID.flower_r] = 4; KIND[ID.post] = KIND[ID.trunk_thin] = KIND[ID.lamp] = 5;
  const LEAF = new Uint8Array(256), GLASS = new Uint8Array(256), TREE = new Uint8Array(256);
  for (const n of names) { const i = ID[n]; if (n.startsWith('leaf_')) LEAF[i] = TREE[i] = 1; if (n.startsWith('win_') || n === 'town_win' || n === 'red_glass') GLASS[i] = 1; if (/trunk/.test(n)) TREE[i] = 1; }
  return { ID, KIND, LEAF, GLASS, TREE };
}
// Unpacks one download: heights and distances were stored as differences and byte planes, trees as one record each, woods only as ground they stand on.
function decodePack(meta, raw, names) {
  const Q = PACK, N = Q * Q, NC = 1024, { ID, KIND } = blockTables(names), X0 = meta.i * Q, Z0 = meta.j * Q; let o = NC * 4;
  const hdr = new Uint32Array(raw.slice(0, o).buffer), cb = new Uint16Array(raw.slice(o, o += NC * 2).buffer), lo = raw.subarray(o, o += N), hi = raw.subarray(o, o += N), S = raw.slice(o, o += N), HG = new Uint16Array(N), HF = new Int8Array(N), up = new Int32Array(Q);
  for (let z = 0, k = 0; z < Q; z++) { let a = 0; for (let x = 0; x < Q; x++, k++) { const v = lo[k] | hi[k] << 8; a += v >> 1 ^ -(v & 1); const h = up[x] += a, g = h + 8 >> 4; HG[k] = g; HF[k] = Math.round((h - g * 16) * 15.875); } }
  const n0 = meta.runs, R = [0, 1, 2, 3].map(i => raw.subarray(o + i * n0, o + (i + 1) * n0)); o += n0 * 4; const SZ = meta.sizes, part = {}; for (const k in SZ) part[k] = raw.subarray(o, o += SZ[k]);
  const none = new Uint8Array(0), zip = (b, t) => { if (!b) return new t(0); const n = b.length >> 1, r = new t(n * 2 / t.BYTES_PER_ELEMENT), q = new Uint8Array(r.buffer); for (let i = 0; i < n; i++) { q[i * 2] = b[i]; q[i * 2 + 1] = b[n + i]; } return r; }, turn = (b, m) => { const u = zip(b, Uint16Array), n = u.length / m | 0, r = new Uint16Array(u.length); for (let c = 0; c < m; c++) for (let i = 0; i < n; i++) r[i * m + c] = u[c * n + i]; return r; };
  const disp = zip(part.disp, Int8Array), eid = zip(part.eid, Uint16Array), sdf = zip(part.sdf, Uint8Array), df = part.df ? zip(part.df, Int8Array) : null, wall = (part.wall || none).slice();
  // everything below is in metres of the whole map
  const fu = turn(part.fac, 18), fac = new Float32Array(fu.length); for (let i = 0; i < fu.length; i++) { const c = i % 18; fac[i] = c < 4 ? fu[i] / 16 - 512 + (c & 1 ? Z0 : X0) : c > 9 && c < 17 ? fu[i] / 32 : fu[i]; }
  const loc = (b, m, n) => { const u = turn(b, m), r = new Float32Array(u.length); for (let i = 0; i < u.length; i++) { const c = i % m; r[i] = c < n ? u[i] / 64 - 24 + (c & 1 ? Z0 : X0) : u[i]; } return r; }, line = loc(part.line, 6, 4), curb = loc(part.curb, 4, 4);
  const u16 = (b, p) => b[p] | b[p + 1] << 8, quad = [], furn = [], door = [], room = []; { const b = part.quad || none; for (let p = 0; p < b.length;) { const c = b[p], n = b[p + 1], q = [c]; p += 2; for (let i = 0; i < n; i++, p += 4) q.push(u16(b, p) / 64 - 24 + X0, u16(b, p + 2) / 64 - 24 + Z0); quad.push(q); } }
  { const b = part.furn || none; for (let p = 0; p < b.length; p += 8) furn.push(b[p], u16(b, p + 1), u16(b, p + 3) / 16 + X0, u16(b, p + 5) / 16 + Z0, b[p + 7]); }
  { const b = part.door || none; for (let p = 0; p < b.length; p += 9) door.push([u16(b, p) / 16 + X0, u16(b, p + 2) / 16 + Z0, u16(b, p + 4), b[p + 6], b[p + 7], b[p + 8]]); }
  { const b = part.room || none; for (let p = 0; p < b.length; p += 19) room.push([u16(b, p), u16(b, p + 2), u16(b, p + 4), u16(b, p + 6) / 16 + X0, u16(b, p + 8) / 16 + Z0, u16(b, p + 10) / 16, u16(b, p + 12) / 16, b[p + 14], u16(b, p + 15), b[p + 17], b[p + 18]]); }
  const cell = new Uint8Array(N), T = HG.slice(), at_ = (k, i) => ((k >> 5) * 16 + (i >> 4)) * Q + (k & 31) * 16 + (i & 15);
  { let q = 0; for (let k = 0; k < NC; k++) for (const e = q + hdr[k]; q < e; q++) { const w = at_(k, R[0][q]), y = R[1][q] + cb[k]; if (y - HG[w] < 26) cell[w] = 1; if (KIND[R[3][q]] === 1) { const t = y + R[2][q] - 1; if (t > T[w]) T[w] = t; } } }
  // trees grow into blocks: leaves first, so walls and bridges replace them
  const K = [], cnt = new Uint32Array(NC), tree = [], LV = [ID.leaf_dark, ID.leaf_mid, ID.leaf_light]; let over = 0;
  const add = (x, z, y, n, i) => { if (n < 1) return; const k = (z >> 4) * 32 + (x >> 4); let r = y - cb[k]; if (r + n > 255) n = 255 - r; if (r < 0 || n < 1) { over++; return; } K.push(k, (z & 15) << 4 | x & 15, r, n, i); cnt[k]++; if (KIND[i] === 1 && y + n - 1 > T[z * Q + x]) T[z * Q + x] = y + n - 1; };
  const plant = (x, z, r, h, c, k, mine) => { const xi = Math.floor(x), zi = Math.floor(z), inn = xi >= 0 && zi >= 0 && xi < Q && zi < Q, y = HG[Math.max(0, Math.min(Q - 1, zi)) * Q + Math.max(0, Math.min(Q - 1, xi))] + 1, q = Math.ceil(r), l = LV[k < 3 ? k : 1]; if (mine) tree.push(x + X0, z + Z0, r, h, c, k);
    for (let b = Math.max(0, zi - q); b <= Math.min(Q - 1, zi + q); b++) for (let a = Math.max(0, xi - q); a <= Math.min(Q - 1, xi + q); a++) { const m = 1 - ((a + .5 - x) ** 2 + (b + .5 - z) ** 2) / (r + .3) ** 2, w = b * Q + a; if (m <= 0 || cell[w]) continue; const s = Math.sqrt(m), t = Math.round(y + h + c * .9 + s * c * .75), u = Math.max(Math.round(y + h + c * .5 - s * c * .55), HG[w] + 1); add(a, b, u, t - u, l); }
    if (inn && !cell[zi * Q + xi]) add(xi, zi, y, h + 1, r < 3 ? ID.trunk_thin : ID.trunk); };
  { const b = part.tree || none, n = b.length / 8; for (let i = 0; i < n; i++) { const x = (b[i] | b[n + i] << 8) / 16 - 24, z = (b[n * 2 + i] | b[n * 3 + i] << 8) / 16 - 24; plant(x, z, b[n * 4 + i] / 30, b[n * 5 + i], b[n * 6 + i] / 20, b[n * 7 + i], x >= 0 && z >= 0 && x < Q && z < Q); } }
  if (meta.wood) { // woods: one tree about every nine metres wherever the ground is forest and there is room; the same numbers every time
    const rn = (a, b, c) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); h = Math.imul(h ^ h >>> 15, 2246822519); return ((h ^ h >>> 16) >>> 0) / 4294967296; }, soft = new Uint8Array(256); for (const n of ['forest', 'grass', 'drygrass', 'dirt', 'rock']) soft[ID[n]] = 1;
    const nz = (x, z) => { const a = Math.floor(x / 70), b = Math.floor(z / 70), u = x / 70 - a, v = z / 70 - b; return (rn(a, b, 9) * (1 - u) + rn(a + 1, b, 9) * u) * (1 - v) + (rn(a, b + 1, 9) * (1 - u) + rn(a + 1, b + 1, 9) * u) * v; };
    for (const [id, sp, r0, r1, room_] of [[ID.forest, 8.8, 4.1, 5, 2.2], [ID.bush, 6.6, 2.3, 3.1, 1.6]]) { if (id === undefined) continue; const rs = sp * .87; for (let r = Math.floor(Z0 / rs) - 1; r <= (Z0 + Q) / rs + 1; r++) for (let c = Math.floor(X0 / sp) - 1; c <= (X0 + Q) / sp + 1; c++) {
      const x = (c + (r & 1) * .5) * sp + (rn(c, r, 1) - .5) * sp * .56 - X0, z = r * rs + (rn(c, r, 2) - .5) * sp * .56 - Z0; if (x < 0 || z < 0 || x >= Q || z >= Q || S[(z | 0) * Q + (x | 0)] !== id || cell[(z | 0) * Q + (x | 0)]) continue;
      let near = 9; for (let a = 0; a < 8 && near > room_; a++) for (let d = 1; d < 6; d += 1.2) { const u = x + Math.cos(a * .7854) * d | 0, v = z + Math.sin(a * .7854) * d | 0; if (u < 0 || v < 0 || u >= Q || v >= Q) break; const w = v * Q + u; if (cell[w] || !soft[S[w]] && S[w] !== ID.bush) { near = Math.min(near, d); break; } } if (near < room_) continue;
      const q = nz(x + X0, z + Z0), f = rn(c, r, 3), rr = Math.min(r0 + (r1 - r0) * rn(c, r, 4), near + 1.6); plant(x, z, rr, sp > 8 ? 2 + (rn(c, r, 5) * 3 | 0) : 2, rr * (.75 + .2 * rn(c, r, 6)), f < .55 - .3 * q ? 0 : f < .85 - .3 * q ? 1 : 2, 1); } } }
  const off = new Uint32Array(NC + 1); for (let k = 0; k < NC; k++) off[k + 1] = off[k] + hdr[k] + cnt[k]; const runs = new Uint8Array(off[NC] * 4), at = off.slice(); for (let i = 0; i < K.length; i += 5) { const p = at[K[i]]++ * 4; runs[p] = K[i + 1]; runs[p + 1] = K[i + 2]; runs[p + 2] = K[i + 3]; runs[p + 3] = K[i + 4]; }
  { let q = 0; for (let k = 0; k < NC; k++) for (let e = hdr[k], p = at[k] * 4; e--; q++) { runs[p++] = R[0][q]; runs[p++] = R[1][q]; runs[p++] = R[2][q]; runs[p++] = R[3][q]; } }
  return { i: meta.i, j: meta.j, HG, HF, S, T, disp, eid, sdf, df, wall, runs, off, cb, fac, line, curb, quad, furn, door, room, tree: new Float32Array(tree), lamps: meta.lamps || [], signs: meta.signs || [], lifts: meta.lifts || [], roofs: meta.roofs || [], props: meta.props || [], rt: meta.rt, wood: meta.wood };
}
// Shared by the page and its worker: the loaded part of the city and its blocks.
function makeWorld(meta, dim) {
  const { W, D } = dim, { names } = meta, H = 1000, A = 256, XM = W - 1, ZM = D - 1, SW = W / PACK, SD = D / PACK, N = W * D, T_ = blockTables(names), { ID, KIND } = T_;
  const HG = new Uint16Array(N).fill(1), HF = new Int8Array(N), S = new Uint8Array(N).fill(ID.mud), T = new Uint16Array(N).fill(1), EID = new Uint16Array(N), DISP = new Int8Array(N * 2), DF = new Int8Array(N * 2), /* DF: how far a bridge deck stands above or below its block, 1/254 m: of the top one, of the one below */ WB = new Uint8Array(N >> 3), SDF = dim.sdf ? new Uint8Array(N * 2) : null;
  const slots = new Array(SW * SD).fill(null), packs = () => slots.filter(Boolean), WAT = ID.water, edits = new Map(), cache = new Map(), pc = new Map(), was = new Map(); // was: ground as it stood before anybody touched it
  const k_ = (x, z) => (Math.floor(z) & ZM) * W + (Math.floor(x) & XM), slot = (i, j) => (j & SD - 1) * SW + (i & SW - 1), packAt = (i, j) => { const p = slots[slot(i, j)]; return p !== null && p.i === i && p.j === j ? p : null; }, pack = (x, z) => packAt(Math.floor(x) >> 9, Math.floor(z) >> 9), has = (x, z) => pack(x, z) !== null;
  const wallAt = k => WB[k >> 3] >> (7 - (k & 7)) & 1, fh = k => HG[k] + HF[k] / 254, ck = (cx, cz) => cz * 65536 + cx, lampB = new Map(), LMP = new Set(); let cap = 600;
  function relamp() { lampB.clear(); LMP.clear(); for (const p of slots) if (p) for (const l of p.lamps) { LMP.add(k_(l[0], l[2])); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = ck((l[0] >> 5) + a, (l[2] >> 5) + b); (lampB.get(q) || lampB.set(q, []).get(q)).push(l); } } }
  // a pack moves in: its rows are copied to their places, the lists stay with it
  function put(P) {
    const q = slot(P.i, P.j); if (slots[q]) drop(slots[q].i, slots[q].j, 1); const x0 = (P.i * PACK) & XM, z0 = (P.j * PACK) & ZM, B = PACK; slots[q] = P;
    for (let z = 0; z < B; z++) { const a = z * B, b = (z0 + z) * W + x0; HG.set(P.HG.subarray(a, a + B), b); HF.set(P.HF.subarray(a, a + B), b); S.set(P.S.subarray(a, a + B), b); T.set(P.T.subarray(a, a + B), b); EID.set(P.eid.subarray(a, a + B), b); DISP.set(P.disp.subarray(a * 2, (a + B) * 2), b * 2); if (P.df) DF.set(P.df.subarray(a * 2, (a + B) * 2), b * 2); else DF.fill(0, b * 2, (b + B) * 2); WB.set(P.wall.subarray(a >> 3, a + B >> 3), b >> 3); if (SDF) SDF.set(P.sdf.subarray(a * 2, (a + B) * 2), b * 2); }
    P.HG = P.HF = P.S = P.T = P.eid = P.disp = P.df = P.wall = P.sdf = null; lx = 1e9; if (P.lamps.length) relamp();
  }
  function drop(i, j, quick) {
    const P = packAt(i, j); if (!P) return; slots[slot(i, j)] = null; for (let b = 0; b < 32; b++) for (let a = 0; a < 32; a++) { const k = ck(i * 32 + a, j * 32 + b); cache.delete(k); pc.delete(k); edits.delete(k); }
    const x0 = (i * PACK) & XM, z0 = (j * PACK) & ZM; for (const k of was.keys()) { const x = k % W, z = k / W | 0; if (x >= x0 && z >= z0 && x < x0 + PACK && z < z0 + PACK) was.delete(k); }
    if (!quick) for (let z = z0; z < z0 + PACK; z++) { const b = z * W + x0, e = b + PACK; HG.fill(1, b, e); HF.fill(0, b, e); S.fill(ID.mud, b, e); T.fill(1, b, e); EID.fill(0, b, e); DISP.fill(0, b * 2, e * 2); DF.fill(0, b * 2, e * 2); WB.fill(0, b >> 3, e >> 3); } lx = 1e9; if (P.lamps.length) relamp();
  }
  // 16 x 16 columns as blocks; y0 is the height of the first layer, everything under it is stone, everything over the last is air
  function chunk(cx, cz) {
    const k = ck(cx, cz); let c = cache.get(k); if (c) return c; const P = packAt(cx >> 5, cz >> 5); if (!P) return null;
    const q = (cz & 31) << 5 | cx & 31, cb = P.cb[q], ed = edits.get(k), b0 = ((cz * 16) & ZM) * W + ((cx * 16) & XM); let lo = 9999, hi = 6; for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) { const w = b0 + z * W + x, h = HG[w]; if (h < lo) lo = h; if (T[w] > hi) hi = T[w]; if (h > hi) hi = h; }
    for (let p = P.off[q] * 4, e = P.off[q + 1] * 4; p < e; p += 4) { const t = cb + P.runs[p + 1] + P.runs[p + 2]; if (t > hi) hi = t; } if (ed) for (const i of ed.keys()) { const y = i >> 8; if (y > hi) hi = y; if (y < lo) lo = y; }
    const y0 = Math.max(0, lo - 9), h_ = hi + 5 - y0; c = new Uint8Array(A * h_); c.y0 = y0; c.h = h_;
    for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
      const w = b0 + z * W + x, h = HG[w] - y0, i = z << 4 | x, wl = wallAt(w) ? ID.concrete : ID.dirt; for (let y = 0; y < h; y++) c[y * A + i] = y > h - 6 && wl !== ID.dirt ? wl : y > h - 3 ? ID.dirt : ID.stone;
      c[h * A + i] = S[w]; if (HG[w] === 1) for (let y = Math.max(0, 2 - y0); y < 6 - y0; y++) c[y * A + i] = WAT;
    }
    for (let p = P.off[q] * 4, e = P.off[q + 1] * 4; p < e; p += 4) { const i = P.runs[p], a = cb + P.runs[p + 1] - y0, n = P.runs[p + 2], id = P.runs[p + 3]; for (let y = Math.max(0, a); y < a + n; y++) c[y * A + i] = id; }
    if (ed) for (const [i, id] of ed) c[i - y0 * A] = id;
    if (cache.size > cap) { let n = cap >> 2; for (const q of cache.keys()) { cache.delete(q); if (!--n) break; } }
    lx = 1e9; cache.set(k, c); return c;
  }
  // the untouched world, used to judge what a building stood on: a list of [column, from, to, id] for the chunk
  function orig(x, y, z) { const cx = x >> 4, cz = z >> 4, k = ck(cx, cz); let m = pc.get(k); if (!m) { m = new Map(); const P = packAt(cx >> 5, cz >> 5); if (P) { const q = (cz & 31) << 5 | cx & 31; for (let p = P.off[q] * 4, e = P.off[q + 1] * 4; p < e; p += 4) { const a = P.cb[q] + P.runs[p + 1]; (m.get(P.runs[p]) || m.set(P.runs[p], []).get(P.runs[p])).push(a, a + P.runs[p + 2], P.runs[p + 3]); } } if (pc.size > 200) pc.clear(); pc.set(k, m); } const L = m.get((z & 15) << 4 | x & 15); let v = 0; if (L) for (let i = 0; i < L.length; i += 3) if (y >= L[i] && y < L[i + 1]) v = L[i + 2]; return v; }
  let lx = 1e9, lz = 0, lc = null; const DK = new Uint8Array(256); for (const n of ['deck_road', 'deck_base']) if (ID[n]) DK[ID[n]] = 1;
  const sol = v => KIND[v] === 1 && !T_.LEAF[v], lean = (k, y) => (y >= T[k] - 1 ? DF[k * 2] : DF[k * 2 + 1]) / 254, sloped = k => DF[k * 2] !== 0 || DF[k * 2 + 1] !== 0;
  // height of a bridge deck at a corner, the mean of the cells around it; y: top block of the deck
  function deckH(x, z, y) { let s = 0, n = 0; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { const a = x + i, b = z + j; if (!has(a, b)) continue; const k = k_(a, b), h = fh(k); if (HG[k] >= y - 1) { if (Math.abs(h - y) < 1.3) { s += h + 1; n++; } continue; } for (let q = y + 1; q > y - 2; q--) { const v = get(a, q, b); if (DK[v] && !DK[get(a, q + 1, b)] || v && sol(v) && q === T[k] && DF[k * 2]) { s += q + 1 + lean(k, q); n++; break; } } } return n ? s / n : y + 1; }
  const deckTop = (x, z, y) => { const a = Math.floor(x), b = Math.floor(z), u = x - a, v = z - b; return (deckH(a, b, y) * (1 - u) + deckH(a + 1, b, y) * u) * (1 - v) + (deckH(a, b + 1, y) * (1 - u) + deckH(a + 1, b + 1, y) * u) * v; };
  function get(x, y, z) {
    const a = x >> 4, b = z >> 4; if (a !== lx || b !== lz) { lc = chunk(a, b); lx = a; lz = b; } if (lc === null) return 0;
    y -= lc.y0; return y < 0 ? ID.stone : y >= lc.h ? 0 : lc[y * A + ((z & 15) << 4 | x & 15)];
  }
  function write(x, y, z, id) { // one block; the chunk is built again when it grows out of its layers
    const a = x >> 4, b = z >> 4, k = ck(a, b), i = (z & 15) << 4 | x & 15; let e = edits.get(k); if (!e) edits.set(k, e = new Map()); let c = chunk(a, b); if (!c) return null; e.set(y * A + i, id); if (y < c.y0 || y >= c.h + c.y0) { cache.delete(k); lx = 1e9; c = chunk(a, b); } else c[(y - c.y0) * A + i] = id; return c;
  }
  const retop = (x, z) => { const c = chunk(x >> 4, z >> 4); if (!c) return; let t = c.h - 1; const i = (z & 15) << 4 | x & 15; while (t > 0 && KIND[c[t * A + i]] !== 1) t--; T[k_(x, z)] = t + c.y0; };
  function set(x, y, z, id) { if (!has(x, z) || y < 1 || y >= H) return; write(x, y, z, id); retop(x, z); }
  // list = [x,y,z,id, ...]; ground = [x,z,height,id, ...]
  function apply(list, ground) {
    const seen = new Map();
    for (let i = 0; i < ground.length; i += 4) { const x = ground[i], z = ground[i + 1]; if (!has(x, z)) continue; const w = k_(x, z), h0 = HG[w], h1 = ground[i + 2], q = (z & 15) << 4 | x & 15, ek = ck(x >> 4, z >> 4); if (!was.has(w)) was.set(w, [HG[w], HF[w], S[w]]); HG[w] = h1; HF[w] = 0; S[w] = ground[i + 3]; let e = edits.get(ek); if (!e) edits.set(ek, e = new Map()); for (let y = h0 + 1; y <= h1; y++) e.delete(y * A + q); for (let y = h1 + 1; y <= h0; y++) e.set(y * A + q, 0); cache.delete(ek); seen.set(w, [x, z]); } lx = 1e9;
    for (let i = 0; i < list.length; i += 4) { const x = list[i], z = list[i + 2]; if (!has(x, z)) continue; write(x, list[i + 1], z, list[i + 3]); seen.set(k_(x, z), [x, z]); }
    lx = 1e9; for (const [x, z] of seen.values()) retop(x, z); lx = 1e9;
  }
  function restore() { const L = []; for (const [k, e] of edits) { const cz = Math.round(k / 65536), cx = k - cz * 65536; for (const i of new Set([...e.keys()].map(i => i & 255))) L.push([cx * 16 + (i & 15), cz * 16 + (i >> 4)]); } for (const [k, v] of was) { HG[k] = v[0]; HF[k] = v[1]; S[k] = v[2]; } was.clear(); edits.clear(); cache.clear(); lx = 1e9; for (const [x, z] of L) { const w = k_(x, z), c = chunk(x >> 4, z >> 4); if (c) { T[w] = 0; retop(x, z); } } }
  return { W, D, H, G: meta.G, XM, ZM, ...T_, HG, HF, fh, wallAt, S, hg0: k => was.has(k) ? was.get(k)[0] : HG[k], T, SDF, GHOST: ID.ghost, DISP, DK, sloped, lean, deckH, deckTop, EID, slots, packs, packAt, pack, has, k: k_, put, drop, lampB, LMP, lk: (x, z) => ck(x >> 5, z >> 5), orig, chunk, get, set, apply, restore, edits, cache, setCap: n => cap = n };
}

function makeMesher(w, meta, LAY, SUN) {
  const { H, ID, KIND, T, GLASS, get, has, k: k_, lampB } = w, GH = w.GHOST, N = 16, P = N + 2;
  let NY = 320, grid = new Uint8Array(P * P * (NY + 2)), sunC = new Uint8Array(grid.length), skyC = new Uint8Array(grid.length), lampC = new Uint8Array(grid.length);
  const dx = SUN[0], dy = SUN[1], dz = SUN[2];
  let buf = new Uint8Array(1 << 20), cut = new Uint8Array(1 << 16), wat = new Uint8Array(1 << 16), nb = 0, nc = 0, nw = 0;
  const KC = KIND.slice(), IN = ID.indoor; KC[IN] = 1; let K = KC, openN = false;
  const AOF = [.52, .70, .86, 1];
  // face tables: axis d, sign, u axis, v axis (0=x 1=y 2=z); order keeps triangles counter-clockwise
  const F = [[0, 1, 2, 1], [0, -1, 2, 1], [1, 1, 0, 2], [1, -1, 0, 2], [2, 1, 0, 1], [2, -1, 0, 1]];
  let mask = new Float64Array(P * (NY + 2)), vs = new Uint8Array(P * (NY + 2) * 12);
  return function mesh(s, X0, Z0, open) {
    K = open ? KIND : KC; openN = !!open;
    // lowest and highest thing in the node, in blocks of this detail level
    let low_ = 99999, high = 6; for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) { const bx = X0 + x * s, bz = Z0 + z * s; if (!has(bx, bz)) continue; const k0 = k_(bx, bz); for (let q = 0; q < s; q++) for (let p = 0; p < s; p++) { const k = k0 + q * w.W + p; if (w.HG[k] < low_) low_ = w.HG[k]; if (T[k] > high) high = T[k]; } }
    if (low_ > 9999) low_ = 0; const Y0 = Math.max(0, (low_ / s | 0) - 2), HN = Math.min(254, ((high + 11) / s | 0) + 2 - Y0), gi = (x, y, z) => ((y + 1) * P + z + 1) * P + x + 1; if (HN > NY) { NY = HN; grid = new Uint8Array(P * P * (NY + 2)); sunC = new Uint8Array(grid.length); skyC = new Uint8Array(grid.length); lampC = new Uint8Array(grid.length); mask = new Float64Array(P * (NY + 2)); vs = new Uint8Array(P * (NY + 2) * 12); }
    { const e = P * P * (HN + 2); grid.fill(0, 0, e); sunC.fill(255, 0, e); skyC.fill(255, 0, e); lampC.fill(255, 0, e); } nb = nc = nw = 0;
    let ymax = 0; const calm = !athome(X0, Z0);
    if (s === 1) {
      for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) {
        const wx = X0 + x, wz = Z0 + z, c = w.chunk(wx >> 4, wz >> 4); if (!c) continue; const i = (wz & 15) << 4 | wx & 15, k = k_(wx, wz);
        for (let y = 0, e = Math.min(HN - 1, Math.max(T[k], w.HG[k] + 4, 6) + 6 - Y0), o = Y0 - c.y0; y < e; y++) { const q = y + o, v = q < 0 ? ID.stone : q < c.h ? c[q * 256 + i] : 0; if (v && v !== GH) { grid[gi(x, y, z)] = v; if (y > ymax) ymax = y; } }
      }
    } else {
      const half = s * s * s / 2, third = s * s * s / 3;
      for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) { const bx = X0 + x * s, bz = Z0 + z * s; if (!has(bx, bz)) continue; let hi = 5, lo = 99999; const k0 = k_(bx, bz); for (let q = 0; q < s; q++) for (let p = 0; p < s; p++) { const k = k0 + q * w.W + p; if (T[k] > hi) hi = T[k]; if (w.HG[k] < lo) lo = w.HG[k]; } hi = Math.min(HN - 1, ((hi + 1) / s | 0) - Y0); lo = Math.max(0, (lo / s | 0) - 1 - Y0); for (let y = 0; y < lo; y++) grid[gi(x, y, z)] = ID.stone;
       for (let y = lo; y <= hi; y++) {
        let n = 0, lf = 0, wt = 0, id = 0, alt = 0, low = 0;
        for (let yy = s - 1; yy >= 0; yy--) for (let zz = 0; zz < s; zz++) for (let xx = 0; xx < s; xx++) {
          const v = get(bx + xx, (y + Y0) * s + yy, bz + zz), k = v === GH ? 0 : KC[v];
          if (k === 2) wt++; else if (k === 1) { n++; if (w.LEAF[v]) lf++; if (v === ID.concrete || v === ID.steel_dark || v === IN || v >= ID.floor_terrazzo && v <= ID.stair) alt = v; else if (v === ID.dirt || v === ID.stone) low = v; else if (!id) id = v; }
        }
        const v = n >= half || (lf && n >= third) ? (id || alt || low) : wt + n >= half && wt ? ID.water : 0;
        if (v) { grid[gi(x, y, z)] = v; if (y > ymax) ymax = y; }
      } }
    }
    const lamps = lampB.get(w.lk(X0 + 8 * s, Z0 + 8 * s)) || [];
    const opq = i => K[grid[i]] === 1;
    let gv = 0;
    function sun(x, y, z, i) {
      let v = sunC[i]; if (v !== 255) return v;
      let px = X0 + (x + .5) * s, py = (y + Y0 + .5) * s, pz = Z0 + (z + .5) * s; v = 15; let room = s === 1 && grid[i] === IN; // daylight enters rooms only through glass
      for (let k = 0; k < 70; k++) {
        px += dx; py += dy; pz += dz; if (py >= H) break;
        const ix = Math.floor(px), iz = Math.floor(pz);
        if (room) { gv = get(ix, py | 0, iz); if (GLASS[gv]) room = false; else if (gv === 0) { v = 0; break; } }
        if (T[k_(ix, iz)] >= py && (s > 1 ? k > 0 : KIND[(gv = get(ix, py | 0, iz))] === 1 && !GLASS[gv])) { v = 0; break; }
      }
      return sunC[i] = v;
    }
    function sky(x, y, z, i) {
      let v = skyC[i]; if (v !== 255) return v;
      const wx = X0 + ((x + .5) * s | 0), wz = Z0 + ((z + .5) * s | 0), wy = (y + Y0 + .5) * s; let n = 0;
      const t = (a, b) => T[k_(wx + a, wz + b)] < wy ? 1 : 0;
      n = 3 * t(0, 0) + t(3, 0) + t(-3, 0) + t(0, 3) + t(0, -3) + t(7, 0) + t(-7, 0) + t(0, 7) + t(0, -7);
      return skyC[i] = 13 + Math.round(18 * n / 11);
    }
    function lamp(x, y, z, i) {
      let v = lampC[i]; if (v !== 255) return v; v = 0;
      const wx = X0 + (x + .5) * s, wy = (y + Y0 + .5) * s, wz = Z0 + (z + .5) * s;
      for (const l of lamps) { const d = Math.hypot(wx - l[0] - .5, wy - l[1] - .5, wz - l[2] - .5); if (d < 13) v = Math.max(v, 15 * Math.pow(1 - d / 13, 1.4)); }
      return lampC[i] = Math.round(v);
    }
    function grow(b, n) { if (n + 32 <= b.length) return b; const c = new Uint8Array(b.length * 2); c.set(b); return c; }
    const c = [0, 0, 0];
    for (let f = 0; f < 6; f++) {
      const [d, sg, ua, va] = F[f], dims = [N, ymax + 1, N], nu = dims[ua], nv = dims[va], nd = dims[d];
      const ustep = ua === 0 ? 1 : P, vstep = va === 1 ? P * P : P, dstep = (d === 0 ? 1 : d === 1 ? P * P : P) * sg;
      for (let q = 0; q < nd; q++) {
        let any = 0;
        for (let v = 0; v < nv; v++) for (let u = 0; u < nu; u++) {
          const m = v * nu + u; mask[m] = 0;
          c[d] = q; c[ua] = u; c[va] = v;
          const i = gi(c[0], c[1], c[2]), id = grid[i]; if (!id) continue;
          const kd = K[id]; if (kd > 3 || kd === 0) continue;
          const j = i + dstep, nk = K[grid[j]], ind = openN && grid[j] === IN;
          if (kd === 2) { if (f !== 2 || nk === 2 || nk === 1 || calm && (c[1] + Y0) * s < 7) continue; }
          else if (kd === 3) { if (nk === 1 || grid[j] === id || d === 1) continue; }
          else if (nk === 1 && !(openN && GLASS[grid[j]] && !GLASS[id])) {
            // skirt at node borders hides cracks between detail levels
            if (d === 1 || !(sg > 0 ? q === nd - 1 : q === 0)) continue;
            const y = c[1]; if (!(y < HN - 1 && (K[grid[i + P * P]] !== 1 || (y < HN - 2 && K[grid[i + 2 * P * P]] !== 1)))) continue;
          }
          if (c[1] === 0 && d !== 1) continue; if (f === 3 && c[1] === 0) continue;
          // light at the 4 corners from the 4 cells in front of each corner
          const fx = c[0] + (d === 0 ? sg : 0), fy = c[1] + (d === 1 ? sg : 0), fz = c[2] + (d === 2 ? sg : 0);
          const p = m * 12; let uni = true;
          for (let k = 0; k < 4; k++) {
            const du = k & 1 ? 1 : -1, dv = k & 2 ? 1 : -1;
            const o1 = opq(j + du * ustep), o2 = opq(j + dv * vstep), o3 = opq(j + du * ustep + dv * vstep);
            const ao = o1 && o2 ? 0 : 3 - o1 - o2 - o3;
            let su = 0, sk = 0, la = 0, n = 0;
            for (let e = 0; e < 4; e++) {
              if (e === 1 && o1 || e === 2 && o2 || e === 3 && (o3 || (o1 && o2))) continue;
              const a = e & 1 ? du : 0, b = e & 2 ? dv : 0;
              let x = fx, y = fy, z = fz; if (ua === 0) x += a; else z += a; if (va === 1) y += b; else z += b;
              if (x < -1 || z < -1 || x > N || z > N || y < 0 || y > HN) continue;
              const g = gi(x, y, z); su += sun(x, y, z, g); sk += sky(x, y, z, g); la += lamp(x, y, z, g); n++;
            }
            if (!n) { n = 1; sk = 14; su = 0; }
            vs[p + k * 3] = Math.round(su / n * (ao < 1 ? .6 : 1)); vs[p + k * 3 + 1] = Math.round(sk / n * AOF[ao]); vs[p + k * 3 + 2] = Math.round(la / n * AOF[ao]);
            if (k && (vs[p + k * 3] !== vs[p] || vs[p + k * 3 + 1] !== vs[p + 1] || vs[p + k * 3 + 2] !== vs[p + 2])) uni = false;
          }
          let di = id; if (f === 2 && id === ID.ceil_light) { const q = grid[i + 1], r = grid[i + P]; di = q && q !== id && q !== IN ? q : r && r !== id && r !== IN ? r : ID.floor_terrazzo; } const L = LAY[di * 3 + (f === 2 ? 0 : f === 3 ? 2 : 1)];
          mask[m] = uni ? 1 + L + vs[p] * 256 + vs[p + 1] * 4096 + vs[p + 2] * 131072 + (ind ? 2097152 : 0) : -(1 + L + (ind ? 256 : 0)); any = 1;
        }
        if (!any) continue;
        for (let v = 0; v < nv; v++) for (let u = 0; u < nu;) {
          const m = v * nu + u, key = mask[m]; if (!key) { u++; continue; }
          let wd = 1, ht = 1;
          if (key > 0) {
            while (u + wd < nu && mask[m + wd] === key) wd++;
            out: for (; v + ht < nv; ht++) for (let k = 0; k < wd; k++) if (mask[m + ht * nu + k] !== key) break out;
          }
          for (let a = 0; a < ht; a++) for (let b = 0; b < wd; b++) mask[m + a * nu + b] = 0;
          const L = key > 0 ? (key - 1) % 256 : (-key - 1) & 255, inn = key > 0 ? (key - 1 >= 2097152 ? 64 : 0) : (-key - 1 & 256 ? 64 : 0), p = m * 12, wa = L === meta.waterLayer, cu = L === meta.railLayer;
          let B = wa ? (wat = grow(wat, nw)) : cu ? (cut = grow(cut, nc)) : (buf = grow(buf, nb)), n = wa ? nw : cu ? nc : nb;
          // corner brightness decides the quad diagonal
          const br = k => vs[p + k * 3] + vs[p + k * 3 + 1], flip = br(0) + br(3) < br(1) + br(2);
          const ccw = (d === 0 ? sg < 0 : d === 1 ? sg < 0 : sg > 0);
          let ord = ccw ? [0, 1, 3, 2] : [0, 2, 3, 1]; if (flip) ord = [ord[1], ord[2], ord[3], ord[0]];
          for (const k of ord) {
            c[d] = q + (sg > 0 ? 1 : 0); c[ua] = u + (k & 1 ? wd : 0); c[va] = v + (k & 2 ? ht : 0);
            B[n++] = c[0]; B[n++] = c[1]; B[n++] = c[2]; B[n++] = f | inn; B[n++] = L; B[n++] = vs[p + k * 3] * 17; B[n++] = vs[p + k * 3 + 1] * 8; B[n++] = vs[p + k * 3 + 2] * 17;
          }
          if (wa) nw = n; else if (cu) nc = n; else nb = n;
          u += wd;
        }
      }
    }
    if (s === 1) for (let y = 0; y <= ymax; y++) for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
      const i = gi(x, y, z), id = grid[i]; if (KIND[id] < 4) continue;
      const a = sun(x, y, z, i) * 17, b = sky(x, y, z, i) * 8, l = lamp(x, y, z, i) * 17, L = LAY[id * 3 + 1];
      if (KIND[id] === 5) { // x and z in eighths of a block
        const r = id === ID.post ? 1 : 2, x0 = x * 8 + 4 - r, x1 = x0 + 2 * r, z0 = z * 8 + 4 - r, z1 = z0 + 2 * r;
        for (const [f, p, q, r1, t] of [[8, x1, z1, x1, z0], [9, x0, z0, x0, z1], [12, x0, z1, x1, z1], [13, x1, z0, x0, z0]]) {
          cut = grow(cut, nc); for (const [e, h] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { cut[nc++] = e ? r1 : p; cut[nc++] = y + h; cut[nc++] = e ? t : q; cut[nc++] = f; cut[nc++] = L; cut[nc++] = a; cut[nc++] = b; cut[nc++] = l; }
        }
        if (id === ID.lamp) { cut = grow(cut, nc); for (const [e, h] of [[0, 0], [0, 1], [1, 1], [1, 0]]) { cut[nc++] = e ? x1 : x0; cut[nc++] = y + 1; cut[nc++] = h ? z1 : z0; cut[nc++] = 10; cut[nc++] = L; cut[nc++] = a; cut[nc++] = b; cut[nc++] = l; } }
        continue;
      }
      for (const [x0, z0, x1, z1] of [[0, 0, 1, 1], [1, 0, 0, 1]]) for (const r of [0, 1]) {
        cut = grow(cut, nc); const A_ = r ? [x1, z1, x0, z0] : [x0, z0, x1, z1];
        for (const [e, t] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { cut[nc++] = x + (e ? A_[2] : A_[0]); cut[nc++] = y + t; cut[nc++] = z + (e ? A_[3] : A_[1]); cut[nc++] = 6; cut[nc++] = L; cut[nc++] = a; cut[nc++] = b; cut[nc++] = l; }
      }
    }
    const res = new Uint8Array(nb + nc + nw); res.set(buf.subarray(0, nb)); res.set(cut.subarray(0, nc), nb); res.set(wat.subarray(0, nw), nb + nc);
    return { data: res, no: nb >> 5, nc: nc >> 5, nw: nw >> 5, top: (ymax + 1 + Y0) * s, y0: Y0 * s };
  };
}
