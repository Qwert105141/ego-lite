// Plain meshes written straight into arrays (containers, viaducts, the port beyond the loaded zone), in the layout every model uses:
// 20 bytes a corner: position 3 x f32, normal 3 x i8 + part, colour 3 x u8 + material.
class MB {
  constructor(n = 512) { this.cap = n; this.nv = 0; this.ni = 0; this.b = new ArrayBuffer(n * 20); this.f = new Float32Array(this.b); this.s = new Int8Array(this.b); this.u = new Uint8Array(this.b); this.x = new Uint32Array(n * 2); this.c = [200, 200, 200]; this.m = 0; }
  room(v, i) { if (this.nv + v > this.cap) { this.cap = Math.max(this.cap * 2, this.nv + v); const b = new ArrayBuffer(this.cap * 20); new Uint8Array(b).set(this.u); this.b = b; this.f = new Float32Array(b); this.s = new Int8Array(b); this.u = new Uint8Array(b); } if (this.ni + i > this.x.length) { const x = new Uint32Array(Math.max(this.x.length * 2, this.ni + i)); x.set(this.x); this.x = x; } }
  col(c, m = 0) { this.c = typeof c === 'string' ? MB.hex(c) : c; this.m = m; return this; }
  static hex(h) { return [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16)); }
  v(x, y, z, nx, ny, nz) { const k = this.nv++, f = k * 5, q = k * 20; this.f[f] = x; this.f[f + 1] = y; this.f[f + 2] = z; const s = this.s, u = this.u, c = this.c; s[q + 12] = nx * 127; s[q + 13] = ny * 127; s[q + 14] = nz * 127; s[q + 15] = 0; u[q + 16] = c[0]; u[q + 17] = c[1]; u[q + 18] = c[2]; u[q + 19] = this.m; return k; }
  // four corners, counter-clockwise seen from outside
  quad(a, b, c, d) { this.room(4, 6); const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const k = this.nv; for (const p of [a, b, c, d]) this.v(p[0], p[1], p[2], nx, ny, nz); const x = this.x; let i = this.ni; x[i++] = k; x[i++] = k + 1; x[i++] = k + 2; x[i++] = k; x[i++] = k + 2; x[i++] = k + 3; this.ni = i; }
  tri(a, b, c) { this.quad(a, b, c, c); this.ni -= 3; }
  // a box on its base centre, turned so that its length runs along the heading a (north = 0, clockwise); sides: which faces, bits 1 front 2 back 4 right 8 left 16 top 32 bottom
  box(x, y, z, w, h, l, a = 0, sides = 31) {
    const S = Math.sin(a), C = Math.cos(a), p = (u, v, t) => [x + C * u + S * v, y + t, z + S * u - C * v], hw = w / 2, hl = l / 2, A = p(-hw, hl, 0), B = p(hw, hl, 0), D = p(hw, -hl, 0), F = p(-hw, -hl, 0), up = q => [q[0], y + h, q[2]], a_ = up(A), b_ = up(B), d_ = up(D), f_ = up(F);
    if (sides & 1) this.quad(B, A, a_, b_); if (sides & 2) this.quad(F, D, d_, f_); if (sides & 4) this.quad(D, B, b_, d_); if (sides & 8) this.quad(A, F, f_, a_); if (sides & 16) this.quad(f_, d_, b_, a_); if (sides & 32) this.quad(A, B, D, F); return this;
  }
  done(more) { return { data: this.u.slice(0, this.nv * 20), idx: this.x.slice(0, this.ni), n: this.ni, ...more }; }
}

