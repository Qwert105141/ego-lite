"""Joins the eight windows into one world and cuts it again into square pages that the page streams while the player moves.
World metres: x = east of 120.25 E + 2048, z = south of 22.64 N + 1024, so that open sea is left on every side. 16384 x 16384, page 512 m.
base.json   header + gz: everything light (names, signs, marks, roads, harbour, doors, rooms), a 16 m height grid and the distant buildings
p-X-Z.json  [ {page: [gz base64]} ] for a block of 2 x 2 pages"""
import os, json, gzip, base64, struct, numpy as np
from collections import defaultdict
from PIL import Image
from scipy import ndimage as nd
from zones import *
Image.MAX_IMAGE_PIXELS = None
G_, OUT = os.environ['KH_GEO'], os.environ['KH_OUT']; SX, SZ, PG, WW = 2048, 1024, 512, 16384
ORDER = ['z7', 'z8', 'z6', 'z5', 'z4', 'z3', 'z2', 'z1']             # later ones win where two overlap
KEEP = 'z1'                                                          # the flight platform exists once
def load(z):
    a = json.load(open(f'{OUT}/{z}-world.json')); b = json.load(open(f'{OUT}/{z}-extra.json')); g = lambda q: gzip.decompress(base64.b64decode(''.join(q[1:]))); return a[0], np.frombuffer(g(a), 'u1'), b[0], np.frombuffer(g(b), 'u1')
