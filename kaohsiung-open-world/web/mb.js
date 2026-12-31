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
  // a flat printed panel: centre, size, the way it faces, its place on the sheet of lettering
  decal(x, y, z, w, h, yaw, uv, m = 37) { this.room(4, 6); const rx = Math.cos(yaw), rz = -Math.sin(yaw), nx = Math.sin(yaw), nz = Math.cos(yaw), c = this.c, m0 = this.m, k = this.nv; this.m = m; for (const [i, j, u, v] of [[-1, -1, uv[0], uv[3]], [1, -1, uv[2], uv[3]], [1, 1, uv[2], uv[1]], [-1, 1, uv[0], uv[1]]]) { this.c = [u, v, 0]; this.v(x + rx * i * w / 2, y + j * h / 2, z + rz * i * w / 2, nx, 0, nz); } this.c = c; this.m = m0; for (const q of [0, 1, 2, 0, 2, 3]) this.x[this.ni++] = k + q; return this; }
  // a box on its base centre, turned so that its length runs along the heading a (north = 0, clockwise); sides: which faces, bits 1 front 2 back 4 right 8 left 16 top 32 bottom
  box(x, y, z, w, h, l, a = 0, sides = 31) {
    const S = Math.sin(a), C = Math.cos(a), p = (u, v, t) => [x + C * u + S * v, y + t, z + S * u - C * v], hw = w / 2, hl = l / 2, A = p(-hw, hl, 0), B = p(hw, hl, 0), D = p(hw, -hl, 0), F = p(-hw, -hl, 0), up = q => [q[0], y + h, q[2]], a_ = up(A), b_ = up(B), d_ = up(D), f_ = up(F);
    if (sides & 1) this.quad(B, A, a_, b_); if (sides & 2) this.quad(F, D, d_, f_); if (sides & 4) this.quad(D, B, b_, d_); if (sides & 8) this.quad(A, F, f_, a_); if (sides & 16) this.quad(f_, d_, b_, a_); if (sides & 32) this.quad(A, B, D, F); return this;
  }
  done(more) { return { data: this.u.slice(0, this.nv * 20), idx: this.x.slice(0, this.ni), n: this.ni, ...more }; }
}

// Buildings seen from beyond the loaded pages: each one keeps its true outline and height, one mesh for every 512 m square. Runs in a worker.
function farSectors(b, meta) {
  const dv = new DataView(b.buffer, b.byteOffset, b.length), out = [], tint = meta.tint, r5 = v => [(v >> 11) * 8.2, (v >> 5 & 63) * 4.05, (v & 31) * 8.2]; let o = 0;
  const cut = P => { const n = P.length, I = P.map((_, i) => i), T = [], ar = (a, b, c) => (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0]); let g = 0; while (I.length > 3 && g++ < n * n) { let ok = 0; for (let k = 0; k < I.length; k++) { const a = I[(k + I.length - 1) % I.length], c = I[k], d = I[(k + 1) % I.length], A = ar(a, c, d); if (A < 1e-6) { if (A > -1e-6) { I.splice(k, 1); ok = 1; break; } continue; } let hit = 0; for (const q of I) if (q !== a && q !== c && q !== d && ar(a, c, q) > -1e-6 && ar(c, d, q) > -1e-6 && ar(d, a, q) > -1e-6) { hit = 1; break; } if (hit) continue; T.push([a, c, d]); I.splice(k, 1); ok = 1; break; } if (!ok) break; } if (I.length === 3) T.push([...I]); return T; };
  for (const k of Object.keys(meta.sec).map(Number).sort((a, b) => a - b)) {
    const [nb, len, nx] = meta.sec[k], m = new MB(Math.max(64, nb * 40)), X = (k & 31) * 512, Z = (k >> 5) * 512; let top = 0;
    for (let i = 0; i < nb; i++) {
      const n = b[o], y0 = b[o + 1], y1 = b[o + 2], mat = b[o + 3], fl = b[o + 4], rc = r5(dv.getUint16(o + 6, true)); let P = []; o += 8; for (let j = 0; j < n; j++, o += 4) P.push([dv.getInt16(o, true) / 8, dv.getInt16(o + 2, true) / 8]);
      let A = 0; for (let j = 0; j < n; j++) { const a = P[j], c = P[(j + 1) % n]; A += a[0] * c[1] - c[0] * a[1]; } if (A < 0) P.reverse(); const v = .9 + ((X + P[0][0]) * 7 + (Z + P[0][1]) * 13 & 31) / 155, wc = (tint[mat] || [170, 168, 160]).map(q => Math.min(255, q * v)), y = y1 + 1; top = Math.max(top, y);
      m.col(wc, fl >> 1 && fl >> 1 !== 6 ? 6 : 0); for (let j = 0; j < n; j++) { const a = P[j], c = P[(j + 1) % n]; m.quad([a[0], y0 - .5, a[1]], [a[0], y, a[1]], [c[0], y, c[1]], [c[0], y0 - .5, c[1]]); } m.col(rc, 0); for (const [a, c, d] of cut(P)) m.tri([P[a][0], y, P[a][1]], [P[d][0], y, P[d][1]], [P[c][0], y, P[c][1]]);
    }
    for (let i = 0; i < nx; i++, o += 8) { const c = r5(dv.getUint16(o + 6, true)), g = b[o + 4], h = b[o + 5]; top = Math.max(top, h); m.col(c.map(q => q * .9), 0); m.box(b[o] * 4 + b[o + 2] * 2, g, b[o + 1] * 4 + b[o + 3] * 2, b[o + 2] * 4, Math.max(1, h - g), b[o + 3] * 4, 0, 15); m.col(c); m.box(b[o] * 4 + b[o + 2] * 2, Math.max(g + 1, h) - .02, b[o + 1] * 4 + b[o + 3] * 2, b[o + 2] * 4, .02, b[o + 3] * 4, 0, 16); }
    if (m.ni) out.push(m.done({ k, top }));
  } return out;
}
