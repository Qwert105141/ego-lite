"""Joins the eight windows into one world and cuts it again into square pages that the page streams while the player moves.
World metres: x = east of 120.25 E + 2048, z = south of 22.64 N + 1024, so that open sea is left on every side. 16384 x 16384, page 512 m.
base.json   header + gz: everything light (names, signs, marks, roads, harbour, doors, rooms), a 16 m height grid and the distant buildings
p-X-Z.json  [ {page: [gz base64]} ] for a block of 2 x 2 pages"""
import os, json, gzip, base64, struct, pickle, collections, numpy as np
from collections import defaultdict
from PIL import Image
from scipy import ndimage as nd
from zones import *
Image.MAX_IMAGE_PIXELS = None
G_, OUT = os.environ['KH_GEO'], os.environ['KH_OUT']; SX, SZ, PG, WW = 2048, 1024, 512, 16384
ORDER = [*LIGHT, 'z14', 'z13', 'z12', 'z11', 'z10', 'z9', 'z7', 'z8', 'z6', 'z5', 'z4', 'z3', 'z2', 'z1']             # later ones win where two overlap
KEEP = 'z8'                                                          # the flight platform exists once: as the air field of the offshore base
def load(z):
    a = json.load(open(f'{OUT}/{z}-world.json')); b = json.load(open(f'{OUT}/{z}-extra.json')); g = lambda q: gzip.decompress(base64.b64decode(''.join(q[1:]))); return a[0], np.frombuffer(g(a), 'u1'), b[0], np.frombuffer(g(b), 'u1')
