// Realistic style, shared by the page and its worker: straight walls, smooth ground, facades.
// Vertex = 16 bytes: int16 x,y,z (1/256 m), facade no. | uint8 block id, sun, sky, spare | int8 normal xyz, flags (1 indoor, 2 inner side)
function makeReal(w, meta, SUN) {
  const { H, ID, KIND, T, HG, fh, wallAt, S, DISP, EID, GLASS, TREE, get, has, k: k_, lampB, LMP, DK, sloped, deckH } = w, IN = ID.indoor; let FAC, NF, fdx, fdz;
  const DADO = new Uint8Array(256); for (const n of ['wall_mint', 'wall_sand', 'wall_blue']) DADO[ID[n]] = 1; const FAM = new Uint8Array(256).fill(ID.wall_mint); FAM[ID.floor_wood] = FAM[ID.floor_carpet] = ID.wall_sand; FAM[ID.floor_gym] = ID.wall_blue; // painted lower wall, by floor
  const INP = new Uint8Array(256); for (const n in ID) if (!/^(hangar|win_|town_win|rubble|red_glass|indoor|floor_|stair)/.test(n)) INP[ID[n]] = 1; // rooms are plastered inside
  const SOLID = new Uint8Array(256); for (let i = 1; i < 256; i++) SOLID[i] = KIND[i] === 1 && !TREE[i] && i !== ID.stair && i !== ID.ghost ? 1 : 0;
  // directions of the facades of one pack
  function facades(x, z) { const P = w.pack(x, z); if (!P) { FAC = []; NF = 0; return; } if (!P.fd) { const F = P.fac, n = F.length / 18 | 0, a = new Float32Array(n), b = new Float32Array(n); for (let i = 0; i < n; i++) { const p = i * 18, u = F[p + 2] - F[p], v = F[p + 3] - F[p + 1], l = Math.hypot(u, v) || 1; a[i] = u / l; b[i] = v / l; } P.fd = [a, b, n]; } FAC = P.fac; [fdx, fdz, NF] = P.fd; }
  const edge = (x, z) => ((x & 511) === 0 || (z & 511) === 0) && !has(x, z), cx = (x, z) => edge(x, z) ? 0 : DISP[k_(x, z) * 2] / 64, cz = (x, z) => edge(x, z) ? 0 : DISP[k_(x, z) * 2 + 1] / 64;
  const soft = id => id === ID.dirt || id === ID.rubble || id === ID.mud;
  const TOPS = new Uint8Array(256); for (const n of ['grass', 'drygrass', 'asphalt', 'asphalt_w', 'concrete', 'brickpave', 'tilepave', 'paver', 'grasspave', 'road_red', 'deck_road', 'bush']) TOPS[ID[n]] = 1;
  // ---- ground height at a grid corner as seen from the cell (px,pz)
  function hc(x, z, px, pz) {
    const k0 = k_(px, pz), H0 = HG[k0], h0 = fh(k0); if (SOLID[get(px, H0 + 1, pz)]) return H0 + 1;
    let s = 0, n = 0;
    for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) {
      const a = x + i, b = z + j; if (!has(a, b)) continue; const k = k_(a, b), h = fh(k), df = Math.abs(h - h0);
      if (df > (H0 === HG[k] || !wallAt(k) && !wallAt(k0) ? 1.001 : .55) && !(df < 4 && soft(S[k]) && soft(S[k0]))) continue; if (HG[k] !== H0 && SOLID[get(a, HG[k] + 1, b)]) continue; s += h; n++;
    }
    return s / n + 1;
  }
  function trace(px, py, pz, n0) {
    const dx = SUN[0], dy = SUN[1], dz = SUN[2];
    for (let k = 0; k < 64; k++) { px += dx; py += dy; pz += dz; if (py >= H) return 1; const ix = Math.floor(px), iz = Math.floor(pz); if (n0 === 2) { const v = get(ix, py | 0, iz); if (GLASS[v]) n0 = 0; else if (v === 0) return 0; } if (T[k_(ix, iz)] >= py) { const v = get(ix, py | 0, iz); if (KIND[v] === 1 && !GLASS[v]) return 0; } }
    return 1;
  }
  const at = (x, z, y) => T[k_(x, z)] < y ? 1 : 0;
  const sky = (x, y, z) => .42 + .58 * (3 * at(x, z, y) + at(x + 3, z, y) + at(x - 3, z, y) + at(x, z + 3, y) + at(x, z - 3, y) + at(x + 7, z, y) + at(x - 7, z, y) + at(x, z + 7, y) + at(x, z - 7, y)) / 11;
  // ---- light arriving on the ground, one texel per metre: sun, sky, lamps, indoor
  function ground(x0, z0, w0, d0) {
    const o = new Uint8Array(w0 * d0 * 4);
    for (let z = 0; z < d0; z++) for (let x = 0; x < w0; x++) {
      const a = x0 + x, b = z0 + z, k = k_(a, b), y = HG[k] + 1, i = (z * w0 + x) * 4, v = get(a, y, b), inn = v === IN;
      o[i] = trace(a + .5, y + .3, b + .5, 0) * 255; o[i + 1] = sky(a + .5, y + .2, b + .5) * 255; o[i + 3] = inn ? 255 : 0;
      const ls = lampB.get(w.lk(a, b)); if (ls) { let m = 0; for (const l of ls) { const q = Math.hypot(a - l[0], y - l[1], b - l[2]); if (q < 15) m = Math.max(m, Math.pow(1 - q / 15, 1.5)); } o[i + 2] = m * 255; }
    }
    return o;
  }
  // shared corner heights, for normals, grass, cars and feet
  // two copies of the height, wrapped at 128 m and half a turn apart, so that half floats are fine enough on the highest hill
  function heights(x0, z0, w0, d0) {
    const o = new Float32Array(w0 * d0 * 2);
    for (let z = 0; z < d0; z++) for (let x = 0; x < w0; x++) { let s = 0, n = 0; const a = x0 + x, b = z0 + z, in_ = (a & 511) && (b & 511); for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { if (!in_ && !has(a + i, b + j)) continue; s += fh(k_(a + i, b + j)); n++; } const h = s / (n || 1) + 1, k = (z * w0 + x) * 2; o[k] = h % 128; o[k + 1] = (h + 64) % 128; }
    return o;
  }
  // ---- buffers
  let ab = new ArrayBuffer(1 << 21), B16 = new Int16Array(ab), B8 = new Uint8Array(ab), I8 = new Int8Array(ab);
  const P = [0, 1, 2, 3].map(() => ({ ab: new ArrayBuffer(1 << 18), n: 0 })); P.forEach(p => { p.i = new Int16Array(p.ab); p.u = new Uint8Array(p.ab); });
  let X0, Y0, Z0;
  function v(p, x, y, z, f, id, su, sk, la, nx, ny, nz, fl) {
    if (p.n * 16 + 64 > p.ab.byteLength) { const q = new ArrayBuffer(p.ab.byteLength * 2); new Uint8Array(q).set(p.u); p.ab = q; p.i = new Int16Array(q); p.u = new Uint8Array(q); }
    const k = p.n * 8, u = p.n * 16 + 8; p.i[k] = Math.round((x - X0) * 256); p.i[k + 1] = Math.round((y - Y0) * 160); p.i[k + 2] = Math.round((z - Z0) * 256); p.i[k + 3] = f;
    p.u[u] = id; p.u[u + 1] = su * 255; p.u[u + 2] = sk * 255; p.u[u + 3] = la * 255; p.u[u + 4] = nx * 127; p.u[u + 5] = ny * 127; p.u[u + 6] = nz * 127; p.u[u + 7] = fl; p.n++;
  }
  const nb4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  return { ground, heights, hc, trace, sky, mesh(s, x_, z_, open) {
    X0 = x_; Z0 = z_; const n = 16 * s, Q = n + 2; for (const p of P) p.n = 0;
    // local solidity: 0 empty, else block id; 255 = below ground, 254 = closed room
    facades(X0, Z0); let low = 99999, high = 6; for (let z = -1; z <= n; z++) for (let x = -1; x <= n; x++) { if (!has(X0 + x, Z0 + z)) continue; const k = k_(X0 + x, Z0 + z); if (HG[k] < low) low = HG[k]; if (T[k] > high) high = T[k]; if (HG[k] > high) high = HG[k]; }
    if (low > 9999) low = 0; Y0 = Math.max(0, low - 3); const HN = high + 8 - Y0, g = new Uint8Array(Q * Q * HN), gi = (x, y, z) => ((y - Y0) * Q + z + 1) * Q + x + 1; let ymax = 1; const top = new Uint16Array(Q * Q), hang = [], CLT = ID.ceil_light; let ylow = 9999;
    for (let z = -1; z <= n; z++) for (let x = -1; x <= n; x++) {
      const a = X0 + x, b = Z0 + z, c = w.chunk(a >> 4, b >> 4); if (!c) continue;
      const i = (b & 15) << 4 | a & 15, k = k_(a, b), h = HG[k], o = c.y0; let t = h; if (h < ylow) ylow = h;
      for (let y = Y0; y <= h; y++) g[gi(x, y, z)] = 255;
      const lim = Math.min(Y0 + HN - 1, c.h + o - 1, Math.max(T[k] + 1, h + 3));
      for (let y = h + 1; y <= lim; y++) { const id = c[(y - o) * 256 + i]; if (id === CLT && KIND[get(a, y + 1, b)] === 1 && get(a, y + 1, b) !== CLT && (get(a + 1, y, b) === IN || get(a - 1, y, b) === IN || get(a, y, b + 1) === IN || get(a, y, b - 1) === IN)) { if (open) { if (x >= 0 && z >= 0 && x < n && z < n) hang.push([a, y, b]); } else g[gi(x, y, z)] = 254; t = y; continue; } if (SOLID[id]) { g[gi(x, y, z)] = DADO[id] ? ID.wall_in : id; t = y; } else if (id === IN && !open) { g[gi(x, y, z)] = 254; t = y; } }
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
    const DW = ID.deck_wall || 999, lean4 = (x0, z0, x1, z1, a0, a1, b0, b1, id, nx, nz) => { const t = (x, y, z) => trace(x + nx * .7, y, z + nz * .7, 0), k = (x, y, z) => sky(x + nx * .7, y, z + nz * .7); if (TOPS[id]) id = ID.concrete; v(Pw, x0, a0, z0, 0, id, t(x0, a0 + .3, z0), k(x0, a0 + .3, z0), 0, nx, 0, nz, 0); v(Pw, x1, a1, z1, 0, id, t(x1, a1 + .3, z1), k(x1, a1 + .3, z1), 0, nx, 0, nz, 0); v(Pw, x1, b1, z1, 0, id, t(x1, b1 - .2, z1), k(x1, b1 - .2, z1), 0, nx, 0, nz, 0); v(Pw, x0, b0, z0, 0, id, t(x0, b0 - .2, z0), k(x0, b0 - .2, z0), 0, nx, 0, nz, 0); }; // side of a sloping deck
    // ---- vertical faces
    for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) {
      const a = X0 + x, b = Z0 + z, ci = k_(a, b), h = HG[ci], t = top[(z + 1) * Q + x + 1];
      if (t > h) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], na = a + dx, nz_ = b + dz, st = dx + dz * Q; let y = h + 1;
        while (y <= t) {
          let i = gi(x, y, z), id = g[i]; if (!id || g[i + st]) { y++; continue; }
          // corners, ordered so that the face looks outwards
          const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b];
          const x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]); let tx = x1 - x0, tz = z1 - z0; const L = Math.hypot(tx, tz); if (L < .02) { y++; continue; } tx /= L; tz /= L;
          const inner = open && get(na, y, nz_) === IN ? 3 : 0;
          let f = 0, e = EID[ci];
          if (e && (id !== 254 || s > 1)) { let bd = .55; for (let k = e - 2; k <= e; k++) { if (k < 0 || k >= NF || k !== e - 1 && Math.abs(FAC[k * 18] - FAC[(e - 1) * 18 + 2]) + Math.abs(FAC[k * 18 + 1] - FAC[(e - 1) * 18 + 3]) > .19 && Math.abs(FAC[k * 18 + 2] - FAC[(e - 1) * 18]) + Math.abs(FAC[k * 18 + 3] - FAC[(e - 1) * 18 + 1]) > .19) continue; const c = Math.abs(fdx[k] * tx + fdz[k] * tz) + (k === e - 1 ? .02 : 0); if (c > bd) { bd = c; f = k + 1; } } }
          const p = (f - 1) * 18, fy0 = f ? FAC[p + 4] : 0, fy1 = f ? fy0 + FAC[p + 5] : 0; const isF = yy => f && yy >= fy0 && yy < fy1 && g[gi(x, yy, z)] !== ID.rubble;
          const F0 = isF(y); let y1 = y + 1;
          const lim = (s === 1 && !F0) ? 6 : 99;
          for (; y1 <= t && y1 - y < lim; y1++) { const j = gi(x, y1, z); if (!g[j] || g[j + st]) break; if (isF(y1) !== F0) break; if (!F0 && g[j] !== id) break; if (open && (get(na, y1, nz_) === IN) !== !!inner) break; if (F0 && s === 1 && (g[j] === 254) !== (id === 254)) break; }
          let ya = y; if (y === h + 1 && !inner && (!has(na, nz_) || fh(k_(na, nz_)) > h - .8)) ya = y - 1;
          if (inner) { let q = y; while (q > y - 7 && get(na, q - 1, nz_) === IN) q--; fam = q < y && !F0 ? ID.wall_in : FAM[q - 1 <= HG[k_(na, nz_)] ? S[k_(na, nz_)] : get(na, q - 1, nz_)]; }
          const nx = -tz, nz = tx, fid = F0 ? f : 0, yt = y1;
          if (bucket && fid && Math.abs(((x0 + x1) / 2 - FAC[p]) * fdz[f - 1] - ((z0 + z1) / 2 - FAC[p + 1]) * fdx[f - 1]) < .7) { const k = (fid * 2048 + ya) * 2048 + y1, u = (xx, zz) => (xx - FAC[p]) * fdx[f - 1] + (zz - FAC[p + 1]) * fdz[f - 1]; const u0 = u(x0, z0), u1 = u(x1, z1); let r = bucket.get(k); if (!r) bucket.set(k, r = { a: 1e9, b: -1e9, l: 0, q: [], fid, ya, y1, id, nx, nz }); r.a = Math.min(r.a, u0, u1); r.b = Math.max(r.b, u0, u1); r.l += Math.abs(u1 - u0); r.q.push([x0, z0, x1, z1]); }
          else if (sloped(ci) && y > h + 1) { let yt_ = yt - 1; while (g[gi(x, yt_ + 1, z)] && get(a, yt_ + 1, b) !== DW) yt_++; if (get(a, yt_, b) === DW) yt_--; const o0 = deckH(cA[0], cA[1], yt_) - yt_ - 1, o1 = deckH(cA[2], cA[3], yt_) - yt_ - 1, bb = s => ya + s; lean4(x0, z0, x1, z1, bb(o0), bb(o1), yt + o0, yt + o1, id, nx, nz); }
          else wall(x0, z0, x1, z1, ya, yt, fid, id === 254 ? IN : id, nx, nz, inner, 0);
          y = y1;
        }
      }
      // cliffs between ground cells
      const y0 = h + 1;
      if (s === 1) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], na = a + dx, nc = b + dz; if (!has(na, nc)) continue; const nk = k_(na, nc), hn = fh(nk), hq = fh(ci); if (hn >= hq - .02) continue;
        const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b];
        const t0 = hc(cA[0], cA[1], a, b), t1 = hc(cA[2], cA[3], a, b), b0 = hc(cA[0], cA[1], na, nc), b1 = hc(cA[2], cA[3], na, nc); if (t0 - b0 < .01 && t1 - b1 < .01) continue;
        const x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]), L = Math.hypot(x1 - x0, z1 - z0) || 1, nx = -(z1 - z0) / L, nz = (x1 - x0) / L;
        const id = soft(S[ci]) || hq - hn < 1.6 && !wallAt(ci) && !SOLID[get(a, y0, b)] ? ID.dirt : ID.concrete, k = (x, y, z) => sky(x + nx * .7, y, z + nz * .7), l = (x, y, z) => trace(x + nx * .7, y, z + nz * .7, 0);
        const e0 = l(x0, b0 + .3, z0), e1 = l(x1, b1 + .3, z1), f0 = l(x0, t0, z0), f1 = l(x1, t1, z1);
        if (hq - hn > 1.5 && SOLID[get(na, y0, nc)]) { const j = .92, o = .8, kk = sky(x0 - nx, t0 + .4, z0 - nz), su = trace(x0 - nx * .6, t0 + .1, z0 - nz * .6, 0), q_ = (x, y, z, d) => v(Pw, x + nx * d, y - .03, z + nz * d, 0, ID.concrete, su, kk, 0, 0, 1, 0, 0); q_(x0, t0, z0, -o); q_(x0, t0, z0, j); q_(x1, t1, z1, j); q_(x1, t1, z1, -o); } // ground carries on under a wall that starts at this level
        v(Pw, x0, b0 - .1, z0, 0, id, e0, k(x0, b0, z0) * .8, 0, nx, 0, nz, 0); v(Pw, x1, b1 - .1, z1, 0, id, e1, k(x1, b1, z1) * .8, 0, nx, 0, nz, 0); v(Pw, x1, t1, z1, 0, id, f1, k(x1, t1, z1), 0, nx, 0, nz, 0); v(Pw, x0, t0, z0, 0, id, f0, k(x0, t0, z0), 0, nx, 0, nz, 0);
      }
      if (s === 1 && !LMP.has(ci)) { const c = w.chunk(a >> 4, b >> 4), i = (b & 15) << 4 | a & 15, o = c.y0 * 256 - i; for (let y = h + 1; y < h + 12; y++) if (c[y * 256 - o] === ID.post) { let y1 = y + 1; while (c[y1 * 256 - o] === ID.post) y1++; const r = .05, X = a + .5, Z = b + .5; for (const [x0, z0, x1, z1, nx, nz] of [[r, r, r, -r, 1, 0], [-r, -r, -r, r, -1, 0], [-r, r, r, r, 0, 1], [r, -r, -r, -r, 0, -1]]) wall(X + x0, Z + z0, X + x1, Z + z1, y, y1, 0, ID.steel_dark, nx, nz, 0, 0); y = y1; } }
      // railings
      if (s < 3 && t >= 0) { const c = w.chunk(a >> 4, b >> 4), i = (b & 15) << 4 | a & 15, o = c.y0 * 256 - i; for (let y = h + 1; y <= T[ci] + 3; y++) if (c[y * 256 - o] === ID.rail && y === h + 1 && !EID[ci]) { // a fence on the ground: one thin panel from cell to cell, corners eased
        const isR = (p, q) => { const k = k_(a + p, b + q); return has(a + p, b + q) && Math.abs(HG[k] - h) < 2 && get(a + p, HG[k] + 1, b + q) === ID.rail; }, ce = (p, q) => { let sx = 0, sz = 0, m = 0; for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) { const u = a + p + i, w_ = b + q + j; if (!isR(p + i, q + j)) continue; const g_ = i || j ? 1 : 2; sx += (u + .5) * g_; sz += (w_ + .5) * g_; m += g_; } return [sx / m, sz / m]; };
        for (const [p, q] of [[1, 0], [0, 1], [1, 1], [-1, 1]]) { if (!isR(p, q) || (p && q && (isR(p, 0) || isR(0, q)))) continue; const [x0, z0] = ce(0, 0), [x1, z1] = ce(p, q), y0 = fh(ci) + 1, y1 = fh(k_(a + p, b + q)) + 1, L = Math.hypot(x1 - x0, z1 - z0) || 1, nx = -(z1 - z0) / L, nz = (x1 - x0) / L; v(Pc, x0, y0, z0, 0, ID.rail, 1, .9, 0, nx, 0, nz, 0); v(Pc, x1, y1, z1, 0, ID.rail, 1, .9, 0, nx, 0, nz, 0); v(Pc, x1, y1 + 1.05, z1, 0, ID.rail, 1, .9, 1, nx, 0, nz, 0); v(Pc, x0, y0 + 1.05, z0, 0, ID.rail, 1, .9, 1, nx, 0, nz, 0); }
      } else if (c[y * 256 - o] === ID.rail) for (let q = 0; q < 4; q++) {
        const [dx, dz] = nb4[q], nk = get(a + dx, y, b + dz); if (nk === ID.rail || KIND[nk] === 1) continue; const inn2 = nk === IN; if (inn2 && !open) continue;
        const cA = q === 0 ? [a + 1, b + 1, a + 1, b] : q === 1 ? [a, b, a, b + 1] : q === 2 ? [a, b + 1, a + 1, b + 1] : [a + 1, b, a, b], x0 = cA[0] + cx(cA[0], cA[1]), z0 = cA[1] + cz(cA[0], cA[1]), x1 = cA[2] + cx(cA[2], cA[3]), z1 = cA[3] + cz(cA[2], cA[3]), yb = y === h + 1 ? Math.min(hc(cA[0], cA[1], a, b), y) : y;
        v(Pc, x0, yb, z0, 0, ID.rail, 1, .9, 0, dx, 0, dz, 0); v(Pc, x1, yb, z1, 0, ID.rail, 1, .9, 0, dx, 0, dz, 0); v(Pc, x1, yb + 1.05, z1, 0, ID.rail, 1, .9, 1, dx, 0, dz, 0); v(Pc, x0, yb + 1.05, z0, 0, ID.rail, 1, .9, 1, dx, 0, dz, 0);
      } }
    }
    if (bucket) for (const r of bucket.values()) {
      const p = (r.fid - 1) * 18, ax = FAC[p], az = FAC[p + 1], dx = fdx[r.fid - 1], dz = fdz[r.fid - 1];
      if (r.b - r.a < r.l + 1.2) { let a = r.a, b = r.b; if (dx * r.nz - dz * r.nx < 0) [a, b] = [b, a]; wall(ax + dx * a, az + dz * a, ax + dx * b, az + dz * b, r.ya, r.y1, r.fid, r.id, r.nx, r.nz, 0, 0); }
      else for (const q of r.q) wall(...q, r.ya, r.y1, r.fid, r.id, r.nx, r.nz, 0, 0);
    }
    // ---- horizontal faces
    const mask = new Int32Array(n * n), zero = (a, b) => { const k = k_(a, b) * 2; return !DISP[k] && !DISP[k + 1]; };
    for (let y = Math.max(Y0 + 1, ylow); y <= ymax; y++) for (let up = 1; up >= 0; up--) {
      let any = 0; mask.fill(0);
      for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) {
        const t = top[(z + 1) * Q + x + 1]; if (y > t) continue; const i = gi(x, y, z); let id = g[i]; if (!id || id >= 254) continue; if (up && id === ID.ceil_light) id = g[i + 1] && g[i + 1] < 254 && g[i + 1] !== id ? g[i + 1] : g[i - 1] && g[i - 1] < 254 && g[i - 1] !== id ? g[i - 1] : g[i + Q] < 254 && g[i + Q] || ID.floor_terrazzo; const j = i + (up ? Q * Q : -Q * Q); if (g[j]) continue;
        const a = X0 + x, b = Z0 + z; if (!up && TOPS[id]) id = ID.concrete;
        const inn = open && get(a, up ? y + 1 : y - 1, b) === IN;
        const flat = zero(a, b) && zero(a + 1, b) && zero(a, b + 1) && zero(a + 1, b + 1); let ao = 0;
        if (inn) for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (g[j + p + q * Q]) ao = 1;
        const sl = y > HG[k_(a, b)] + 1 && sloped(k_(a, b)); mask[z * n + x] = flat && !ao && !sl ? id + (inn ? 256 : 0) : -(id + (inn ? 256 : 0) + (sl ? 512 : 0)); any = 1;
      }
      if (!any) continue;
      for (let z = 0; z < n; z++) for (let x = 0; x < n;) {
        const key = mask[z * n + x]; if (!key) { x++; continue; } let wd = 1, ht = 1; const lim = s === 1 ? 8 : 99;
        if (key > 0) { while (x + wd < n && wd < lim && mask[z * n + x + wd] === key) wd++; o: for (; z + ht < n && ht < lim; ht++) for (let k = 0; k < wd; k++) if (mask[(z + ht) * n + x + k] !== key) break o; }
        for (let p = 0; p < ht; p++) for (let q = 0; q < wd; q++) mask[(z + p) * n + x + q] = 0;
        const K = Math.abs(key), id = K & 255, inn = K >> 8 & 1, sl = K >> 9, yy = y + (up ? 1 : 0), ny = up ? 1 : -1, j0 = gi(x, y, z) + (up ? Q * Q : -Q * Q);
        for (const [p, q] of up ? [[0, 0], [0, 1], [1, 1], [1, 0]] : [[0, 0], [1, 0], [1, 1], [0, 1]]) {
          const a = X0 + x + p * wd, b = Z0 + z + q * ht, xx = a + cx(a, b) + (p ? .006 : -.006), zz = b + cz(a, b) + (q ? .006 : -.006); let su, sk, yv = yy; if (sl) { let t = y; while (g[gi(x, t + 1, z)] && get(X0 + x, t + 1, Z0 + z) !== DW) t++; if (get(X0 + x, t, Z0 + z) === DW) t--; yv += deckH(a, b, t) - t - 1; }
          if (inn) { const e = p * wd, f = q * ht, i = (yo, xo) => g[j0 + (f + yo) * Q + e + xo]; const c = (i(-1, -1) ? 1 : 0) + (i(-1, 0) ? 1 : 0) + (i(0, -1) ? 1 : 0) + (i(0, 0) ? 1 : 0); sk = 1 - c * .17; su = up ? trace(xx + (p ? -.3 : .3), yy + .3, zz + (q ? -.3 : .3), 2) : 0; }
          else { su = up ? trace(xx, yy + .45, zz, 0) : 0; sk = sky(xx, yy + .2, zz) * (up ? 1 : .8); }
          v(Pw, xx, yv, zz, 0, id, su, sk, 0, 0, ny, 0, inn);
        }
        x += wd;
      }
    }
    // ---- ground. corners move onto the exact outline only where something rises or drops there; every cell sharing the corner agrees
    const act = (p, q) => { let h = -1; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { const x = p + i, z = q + j; if (!has(x, z)) continue; const k = k_(x, z); if (h < 0) h = HG[k]; else if (HG[k] !== h) return 1; if (SOLID[get(x, HG[k] + 1, z)]) return 1; } return 0; };
    const N = n / s, hs = new Float32Array(N * N * 4), gm = new Int16Array(N * N);
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
      const a = X0 + x * s, b = Z0 + z * s; let cov = 1;
      for (let j = -1; j <= s && cov; j++) for (let i = -1; i <= s; i++) { const p = Math.min(n, x * s + i), q = Math.min(n, z * s + j), hh = HG[k_(X0 + p, Z0 + q)], u = has(X0 + p, Z0 + q) ? g[gi(p, hh + 1, q)] : 1; if (!u) { cov = 0; break; } }
      if (cov) continue; const k = (z * N + x) * 4, e = s - 1;
      hs[k] = hc(a, b, a, b); hs[k + 1] = hc(a + s, b, a + e, b); hs[k + 2] = hc(a + s, b + s, a + e, b + e); hs[k + 3] = hc(a, b + s, a, b + e);
      if (s > 1) { const q = (u, t) => { let m = 0, c = 0; for (let j = -1; j < 1; j++) for (let i = -1; i < 1; i++) { if (!has(u + i, t + j)) continue; m += fh(k_(u + i, t + j)); c++; } return m / (c || 1) + 1; }; hs[k] = q(a, b); hs[k + 1] = q(a + s, b); hs[k + 2] = q(a + s, b + s); hs[k + 3] = q(a, b + s); }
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
    const wl = new Uint8Array(N * N); let anyW = 0; const home = athome(X0, Z0), lvl = (a, b) => { if (!has(a, b)) return 0; const k = k_(a, b), h = HG[k]; if (h === 1 && !home || h > 12 && S[k] !== ID.mud) return 0; for (let y = h + 1; y < h + 9; y++) if (KIND[get(a, y, b)] === 2 && KIND[get(a, y + 1, b)] !== 2) return y; return 0; };
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) { let m = 0; const a = X0 + x * s, b = Z0 + z * s; for (let j = -1; j < 2 && !m; j++) for (let i = -1; i < 2 && !m; i++) m = lvl(a + i * s, b + j * s); if (m) { wl[z * N + x] = m; anyW = 1; } }
    if (anyW) for (let z = 0; z < N; z++) for (let x = 0; x < N;) {
      const m = wl[z * N + x]; if (!m) { x++; continue; } let wd = 1, ht = 1; while (x + wd < N && wl[z * N + x + wd] === m) wd++; o: for (; z + ht < N; ht++) for (let k = 0; k < wd; k++) if (wl[(z + ht) * N + x + k] !== m) break o; for (let p = 0; p < ht; p++) for (let q = 0; q < wd; q++) wl[(z + p) * N + x + q] = 0;
      const a = X0 + x * s, b = Z0 + z * s; for (const [p, q] of [[a, b], [a, b + ht * s], [a + wd * s, b + ht * s], [a + wd * s, b]]) v(Pa, p, m + .72, q, 0, ID.water, 1, 1, 0, 0, 1, 0, 0); x += wd;
    }
    const tot = P.reduce((a, p) => a + p.n, 0) * 16, res = new Uint8Array(tot); let o = 0; for (const p of P) { res.set(p.u.subarray(0, p.n * 16), o); o += p.n * 16; }
    return { data: res, no: Pw.n >> 2, ng: Pg.n >> 2, nc: Pc.n >> 2, nw: Pa.n >> 2, top: ymax + 4, y0: Y0 };
  } };
}
