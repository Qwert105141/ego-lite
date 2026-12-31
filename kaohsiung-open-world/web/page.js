// What one page of the map needs besides its blocks: ground pictures, painted lines, kerbs, courts, lettering, lamps. Runs in the workers;
// the page itself uses the same code for small changes and where a worker cannot draw text.
function makePage(w, meta, R, tint) {
  const { W, ID: I, HG, S, T, pages } = w, P = PAGE, LINEID = new Uint8Array(256); LINEID[I.asphalt_w] = I.asphalt; LINEID[I.runway_w] = I.runway; LINEID[I.concrete] = I.apron;
  const SPT = new Uint8Array(256); for (const n of ['track_blue', 'track_red', 'court_blue', 'court_green', 'turf_a', 'turf_b']) SPT[I[n]] = 1;
  const PAINT = new Uint8Array(256); for (const n of ['asphalt', 'road_red', 'brickpave', 'paver', 'grasspave', 'concrete', 'runway', 'apron', 'court_blue', 'court_green', 'track_blue', 'track_red', 'turf_a', 'turf_b', 'infield']) PAINT[I[n]] = 1;
  const road = k => { const s = S(k); return s === I.asphalt || s === I.road_red; };
  function groundIds(x0, z0, a, b) { // painted lines become real strips, so their cells take the surface around them
    const o = new Uint8Array(a * b); for (let z = 0; z < b; z++) for (let x = 0; x < a; x++) { const k = (z0 + z) * W + x0 + x; let v = S(k); if (LINEID[v]) v = LINEID[v]; else if (v === I.line_white || v === I.asphalt_y) { const v0 = v; for (let r = 1; r < 4 && v === v0; r++) for (const q of [k + r, k - r, k + r * W, k - r * W]) if (S(q) !== v0) { v = S(q); break; } } o[z * a + x] = v; }
    const c = o.slice(); for (let z = 0; z < b; z++) for (let x = 0; x < a; x++) if (SPT[c[z * a + x]]) { let r = 0; for (let j = -1; j < 2 && !r; j++) for (let i = -1; i < 2; i++) { const p = x + i, q = z + j; if (p < 0 || q < 0 || p >= a || q >= b) continue; const v = c[q * a + p]; if (!SPT[v]) { r = v; break; } } if (r) o[z * a + x] = r; }
    return o;
  }
  function macro(ids, a, b) { const W2 = a >> 1, D2 = b >> 1, o = new Uint8Array(W2 * D2 * 4), no = [120, 120, 110]; for (let z = 0; z < D2; z++) for (let x = 0; x < W2; x++) { const i = z * W2 + x, k = z * 2 * a + x * 2, n = (1 + ((i * 7919 >> 3) % 17 - 8) * .006) / 4; for (let q = 0; q < 3; q++) o[i * 4 + q] = ((tint[ids[k]] || no)[q] + (tint[ids[k + 1]] || no)[q] + (tint[ids[k + a]] || no)[q] + (tint[ids[k + a + 1]] || no)[q]) * n; o[i * 4 + 3] = 255; } return o; }
  const half = (s, n) => { const h = n >> 1, o = new Uint8Array(h * h * 4); for (let z = 0; z < h; z++) for (let x = 0; x < h; x++) for (let q = 0; q < 4; q++) { const k = (z * 2 * n + x * 2) * 4 + q; o[(z * h + x) * 4 + q] = s[k] + s[k + 4] + s[k + n * 4] + s[k + n * 4 + 4] + 2 >> 2; } return o; };
  // exact ground height under a point, as the realistic mesh draws it
  const surf = (x, z) => { const a = Math.floor(x), b = Math.floor(z), u = x - a, v = z - b; return (R.hc(a, b, a, b) * (1 - u) + R.hc(a + 1, b, a, b) * u) * (1 - v) + (R.hc(a, b + 1, a, b) * (1 - u) + R.hc(a + 1, b + 1, a, b) * u) * v; };
  // pieces sorted into 8 x 8 tiles of 64 m, so that only the near ones are drawn
  function tiled(B, st) { const o = []; let n = 0; for (const b of B) if (b) n += b.length; const V = new Float32Array(n); let p = 0; for (let i = 0; i < 64; i++) if (B[i]) { V.set(B[i], p); o.push([(i & 7) * 64, (i >> 3) * 64, p / st, B[i].length / st]); p += B[i].length; } return { V, o }; }
  function strips(p, px, pz) {
    const B = [], C = [], tile = (x, z) => Math.max(0, Math.min(7, z - pz >> 6)) * 8 + Math.max(0, Math.min(7, x - px >> 6)), L = p.L;
    for (let q = 0; q < L.length; q += 6) { const x0 = L[q], z0 = L[q + 1], x1 = L[q + 2], z1 = L[q + 3], wd = Math.max(.06, L[q + 4] / 100), c = L[q + 5], l = Math.hypot(x1 - x0, z1 - z0); if (l < .05) continue; const V = B[tile((x0 + x1) / 2, (z0 + z1) / 2)] ||= [], nx = -(z1 - z0) / l * wd / 2, nz = (x1 - x0) / l * wd / 2, n = Math.max(1, Math.ceil(l / 2)); for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, f = (t, s) => { const x = x0 + (x1 - x0) * t + nx * s, z = z0 + (z1 - z0) * t + nz * s; V.push(x - px, surf(x, z), z - pz, c); }; f(a, -1); f(a, 1); f(b, 1); f(a, -1); f(b, 1); f(b, -1); } }
    // kerb: 15 cm wide, 12 cm high, chamfered towards the road (the road lies on the left of each piece)
    const K = p.C, PR = [[-.02, -.10], [0, .09], [.035, .125], [.16, .125], [.165, -.10]];
    for (let i = 0; i < K.length; i += 4) { const x0 = K[i], z0 = K[i + 1], x1 = K[i + 2], z1 = K[i + 3], l = Math.hypot(x1 - x0, z1 - z0); if (l < .1) continue; const dx = (x1 - x0) / l, dz = (z1 - z0) / l; let nx = -dz, nz = dx; const as = s => road(((z0 + z1) / 2 + nz * s | 0) * W + ((x0 + x1) / 2 + nx * s | 0)); if (as(.9) && !as(-.9)) { nx = -nx; nz = -nz; } const V = C[tile((x0 + x1) / 2, (z0 + z1) / 2)] ||= [], h0 = Math.min(surf(x0 - nx * .3, z0 - nz * .3), surf(x0 + nx * .3, z0 + nz * .3) + .02), h1 = Math.min(surf(x1 - nx * .3, z1 - nz * .3), surf(x1 + nx * .3, z1 + nz * .3) + .02);
      for (let k = 0; k < 4; k++) { const a = PR[k], b = PR[k + 1], e = k ? k < 3 ? [0, 1] : [1, .1] : [-1, .15], f = (t, q) => V.push(x0 + dx * t + nx * q[0] - px, (t ? h1 : h0) + q[1], z0 + dz * t + nz * q[0] - pz, nx * e[0], e[1], nz * e[0], i % 97 + t, 0); f(0, a); f(l, a); f(l, b); f(0, a); f(l, b); f(0, b); } }
    // courts, track and pitches as exact polygons, in painting order
    const QV = [], Q = p.Q; for (let k = 0; k < Q.length;) { const id = Q[k], n = Q[k + 1]; let sx = 0, sz = 0; k += 2; for (let i = 0; i < n; i++) { sx += Q[k + i * 2]; sz += Q[k + i * 2 + 1]; } const h = surf(sx / n, sz / n) - .004; for (let i = 1; i < n - 1; i++) for (const j of [0, i, i + 1]) QV.push(Q[k + j * 2] - px, h, Q[k + j * 2 + 1] - pz, id); k += n * 2; }
    return { line: tiled(B, 4), kerb: tiled(C, 8), quad: { V: new Float32Array(QV), o: QV.length ? [[0, 0, 0, QV.length / 4]] : [] } };
  }
  // road paint and kerbs for the block style: every block top holds 4 x 4 pixels, 2 bits each (white, yellow, kerb)
  function paint(i, px, pz) {
    const o = new Uint8Array(P * P * 4), set = (x, z, c) => { const a = (x >> 2) - px, b = (z >> 2) - pz; if (a < 0 || b < 0 || a >= P || b >= P) return; const i = (z & 3) * 4 + (x & 3), k = (b * P + a) * 4 + (i >> 2), s = (i & 3) * 2; o[k] = o[k] & ~(3 << s) | c << s; }, near = new Uint8Array((P + 4) ** 2), edge = new Uint8Array((P + 4) ** 2), mk = (m, x, z) => { x -= px - 2; z -= pz - 2; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const p = x + a, q = z + b; if (p >= 0 && q >= 0 && p < P + 4 && q < P + 4) m[q * (P + 4) + p] = 1; } };
    for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const g = pages[i + b * PW + a]; if (!g) continue; const L = g.L, K = g.C;
      for (let q = 0; q < L.length; q += 6) { const c = L[q + 5], X0 = L[q], Z0 = L[q + 1], X1 = L[q + 2], Z1 = L[q + 3]; if (Math.max(X0, X1) < px - 3 || Math.min(X0, X1) > px + P + 3 || Math.max(Z0, Z1) < pz - 3 || Math.min(Z0, Z1) > pz + P + 3) continue; if (c === 3) { const n = Math.ceil(Math.hypot(X1 - X0, Z1 - Z0)) + 1; for (let t = 0; t <= n; t++) mk(edge, X0 + (X1 - X0) * t / n | 0, Z0 + (Z1 - Z0) * t / n | 0); continue; } if (c === 2) continue; const x0 = X0 * 4, z0 = Z0 * 4, dx = X1 * 4 - x0, dz = Z1 * 4 - z0, l = Math.hypot(dx, dz) || 1, wd = Math.max(1, L[q + 4] / 25), n = Math.ceil(l * 2), m = Math.ceil(wd * 2), nx = -dz / l, nz = dx / l; for (let a = 0; a <= n; a++) for (let b = 0; b < m; b++) { const t = a / n, s = m === 1 ? 0 : ((b + .5) / m - .5) * wd, x = Math.floor(x0 + dx * t + nx * s), z = Math.floor(z0 + dz * t + nz * s); if (PAINT[S((z >> 2) * W + (x >> 2))]) set(x, z, c ? 2 : 1); } }
      for (let q = 0; q < K.length; q += 4) { const n = Math.ceil(Math.hypot(K[q + 2] - K[q], K[q + 3] - K[q + 1])) + 1; for (let t = 0; t <= n; t++) mk(near, K[q] + (K[q + 2] - K[q]) * t / n | 0, K[q + 1] + (K[q + 3] - K[q + 1]) * t / n | 0); } }
    // kerb stones follow the block edges, with the white edge line one step inside
    for (let z = -1; z <= P; z++) for (let x = -1; x <= P; x++) { const m = (z + 2) * (P + 4) + x + 2; if (!near[m]) continue; const k = (pz + z) * W + px + x; if (!road(k)) continue; const X = (px + x) * 4, Z = (pz + z) * 4, h = HG(k); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const q = k + a + b * W; if (road(q) || Math.abs(HG(q) - h) > 1) continue; for (let t = 0; t < 4; t++) { set(a ? X + (a > 0 ? 4 : -1) : X + t, b ? Z + (b > 0 ? 4 : -1) : Z + t, 3); if (edge[m]) set(a ? X + (a > 0 ? 2 : 1) : X + t, b ? Z + (b > 0 ? 2 : 1) : Z + t, 1); } } for (const [a, b] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) if (road(k + a) && road(k + b * W) && !road(k + a + b * W)) { set(a > 0 ? X + 4 : X - 1, b > 0 ? Z + 4 : Z - 1, 3); if (edge[m]) { const i = X + (a > 0 ? 2 : 1), j = Z + (b > 0 ? 2 : 1); set(i, j, 1); set(i + a, j, 1); set(i, j + b, 1); } } }
    return o;
  }
  // ---------- lettering: names on the buildings plus invented shops on the town streets
  const own = new Set(meta.shopNames || []), SHOP = meta.SHOP, SC = [['#ffffff', '#b8322a'], ['#ffe14a', '#1f4e8c'], ['#fff7e0', '#2f6b45'], ['#c22d24', '#ffd84a'], ['#ffffff', '#d9701e'], ['#1f2a38', '#f4efe2'], ['#ffffff', '#5a3a7c'], ['#b8322a', '#ffffff']];
  function shops(p, px, pz) {
    const F = p.FA, out = []; for (let q = 0; q < F.length; q += 18) { if (!meta.names[F[q + 7]]?.startsWith('town')) continue; const x0 = F[q] / 16, z0 = F[q + 1] / 16, x1 = F[q + 2] / 16, z1 = F[q + 3] / 16, l = Math.hypot(x1 - x0, z1 - z0), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; if (l < 5.5 || l > 26 || mx < px || mz < pz || mx >= px + P || mz >= pz + P) continue; let nx = -(z1 - z0) / l, nz = (x1 - x0) / l; const g0 = F[q + 4], top = (x, z) => T((z | 0) * W + (x | 0)); if (top(mx + nx * 3, mz + nz * 3) > g0 + 4) { nx = -nx; nz = -nz; } if (top(mx + nx * 3, mz + nz * 3) > g0 + 4 || top(mx - nx * 3, mz - nz * 3) < g0 + 4 || g0 > 24) continue; let rd = 0; for (let t = 3; t < 13; t += 1) { const s = S((mz + nz * t | 0) * W + (mx + nx * t | 0)); if (s === I.asphalt || s === I.asphalt_w) rd = 1; } if (!rd) continue;
      const h = (Math.round(x0 * 16) * 131 + Math.round(z0 * 16) * 57 >>> 2) % 9973, C = SC[h % 8], t = SHOP[(h >> 3) % SHOP.length], a = Math.atan2(nx, nz) * 180 / Math.PI, y = F[q + 4]; out.push({ t, p: [mx + nx * .12, y + 3.05, mz + nz * .12], a, w: Math.min(l * .8, 6), h: .82, c: C[0], b: C[1], lit: 1, sh: 1 });
      if (h % 3) { const e = l * .42 * (h % 2 ? 1 : -1), dx = (x1 - x0) / l, dz = (z1 - z0) / l; for (const s of [0, 180]) out.push({ t: t.slice(0, 5), p: [mx + dx * e + nx * .75, y + 5.2, mz + dz * e + nz * .75], a: a + 90 + s, w: .85, h: 2.7, c: C[0], b: C[1], v: 1, lit: 1, sh: 1 }); } } return out;
  }
  function snap(s, i) { // move lettering from the block wall to the straight wall
    const a = s.a * Math.PI / 180, nx = Math.sin(a), nz = Math.cos(a); let b = null, bd = 2.6; const near = new Set([i]); for (const [u, v] of [[-24, 0], [24, 0], [0, -24], [0, 24]]) near.add((s.p[2] + v >> 9) * PW + (s.p[0] + u >> 9));
    for (const j of near) { const F = pages[j]?.FA; if (!F) continue; for (let p = 0; p < F.length; p += 18) { const x0 = F[p] / 16, z0 = F[p + 1] / 16; if (Math.abs(x0 - s.p[0]) + Math.abs(z0 - s.p[2]) > 300) continue; const dx = F[p + 2] / 16 - x0, dz = F[p + 3] / 16 - z0, l = Math.hypot(dx, dz); if (l < 1 || s.p[1] < F[p + 4] || s.p[1] > F[p + 4] + F[p + 5] + 1) continue; const c = Math.abs(dx / l * nx + dz / l * nz); if (c > .26) continue; const t = ((s.p[0] - x0) * dx + (s.p[2] - z0) * dz) / l; if (t < -1 || t > l + 1) continue; const px = x0 + dx * t / l, pz = z0 + dz * t / l, o = (s.p[0] - px) * nx + (s.p[2] - pz) * nz; if (Math.abs(o) < bd) { bd = Math.abs(o); b = [px, pz, Math.atan2(-dz / l, dx / l) * 180 / Math.PI]; } } } if (!b) return s; let na = b[2]; if (Math.cos((na - s.a) * Math.PI / 180) < 0) na += 180; const q = na * Math.PI / 180; return { ...s, p: [b[0] + Math.sin(q) * .10, s.p[1], b[1] + Math.cos(q) * .10], a: na };
  }
  const SG = new Map(); for (const s of meta.signs) { const k = (s.p[2] >> 9) * PW + (s.p[0] >> 9); (SG.get(k) || SG.set(k, []).get(k)).push(s); }
  const push = (s, d) => ({ ...s, p: [s.p[0] + Math.sin(s.a * Math.PI / 180) * d, s.p[1], s.p[2] + Math.cos(s.a * Math.PI / 180) * d] });
  function signList(p, st, px, pz) { return [...(SG.get(p.i) || []).map(s => s.i ? st ? s : push(s, .55) : s.o ? s : st ? snap(s, p.i) : own.has(s.t) ? push(s, .62) : s), ...shops(p, px, pz).map(s => st || s.v ? s : push(s, .55))]; }
  // one sheet a page: tall ones first, in shelves
  function sheet(list, px, pz, fine) {
    if (!list.length) return null; const SW = 1024, pp = s => s.sh ? 46 * fine : Math.min(56 * fine, 380 * fine / Math.max(s.w, s.h)); list.sort((a, b) => b.h * pp(b) - a.h * pp(a)); const cache = new Map(), put = []; let x = 0, y = 0, rh = 0;
    for (const s of list) { const id = [s.t, s.b, s.c, s.v, s.w.toFixed(1), s.h].join(); let u = cache.get(id); if (!u) { const k = pp(s), a = Math.min(SW - 4, Math.ceil(s.w * k)), b = Math.ceil(s.h * k); if (x + a + 4 > SW) { x = 0; y += rh + 4; rh = 0; } rh = Math.max(rh, b); u = [x, y, a, b]; cache.set(id, u); put.push([s, u]); x += a + 4; } s.u = u; }
    const SH = Math.min(4096, Math.max(64, y + rh + 63 & ~63)), c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(SW, SH) : typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: SW, height: SH }) : null; if (!c) return { list }; const g = c.getContext('2d'); if (!g) return { list };
    for (const [s, [x, y, w, h]] of put) { if (y + h > SH) continue;
      if (s.b) { g.fillStyle = s.b; g.fillRect(x, y, w, h); if (s.sh) { g.strokeStyle = s.c; g.globalAlpha = .55; g.lineWidth = 1.4; g.strokeRect(x + 2.5, y + 2.5, w - 5, h - 5); g.globalAlpha = 1; } } g.fillStyle = s.c; g.textAlign = 'center'; g.textBaseline = 'middle';
      if (s.t === 'logo') { g.fillStyle = '#f2b41b'; g.fillRect(x, y, w, h); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + w * .32, y + h * .30, w * .16, 0, 7); g.arc(x + w * .12, y + h * .16, w * .07, 0, 7); g.fill(); g.fillStyle = '#7b7f84'; g.beginPath(); g.ellipse(x + w * .52, y + h * .86, w * .52, h * .36, -.25, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x + w * .66, y + h * .84, w * .24, h * .16, -.25, 0, 7); g.fill(); }
      else { const ch = [...s.t], n = ch.length, f = s.sh ? '"PingFang TC","Noto Sans TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif' : '"Kaiti TC","BiauKai","DFKai-SB","Noto Serif TC","Noto Serif CJK TC","Songti TC",serif'; if (s.v) { const q = h / n; g.font = `700 ${Math.min(q * .88, w * .84)}px ${f}`; ch.forEach((t, i) => g.fillText(t, x + w / 2, y + q * (i + .5))); } else { const q = Math.min(w / n, h * 1.15), o = (w - q * n) / 2; g.font = `700 ${Math.min(q * .92, h * .86)}px ${f}`; ch.forEach((t, i) => g.fillText(t, x + o + q * (i + .5), y + h / 2)); } } }
    const V = []; for (const s of list) { const [x, y, w, h] = s.u; if (y + h > SH) continue; const u = [x / SW, y / SH, (x + w) / SW, (y + h) / SH], a = s.a * Math.PI / 180, rx = Math.cos(a), rz = -Math.sin(a), nx = Math.sin(a), nz = Math.cos(a), p = (i, j, q, v) => V.push(s.p[0] + rx * i * s.w / 2 + nx * .04 - px, s.p[1] + j * s.h / 2, s.p[2] + rz * i * s.w / 2 + nz * .04 - pz, q, v, nx, nz, s.lit || .25); p(-1, -1, u[0], u[3]); p(1, -1, u[2], u[3]); p(1, 1, u[2], u[1]); p(-1, -1, u[0], u[3]); p(1, 1, u[2], u[1]); p(-1, 1, u[0], u[1]); }
    return { V: new Float32Array(V), pic: c.transferToImageBitmap ? c.transferToImageBitmap() : c };
  }
  const LB = new Map(); for (const l of meta.lamps) { const k = (l[2] >> 9) * PW + (l[0] >> 9); (LB.get(k) || LB.set(k, []).get(k)).push(l); }
  function lamps(i) { const v = []; for (const l of LB.get(i) || []) { let b = 0, bd = 1e9; for (let k = 0; k < 16; k++) for (let r = 2; r < 9; r++) { const a = k / 16 * 6.283; if (r < bd && S((l[2] + Math.sin(a) * r | 0) * W + (l[0] + Math.cos(a) * r | 0)) === I.asphalt) { bd = r; b = a; } } v.push(l[0] + .5, HG(l[2] * W + l[0]) + 1, l[2] + .5, b); } return new Float32Array(v); }
  // everything of one page, for one style
  function extras(i, st, fine) {
    const p = pages[i], px = (i & 31) * P, pz = (i >> 5) * P, o = { ex: i, st }, tr = []; if (!p) return [o, tr]; o.lamps = lamps(i); tr.push(o.lamps.buffer);
    if (st) { o.ids = groundIds(px, pz, P, P); o.hgt = R.heights(px, pz, P, P); const m = [macro(o.ids, P, P)]; for (let n = P >> 1; n > 1; n >>= 1) m.push(half(m[m.length - 1], n)); o.mac = m; const s = strips(p, px, pz); Object.assign(o, s); tr.push(o.ids.buffer, o.hgt.buffer, ...m.map(q => q.buffer), s.line.V.buffer, s.kerb.V.buffer, s.quad.V.buffer); }
    else { o.pnt = paint(i, px, pz); tr.push(o.pnt.buffer); }
    const l = signList(p, st, px, pz); o.sign = sheet(l, px, pz, fine); if (o.sign?.V) { tr.push(o.sign.V.buffer); if (typeof ImageBitmap !== 'undefined' && o.sign.pic instanceof ImageBitmap) tr.push(o.sign.pic); } return [o, tr];
  }
  return { extras, groundIds, macro, sheet, surf };
}