B0x, B0z, B1x, B1z = 0, 1024, 12800, 1024 + 13824            # the box that holds all windows, on page borders
W, D = B1x - B0x, B1z - B0z
H16 = np.full((D, W), 16, 'u2'); names = load('z1')[0]['names']; ID = {n: i for i, n in enumerate(names)}
S = np.full((D, W), ID['mud'], 'u1'); EID = np.zeros((D, W), 'i4'); DSP = np.zeros((D + 1, W + 1, 2), 'i1'); SDF = np.full((D, W, 2), 255, 'u1'); WAL = np.zeros((D, W), bool); OWN = np.zeros((D >> 4, W >> 4), 'i1'); RUN = {}; TOPC = np.zeros((D, W, 3), 'u1')
FAC, TREE, FURN, LINE, CURB, QUAD, DOOR, ROOM = [], [], [], [], [], [], [], []; HID = []; nfac = 0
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
def light(z, R, hdr, zw, zd, cx):
    """The city behind the port: every building becomes one solid block under its real facades; trees stay as trees, nothing inside is kept."""
    from rasterio.features import rasterize
    B = pickle.load(open(f'{G_}/{z}/s5.pkl', 'rb')); P_ = [(b['p'], i + 1) for i, b in enumerate(B) if not b['p'].is_empty]; lab = rasterize(P_, out_shape=(zd, zw), dtype='int32') if P_ else np.zeros((zd, zw), 'i4')
    k = np.repeat(np.arange(len(hdr)), hdr); i = R[:, 0].astype(int); r, c = (k // cx) * 16 + (i >> 4), (k % cx) * 16 + (i & 15); y0, top, mat = R[:, 1].astype(int), R[:, 1].astype(int) + R[:, 2], R[:, 3].astype(int); L = lab[r, c]; n = len(B) + 1
    hi = np.zeros((zd, zw), 'i4'); np.maximum.at(hi, (r, c), np.where(_LEAF[mat], 0, top)); H_ = np.zeros(n, 'i4'); cells = np.nonzero((lab > 0) & (hi > 9)); q = lab[cells]; o = np.lexsort((hi[cells], q)); qs, hs = q[o], hi[cells][o]; u, s_, cn = np.unique(qs, return_index=True, return_counts=True); H_[u] = hs[s_ + cn // 2]      # the height most of the roof has
    def most(sel): w = np.zeros((n, 256), 'i4'); np.add.at(w, (L[sel], mat[sel]), 1); return w.argmax(1), w.max(1) > 0
    wm, wk = most((L > 0) & (y0 <= 10) & (top > 10) & _WALL[mat]); tm, tk = most((L > 0) & (top == H_[L]) & ~_LEAF[mat]); wm = np.where(wk, wm, ID['town_white']); tm = np.where(tk, tm, wm)
    keep_ = (L == 0) & ~_LEAF[mat]; out = R[keep_]; ko = k[keep_]; zi, xi = cells; l = lab[cells]; kk = (zi >> 4) * cx + (xi >> 4); ii = (zi & 15) << 4 | xi & 15; hh = H_[l]; base_ = np.stack([ii, np.full(len(l), 8), np.maximum(1, hh - 9), wm[l]], 1); roof = np.stack([ii, np.maximum(9, hh - 1), np.ones(len(l), int), tm[l]], 1)
    A = np.concatenate([out, base_.astype('u1'), roof.astype('u1')]); K_ = np.concatenate([ko, kk, kk]); o = np.argsort(K_, kind='stable'); return A[o], np.bincount(K_, minlength=len(hdr)), np.where((lab > 0) & (hi > 9), H_[lab], 0)
def unseen(F, top):
    """Walls with a house as high or higher right against them on the other side (rows of townhouses): nobody can ever see those."""
    x0, z0, x1, z1 = F[:, :4].T / 16; dx, dz = x1 - x0, z1 - z0; l = np.maximum(np.hypot(dx, dz), 1e-3); nx, nz = -dz / l, dx / l; t_ = F[:, 4] + F[:, 5]; out = np.ones((2, len(F)), bool)
    at = lambda x, z: top[np.clip(z.astype(int), 0, top.shape[0] - 1), np.clip(x.astype(int), 0, top.shape[1] - 1)]
    for s in (0, 1):
        for t in (.08, .3, .5, .7, .92): out[s] &= np.maximum(*[at(x0 + dx * t + nx * o * (1 - 2 * s), z0 + dz * t + nz * o * (1 - 2 * s)) for o in (.8, 1.7)]) >= t_ - 1
    return out.all(0)
_LEAF = np.zeros(256, bool); _LEAF[[ID[n] for n in names if n in ('air', 'indoor', 'rail', 'reed', 'flower_o', 'flower_r', 'post', 'trunk_thin', 'lamp', 'trunk', 'palmtrunk', 'hedge', 'ceil_light') or n.startswith('leaf_')]] = True; _WALL = np.zeros(256, bool); _WALL[[ID[n] for n in names if n.startswith(('town_', 'steel_', 'wall_', 'brick_')) or n in ('concrete', 'cream', 'marble')]] = True
for z in ORDER:
    nm, x0, z0, zw, zd = ZONES[z]; m, raw, m2, x2 = load(z); N = zw * zd; cx, cz = zw >> 4, zd >> 4; ox, oz = m['off']; X, Z = x0 + SX, z0 + SZ; plat = z != KEEP
    bx, bz = X - B0x, Z - B0z; sl = (slice(bz, bz + zd), slice(bx, bx + zw)); assert m['names'] == names and (base['furn'] is None or base['furn'] == m2['furn']); base['furn'] = m2['furn']; base['G'] = m['G']
    hdr = raw[:cx * cz * 4].view('<u4').astype(int); o = cx * cz * 4; v = raw[o:o + N].astype('i4') | raw[o + N:o + 2 * N].astype('i4') << 8; h = np.cumsum(np.cumsum((v >> 1 ^ -(v & 1)).reshape(zd, zw), 1), 0).astype('u2'); s = raw[o + 2 * N:o + 3 * N].reshape(zd, zw).copy(); o += 3 * N; n0 = m['runs']; R = raw[o:o + 4 * n0].reshape(4, n0).T
    if z in LIGHT: R, hdr, top_ = light(z, R, hdr, zw, zd, cx)
    p = 0; P = {}
    for k, n in m2['sizes'].items(): P[k] = x2[p:p + n]; p += n + (-n & 3)
    if z in LIGHT: P['disp'] = np.zeros_like(P['disp']); P['sdf'] = np.full_like(P['sdf'], 255); P.update({k: P[k][:0] for k in ('furn', 'curb', 'quad', 'door', 'room')}); m2['lifts'] = []
    M = (zw + 1) * (zd + 1); disp = np.stack([P['disp'][:M], P['disp'][M:]], -1).view('i1').reshape(zd + 1, zw + 1, 2); eid = sum(P['eid'][i * N:(i + 1) * N].astype('i4') << 8 * i for i in range(len(P['eid']) // N)).reshape(zd, zw); sdf = np.stack([P['sdf'][:N], P['sdf'][N:]], -1).reshape(zd, zw, 2); wal = np.unpackbits(P['wall'])[:N].reshape(zd, zw).astype(bool)
    u2 = lambda k, c: P[k].view('<u2').reshape(-1, c).astype('i4').copy(); inZ1 = (lambda x, zc: (x >= 1280) & (zc >= 1488)) if z == 'z7' else (lambda x, zc: np.zeros(np.shape(x), bool))
    bad = lambda x, zc, m_=0: (in_plat(x, zc, ox, oz, m_) if plat else np.zeros(np.shape(x), bool)) | inZ1(np.asarray(x) + x0, np.asarray(zc) + z0)   # local metres
    ch_off = np.concatenate([[0], np.cumsum(hdr)]); pm = np.zeros((zd, zw), bool); up = lambda x, zc: 0
    if z == 'z8':      # the base was built as if on a quay: now every column of its decks goes up, with all that stands on it or hangs in it
        import navy_plan as NP; q_ = np.load(f'{G_}/z8/s4a.npz'); LF = np.where(q_['water'], 0., NP.lift(zw, zd)); del q_; h = (h + np.round(LF * 16)).astype('u2'); LI = np.round(LF).astype(int)
        k_ = np.repeat(np.arange(cx * cz), hdr); R = R.copy(); R[:, 1] = R[:, 1] + LI[(k_ // cx) * 16 + (R[:, 0] >> 4), (k_ % cx) * 16 + (R[:, 0] & 15)]
        up = lambda x, zc: int(LI[int(min(zd - 1, max(0, zc))), int(min(zw - 1, max(0, x)))])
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
    F = u2('fac', 18); HID.append(unseen(F, top_) if z in LIGHT else np.zeros(len(F), bool)); z in LIGHT and print(z, 'walls', len(F), 'hidden', round(HID[-1].mean(), 2)); 
    if z == 'z8':      # a wall belongs to the column on its inner side: the higher of the two
        for f_ in F: a_, b_ = (f_[0] + f_[2]) / 32, (f_[1] + f_[3]) / 32; f_[4] += max(up(a_ + i_, b_ + j_) for i_, j_ in ((.6, 0), (-.6, 0), (0, .6), (0, -.6)))
    F[:, [0, 2]] += X * 16; F[:, [1, 3]] += Z * 16; FAC.append(F); nfac += len(F)
    t = P['tree'].reshape(-1, 8); tx, tz = t[:, 0:2].copy().view('<u2')[:, 0] / 16, t[:, 2:4].copy().view('<u2')[:, 0] / 16; ok = ~bad(tx, tz); TREE.append(np.concatenate([np.stack([tx + X, tz + Z], 1)[ok], t[ok, 4:].astype(float)], 1))
    f = P['furn'].reshape(-1, 7); fx, fz = f[:, 2:4].copy().view('<u2')[:, 0] / 16, f[:, 4:6].copy().view('<u2')[:, 0] / 16; ok = ~bad(fx, fz); fy_ = f[:, 1].astype(int) + np.array([up(a_, b_) for a_, b_ in zip(fx, fz)], int) if z == 'z8' else f[:, 1]; FURN.append(np.stack([f[:, 0], fy_, fx + X, fz + Z, f[:, 6]], 1)[ok])
    l = u2('line', 6); ok = ~bad((l[:, 0] + l[:, 2]) / 32, (l[:, 1] + l[:, 3]) / 32); l = l[ok]; l[:, [0, 2]] += X * 16; l[:, [1, 3]] += Z * 16; LINE.append(l)
    c = u2('curb', 4); ok = ~bad((c[:, 0] + c[:, 2]) / 32, (c[:, 1] + c[:, 3]) / 32); c = c[ok]; c[:, [0, 2]] += X * 16; c[:, [1, 3]] += Z * 16; CURB.append(c)
    q = P['quad'].tobytes(); i = 0
    while i < len(q):
        i_, n = q[i], q[i + 1]; pts = np.array(struct.unpack_from(f'<{n * 2}H', q, i + 2)).reshape(-1, 2); i += 2 + 4 * n; cc = pts.mean(0) / 16
        if not bad(cc[0], cc[1]): QUAD.append((i_, pts + [X * 16, Z * 16]))
    d = P['door'].reshape(-1, 8).astype(int).tolist()
    for r in d:
        x, zc = (r[0] | int(r[1]) << 8) / 16, (r[2] | int(r[3]) << 8) / 16
        if not bad(x, zc): DOOR.append([x + X, zc + Z, r[4] + up(x, zc), *r[5:]])
    rn = [rt_id(n) for n in m2['rt']]; r_ = P['room'].reshape(-1, 16)
    for r in r_.copy():
        q = r.view('<u2'); x, zc = q[2] / 16, q[3] / 16
        if not bad(x, zc): ROOM.append([rn[r[0]], rn[r[1]], int(q[1]), x + X, zc + Z, q[4] / 16, q[5] / 16, int(r[12]), int(r[13]) + up(x, zc), int(r[14]), int(r[15])])
    rib = P['rib'].view('<u2').reshape(-1, 8).astype(float) / [16, 16, 64, 16, 16, 64, 64, 1]
    base['port']['ribs'] += [[round(a + X, 2), round(b + Z, 2), c, round(d_ + X, 2), round(e + Z, 2), f_, g, int(i)] for a, b, c, d_, e, f_, g, i in rib.tolist() if not bad((a + d_) / 2, (b + e) / 2)]
    R2 = lambda v, n=2: round(float(v), n)
    base['lamps'] += [[q[0] + X, q[1] + up(q[0], q[2]), q[2] + Z] for q in m['lamps'] if not bad(q[0], q[2])]
    for q in m['signs']:
        if not bad(q['p'][0], q['p'][2]): base['signs'].append({**q, 'p': [R2(q['p'][0] + X), q['p'][1] + up(q['p'][0], q['p'][2]), R2(q['p'][2] + Z)]})
    for q in m['marks']:
        if z not in LIGHT and not bad(q['x'], q['z'], 14): base['marks'].append({**q, 'x': q['x'] + X, 'z': q['z'] + Z, 'y': q['y'] + up(q['x'], q['z']), 'q': PART_OF.get(z, z)})
    base['courts'] += [{**q, 'x': R2(q['x'] + X), 'z': R2(q['z'] + Z)} for q in m2['courts'] if not bad(q['x'], q['z'])]; bi = 1000 * int(z[1])
    base['lifts'] += [[rn[q[0]], R2(q[1] + X), R2(q[2] + Z), q[3], q[4] + up(q[1], q[2]), *q[5:]] for q in m2['lifts'] if not bad(q[1], q[2])]
    a0 = len(base['roads']['n']); nd_ = m2['roads']['n']; base['roads']['n'] += [[R2(q[0] + X, 1), R2(q[1] + Z, 1), *q[2:]] for q in nd_]; dead = [bool(bad(q[0], q[1])) for q in nd_]; base['roads']['e'] += [[q[0] + a0, q[1] + a0, *q[2:]] for q in m2['roads']['e'] if not dead[q[0]] and not dead[q[1]]]
    p_ = m2['port']; pt = base['port']; gy = lambda x, zc: R2(h[int(np.clip(zc, 0, zd - 1)), int(np.clip(x, 0, zw - 1))] / 16 + 1)
    pt['cranes'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:], gy(q[0], q[1])] for q in p_['cranes']]; pt['rtg'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:], gy(q[0], q[1])] for q in p_['rtg']]
    for k in ('ships', 'yards'): pt[k] += [{**q, 'x': R2(q['x'] + X), 'z': R2(q['z'] + Z)} for q in p_[k] if not inZ1(q['x'] + x0, q['z'] + z0)]
    pt['roofs'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:]] for q in p_['roofs'] if not bad(q[0], q[1])]; pt['boats'] += [[R2(q[0] + X), R2(q[1] + Z), *q[2:]] for q in p_['boats'] if not inZ1(q[0] + x0, q[1] + z0)]; pt['pods'] += [[R2(q[0] + X), R2(q[1] + Z)] for q in p_['pods'] if not inZ1(q[0] + x0, q[1] + z0)]; pt['jibs'] += [[q[0] + X, q[1] + Z, q[2]] for q in p_['jibs']]
    pt['models'] += [[q[0], R2(q[1] + X), max(q[2], gy(q[1], q[3])) if q[0] in ('lred', 'lgreen') else q[2] + (0 if q[0].startswith('pf') else up(q[1], q[3])), R2(q[3] + Z), *q[4:]] for q in p_['models'] if not bad(q[1], q[3])]
    pt['tram'] += [[R2(v + (Z if i & 1 else X), 1) for i, v in enumerate(q)] for q in p_['tram']]
    if p_['bridge'] and 'x' in p_['bridge']: q = p_['bridge']; pt['bridge'] = {**q, 'x': q['x'] + X, 'z': q['z'] + Z, 'c': [v + (Z if i & 1 else X) for i, v in enumerate(q['c'])]}
    T = p_['pts']; sh = lambda q: q and [R2(q[0] + X), R2(q[1] + Z)]
    pt['pts']['shops'] += [{**q, 'z': z, 'c': sh(q['c']), 'q': sh(q['q']), 'o': sh(q['o']), **{k: sh(q[k]) for k in ('d', 'v', 'cell') if q.get(k)}} for q in T['shops'] if not bad(*q['c'])]; pt['pts']['market'] += [{**q, 'x': q['x'] + X, 'z': q['z'] + Z, 's': [[R2(a + X), R2(b + Z), c] for a, b, c in q['s']]} for q in T['market']]
    if 'sky85' in T: q = T['sky85']; pt['pts']['sky85'] = [R2(q[0] + X), R2(q[1] + Z), *q[2:]]
    for k in ('range', 'pad', 'deck'):
        if k in T: pt['pts'][k] = [T[k][0] + X, T[k][1] + Z, *T[k][2:]]
    for k in ('heli', 'silos'):
        if k in T: pt['pts'][k] = [[a + X, b + Z] for a, b in T[k]]
    if 'console' in T: pt['pts']['console'] = [[a + X, b + up(a, c), c + Z, k] for a, b, c, k in T['console']]
    if z == KEEP: base['off'] = [ox + X, oz + Z]
    base['zones'][z] = [nm, X, Z, zw, zd]; print(z, 'joined', flush=True)