B0x, B0z, B1x, B1z = 2048, 1024, 2048 + 9728, 1024 + 13824            # the box that holds all windows, on page borders
W, D = B1x - B0x, B1z - B0z
H16 = np.full((D, W), 16, 'u2'); names = load('z1')[0]['names']; ID = {n: i for i, n in enumerate(names)}
S = np.full((D, W), ID['mud'], 'u1'); EID = np.zeros((D, W), 'i4'); DSP = np.zeros((D + 1, W + 1, 2), 'i1'); SDF = np.full((D, W, 2), 255, 'u1'); WAL = np.zeros((D, W), bool); OWN = np.zeros((D >> 4, W >> 4), 'i1'); RUN = {}; TOPC = np.zeros((D, W, 3), 'u1')
FAC, TREE, FURN, LINE, CURB, QUAD, DOOR, ROOM = [], [], [], [], [], [], [], []; nfac = 0
base = dict(names=names, H=200, G=None, lamps=[], signs=[], marks=[], courts=[], lifts=[], rt=[], furn=None, roads=dict(n=[], e=[]), zones={}, port=dict(cranes=[], ships=[], yards=[], rtg=[], roofs=[], models=[], boats=[], pods=[], bridge=None, tram=[], jibs=[], ribs=[], pts=dict(shops=[], market=[])))
# ---- ground outside the windows, from the 32 m grid
fh, fr = (lambda a: (a[0], np.frombuffer(gzip.decompress(base64.b64decode(a[1])), 'u1')))(json.load(open(f'{OUT}/far.json'))); n_ = fh['nx'] * fh['nz']; fgr, fbh, fbf, flo, fhi = [fr[i * n_:(i + 1) * n_].reshape(fh['nz'], fh['nx']) for i in range(5)]
zz, xx = np.arange(D) + B0z - SZ, np.arange(W) + B0x - SX; fi, fj = np.clip((zz - fh['z0']) // 32, 0, fh['nz'] - 1), np.clip((xx - fh['x0']) // 32, 0, fh['nx'] - 1)
g_ = fgr[np.ix_(fi, fj)]; land = g_ > 0; H16[land] = (g_[land].astype(int) - 1) * 16; S[land] = ID['paver']; del g_, land
in_plat = lambda x, z, ox, oz, m=0: (x >= 556 + ox - m) & (x <= 1310 + ox + m) & (z >= 8 + oz - m) & (z <= 154 + oz + m)
RT = {}; stats = {}
def rt_id(n):
    if n not in RT: RT[n] = len(RT)
    return RT[n]
for z in ORDER:
    nm, x0, z0, zw, zd = ZONES[z]; m, raw, m2, x2 = load(z); N = zw * zd; cx, cz = zw >> 4, zd >> 4; ox, oz = m['off']; X, Z = x0 + SX, z0 + SZ; plat = z != KEEP
    bx, bz = X - B0x, Z - B0z; sl = (slice(bz, bz + zd), slice(bx, bx + zw)); assert m['names'] == names and (base['furn'] is None or base['furn'] == m2['furn']); base['furn'] = m2['furn']; base['G'] = m['G']
    hdr = raw[:cx * cz * 4].view('<u4').astype(int); o = cx * cz * 4; v = raw[o:o + N].astype('i4') | raw[o + N:o + 2 * N].astype('i4') << 8; h = np.cumsum(np.cumsum((v >> 1 ^ -(v & 1)).reshape(zd, zw), 1), 0).astype('u2'); s = raw[o + 2 * N:o + 3 * N].reshape(zd, zw).copy(); o += 3 * N; n0 = m['runs']; R = raw[o:o + 4 * n0].reshape(4, n0).T
    p = 0; P = {}
    for k, n in m2['sizes'].items(): P[k] = x2[p:p + n]; p += n + (-n & 3)
    M = (zw + 1) * (zd + 1); disp = np.stack([P['disp'][:M], P['disp'][M:]], -1).view('i1').reshape(zd + 1, zw + 1, 2); eid = (P['eid'][:N].astype('i4') | P['eid'][N:].astype('i4') << 8).reshape(zd, zw); sdf = np.stack([P['sdf'][:N], P['sdf'][N:]], -1).reshape(zd, zw, 2); wal = np.unpackbits(P['wall'])[:N].reshape(zd, zw).astype(bool)
    u2 = lambda k, c: P[k].view('<u2').reshape(-1, c).astype('i4').copy(); inZ1 = (lambda x, zc: (x >= 1280) & (zc >= 1488)) if z == 'z7' else (lambda x, zc: np.zeros(np.shape(x), bool))
    bad = lambda x, zc, m_=0: (in_plat(x, zc, ox, oz, m_) if plat else np.zeros(np.shape(x), bool)) | inZ1(np.asarray(x) + x0, np.asarray(zc) + z0)   # local metres
    ch_off = np.concatenate([[0], np.cumsum(hdr)]); pm = np.zeros((zd, zw), bool)
    if plat: pm[max(0, 8 + oz):154 + oz + 1, max(0, 556 + ox):1310 + ox + 1] = 1; h[pm] = 16; s[pm] = ID['mud']; eid[pm] = 0; wal[pm] = 0; sdf[pm] = 255; disp = disp.copy(); disp[:-1, :-1][pm] = 0
    keep = np.ones((zd, zw), bool)
    if z == 'z7': keep[1488 - z0:, 1280 - x0:] = 0
    H16[sl][keep] = h[keep]; S[sl][keep] = s[keep]; e_ = np.where(eid > 0, eid + nfac, 0); EID[sl][keep] = e_[keep]; SDF[sl][keep] = sdf[keep]; WAL[sl][keep] = wal[keep]
    DSP[bz:bz + zd + 1, bx:bx + zw + 1][np.pad(keep, ((0, 1), (0, 1)), mode='edge')] = disp[np.pad(keep, ((0, 1), (0, 1)), mode='edge')]
    TOPC[sl][keep] = np.asarray(Image.open(f'{G_}/{z}/top.png').convert('RGB'))[keep]; TOPC[sl][pm] = (62, 95, 112)
    for k in range(cx * cz):
        c, r = k % cx, k // cx; gc, gr = (X >> 4) + c, (Z >> 4) + r
        if not keep[r * 16, c * 16]: continue
        q = R[ch_off[k]:ch_off[k + 1]]
        if plat and len(q) and pm[r * 16:r * 16 + 16, c * 16:c * 16 + 16].any(): q = q[~pm[r * 16 + (q[:, 0].astype(int) >> 4), c * 16 + (q[:, 0].astype(int) & 15)]]
        RUN[gr, gc] = q
    F = u2('fac', 18); F[:, [0, 2]] += X * 16; F[:, [1, 3]] += Z * 16; FAC.append(F); nfac += len(F)
    t = P['tree'].reshape(-1, 8); tx, tz = t[:, 0:2].copy().view('<u2')[:, 0] / 16, t[:, 2:4].copy().view('<u2')[:, 0] / 16; ok = ~bad(tx, tz); TREE.append(np.concatenate([np.stack([tx + X, tz + Z], 1)[ok], t[ok, 4:].astype(float)], 1))
    f = P['furn'].reshape(-1, 7); fx, fz = f[:, 2:4].copy().view('<u2')[:, 0] / 16, f[:, 4:6].copy().view('<u2')[:, 0] / 16; ok = ~bad(fx, fz); FURN.append(np.stack([f[:, 0], f[:, 1], fx + X, fz + Z, f[:, 6]], 1)[ok])
    l = u2('line', 6); ok = ~bad((l[:, 0] + l[:, 2]) / 32, (l[:, 1] + l[:, 3]) / 32); l = l[ok]; l[:, [0, 2]] += X * 16; l[:, [1, 3]] += Z * 16; LINE.append(l)
    c = u2('curb', 4); ok = ~bad((c[:, 0] + c[:, 2]) / 32, (c[:, 1] + c[:, 3]) / 32); c = c[ok]; c[:, [0, 2]] += X * 16; c[:, [1, 3]] += Z * 16; CURB.append(c)
    q = P['quad'].tobytes(); i = 0
    while i < len(q):
        i_, n = q[i], q[i + 1]; pts = np.array(struct.unpack_from(f'<{n * 2}H', q, i + 2)).reshape(-1, 2); i += 2 + 4 * n; cc = pts.mean(0) / 16
        if not bad(cc[0], cc[1]): QUAD.append((i_, pts + [X * 16, Z * 16]))
    d = P['door'].reshape(-1, 8).astype(int).tolist()
    for r in d:
        x, zc = (r[0] | int(r[1]) << 8) / 16, (r[2] | int(r[3]) << 8) / 16
        if not bad(x, zc): DOOR.append([x + X, zc + Z, *r[4:]])
    rn = [rt_id(n) for n in m2['rt']]; r_ = P['room'].reshape(-1, 16)
    for r in r_.copy():
        q = r.view('<u2'); x, zc = q[2] / 16, q[3] / 16
        if not bad(x, zc): ROOM.append([int(r[0]), rn[r[1]], int(q[1]), x + X, zc + Z, q[4] / 16, q[5] / 16, *map(int, r[12:16])])
    rib = P['rib'].view('<u2').reshape(-1, 8).astype(float) / [16, 16, 64, 16, 16, 64, 64, 1]
    base['port']['ribs'] += [[round(a + X, 2), round(b + Z, 2), c, round(d_ + X, 2), round(e + Z, 2), f_, g, int(i)] for a, b, c, d_, e, f_, g, i in rib.tolist() if not bad((a + d_) / 2, (b + e) / 2)]
    R2 = lambda v, n=2: round(float(v), n)
    base['lamps'] += [[q[0] + X, q[1], q[2] + Z] for q in m['lamps'] if not bad(q[0], q[2])]
    for q in m['signs']:
        if not bad(q['p'][0], q['p'][2]): base['signs'].append({**q, 'p': [R2(q['p'][0] + X), q['p'][1], R2(q['p'][2] + Z)]})
    for q in m['marks']:
        if not bad(q['x'], q['z'], 14): base['marks'].append({**q, 'x': q['x'] + X, 'z': q['z'] + Z, 'q': z})
    base['courts'] += [{**q, 'x': R2(q['x'] + X), 'z': R2(q['z'] + Z)} for q in m2['courts'] if not bad(q['x'], q['z'])]; bi = 1000 * int(z[1])
    base['lifts'] += [[q[0] + bi, R2(q[1] + X), R2(q[2] + Z), *q[3:]] for q in m2['lifts'] if not bad(q[1], q[2])]
    a0 = len(base['roads']['n']); nd_ = m2['roads']['n']; base['roads']['n'] += [[R2(q[0] + X, 1), R2(q[1] + Z, 1), *q[2:]] for q in nd_]; dead = [bool(bad(q[0], q[1])) for q in nd_]; base['roads']['e'] += [[q[0] + a0, q[1] + a0, *q[2:]] for q in m2['roads']['e'] if not dead[q[0]] and not dead[q[1]]]
    p_ = m2['port']; pt = base['port']; gy = lambda x, zc: R2(h[int(np.clip(zc, 0, zd - 1)), int(np.clip(x, 0, zw - 1))] / 16 + 1)
    pt['cranes'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:], gy(q[0], q[1])] for q in p_['cranes']]; pt['rtg'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:], gy(q[0], q[1])] for q in p_['rtg']]
    for k in ('ships', 'yards'): pt[k] += [{**q, 'x': R2(q['x'] + X), 'z': R2(q['z'] + Z)} for q in p_[k] if not inZ1(q['x'] + x0, q['z'] + z0)]
    pt['roofs'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:]] for q in p_['roofs'] if not bad(q[0], q[1])]; pt['boats'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:]] for q in p_['boats'] if not inZ1(q[0] + x0, q[1] + z0)]; pt['pods'] += [[R2(q[0] + X), R2(q[1] + Z)] for q in p_['pods'] if not inZ1(q[0] + x0, q[1] + z0)]; pt['jibs'] += [[q[0] + X, q[1] + Z, q[2]] for q in p_['jibs']]
    pt['models'] += [[q[0], R2(q[1] + X), max(q[2], gy(q[1], q[3])) if q[0] in ('lred', 'lgreen') else q[2], R2(q[3] + Z), *q[4:]] for q in p_['models'] if not bad(q[1], q[3])]
    pt['tram'] += [[R2(v + (Z if i & 1 else X), 1) for i, v in enumerate(q)] for q in p_['tram']]
    if p_['bridge'] and 'x' in p_['bridge']: q = p_['bridge']; pt['bridge'] = {**q, 'x': q['x'] + X, 'z': q['z'] + Z, 'c': [v + (Z if i & 1 else X) for i, v in enumerate(q['c'])]}
    T = p_['pts']; sh = lambda q: q and [R2(q[0] + X), R2(q[1] + Z)]
    pt['pts']['shops'] += [{**q, 'z': z, 'c': sh(q['c']), 'q': sh(q['q']), 'o': sh(q['o'])} for q in T['shops'] if not bad(*q['c'])]; pt['pts']['market'] += [{**q, 'x': q['x'] + X, 'z': q['z'] + Z, 's': [[R2(a + X), R2(b + Z), c] for a, b, c in q['s']]} for q in T['market']]
    if 'sky85' in T: q = T['sky85']; pt['pts']['sky85'] = [R2(q[0] + X), R2(q[1] + Z), *q[2:]]
    for k in ('range', 'pad', 'deck'):
        if k in T: pt['pts'][k] = [T[k][0] + X, T[k][1] + Z, *T[k][2:]]
    for k in ('heli', 'silos'):
        if k in T: pt['pts'][k] = [[a + X, b + Z] for a, b in T[k]]
    if 'console' in T: pt['pts']['console'] = [[a + X, b, c + Z, k] for a, b, c, k in T['console']]
    if z == KEEP: base['off'] = [ox + X, oz + Z]
    base['zones'][z] = [nm, X, Z, zw, zd]; print(z, 'joined', flush=True)
