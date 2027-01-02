// Trains on the real tracks of the city: three lines with their stations, timed so that every train runs at the same speed for everybody. Cars are built along +x.
const RAIL = (() => {
  const P = 1, GL = 2, GW = 3, ME = 4, RU = 5, H_ = Math.hypot, CAR = 20.4, FL = Math.floor;
  // type: 0 commuter train white and blue, 1 commuter train white and green, 2 express white with a black face; end: 0 middle, 1 cab at +x, 2 middle with pantograph
  const LIV = [{ b: '#e9ecec', s: '#1f5fa8', d: '#dfe3e2', f: '#f0c419', m: '#1f5fa8' }, { b: '#eceeec', s: '#2f8f5b', d: '#dfe3e2', f: '#e8ecea', m: '#2b2f33' }, { b: '#f1f2f0', s: '#d8502c', d: '#f1f2f0', f: '#17191c', m: '#17191c' }];
  function car(b, t = 0, end = 0) {
    const L = LIV[t] || LIV[0], l = 9.9, h0 = 1.02, h = 2.55, xf = end === 1 ? l - 1.5 : l;
    b.box((xf - l) / 2, h0, 0, l + xf, h, 2.88, L.b, P, { bev: .10 }); b.box((xf - l) / 2, h0 + h - .04, 0, l + xf - .2, .30, 2.3, '#c9cecd', ME, { tx: .0, tz: .55 }); b.box(0, .62, 0, 17.6, .42, 2.5, '#3b4044', ME);
    for (const x of [-7, 7]) { b.box(x, .30, 0, 3.1, .46, 2.1, '#2c3033', ME); for (const q of [-1.05, 1.05]) for (const s of [-.72, .72]) b.cyl(x + q, .43, s, .43, .13, 2, '#5b6062', ME, { seg: 18 }); }
    for (const [x, w] of [[-3.2, 2.6], [.6, 3.1], [3.9, 1.9]]) b.box(x, .28, 0, w, .5, 2.3, '#4a5054', ME);
    for (const s of [-1, 1]) {
      const z = s * 1.445; b.box((xf - l) / 2, h0 + .32, z, l + xf - .3, .16, .012, L.s, P, { bev: 0 }); b.box((xf - l) / 2, h0 + 2.12, z, l + xf - .3, .10, .012, L.s, P, { bev: 0 });
      const D = t === 2 ? [-8.3, 7.1] : end === 1 ? [-7.4, -1.6, 4.2] : [-7.4, 0, 7.4], W = []; for (const x of D) { b.box(x, h0 + .02, z, 1.36, 2.02, .03, L.d, ME, { bev: .01 }); b.box(x, h0 + .02, z + s * .016, .025, 2.0, .006, '#3a3f42', 0, { bev: 0 }); for (const q of [-.33, .33]) b.box(x + q, h0 + 1.02, z + s * .016, .44, .80, .008, '#2b3b46', GL, { bev: 0 }); }
      let a = -l + .5; for (const x of [...D, xf - .1]) { const e = x - .95; for (let u = a; u + 1.5 < e; u += 1.72) W.push(u + Math.min(1.5, e - u) / 2); a = x + .95; } for (const x of W) b.box(x, h0 + .98, z, 1.46, .86, .020, '#2b3b46', GL, { bev: 0 });
      if (s > 0) b.box(-l + .9, h0 + 2.22, z, .01, .01, .01, L.s, P, { bev: 0 });
    }
    for (const x of [-4.6, 4.2]) b.box(x, h0 + h + .2, 0, 3.0, .32, 1.7, '#b9bfbe', ME, { bev: .05 });
    if (end === 2) { const y = h0 + h + .24; b.box(-.4, y, 0, 1.7, .14, 1.5, '#5b6062', ME); b.box(-.9, y + .1, 0, 1.5, .05, .07, '#8b2f22', ME, { r: [0, 0, .62], c: 1 }); b.box(-.9, y + .72, 0, 1.45, .05, .07, '#8b2f22', ME, { r: [0, 0, -.58], c: 1 }); b.box(-.35, y + 1.12, 0, .10, .05, 1.7, '#5b6062', ME); }
    if (end === 1) { // the cab: a sloping face with one large windscreen
      b.box(l - .85, h0, 0, 1.5, 1.05, 2.82, L.f, P, { bev: .12 }); b.box(l - 1.0, h0 + 1.0, 0, 1.15, 1.42, 2.74, L.m, P, { bev: .10, tx: .22, tz: .06 }); b.box(l - .50, h0 + 1.10, 0, .05, 1.02, 2.2, '#22313b', GL, { r: [0, 0, .17], c: 0, bev: 0 });
      for (const s of [-1, 1]) { b.box(l - .10, h0 + .50, s * .98, .04, .17, .40, '#fff4d8', GW, { bev: 0 }); b.box(l - .10, h0 + .30, s * .98, .04, .10, .30, '#c8281e', GW, { bev: 0 }); } b.box(l - .44, h0 + 2.18, 0, .05, .18, 1.1, '#f08a24', GW, { bev: 0 }); b.box(l - .05, .55, 0, .4, .25, .5, '#2c3033', ME); b.box(l - .6, .30, 0, .9, .55, 2.5, '#3b4044', ME, { bev: .05 });
    } else b.box(l + .12, h0 + .1, 0, .34, 2.25, 1.15, '#3a3f42', RU, { bev: .02 });
    b.box(-l - .12, h0 + .1, 0, .34, 2.25, 1.15, '#3a3f42', RU, { bev: .02 });
  }
  let R = [], tr = [], got = 0;
  // running time from stop to stop: speeding up and slowing down by .7 m/s2
  const A = .7, run = (d, v) => { const r = v * v / A; return d > r ? { t: d / v + v / A, v } : { t: 2 * Math.sqrt(d / A), v: Math.sqrt(d * A) }; }, along = (d, q, t) => { const a = q.v / A; return t < a ? A * t * t / 2 : t > q.t - a ? d - A * (q.t - t) ** 2 / 2 : q.v * (t - a / 2); };
  function init(L) {
    R = (L || []).map(r => { const n = r.p.length / 3, p = new Float32Array(r.p.length); let a = 0, b = 0, c = 0; for (let i = 0; i < n; i++) { p[i * 3] = (a += r.p[i * 3]) / 10; p[i * 3 + 1] = (b += r.p[i * 3 + 1]) / 10; p[i * 3 + 2] = (c += r.p[i * 3 + 2]) / 10; }
      const solo = r.solo, cars = solo ? 3 : r.n === '宜蘭線' ? 6 : 8, T = cars * CAR, vm = solo ? 12 : 21; let S = r.s.map(([s, m]) => [Math.min(r.L - .5, Math.max(T + .5, s + T / 2)), m, s]); const from = r.a ? S[0][0] : 0, to = r.b ? S[S.length - 1][0] : r.L + T, K = []; let t = 0, at = from; if (r.a) { K.push([t, 32, from, 0, null]); t += 32; S = S.slice(1); }
      for (const [s] of S) { if (s - at < 30) continue; const q = run(s - at, vm); K.push([t, q.t, at, s - at, q]); t += q.t; K.push([t, 26, s, 0, null]); t += 26; at = s; } if (to - at > 30) { const q = run(to - at, vm); K.push([t, q.t, at, to - at, q]); t += q.t; }
      return { n: r.n, k: r.k, p, N: n, d: r.d, L: r.L, S: r.s, cars, T, K, t, solo, type: r.n === '宜蘭線' ? 2 : r.k + (solo ? 1 : 0) & 1 }; });
    tr = []; for (const r of R) { const h = r.solo ? r.t * 2 : r.n === '宜蘭線' ? 260 : 190, n = r.solo ? 1 : Math.max(1, Math.round(r.t / h)); for (let i = 0; i < n; i++) tr.push({ r, o: i * r.t / n + (r.n === '宜蘭線' ? 70 : 0), c: Array.from({ length: r.cars }, () => ({ x: 0, y: -99, z: 0, yaw: 0, p: 0, on: 0, m: new Float32Array(16) })), v: 0 }); }
  }
  const spot = (r, s, o) => { const u = s / r.d, i = Math.max(0, Math.min(r.N - 2, FL(u))), f = u - i, a = i * 3; o[0] = r.p[a] + (r.p[a + 3] - r.p[a]) * f; o[1] = r.p[a + 1] + (r.p[a + 4] - r.p[a + 1]) * f; o[2] = r.p[a + 2] + (r.p[a + 5] - r.p[a + 2]) * f; return o; }, p0 = [0, 0, 0], p1 = [0, 0, 0];
  const where = (r, t) => { for (const k of r.K) if (t < k[0] + k[1]) return k[4] ? k[2] + along(k[3], k[4], t - k[0]) : k[2]; const k = r.K[r.K.length - 1]; return k[2] + k[3]; };
  let hitT = 0;
  function update(dt) {
    const pl = GAME.P, me = pl.veh || pl; hitT -= dt;
    for (const q of tr) {
      const r = q.r; let t = (E.time + q.o) % (r.solo ? r.t * 2 : r.t), back = 0; if (r.solo && t > r.t) { t = r.t * 2 - t; back = 1; } const s = where(r, t), v = q.s === undefined ? 0 : (s - q.s) / Math.max(dt, .001); q.v = Math.abs(v) > 40 ? 0 : v; q.s = s;
      for (let i = 0; i < r.cars; i++) { const c = q.c[i], m = s - (i + .5) * CAR; c.on = m > 9 && m < r.L - 9 ? 1 : 0; if (!c.on) continue; spot(r, m + 7, p1); spot(r, m - 7, p0); c.x = (p0[0] + p1[0]) / 2; c.z = (p0[1] + p1[1]) / 2; c.y = (p0[2] + p1[2]) / 2; c.yaw = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]); c.p = Math.atan2(p1[2] - p0[2], 14);
        const dx = me.x - c.x, dz = me.z - c.z; if (dx * dx + dz * dz > 200 || Math.abs(me.y - c.y) > 4.2) continue; const a = Math.cos(c.yaw), b = Math.sin(c.yaw), u = dx * a + dz * b, w = -dx * b + dz * a, rad = pl.veh ? 1.3 : .35; if (Math.abs(u) > 10.1 + rad || Math.abs(w) > 1.46 + rad) continue;
        const sg = w < 0 ? -1 : 1, out = 1.48 + rad - Math.abs(w); me.x += -b * sg * out; me.z += a * sg * out; if (Math.abs(q.v) > 2 && hitT < 0) { hitT = 1.2; SIM.AU?.thud?.(1); if (pl.veh) { if (pl.veh.hp !== undefined && SIM.hurtCar) SIM.hurtCar(pl.veh, Math.abs(q.v) * 9); } else { GAME.hurt(Math.abs(q.v) * 5, c.x, c.z); pl.vx += -b * sg * 6 + a * q.v * .5; pl.vz += a * sg * 6 + b * q.v * .5; } } }
    }
  }
  const ex = { sun: 1, sky: 1, lit: 1 }, mdl = (t, e) => E.model('emu' + t + e, r => { const b = MDL.B(r); car(b, t, e); return b.done(); });
  function scene(view, ent) {
    const far = (E.touch ? 700 : 1300) ** 2; for (const q of tr) for (let i = 0; i < q.c.length; i++) { const c = q.c[i], dx = c.x - view.x, dz = c.z - view.z; if (!c.on || dx * dx + dz * dz > far) continue; const last = i === q.c.length - 1, end = i === 0 || last ? 1 : i % 3 === 1 ? 2 : 0; SIM.M(c.m, 0, c.x, c.y, c.z, c.yaw + (last && i ? Math.PI : 0), 0, last && i ? c.p : -c.p); ent(mdl(q.r.type, end), c.m, c.x, c.y + 2, c.z, 11, null, ex); }
  }
  // a station close enough to take a train from
  const nearSt = () => { const p = GAME.P; if (p.veh) return null; for (const r of R) for (const [s, n] of r.S) { const a = Math.max(0, FL((s - 70) / r.d)), b = Math.min(r.N - 1, FL((s + 70) / r.d)); for (let i = a; i <= b; i++) if (H_(r.p[i * 3] - p.x, r.p[i * 3 + 1] - p.z) < 11 && Math.abs(r.p[i * 3 + 2] - p.y) < 9) return n; } return null; };
  let st = null, stT = 0; const near = () => { const t = performance.now(); if (t > stT) { stT = t + 300; st = nearSt(); } return st; };
  const stations = () => [...new Set(R.flatMap(r => r.S.map(s => s[1])))], lines = n => [...new Set(R.filter(r => r.S.some(s => s[1] === n)).map(r => r.n))];
  return { init, update, scene, near, stations, lines, car, get R() { return R; }, get trains() { return tr; }, where: n => { for (const r of R) for (const [s, m] of r.S) if (m === n) return spot(r, s, [0, 0, 0]); } };
})();