from inland import INLAND
for z, n, x, zc, c, t in INLAND:      # on the nearest open ground that is not a building, two metres clear
    X, Z = ZONES[z][1] + SX, ZONES[z][2] + SZ; gx, gz = min(max((x + X - 64) >> 4, B0x >> 4), (B1x >> 4) - 9), min(max((zc + Z - 64) >> 4, B0z >> 4), (B1z >> 4) - 9); no = np.zeros((144, 144), bool)
    for a in range(9):
        for b in range(9):
            r = RUN.get((gz + b, gx + a))
            if r is None: continue
            i = r[:, 0].astype(int); no[b * 16 + (i >> 4), a * 16 + (i & 15)] |= r[:, 1].astype(int) + r[:, 2] > H16[gz * 16 + b * 16 - B0z + (i >> 4), gx * 16 + a * 16 - B0x + (i & 15)] / 16 + 1.2
    s_ = S[gz * 16 - B0z:gz * 16 - B0z + 144, gx * 16 - B0x:gx * 16 - B0x + 144]; no |= np.isin(s_, [ID['mud'], ID['forest']]); ok = ~nd.binary_dilation(no, iterations=3); zi, xi = np.nonzero(ok); k = np.argmin((xi + gx * 16 + .5 - x - X) ** 2 + (zi + gz * 16 + .5 - zc - Z) ** 2)
    base['marks'].append(dict(n=n, x=float(gx * 16 + xi[k]), z=float(gz * 16 + zi[k]), y=22, c=c, t=t, q=PART_OF[z])); d_ = np.hypot(base['marks'][-1]['x'] - x - X, base['marks'][-1]['z'] - zc - Z); d_ > 60 and print('mark moved', n, round(d_))
