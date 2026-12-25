// Unpacks the two downloads: heights and distances were stored as differences and byte planes, trees as one record each.
function decodeWorld(raw, meta, x2, m2) {
  const { W, D, H, names } = meta, N = W * D, CX = W >> 4, CZ = D >> 4, id = n => names.indexOf(n); let o = CX * CZ * 4;
  const hdr = new Uint32Array(raw.slice(0, o).buffer), lo = raw.subarray(o, o += N), hi = raw.subarray(o, o += N), S = raw.slice(o, o += N), HG = new Uint8Array(N), HF = new Int8Array(N), up = new Int32Array(W);
  for (let z = 0, k = 0; z < D; z++) { let a = 0; for (let x = 0; x < W; x++, k++) { const v = lo[k] | hi[k] << 8; a += v >> 1 ^ -(v & 1); const h = up[x] += a, g = h + 8 >> 4; HG[k] = g; HF[k] = Math.round((h - g * 16) * 15.875); } }
  // road paint is drawn as fine strips on top, so the painted cells themselves are plain asphalt
  const AW = id('asphalt_w'), AY = id('asphalt_y'), AS = id('asphalt'), plain = v => v === AW || v === AY ? AS : v; for (let k = 0; k < N; k++) S[k] = plain(S[k]);
  const X = {}, SZ = m2.sizes; let p = 0; const part = {}; for (const k in SZ) { part[k] = x2.subarray(p, p + SZ[k]); p += SZ[k] + (-SZ[k] & 3); }
  const own = b => b.slice(), u16 = b => new Uint16Array(own(b).buffer), M = (W + 1) * (D + 1), zip = (b, n, t) => { const r = new t(n * 2), q = new Uint8Array(r.buffer); for (let i = 0; i < n; i++) { q[i * 2] = b[i]; q[i * 2 + 1] = b[n + i]; } return r; };
  if (part.rib) X.rib = u16(part.rib); X.disp = new Int8Array(zip(part.disp, M, Uint8Array).buffer); X.eid = new Uint16Array(zip(part.eid, N, Uint8Array).buffer); X.sdf = zip(part.sdf, N, Uint8Array); for (const k of ['fac', 'line', 'curb']) X[k] = u16(part[k]); for (const k of ['tree', 'furn', 'quad', 'wall', 'door', 'room']) X[k] = own(part[k]); X.roof = { }; // no curved roofs here
  // trees grow into blocks: leaves first, so walls and bridges replace them
  const n0 = meta.runs, R = [0, 1, 2, 3].map(i => raw.subarray(o + i * n0, o + (i + 1) * n0)), cell = new Uint8Array(N), K = [], LV = [id('leaf_dark'), id('leaf_mid'), id('leaf_light')], TK = id('trunk'), TT = id('trunk_thin');
  { let q = 0; for (let k = 0; k < CX * CZ; k++) { const bx = k % CX * 16, bz = (k / CX | 0) * 16; for (const e = q + hdr[k]; q < e; q++) { const w = (bz + (R[0][q] >> 4)) * W + bx + (R[0][q] & 15); if (R[1][q] - HG[w] < 26) cell[w] = 1; } } }
  const cnt = new Uint32Array(CX * CZ), dv = new DataView(X.tree.buffer), add = (x, z, y, n, i) => { if (n < 1) return; const k = (z >> 4) * CX + (x >> 4); K.push(k, (z & 15) << 4 | x & 15, y, n, i); cnt[k]++; };
  for (let i = 0; i < X.tree.length; i += 8) { const x = dv.getUint16(i, true) / 16, z = dv.getUint16(i + 2, true) / 16, r = X.tree[i + 4] / 30, h = X.tree[i + 5], c = X.tree[i + 6] / 20, k = X.tree[i + 7], xi = x | 0, zi = z | 0, y = HG[zi * W + xi] + 1, q = Math.ceil(r), l = LV[k < 3 ? k : 1];
    for (let b = Math.max(0, zi - q); b <= Math.min(D - 1, zi + q); b++) for (let a = Math.max(0, xi - q); a <= Math.min(W - 1, xi + q); a++) { const m = 1 - ((a + .5 - x) ** 2 + (b + .5 - z) ** 2) / (r + .3) ** 2, w = b * W + a; if (m <= 0 || cell[w]) continue; const s = Math.sqrt(m), t = Math.round(y + h + c * .9 + s * c * .75), u = Math.max(Math.round(y + h + c * .5 - s * c * .55), HG[w] + 1); add(a, b, u, t - u, l); }
    if (!cell[zi * W + xi]) add(xi, zi, y, h + 1, r < 3 ? TT : TK); }
  const off = new Uint32Array(CX * CZ + 1); for (let k = 0; k < CX * CZ; k++) off[k + 1] = off[k] + hdr[k] + cnt[k]; const runs = new Uint8Array(off[CX * CZ] * 4), at = off.slice(); for (let i = 0; i < K.length; i += 5) { const p = at[K[i]]++ * 4; runs[p] = K[i + 1]; runs[p + 1] = K[i + 2]; runs[p + 2] = K[i + 3]; runs[p + 3] = K[i + 4]; }
  { let q = 0; for (let k = 0; k < CX * CZ; k++) for (let e = hdr[k], p = at[k] * 4; e--; q++) { runs[p++] = R[0][q]; runs[p++] = R[1][q]; runs[p++] = R[2][q]; runs[p++] = plain(R[3][q]); } }
  return [{ HG, HF, S, runs, off }, X];
}
// Shared by the page and its worker: world decoding + chunk meshing.
function makeWorld(raw, meta, x2, m2) {
  const { W, D, H, G, names } = meta, CX = W >> 4, CZ = D >> 4, A = 256;
  const ID = {}; names.forEach((n, i) => ID[n] = i);
  const { HG, HF, S, runs, off } = raw, TILE = 0;
  // 0 air, 1 opaque, 2 water, 3 cut-out cube, 4 plant (crossed quads), 5 thin post. Rooms are 'indoor' cells: air, with their own light.
  const KIND = new Uint8Array(256).fill(1);
  KIND[0] = KIND[ID.indoor] = 0; KIND[ID.water] = 2; KIND[ID.rail] = 3; KIND[ID.reed] = KIND[ID.flower_o] = KIND[ID.flower_r] = 4; KIND[ID.post] = KIND[ID.trunk_thin] = KIND[ID.lamp] = 5;
  const LEAF = new Uint8Array(256), GLASS = new Uint8Array(256), TREE = new Uint8Array(256);
  for (const n of names) { const i = ID[n]; if (n.startsWith('leaf_')) LEAF[i] = TREE[i] = 1; if (n.startsWith('win_') || n === 'town_win' || n === 'red_glass') GLASS[i] = 1; if (/trunk/.test(n)) TREE[i] = 1; }
  // straight walls, facades, curved roofs
  const X = x2, DISP = X.disp, EID = X.eid, ROOF = X.roof, FAC = X.fac, WB = X.wall, wallAt = k => WB ? WB[k >> 3] >> (7 - (k & 7)) & 1 : 0, fh = k => HG[k] + HF[k] / 254;
  const WAT = ID.water, MUD = ID.mud, GHOST = ID.ghost, wetAt = k => S[k] === MUD && HG[k] === 1, was = new Map(); // was: ground as it stood before anybody touched it
  const DECK = new Set(); if (X.deck) { const e = new Uint16Array(X.deck.buffer); for (let i = 0; i < e.length; i += 2) DECK.add(e[i + 1] * W + e[i]); }
  const EXC = new Map(); if (X.exc) { const e = new Uint16Array(X.exc.buffer); for (let i = 0; i < e.length; i += 3) { const k = e[i + 1] * W + e[i]; (EXC.get(k) || EXC.set(k, new Uint8Array(H)).get(k))[e[i + 2]] = 1; } }
  const edits = new Map(), cache = new Map();
  let cap = 600;
  function chunk(cx, cz) {
    if (cx < 0 || cz < 0 || cx >= CX || cz >= CZ) return null;
    const k = cz * CX + cx; let c = cache.get(k);
    if (c) return c;
    c = new Uint8Array(A * H);
    for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
      const w = (cz * 16 + z) * W + cx * 16 + x, h = HG[w], i = z << 4 | x;
      const wl = wallAt(w) ? ID.concrete : ID.dirt; for (let y = 0; y < h; y++) c[y * A + i] = y > h - 6 && wl !== ID.dirt ? wl : y > h - 3 ? ID.dirt : ID.stone;
      c[h * A + i] = S[w]; if (wetAt(w)) for (let y = 2; y < 6; y++) c[y * A + i] = WAT;
    }
    for (let p = off[k] * 4, e = off[k + 1] * 4; p < e; p += 4) {
      const i = runs[p], y0 = runs[p + 1], n = runs[p + 2], id = runs[p + 3];
      for (let y = y0; y < y0 + n; y++) c[y * A + i] = id;
    }
    const ed = edits.get(k); if (ed) for (const [i, id] of ed) c[i] = id;
    if (cache.size > cap) { let n = cap >> 2; for (const q of cache.keys()) { cache.delete(q); if (!--n) break; } }
    lk = -1; cache.set(k, c); return c;
  }
  const pc = new Map(); // the untouched world, used to judge what a building stood on
  function orig(x, y, z) {
    const k = (z >> 4) * CX + (x >> 4); let c = pc.get(k); if (!c) { c = new Uint8Array(A * H); for (let p = off[k] * 4, e = off[k + 1] * 4; p < e; p += 4) for (let q = runs[p + 1]; q < runs[p + 1] + runs[p + 2]; q++) c[q * A + runs[p]] = runs[p + 3]; if (pc.size > 60) pc.clear(); pc.set(k, c); } return c[y * A + ((z & 15) << 4 | x & 15)];
  }
  let lk = -1, lc = null;
  function get(x, y, z) {
    if (x < 0 || z < 0 || x >= W || z >= D || y >= H) return 0;
    if (y < 0) return ID.stone;
    const k = (z >> 4) * CX + (x >> 4);
    if (k !== lk) { lc = chunk(x >> 4, z >> 4); lk = k; }
    return lc[y * A + ((z & 15) << 4 | x & 15)];
  }
  // highest opaque block per column: used for sky light and sun shadows
  const T = new Uint8Array(W * D);
  function tops() {
    T.set(HG);
    for (let k = 0; k < CX * CZ; k++) {
      const bx = (k % CX) * 16, bz = (k / CX | 0) * 16;
      for (let p = off[k] * 4, e = off[k + 1] * 4; p < e; p += 4) if (KIND[runs[p + 3]] === 1) {
        const i = runs[p], w = (bz + (i >> 4)) * W + bx + (i & 15), t = runs[p + 1] + runs[p + 2] - 1;
        if (t > T[w]) T[w] = t;
      }
    }
  }
  tops();
  function put(x, y, z, id) {
    const k = (z >> 4) * CX + (x >> 4), i = y * A + ((z & 15) << 4 | x & 15);
    let e = edits.get(k); if (!e) edits.set(k, e = new Map());
    e.set(i, id); const c = chunk(x >> 4, z >> 4); c[i] = id; return c;
  }
  const retop = (c, x, z) => { let t = H - 1; const i = (z & 15) << 4 | x & 15; while (t > 0 && KIND[c[t * A + i]] !== 1) t--; T[z * W + x] = t; };
  function set(x, y, z, id) {
    if (x < 0 || z < 0 || x >= W || z >= D || y < 1 || y >= H) return;
    retop(put(x, y, z, id), x, z);
  }
  // list = [x,y,z,id, ...]; ground = [x,z,height,id, ...]
  function apply(list, ground) {
    for (let i = 0; i < ground.length; i += 4) { const x = ground[i], z = ground[i + 1], w = z * W + x; const h0 = HG[w]; if (!was.has(w)) was.set(w, [HG[w], HF[w], S[w]]); HG[w] = ground[i + 2]; HF[w] = 0; S[w] = ground[i + 3]; const c = chunk(x >> 4, z >> 4), q = (z & 15) << 4 | x & 15, e = edits.get((z >> 4) * CX + (x >> 4)); for (let y = h0 + 1; y <= HG[w]; y++) e?.delete(y * A + q); for (let y = HG[w] + 1; y <= h0; y++) { c[y * A + q] = 0; e?.delete(y * A + q); } c[HG[w] * A + q] = S[w]; for (let y = 0; y < HG[w]; y++) c[y * A + q] = y > HG[w] - 3 ? ID.dirt : ID.stone; retop(c, x, z); }
    const seen = new Set(); for (let i = 0; i < list.length; i += 4) { put(list[i], list[i + 1], list[i + 2], list[i + 3]); seen.add(list[i + 2] * W + list[i]); }
    for (const k of seen) { const x = k % W, z = k / W | 0; retop(chunk(x >> 4, z >> 4), x, z); }
    lk = -1;
  }
  function restore() { for (const [k, v] of was) { HG[k] = v[0]; HF[k] = v[1]; S[k] = v[2]; } was.clear(); edits.clear(); cache.clear(); lk = -1; tops(); }
  return { W, D, H, G, ID, KIND, LEAF, GLASS, TREE, HG, HF, fh, wallAt, DECK, S, hg0: k => was.has(k) ? was.get(k)[0] : HG[k], T, X, GHOST, DISP, EID, ROOF, FAC, EXC, orig, chunk, get, set, apply, restore, edits, cache, setCap: n => cap = n, runs, off, CX, CZ };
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
        for (let y = 0, e = Math.max(T[wz * W + wx], w.HG[wz * W + wx] + 4, 6) + 6; y < H && y < e; y++) { const v = c[y * 256 + i]; if (v && v !== GH) { grid[gi(x, y, z)] = v; if (y > ymax) ymax = y; } }
      }
    } else {
      const half = s * s * s / 2, third = s * s * s / 3;
      for (let z = -1; z <= N; z++) for (let x = -1; x <= N; x++) { const bx = X0 + x * s, bz = Z0 + z * s; if (bx < 0 || bz < 0 || bx >= W || bz >= D) continue; let hi = 5, lo = 255; for (let q = 0; q < s; q++) for (let p = 0; p < s; p++) { const k = (bz + q) * W + bx + p; if (T[k] > hi) hi = T[k]; if (w.HG[k] < lo) lo = w.HG[k]; } hi = Math.min(HN - 1, (hi + 1) / s | 0); lo = Math.max(0, (lo / s | 0) - 1); for (let y = 0; y < lo; y++) grid[gi(x, y, z)] = ID.stone;
       for (let y = lo; y <= hi; y++) {
        let n = 0, lf = 0, wt = 0, id = 0, alt = 0, low = 0;
        for (let yy = s - 1; yy >= 0; yy--) for (let zz = 0; zz < s; zz++) for (let xx = 0; xx < s; xx++) {
          const v = get(bx + xx, y * s + yy, bz + zz), k = v === GH ? (y * s + yy > 1 && y * s + yy < 6 && w.HG[(bz + zz) * W + bx + xx] === 1 ? 2 : 0) : KC[v]; // the hull of a moored ship still floats in water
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
        if (T[iz * W + ix] >= py && (s > 1 ? k > 0 : KIND[(gv = get(ix, py | 0, iz))] === 1 && !GLASS[gv])) { v = 0; break; }
      }
      return sunC[i] = v;
    }
    function sky(x, y, z, i) {
      let v = skyC[i]; if (v !== 255) return v;
      const wx = X0 + ((x + .5) * s | 0), wz = Z0 + ((z + .5) * s | 0), wy = (y + .5) * s; let n = 0;
      const t = (a, b) => { const q = wx + a, r = wz + b; return q < 0 || r < 0 || q >= W || r >= D || T[r * W + q] < wy ? 1 : 0; };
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