FAC = np.concatenate(FAC); TREE = np.concatenate(TREE); FURN = np.concatenate(FURN); LINE = np.concatenate(LINE); CURB = np.concatenate(CURB); base['rt'] = list(RT); base['zones'] = {k: base['zones'][k] for k in sorted(base['zones'])}
# ---- roads: join the ends that two windows cut apart
N_, E_ = np.array([q[:2] for q in base['roads']['n']]), base['roads']['e']; deg = np.zeros(len(N_), int)
for e in E_:
    if e[5]: deg[e[0]] += 1; deg[e[1]] += 1
edge = np.zeros(len(N_), bool); zone_of = np.full(len(N_), -1)
for i, (z, (nm, x, zz_, w, d)) in enumerate(base['zones'].items()):
    ins = (N_[:, 0] >= x - 1) & (N_[:, 0] <= x + w + 1) & (N_[:, 1] >= zz_ - 1) & (N_[:, 1] <= zz_ + d + 1); m = 26; near = (N_[:, 0] < x + m) | (N_[:, 0] > x + w - m) | (N_[:, 1] < zz_ + m) | (N_[:, 1] > zz_ + d - m); edge |= ins & near
from scipy.spatial import cKDTree
used = {i for e in E_ for i in e[:2]}; near = np.array([i for i in np.nonzero(edge)[0] if i in used]); T = cKDTree(N_[near]); nz = []; a = 0
for z in ORDER: a += len(load(z)[2]['roads']['n']); nz.append(a)
zone_of = np.searchsorted(nz, np.arange(len(N_)), side='right'); wd = defaultdict(lambda: (4, 0, 2))
for e in E_:
    for i in e[:2]: wd[i] = max(wd[i], (e[2], -e[4], e[4]))
