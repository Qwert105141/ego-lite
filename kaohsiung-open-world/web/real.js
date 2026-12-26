// Realistic style, shared by the page and its worker: straight walls, smooth ground, facades.
// Vertex = 16 bytes: int16 x,y,z (1/256 m), facade no. | uint8 block id, sun, sky, spare | int8 normal xyz, flags (1 indoor, 2 inner side)
function makeReal(w, meta, SUN) {
  const { W, D, H, ID, KIND, T, HG, fh, wallAt, DECK, S, DISP, EID, ROOF, FAC, GLASS, TREE, EXC, get } = w, IN = ID.indoor, W1 = W + 1;
  const DADO = new Uint8Array(256); for (const n of ['wall_mint', 'wall_sand', 'wall_blue']) DADO[ID[n]] = 1; const FAM = new Uint8Array(256).fill(ID.wall_mint); FAM[ID.floor_wood] = FAM[ID.floor_carpet] = ID.wall_sand; FAM[ID.floor_gym] = ID.wall_blue; // painted lower wall, by floor
  const INP = new Uint8Array(256); for (const n in ID) if (!/^(hangar|win_|town_win|rubble|red_glass|indoor|floor_|stair)/.test(n)) INP[ID[n]] = 1; // rooms are plastered inside
  const SOLID = new Uint8Array(256); for (let i = 1; i < 256; i++) SOLID[i] = KIND[i] === 1 && !TREE[i] && i !== ID.stair && i !== ID.ghost ? 1 : 0;
  const NF = FAC.length / 18 | 0, fdx = new Float32Array(NF), fdz = new Float32Array(NF), flen = new Float32Array(NF);
  for (let i = 0; i < NF; i++) { const p = i * 18, a = (FAC[p + 2] - FAC[p]) / 16, b = (FAC[p + 3] - FAC[p + 1]) / 16, l = Math.hypot(a, b) || 1; fdx[i] = a / l; fdz[i] = b / l; flen[i] = l; }
  const cx = (x, z) => DISP[(z * W1 + x) * 2] / 64, cz = (x, z) => DISP[(z * W1 + x) * 2 + 1] / 64;
  const soft = id => id === ID.dirt || id === ID.rubble || id === ID.mud;
  const TOPS = new Uint8Array(256); for (const n of ['grass', 'drygrass', 'asphalt', 'asphalt_w', 'concrete', 'brickpave', 'tilepave', 'paver', 'grasspave', 'road_red']) TOPS[ID[n]] = 1;
  const covered = (x, z) => { const y = HG[z * W + x] + 1; return SOLID[get(x, y, z)] === 1; };
  // ---- ground height at a grid corner as seen from the cell (px,pz)
  function hc(x, z, px, pz) {
    const k0 = pz * W + px, H0 = HG[k0], h0 = fh(k0); if (SOLID[get(px, H0 + 1, pz)]) return H0 + 1;
    let s = 0, n = 0;
    for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) {
      const a = x + i, b = z + j; if (a < 0 || b < 0 || a >= W || b >= D) continue; const k = b * W + a, h = fh(k), df = Math.abs(h - h0);
      if (df > (H0 === HG[k] || !wallAt(k) && !wallAt(k0) ? 1.001 : .55) && !(df < 4 && soft(S[k]) && soft(S[pz * W + px]))) continue; if (HG[k] !== H0 && SOLID[get(a, HG[k] + 1, b)]) continue; s += h; n++;
    }
    return s / n + 1;
  }
  function trace(px, py, pz, n0) {
    const dx = SUN[0], dy = SUN[1], dz = SUN[2];
    for (let k = 0; k < 64; k++) { px += dx; py += dy; pz += dz; if (py >= H) return 1; const ix = px | 0, iz = pz | 0; if (ix < 0 || iz < 0 || ix >= W || iz >= D) return 1; if (n0 === 2) { const v = get(ix, py | 0, iz); if (GLASS[v]) n0 = 0; else if (v === 0) return 0; } if (T[iz * W + ix] >= py) { const v = get(ix, py | 0, iz); if (KIND[v] === 1 && !GLASS[v]) return 0; } }
    return 1;
  }
  const at = (x, z, y) => x < 0 || z < 0 || x >= W || z >= D || T[(z | 0) * W + (x | 0)] < y ? 1 : 0;
  const sky = (x, y, z) => .42 + .58 * (3 * at(x, z, y) + at(x + 3, z, y) + at(x - 3, z, y) + at(x, z + 3, y) + at(x, z - 3, y) + at(x + 7, z, y) + at(x - 7, z, y) + at(x, z + 7, y) + at(x, z - 7, y)) / 11;
  const LMP = new Set(meta.lamps.map(l => l[2] * W + l[0])), lampB = new Map();
  for (const l of meta.lamps) for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const k = ((l[0] >> 5) + a) + ',' + ((l[2] >> 5) + b); (lampB.get(k) || lampB.set(k, []).get(k)).push(l); }
  // ---- light arriving on the ground, one texel per metre: sun, sky, lamps, indoor
  function ground(x0, z0, w0, d0) {
    const o = new Uint8Array(w0 * d0 * 4);
    for (let z = 0; z < d0; z++) for (let x = 0; x < w0; x++) {
      const a = x0 + x, b = z0 + z, k = b * W + a, y = HG[k] + (DECK.has(k) ? 5 : 1), i = (z * w0 + x) * 4, v = get(a, y, b), inn = v === IN;
      o[i] = trace(a + .5, y + .3, b + .5, 0) * 255; o[i + 1] = sky(a + .5, y + .2, b + .5) * 255; o[i + 3] = inn ? 255 : 0;
      const ls = lampB.get((a >> 5) + ',' + (b >> 5)); if (ls) { let m = 0; for (const l of ls) { const q = Math.hypot(a - l[0], y - l[1], b - l[2]); if (q < 15) m = Math.max(m, Math.pow(1 - q / 15, 1.5)); } o[i + 2] = m * 255; }
    }
    return o;
  }
  // shared corner heights, for normals, grass, cars and feet
  function heights(x0, z0, w0, d0) {
    const o = new Float32Array(w0 * d0);
    for (let z = 0; z < d0; z++) for (let x = 0; x < w0; x++) { let s = 0, n = 0; const a = x0 + x, b = z0 + z; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { const p = a + i, q = b + j; if (p < 0 || q < 0 || p >= W || q >= D) continue; const e = q * W + p; s += DECK.has(e) ? HG[e] + 4 : fh(e); n++; } o[z * w0 + x] = s / n + 1; }
    return o;
  }
  // ---- buffers
  let ab = new ArrayBuffer(1 << 21), B16 = new Int16Array(ab), B8 = new Uint8Array(ab), I8 = new Int8Array(ab);
  const P = [0, 1, 2, 3].map(() => ({ ab: new ArrayBuffer(1 << 18), n: 0 })); P.forEach(p => { p.i = new Int16Array(p.ab); p.u = new Uint8Array(p.ab); });
  let X0, Z0;
  function v(p, x, y, z, f, id, su, sk, la, nx, ny, nz, fl) {
    if (p.n * 16 + 64 > p.ab.byteLength) { const q = new ArrayBuffer(p.ab.byteLength * 2); new Uint8Array(q).set(p.u); p.ab = q; p.i = new Int16Array(q); p.u = new Uint8Array(q); }
    const k = p.n * 8, u = p.n * 16 + 8; p.i[k] = Math.round((x - X0) * 256); p.i[k + 1] = Math.round(y * 160); p.i[k + 2] = Math.round((z - Z0) * 256); p.i[k + 3] = f;
    p.u[u] = id; p.u[u + 1] = su * 255; p.u[u + 2] = sk * 255; p.u[u + 3] = la * 255; p.u[u + 4] = nx * 127; p.u[u + 5] = ny * 127; p.u[u + 6] = nz * 127; p.u[u + 7] = fl; p.n++;
  }
  const nb4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  return { ground, heights, hc, trace, sky, mesh(s, x_, z_, open) {
    X0 = x_; Z0 = z_; const n = 16 * s, Q = n + 2; for (const p of P) p.n = 0;
    // local solidity: 0 empty, else block id; 255 = below ground, 254 = closed room
    const g = new Uint8Array(Q * Q * H), gi = (x, y, z) => (y * Q + z + 1) * Q + x + 1; let ymax = 1; const top = new Uint8Array(Q * Q), hang = [], par = new Uint8Array(Q * Q), lip = new Uint8Array(Q * Q), CLT = ID.ceil_light; let ylow = 255;
    // a parapet is one block wide in the data; here it becomes a thin low wall on the exact outline, so the rim takes the roof's level
    const rimOf = (a, b, t) => { for (let r = 1; r < 3; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const x = a + i, z = b + j, k = z * W + x; if (x < 0 || z < 0 || x >= W || z >= D || EID[k] || T[k] !== t - 1 || HG[k] > t - 3) continue; const id = get(x, t - 1, z); if (SOLID[id]) return id; } return 0; };
    for (let z = -1; z <= n; z++) for (let x = -1; x <= n; x++) {
      const a = X0 + x, b = Z0 + z; if (a < 0 || b < 0 || a >= W || b >= D) { for (let y = 0; y <= 7; y++) g[gi(x, y, z)] = 255; top[(z + 1) * Q + x + 1] = 7; continue; }
      const c = w.chunk(a >> 4, b >> 4), i = (b & 15) << 4 | a & 15, h = HG[b * W + a]; let t = h; if (h < ylow) ylow = h;
      for (let y = 0; y <= h; y++) g[(y * Q + z + 1) * Q + x + 1] = 255;
      const lim = Math.min(H - 1, Math.max(T[b * W + a] + 1, h + 3));
      for (let y = h + 1; y <= lim; y++) { const id = c[y * 256 + i]; if (id === CLT && KIND[get(a, y + 1, b)] === 1 && get(a, y + 1, b) !== CLT && (get(a + 1, y, b) === IN || get(a - 1, y, b) === IN || get(a, y, b + 1) === IN || get(a, y, b - 1) === IN)) { if (open) { if (x >= 0 && z >= 0 && x < n && z < n) hang.push([a, y, b]); } else g[(y * Q + z + 1) * Q + x + 1] = 254; t = y; continue; } if (SOLID[id]) { g[(y * Q + z + 1) * Q + x + 1] = DADO[id] ? ID.wall_in : id; t = y; } else if (id === IN && !open) { g[(y * Q + z + 1) * Q + x + 1] = 254; t = y; } }
      const ck = b * W + a; if (EID[ck] && t === T[ck] && t > h + 3 && g[(t * Q + z + 1) * Q + x + 1] < 254 && g[((t - 1) * Q + z + 1) * Q + x + 1] && !EXC.has(ck)) { const q = rimOf(a, b, t); if (!q) lip[(z + 1) * Q + x + 1] = rimOf(a, b, t + 1); /* a low roof without a parapet runs to the wall */ if (q) { g[(t * Q + z + 1) * Q + x + 1] = 0; t--; par[(z + 1) * Q + x + 1] = q; } }
      top[(z + 1) * Q + x + 1] = t; if (t > ymax) ymax = t;
    }
    const Pw = P[0], Pg = P[1], Pc = P[2], Pa = P[3], bucket = s > 1 ? new Map() : null;
    for (const [a, y, b] of hang) { const X = [a + .06, a + .94], Z = [b + .06, b + .94], y0 = y + .9, y1 = y + 1; for (const [p, q] of [[0, 0], [1, 0], [1, 1], [0, 1]]) v(Pw, X[p], y0, Z[q], 0, CLT, 0, 1, 0, 0, -1, 0, 1); for (const [p0, q0, p1, q1, nx, nz] of [[1, 1, 1, 0, 1, 0], [0, 0, 0, 1, -1, 0], [0, 1, 1, 1, 0, 1], [1, 0, 0, 0, 0, -1]]) { v(Pw, X[p0], y0, Z[q0], 0, ID.steel_white, 0, 1, 0, nx, 0, nz, 0); v(Pw, X[p1], y0, Z[q1], 0, ID.steel_white, 0, 1, 0, nx, 0, nz, 0); v(Pw, X[p1], y1, Z[q1], 0, ID.steel_white, 0, 1, 0, nx, 0, nz, 0); v(Pw, X[p0], y1, Z[q0], 0, ID.steel_white, 0, 1, 0, nx, 0, nz, 0); } } // lights of tall rooms: thin panels under the ceiling
    let fam = ID.wall_mint; const wall = (x0, z0, x1, z1, ya, yb, f, id, nx, nz, fl, tn, yc = yb) => {
      if (fl && id === ID.wall_tile) ; else if (fl && (f || INP[id])) id = fam; else if (!f && TOPS[id]) id = ID.concrete; // quad from corner 0 to corner 1, outward normal n
      { const e = .009; x0 -= nz * e; z0 += nx * e; x1 += nz * e; z1 -= nx * e; ya -= .007; yb += .005; yc += .005; } // hide hairline cracks between neighbours
      if (fl & 1) { const su0 = trace(x0 + nx * .4, ya + .4, z0 + nz * .4, 2), su1 = trace(x1 + nx * .4, ya + .4, z1 + nz * .4, 2); v(Pw, x0, ya, z0, f, id, su0, 0, tn, nx, 0, nz, fl); v(Pw, x1, ya, z1, f, id, su1, 0, tn, nx, 0, nz, fl); v(Pw, x1, yc, z1, f, id, su1, 1, tn, nx, 0, nz, fl); v(Pw, x0, yb, z0, f, id, su0, 1, tn, nx, 0, nz, fl); return; }
      const l = (x, y, z) => trace(x + nx * .7, y, z + nz * .7, 0), k = (x, y, z) => sky(x + nx * .7, y, z + nz * .7);
      v(Pw, x0, ya, z0, f, id, l(x0, ya + .4, z0), k(x0, ya + .4, z0), 0, nx, 0, nz, fl); v(Pw, x1, ya, z1, f, id, l(x1, ya + .4, z1), k(x1, ya + .4, z1), 0, nx, 0, nz, fl);
      v(Pw, x1, yc, z1, f, id, l(x1, yc - .4, z1), k(x1, yc - .4, z1), 0, nx, 0, nz, fl); v(Pw, x0, yb, z0, f, id, l(x0, yb - .4, z0), k(x0, yb - .4, z0), 0, nx, 0, nz, fl);
    };
    // ---- vertical faces
    for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) {
      const a = X0 + x, b = Z0 + z; if (a >= W || b >= D) continue; const ci = b * W + a, h = HG[ci], t = top[(z + 1) * Q + x + 1];
      if (t > h) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], na = a + dx, nz_ = b + dz, st = dx + dz * Q; let y = h + 1;
        const nq = Math.max(0, nz_) * W1 + Math.max(0, na), curved = ROOF[b * W1 + a] && ROOF[nq] && ROOF[nq + 1] && ROOF[nq + W1] && ROOF[nq + W1 + 1] ? ROOF[b * W1 + a] / 128 - 2.6 : 999;
        while (y <= t) {
          let i = gi(x, y, z), id = g[i]; if (!id || g[i + st] || (y > curved && !(open && get(na, y, nz_) === IN))) { y++; continue; }
          // corners, ordered so that the face looks outwards
          const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b];
          const x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]); let tx = x1 - x0, tz = z1 - z0; const L = Math.hypot(tx, tz); if (L < .02) { y++; continue; } tx /= L; tz /= L;
          const inner = open && get(na, y, nz_) === IN ? 3 : 0;
          let f = 0, e = EID[ci]; const ex = EXC.get(ci);
          if (e && (id !== 254 || s > 1)) { let bd = .55; for (let k = e - 2; k <= e; k++) { if (k < 0 || k >= NF || k !== e - 1 && Math.abs(FAC[k * 18] - FAC[(e - 1) * 18 + 2]) + Math.abs(FAC[k * 18 + 1] - FAC[(e - 1) * 18 + 3]) > 3 && Math.abs(FAC[k * 18 + 2] - FAC[(e - 1) * 18]) + Math.abs(FAC[k * 18 + 3] - FAC[(e - 1) * 18 + 1]) > 3) continue; const c = Math.abs(fdx[k] * tx + fdz[k] * tz) + (k === e - 1 ? .02 : 0); if (c > bd) { bd = c; f = k + 1; } } }
          const p = (f - 1) * 18, fy0 = f ? FAC[p + 4] : 0, fy1 = f ? fy0 + FAC[p + 5] : 0; const isF = yy => f && yy >= fy0 && yy < fy1 && !(ex && ex[yy]) && g[gi(x, yy, z)] !== ID.rubble;
          const F0 = isF(y); let y1 = y + 1;
          const lim = (s === 1 && !F0) ? 6 : 99;
          for (; y1 <= t && y1 - y < lim; y1++) { const j = gi(x, y1, z); if (!g[j] || g[j + st] || (y1 > curved && !inner)) break; if (isF(y1) !== F0) break; if (!F0 && g[j] !== id) break; if (open && (get(na, y1, nz_) === IN) !== !!inner) break; if (F0 && s === 1 && (g[j] === 254) !== (id === 254)) break; }
          let ya = y; if (y === h + 1 && !inner && (na < 0 || nz_ < 0 || na >= W || nz_ >= D || fh(nz_ * W + na) > h - .8)) ya = y - 1;
          if (inner) { let q = y; while (q > y - 7 && get(na, q - 1, nz_) === IN) q--; fam = q < y && !F0 ? ID.wall_in : FAM[q - 1 <= HG[nz_ * W + na] ? S[nz_ * W + na] : get(na, q - 1, nz_)]; }
          const nx = -tz, nz = tx, fid = F0 ? f : 0; let yt = y1;
          const Ra = ROOF[cA[1] * W1 + cA[0]] / 128, Rb = ROOF[cA[3] * W1 + cA[2]] / 128; if (Ra && Rb && y1 > t && !inner && Math.abs(Ra - y1) < 4.5 && Math.abs(Rb - y1) < 4.5) { wall(x0, z0, x1, z1, ya, Math.max(ya, Ra), fid, id === 254 ? IN : id, nx, nz, inner, 0, Math.max(ya, Rb)); y = y1; continue; }
          if (curved < 999 && y1 > curved && !inner) yt = Math.max(y1 - .5, 0); const pr = !inner && y1 > t && par[(z + 1) * Q + x + 1]; if (pr) { yt = y1 + .5; if (s < 4) { const o = .17, ix = x0 - nx * o, iz = z0 - nz * o, jx = x1 - nx * o, jz = z1 - nz * o, m = SOLID[id] ? id : ID.concrete; wall(jx, jz, ix, iz, y1, yt, 0, m, -nx, -nz, 0, 0); const su = trace((x0 + x1) / 2, yt + .9, (z0 + z1) / 2, 0); for (const [p, q] of [[jx, jz], [ix, iz], [x0, z0], [x1, z1]]) v(Pw, p, yt, q, 0, m, su, 1, 0, 0, 1, 0, 0); } }
          const off = (xx, zz) => Math.abs((xx - FAC[p] / 16) * fdz[f - 1] - (zz - FAC[p + 1] / 16) * fdx[f - 1]); if (bucket && fid && off(x0, z0) < .3 && off(x1, z1) < .3) { /* only pieces lying on the facade's own line are joined; a corner piece borrowed from the next wall stays where it is */ const k = fid * 65536 + ya * 256 + y1, u = (xx, zz) => (xx - FAC[p] / 16) * fdx[f - 1] + (zz - FAC[p + 1] / 16) * fdz[f - 1]; const u0 = u(x0, z0), u1 = u(x1, z1); let r = bucket.get(k); if (!r) bucket.set(k, r = { a: 1e9, b: -1e9, l: 0, q: [], fid, ya, y1, id, nx, nz }); r.a = Math.min(r.a, u0, u1); r.b = Math.max(r.b, u0, u1); r.l += Math.abs(u1 - u0); r.q.push([x0, z0, x1, z1]); r.t = Math.max(r.t || 0, yt); }
          else wall(x0, z0, x1, z1, ya, yt, fid, id === 254 ? IN : id, nx, nz, inner, 0);
          y = y1;
        }
      }
      // cliffs between ground cells
      const y0 = h + 1;
      if (s === 1) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], na = a + dx, nc = b + dz; if (na < 0 || nc < 0 || na >= W || nc >= D) continue; const nk = nc * W + na, hn = fh(nk), hq = fh(ci); if (hn >= hq - .02) continue;
        const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b];
        const t0 = hc(cA[0], cA[1], a, b), t1 = hc(cA[2], cA[3], a, b), b0 = hc(cA[0], cA[1], na, nc), b1 = hc(cA[2], cA[3], na, nc); if (t0 - b0 < .01 && t1 - b1 < .01) continue;
        const x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]), L = Math.hypot(x1 - x0, z1 - z0) || 1, nx = -(z1 - z0) / L, nz = (x1 - x0) / L;
        const id = soft(S[ci]) || hq - hn < 1.6 && !wallAt(ci) && !SOLID[get(a, y0, b)] ? ID.dirt : ID.concrete, dk = DECK.has(nk), k = (x, y, z) => Math.max(dk ? .6 : 0, sky(x + nx * .7, y, z + nz * .7)), l = (x, y, z) => trace(x + nx * .7, y, z + nz * .7, 0);
        const e0 = dk ? 0 : l(x0, b0 + .3, z0), e1 = dk ? 0 : l(x1, b1 + .3, z1), f0 = dk ? 0 : l(x0, t0, z0), f1 = dk ? 0 : l(x1, t1, z1);
        if (hq - hn > 1.5 && SOLID[get(na, y0, nc)]) { const j = .92, o = .8, kk = sky(x0 - nx, t0 + .4, z0 - nz), su = trace(x0 - nx * .6, t0 + .1, z0 - nz * .6, 0), q_ = (x, y, z, d) => v(Pw, x + nx * d, y - .03, z + nz * d, 0, ID.concrete, su, kk, 0, 0, 1, 0, 0); q_(x0, t0, z0, -o); q_(x0, t0, z0, j); q_(x1, t1, z1, j); q_(x1, t1, z1, -o); } // ground carries on under a wall that starts at this level
        v(Pw, x0, b0 - .1, z0, 0, id, e0, k(x0, b0, z0) * .8, 0, nx, 0, nz, 0); v(Pw, x1, b1 - .1, z1, 0, id, e1, k(x1, b1, z1) * .8, 0, nx, 0, nz, 0); v(Pw, x1, t1, z1, 0, id, f1, k(x1, t1, z1), 0, nx, 0, nz, 0); v(Pw, x0, t0, z0, 0, id, f0, k(x0, t0, z0), 0, nx, 0, nz, 0);
      }
      if (s === 1) { const c = w.chunk(a >> 4, b >> 4), i = (b & 15) << 4 | a & 15; for (let y = h + 1; y < h + 12; y++) if (c[y * 256 + i] === ID.post && !LMP.has(b * W + a)) { let y1 = y + 1; while (c[y1 * 256 + i] === ID.post) y1++; const r = .05, X = a + .5, Z = b + .5; for (const [x0, z0, x1, z1, nx, nz] of [[r, r, r, -r, 1, 0], [-r, -r, -r, r, -1, 0], [-r, r, r, r, 0, 1], [r, -r, -r, -r, 0, -1]]) wall(X + x0, Z + z0, X + x1, Z + z1, y, y1, 0, ID.steel_dark, nx, nz, 0, 0); y = y1; } }
      // railings
      if (s < 3 && t >= 0) { const c = w.chunk(a >> 4, b >> 4), i = (b & 15) << 4 | a & 15; for (let y = h + 1; y <= Math.min(H - 2, T[ci] + 3); y++) if (c[y * 256 + i] === ID.rail && y === h + 1 && !EID[ci]) { // a fence on the ground: one thin panel from cell to cell, corners eased
        const isR = (p, q) => { const k = (b + q) * W + a + p; return a + p >= 0 && b + q >= 0 && a + p < W && b + q < D && Math.abs(HG[k] - h) < 2 && get(a + p, HG[k] + 1, b + q) === ID.rail; }, ce = (p, q) => { let sx = 0, sz = 0, m = 0; for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) { const u = a + p + i, w_ = b + q + j; if (u < 0 || w_ < 0 || u >= W || w_ >= D || !isR(p + i, q + j)) continue; const g_ = i || j ? 1 : 2; sx += (u + .5) * g_; sz += (w_ + .5) * g_; m += g_; } return [sx / m, sz / m]; };
        for (const [p, q] of [[1, 0], [0, 1], [1, 1], [-1, 1]]) { if (!isR(p, q) || (p && q && (isR(p, 0) || isR(0, q)))) continue; const [x0, z0] = ce(0, 0), [x1, z1] = ce(p, q), y0 = fh(ci) + 1, y1 = fh((b + q) * W + a + p) + 1, L = Math.hypot(x1 - x0, z1 - z0) || 1, nx = -(z1 - z0) / L, nz = (x1 - x0) / L; v(Pc, x0, y0, z0, 0, ID.rail, 1, .9, 0, nx, 0, nz, 0); v(Pc, x1, y1, z1, 0, ID.rail, 1, .9, 0, nx, 0, nz, 0); v(Pc, x1, y1 + 1.05, z1, 0, ID.rail, 1, .9, 1, nx, 0, nz, 0); v(Pc, x0, y0 + 1.05, z0, 0, ID.rail, 1, .9, 1, nx, 0, nz, 0); }
      } else if (c[y * 256 + i] === ID.rail) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], nk = get(a + dx, y, b + dz); if (nk === ID.rail || KIND[nk] === 1) continue; const inn2 = nk === IN; if (inn2 && !open) continue;
        const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b], x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]), yb = y === h + 1 ? Math.min(hc(cA[0], cA[1], a, b), y) : y;
        v(Pc, x0, yb, z0, 0, ID.rail, 1, .9, 0, dx, 0, dz, 0); v(Pc, x1, yb, z1, 0, ID.rail, 1, .9, 0, dx, 0, dz, 0); v(Pc, x1, yb + 1.05, z1, 0, ID.rail, 1, .9, 1, dx, 0, dz, 0); v(Pc, x0, yb + 1.05, z0, 0, ID.rail, 1, .9, 1, dx, 0, dz, 0);
      } }
    }
    if (bucket) for (const r of bucket.values()) {
      const p = (r.fid - 1) * 18, ax = FAC[p] / 16, az = FAC[p + 1] / 16, dx = fdx[r.fid - 1], dz = fdz[r.fid - 1];
      if (r.b - r.a < r.l + 1.2) { let a = r.a, b = r.b; if (dx * r.nz - dz * r.nx < 0) [a, b] = [b, a]; wall(ax + dx * a, az + dz * a, ax + dx * b, az + dz * b, r.ya, r.t, r.fid, r.id, r.nx, r.nz, 0, 0); }
      else for (const q of r.q) wall(...q, r.ya, r.t, r.fid, r.id, r.nx, r.nz, 0, 0);
    }
    // ---- horizontal faces
    const mask = new Int32Array(n * n), zero = (a, b) => !DISP[(b * W1 + a) * 2] && !DISP[(b * W1 + a) * 2 + 1];
    for (let y = Math.max(1, ylow); y <= ymax; y++) for (let up = 1; up >= 0; up--) {
      let any = 0; mask.fill(0);
      for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) {
        const t = top[(z + 1) * Q + x + 1]; if (y > t) continue; const i = gi(x, y, z); let id = g[i]; if (!id || id >= 254) continue; const pq = up && y === t && par[(z + 1) * Q + x + 1]; if (pq) id = pq; else if (up && y === t && lip[(z + 1) * Q + x + 1]) id = lip[(z + 1) * Q + x + 1]; if (up && id === ID.ceil_light) id = g[i + 1] && g[i + 1] < 254 && g[i + 1] !== id ? g[i + 1] : g[i - 1] && g[i - 1] < 254 && g[i - 1] !== id ? g[i - 1] : g[i + Q] < 254 && g[i + Q] || ID.floor_terrazzo; const j = i + (up ? Q * Q : -Q * Q); if (y < H - 1 && g[j]) continue;
        const a = X0 + x, b = Z0 + z; if (up && DECK.has(b * W + a) && y === HG[b * W + a] + 4) { for (const [p, q] of [[0, 0], [0, 1], [1, 1], [1, 0]]) v(Pg, a + p + cx(a + p, b + q), y + 1, b + q + cz(a + p, b + q), 0, 0, 1, 1, 0, 0, 1, 0, 0); continue; } if (!up && TOPS[id]) id = ID.concrete;
        const inn = open && get(a, up ? y + 1 : y - 1, b) === IN;
        if (up && y === t && ROOF[b * W1 + a] && ROOF[b * W1 + a + 1] && ROOF[(b + 1) * W1 + a] && ROOF[(b + 1) * W1 + a + 1] && Math.abs(ROOF[b * W1 + a] / 128 - y) < 3.4) { // curved roof
          const R = (p, q) => ROOF[Math.max(0, Math.min(D, q)) * W1 + Math.max(0, Math.min(W, p))] / 128, nn = (p, q) => { const c = R(p, q), l = R(p - 1, q) || c, r = R(p + 1, q) || c, u = R(p, q - 1) || c, d = R(p, q + 1) || c, m = Math.hypot((l - r) / 2, 1, (u - d) / 2); return [(l - r) / 2 / m, 1 / m, (u - d) / 2 / m]; };
          for (const [p, q] of [[0, 0], [0, 1], [1, 1], [1, 0]]) { const c = nn(a + p, b + q), xx = a + p + cx(a + p, b + q), zz = b + q + cz(a + p, b + q), yy = R(a + p, b + q); v(Pw, xx, yy, zz, 0, id, trace(xx, yy + .5, zz, 0), sky(xx, yy + .3, zz), 0, ...c, 0); }
          continue;
        }
        if (!up && !inn && y >= t - 1 && ROOF[b * W1 + a] && ROOF[b * W1 + a + 1] && ROOF[(b + 1) * W1 + a] && ROOF[(b + 1) * W1 + a + 1] && Math.abs(ROOF[b * W1 + a] / 128 - y) < 3.4) { // its underside, just below the skin
          const R = (p, q) => ROOF[Math.max(0, Math.min(D, q)) * W1 + Math.max(0, Math.min(W, p))] / 128, nn = (p, q) => { const c = R(p, q), l = R(p - 1, q) || c, r = R(p + 1, q) || c, u = R(p, q - 1) || c, d = R(p, q + 1) || c, m = Math.hypot((l - r) / 2, 1, (u - d) / 2); return [(r - l) / 2 / m, -1 / m, (d - u) / 2 / m]; };
          for (const [p, q] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const c = nn(a + p, b + q), yy = R(a + p, b + q) - (y === t ? .18 : .30); v(Pw, a + p + cx(a + p, b + q), yy, b + q + cz(a + p, b + q), 0, id, 0, .62, 0, ...c, 0); }
          continue;
        }
        const flat = zero(a, b) && zero(a + 1, b) && zero(a, b + 1) && zero(a + 1, b + 1); let ao = 0;
        if (inn) for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (g[j + p + q * Q]) ao = 1;
        mask[z * n + x] = flat && !ao ? id + (inn ? 256 : 0) : -(id + (inn ? 256 : 0)); any = 1;
      }
      if (!any) continue;
      for (let z = 0; z < n; z++) for (let x = 0; x < n;) {
        const key = mask[z * n + x]; if (!key) { x++; continue; } let wd = 1, ht = 1; const lim = s === 1 ? 8 : 99;
        if (key > 0) { while (x + wd < n && wd < lim && mask[z * n + x + wd] === key) wd++; o: for (; z + ht < n && ht < lim; ht++) for (let k = 0; k < wd; k++) if (mask[(z + ht) * n + x + k] !== key) break o; }
        for (let p = 0; p < ht; p++) for (let q = 0; q < wd; q++) mask[(z + p) * n + x + q] = 0;
        const ck = (Z0 + z) * W + X0 + x, K = Math.abs(key), id = K & 255, inn = K >> 8, yy = y + (up ? 1 : 0), ny = up ? 1 : -1, j0 = gi(x, y, z) + (up ? Q * Q : -Q * Q);
        for (const [p, q] of up ? [[0, 0], [0, 1], [1, 1], [1, 0]] : [[0, 0], [1, 0], [1, 1], [0, 1]]) {
          const a = X0 + x + p * wd, b = Z0 + z + q * ht, xx = a + cx(a, b) + (p ? .006 : -.006), zz = b + cz(a, b) + (q ? .006 : -.006); let su, sk;
          if (inn) { const e = p * wd, f = q * ht, i = (yo, xo) => g[j0 + (f + yo) * Q + e + xo]; const c = (i(-1, -1) ? 1 : 0) + (i(-1, 0) ? 1 : 0) + (i(0, -1) ? 1 : 0) + (i(0, 0) ? 1 : 0); sk = 1 - c * .17; su = up ? trace(xx + (p ? -.3 : .3), yy + .3, zz + (q ? -.3 : .3), 2) : 0; }
          else { const o = up && par[(z + 1) * Q + x + 1] ? 1.05 : 0; su = up ? trace(xx, yy + .45 + o, zz, 0) : 0; sk = sky(xx, yy + .2 + o, zz) * (up ? 1 : .8); if (!up && DECK.has(ck)) sk = Math.max(sk, .55); }
          v(Pw, xx, yy, zz, 0, id, su, sk, 0, 0, ny, 0, inn);
        }
        x += wd;
      }
    }
    // ---- ground. corners move onto the exact outline only where something rises or drops there; every cell sharing the corner agrees
    const act = (p, q) => { let h = -1; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { const x = p + i, z = q + j; if (x < 0 || z < 0 || x >= W || z >= D) continue; const k = z * W + x; if (h < 0) h = HG[k]; else if (HG[k] !== h) return 1; if (DECK.has(k) || SOLID[get(x, HG[k] + 1, z)]) return 1; } return 0; };
    const N = n / s, hs = new Float32Array(N * N * 4), gm = new Int16Array(N * N);
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
      const a = X0 + x * s, b = Z0 + z * s; if (a >= W || b >= D) continue; let cov = 1;
      for (let j = -1; j <= s && cov; j++) for (let i = -1; i <= s; i++) { const p = Math.min(n, x * s + i), q = Math.min(n, z * s + j), hh = HG[Math.max(0, Math.min(D - 1, Z0 + q)) * W + Math.max(0, Math.min(W - 1, X0 + p))]; const u = g[gi(p, Math.min(H - 1, hh + 1), q)]; if (!u) { cov = 0; break; } }
      if (cov) continue; const k = (z * N + x) * 4, e = s - 1;
      if (DECK.has(b * W + a)) { const y = HG[b * W + a] + 1; if (s === 1) for (const [p, q] of [[0, 0], [0, 1], [1, 1], [1, 0]]) v(Pw, a + p + cx(a + p, b + q), y, b + q + cz(a + p, b + q), 0, ID.asphalt, trace(a + p, y + .3, b + q, 0), Math.max(.5, sky(a + p, y + .3, b + q) * .55), 0, 0, 1, 0, 0); hs[k] = 0; gm[z * N + x] = 0; continue; }
      hs[k] = hc(a, b, a, b); hs[k + 1] = hc(a + s, b, a + e, b); hs[k + 2] = hc(a + s, b + s, Math.min(W - 1, a + e), Math.min(D - 1, b + e)); hs[k + 3] = hc(a, b + s, a, Math.min(D - 1, b + e));
      if (s > 1) { // far away: a quay, a retaining wall or a tunnel mouth stays a step with its own face, a slope stays a slope
        const kx = Math.min(W - 1, a + (s >> 1)), kz = Math.min(D - 1, b + (s >> 1)), k0 = kz * W + kx, ht_ = e => DECK.has(e) ? HG[e] + 4 : fh(e), h0 = ht_(k0), low = HG[k0] <= 4 || wallAt(k0), brk = (e, h) => Math.abs(h - h0) > 2.5 && (low || HG[e] <= 4 || wallAt(e));
        const q = (u, t) => { let m = 0, c = 0; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { const e = Math.max(0, Math.min(D - 1, t + j)) * W + Math.max(0, Math.min(W - 1, u + i)), h = ht_(e); if (brk(e, h)) continue; m += h; c++; } return (c ? m / c : h0) + 1; }; hs[k] = q(a, b); hs[k + 1] = q(a + s, b); hs[k + 2] = q(a + s, b + s); hs[k + 3] = q(a, b + s);
        if (h0 > 4) for (let d = 0; d < 4; d++) { const [dx, dz] = nb4[d], nx = kx + dx * s, nz = kz + dz * s; if (nx < 0 || nz < 0 || nx >= W || nz >= D) continue; const e = nz * W + nx, h1 = ht_(e); if (h1 > h0 - 2.5 || !brk(e, h1)) continue; const [A, B] = d === 0 ? [[1, 1, 2], [1, 0, 1]] : d === 1 ? [[0, 0, 0], [0, 1, 3]] : d === 2 ? [[0, 1, 3], [1, 1, 2]] : [[1, 0, 1], [0, 0, 0]], yb = h1 + .6, su = Math.max(0, SUN[0] * dx + SUN[2] * dz) > 0 ? 1 : 0; for (const [c, y] of [[A, yb], [B, yb], [B, hs[k + B[2]]], [A, hs[k + A[2]]]]) v(Pw, a + c[0] * s, y, b + c[1] * s, 0, ID.concrete, su, .8, 0, dx, 0, dz, 0); }
      }
      const same = hs[k] === hs[k + 1] && hs[k] === hs[k + 2] && hs[k] === hs[k + 3];
      let cliff = 0; if (s === 1) cliff = act(a, b) || act(a + 1, b) || act(a, b + 1) || act(a + 1, b + 1);
      gm[z * N + x] = same && !cliff ? hs[k] : -1;
    }
    for (let z = 0; z < N; z++) for (let x = 0; x < N;) {
      const m = gm[z * N + x]; if (!m) { x++; continue; } let wd = 1, ht = 1;
      if (m > 0) { while (x + wd < N && gm[z * N + x + wd] === m) wd++; o: for (; z + ht < N; ht++) for (let k = 0; k < wd; k++) if (gm[(z + ht) * N + x + k] !== m) break o; for (let p = 0; p < ht; p++) for (let q = 0; q < wd; q++) gm[(z + p) * N + x + q] = 0; }
      const k = (z * N + x) * 4, a = X0 + x * s, b = Z0 + z * s, C = [[a, b, hs[k]], [a, b + ht * s, hs[k + 3]], [a + wd * s, b + ht * s, hs[k + 2]], [a + wd * s, b, hs[k + 1]]];
      for (const [p, q, h] of C) { const dd = m < 0 && s === 1 && act(p, q); v(Pg, p + (dd ? cx(p, q) : 0), h, q + (dd ? cz(p, q) : 0), 0, 0, 1, 1, 0, 0, 1, 0, 0); }
      x += m > 0 ? wd : 1;
    }
    // ---- water, reaching one cell under its banks so the edge follows the bank
    const wl = new Uint8Array(N * N); let anyW = 0; const lvl = (a, b) => { if (a < 0 || b < 0 || a >= W || b >= D) return 0; const h = HG[b * W + a]; if (h > 12) return 0; for (let y = h + 1; y < h + 9; y++) if (KIND[get(a, y, b)] === 2 && KIND[get(a, y + 1, b)] !== 2) return y; return 0; };
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) { let m = 0; const a = X0 + x * s, b = Z0 + z * s; for (let j = -1; j < 2 && !m; j++) for (let i = -1; i < 2 && !m; i++) m = lvl(a + i * s, b + j * s); if (m) { wl[z * N + x] = m; anyW = 1; } }
    if (anyW) for (let z = 0; z < N; z++) for (let x = 0; x < N;) {
      const m = wl[z * N + x]; if (!m) { x++; continue; } let wd = 1, ht = 1; while (x + wd < N && wl[z * N + x + wd] === m) wd++; o: for (; z + ht < N; ht++) for (let k = 0; k < wd; k++) if (wl[(z + ht) * N + x + k] !== m) break o; for (let p = 0; p < ht; p++) for (let q = 0; q < wd; q++) wl[(z + p) * N + x + q] = 0;
      const a = X0 + x * s, b = Z0 + z * s; for (const [p, q] of [[a, b], [a, b + ht * s], [a + wd * s, b + ht * s], [a + wd * s, b]]) v(Pa, p, m + .72, q, 0, ID.water, 1, 1, 0, 0, 1, 0, 0); x += wd;
    }
    const tot = P.reduce((a, p) => a + p.n, 0) * 16, res = new Uint8Array(tot); let o = 0; for (const p of P) { res.set(p.u.subarray(0, p.n * 16), o); o += p.n * 16; }
    return { data: res, no: Pw.n >> 2, ng: Pg.n >> 2, nc: Pc.n >> 2, nw: Pa.n >> 2, top: ymax + 4 };
  } };
}
