"""Close what the borders of the building windows leave open: every road of the joined map is followed the way a car would;
where the deck of an elevated road is missing a piece it gets one, where the open ramp of an underpass ends at a wall the ramp is carried on up to the street."""
import numpy as np, collections


class Seams:
    def __init__(s, N, E, ribs, H16, S, RUN, ID, B0x, B0z):
        s.N, s.E, s.R, s.H, s.S, s.RUN, s.ID, s.x0, s.z0 = N, E, ribs, H16, S, RUN, ID, B0x, B0z; s.G = collections.defaultdict(list)
        for r in ribs: s.add(r)
        s.deg = collections.Counter(i for e in E if e[5] for i in e[:2])

    def add(s, r):
        m = r[6] / 2 + 1
        for b in range(int(min(r[1], r[4]) - m) >> 5, (int(max(r[1], r[4]) + m) >> 5) + 1):
            for a in range(int(min(r[0], r[3]) - m) >> 5, (int(max(r[0], r[3]) + m) >> 5) + 1): s.G[a, b].append(r)

    def decks(s, x, z, e=.3):
        o = []
        for r in s.G.get((int(x) >> 5, int(z) >> 5), ()):
            X0, Z0, h0, X1, Z1, h1, w = r[:7]; l = np.hypot(X1 - X0, Z1 - Z0) or 1; dx, dz = (X1 - X0) / l, (Z1 - Z0) / l; ax, az = x - X0, z - Z0; t = (ax * dx + az * dz) / l
            if -.3 / l <= t <= 1 + .3 / l and abs(-ax * dz + az * dx) <= w / 2 + e: o.append((h0 + (h1 - h0) * min(1, max(0, t)), r))
        return o

    def ground(s, x, z):      # height over the street, a plain bridge over water counts
        zi, xi = int(z) - s.z0, int(x) - s.x0
        if not (0 <= zi < s.H.shape[0] and 0 <= xi < s.H.shape[1]): return -99
        return s.H[zi, xi] / 16 - 7

    def lid(s, x, z):      # a plain bridge over water or the street on top of a tunnel
        r = s.RUN.get((int(z) >> 4, int(x) >> 4)); return r is not None and len(r) > 0 and bool(((r[:, 0] == ((int(z) & 15) << 4 | int(x) & 15)) & (r[:, 1].astype(int) + r[:, 2] == 8)).any())

    def street(s, x, z): h = s.ground(x, z); return 0. if -90 < h < -.5 and s.lid(x, z) else h

    def tops(s, x, z): return [h for h, _ in s.decks(x, z)] + list({s.ground(x, z), s.street(x, z)})

    def walk(s):
        bad = []
        for k, e in enumerate(s.E):
            if not e[5]: continue
            for d in (1,) if e[3] else (1, -1):
                a, b = (s.N[e[0]], s.N[e[1]])[::d]
                if len(a) < 3 and len(b) < 3: 
                    if not (s.street(*a[:2]) < -.9 or s.street(*b[:2]) < -.9): continue
                l = float(np.hypot(b[0] - a[0], b[1] - a[1])); y = a[2] - 8 if len(a) > 2 else s.street(*a[:2])
                if y < -90: continue
                for t in np.arange(0, l, .7):
                    x, z = a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l; T = s.tops(x, z); q = [h for h in T if h <= y + 1.15]; n = max(q) if q else min(T)
                    if n < -90: break
                    if abs(n - y) > 1.02: bad.append((k, d, float(t), float(y), float(n), l)); break
                    y = n
        return bad

    def at(s, k, d, t):
        e = s.E[k]; a, b = (s.N[e[0]], s.N[e[1]])[::d]; l = float(np.hypot(b[0] - a[0], b[1] - a[1])); return a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l

    def deck(s, k, d, t, y, l):
        """a piece of deck from here to where the road is found again; None when it is not found"""
        e = s.E[k]; w = e[2]; b = (s.N[e[0]], s.N[e[1]])[::d][1]; near = [r[6] for h, r in s.decks(*s.at(k, d, max(0, t - 1))) if abs(h - y) < 1.3]; w = max(near + [w]); hit = None
        for u in np.arange(t + .7, min(l, t + 75), .7):
            x, z = s.at(k, d, u); q = [h for h in s.tops(x, z) if abs(h - y) <= .9 + .11 * (u - t) and h > -.3]
            if q: hit = (u, min(q, key=lambda h: abs(h - y))); break
        if hit is None:
            if l - t > 75: return None
            g = y - .11 * (l - t); j = e[1] if d > 0 else e[0]
            if len(b) > 2: g = b[2] - 8
            elif g > .6 and s.deg[j] <= 2: s.N[j] = [b[0], b[1], round(8 + g, 2)]      # still in the air at the next bend: the road beyond goes on coming down
            elif g > .6: g = 0.
            hit = (l, max(0., g))
        t0, t1 = max(0., t - .8), min(l, hit[0] + .6); p, q = s.at(k, d, t0), s.at(k, d, t1)
        if t1 - t0 < .3: return None
        n = max(1, int((t1 - t0) / 12) + 1); out = []
        for i in range(n): f, g = i / n, (i + 1) / n; out.append([*[round(float(p[j] + (q[j] - p[j]) * f), 2) for j in (0, 1)], round(float(y + (hit[1] - y) * f), 3), *[round(float(p[j] + (q[j] - p[j]) * g), 2) for j in (0, 1)], round(float(y + (hit[1] - y) * g), 3), w, 0])
        return out

    def cells(s, r, grow=0.):
        X0, Z0, h0, X1, Z1, h1, w = r[:7]; m = w / 2 + grow; x, z = np.meshgrid(np.arange(int(min(X0, X1) - m), int(max(X0, X1) + m) + 2), np.arange(int(min(Z0, Z1) - m), int(max(Z0, Z1) + m) + 2)); x, z = x.ravel(), z.ravel()
        l = np.hypot(X1 - X0, Z1 - Z0); dx, dz = (X1 - X0) / l, (Z1 - Z0) / l; ax, az = x + .5 - X0, z + .5 - Z0; t = (ax * dx + az * dz) / l; n = -ax * dz + az * dx; ok = (t > -.5 / l) & (t < 1 + .5 / l) & (abs(n) <= m); return x[ok], z[ok], h0 + (h1 - h0) * np.clip(t[ok], 0, 1)

    def put(s, r):
        """the invisible floor under a new piece, and nothing standing on it"""
        for x, z, h in zip(*(q.tolist() for q in s.cells(r))):
            k, p = (z >> 4, x >> 4), (z & 15) << 4 | x & 15; top = int(np.ceil(8 + h - 1e-3)); q = s.RUN.get(k)
            if q is None or not len(q): q = np.zeros((0, 4), 'u1')
            mine = q[:, 0] == p; a = q[:, 1].astype(int); b = a + q[:, 2]
            if (mine & (b == top)).any(): continue
            q = q[~(mine & (b > top - 1) & (a < top + 5))]; s.RUN[k] = np.concatenate([q, np.array([[p, top - 1, 1, s.ID['ghost']]], 'u1')])
        s.R.append(r); s.add(r)

    def edges(s, new):      # parapets where nothing joins at the side
        for r in new:
            l = np.hypot(r[3] - r[0], r[4] - r[1]); n = (-(r[4] - r[1]) / l, (r[3] - r[0]) / l); r[7] = 0
            if max(r[2], r[5]) < .8: continue
            for b, sg in ((1, 1), (2, -1)):
                hit = 0
                for t in (.1, .5, .9):
                    x, z, h = r[0] + (r[3] - r[0]) * t + n[0] * sg * (r[6] / 2 + .9), r[1] + (r[4] - r[1]) * t + n[1] * sg * (r[6] / 2 + .9), r[2] + (r[5] - r[2]) * t; hit += any(abs(q - h) < 1.5 for q in s.tops(x, z))
                if hit < 2: r[7] |= b

    def ramp(s, k, d, t, y, l):
        """the open ramp goes on up to the street at the same grade: y is the level of the cut, the way goes on in direction d"""
        e = s.E[k]; n = 0; x0, z0 = s.at(k, d, max(0, t - 1.5)); a, b = (s.N[e[0]], s.N[e[1]])[::d]; ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; w = []
        for sg in (1, -1):      # as wide as the cut is now
            o = 0.
            while o < 14 and s.ground(x0 - uz * sg * o, z0 + ux * sg * o) < -.6: o += .25
            w.append(min(max(o, e[2] / 2), e[2] / 2 + 2))
        for u in np.arange(t - 1.5, min(l, t - y / .075 + 2), .35):
            h = min(0., y + (u - t) * .075)
            for o in np.arange(-w[1], w[0], .35):
                x, z = a[0] + ux * u - uz * o, a[1] + uz * u + ux * o; zi, xi = int(z) - s.z0, int(x) - s.x0
                if not (0 <= zi < s.H.shape[0] and 0 <= xi < s.H.shape[1]): continue
                g = s.H[zi, xi] / 16 - 7
                if g < h + .01 or g > 1.2: continue
                s.H[zi, xi] = round((h + 7) * 16); s.S[zi, xi] = s.ID['asphalt']; c, p = (int(z) >> 4, int(x) >> 4), (int(z) & 15) << 4 | int(x) & 15; q = s.RUN.get(c); n += 1
                if q is not None and len(q): s.RUN[c] = q[~((q[:, 0] == p) & (q[:, 1] < 13))]
        return n

    def rails(s):
        """no parapet across a lane: the side of a deck where another road joins is opened"""
        n = 0
        for k, e in enumerate(s.E):
            if not e[5]: continue
            for d in (1,) if e[3] else (1, -1):
                a, b = (s.N[e[0]], s.N[e[1]])[::d]
                if len(a) < 3 and len(b) < 3: continue
                l = float(np.hypot(b[0] - a[0], b[1] - a[1])); o = e[2] * .25 if e[2] > 6 else min(1.4, e[2] * .2); ux, uz = (b[0] - a[0]) / (l or 1), (b[1] - a[1]) / (l or 1); y = a[2] - 8 if len(a) > 2 else s.street(*a[:2])
                for t in np.arange(0, l, .7):
                    x, z = a[0] + ux * t - uz * o, a[1] + uz * t + ux * o; q = [h for h in s.tops(x, z) if h <= y + 1.15]
                    if not q or abs(max(q) - y) > 1.05: break
                    y = max(q)
                    for v in (-.9, 0, .9):
                        X, Z = x - uz * v, z + ux * v
                        for r in s.G.get((int(X) >> 5, int(Z) >> 5), ()):
                            if not r[7]: continue
                            L = np.hypot(r[3] - r[0], r[4] - r[1]); dx, dz = (r[3] - r[0]) / L, (r[4] - r[1]) / L; ax, az = X - r[0], Z - r[1]; f = (ax * dx + az * dz) / L
                            if not 0 <= f <= 1 or abs(r[2] + (r[5] - r[2]) * f - y) > 1.2: continue
                            m = -ax * dz + az * dx; h = r[6] / 2
                            for bit, c in ((1, m), (2, -m)):
                                if r[7] & bit and h - .4 < c < h + .75: r[7] &= ~bit; n += 1
        return n


def fix(N, E, ribs, H16, S, RUN, ID, B0x, B0z):
    s = Seams(N, E, ribs, H16, S, RUN, ID, B0x, B0z); new = []; cut = 0
    for turn in range(14):
        bad = s.walk(); print('road followed: breaks', len(bad), [(k, round(s.at(k, d, t)[0]), round(s.at(k, d, t)[1]), round(y, 1), round(n, 1)) for k, d, t, y, n, l in bad][:12], flush=True); did = 0
        for k, d, t, y, n, l in bad:
            if y < -.9 and n > y: c = s.ramp(k, d, t, y, l); cut += c; did += c
            elif n < -.9 and y > -1.1 and abs(y) < .6 and s.ground(*s.at(k, d, t)) > -4.5: c = s.ramp(k, -d, l - t, n, l); cut += c; did += c
            elif y > .2 or n < -4:
                r = s.deck(k, d, t, y, l)
                for q in r or (): s.put(q); new.append(q); did += 1
        if not did: break
    s.edges(new); print('new pieces of deck', len(new), 'cells of ramp', cut, 'parapets opened', s.rails(), flush=True); return new