// ---------- the worker itself: unpacks pages, hands them to its fellows, builds blocks, ground light and the distant buildings
function workerMain(post) {
  let w, meshV, meshR, page, meta, ports = [], K, packs = new Map(); const copy = p => { const q = { ...p }, t = []; for (const k in q) if (ArrayBuffer.isView(q[k])) { q[k] = q[k].slice(); t.push(q[k].buffer); } return [q, t]; };
  const gun = async b64 => { const bin = atob(b64), gz = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) gz[i] = bin.charCodeAt(i); return new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); };
  const take = (p, ep) => { p.ep = ep; w.addPage(p); post({ ak: p.i, ep }); };
  function unpack(raw, i, fb, ep) { const p = decodePage(raw, i, fb, meta, K); for (const q of ports) q.postMessage({ page: p, ep }); take(p, ep); const { L, C, Q, ...m } = p, [c, t] = copy(m); post({ page: c, ep }, t); }
  return d => {
    if (d.boot) { meta = d.boot.meta; w = makeWorld(meta); K = kinds(meta.names); w.setCap(d.boot.cap); meshV = makeMesher(w, meta, d.boot.LAY, d.boot.SUN); meshR = makeReal(w, meta, d.boot.SUN); page = makePage(w, meta, meshR, d.boot.tint); post({ up: 1 }); return; }
    if (d.port) { ports.push(d.port); d.port.onmessage = e => take(e.data.page, e.data.ep); return; }
    if (d.pack !== undefined) { if (d.buf) packs.set(d.pack, JSON.parse(new TextDecoder().decode(d.buf))); return; }
    if (d.lose !== undefined) { packs.delete(d.lose); return; }
    if (d.get) { const [i, fb, ep, k] = d.get, s = packs.get(k)[i]; gun(s).then(r => unpack(r, i, fb, ep)); return; }
    if (d.raw) { const [i, fb, ep] = d.want; unpack(d.raw, i, fb, ep); return; }
    if (d.dp !== undefined) { if (w.pages[d.dp] && w.pages[d.dp].ep === d.ep) w.dropPage(d.dp); return; }
    if (d.ap) { w.apply(...d.ap); return; } if (d.rs) { w.restore(); return; }
    if (d.ex !== undefined) { const [o, t] = page.extras(d.ex, d.st, d.fine); o.g = d.g; o.ep = d.ep; o.full = d.full; post(o, t); return; }
    if (d.gr) { const [x, z, a, b] = d.gr, l = meshR.ground(x, z, a, b), h = d.hg ? meshR.heights(x, z, a, b) : null; post({ x, z, w: a, d: b, light: l, hgt: h, g: d.g }, h ? [l.buffer, h.buffer] : [l.buffer]); return; }
    if (d.far) { const r = farSectors(d.far, meta); for (const q of r) post({ sec: q }, [q.data.buffer, q.idx.buffer]); post({ secs: r.length }); return; }
    const r = d.r ? meshR.mesh(d.s, d.X, d.Z, d.o) : meshV(d.s, d.X, d.Z, d.o); r.k = d.k; r.v = d.v; r.g = d.g; post(r, [r.data.buffer]);
  };
}
