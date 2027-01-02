// The world is one square of 16384 x 16384 m, kept in pages of 512 m that come and go with the player. A cell has the number k = z * 16384 + x everywhere.
// Shared by the page and its workers: unpacking a page, the paged world, chunk meshing.
const XA = -45600, XB = 35200, ZA = -30200, ZB = 50600; // how far anybody can go: the square is the detailed port, around it lie the open sea and the coast (outer.js)
const PAGE = 512, WW = 16384, PW = 32, NWALL = 131072; // NWALL: how many walls can be in memory at once
function kinds(names) {
  const ID = {}; names.forEach((n, i) => ID[n] = i);
  // 0 air, 1 opaque, 2 water, 3 cut-out cube, 4 plant (crossed quads), 5 thin post. Rooms are 'indoor' cells: air, with their own light.
  const KIND = new Uint8Array(256).fill(1), LEAF = new Uint8Array(256), GLASS = new Uint8Array(256), TREE = new Uint8Array(256);
  KIND[0] = KIND[ID.indoor] = 0; KIND[ID.water] = 2; KIND[ID.rail] = 3; KIND[ID.reed] = KIND[ID.flower_o] = KIND[ID.flower_r] = 4; KIND[ID.post] = KIND[ID.trunk_thin] = KIND[ID.lamp] = 5;
  for (const n of names) { const i = ID[n]; if (n.startsWith('leaf_')) LEAF[i] = TREE[i] = 1; if (n.startsWith('win_') || n === 'town_win' || n === 'red_glass') GLASS[i] = 1; if (/trunk/.test(n)) TREE[i] = 1; }
  return { ID, KIND, LEAF, GLASS, TREE };
}
// One page: heights were stored as differences and byte planes, trees as one record each. fb = first free row of the facade table given to this page.
function decodePage(buf, i, fb, meta, K) {
  const { ID, KIND } = K, P = PAGE, N = P * P, px = (i & 31) * P, pz = (i >> 5) * P, n0 = new DataView(buf.buffer, buf.byteOffset).getUint32(0, true), part = {}; let o = 4 + n0;
  for (const [k, n] of JSON.parse(new TextDecoder().decode(buf.subarray(4, 4 + n0)))) { part[k] = buf.subarray(o, o + n); o += n + (-n & 3); }
  const own = b => b.slice(), i16 = b => new Int16Array(own(b).buffer), hdr = new Uint16Array(own(part.run).buffer), lo = part.h.subarray(0, N), hi = part.h.subarray(N), S = own(part.s), HG = new Uint8Array(N), HF = new Int8Array(N), T = new Uint8Array(N), up = new Int32Array(P);
  for (let z = 0, k = 0; z < P; z++) { let a = 0; for (let x = 0; x < P; x++, k++) { const v = lo[k] | hi[k] << 8; a += v >> 1 ^ -(v & 1); const h = up[x] += a, g = h + 8 >> 4; HG[k] = g; HF[k] = Math.round((h - g * 16) * 15.875); } }
  // road paint is drawn as fine strips on top, so the painted cells themselves are plain asphalt
  const AW = ID.asphalt_w, AY = ID.asphalt_y, AS = ID.asphalt, plain = v => v === AW || v === AY ? AS : v; for (let k = 0; k < N; k++) S[k] = plain(S[k]);
  const DI = new Int8Array(N * 2), SD = new Uint8Array(N * 2), E = new Uint16Array(N), d = part.d, e = part.e, sd = part.sd; for (let k = 0; k < N; k++) { DI[k * 2] = d[k]; DI[k * 2 + 1] = d[N + k]; SD[k * 2] = sd[k]; SD[k * 2 + 1] = sd[N + k]; const q = e[k] | e[N + k] << 8; E[k] = q; /* counted from this page's first wall */ }
  // facades in world units of 1/16 m, and the same rows as the graphics card wants them
  const nf = part.f.length / 36, f = new Int16Array(nf * 18), FA = new Float32Array(f.length), ft = new Float32Array(Math.ceil(nf / 64) * 384 * 4);
  // rows come as differences, column by column: a wall starts where the last one ended
  for (let c = 0, k = 0, q = part.f, m = nf * 18; c < 18; c++) for (let j = 0; j < nf; j++, k++) f[j * 18 + c] = q[k] | q[m + k] << 8;
  for (let p = 0; p < nf * 18; p += 18) { if (p) { f[p] += f[p - 16]; f[p + 1] += f[p - 15]; } f[p + 2] += f[p]; f[p + 3] += f[p + 1]; }
  for (let j = 0; j < nf; j++) { const p = j * 18; for (let c = 0; c < 18; c++) FA[p + c] = c < 4 ? f[p + c] + (c & 1 ? pz : px) * 16 : f[p + c] & 65535; const F = FA, x0 = F[p] / 16, z0 = F[p + 1] / 16, a = F[p + 2] / 16 - x0, b = F[p + 3] / 16 - z0, l = Math.hypot(a, b) || 1, town = meta.names[F[p + 7]]?.startsWith('town'); ft.set([x0, z0, a / l, b / l, l, F[p + 4], F[p + 5], F[p + 6], F[p + 7], F[p + 8], F[p + 9], town ? (F[p + 17] ? (F[p + 17] > 3 ? 5 : 3) : 2) : F[p + 17], F[p + 10] / 32, F[p + 11] / 32, F[p + 12] / 32, F[p + 13] / 32, F[p + 14] / 32, F[p + 15] / 32, F[p + 16] / 32, ((x0 * 7 + z0 * 13 | 0) % 101) / 101], ((j >> 6) * 384 + (j & 63) * 6) * 4); }
  // trees grow into blocks: leaves first, so walls and bridges replace them
  const nr = part.r.length >> 2, R = [0, 1, 2, 3].map(j => part.r.subarray(j * nr, (j + 1) * nr)), cell = new Uint8Array(N), G = [], LV = [ID.leaf_dark, ID.leaf_mid, ID.leaf_light], cnt = new Uint32Array(1024); T.set(HG);
  { let q = 0; for (let k = 0; k < 1024; k++) { const bx = (k & 31) * 16, bz = (k >> 5) * 16; for (const e = q + hdr[k]; q < e; q++) { const w = (bz + (R[0][q] >> 4)) * P + bx + (R[0][q] & 15), t = R[1][q] + R[2][q] - 1; if (R[1][q] - HG[w] < 26) cell[w] = 1; if (KIND[R[3][q]] === 1 && t > T[w]) T[w] = t; } } }
  const add = (x, z, y, n, id) => { if (n < 1) return; const k = (z >> 4) * 32 + (x >> 4); G.push(k, (z & 15) << 4 | x & 15, y, n, id); cnt[k]++; const w = z * P + x; if (KIND[id] === 1 && y + n - 1 > T[w]) T[w] = y + n - 1; };
  const grow = (x, z, r, h, c, k, y) => { const xi = Math.floor(x), zi = Math.floor(z), q = Math.ceil(r), l = LV[k < 3 ? k : 1]; for (let b = Math.max(0, zi - q); b <= Math.min(P - 1, zi + q); b++) for (let a = Math.max(0, xi - q); a <= Math.min(P - 1, xi + q); a++) { const m = 1 - ((a + .5 - x) ** 2 + (b + .5 - z) ** 2) / (r + .3) ** 2, w = b * P + a; if (m <= 0 || cell[w]) continue; const s = Math.sqrt(m), t = Math.round(y + h + c * .9 + s * c * .75), u = Math.max(Math.round(y + h + c * .5 - s * c * .55), HG[w] + 1); add(a, b, u, t - u, l); } if (xi >= 0 && zi >= 0 && xi < P && zi < P && !cell[zi * P + xi]) add(xi, zi, y, h + 1, r < 3 ? ID.trunk_thin : ID.trunk); };
  straighten(DI, FA, nf, T, px, pz, meta.zones);
  let TR = new Float32Array((part.t.length >> 3) * 8), TO; const tv = new DataView(part.t.buffer, part.t.byteOffset, part.t.length), nt = part.t.length >> 3, T0 = T.slice();
  for (let j = 0; j < nt; j++) { const q = j * 8, x = tv.getUint16(q, true) / 16, z = tv.getUint16(q + 2, true) / 16, y = HG[(z | 0) * P + (x | 0)] + 1; let r = part.t[q + 4] / 30; const h = part.t[q + 5], c = part.t[q + 6] / 20, k = part.t[q + 7]; grow(x, z, r, h, c, k, y);
    let m = 99; for (let u = 0; u < 16; u++) { const a = u * .3927; for (let g = 1; g <= r + .6; g += .7) { const X = Math.floor(x + Math.cos(a) * g), Z = Math.floor(z + Math.sin(a) * g); if (X < 0 || Z < 0 || X >= P || Z >= P) break; const w = Z * P + X; if (E[w] && T0[w] > HG[w] + 2) { m = Math.min(m, g - .3); break; } } } if (m < r) r = Math.max(1.1, m); // keep crowns out of the buildings they stand beside
    TR.set([x + px, z + pz, r, h, c, k & 15, (((x + px) * 73 ^ (z + pz) * 151) & 1023) / 1023, 1], q); }
  const fv = new DataView(part.ft.buffer, part.ft.byteOffset, part.ft.length); for (let q = 0; q + 10 <= part.ft.length; q += 10) grow(fv.getInt16(q, true) / 16, fv.getInt16(q + 2, true) / 16, part.ft[q + 4] / 30, part.ft[q + 5], part.ft[q + 6] / 20, part.ft[q + 7], part.ft[q + 8]);
  { // sorted into squares of 32 m, so that the near ones are found at once
    const b = new Uint16Array(nt), n = new Uint32Array(257); for (let j = 0; j < nt; j++) { b[j] = (TR[j * 8 + 1] - pz >> 5) * 16 + (TR[j * 8] - px >> 5); n[b[j] + 1]++; } for (let j = 0; j < 256; j++) n[j + 1] += n[j]; const at = n.slice(), o = new Float32Array(nt * 8); for (let j = 0; j < nt; j++) { const y = HG[(tv.getUint16(j * 8 + 2, true) >> 4) * P + (tv.getUint16(j * 8, true) >> 4)] + HF[(tv.getUint16(j * 8 + 2, true) >> 4) * P + (tv.getUint16(j * 8, true) >> 4)] / 254 + .98, q = at[b[j]]++ * 8, k = j * 8; o[q] = TR[k]; o[q + 1] = y; o[q + 2] = TR[k + 1]; o[q + 3] = TR[k + 2]; o[q + 4] = TR[k + 3]; o[q + 5] = TR[k + 4]; o[q + 6] = TR[k + 5]; o[q + 7] = TR[k + 6]; } TR = o; TO = n; }
  const off = new Uint32Array(1025); for (let k = 0; k < 1024; k++) off[k + 1] = off[k] + hdr[k] + cnt[k]; const runs = new Uint8Array(off[1024] * 4), at = off.slice(); for (let q = 0; q < G.length; q += 5) { const p = at[G[q]]++ * 4; runs[p] = G[q + 1]; runs[p + 1] = G[q + 2]; runs[p + 2] = G[q + 3]; runs[p + 3] = G[q + 4]; }
  { let q = 0; for (let k = 0; k < 1024; k++) for (let e = hdr[k], p = at[k] * 4; e--; q++) { runs[p++] = R[0][q]; runs[p++] = R[1][q]; runs[p++] = R[2][q]; runs[p++] = plain(R[3][q]); } }
  const uv = new DataView(part.fu.buffer, part.fu.byteOffset, part.fu.length), nu = part.fu.length / 7 | 0, FU = new Float32Array(nu * 5), FO = new Uint32Array(1025), fk = j => (uv.getUint16(j * 7 + 4, true) >> 8) * 32 + (uv.getUint16(j * 7 + 2, true) >> 8); for (let j = 0; j < nu; j++) FO[fk(j) + 1]++; for (let j = 0; j < 1024; j++) FO[j + 1] += FO[j]; const fa = FO.slice(); for (let j = 0; j < nu; j++) { const q = j * 7; FU.set([part.fu[q], part.fu[q + 1], uv.getUint16(q + 2, true) / 16 + px, uv.getUint16(q + 4, true) / 16 + pz, part.fu[q + 6] / 256 * 6.28318], fa[fk(j)]++ * 5); }
  const wm = (b, n, m) => { const s = i16(b), r = new Float32Array(s.length); for (let j = 0; j < s.length; j++) { const c = j % n; r[j] = c < m ? s[j] / 16 + (c & 1 ? pz : px) : s[j]; } return r; };
  const Q = []; { const q = part.q, v = new DataView(q.buffer, q.byteOffset, q.length); let p = 0; while (p < q.length) { const n = q[p + 1]; Q.push(q[p], n); p += 2; for (let j = 0; j < n * 2; j++, p += 2) Q.push(v.getInt16(p, true) / 16 + (j & 1 ? pz : px)); } }
  return { i, fb, nf, HG, HF, S, T, E, DI, WB: own(part.w), runs, off, FA, ft, SD, TR, TO, FU, FO, L: wm(part.l, 6, 4), C: wm(part.c, 4, 4), Q: new Float32Array(Q) };
}
// The city behind the port comes without its straightened corners: they follow from the walls. Every grid corner where the height changes moves onto the
// nearest wall line, and the one nearest to a corner of the house moves right onto that corner. Inside the detailed windows (z...) the data has them already.
function straighten(DI, FA, nf, T, px, pz, zones) {
  const P = PAGE, N = P * P, fine = [], best = new Float32Array(N).fill(.95); for (const k in zones) if (k[0] === 'z') { const [, X, Z, w, d] = zones[k]; if (X < px + P && X + w > px && Z < pz + P && Z + d > pz) fine.push([X - px, Z - pz, X + w - px, Z + d - pz]); }
  if (fine.some(q => q[0] <= 0 && q[1] <= 0 && q[2] >= P && q[3] >= P)) return;
  const step = (x, z) => { let a = -1; for (let c = 0; c < 4; c++) { const X = x - (c & 1), Z = z - (c >> 1); if (X < 0 || Z < 0) continue; const t = T[Z * P + X]; if (a < 0) a = t; else if (t !== a) return true; } return x === 0 || z === 0; };
  const top = (x, z) => { let a = 0; for (let c = 0; c < 4; c++) { const X = x - (c & 1), Z = z - (c >> 1); if (X >= 0 && Z >= 0) a = Math.max(a, T[Z * P + X]); } return a; };
  // between two houses whose outlines run a few decimetres apart the taller wall wins, or its corners would jump from one line to the other
  const set = (x, z, r, qx, qz, h) => { const k = z * P + x; if (r >= .95) return; if (top(x, z) >= h - 4) r -= h * 4; if (r >= best[k]) return; for (const q of fine) if (x >= q[0] && z >= q[1] && x < q[2] && z < q[3]) return; if (!step(x, z)) return; best[k] = r; DI[k * 2] = Math.round(Math.max(-1.98, Math.min(1.98, qx - x)) * 64); DI[k * 2 + 1] = Math.round(Math.max(-1.98, Math.min(1.98, qz - z)) * 64); };
  for (let j = 0; j < nf; j++) { const p = j * 18, ax = FA[p] / 16 - px, az = FA[p + 1] / 16 - pz, dx = FA[p + 2] / 16 - px - ax, dz = FA[p + 3] / 16 - pz - az, L = dx * dx + dz * dz; if (L < .01) continue; const l = Math.sqrt(L), nx = -dz / l, nz = dx / l, x0 = Math.min(ax, ax + dx) - .95, x1 = Math.max(ax, ax + dx) + .95;
    for (let z = Math.max(0, Math.ceil(Math.min(az, az + dz) - .95)), e = Math.min(P - 1, Math.floor(Math.max(az, az + dz) + .95)); z <= e; z++) { let u = x0, v = x1; if (Math.abs(nx) > .02) { const m = ax - (z - az) * nz / nx, h = .95 / Math.abs(nx); u = Math.max(u, m - h); v = Math.min(v, m + h); }
      for (let x = Math.max(0, Math.ceil(u)), f = Math.min(P - 1, Math.floor(v)); x <= f; x++) { const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)), X = ax + t * dx, Z = az + t * dz; set(x, z, Math.hypot(x - X, z - Z), X, Z, FA[p + 4] + FA[p + 5]); } } }
  for (let j = 0; j < nf; j++) for (let s = 0; s < 4; s += 2) { const o = j * 18, p = o + s, X = FA[p] / 16 - px, Z = FA[p + 1] / 16 - pz; let b = .9, bx = -1, bz = 0; for (let c = 0; c < 4; c++) { const x = Math.floor(X) + (c & 1), z = Math.floor(Z) + (c >> 1); if (x < 0 || z < 0 || x >= P || z >= P) continue; const r = Math.hypot(X - x, Z - z); if (r < b && step(x, z)) { b = r; bx = x; bz = z; } } if (bx >= 0) set(bx, bz, b * .2, X, Z, FA[o + 4] + FA[o + 5]); }
}
function makeWorld(meta) {
  const W = WW, D = WW, { H, G, names } = meta, CX = W >> 4, CZ = CX, A = 256, NP = PW * PW, X = {};
  const { ID, KIND, LEAF, GLASS, TREE } = kinds(names), WAT = ID.water, MUD = ID.mud, GHOST = ID.ghost, PAV = ID.paver;
  // where no page is loaded the 16 m grid answers: ground, roofs and sea are roughly right everywhere
  const cg = meta.cg, ct = meta.ct, cs = meta.cs, ci = k => (k >> 18) << 10 | k >> 4 & 1023, NIL = null, pg = Array(NP).fill(NIL), pH = Array(NP).fill(NIL), pF = Array(NP).fill(NIL), pS = Array(NP).fill(NIL), pT = Array(NP).fill(NIL), pE = Array(NP).fill(NIL), pD = Array(NP).fill(NIL), pW = Array(NP).fill(NIL);
  const pi = k => k >> 23 << 5 | k >> 9 & 31, pc = k => k >> 5 & 0x3FE00 | k & 511;
  // a cell of the square is z * W + x; a place outside of it gets a number below zero that only the outer map can read. X.out is that map, on the page; the workers never leave the square
  const key = (x, z) => { x = Math.floor(x); z = Math.floor(z); return x >= 0 && z >= 0 && x < W && z < D ? z * W + x : X.out ? X.out.key(x, z) : 0; }, off = k => X.out && (k < 0 || !cs[ci(k)]) && X.out.owns(k);
  const HG = k => { const p = pH[k >> 23 << 5 | k >> 9 & 31]; return p ? p[k >> 5 & 0x3FE00 | k & 511] : off(k) ? X.out.hg(k) : cg ? cg[ci(k)] : 1; };
  const HF = k => { const p = pF[k >> 23 << 5 | k >> 9 & 31]; return p ? p[k >> 5 & 0x3FE00 | k & 511] : 0; };
  const S = k => { const p = pS[k >> 23 << 5 | k >> 9 & 31]; return p ? p[k >> 5 & 0x3FE00 | k & 511] : off(k) ? X.out.hg(k) > 5 ? ID.grass : MUD : cs && cs[ci(k)] ? cs[ci(k)] === 2 ? ID.asphalt : PAV : MUD; };
  const T = k => { const p = pT[k >> 23 << 5 | k >> 9 & 31]; return p ? p[k >> 5 & 0x3FE00 | k & 511] : off(k) ? X.out.hg(k) : ct ? Math.max(ct[ci(k)], cg[ci(k)]) : 1; }; // highest opaque block per column: used for sky light and sun shadows
  const EID = k => { const i = k >> 23 << 5 | k >> 9 & 31, p = pE[i], v = p ? p[k >> 5 & 0x3FE00 | k & 511] : 0; return v && v + pg[i].fb; };
  const DX = k => { const p = pD[k >> 23 << 5 | k >> 9 & 31]; return p ? p[(k >> 5 & 0x3FE00 | k & 511) * 2] : 0; }, DZ = k => { const p = pD[k >> 23 << 5 | k >> 9 & 31]; return p ? p[(k >> 5 & 0x3FE00 | k & 511) * 2 + 1] : 0; };
  const wallAt = k => { const p = pW[k >> 23 << 5 | k >> 9 & 31]; if (!p) return 0; const c = k >> 5 & 0x3FE00 | k & 511; return p[c >> 3] >> (7 - (c & 7)) & 1; };
  const fh = k => HG(k) + HF(k) / 254, FAC = new Float32Array(NWALL * 18), FDX = new Float32Array(NWALL), FDZ = new Float32Array(NWALL), LN = new Float32Array(NWALL);
  const wetAt = k => S(k) === MUD && HG(k) === 1, was = new Map(); // was: ground as it stood before anybody touched it, and what became of it
  const DECK = new Set(), EXC = new Map(), ROOF = {}, edits = new Map(), cache = new Map(); let cap = 600, lk = -1, lc = null;
  function addPage(p) {
    const i = p.i; pg[i] = p; pH[i] = p.HG; pF[i] = p.HF; pS[i] = p.S; pT[i] = p.T; pE[i] = p.E; pD[i] = p.DI; pW[i] = p.WB; FAC.set(p.FA, p.fb * 18); forget(i);
    for (let j = 0; j < p.nf; j++) { const q = j * 18, a = (p.FA[q + 2] - p.FA[q]) / 16, b = (p.FA[q + 3] - p.FA[q + 1]) / 16, l = Math.hypot(a, b) || 1, f = p.fb + j; FDX[f] = a / l; FDZ[f] = b / l; LN[f] = l; }
    if (was.size) for (const [k, v] of was) if (pi(k) === i) { const c = pc(k); v[0] = p.HG[c]; v[1] = p.HF[c]; v[2] = p.S[c]; p.HG[c] = v[3]; p.HF[c] = 0; p.S[c] = v[4]; }
    if (edits.size) for (const [q, e] of edits) { const cx = q % CX, cz = q / CX | 0; if ((cz >> 5) * PW + (cx >> 5) !== i) continue; const c = chunk(cx, cz), s = new Set(); for (const j of e.keys()) s.add(j & 255); for (const j of s) retop(c, cx * 16 + (j & 15), cz * 16 + (j >> 4)); }
  }
  function forget(i) { const x = (i & 31) * 32, z = (i >> 5) * 32; for (let b = 0; b < 32; b++) for (let a = 0; a < 32; a++) { const k = (z + b) * CX + x + a; if (cache.size) cache.delete(k); if (oc.size) oc.delete(k); } lk = -1; }
  function dropPage(i) { for (const q of [pg, pH, pF, pS, pT, pE, pD, pW]) q[i] = NIL; forget(i); }
  function chunk(cx, cz) {
    if (cx < 0 || cz < 0 || cx >= CX || cz >= CZ) return null;
    const k = cz * CX + cx; let c = cache.get(k); if (c) return c;
    c = new Uint8Array(A * H); const p = pg[(cz >> 5) * PW + (cx >> 5)];
    for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
      const w = (cz * 16 + z) * W + cx * 16 + x, h = Math.floor(HG(w)), i = z << 4 | x, wl = wallAt(w) ? ID.concrete : ID.dirt;
      for (let y = 0; y < h; y++) c[y * A + i] = y > h - 6 && wl !== ID.dirt ? wl : y > h - 3 ? ID.dirt : ID.stone;
      c[h * A + i] = S(w); if (wetAt(w)) for (let y = 2; y < 6; y++) c[y * A + i] = WAT; if (!p) for (let y = h + 1, t = Math.min(H - 1, T(w)); y <= t; y++) c[y * A + i] = ID.wall_gray;
    }
    if (p) { const q = (cz & 31) * 32 + (cx & 31), R = p.runs; for (let a = p.off[q] * 4, e = p.off[q + 1] * 4; a < e; a += 4) { const i = R[a], y0 = R[a + 1], n = R[a + 2], id = R[a + 3]; for (let y = y0; y < y0 + n; y++) c[y * A + i] = id; } }
    const ed = edits.get(k); if (ed) for (const [i, id] of ed) c[i] = id;
    if (cache.size > cap) { let n = cap >> 2; for (const q of cache.keys()) { cache.delete(q); if (!--n) break; } }
    lk = -1; cache.set(k, c); return c;
  }
  const oc = new Map(); // the untouched world, used to judge what a building stood on
  function orig(x, y, z) {
    const cx = x >> 4, cz = z >> 4, k = cz * CX + cx; let c = oc.get(k); if (!c) { c = new Uint8Array(A * H); const p = pg[(cz >> 5) * PW + (cx >> 5)]; if (p) { const j = (cz & 31) * 32 + (cx & 31), R = p.runs; for (let a = p.off[j] * 4, e = p.off[j + 1] * 4; a < e; a += 4) for (let q = R[a + 1]; q < R[a + 1] + R[a + 2]; q++) c[q * A + R[a]] = R[a + 3]; } if (oc.size > 60) oc.clear(); oc.set(k, c); } return c[y * A + ((z & 15) << 4 | x & 15)];
  }
  function get(x, y, z) {
    if (y >= H) return 0; if (y < 0) return ID.stone;
    if (x < 0 || z < 0 || x >= W || z >= D) { if (!X.out) return 0; const h = X.out.hg(X.out.key(x, z)); return y < h ? ID.dirt : h < 5 && y < 6 ? WAT : 0; }
    const k = (z >> 4) * CX + (x >> 4);
    if (k !== lk) { lc = chunk(x >> 4, z >> 4); lk = k; }
    return lc[y * A + ((z & 15) << 4 | x & 15)];
  }
  function put(x, y, z, id) {
    const k = (z >> 4) * CX + (x >> 4), i = y * A + ((z & 15) << 4 | x & 15);
    let e = edits.get(k); if (!e) edits.set(k, e = new Map());
    e.set(i, id); const c = chunk(x >> 4, z >> 4); c[i] = id; return c;
  }
  const retop = (c, x, z) => { let t = H - 1; const i = (z & 15) << 4 | x & 15, k = z * W + x, p = pT[pi(k)]; if (!p) return; while (t > 0 && KIND[c[t * A + i]] !== 1) t--; p[pc(k)] = t; };
  function set(x, y, z, id) {
    if (x < 0 || z < 0 || x >= W || z >= D || y < 1 || y >= H) return;
    retop(put(x, y, z, id), x, z);
  }
  // list = [x,y,z,id, ...]; ground = [x,z,height,id, ...]
  function apply(list, ground) {
    for (let i = 0; i < ground.length; i += 4) { const x = ground[i], z = ground[i + 1], w = z * W + x, g = ground[i + 2], s = ground[i + 3], h0 = HG(w), p = pi(w), q = (z & 15) << 4 | x & 15; const o = was.get(w); if (o) { o[3] = g; o[4] = s; } else was.set(w, [h0, HF(w), S(w), g, s]); if (!pg[p]) continue; const c = chunk(x >> 4, z >> 4), e = edits.get((z >> 4) * CX + (x >> 4)), n = pc(w); pH[p][n] = g; pF[p][n] = 0; pS[p][n] = s; for (let y = h0 + 1; y <= g; y++) e?.delete(y * A + q); for (let y = g + 1; y <= h0; y++) { c[y * A + q] = 0; e?.delete(y * A + q); } c[g * A + q] = s; for (let y = 0; y < g; y++) c[y * A + q] = y > g - 3 ? ID.dirt : ID.stone; retop(c, x, z); }
    const seen = new Set(); for (let i = 0; i < list.length; i += 4) { put(list[i], list[i + 1], list[i + 2], list[i + 3]); seen.add(list[i + 2] * W + list[i]); }
    for (const k of seen) { const x = k % W, z = k / W | 0; retop(chunk(x >> 4, z >> 4), x, z); }
    lk = -1;
  }
  function restore() { for (const [k, v] of was) { const p = pi(k), c = pc(k); if (!pg[p]) continue; pH[p][c] = v[0]; pF[p][c] = v[1]; pS[p][c] = v[2]; } const cols = new Set(was.keys()); for (const [q, e] of edits) { const x = q % CX * 16, z = (q / CX | 0) * 16; for (const j of e.keys()) cols.add((z + (j >> 4 & 15)) * W + x + (j & 15)); } was.clear(); edits.clear(); cache.clear(); lk = -1; for (const k of cols) { const x = k % W, z = k / W | 0; if (pg[pi(k)]) retop(chunk(x >> 4, z >> 4), x, z); } }
  return { W, D, H, G, key, ID, KIND, LEAF, GLASS, TREE, HG, HF, fh, wallAt, DECK, S, hg0: k => was.has(k) ? was.get(k)[0] : HG(k), T, X, GHOST, DX, DZ, EID, ROOF, FAC, FDX, FDZ, LN, EXC, orig, chunk, get, set, apply, restore, edits, cache, setCap: n => cap = n, CX, CZ, pages: pg, addPage, dropPage, has: (x, z) => x >= 0 && z >= 0 && x < W && z < D && !!pg[(z >> 9) * PW + (x >> 9)], live: (x, z) => x < 0 || z < 0 || x >= W || z >= D || !!pg[(z >> 9) * PW + (x >> 9)] || !meta.pages || !((z >> 9) * PW + (x >> 9) in meta.pages) }; // live: heights here are exact
}