FAC = np.concatenate(FAC); HID = np.concatenate([[False], *HID]); EID[HID[EID]] = 0; TREE = np.concatenate(TREE); FURN = np.concatenate(FURN); LINE = np.concatenate(LINE); CURB = np.concatenate(CURB); base['rt'] = list(RT); base['zones'] = {k: base['zones'][k] for k in sorted(base['zones'])}
# ---- a stack of containers in front of an outside door goes away, with the blocks nobody sees that made it solid
for x, zc, *q in DOOR:
    if q[2]: continue
    a = q[1] / 256 * 2 * np.pi; t, v = np.meshgrid(np.arange(0, 5.1, .5), (-1.2, 0, 1.2)); px, pz = x + np.cos(a) * t - np.sin(a) * v, zc + np.sin(a) * t + np.cos(a) * v
    for y in base['port']['yards']:
        if abs(y['x'] - x) > 170 or abs(y['z'] - zc) > 170: continue
        c, s = np.cos(y['a']), np.sin(y['a']); loc = lambda X_, Z_: ((X_ - y['x']) * c + (Z_ - y['z']) * s, -(X_ - y['x']) * s + (Z_ - y['z']) * c); inb = lambda X_, Z_, k, m: (np.abs(loc(X_, Z_)[0] - k[0]) < k[2] * 3.03 + m) & (np.abs(loc(X_, Z_)[1] - k[1]) < 1.22 + m)
        out = [k for k in y['s'] if inb(px, pz, k, 0).any()]
        for k in out:
            y['s'].remove(k); cx_, cz_ = y['x'] + k[0] * c - k[1] * s, y['z'] + k[0] * s + k[1] * c; n_ = 0
            for gr in range(int(cz_ - 9) >> 4, (int(cz_ + 9) >> 4) + 1):
                for gc in range(int(cx_ - 9) >> 4, (int(cx_ + 9) >> 4) + 1):
                    r = RUN.get((gr, gc))
                    if r is None or not len(r): continue
                    i = r[:, 0].astype(int); X_, Z_ = gc * 16 + (i & 15) + .5, gr * 16 + (i >> 4) + .5; mine = inb(X_, Z_, k, .75) & (r[:, 3] == ID['ghost']) & (r[:, 1] >= 8)
                    for o in y['s']: mine &= ~inb(X_, Z_, o, .3)
                    n_ += int(mine.sum()); RUN[gr, gc] = r[~mine]
            print('stack before a door removed', round(cx_), round(cz_), 'runs', n_)