links = set(); done = set()
for i in near[np.argsort(deg[near])]:
    if deg[i] > 1 or i in done: continue
    c = [(np.hypot(*(N_[j] - N_[i])), j) for j in near[T.query_ball_point(N_[i], 40)] if zone_of[j] != zone_of[i] and abs((base['roads']['n'][i] + [8.9])[2] - (base['roads']['n'][j] + [8.9])[2]) < 3]
    if c: dd, j = min(c); links.add((min(i, j), max(i, j))); done |= {i, j}
for i, j in links: w, _, c = min(wd[i], wd[j]); E_.append([int(i), int(j), w, 0, c, 1])
used = sorted({i for e in E_ for i in e[:2]}); ren = {i: k for k, i in enumerate(used)}; base['roads'] = dict(n=[base['roads']['n'][i] for i in used], e=[[ren[e[0]], ren[e[1]], *e[2:]] for e in E_]); print('road nodes', len(used), 'edges', len(E_), 'links over seams', len(links))
# ---- pages
HG = ((H16.astype('i4') + 8) >> 4).astype('u1'); pages = {}; plain = lambda b: gzip.compress(b, 9, mtime=0); tr = [(q, int(HG[int(q[1]) - B0z, int(q[0]) - B0x]) + 1) for q in TREE]; tp = defaultdict(list); ftp = defaultdict(list)
for q, y in tr:
    a, b = int(q[0]) >> 9, int(q[1]) >> 9; tp[a, b].append(q); r = int(q[2] / 30 + 2)
    for i in {int(q[0] - r) >> 9, int(q[0] + r) >> 9}:
        for j in {int(q[1] - r) >> 9, int(q[1] + r) >> 9}:
            if (i, j) != (a, b): ftp[i, j].append((q, y))
