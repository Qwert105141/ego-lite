"""Party walls: a corner between two houses was pulled to whichever outline lay nearest, so a wall between two outlines a few decimetres apart ran in a zigzag.
Here every such corner goes to the line of the taller house. Works on the pages as written: python3 straight.py DIR base.json"""
import sys, os, json, gzip, base64, struct, numpy as np
P = 512
def parts(b):
    n = struct.unpack('<I', b[:4])[0]; o = 4 + n; r = {}
    for k, l in json.loads(b[4:4 + n]): r[k] = (o, l); o += l + (-l & 3)
    return r
def walls(b, o, l, px, pz):
    n = l // 36; q = np.frombuffer(b, 'u1', l, o); d = (q[:n * 18].astype('i4') | q[n * 18:].astype('i4') << 8).reshape(18, n).T; s = np.where(d > 32767, d - 65536, d).astype('i8'); w16 = lambda v: (v + 32768 & 65535) - 32768
    e = w16(np.cumsum(s[:, :2] + s[:, 2:4], 0)); a = w16(e - s[:, 2:4]); return np.c_[a / 16 + [px, pz], e / 16 + [px, pz], d[:, 4] + d[:, 5]]
def run(d_, zones):
    fl = sorted(f for f in os.listdir(d_) if f.startswith('p-')); packs = {f: json.load(open(f'{d_}/{f}')) for f in fl}; R = {}; nv = 0; ch = set()
    for f, v in packs.items():
        for k, t in v.items():
            i = int(k); b = gzip.decompress(base64.b64decode(t)); q = parts(b); o = q['e'][0]; e = np.frombuffer(b, 'u1', P * P, o).astype('i4') | np.frombuffer(b, 'u1', P * P, o + P * P).astype('i4') << 8
            R[i] = (f, b, q['d'][0], e.reshape(P, P), walls(b, *q['f'], (i & 31) * P, (i >> 5) * P))
    zs = [v[1:5] for k, v in json.load(open(zones))[0]['zones'].items() if k[0] == 'z']
    for i, (f, b, od, e, F) in R.items():
        I = np.zeros((P + 1, P + 1), 'i4'); T = [np.zeros((1, 5)), F]; I[1:, 1:] = e; n = len(F)      # row 0 of the table: no wall
        for dz, dx, src, dst in ((0, -1, np.s_[:, -1], np.s_[1:, 0]), (-1, 0, np.s_[-1, :], np.s_[0, 1:]), (-1, -1, np.s_[-1, -1], np.s_[0, 0])):
            g = R.get(i + dz * 32 + dx) if 0 <= (i & 31) + dx else None
            if g and len(g[4]): q = g[3][src]; I[dst] = np.where(q > 0, q + n, 0); T.append(g[4]); n += len(g[4])
        T = np.concatenate(T); C = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, :-1], I[1:, 1:]]); z, x = np.nonzero(C.any(0))
        if not len(z): continue
        c = C[:, z, x]; pr = np.where(c > 0, T[c, 4] * 1e6 - c, -1); w = c[pr.argmax(0), np.arange(len(z))]; V = np.c_[x + (i & 31) * P, z + (i >> 5) * P].astype(float)
        D = np.frombuffer(b, 'i1', 2 * P * P, od).reshape(2, P, P).copy(); now = V + D[:, z, x].T / 64
        def near(p, k):
            a, e_ = T[k, :2], T[k, 2:4]; u = e_ - a; L = (u * u).sum(1); t = np.clip(((p - a) * u).sum(1) / np.maximum(L, 1e-6), 0, 1); q = a + t[:, None] * u; return q, np.where(L > 1e-6, np.hypot(*(p - q).T), 9.)
        off = np.minimum.reduce([near(now, k)[1] for k in (w, np.maximum(w - 1, 1), np.minimum(w + 1, len(T) - 1))]); q, _ = near(V, w); m = q - V; ok = D[:, z, x].any(0) & (off > .08) & (np.abs(m).max(1) < .98) & np.any([(V[:, 0] >= a) & (V[:, 1] >= c) & (V[:, 0] < a + w_) & (V[:, 1] < c + h_) for a, c, w_, h_ in zs], 0)      # the streets behind the port are straightened by the page itself
        if not ok.any(): continue
        D[:, z[ok], x[ok]] = np.clip(np.round(m[ok] * 64), -127, 127).T.astype('i1'); nv += int(ok.sum()); ch.add(f); packs[f][str(i)] = base64.b64encode(gzip.compress(b[:od] + D.tobytes() + b[od + 2 * P * P:], 9, mtime=0)).decode()
    for f in ch: json.dump(packs[f], open(f'{d_}/{f}', 'w'), separators=(',', ':'))
    print('corners moved to the taller wall', nv, 'files', len(ch), 'of', len(fl), flush=True)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