# ---- roads: the pieces that cross the edge of a window were left out by both windows; put them back between the same two junctions
from scipy.spatial import cKDTree
_n, _e = base['roads']['n'], base['roads']['e']; _u = np.array(sorted({i for e in _e for i in e[:2]})); _t = cKDTree(np.array([_n[i][:2] for i in _u])); _new = {}; _seen = {(min(e[:2]), max(e[:2])) for e in _e}; _cls = {'trunk': 0, 'motorway': 0, 'primary': 0, 'secondary': 0, 'tertiary': 1}; _c = collections.Counter()
def _in(z, x, y):
    nm, x0, z0, zw, zd = ZONES[z]; return x0 < x < x0 + zw and z0 < y < z0 + zd and not (z == 'z7' and x >= 1280 and y >= 1488)
def _nd(x, y, h):
    d, k = _t.query((x + SX, y + SZ))
    if d < .6: return int(_u[k])
    q = (round(x, 1), round(y, 1))
    if q not in _new: _new[q] = len(_n); _n.append([R2(x + SX, 1), R2(y + SZ, 1), *([round(8 + h, 2)] if h > .4 else [])])
    return _new[q]
def _shut(a, b, w, one):      # drive it once: a stack, a wall, a step or the sea in the way closes it
    l = float(np.hypot(b[0] - a[0], b[1] - a[1])); ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; o = w * .25 if w > 6 else min(1.4, w * .2); t = np.arange(0, l, .7)
    for sg in (1,) if one else (1, -1):
        for e in (-.8, 0, .8):
            zi, xi = (a[1] + uz * t + ux * (o * sg + e) - B0z).astype(int), (a[0] + ux * t - uz * (o * sg + e) - B0x).astype(int); in_ = (zi >= 0) & (zi < D) & (xi >= 0) & (xi < W); zi, xi = zi[in_], xi[in_]
            if len(zi) < 2: continue
            h = H16[zi, xi].astype(int) / 16
            for i_ in np.nonzero(h < 5)[0]:      # over water on a deck
                r = RUN.get(((int(zi[i_]) + B0z) >> 4, (int(xi[i_]) + B0x) >> 4))
                if r is not None and len(r) and ((r[:, 0] == (((int(zi[i_]) + B0z) & 15) << 4 | (int(xi[i_]) + B0x) & 15)) & (r[:, 1].astype(int) + r[:, 2] == 8)).any(): h[i_] = 7
            if h.min() < 5 or e == 0 and (np.abs(np.diff(h)) > 1.02).any(): return True
            if e == 0: continue
            for y, z_, x_ in zip(np.round(h).astype(int).tolist(), zi.tolist(), xi.tolist()):
                r = RUN.get(((z_ + B0z) >> 4, (x_ + B0x) >> 4))
                if r is not None and len(r): r = r[r[:, 0] == (((z_ + B0z) & 15) << 4 | (x_ + B0x) & 15)]; r = r[~_soft[r[:, 3]]]
                if r is not None and len(r) and ((r[:, 1] <= y + 1) & (r[:, 1].astype(int) + r[:, 2] > y + 1)).any(): return True
    return False
_soft = np.zeros(256, bool); _soft[[ID[n] for n in names if n in ('air', 'water', 'indoor', 'reed', 'flower_o', 'flower_r', 'ceil_light')]] = True
def _hard(x, z, y):
    r = RUN.get((int(z) >> 4, int(x) >> 4))
    if r is None or not len(r): return False
    r = r[(r[:, 0] == ((int(z) & 15) << 4 | int(x) & 15)) & ~_soft[r[:, 3]]]; return bool(((r[:, 1] <= y) & (r[:, 1].astype(int) + r[:, 2] > y)).any())