grp = lambda A, x, z: (lambda d: [d.__getitem__((int(a) >> 9, int(b) >> 9)).append(q) for q, a, b in zip(A, x, z)] and d or d)(defaultdict(list))
fu, li, cu, qu = grp(FURN, FURN[:, 2], FURN[:, 3]), grp(LINE, (LINE[:, 0] + LINE[:, 2]) / 32, (LINE[:, 1] + LINE[:, 3]) / 32), grp(CURB, (CURB[:, 0] + CURB[:, 2]) / 32, (CURB[:, 1] + CURB[:, 3]) / 32), grp(QUAD, [q[1][:, 0].mean() / 16 for q in QUAD], [q[1][:, 1].mean() / 16 for q in QUAD])
i2 = lambda a: np.clip(np.round(np.asarray(a, float)), -32768, 32767).astype('<i2').tobytes(); pad = lambda b: b + bytes(-len(b) & 3); index = {}; packs = defaultdict(dict); mf = 0
for b in range(B0z >> 9, B1z >> 9):
    for a in range(B0x >> 9, B1x >> 9):
        x, z = a * PG - B0x, b * PG - B0z; sl = (slice(z, z + PG), slice(x, x + PG)); h = H16[sl].astype('i4'); s = S[sl]
        if (h == 16).all() and (s == ID['mud']).all() and not any((r, c) in RUN and len(RUN[r, c]) for r in range(b * 32, b * 32 + 32) for c in range(a * 32, a * 32 + 32)): continue   # open sea needs no file
        px, pz = a * PG, b * PG; dv = np.diff(np.diff(h, axis=0, prepend=0), axis=1, prepend=0); zg = (dv << 1 ^ dv >> 31).astype('u2'); rl = [RUN.get((b * 32 + k // 32, a * 32 + k % 32), np.zeros((0, 4), 'u1')) for k in range(1024)]; hdr = np.array([len(r) for r in rl], '<u2'); rr = np.concatenate(rl)
        e = EID[sl]; u = np.unique(e); u = u[u > 0]; u = np.unique(np.concatenate([u, u - 1, u + 1])); u = u[(u > 0) & (u <= len(FAC))]; c_ = FAC[u - 1][:, :2] / 16 - [px + 256, pz + 256]; u = u[np.abs(c_).max(1) < 1700] if len(u) else u; loc = np.searchsorted(u, e) + 1; loc[e == 0] = 0; loc = loc.astype('u2'); F = FAC[u - 1].copy(); F[:, [0, 2]] -= px * 16; F[:, [1, 3]] -= pz * 16; mf = max(mf, len(u)); assert len(F) == 0 or np.abs(F[:, :4]).max() < 32768, (a, b)
        t = np.array(tp.get((a, b), np.zeros((0, 6)))); tb = b''.join(struct.pack('<HH4B', round((q[0] - px) * 16) & 65535, round((q[1] - pz) * 16) & 65535, *map(int, q[2:])) for q in t); fb = b''.join(struct.pack('<hh6B', round((q[0] - px) * 16), round((q[1] - pz) * 16), *map(int, q[2:]), y, 0) for q, y in ftp.get((a, b), []))
        fub = b''.join(struct.pack('<BBHHB', int(q[0]), int(q[1]), min(8191, round((q[2] - px) * 16)), min(8191, round((q[3] - pz) * 16)), int(q[4])) for q in fu.get((a, b), []))
        ln = np.array(li.get((a, b), np.zeros((0, 6)))); ln = ln - [px * 16, pz * 16, px * 16, pz * 16, 0, 0]; cb = np.array(cu.get((a, b), np.zeros((0, 4)))) - [px * 16, pz * 16, px * 16, pz * 16]; qb = b''.join(bytes([i, len(p)]) + i2(p - [px * 16, pz * 16]) for i, p in qu.get((a, b), []))
        dsp = DSP[z:z + PG, x:x + PG]; sd = SDF[sl]; part = [('run', hdr.tobytes()), ('h', (zg & 255).astype('u1').tobytes() + (zg >> 8).astype('u1').tobytes()), ('s', s.tobytes()), ('r', rr.T.tobytes()), ('d', dsp[..., 0].tobytes() + dsp[..., 1].tobytes()), ('e', (loc & 255).astype('u1').tobytes() + (loc >> 8).astype('u1').tobytes()), ('sd', sd[..., 0].tobytes() + sd[..., 1].tobytes()), ('w', np.packbits(WAL[sl]).tobytes()), ('f', i2(np.where(F > 32767, F - 65536, F))), ('t', tb), ('ft', fb), ('fu', fub), ('l', i2(ln)), ('c', i2(cb)), ('q', qb)]
        js = json.dumps([[k, len(v)] for k, v in part], separators=(',', ':')).encode(); js += b' ' * (-len(js) & 3); buf = struct.pack('<I', len(js)) + js + b''.join(pad(v) for _, v in part)
        packs[a >> 1, b >> 1][b * 32 + a] = base64.b64encode(plain(buf)).decode(); index[b * 32 + a] = len(u)
for f in os.listdir(OUT):
    if f.startswith('p-'): os.remove(f'{OUT}/{f}')
tot = 0
for (a, b), v in packs.items(): f = f'{OUT}/p-{a}-{b}.json'; json.dump(v, open(f, 'w'), separators=(',', ':')); tot += os.path.getsize(f)
base['pages'] = index; print('pages', len(index), 'packs', len(packs), 'MB', round(tot / 1e6, 2), 'biggest', max(os.path.getsize(f'{OUT}/p-{a}-{b}.json') for a, b in packs), 'max facades in a page', mf, flush=True)
np.save(f'{G_}/merged_tree.npy', TREE); np.savez(f'{G_}/merged.npz', H16=H16, S=S, EID=EID > 0, TOPC=TOPC); np.save(f'{G_}/merged_fac.npy', FAC)
import pickle; pickle.dump((base, RUN, DOOR, ROOM, (B0x, B0z, B1x, B1z)), open(f'{G_}/merged.pkl', 'wb'))
