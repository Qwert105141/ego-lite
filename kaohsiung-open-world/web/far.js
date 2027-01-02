// What lies outside the area with buildings of its own: hills, city and coast at 32 m a cell, and simple shapes for cranes and ships that are too far for the full models.
const FAR = (() => {
  const I16 = new Float32Array(16); I16[0] = I16[5] = I16[10] = I16[15] = 1;
  let f, gr, bh, bf, lo, hi, nx, nz, Q, B, w, ch = [], head = null;
  const G = (i, j) => i < 0 || j < 0 || i >= nz || j >= nx ? 0 : gr[i * nx + j], yv = v => v > 200 ? 200 + (v - 200) * 4 : v;
  const rgb = k => { const v = lo[k] | hi[k] << 8; return [(v >> 11) * 8.2, (v >> 5 & 63) * 4.05, (v & 31) * 8.2]; };
  function init(world) {
    const meta = APP.meta, d = meta.far; f = meta.fr; B = meta.box; w = world; ({ nx, nz, q: Q } = f); const n = nx * nz; [gr, bh, bf, lo, hi] = [0, 1, 2, 3, 4].map(i => d.subarray(i * n, (i + 1) * n)); head = { map: meta.map, marks: meta.marks };
    const m = new Map(); if (!OUT.on) for (let i = 0; i < nz; i++) for (let j = 0; j < nx; j++) { if (!G(i, j)) continue; const x = f.x0 + j * Q, z = f.z0 + i * Q; if (x >= B[0] && x < B[2] && z >= B[1] && z < B[3]) continue; const k = (i >> 5) * 64 + (j >> 5); (m.get(k) || m.set(k, []).get(k)).push(i, j); }
    ch = [...m].map(([k, L]) => ({ k, L, x: f.x0 + ((k % 64) + .5) * 32 * Q, z: f.z0 + ((k / 64 | 0) + .5) * 32 * Q })); if (!OUT.on) plain();
  }
  const rnd = (i, j, k) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };
  function corner(i, j) { const x = f.x0 + j * Q, z = f.z0 + i * Q; if (x >= B[0] && x <= B[2] && z >= B[1] && z <= B[3]) { const g = w.HG(Math.min(B[3] - 1, z) * w.W + Math.min(B[2] - 1, x)); if (g > 5) return g + .7; } let s = 0, n = 0; for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) { const v = G(i + a, j + b); if (v) { s += yv(v); n++; } } return n ? s / n - .04 : 8; }
  function mesh(c) {
    const b = new MB(4096); for (let q = 0; q < c.L.length; q += 2) {
      const i = c.L[q], j = c.L[q + 1], k = i * nx + j, x0 = f.x0 + j * Q, z0 = f.z0 + i * Q, x1 = x0 + Q, z1 = z0 + Q, A = [x0, corner(i, j), z0], B_ = [x1, corner(i, j + 1), z0], C = [x1, corner(i + 1, j + 1), z1], F = [x0, corner(i + 1, j), z1], col = rgb(k); b.col(col); b.quad(A, F, C, B_);
      for (const [di, dj, p, r] of [[-1, 0, B_, A], [0, 1, C, B_], [1, 0, F, C], [0, -1, A, F]]) if (!G(i + di, j + dj)) { b.col(col.map(v => v * .8)); b.quad([r[0], 3, r[2]], [p[0], 3, p[2]], p, r); }
      const s = bf[k] / 255, H = bh[k]; if (s < .05 || H < 2.5) continue; const y = Math.min(A[1], B_[1], C[1], F[1]) - .5, base = yv(G(i, j)), cl = t => col.map((v, u) => Math.max(0, Math.min(255, (v * .6 + [150, 147, 140][u] * .4) * t))), m = Math.sqrt(s) * 16 * 1.02, two = x0 < B[2] + 500;
      if (two) for (let t = 0; t < 4; t++) { const hh = H * (.62 + rnd(i, j, t) * .8); b.col(cl(.86 + rnd(j, i, t) * .3), 6); b.box(x0 + (t & 1 ? .74 : .26) * Q, y, z0 + (t & 2 ? .74 : .26) * Q, m * (.82 + rnd(i, t, j) * .3), hh + base - y, m * (.82 + rnd(t, i, j) * .3), 0, 31); }
      else { const e = Math.sqrt(s) * Q; b.col(cl(.95 + rnd(i, j, 1) * .15), 6); b.box((x0 + x1) / 2, y, (z0 + z1) / 2, e, H * (.75 + rnd(i, j, 2) * .5) + base - y, e, 0, 31); }
    } return b.done();
  }
  // The plain goes on to the north and the east until the haze takes it: the outermost streets repeated as in a mirror, coarse, and never reached by anyone.
  const fold = (v, n) => { const t = ((v % (2 * n)) + 2 * n) % (2 * n); return t < n ? t : 2 * n - 1 - t; }, K_ = (x, z) => { let j = Math.floor((x - f.x0) / Q), i = Math.floor((z - f.z0) / Q); if (j >= nx) j = nx - 1 - fold(j - nx, 90); if (i < 0) i = fold(-1 - i, 60); return j < 0 || i >= nz ? -1 : i * nx + j; }, yy = (x, z) => { const k = K_(x, z); return k < 0 || !gr[k] ? 3 : yv(gr[k]) + .2; };
  function plain() { const X = f.x0 + nx * Q, Z = f.z0, Z1 = f.z0 + nz * Q, o = new Map(), add = (x, z, s, far) => { const k = K_(x + s / 2, z + s / 2); if (k < 0 || !gr[k]) return; const key = far ? 9000 + Math.floor(x / 8192) + Math.floor(z / 8192 + 2) * 8 : Math.floor(x / 2048) + Math.floor(z / 2048 + 2) * 16 + 5000; (o.get(key) || o.set(key, []).get(key)).push(x, z, s, k); };
    for (let z = Z - 2560; z < Z1; z += 128) for (let x = z < Z ? f.x0 : X; x < X + 2560; x += 128) add(x, z, 128); for (let z = Z - 12800; z < Z1; z += 512) for (let x = z < Z - 2560 ? f.x0 : X + 2560; x < X + 12800; x += 512) add(x, z, 512, 1);
    for (const [k, L] of o) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let q = 0; q < L.length; q += 4) { x0 = Math.min(x0, L[q]); x1 = Math.max(x1, L[q] + L[q + 2]); z0 = Math.min(z0, L[q + 1]); z1 = Math.max(z1, L[q + 1] + L[q + 2]); } ch.push({ k, P: L, x: (x0 + x1) / 2, z: (z0 + z1) / 2, r: Math.hypot(x1 - x0, z1 - z0) / 2 + 60 }); } }
  function coarse(c) { const b = new MB(4096), L = c.P; for (let q = 0; q < L.length; q += 4) { const x = L[q], z = L[q + 1], s = L[q + 2], k = L[q + 3], col = rgb(k), A = [x, yy(x, z), z], B_ = [x + s, yy(x + s, z), z], C = [x + s, yy(x + s, z + s), z + s], F = [x, yy(x, z + s), z + s]; b.col(col); b.quad(A, F, C, B_); if (s > 200) continue;
      for (let t = 0; t < 4; t++) { const px = x + (t & 1 ? .74 : .26) * s, pz = z + (t & 2 ? .74 : .26) * s, v = K_(px, pz), d = v < 0 ? 0 : bf[v] / 255, H = v < 0 ? 0 : bh[v]; if (d < .08 || H < 2.5) continue; const e = Math.sqrt(d) * 52, g = yy(px, pz); b.col(rgb(v).map((c, u) => Math.min(255, (c * .6 + [150, 147, 140][u] * .4) * (.86 + rnd(px, pz, t) * .3))), 6); b.box(px, g - 1, pz, e * (.7 + rnd(pz, px, t) * .3), H * (.6 + rnd(px, t, pz) * .7) + 1, e * (.7 + rnd(t, px, pz) * .3), 0, 31); } }
    return b.done(); }
  function scene(view, ent) { OUT.scene(view, ent); let budget = 1; for (const c of ch) { let m = c.m?.[E.style]; if (!m) { if (!budget) continue; budget--; (c.m ||= [])[E.style] = m = E.model('z-far' + c.k, () => c.P ? coarse(c) : mesh(c)); } ent(m, I16, c.x, 30, c.z, c.r || 790, null, { noShadow: 1, sun: 1, sky: 1, lit: 0 }); } }
  return { init, scene, I: I16, get head() { return head; }, get chunks() { return ch.length; } };
})();
