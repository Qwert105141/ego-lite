"""Packs of 512 x 512 m: one gzip stream per pack with everything the page needs there (see web/core.js, decodePack).

A source is a dict of arrays over a rectangle: x0, z0 (multiples of 512), HG (top ground block), HF (1/16 m fraction), S, EID, sdf, disp (one row and column more),
wall, runs as columns (x, z, y, n, id), and lists: fac rows, lines, kerbs, trees, furniture, quads, doors, rooms, lamps, signs."""
import base64, gzip, json, math, os
import numpy as np
P = 512; C = 16; PK = 24      # PK: how far a line may stick out of its pack, metres
def u16(a, k=16): return np.asarray(np.clip(np.round(np.asarray(a, float) * k), 0, 65535), '<u2')
def planes(a): a = np.asarray(a).astype('<u2'); return (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes()
def cut(src, i, j):
    """bytes and meta of pack (i, j)"""
    X, Z = i * P - src['x0'], j * P - src['z0']; q = np.s_[Z:Z + P, X:X + P]; X0, Z0 = i * P, j * P; HG, HF, S = src['HG'][q].astype('i4'), src['HF'][q].astype('i4'), src['S'][q]
    h16 = HG * 16 + HF; d2 = np.diff(np.diff(h16, axis=1, prepend=0), axis=0, prepend=0); zz = ((d2 << 1) ^ (d2 >> 31)).astype('u4') & 65535
    rx, rz, ry, rn, rid = src['runs']; a, b = np.searchsorted(rz, [Z, Z + P]); k = np.nonzero((rx[a:b] >= X) & (rx[a:b] < X + P))[0] + a; rx, rz, ry, rn, rid = (v[k] for v in (rx, rz, ry, rn, rid)); rx = rx - X; rz = rz - Z
    ch = (rz >> 4) * 32 + (rx >> 4); cb = HG.reshape(32, 16, 32, 16).min((1, 3)).ravel(); o = np.lexsort((ry, (rz & 15) * 16 + (rx & 15), ch)); hdr = np.bincount(ch, minlength=1024); y = ry - cb[ch]; assert len(y) == 0 or (y.min() > -1 and y.max() < 256), (i, j, y.min(), y.max())
    runs = np.c_[(rz & 15) * 16 + (rx & 15), y, rn, rid][o].astype('u1')
    e = src['EID'][q]; ids = np.unique(e[e > 0]); mp = np.zeros(int(e.max()) + 2, 'u4'); mp[ids] = np.arange(1, len(ids) + 1); fac = src['fac'][ids - 1] if len(ids) else np.zeros((0, 18)); fo = np.zeros((len(ids), 18), '<u2')
    if len(ids): fo[:, [0, 2]] = u16(fac[:, [0, 2]] - X0 + 512); fo[:, [1, 3]] = u16(fac[:, [1, 3]] - Z0 + 512); fo[:, 4:10] = fac[:, 4:10]; fo[:, 10:17] = np.round(fac[:, 10:17] * 32); fo[:, 17] = fac[:, 17]
    loc = lambda a, c: np.asarray(a, float) - np.resize([X0, Z0], c)
    def mine(L, mid):
        if not len(L): return L
        m = mid(L); return L[(m[:, 0] >= X0) & (m[:, 0] < X0 + P) & (m[:, 1] >= Z0) & (m[:, 1] < Z0 + P)]
    ln = mine(src['line'], lambda a: (a[:, :2] + a[:, 2:4]) / 2); lo = np.zeros((len(ln), 6), '<u2')
    if len(ln): lo[:, :4] = u16(loc(ln[:, :4], 4) + PK, 64); lo[:, 4:] = ln[:, 4:]
    cv = mine(src['curb'], lambda a: (a[:, :2] + a[:, 2:4]) / 2); co = u16(loc(cv, 4) + PK, 64) if len(cv) else np.zeros((0, 4), '<u2')
    tr = src['tree']; to = b''      # also those just outside, whose crowns reach in
    if len(tr): tr = tr[(tr[:, 0] > X0 - 9) & (tr[:, 0] < X0 + P + 9) & (tr[:, 1] > Z0 - 9) & (tr[:, 1] < Z0 + P + 9)]
    if len(tr): t = np.c_[loc(tr[:, :2], 2), tr[:, 2:]]; t = t[np.argsort((t[:, 1] // 16) * 32 + t[:, 0] // 16, kind='stable')]; w = np.zeros((len(t), 8), 'u1'); w[:, :4] = np.c_[u16(t[:, 0] + PK), u16(t[:, 1] + PK)].astype('<u2').view('u1').reshape(-1, 4); w[:, 4:] = t[:, 2:]; to = w.T.tobytes()
    inp = lambda x, z: X0 <= x < X0 + P and Z0 <= z < Z0 + P
    fu = b''.join(bytes([t]) + int(y).to_bytes(2, 'little') + u16([x - X0, z - Z0]).tobytes() + bytes([a]) for t, y, x, z, a in src['furn'] if inp(x, z))
    qu = b''.join(bytes([c, len(p)]) + u16((np.array(p) - [X0, Z0] + PK), 64).tobytes() for c, p in src['quad'] if inp(*np.mean(p, 0)))
    do = b''.join(u16([x - X0, z - Z0]).tobytes() + int(y).to_bytes(2, 'little') + bytes([a, k, h]) for x, z, y, a, k, h in src['door'] if inp(x, z))
    ro = b''.join(bytes([b & 255, b >> 8, n & 255, n >> 8]) + int(num).to_bytes(2, 'little') + u16([x - X0, z - Z0, u, v]).tobytes() + bytes([a]) + int(y).to_bytes(2, 'little') + bytes([h, f]) for b, n, num, x, z, u, v, a, y, h, f in src['room'] if inp(x, z))
    s = src['sdf'][q]; s = ((s.astype('i4') // 5) * 5 + 2 * (s > 0)).astype('u1'); D = src['disp'][q].astype('i1')
    parts = dict(disp=D.transpose(2, 0, 1).tobytes(), eid=planes(mp[e]), sdf=s.transpose(2, 0, 1).tobytes(), fac=planes(fo.T), line=planes(lo.T), curb=planes(co.T), tree=to, furn=fu, quad=qu, wall=np.packbits(src['wall'][q]).tobytes(), door=do, room=ro)
    if 'DF' in src:      # sloping decks: 1/254 m above or below the block, for the upper deck and the one under it
        t = src['DF'][:, Z:Z + P, X:X + P]
        if t.any(): parts['df'] = t.astype('i1').tobytes()
    raw = hdr.astype('<u4').tobytes() + cb.astype('<u2').tobytes() + (zz & 255).astype('u1').tobytes() + (zz >> 8).astype('u1').tobytes() + S.astype('u1').tobytes() + runs.T.tobytes() + b''.join(parts.values())
    meta = dict(i=i, j=j, runs=len(runs), nf=len(ids), sizes={k: len(v) for k, v in parts.items() if len(v)}, lamps=[l for l in src['lamps'] if inp(l[0], l[2])], signs=[t for t in src['signs'] if inp(t['p'][0], t['p'][2])], **{k: v for k, v in src.get('more', {}).get((i, j), {}).items()})
    return meta, raw
def b64(raw): return base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()
def write(path, meta, raw):
    z = b64(raw); json.dump([meta, z], open(path, 'w'), ensure_ascii=False, separators=(',', ':')); return len(z)
def read_harbour(web):
    """the harbour as it was exported in one piece, back to arrays"""
    W, D = 2176, 3456; f = lambda n: (lambda a: (a[0], gzip.decompress(base64.b64decode(''.join(a[1:])))))(json.load(open(f'{web}/{n}.json')))
    m, raw = f('world'); m2, x2 = f('extra'); N = W * D; nc = (W // 16) * (D // 16); raw = np.frombuffer(raw, 'u1'); o = nc * 4; hdr = raw[:o].view('<u4'); lo, hi, S = raw[o:o + N], raw[o + N:o + 2 * N], raw[o + 2 * N:o + 3 * N]; o += 3 * N
    v = lo.astype('i4') | hi.astype('i4') << 8; h16 = np.cumsum(np.cumsum(((v >> 1) ^ -(v & 1)).reshape(D, W), 0), 1); HG = (h16 + 8) >> 4; HF = h16 - HG * 16; n0 = m['runs']; R = raw[o:].reshape(4, n0).astype('i4'); ck = np.repeat(np.arange(nc), hdr); rx = (ck % (W // 16)) * 16 + (R[0] & 15); rz = ck // (W // 16) * 16 + (R[0] >> 4); k = np.lexsort((rx, rz)); runs = [a[k] for a in (rx, rz, R[1], R[2], R[3])]
    p = 0; part = {}
    for k, s in m2['sizes'].items(): part[k] = np.frombuffer(x2[p:p + s], 'u1'); p += s + (-s & 3)
    M = (W + 1) * (D + 1); g = lambda k, n: part[k].reshape(2, n); disp = g('disp', M).T.reshape(D + 1, W + 1, 2).view('i1'); e = g('eid', N).astype('u4'); EID = (e[0] | e[1] << 8).reshape(D, W); sdf = g('sdf', N).T.reshape(D, W, 2)
    fac = part['fac'].view('<u2').reshape(-1, 18).astype(float); fac[:, :4] /= 16; fac[:, 10:17] /= 32; line = part['line'].view('<u2').reshape(-1, 6).astype(float); line[:, :4] /= 16; curb = part['curb'].view('<u2').reshape(-1, 4) / 16.
    t = part['tree'].reshape(-1, 8); tree = np.c_[t[:, :4].copy().view('<u2') / 16., t[:, 4:]]; u = lambda b: int.from_bytes(bytes(b), 'little'); fu = part['furn'].reshape(-1, 7); furn = [(int(r[0]), int(r[1]), u(r[2:4]) / 16, u(r[4:6]) / 16, int(r[6])) for r in fu]
    quad = []; q = bytes(part['quad']); p = 0
    while p < len(q): c, n = q[p], q[p + 1]; quad.append((c, [(u(q[p + 2 + 4 * i:p + 4 + 4 * i]) / 16, u(q[p + 4 + 4 * i:p + 6 + 4 * i]) / 16) for i in range(n)])); p += 2 + 4 * n
    door = [(u(r[:2]) / 16, u(r[2:4]) / 16, int(r[4]), int(r[5]), int(r[6]), int(r[7])) for r in part['door'].reshape(-1, 8)]
    room = [(int(r[0]), int(r[1]), u(r[2:4]), u(r[4:6]) / 16, u(r[6:8]) / 16, u(r[8:10]) / 16, u(r[10:12]) / 16, int(r[12]), int(r[13]), int(r[14]), int(r[15])) for r in part['room'].reshape(-1, 16)]
    return dict(x0=0, z0=0, HG=HG, HF=HF, S=S.reshape(D, W), EID=EID, sdf=sdf, disp=disp, wall=np.unpackbits(part['wall'])[:N].reshape(D, W), runs=runs, fac=fac, line=line, curb=curb, tree=tree, furn=furn, quad=quad, door=door, room=room, lamps=m['lamps'], signs=m['signs']), m, m2
def pad(src, w, d):
    """fills an array source up to whole packs with sea bed"""
    o = dict(src); D, W = src['HG'].shape; f = lambda a, v, n=0: np.pad(a, [(0, d + n - a.shape[0]), (0, w + n - a.shape[1])] + [(0, 0)] * (a.ndim - 2), constant_values=v)
    for k, v in dict(HG=1, HF=0, S=src['mud'], EID=0, sdf=0, wall=0).items(): o[k] = f(src[k], v)
    o['disp'] = f(src['disp'], 0, 1); return o
def plaza(s, names):
    """lamps across the waterfront boardwalk, where the street lamps do not reach"""
    HG, S, L = s['HG'], s['S'], s['lamps']; b = names.index('boardwalk'); T = HG.copy(); rx, rz, ry, rn, rid = s['runs']; air = [names.index(n) for n in names if n in ('indoor', 'water', 'rail', 'reed', 'flower_o', 'flower_r', 'post', 'trunk_thin', 'lamp')]; k = ~np.isin(rid, air); np.maximum.at(T, (rz[k], rx[k]), ry[k] + rn[k] - 1); y = L[0][1] - int(HG[L[0][2], L[0][0]])
    for z in range(3066, 3160, 3):
        for x in range(404, 548, 3):
            if S[z, x] == b and T[z, x] <= HG[z, x] and all(S[z + j, x + i] == b for i, j in ((4, 0), (-4, 0), (0, 4), (0, -4))) and all(math.hypot(l[0] - x, l[2] - z) > 17 for l in L): L.append([x, int(HG[z, x]) + y, z])
if __name__ == '__main__':      # the harbour alone: pack.py <folder with world.json> <web folder>
    import sys
    a, web = sys.argv[1:3]; s, m, m2 = read_harbour(a); s['mud'] = m['names'].index('mud'); plaza(s, m['names']); g0 = lambda x, z: int(s['HG'][int(z), int(x)]) + 1; po = m2['port']; po['gy'] = dict(cranes=[g0(*c[:2]) for c in po['cranes']], rtg=[g0(*c[:2]) for c in po['rtg']], sign=max(g0(80, 2626), g0(92, 2640), g0(86, 2632))); s = pad(s, 2560, 3584); os.makedirs(f'{web}/city', exist_ok=True); L = []; t = 0
    for j in range(7):
        for i in range(5): me, raw = cut(s, i, j); me['lifts'] = [l for l in m2['lifts'] if i * P <= l[1] < i * P + P and j * P <= l[2] < j * P + P]; n = write(f'{web}/city/p_{i}_{j}.json', me, raw); L.append([i, j]); t += n
    base = {k: m[k] for k in ('names', 'G', 'marks', 'lat0', 'lon0', 'mlat', 'mlon')}; base.update({k: m2[k] for k in ('rt', 'furn', 'roads', 'port', 'courts')}, packs=L); json.dump(base, open(f'{web}/base.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(L), 'packs', t >> 10, 'KB')