function makeMesher(w, meta, LAY, SUN) {
  const { W, D, H, ID, KIND, T, GLASS, get } = w, GH = w.GHOST, N = 16, P = N + 2;
  const grid = new Uint8Array(P * P * (H + 2)), sunC = new Uint8Array(grid.length), skyC = new Uint8Array(grid.length), lampC = new Uint8Array(grid.length);
  const lampB = new Map();
  for (const l of meta.lamps) for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) {
    const k = ((l[0] >> 5) + a) + ',' + ((l[2] >> 5) + b); (lampB.get(k) || lampB.set(k, []).get(k)).push(l);
  }
  const dx = SUN[0], dy = SUN[1], dz = SUN[2];
  let buf = new Uint8Array(1 << 20), cut = new Uint8Array(1 << 16), wat = new Uint8Array(1 << 16), nb = 0, nc = 0, nw = 0;
  const KC = KIND.slice(), IN = ID.indoor; KC[IN] = 1; let K = KC, openN = false;
  const AOF = [.52, .70, .86, 1];
  // face tables: axis d, sign, u axis, v axis (0=x 1=y 2=z); order keeps triangles counter-clockwise
  const F = [[0, 1, 2, 1], [0, -1, 2, 1], [1, 1, 0, 2], [1, -1, 0, 2], [2, 1, 0, 1], [2, -1, 0, 1]];
  const mask = new Float64Array(P * (H + 2)), vs = new Uint8Array(P * (H + 2) * 12);
  return function mesh(s, X0, Z0, open) {
    K = open ? KIND : KC; openN = !!open;
    const HN = H / s | 0, gi = (x, y, z) => ((y + 1) * P + z + 1) * P + x + 1;
    grid.fill(0); sunC.fill(255); skyC.fill(255); lampC.fill(255); nb = nc = nw = 0;
    let ymax = 0;
    if (s === 1) {
      for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) {
        const wx = X0 + x, wz = Z0 + z; if (wx < 0 || wz < 0 || wx >= W || wz >= D) continue;
        const c = w.chunk(wx >> 4, wz >> 4), i = (wz & 15) << 4 | wx & 15;
        for (let y = 0, e = Math.max(T(wz * W + wx), w.HG(wz * W + wx) + 4, 6) + 6; y < H && y < e; y++) { const v = c[y * 256 + i]; if (v && v !== GH) { grid[gi(x, y, z)] = v; if (y > ymax) ymax = y; } }
      }
    } else {
      const half = s * s * s / 2, third = s * s * s / 3;
      for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) { const bx = X0 + x * s, bz = Z0 + z * s; if (bx < 0 || bz < 0 || bx >= W || bz >= D) continue; let hi = 5, lo = 255; for (let q = 0; q < s; q++) for (let p = 0; p < s; p++) { const k = (bz + q) * W + bx + p; if (T(k) > hi) hi = T(k); if (w.HG(k) < lo) lo = w.HG(k); } hi = Math.min(HN - 1, (hi + 1) / s | 0); lo = Math.max(0, (lo / s | 0) - 1); for (let y = 0; y < lo; y++) grid[gi(x, y, z)] = ID.stone;
       for (let y = lo; y <= hi; y++) {
        let n = 0, lf = 0, wt = 0, id = 0, alt = 0, low = 0;
        for (let yy = s - 1; yy >= 0; yy--) for (let zz = 0; zz < s; zz++) for (let xx = 0; xx < s; xx++) {
          const v = get(bx + xx, y * s + yy, bz + zz), k = v === GH ? (y * s + yy > 1 && y * s + yy < 6 && w.HG((bz + zz) * W + bx + xx) === 1 ? 2 : 0) : KC[v]; // the hull of a moored ship still floats in water
          if (k === 2) wt++; else if (k === 1) { n++; if (w.LEAF[v]) lf++; if (v === ID.concrete || v === ID.steel_dark || v === IN || v >= ID.floor_terrazzo && v <= ID.stair) alt = v; else if (v === ID.dirt || v === ID.stone) low = v; else if (!id) id = v; }
        }
        const v = s > 2 && y === 0 && wt >= half / 2 ? ID.water : n >= half || (lf && n >= third) ? (id || alt || low) : wt + n >= half && wt ? ID.water : 0;
        if (v) { grid[gi(x, y, z)] = v; if (y > ymax) ymax = y; }
      } }
    }
    const lamps = lampB.get((X0 + 8 * s >> 5) + ',' + (Z0 + 8 * s >> 5)) || [];
    const opq = i => K[grid[i]] === 1;
    let gv = 0;
    function sun(x, y, z, i) {
      let v = sunC[i]; if (v !== 255) return v;
      let px = X0 + (x + .5) * s, py = (y + .5) * s, pz = Z0 + (z + .5) * s; v = 15; let room = s === 1 && grid[i] === IN; // daylight enters rooms only through glass
      for (let k = 0; k < 70; k++) {
        px += dx; py += dy; pz += dz; if (py >= H) break;
        const ix = px | 0, iz = pz | 0; if (ix < 0 || iz < 0 || ix >= W || iz >= D) break;
        if (room) { gv = get(ix, py | 0, iz); if (GLASS[gv]) room = false; else if (gv === 0) { v = 0; break; } }
        if (T(iz * W + ix) >= py && (s > 1 ? k > 0 : KIND[(gv = get(ix, py | 0, iz))] === 1 && !GLASS[gv])) { v = 0; break; }
      }
      return sunC[i] = v;
    }
    function sky(x, y, z, i) {
      let v = skyC[i]; if (v !== 255) return v;
      const wx = X0 + ((x + .5) * s | 0), wz = Z0 + ((z + .5) * s | 0), wy = (y + .5) * s; let n = 0;
      const t = (a, b) => { const q = wx + a, r = wz + b; return q < 0 || r < 0 || q >= W || r >= D || T(r * W + q) < wy ? 1 : 0; };
      n = 3 * t(0, 0) + t(3, 0) + t(-3, 0) + t(0, 3) + t(0, -3) + t(7, 0) + t(-7, 0) + t(0, 7) + t(0, -7);
      return skyC[i] = 13 + Math.round(18 * n / 11);
    }
    function lamp(x, y, z, i) {
      let v = lampC[i]; if (v !== 255) return v; v = 0;
      const wx = X0 + (x + .5) * s, wy = (y + .5) * s, wz = Z0 + (z + .5) * s;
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
          if (kd === 2) { if (f !== 2 || nk === 2 || nk === 1) continue; }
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
    return { data: res, no: nb >> 5, nc: nc >> 5, nw: nw >> 5, top: (ymax + 1) * s };
  };
}
