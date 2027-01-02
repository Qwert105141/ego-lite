// Automatic doors, lifts and the names of rooms.
const DOOR = (() => {
  const H_ = Math.hypot; let D = [], grid = new Map(), near = [], rooms = [], rg = new Map(), lifts = [], w, meta, t0 = 0, cur = null, rT = 0, liftN = null; const cell = (x, z) => (Math.floor(z) >> 4) * 65536 + (Math.floor(x) >> 4), add = (m, k, v) => (m.get(k) || m.set(k, []).get(k)).push(v);
  const spread = (r, f) => { const R = H_(r.u, r.v); for (let b = Math.floor(r.z - R) >> 4; b <= Math.floor(r.z + R) >> 4; b++) for (let a = Math.floor(r.x - R) >> 4; a <= Math.floor(r.x + R) >> 4; a++) f(b * 65536 + a); };
  function init() { w = APP.world; meta = APP.meta; CITY.put(put); CITY.drop(drop); }
  // doors, rooms and lifts come and go with their pack
  const nix = new Map(), nid = (p, i) => { if (!p.rt) return i; const n = p.rt[i]; if (!nix.size) meta.rt.forEach((t, k) => nix.has(t) || nix.set(t, k)); let k = nix.get(n); if (k === undefined) { k = meta.rt.push(n) - 1; nix.set(n, k); } return k; }; // packs outside the harbour carry their own names
  function put(p) {
    for (const [x, z, y, a, k, h] of p.door) { const o = { x, z, y, a: a / 256 * 6.28318, k, h: h / 10, o: 0, w: 0, hold: 0, m: null, pk: p }; D.push(o); add(grid, cell(x, z), o); }
    for (const [b, n, num, x, z, u, v, a, y, h, f] of p.room) { const o = { b: nid(p, b), n: nid(p, n), num, x, z, u, v, a: a / 256 * 6.28318, y, h, f, pk: p }; rooms.push(o); spread(o, k => add(rg, k, o)); }
    const L = (p.lifts || []).map(([b, x, z, a, y, h, n]) => ({ b: nid(p, b), x, z, a, y, h, n: Math.abs(n), climb: n < 0, pk: p }));
    // a few lift points landed in a wall: move them to the nearest spot that is open on every floor
    const free = (x, y, z) => { const c = q => { const i = w.get(FL(x), q, FL(z)); if (i === undefined || SIM.solid(x, q + .5, z)) return false; for (const [i, j] of [[.27, .27], [.27, -.27], [-.27, .27], [-.27, -.27]]) if (SIM.solid(x + i, q + .5, z + j)) return false; return true; }; return c(y) && c(y + 1) && SIM.solid(x, y - .5, z); };
    for (const l of L) { if (l.climb) continue; const all = (x, z) => { for (let k = 0; k < l.n; k++) if (!free(x, l.y + k * l.h, z)) return false; return true; }; if (all(l.x, l.z)) continue; let b = null, bd = 99; for (let j = -5; j < 6; j++) for (let q = -5; q < 6; q++) { const x = FL(l.x) + q + .5, z = FL(l.z) + j + .5, d = H_(q, j); if (d < bd && all(x, z)) { bd = d; b = [x, z]; } } if (b) [l.x, l.z] = b; else l.n = 0; }
    lifts.push(...L.filter(l => l.n > 1)); for (const d of D) if (d.pk === p && !d.k) d.c = top(d) ? 1 : 0; t0 = 0;
  }
  function drop(p) { const no = a => a.pk !== p; for (const d of D) if (d.pk === p) { const k = cell(d.x, d.z), L = grid.get(k); if (L) { const M = L.filter(no); if (M.length) grid.set(k, M); else grid.delete(k); } } for (const r of rooms) if (r.pk === p) spread(r, k => { const L = rg.get(k); if (L) { const M = L.filter(no); if (M.length) rg.set(k, M); else rg.delete(k); } }); D = D.filter(no); rooms = rooms.filter(no); lifts = lifts.filter(no); near = near.filter(no); }
  function roomAt(x, y, z) { // the smallest room that holds the point
    let b = null, bs = 1e9; for (const r of rg.get(cell(x, z)) || []) { if (y < r.y - .3 || y > r.y + r.h - .2) continue; const c = Math.cos(r.a), s = Math.sin(r.a), dx = x - r.x, dz = z - r.z, u = dx * c + dz * s, v = -dx * s + dz * c; if (Math.abs(u) > r.u + .4 || Math.abs(v) > r.v + .4) continue; const q = r.u * r.v; if (q < bs) { bs = q; b = r; } } return b;
  }
  const label = r => `${meta.rt[r.b]} ${r.f}F　${meta.rt[r.n]}${r.num ? ' ' + r.num : ''}`;
  // an outside door stands on the wall line, so its own cell may count as outdoors: it is lost when the wall over it is
  const top = d => { const c = Math.cos(d.a), s = Math.sin(d.a), y = d.y + Math.round(d.h); return [[-.5, 0], [.3, 0], [-1.1, 0]].map(([u]) => w.get(FL(d.x + c * u), y, FL(d.z + s * u))).some(v => v && v !== w.ID.indoor); };
  const gone = d => !top(d);
  function update(dt) {
    const P = GAME.P, px = P.x, py = P.y, pz = P.z; if ((t0 -= dt) < 0) {
      t0 = .25; near = []; const R = E.Q.RO - 3; if (!(P.veh && P.veh.A && !P.veh.gr) && P.y < 1300) for (let b = (pz - R) >> 4; b <= (pz + R) >> 4; b++) for (let a = (px - R) >> 4; a <= (px + R) >> 4; a++) for (const d of grid.get(b * 65536 + a) || []) { const q = H_(d.x - px, d.z - pz), dy = d.y - py; if (d.k ? q > 24 || dy > 4 || dy < -4.5 : q > R || Math.abs(dy) > 26) continue; if (d.k ? w.get(FL(d.x), d.y, FL(d.z)) !== w.ID.indoor : d.c ? gone(d) : false) continue; d.q = q; near.push(d); } if (near.length > 46) near = near.sort((a, b) => a.q - b.q).slice(0, 46);
      const r = P.ind || SIM.get(px, py + .5, pz) === w.ID.indoor ? roomAt(px, py + .3, pz) : null; cur = r ? label(r) : ''; liftN = null; if (!P.veh && !P.fly) for (const l of lifts) if (H_(l.x - px, l.z - pz) < 1.9) { const k = Math.round((py - l.y) / l.h); if (k >= 0 && k < l.n && Math.abs(l.y + k * l.h - py) < 1.4) { liftN = l; l.k = k; } }
    }
    for (const d of near) { const R = d.k ? 2.1 : 3.4, hit = (x, y, z) => Math.abs(y - d.y) < 1.8 && Math.abs(x - d.x) < R && Math.abs(z - d.z) < R; let on = (!P.fly || d.q < 6) && hit(px, py, pz); if (!on) for (const p of SIM.peds) if (hit(p.x, p.y, p.z)) { on = true; break; } if (!on) for (const p of SIM.bots) if (hit(p.x, p.y, p.z)) { on = true; break; } if (on) { if (d.hold <= 0 && d.o < .1 && d.q < 9) SIM.AU.door(d.k); d.hold = 1.1; } else d.hold -= dt; d.o += Math.max(-dt * 1.9, Math.min(dt * 3.2, (d.hold > 0 ? 1 : 0) - d.o)); }
  }
  function scene(view, ent) {
    for (const d of near) { if (!E.inView(d.x, d.y + 1.2, d.z, 2.6)) continue; const m = d.k ? E.model('rd' + (d.y * 7 + (FL(d.x))) % 4, r => MDL.rdoor(r, (d.y * 7 + (FL(d.x))) % 4)) : E.model('gd' + d.h, r => MDL.gdoor(r, d.h)), o = d.m ||= new Float32Array(48), e = d.o * d.o * (3 - 2 * d.o); SIM.M(o, 0, d.x, d.y, d.z, d.a); if (d.k) { SIM.L(o, 1, 0, 0, 0, -e * 1.66); } else { SIM.L(o, 1, 0, 0, 0, -.665 - e * .98); SIM.L(o, 2, 0, 0, 0, .665 + e * .98); } ent(m, o, d.x, d.y, d.z, 2.6, null, d.k ? { ind: 1, sun: 0, sky: .8, noShadow: 1, fade: 2 } : { ind: P_in() ? 1 : 0, sun: d.sun ??= sun(d), sky: .8, lit: 1, fade: 2 }); }
  }
  const P_in = () => GAME.P.ind, sun = d => { const c = Math.cos(d.a), s = Math.sin(d.a); return SIM.sunAt(d.x + c * 1.2, d.y + 1.4, d.z + s * 1.2); };
  function ride(l, k) { // the lift car itself is a short fade
    const P = GAME.P, y = l.y + k * l.h; UI.fade(() => { P.x = l.x; P.z = l.z; P.y = y + .02; P.vx = P.vy = P.vz = 0; P.lift = 0; if (!l.climb) P.yaw = P.by = l.a + Math.PI / 2; P.pitch = 0; t0 = 0; SIM.AU.blip(880); const r = roomAt(P.x, P.y + .3, P.z); GAME.toast(`${k + 1} 樓` + (r ? '・' + meta.rt[r.n] : '')); }); SIM.AU.door(0);
  }
  const floors = l => Array.from({ length: l.n }, (_, k) => { const S = new Map(); for (const r of rooms) if (r.b === l.b && r.f === k + 1 && r.y === l.y + k * l.h && H_(r.x - l.x, r.z - l.z) < 60) { const n = meta.rt[r.n]; if (n !== '走廊' && n !== '梯廳') S.set(n, (S.get(n) || 0) + 1); } return { k, t: [...S].sort((a, b) => b[1] - a[1]).slice(0, 3).map(e => e[0]).join('、') || (meta.rt[l.b] === '發射塔' ? k ? `離地 ${k * l.h} 公尺的平台` : '地面' : '走廊') }; });
  return { init, update, scene, roomAt, ride, floors, label, name: r => meta.rt[r.n], get cur() { return cur; }, get lift() { return liftN; }, get near() { return near; }, get lifts() { return lifts; }, get rooms() { return rooms; }, get all() { return D; }, bn: l => meta.rt[l.b] };
})();