// The rest of the port, at 32 m a cell, drawn behind the loaded zone so that the harbour is always in sight.
const FAR = (() => {
  const I16 = new Float32Array(16); SIM_I(I16); function SIM_I(m) { m[0] = m[5] = m[10] = m[15] = 1; }
  let h, gr, bh, bf, lo, hi, nx, nz, Q, Z, ch = [], tall = null, W, D, w;
  const R0 = 520, G = (i, j) => i < 0 || j < 0 || i >= nz || j >= nx ? 0 : gr[i * nx + j], yv = v => v > 200 ? 200 + (v - 200) * 4 : v;
  const rgb = k => { const v = lo[k] | hi[k] << 8; return [(v >> 11) * 8.2, (v >> 5 & 63) * 4.05, (v & 31) * 8.2]; };
  function init(far, world) {
    let raw; [h, raw] = far; ({ nx, nz, q: Q } = h); w = world; ({ W, D } = world); Z = ZONE.Z; const n = nx * nz; gr = raw.subarray(0, n); bh = raw.subarray(n, 2 * n); bf = raw.subarray(2 * n, 3 * n); lo = raw.subarray(3 * n, 4 * n); hi = raw.subarray(4 * n, 5 * n);
    const reach = Math.min(E.Q.far, 3000) + 250, m = new Map();
    for (let i = 0; i < nz; i++) for (let j = 0; j < nx; j++) { if (!G(i, j)) continue; const x0 = h.x0 + j * Q - Z.x, z0 = h.z0 + i * Q - Z.z, dx = Math.max(-x0 - Q, x0 - W, 0), dz = Math.max(-z0 - Q, z0 - D, 0); if (Math.hypot(dx, dz) > reach) continue; if (x0 >= 0 && z0 >= 0 && x0 + Q <= W && z0 + Q <= D) continue; const k = (i >> 5) * 64 + (j >> 5); (m.get(k) || m.set(k, []).get(k)).push(i, j); }
    ch = [...m].map(([k, L]) => ({ k, L, x: h.x0 + ((k % 64) + .5) * 32 * Q - Z.x, z: h.z0 + ((k / 64 | 0) + .5) * 32 * Q - Z.z }));
  }
  const rnd = (i, j, k) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); };
  // height at the corner of four cells; along the rim it takes the ground of the loaded zone
  function corner(i, j) { const x = h.x0 + j * Q - Z.x, z = h.z0 + i * Q - Z.z; if (x >= -1 && z >= -1 && x <= W + 1 && z <= D + 1) { const a = Math.max(1, Math.min(W - 2, x | 0)), b = Math.max(1, Math.min(D - 2, z | 0)), g = w.HG[b * W + a]; if (g > 5) return g + .97; } let s = 0, n = 0; for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) { const v = G(i + a, j + b); if (v) { s += yv(v); n++; } } return n ? s / n - .04 : 8; }
  function mesh(c) {
    const b = new MB(4096), big = new Map(); for (let q = 0; q < c.L.length; q += 2) {
      const i = c.L[q], j = c.L[q + 1], k = i * nx + j; let x0 = h.x0 + j * Q - Z.x, z0 = h.z0 + i * Q - Z.z, x1 = x0 + Q, z1 = z0 + Q; const inX = x0 < W && x1 > 0, inZ = z0 < D && z1 > 0;
      let A = [x0, corner(i, j), z0], B = [x1, corner(i, j + 1), z0], C = [x1, corner(i + 1, j + 1), z1], F = [x0, corner(i + 1, j), z1];
      if (inX && inZ) { if (z0 < 0 && z1 > 0) { C[2] = F[2] = z1 = 0; } else if (z1 > D && z0 < D) { A[2] = B[2] = z0 = D; } else continue; }
      const col = rgb(k), g = Math.max(5, G(i, j)), d = Math.hypot(Math.max(-x1, x0 - W, 0), Math.max(-z1, z0 - D, 0)); b.col(col); b.quad(A, F, C, B);
      for (const [di, dj, p, r] of [[-1, 0, B, A], [0, 1, C, B], [1, 0, F, C], [0, -1, A, F]]) if (!G(i + di, j + dj)) { b.col(col.map(v => v * .8)); b.quad([r[0], 3, r[2]], [p[0], 3, p[2]], p, r); }
      const s = bf[k] / 255, H = bh[k]; if (s < .05 || H < 2.5) continue; const y = Math.min(A[1], B[1], C[1], F[1]) - .5, base = yv(g), cl = t => col.map((v, u) => Math.max(0, Math.min(255, (v * .6 + [150, 147, 140][u] * .4) * t)));
      if (d < R0) { const m = Math.sqrt(s) * 16 * 1.02; for (let t = 0; t < 4; t++) { const cx = x0 + (t & 1 ? .74 : .26) * Q, cz = z0 + (t & 2 ? .74 : .26) * (z1 - z0), hh = H * (.62 + rnd(i, j, t) * .8); b.col(cl(.86 + rnd(j, i, t) * .3), 6); b.box(cx, y, cz, m * (.82 + rnd(i, t, j) * .3), hh + base - y, Math.min(z1 - z0, m * (.82 + rnd(t, i, j) * .3)), 0, 15); b.col(cl(1.02 + rnd(t, j, i) * .18), 0); const e = m * .9; b.box(cx, base + hh, cz, e, .1, Math.min(z1 - z0, e), 0, 16); } }
      else { const m = Math.sqrt(s) * Q; b.col(cl(.95 + rnd(i, j, 1) * .15), 6); b.box((x0 + x1) / 2, y, (z0 + z1) / 2, m, H * (.75 + rnd(i, j, 2) * .5) + base - y, Math.min(z1 - z0, m), 0, 31); }
    } return b.done();
  }
  function scene(view, ent) {
    const fr = Math.min(E.Q.far, 3000); let budget = 2;
    for (const c of ch) { const d = Math.hypot(c.x - view.x, c.z - view.z); if (d > fr + 760) continue; let m = c.m?.[E.style]; if (!m) { if (!budget) continue; budget--; (c.m ||= [])[E.style] = m = E.model('z-far' + c.k, () => mesh(c)); } ent(m, I16, c.x, 30, c.z, 790, null, { noShadow: 1, sun: 1, sky: 1, lit: 0 }); }
    tall ||= other(); for (const t of tall) { const d = Math.hypot(t.x - view.x, t.z - view.z); if (d > fr) continue; const m = t.m(); if (m) ent(m, t.mat, t.x, 40, t.z, t.r, null, { noShadow: 1, sun: 1, sky: 1, lit: 0 }); }
  }
  // cranes, ships and landmarks that stand in the other zones
  function other() {
    const L = [], mat = (x, y, z, a, s) => { const m = new Float32Array(16); SIM.M(m, 0, x, y, z, a, 0, 0, s); return m; }, wheel = (x, y, z, a, s) => { const m = new Float32Array(32); SIM.M(m, 0, x, y, z, a, 0, 0, s); SIM.L(m, 1, 0, 0, 27, 0); return m; };
    for (const [z, gx, gz, a, col, up, sc] of h.tall.cranes) { if (z === ZONE.id) continue; const [x, zz] = ZONE.lo(gx, gz); L.push({ x, z: zz, r: 70, mat: mat(x, 8, zz, a, sc), m: () => E.model('z-fc' + col + up, () => BASE.farCrane(col, up)) }); }
    for (const [z, k, gx, y, gz, a, sc] of h.tall.models) { if (z === ZONE.id || !['sky85', 'vtc', 'wheel', 'gaozi', 'sphere'].includes(k)) continue; const [x, zz] = ZONE.lo(gx, gz); L.push({ x, z: zz, r: k === 'sky85' ? 260 : 60, mat: k === 'wheel' ? wheel(x, y, zz, a, sc || 1) : mat(x, y, zz, a, sc || 1), m: () => BASE.model(k) }); }
    for (const [z, k, gx, gz, a, l, b, d, c] of h.tall.ships) { if (z === ZONE.id) continue; const [x, zz] = ZONE.lo(gx, gz); L.push({ x, z: zz, r: l * .6, mat: mat(x, 5.7, zz, a, 1), m: () => E.model('z-fs' + [k, l, b, c].join(), () => BASE.farShip(k, l, b, d, c)) }); } return L;
  }
  return { init, scene, I: I16, get head() { return h; }, get chunks() { return ch.length; } };
})();
