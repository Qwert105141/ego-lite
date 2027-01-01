// How a hull lies on the water. Every ship, boat and buoy rides the same sea and takes it according to its own length, beam, speed and heading; whatever stands on a deck is placed from the hull as it lies at that instant.
const SWAY = (() => {
  const S = Math.sin, C = Math.cos, PI = Math.PI, H_ = Math.hypot, SEA = 5.7, cl = (v, a, b) => v < a ? a : v > b ? b : v;
  // the waves: direction, wave number, speed, height from the mean in metres. The first five are the ones drawn on the surface, the rest are long swell that only shows in the way big ships move
  const WV = [[-.70427, .70993, .4189, 1.46, .045], [-.46870, .88336, .2618, 1.15, .08], [-.99739, .07219, .1532, .88, .13], [-.43071, .90249, .0938, .69, .20], [-.74336, .66889, .0561, .53, .27], [-.58, .8146, .0370, .602, .34], [-.82, .5724, .0242, .487, .38], [-.66, .7513, .0150, .383, .40]];
  // the swell dies down inside the harbour, and grows with the wind
  let rf = .9; const calm = (x, z) => { const W = APP.world?.W || 2176, D = APP.world?.D || 3456, d = H_(Math.max(-x, x - W, 0), Math.max(-z, z - D, 0)), t = cl(d / 420, 0, 1); return .12 + .88 * t * t * (3 - 2 * t); };
  const rough = () => rf, tick = dt => { rf += (Math.min(1.9, .62 + .42 * (E.air?.wind ?? 1)) - rf) * Math.min(1, dt * .25); };
  const sinc = x => { x = Math.abs(x); return x < .01 ? 1 : S(x) / x; }, tilt = x => { x = Math.abs(x); return x < .05 ? 1 : 3 * (S(x) - x * C(x)) / (x * x * x); };
  const roll0 = B => 2 * PI / (2.9 * Math.sqrt(Math.max(B, 1.2))), pitch0 = L => 2 * PI / (.55 * Math.sqrt(L) + .5);
  // heave, pitch and roll from the waves alone: each wave is averaged over the hull, then passed through the hull's own slow answer to it
  const out = [0, 0, 0];
  function wave(L, B, x, z, yaw, v = 0, t = E.time) {
    const fx = S(yaw), fz = -C(yaw), k0 = calm(x, z), op = k0 * rf, wr = roll0(B), wp = pitch0(L), zr = .17 + Math.abs(v) * .010; let h = 0, p = 0, r = 0;
    for (let i = 0; i < 8; i++) {
      const w = WV[i], k = w[2], kf = k * (w[0] * fx + w[1] * fz), kr = k * (w[0] * -fz + w[1] * fx), A = w[4] * op * (.76 + .24 * S(t * .037 + i * 2.3)), f = (w[0] * x + w[1] * z) * k + w[3] * t + i * 1.7, we = Math.abs(w[3] + kf * v), a = kf * L * .5, b = kr * B * .5, sa = sinc(a), sb = sinc(b);
      let q = we / wp, u = 1 - q * q, n = q * .9, g = 1 / Math.sqrt(u * u + n * n), d = Math.atan2(n, u); h += A * sa * sb * g * S(f - d); p += A * kf * tilt(a) * sb * g * C(f - d);
      q = we / wr; u = 1 - q * q; n = 2 * zr * q; g = 1 / Math.sqrt(u * u + n * n); d = Math.atan2(n, u); r -= A * kr * sa * tilt(b) * g * C(f - d);
    }
    // small craft also feel the chop inside the harbour
    const c = (1 - k0) / (1 + L * .05); h += .035 * c * S(t * 1.25 + x * .11 + z * .07); p += .010 * c * S(t * 1.05 + x * .09); r += .016 * c * S(t * .85 + z * .10);
    const m = Math.min(1.5, .05 + B * .045); out[0] = m * Math.tanh(h / m); out[1] = .24 * Math.tanh(p / .24); out[2] = .30 * Math.tanh(r / .30); return out;
  }
  // what the helm and the engines do to it. Big ships lean out of a turn and sink a little by the stern, fast boats bank into it and lift the bow; both swing back in their own time
  function lean(o, L, B, v, vm, yr, dt) {
    const s = o.sw ||= { r: 0, rv: 0, p: 0, pv: 0, h: 0, v, a: 0 }; if (dt <= 0) return s; const fast = L < 24 && vm > 12, q = cl(Math.abs(v) / vm, 0, 1.2); s.a += (cl((v - s.v) / dt, -6, 6) - s.a) * Math.min(1, dt * 2.5); s.v = v;
    const lm = .035 + .62 / (B + 2.5), tr = fast ? cl(yr * v * .022, -.34, .34) : -lm * Math.tanh(yr * v * .20 / lm), tp = fast ? .085 * q * q * (1.5 - .5 * q) + s.a * .006 : .005 * q * q + s.a * .0022, th = fast ? q * q * Math.min(.34, 1.3 / L) : -.0005 * v * v;
    const wr = Math.max(roll0(B), .42) * 1.5, wp = Math.min(pitch0(L), 3); for (let n = Math.ceil(dt / .02), d = dt / n; n--;) { s.rv += ((tr - s.r) * wr * wr - 2 * .42 * wr * s.rv) * d; s.r += s.rv * d; s.pv += ((tp - s.p) * wp * wp - 2 * .6 * wp * s.pv) * d; s.p += s.pv * d; } s.h += (th - s.h) * Math.min(1, dt * 1.4); return s;
  }
  // both together, as [height above the calm sea, pitch, roll]
  const pose = (o, L, B, x, z, yaw, v = 0) => { const q = wave(L, B, x, z, yaw, v), s = o.sw; if (s) { q[0] += s.h; q[1] += s.p; q[2] += s.r; } return q; };
  // ---------- the hull's frame: the same turning as the picture uses, x to starboard, z towards the stern
  function mat(c) { const m = c.fm ||= { o: new Float64Array(16), y: NaN, p: 0, r: 0 }, p = c.pitch || 0, r = c.roll || 0; if (m.y !== c.yaw || m.p !== p || m.r !== r) { SIM.M(m.o, 0, 0, 0, 0, c.yaw, p, r); m.y = c.yaw; m.p = p; m.r = r; } return m.o; }
  // from the ship to the world, and back again for a point known to be h above the waterline of the ship
  const wor = (c, x, y, z) => { const o = mat(c); return [c.x + o[0] * x + o[4] * y + o[8] * z, c.y + o[1] * x + o[5] * y + o[9] * z, c.z + o[2] * x + o[6] * y + o[10] * z]; };
  const on = (c, x, z, h) => { const o = mat(c), a = x - c.x - o[4] * h, b = z - c.z - o[6] * h, d = o[0] * o[10] - o[8] * o[2], lx = (a * o[10] - b * o[8]) / d, lz = (o[0] * b - o[2] * a) / d; return [lx, lz, c.y + o[1] * lx + o[5] * h + o[9] * lz]; };
  // a thing standing on the ship: place p (across, height, aft), heading a from the bow, and its own small pitch and roll, straight into the matrix it is drawn with
  const T_ = new Float32Array(16), seat = (c, m, i, x, y, z, a = 0, p = 0, r = 0) => { const s = mat(c), t = T_; SIM.M(t, 0, x, y, z, a, p, r); const k = i * 16; for (let q = 0; q < 4; q++) { const A = t[q * 4], B = t[q * 4 + 1], D = t[q * 4 + 2], w = q === 3 ? 1 : 0; m[k + q * 4] = s[0] * A + s[4] * B + s[8] * D + (w && c.x); m[k + q * 4 + 1] = s[1] * A + s[5] * B + s[9] * D + (w && c.y); m[k + q * 4 + 2] = s[2] * A + s[6] * B + s[10] * D + (w && c.z); m[k + q * 4 + 3] = w; } };
  return { wave, lean, pose, mat, wor, on, seat, tick, calm, rough, WV };
})();
