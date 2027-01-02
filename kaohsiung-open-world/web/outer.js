// Everything around the detailed square of the port: 80 x 80 km of sea and coast. Heights and depths come from public terrain tiles, the coast line from ESA WorldCover,
// the colours from Sentinel-2. Ships and aircraft move out there; the land is real in shape, its houses only stand where the survey says there is a town.
const OUT = (() => {
  const SE = 5.84, o = { on: 0 }; let m = null, B, SQ, nx, nz, H, M, den, deep, mb, W8, ex = null, box = [0, 0, 0, 0], wid = 4, NK = 20480; // keys: squares of 4 m, counted from the corner of the whole sea map
  const cl = (v, a, b) => v < a ? a : v > b ? b : v;
  o.init = (meta, raw, world) => {
    m = meta; [B, SQ, nx, nz] = [m.box, m.sq, m.nx, m.nz]; let p = 0; const c = {}; for (const [k, n] of m.cut) { c[k] = raw.subarray(p, p + n); p += (n + 3) & ~3; }
    const z = new Uint16Array(c.h.buffer.slice(c.h.byteOffset, c.h.byteOffset + c.h.length)); H = new Int16Array(nx * nz); for (let i = 0, k = 0; i < nz; i++) { let r = 0; for (let j = 0; j < nx; j++, k++) { const v = z[k] >> 1 ^ -(z[k] & 1); r += v; H[k] = (i ? H[k - nx] : 0) + r; } }
    M = c.m; W8 = (B[2] - B[0]) / 16 >> 3; den = c.den; deep = c.deep; box = APP.meta.box; o.cs = APP.meta.cs; open(); o.on = 1; world.X.out = o;
  };
  o.key = (x, z) => -1 - (cl(Math.floor((z - SQ[1]) / wid), 0, NK - 1) * NK + cl(Math.floor((x - SQ[0]) / wid), 0, NK - 1));
  const at = k => { if (k >= 0) return [k & 16383, k >> 14]; k = -1 - k; return [(k % NK + .5) * wid + SQ[0], (Math.floor(k / NK) + .5) * wid + SQ[1]]; };
  // inside the box of the surveyed port its own maps hold
  o.owns = k => { if (!o.on) return false; if (k < 0) return true; const x = k & 16383, z = k >> 14; return x < box[0] || z < box[1] || x >= box[2] || z >= box[3]; };
  o.land = (x, z) => { if (x < B[0] || z < B[1] || x >= B[2] || z >= B[3]) return 0; const i = (z - B[1]) / 16 | 0, j = (x - B[0]) / 16 | 0; return M[i * W8 + (j >> 3)] >> (7 - (j & 7)) & 1; };
  const node = (i, j) => H[cl(i, 0, nz - 1) * nx + cl(j, 0, nx - 1)];
  // height above the sea, metres; negative: depth
  o.raw = (x, z) => { const u = (x - B[0]) / 64 - .5, v = (z - B[1]) / 64 - .5, j = Math.floor(u), i = Math.floor(v), a = u - j, b = v - i, f = q => q > 0 ? q / 4 : q < 0 ? q : 0; return (f(node(i, j)) * (1 - a) + f(node(i, j + 1)) * a) * (1 - b) + (f(node(i + 1, j)) * (1 - a) + f(node(i + 1, j + 1)) * a) * b; };
  o.y = (x, z) => SE + Math.max(1.4, o.raw(x, z));
  o.hg = k => { const [x, z] = at(k); return o.land(x, z) ? o.y(x, z) - 1 : 1; };
  // depth of the water in metres, for the chart, for submarines and for the colour of the sea
  o.depth = (x, z) => { const u = cl((x - SQ[0]) / SQ[2] * 128 - .5, 0, 126.99), v = cl((z - SQ[1]) / SQ[2] * 128 - .5, 0, 126.99), j = u | 0, i = v | 0, a = u - j, b = v - i, f = (i, j) => { const q = deep[i * 128 + j] / 255; return q * q * 2550; }; return Math.max(6, (f(i, j) * (1 - a) + f(i, j + 1) * a) * (1 - b) + (f(i + 1, j) * (1 - a) + f(i + 1, j + 1) * a) * b); };
  // how open a place lies to the swell, 0 in a basin and 1 off the coast: squares of 128 m, the share of land within some 600 m around
  const EN = 640; function open() {
    const a = new Float32Array(EN * EN), isL = (x, z) => x >= box[0] && z >= box[1] && x < box[2] && z < box[3] ? o.cs[(z >> 4) * 1024 + (x >> 4)] ? 1 : 0 : o.land(x, z); for (let i = 0; i < EN; i++) for (let j = 0; j < EN; j++) { let n = 0; for (const [u, v] of [[32, 32], [96, 32], [32, 96], [96, 96]]) n += isL(SQ[0] + j * 128 + u, SQ[1] + i * 128 + v); a[i * EN + j] = n / 4; }
    const blur = (s, st, n) => { const t = new Float32Array(EN * EN), r = 4; for (let i = 0; i < EN; i++) for (let j = 0; j < EN; j++) { let q = 0; for (let k = -r; k <= r; k++) { const p = n ? cl(i + k, 0, EN - 1) * EN + j : i * EN + cl(j + k, 0, EN - 1); q += s[p]; } t[i * EN + j] = q / (2 * r + 1); } return t; }; const b = blur(blur(a, 1, 0), 1, 1);
    ex = new Uint8Array(EN * EN); for (let i = 0; i < EN * EN; i++) ex[i] = Math.round(255 * Math.max(.05, Math.min(1, 1.12 - b[i] * 3.1)));
  }
  o.expo = (x, z) => { if (!ex) return .05; const u = cl((x - SQ[0]) / 128 - .5, 0, EN - 1.01), v = cl((z - SQ[1]) / 128 - .5, 0, EN - 1.01), j = u | 0, i = v | 0, a = u - j, b = v - i; return ((ex[i * EN + j] * (1 - a) + ex[i * EN + j + 1] * a) * (1 - b) + (ex[(i + 1) * EN + j] * (1 - a) + ex[(i + 1) * EN + j + 1] * a) * b) / 255; };
  Object.defineProperties(o, { ex: { get: () => ex }, EN: { value: EN }, deep: { get: () => deep }, mask: { get: () => M }, B: { get: () => B }, SQ: { get: () => SQ }, inner: { get: () => box }, den: { get: () => den }, nx: { get: () => nx }, nz: { get: () => nz }, node: { value: node } });

  // ---------- the waves: one table for the picture and for everything that floats ----------
  // length, height, direction they run to, sharpness comes from exp(sin) - a narrow crest and a wide trough
  const WV = [[94, .44, 2.30], [57, .32, 2.75], [36, .21, 1.95], [21.5, .13, 2.52], [13.2, .075, 3.05], [8.1, .045, 1.70]].map(([l, a, d]) => { const k = 2 * Math.PI / l; return { l, k, a, x: Math.cos(d) * k, z: Math.sin(d) * k, w: Math.sqrt(9.81 * k) }; });
  o.WV = WV; o.state = .6; // how rough it is: .6 on a fine day, 1.6 in a storm
  o.h = (x, z, t, lim = 0) => { let h = 0; for (const v of WV) if (v.l > lim) h += v.a * (Math.exp(Math.sin(v.x * x + v.z * z - v.w * t) - 1) - .466) * 1.7; return h * o.state * o.expo(x, z); };
  // how a hull of the given length and beam lies in the water: [rise, nose up, lean]; a long ship does not feel the short waves
  o.ride = (x, z, yaw, L, W, t) => { const s = Math.sin(yaw), c = -Math.cos(yaw), e = o.expo(x, z); if (e < .06 && L > 30) return [0, 0, 0]; const l = L * .42, b = W * .5, f = o.h(x + s * l, z + c * l, t, L * .8), a = o.h(x - s * l, z - c * l, t, L * .8), r = o.h(x - c * b, z + s * b, t, L * .5), q = o.h(x + c * b, z - s * b, t, L * .5), k = 1 / (1 + L * .012); return [(f + a + r + q) * .25 * k, (f - a) / (2 * l) * k, (q - r) / (2 * b) * k * .6]; };

  // ---------- land: tiles of 2 km, finer when near; towns and woods on top ----------
  const TL = 2048; o.tiles = []; const list = () => { if (o.tiles.length) return o.tiles; for (let b = 0; b < nz / 32; b++) for (let a = 0; a < nx / 32; a++) { let top = 0; for (let i = 0; i <= 32; i += 1) for (let j = 0; j <= 32; j += 1) { const h = node(b * 32 + i, a * 32 + j); if (h > top) top = h; } const X = B[0] + a * TL, Z = B[1] + b * TL; if (!top || X >= box[0] && Z >= box[1] && X + TL <= box[2] && Z + TL <= box[3]) continue; o.tiles.push({ a, b, X, Z, top: SE + top / 4 + 30, g: {}, m: [] }); } return o.tiles; };
  o.list = list;
  // the grid of one tile, with a skirt along its edge so that no gap shows between two finenesses
  o.grid = (t, N) => { const st = 32 / N, n = N + 3, V = new Float32Array(n * n * 6), yv = (i, j) => { const q = node(i, j); return q > 0 ? SE + q / 4 : SE - 3; }; for (let b = 0, k = 0; b < n; b++) for (let a = 0; a < n; a++, k += 6) { const e = a === 0 || b === 0 || a === n - 1 || b === n - 1, i = t.b * 32 + cl(b - 1, 0, N) * st, j = t.a * 32 + cl(a - 1, 0, N) * st, px = yv(i, j - st) - yv(i, j + st), pz = yv(i - st, j) - yv(i + st, j), l = Math.hypot(px, 128 * st, pz); V[k] = (cl(a - 1, 0, N) * st + .5) * 64; V[k + 1] = yv(i, j) - (e ? 14 * st : 0); V[k + 2] = (cl(b - 1, 0, N) * st + .5) * 64; V[k + 3] = px / l; V[k + 4] = 128 * st / l; V[k + 5] = pz / l; } return V; };
  const rnd = (i, j, k) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };
  const free = (x, z) => o.land(x, z) && !(x > box[0] - 40 && z > box[1] - 40 && x < box[2] + 40 && z < box[3] + 40);
  const TONE = [[196, 190, 178], [176, 172, 166], [205, 198, 186], [158, 150, 142], [188, 170, 150], [150, 158, 164]];
  // houses of a square kilometre: as many as the survey finds built over, higher where the town is dense
  o.town = (X, Z) => { const b = new MB(4096); let n = 0; for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { const gi = (Z - B[1]) / 64 + i, gj = (X - B[0]) / 64 + j; if (gi < 0 || gj < 0 || gi >= nz || gj >= nx) continue; const d = (den[gi * nx + gj] >> 4) / 15; if (d < .14) continue; let near = 0; for (let v = -3; v < 4; v += 3) for (let u = -3; u < 4; u += 3) near += den[cl(gi + v, 0, nz - 1) * nx + cl(gj + u, 0, nx - 1)] >> 4; near /= 135; const cnt = Math.round(d * 7); for (let q = 0; q < cnt; q++) { const x = X + j * 64 + (q % 3 + .5 + (rnd(gi, gj, q) - .5) * .3) * 21.3, z = Z + i * 64 + ((q / 3 | 0) + .5 + (rnd(gj, gi, q) - .5) * .3) * 21.3; if (!free(x, z)) continue; const r = rnd(gi + q, gj, 3.7), big = near > .62 && r > .93, h = big ? 34 + rnd(gj, q, gi) * 46 : 6 + near * 9 + r * 7, w = big ? 15 : 9 + rnd(q, gi, gj) * 7.5, l = big ? 17 : 9 + rnd(gj, gi, q + 9) * 8, c = TONE[(rnd(gi, q, gj) * 6) | 0], k = .8 + r * .3, y = o.y(x, z); b.col(c.map(v => Math.min(255, v * k)), 6); b.box(x, y - 2, z, w, h + 2, l, 0, 31); n++; } } return n ? b.done() : null; };
  // crowns for the woods, in the form the tree cards want
  o.wood = (X, Z) => { const V = []; for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { const gi = (Z - B[1]) / 64 + i, gj = (X - B[0]) / 64 + j; if (gi < 0 || gj < 0 || gi >= nz || gj >= nx) continue; const d = (den[gi * nx + gj] & 15) / 15, cnt = Math.round(d * d * 30); for (let q = 0; q < cnt; q++) { const x = X + (j + rnd(gi, gj, q)) * 64, z = Z + (i + rnd(gj, gi, q + 5)) * 64; if (!free(x, z)) continue; const r = 4.6 + rnd(q, gj, gi) * 4, h = 7.5 + rnd(gi, q, gj) * 6, c = Math.min(h * .75, r * 1.7); V.push(x, o.y(x, z) - .3, z, r, Math.max(1, h - c), c, (rnd(gi, gj, q + 20) * 3) | 0, rnd(q, gi, gj + 7)); } } return new Float32Array(V); };
  // people in the scene: what the engine asks for near houses
  const kilo = new Map(), I16 = new Float32Array(16); I16[0] = I16[5] = I16[10] = I16[15] = 1; o.near = 0;
  o.scene = (view, ent) => { if (!o.on) return; const R = E.touch ? 2600 : 5200, a0 = Math.floor((view.x - R) / 1024), a1 = Math.floor((view.x + R) / 1024), b0 = Math.floor((view.z - R) / 1024), b1 = Math.floor((view.z + R) / 1024); let bud = 1; for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) { const X = a * 1024, Z = b * 1024, k = a + ',' + b; if (X >= box[0] && Z >= box[1] && X + 1024 <= box[2] && Z + 1024 <= box[3]) continue; let q = kilo.get(k); if (q === 0) continue; const d = Math.hypot(X + 512 - view.x, Z + 512 - view.z); if (d > R) continue; if (!q) { let t = 0; for (let i = 0; i < 16 && !t; i += 3) for (let j = 0; j < 16; j += 3) { const gi = (Z - B[1]) / 64 + i, gj = (X - B[0]) / 64 + j; if (gi >= 0 && gj >= 0 && gi < nz && gj < nx && den[gi * nx + gj] >> 4) { t = 1; break; } } if (!t) { kilo.set(k, 0); continue; } kilo.set(k, q = { X, Z }); } if (!bud && !E.has?.('z-o' + k)) continue; const had = E.has?.('z-o' + k), M_ = E.model('z-o' + k, () => o.town(X, Z) || new MB(8).done()); if (!had) bud--; ent(M_, I16, X + 512, 30, Z + 512, 760, null, { noShadow: 1, sun: 1, sky: 1, lit: 0 }); } };
  return o;
})();
