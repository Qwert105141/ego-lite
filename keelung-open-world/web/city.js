// The city arrives in packs of 512 x 512 m: this keeps the ones around the player and sends the rest away.
const CITY = (() => {
  const Q = PACK, want = new Map(), busy = new Set(); let have = null, world, NX, NZ, oi = 1e9, oj = 1e9, at = [0, 0], n = 0, err = 0, onput = [], ondrop = [];
  const id = (i, j) => i * 1000 + j, fl = Math.floor;
  const unpack = async txt => { const a = JSON.parse(txt), bin = atob(a.slice(1).join('')), gz = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) gz[i] = bin.charCodeAt(i); if (self.DecompressionStream) return [a[0], new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())]; if (!self.fflate) await new Promise((r, j) => document.head.append(Object.assign(document.createElement('script'), { src: 'https://cdn.jsdelivr.net/npm/fflate@0.8.2/umd/index.js', onload: r, onerror: j }))); return [a[0], fflate.gunzipSync(gz)]; };
  function init(w, packs) { world = w; NX = w.W / Q; NZ = w.D / Q; have = new Set(packs.map(p => id(...p))); E.onDec = p => { const k = id(p.i, p.j); busy.delete(k); if (!want.has(k)) return; E.tell({ put: p }); E.addPack(p); n++; for (const f of onput) f(p); }; }
  // the window moves in whole packs, and only when the player is well over the middle line
  function update(x, z) {
    at = [x, z]; const a = x / Q - NX / 2, b = z / Q - NZ / 2, i0 = Math.abs(a - oi) > .64 ? Math.round(a) : oi, j0 = Math.abs(b - oj) > .64 ? Math.round(b) : oj; if (i0 !== oi || j0 !== oj) {
      oi = i0; oj = j0; want.clear(); for (let j = oj; j < oj + NZ; j++) for (let i = oi; i < oi + NX; i++) if (have.has(id(i, j))) want.set(id(i, j), [i, j]);
      for (const p of world.packs()) if (!want.has(id(p.i, p.j))) { for (const f of ondrop) f(p); E.tell({ drp: [p.i, p.j] }); E.dropPack(p.i, p.j); } }
    while (busy.size < 4) { let b = null, m = 1e9; for (const [k, p] of want) { if (busy.has(k) || world.packAt(...p)) continue; const d = Math.hypot((p[0] + .5) * Q - x, (p[1] + .5) * Q - z); if (d < m) { m = d; b = p; } } if (!b) break; get(...b); }
  }
  async function get(i, j) { const k = id(i, j); busy.add(k); try { const r = await fetch(`city/p_${i}_${j}.json`); if (!r.ok) throw new Error(r.status); const [meta, raw] = await unpack(await r.text()); if (!want.has(k)) { busy.delete(k); return; } E.decode({ meta, raw }); err = 0; } catch (e) { err++; console.warn('pack', i, j, e.message || e); setTimeout(() => busy.delete(k), Math.min(20000, 1500 * err)); } }
  // is the ground at a place still on its way? then the world waits
  const miss = (x, z, r) => { for (const a of [-r, 0, r]) for (const b of [-r, 0, r]) if (wait(x + a, z + b)) return true; return false; };
  let goal = null;
  // f needs the ground around a place: at once if it is there, otherwise behind a curtain when it has come
  function go(x, z, f) { if (!goal && !miss(x, z, 160)) { update(x, z); if (!miss(x, z, 160)) return f(); } goal = { x, z, f, t: performance.now() }; UI.wait(1); update(x, z); }
  // called once a frame with the place that matters; true: nothing may move yet
  function hold(x, z, low) {
    if (goal) { update(goal.x, goal.z); if (miss(goal.x, goal.z, 160) && !(err > 8)) return true; const g = goal; goal = null; UI.wait(0); g.f(); return false; }
    update(x, z); if (low && wait(x, z)) { goal = { x, z, f() { }, t: performance.now() }; UI.wait(1); return true; } return false;
  }
  const wait = (x, z) => { const i = fl(x / Q), j = fl(z / Q); return have.has(id(i, j)) && !world.packAt(i, j); };
  return { init, update, go, hold, unpack, wait, get goal() { return goal; }, exists: (x, z) => have.has(id(fl(x / Q), fl(z / Q))), get left() { let m = 0; for (const p of want.values()) if (!world.packAt(...p)) m++; return m; }, get total() { return want.size; }, get n() { return n; }, get err() { return err; }, put: f => { onput.push(f); if (world) for (const p of world.packs()) f(p); }, drop: f => ondrop.push(f) };
})();

// The road network of the whole city: nodes [x, z, height if not on the ground] and edges [a, b, width, one way, class, for cars, name].
// class 0 main road, 1 second, 2 street, 3 parking aisle, 4 motorway
const ROADS = (() => {
  let R = null;
  function init(meta, d) {
    const n = new Array(d.n.length / 2), e = new Array(d.e.length / 5); let x = 0, z = 0, a = 0; for (let i = 0; i < n.length; i++) n[i] = [(x += d.n[i * 2]) / 2, (z += d.n[i * 2 + 1]) / 2]; for (let i = 0; i < d.y.length; i += 2) n[d.y[i]].push(d.y[i + 1]);
    for (let i = 0; i < e.length; i++) { const k = i * 5, f = d.e[k + 3]; a += d.e[k]; e[i] = [a, a + d.e[k + 1], d.e[k + 2] / 2, f & 1, f >> 1 & 7, f >> 4 & 1, d.e[k + 4]]; }
    // centre lines with names: those of the harbour as surveyed, those of the city from the edges themselves
    const s = d.s.slice(); for (const q of e) if (q[6] >= 0) s.push(q[6], n[q[0]][0] * 4, n[q[0]][1] * 4, n[q[1]][0] * 4, n[q[1]][1] * 4, q[2] * 4); meta.roads = { n, e }; STREET.data = { src: d.src, n: d.names, s }; R = meta.roads; RAIL.init(d.r);
  }
  return { init, get r() { return R; } };
})();