for d in [d for d in DOOR if not d[4]]:      # a street door right behind somebody else's wall goes, as long as the hall has others
    a = d[3] / 256 * 2 * np.pi
    if all(_hard(d[0] + np.cos(a) * t, d[1] + np.sin(a) * t, d[2] + 1) for t in (1.2, 1.7, 2.2)) and sum(not e[4] and 1 < np.hypot(e[0] - d[0], e[1] - d[1]) < 45 for e in DOOR) > 1: DOOR.remove(d); print('blocked door removed', round(d[0]), round(d[1]))
for z in ORDER:
    K = pickle.load(open(f'{G_}/{z}/s4a.pkl', 'rb')); x0, z0 = ZONES[z][1:3]; P_ = K['pieces']; open_ = set(K['cov']) | set(K['opened'])
    for k, p in enumerate(P_):
        s = p['s']; q = [(K['nodes'][i][0] + x0, K['nodes'][i][1] + z0) for i in (p['a'], p['b'])]
        if s['foot'] or s['name'] == '大港橋' or _in(z, *q[0]) == _in(z, *q[1]): continue
        if not all(any(_in(y, *v) for y in ZONES) for v in q): _c['leaves the map'] += 1; continue
        if s['name'] == '鐵錨大橋': bx_ = ZONES['z6'][1]; o = 0 if not _in(z, *q[0]) else 1; q[o] = (bx_, round((q[0][1] + (q[1][1] - q[0][1]) * (bx_ - q[0][0]) / (q[1][0] - q[0][0])) / 4) * 4)      # its two halves are cut up differently: they meet on the border of the windows
        i, j = (_nd(*v, K['hh'].get(a, 0)) for v, a in zip(q, (p['a'], p['b']))); ok = int(p['lv'] >= 0 or k in open_)
        if s['ow'] < 0: i, j = j, i
        if i == j or (min(i, j), max(i, j)) in _seen: _c['same piece'] += 1; continue
        if ok and not (p['lv'] or len(_n[i]) > 2 or len(_n[j]) > 2) and _shut(_n[i], _n[j], s['w'], s['ow'] != 0): ok = 0; _c['closed by what stands on it'] += 1
        _seen.add((min(i, j), max(i, j))); _e.append([i, j, s['w'], int(s['ow'] != 0), 3 if s['s'] == 'parking_aisle' else _cls.get(s['c'], 2), ok]); _c['put back'] += 1
    del K
# a bridge that stops a step short of the bank: the cells of open water left on the way get the same deck, a rail across the way goes
_ng = _nr = 0; _brd = np.array([[0, 6, 1, ID['concrete']], [0, 7, 1, ID['asphalt']]], 'u1')
for e in _e:
    a, b = _n[e[0]], _n[e[1]]
    if not e[5] or len(a) > 2 or len(b) > 2: continue
    l = float(np.hypot(b[0] - a[0], b[1] - a[1])); w = max(1.7, e[2] / 2)
    if l < .1: continue
    ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; t = np.arange(-1, l + 1.1, .5); o = np.arange(-w, w + .1, .5); tt, oo = (q.ravel() for q in np.meshgrid(t, o, indexing='ij')); X_, Z_ = np.floor(a[0] + ux * tt - uz * oo).astype(int), np.floor(a[1] + uz * tt + ux * oo).astype(int)
    in_ = (X_ >= B0x) & (X_ < B1x) & (Z_ >= B0z) & (Z_ < B1z); low = np.zeros(len(tt), bool); low[in_] = (H16[Z_[in_] - B0z, X_[in_] - B0x] < 40) & (S[Z_[in_] - B0z, X_[in_] - B0x] == ID['mud'])      # the sea, not the open ramp of a tunnel
    if not low.any(): continue
    gap, rl_, mid = set(), set(), set()
    for x_, z_, o_, t_ in zip(X_[low].tolist(), Z_[low].tolist(), oo[low].tolist(), tt[low].tolist()):
        r = RUN.get((z_ >> 4, x_ >> 4)); r = r[r[:, 0] == ((z_ & 15) << 4 | x_ & 15)] if r is not None and len(r) else np.zeros((0, 4), 'u1'); top_ = r[:, 1].astype(int) + r[:, 2]
        if not (top_ == 8).any():
            if not ((r[:, 1] <= 9) & (top_ > 8)).any():
                gap.add((x_, z_))
                if abs(o_) < .3: mid.add(round(t_ * 2))
        elif abs(o_) < w - .2 and ((r[:, 1] == 8) & (r[:, 2] == 1) & (r[:, 3] == ID['rail'])).any(): rl_.add((x_, z_))
    if len(mid) > 28: continue      # no bridge at all: a ferry line or a road the sea took
    for x_, z_ in gap:
        k_ = (z_ >> 4, x_ >> 4); c_ = _brd.copy(); c_[:, 0] = (z_ & 15) << 4 | x_ & 15; r = RUN.get(k_); r = c_ if r is None or not len(r) else np.concatenate([r, c_]); RUN[k_] = r[np.lexsort((r[:, 1], r[:, 0]))]
    for x_, z_ in rl_:
        k_ = (z_ >> 4, x_ >> 4); r = RUN[k_]; RUN[k_] = r[~((r[:, 0] == ((z_ & 15) << 4 | x_ & 15)) & (r[:, 1] == 8) & (r[:, 3] == ID['rail']))]
    if gap or rl_: _ng += len(gap); _nr += len(rl_); print('bridge end', round(a[0]), round(a[1]), round(b[0]), round(b[1]), 'cells', len(gap), 'rails', len(rl_))
print('bridge ends joined to the bank: cells', _ng, 'rails', _nr, flush=True)
# the same drive along every road on the ground of the joined map: a house of the next window can stand in the way
_gr = [k for k, e in enumerate(_e) if e[5] and len(_n[e[0]]) == 2 and len(_n[e[1]]) == 2 and _shut(_n[e[0]], _n[e[1]], e[2], e[3])]; _cut = set(_gr); _bk = 0
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def _strong(cut):      # which places a car can get to and back from
    q = np.array([(i, j) for k, e in enumerate(_e) if e[5] and k not in cut for i, j in (((e[0], e[1]),) if e[3] else ((e[0], e[1]), (e[1], e[0])))]); return connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(_n), len(_n))), True, 'strong')[1]
_l0 = _strong(set()); _in0 = _l0 == np.bincount(_l0).argmax()
while 1:        # only what has another way round is closed, or what leads to a few houses: the widest way comes back first
    l = _strong(_cut); m = l == np.bincount(l).argmax(); lost = _in0 & ~m; c = np.bincount(l, lost); big = lost & (c[l] > 3) if lost.sum() > 12 else lost & False
    q = [k for k in _cut if (big[_e[k][0]] or big[_e[k][1]])] or ([k for k in _cut if lost[_e[k][0]] or lost[_e[k][1]]] if lost.sum() > 40 else [])
    if not q: break
    k = max(q, key=lambda k: _e[k][2]); w_ = _e[k][2]; q = [i for i in q if _e[i][2] >= w_ - .1]; _cut -= set(q); _bk += len(q)
for k in _cut: _e[k][5] = 0
print('places cut off', int(lost.sum()), 'of', int(_in0.sum()))
print('roads with something in the way', len(_gr), 'kept as the only way', _bk, flush=True)
print('road pieces over the seams', dict(_c), 'new junctions', len(_new), flush=True)
import seams
_new_d = seams.fix(_n, _e, base['port']['ribs'], H16, S, RUN, ID, B0x, B0z); _t0 = len(TREE)
for r in _new_d:      # no tree grows through a new piece of deck
    _l = np.hypot(r[3] - r[0], r[4] - r[1]); _d = ((r[3] - r[0]) / _l, (r[4] - r[1]) / _l); _q, _p = TREE[:, 0] - r[0], TREE[:, 1] - r[1]; TREE = TREE[~((_q * _d[0] + _p * _d[1] > -3) & (_q * _d[0] + _p * _d[1] < _l + 3) & (abs(-_q * _d[1] + _p * _d[0]) < r[6] / 2 + 3))]
print('trees under new decks', _t0 - len(TREE), flush=True)
N_, E_ = np.array([q[:2] for q in base['roads']['n']]), base['roads']['e']
used = sorted({i for e in E_ for i in e[:2]}); ren = {i: k for k, i in enumerate(used)}; base['roads'] = dict(n=[base['roads']['n'][i] for i in used], e=[[ren[e[0]], ren[e[1]], *e[2:]] for e in E_]); print('road nodes', len(used), 'edges', len(E_))
from repave import repave
print('footways on squares', repave(S, ID), flush=True)
# ---- pages
HG = ((H16.astype('i4') + 8) >> 4).astype('u1'); pages = {}; plain = lambda b: gzip.compress(b, 9, mtime=0); tr = [(q, int(HG[int(q[1]) - B0z, int(q[0]) - B0x]) + 1) for q in TREE]; tp = defaultdict(list); ftp = defaultdict(list)
for q, y in tr:
    a, b = int(q[0]) >> 9, int(q[1]) >> 9; tp[a, b].append(q); r = int(q[2] / 30 + 2)
    for i in {int(q[0] - r) >> 9, int(q[0] + r) >> 9}:
        for j in {int(q[1] - r) >> 9, int(q[1] + r) >> 9}:
            if (i, j) != (a, b): ftp[i, j].append((q, y))
grp = lambda A, x, z: (lambda d: [d.__getitem__((int(a) >> 9, int(b) >> 9)).append(q) for q, a, b in zip(A, x, z)] and d or d)(defaultdict(list))
fu, li, cu, qu = grp(FURN, FURN[:, 2], FURN[:, 3]), grp(LINE, (LINE[:, 0] + LINE[:, 2]) / 32, (LINE[:, 1] + LINE[:, 3]) / 32), grp(CURB, (CURB[:, 0] + CURB[:, 2]) / 32, (CURB[:, 1] + CURB[:, 3]) / 32), grp(QUAD, [q[1][:, 0].mean() / 16 for q in QUAD], [q[1][:, 1].mean() / 16 for q in QUAD])
i2 = lambda a: np.clip(np.round(np.asarray(a, float)), -32768, 32767).astype('<i2').tobytes(); pad = lambda b: b + bytes(-len(b) & 3); index = {}
def planes(F):
    """Facade rows as differences (a wall starts where the last one ended), column by column, low bytes then high bytes: half the size once packed."""
    d = F.astype('i8').copy(); d[:, 2:4] -= F[:, :2]; d[1:, :2] = F[1:, :2].astype('i8') - F[:-1, 2:4]; d = (d & 65535).T.ravel(); return (d & 255).astype('u1').tobytes() + (d >> 8).astype('u1').tobytes()
packs = defaultdict(dict); mf = 0
for b in range(B0z >> 9, B1z >> 9):
    for a in range(B0x >> 9, B1x >> 9):
        x, z = a * PG - B0x, b * PG - B0z; sl = (slice(z, z + PG), slice(x, x + PG)); h = H16[sl].astype('i4'); s = S[sl]
        if (h == 16).all() and (s == ID['mud']).all() and not any((r, c) in RUN and len(RUN[r, c]) for r in range(b * 32, b * 32 + 32) for c in range(a * 32, a * 32 + 32)): continue   # open sea needs no file
        px, pz = a * PG, b * PG; dv = np.diff(np.diff(h, axis=0, prepend=0), axis=1, prepend=0); zg = (dv << 1 ^ dv >> 31).astype('u2'); rl = [RUN.get((b * 32 + k // 32, a * 32 + k % 32), np.zeros((0, 4), 'u1')) for k in range(1024)]; hdr = np.array([len(r) for r in rl], '<u2'); rr = np.concatenate(rl)
        e = EID[sl]; u = np.unique(e); u = u[u > 0]; u = np.unique(np.concatenate([u, u - 1, u + 1])); u = u[(u > 0) & (u <= len(FAC))]; u = u[~HID[u]]; c_ = FAC[u - 1][:, :2] / 16 - [px + 256, pz + 256]; u = u[np.abs(c_).max(1) < 1700] if len(u) else u; loc = np.searchsorted(u, e) + 1; loc[e == 0] = 0; loc = loc.astype('u2'); F = FAC[u - 1].copy(); F[:, [0, 2]] -= px * 16; F[:, [1, 3]] -= pz * 16; mf = max(mf, len(u)); assert len(F) == 0 or np.abs(F[:, :4]).max() < 32768, (a, b)
        t = np.array(tp.get((a, b), np.zeros((0, 6)))); tb = b''.join(struct.pack('<HH4B', round((q[0] - px) * 16) & 65535, round((q[1] - pz) * 16) & 65535, *map(int, q[2:])) for q in t); fb = b''.join(struct.pack('<hh6B', round((q[0] - px) * 16), round((q[1] - pz) * 16), *map(int, q[2:]), y, 0) for q, y in ftp.get((a, b), []))
        fub = b''.join(struct.pack('<BBHHB', int(q[0]), int(q[1]), min(8191, round((q[2] - px) * 16)), min(8191, round((q[3] - pz) * 16)), int(q[4])) for q in fu.get((a, b), []))
        ln = np.array(li.get((a, b), np.zeros((0, 6)))); ln = ln - [px * 16, pz * 16, px * 16, pz * 16, 0, 0]; cb = np.array(cu.get((a, b), np.zeros((0, 4)))) - [px * 16, pz * 16, px * 16, pz * 16]; qb = b''.join(bytes([i, len(p)]) + i2(p - [px * 16, pz * 16]) for i, p in qu.get((a, b), []))
        dsp = DSP[z:z + PG, x:x + PG]; sd = SDF[sl]; part = [('run', hdr.tobytes()), ('h', (zg & 255).astype('u1').tobytes() + (zg >> 8).astype('u1').tobytes()), ('s', s.tobytes()), ('r', rr.T.tobytes()), ('d', dsp[..., 0].tobytes() + dsp[..., 1].tobytes()), ('e', (loc & 255).astype('u1').tobytes() + (loc >> 8).astype('u1').tobytes()), ('sd', sd[..., 0].tobytes() + sd[..., 1].tobytes()), ('w', np.packbits(WAL[sl]).tobytes()), ('f', planes(F)), ('t', tb), ('ft', fb), ('fu', fub), ('l', i2(ln)), ('c', i2(cb)), ('q', qb)]
        js = json.dumps([[k, len(v)] for k, v in part], separators=(',', ':')).encode(); js += b' ' * (-len(js) & 3); buf = struct.pack('<I', len(js)) + js + b''.join(pad(v) for _, v in part)
        packs[a >> 1, b >> 1][b * 32 + a] = base64.b64encode(plain(buf)).decode(); index[b * 32 + a] = len(u)
for f in os.listdir(OUT):
    if f.startswith('p-'): os.remove(f'{OUT}/{f}')
tot = 0
for (a, b), v in packs.items(): f = f'{OUT}/p-{a}-{b}.json'; json.dump(v, open(f, 'w'), separators=(',', ':')); tot += os.path.getsize(f)
base['pages'] = index; print('pages', len(index), 'packs', len(packs), 'MB', round(tot / 1e6, 2), 'biggest', max(os.path.getsize(f'{OUT}/p-{a}-{b}.json') for a, b in packs), 'max facades in a page', mf, flush=True)
import straight, tempfile
_zf = tempfile.NamedTemporaryFile('w', suffix='.json'); json.dump([dict(zones=base['zones'])], _zf); _zf.flush(); straight.run(OUT, _zf.name)
np.save(f'{G_}/merged_tree.npy', TREE); np.savez(f'{G_}/merged.npz', H16=H16, S=S, EID=EID > 0, TOPC=TOPC); np.save(f'{G_}/merged_fac.npy', FAC)
pickle.dump((base, RUN, DOOR, ROOM, (B0x, B0z, B1x, B1z)), open(f'{G_}/merged.pkl', 'wb'))
