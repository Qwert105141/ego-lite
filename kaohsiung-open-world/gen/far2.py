"""Everything that is loaded once: base.json (light lists, a 16 m height grid, every building as an outline, the city around at 32 m) and ground.jpg (the ground seen from far away, 4 m a pixel).
Run after merge.py."""
import os, json, gzip, base64, struct, pickle, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
G_, OUT = os.environ['KH_GEO'], os.environ['KH_OUT']; WW, PG = 16384, 512
base, RUN, DOOR, ROOM, (B0x, B0z, B1x, B1z) = pickle.load(open(f'{G_}/merged.pkl', 'rb')); q = np.load(f'{G_}/merged.npz'); H16, S, TOPC = q['H16'], q['S'], q['TOPC']; FAC = np.load(f'{G_}/merged_fac.npy'); D, W = S.shape; names = base['names']; ID = {n: i for i, n in enumerate(names)}
HG = ((H16.astype('i4') + 8) >> 4).astype('u1'); T = HG.copy(); no = np.zeros(256, bool)
for n in names:
    if n in ('air', 'water', 'indoor', 'rail', 'reed', 'flower_o', 'flower_r', 'post', 'trunk_thin', 'lamp', 'ghost', 'trunk', 'palmtrunk', 'hedge') or n.startswith('leaf_'): no[ID[n]] = 1
MATT = np.zeros((D, W), 'u1')
for (r, c), v in RUN.items():
    if not len(v): continue
    v = v[~no[v[:, 3]]]
    if not len(v): continue
    z, x = r * 16 - B0z + (v[:, 0] >> 4).astype(int), c * 16 - B0x + (v[:, 0] & 15).astype(int); t = np.minimum(255, v[:, 1].astype(int) + v[:, 2] - 1); o = np.argsort(t, kind='stable'); up = t[o] > T[z[o], x[o]]; T[z[o][up], x[o][up]] = t[o][up]; MATT[z[o][up], x[o][up]] = v[o][up, 3]
# ---- buildings as outlines
F = FAC; bl = []; i = 0; n = len(F); mask = Image.new('1', (W, D)); dr = ImageDraw.Draw(mask)
while i < n:
    j = i
    while j + 1 < n and np.abs(F[j, 2:4] - F[j + 1, 0:2]).sum() <= 6 and F[j + 1, 4] + F[j + 1, 5] == F[i, 4] + F[i, 5]:
        j += 1
        if np.abs(F[j, 2:4] - F[i, 0:2]).sum() <= 6: break
    if j - i >= 2 and np.abs(F[j, 2:4] - F[i, 0:2]).sum() <= 6: bl.append((i, j + 1))
    i = j + 1
sec = {}; tot = 0
for i, j in bl:
    P = F[i:j, 0:2] / 16; y0 = int(F[i:j, 4].min()) - 1; y1 = int(F[i, 4] + F[i, 5]); m = int(np.bincount(F[i:j, 7]).argmax()); lx, lz = P[:, 0] - B0x, P[:, 1] - B0z; dr.polygon([(a, b) for a, b in zip(lx, lz)], fill=1); c = P.mean(0)
    k = np.clip(np.stack([lz * .6 + lz.mean() * .4, lx * .6 + lx.mean() * .4]).astype(int), 0, [[D - 1], [W - 1]]); rc = np.median(TOPC[k[0], k[1]], 0).astype(int); town = names[m].startswith('town')
    a, b = int(c[0]) >> 9, int(c[1]) >> 9; r5 = int(rc[0] >> 3 << 11 | rc[1] >> 2 << 5 | rc[2] >> 3); Q = np.round((P - [a * 512, b * 512]) * 8).astype('<i2')
    if len(P) > 250: continue
    ty = int(F[i, 6]); sec.setdefault(b * 32 + a, []).append(struct.pack('<5BxH', len(P), y0, min(255, y1), m, (1 if town else 0) | ty << 1, r5) + Q.tobytes()); tot += 1
print('buildings', tot, 'walls', len(F), flush=True)
fm = nd.binary_dilation(np.asarray(mask), iterations=3); res = (T.astype(int) > HG.astype(int) + 2) & ~fm; res &= S != 255
# leftovers (stacks, tanks, viaducts, halls) as boxes on a 4 m grid
h4 = T[:D // 4 * 4, :W // 4 * 4].reshape(D // 4, 4, W // 4, 4); r4 = res[:D // 4 * 4, :W // 4 * 4].reshape(D // 4, 4, W // 4, 4); cnt = r4.sum((1, 3)); hh = np.where(cnt >= 7, (h4 * r4).sum((1, 3)) / np.maximum(cnt, 1), 0); q4 = np.where(hh > 0, np.maximum(1, np.round(hh / 2)), 0).astype(int); g4 = HG[::4, ::4][:D // 4, :W // 4]; m4 = MATT[2::4, 2::4][:D // 4, :W // 4]
t4 = TOPC[:D // 4 * 4, :W // 4 * 4].reshape(D // 4, 4, W // 4, 4, 3).mean((1, 3)); bx = {}; nb = 0; q5 = q4.copy()
for z in range(q5.shape[0]):
    for x in np.nonzero(q5[z])[0]:
        v = q5[z, x]
        if not v: continue
        lx, lz = min(q5.shape[1], (x // 128 + 1) * 128), min(q5.shape[0], (z // 128 + 1) * 128); w = 1
        while x + w < lx and q5[z, x + w] == v: w += 1
        d = 1
        while z + d < lz and (q5[z + d, x:x + w] == v).all(): d += 1
        q5[z:z + d, x:x + w] = 0; c = t4[z:z + d, x:x + w].mean((0, 1)).astype(int); under = int(g4[z:z + d, x:x + w].min()); wx, wz = x * 4 + B0x, z * 4 + B0z; bx.setdefault((wz >> 9) * 32 + (wx >> 9), []).append(struct.pack('<6BH', (wx & 511) >> 2, (wz & 511) >> 2, w, d, min(255, under), min(255, v * 2 + 1), c[0] >> 3 << 11 | c[1] >> 2 << 5 | c[2] >> 3)); nb += 1
print('boxes', nb, flush=True)
# ---- 16 m grid over the whole square: ground, highest solid block, kind of surface
fh, fr = (lambda a: (a[0], gzip.decompress(base64.b64decode(a[1]))))(json.load(open(f'{OUT}/far.json'))); n_ = fh['nx'] * fh['nz']
GN = WW // 16; cg = np.full((GN, GN), 1, 'u1'); ct = np.full((GN, GN), 1, 'u1'); cs = np.zeros((GN, GN), 'u1'); sl = (slice(B0z // 16, B1z // 16), slice(B0x // 16, B1x // 16)); b16 = lambda A: A.reshape(D // 16, 16, W // 16, 16).transpose(0, 2, 1, 3).reshape(D // 16, W // 16, 256)
g = b16(HG); cg[sl] = np.median(g, -1); ct[sl] = np.percentile(b16(T), 92, axis=-1); lf = (g > 4).mean(-1); cs[sl] = np.where(lf > .5, 1, 0); cg[sl] = np.where((lf > .5) & (cg[sl] <= 4), 8, cg[sl]); road = np.isin(S, [ID['asphalt'], ID['road_red']]); cs[sl] = np.where((b16(road).mean(-1) > .3) & (lf > .5), 2, cs[sl])
f5 = [np.frombuffer(fr[i * n_:(i + 1) * n_], 'u1').reshape(fh['nz'], fh['nx']) for i in range(5)]; SX, SZ = 2048, 1024
# outside the box the 32 m grid of the whole district fills in
gx, gz = np.arange(GN) * 16 + 8 - SX - fh['x0'], np.arange(GN) * 16 + 8 - SZ - fh['z0']; ix, iz = np.clip(gx // 32, 0, fh['nx'] - 1), np.clip(gz // 32, 0, fh['nz'] - 1); out = np.ones((GN, GN), bool); out[sl] = 0; fg = f5[0][np.ix_(iz, ix)].astype(int); fg[(gz < 0) | (gz >= fh['nz'] * 32)] = 0; fg[:, (gx < 0) | (gx >= fh['nx'] * 32)] = 0
o_ = out & (fg > 0); cg[o_] = np.clip(np.where(fg > 200, 200 + (fg - 200) * 4, fg)[o_] - 1, 7, 190); ct[o_] = cg[o_]; cs[o_] = 1
# ---- the ground from far away
tint = json.load(open(os.path.join(os.path.dirname(__file__), 'tint.json'))); tt = np.array([tint[n] for n in names] + [[120, 120, 110]] * (256 - len(names)), 'f4'); m4_ = lambda A: A.reshape(D // 4, 4, W // 4, 4, -1).mean((1, 3)); G4 = np.zeros((D // 4, W // 4, 3), 'f4')
for k in range(0, D, 512): G4[k // 4:(k + 512) // 4] = (tt[S[k:k + 512]] ** 2.2).reshape(128, 4, W // 4, 4, 3).mean((1, 3))
G4 **= 1 / 2.2; zb_ = base['zones']['z8']; ya, xa = (zb_[2] - B0z) // 4, (zb_[1] - B0x) // 4; yb, xb = ya + zb_[4] // 4, xa + zb_[3] // 4; dk_ = np.isin(S[ya * 4:yb * 4, xa * 4:xb * 4], [ID['apron'], ID['quay']]).reshape(yb - ya, 4, xb - xa, 4).mean((1, 3))[..., None]; G4[ya:yb, xa:xb] = G4[ya:yb, xa:xb] * (1 - dk_) + np.array([104, 109, 110]) * dk_      # coated steel, not paving
wat4 = (HG <= 4).reshape(D // 4, 4, W // 4, 4).mean((1, 3)) > .5
k = np.zeros((D // 4, W // 4), bool)
for z, (nm, x, zz, w, d) in base['zones'].items(): k[(zz - B0z) // 4:(zz + d - B0z) // 4, (x - B0x) // 4:(x + w - B0x) // 4] = 1
rgb = f5[3].astype(int) | f5[4].astype(int) << 8; C = np.stack([(rgb >> 11) * 8.2, (rgb >> 5 & 63) * 4.05, (rgb & 31) * 8.2], -1); yy = (np.arange(D // 4) * 4 + B0z - SZ - fh['z0']) / 32 - .5; xx = (np.arange(W // 4) * 4 + B0x - SX - fh['x0']) / 32 - .5; g2 = np.meshgrid(yy, xx, indexing='ij'); O = np.stack([nd.map_coordinates(C[..., c], g2, order=1, mode='nearest') for c in range(3)], -1)
rng = np.random.default_rng(3); O *= (1 + (nd.gaussian_filter(rng.standard_normal(O.shape[:2]), 1.5) * .35))[..., None]; G4 = np.where(k[..., None], G4, O)
lv = np.zeros((D // 4, W // 4), 'f4')
import glob
from merge_trees import crowns
from zones import PART_OF
for x, z, r in crowns(G_): lv[int((z - B0z) / 4) % lv.shape[0], int((x - B0x) / 4) % lv.shape[1]] += r * r * 3.1 / 16
lv = np.clip(nd.gaussian_filter(lv, .8), 0, .9)[..., None]; G4 = G4 * (1 - lv) + np.array([62, 88, 46]) * lv; G4[wat4] = (62, 95, 112)
Image.fromarray(G4.clip(0, 255).astype('u1')).save(f'{OUT}/ground.jpg', quality=84, optimize=True)
part = {}; order = []; s_i = {}
bb = b''; off = 0
for key in sorted(set(sec) | set(bx)): a = b''.join(sec.get(key, [])); b = b''.join(bx.get(key, [])); s_i[int(key)] = [len(sec.get(key, [])), len(a), len(bx.get(key, []))]; bb += a + b
part['cg'], part['ct'], part['cs'] = cg.tobytes(), ct.tobytes(), cs.tobytes(); part['wm'] = np.packbits(wat4).tobytes(); part['far'] = fr
tr = []; tn = {}
with_ = np.load(f'{G_}/merged_tree.npy'); pk = (with_[:, 1].astype(int) >> 9) * 32 + (with_[:, 0].astype(int) >> 9)
for q, k_ in sorted(zip(with_.tolist(), pk.tolist()), key=lambda a: a[1]): tn[k_] = tn.get(k_, 0) + 1; tr.append(bytes([int(q[0]) % 512 >> 1, int(q[1]) % 512 >> 1, min(255, int(q[2] / 30 * 16)), min(255, int(q[3] + q[4] / 20)), min(255, int(HG[int(q[1]) - B0z, int(q[0]) - B0x])), int(q[5]) & 15]))
part['ft'] = b''.join(tr); base['ftn'] = {str(k): v for k, v in tn.items()}
part['door'] = np.array([[round(q[0] * 16), round(q[1] * 16), *q[2:]] for q in DOOR], '<i4').tobytes(); part['room'] = np.array([[*q[:3], *[round(v * 16) for v in q[3:7]], *q[7:]] for q in ROOM], '<i4').tobytes()
# roads that dive under the harbour (the way finder keeps police cars and the guide arrow out of them): dip = 1
for e in base['roads']['e']:
    p, q = base['roads']['n'][e[0]], base['roads']['n'][e[1]]; t = np.linspace(0, 1, max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / 12) + 2)); X_, Z_ = np.clip((p[0] + (q[0] - p[0]) * t - B0x).astype(int), 0, W - 1), np.clip((p[1] + (q[1] - p[1]) * t - B0z).astype(int), 0, D - 1)
    if (HG[Z_, X_] + 1 < 7).any(): e.append(1)
# small stretches of road with no way out are joined to the nearest road over open ground (for the way finder of police and racing cars only)
R_N = np.array([p[:2] for p in base['roads']['n']], 'f8'); ED = [e for e in base['roads']['e'] if e[5] and e[4] != 3]; nn = len(R_N)
def comps(E):
    p = list(range(nn))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in E:
        a, b = f(e[0]), f(e[1])
        if a != b: p[a] = b
    return np.array([f(i) for i in range(nn)])
from scipy.spatial import cKDTree
used = np.zeros(nn, bool); used[[e[0] for e in ED]] = 1; used[[e[1] for e in ED]] = 1; ui = np.nonzero(used)[0]; KT = cKDTree(R_N[ui]); ext = []
cl_ = lambda x, z: (np.clip((z - B0z).astype(int), 0, D - 1), np.clip((x - B0x).astype(int), 0, W - 1))
def freeway(i, j):
    t = np.array([.0, .2, .4, .6, .8, 1]); x, z = R_N[i, 0] + (R_N[j, 0] - R_N[i, 0]) * t, R_N[i, 1] + (R_N[j, 1] - R_N[i, 1]) * t; k = cl_(x, z); h = HG[k].astype(int); return abs(h - h[0]).max() < 2 and h.min() > 5 and (T[k].astype(int) <= h + 1).all()
for rnd_ in range(3):
    cp = comps(ED + ext); u, c = np.unique(cp[ui], return_counts=True)
    for q in u[np.argsort(c)]:
        L = ui[cp[ui] == q]
        if len(L) > 900 or len(L) < 3: continue
        b, bd = None, 48
        for i in L:
            for j in KT.query_ball_point(R_N[i], bd): 
                j = int(ui[j]); d = float(np.hypot(*(R_N[i] - R_N[j])))
                if cp[j] != q and d < bd and freeway(i, j): b, bd = (int(i), j), d
        if b: ext.append([*b]); cp[cp == q] = cp[b[1]]
# yards that still stand alone get a way over the open ground, found on 4 m squares (level, free of buildings, water and stacks)
import heapq
cw, ch = W // 4, D // 4; hh_ = HG[:ch * 4, :cw * 4].reshape(ch, 4, cw, 4).astype('i2'); tt_ = T[:ch * 4, :cw * 4].reshape(ch, 4, cw, 4).astype('i2'); lo_, hi_ = hh_.min((1, 3)), hh_.max((1, 3)); FREE = (hi_ - lo_ < 2) & (lo_ > 5) & (tt_.max((1, 3)) <= hi_ + 1); FREE &= nd.binary_erosion(FREE) ; FREE = nd.binary_dilation(FREE) & (hi_ - lo_ < 2) & (lo_ > 5) & (tt_.max((1, 3)) <= hi_ + 1); del hh_, tt_
def way(src, tgt, reach=1500.):
    best = {}; q = []; back = {}
    for i in src: c = (int((R_N[i, 1] - B0z) // 4), int((R_N[i, 0] - B0x) // 4)); best[c] = 0.; back[c] = i; heapq.heappush(q, (0., c))
    while q:
        d, c = heapq.heappop(q)
        if d > best[c] or d > reach: continue
        if c in tgt and d > 0:
            r = [tgt[c]]; p = c
            while not isinstance(back[p], (int, np.integer)): r.append(p); p = back[p]
            return d, int(back[p]), r[0], r[1:][::-1]
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (c[0] + a, c[1] + b)
            if not (0 <= n[0] < ch and 0 <= n[1] < cw) or not (FREE[n] or n in tgt) or abs(int(lo_[n]) - int(lo_[c])) > 1: continue
            e = d + 4 * math.hypot(a, b)
            if e < best.get(n, 1e18): best[n] = e; back[n] = c; heapq.heappush(q, (e, n))
import math
for rnd_ in range(6):
    cp = comps(ED + ext); u, c = np.unique(cp[ui], return_counts=True); main = u[c.argmax()]; done_ = 0
    for q in u[np.argsort(-c)]:
        L = ui[cp[ui] == q]
        if q == main or len(L) < 12: continue
        tgt = {(int((R_N[i, 1] - B0z) // 4), int((R_N[i, 0] - B0x) // 4)): int(i) for i in ui[cp[ui] != q]}; w = way(L, tgt)
        if not w: continue
        d, i, j, cells = w; P_ = [(b * 4 + 2. + B0x, a * 4 + 2. + B0z) for a, b in cells]; keep = []       # only the corners stay
        from shapely.geometry import LineString
        if len(P_) > 2: P_ = list(LineString(P_).simplify(2.5).coords)
        a = i
        for x, z in P_[1:-1]: base['roads']['n'].append([round(x, 1), round(z, 1)]); k_ = len(base['roads']['n']) - 1; ext.append([a, k_]); a = k_
        ext.append([a, j]); done_ += 1; print('yard joined', len(L), 'nodes', R_N[i].tolist(), '->', R_N[j].tolist(), round(d), 'm')
        R_N = np.array([p[:2] for p in base['roads']['n']], 'f8'); nn = len(R_N); break
    if not done_: break
base['roads']['x'] = ext; cp = comps(ED + ext); print('road links', len(ext), 'largest', sorted(np.unique(cp[ui], return_counts=True)[1])[-6:])
# a dozen places for old photographs in every district: open ground near a landmark
import random
PV = [ID[n] for n in ('paver', 'brickpave', 'tilepave', 'grasspave', 'concrete', 'grass', 'sidewalk', 'plank', 'asphalt', 'drygrass') if n in ID]; base['pics'] = {}
for zi, (z, (nm, x0, z0, w_, d_)) in enumerate(base['zones'].items()):
    if z in PART_OF: continue
    rr = random.Random(30 + int(z[1:])); M = [i for i, m in enumerate(base['marks']) if m['q'] == z and m['c'] not in ('商店', '機場')]; P = []; k = 0
    for i in range(900):
        if len(P) >= 12: break
        mi = M[(k * 5 + 1) % len(M)]; k += 1; m = base['marks'][mi]; a, r = rr.random() * 6.283, 6 + rr.random() * 44; x, y = m['x'] + np.cos(a) * r, m['z'] + np.sin(a) * r; ix, iz = int(x - B0x), int(y - B0z)
        if not (2 < ix < W - 3 and 2 < iz < D - 3): continue
        h = HG[iz - 1:iz + 2, ix - 1:ix + 2].astype(int)
        if h.min() < 7 or h.max() - h.min() > 1 or (T[iz - 1:iz + 2, ix - 1:ix + 2].astype(int) > h).any() or S[iz, ix] not in PV or any(np.hypot(q[0] - x, q[1] - y) < 30 for q in P): continue
        P.append([round(float(x), 1), round(float(y), 1), int(h[1, 1]) + 1, mi])
    base['pics'][z] = P
print('photos', {k: len(v) for k, v in base['pics'].items()})
base['sec'] = s_i; base['box'] = [B0x, B0z, B1x, B1z]; base['fr'] = dict(x0=fh['x0'] + SX, z0=fh['z0'] + SZ, nx=fh['nx'], nz=fh['nz'], q=32); mp = fh['map']; base['map'] = [mp[0] + SX, mp[1] + SZ, mp[2], mp[3]]; base['cut'] = [[k, len(v)] for k, v in part.items()]
raw = b''.join(v + bytes(-len(v) & 3) for v in part.values()); json.dump([base, base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()], open(f'{OUT}/base.json', 'w'), ensure_ascii=False, separators=(',', ':'))
r = json.load(open(f'{OUT}/routes.json'))
if not r.get('w'):
    for k, v in r.items():
        if isinstance(v, dict) and 'p' in v: v['p'] = [round(a + (SZ if i & 1 else SX), 1) for i, a in enumerate(v['p'])]
    r['w'] = 1; json.dump(r, open(f'{OUT}/routes.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([0, base64.b64encode(gzip.compress(bb, 9, mtime=0)).decode()], open(f'{OUT}/outl.json', 'w'), separators=(',', ':'))
for f in ('base.json', 'outl.json', 'ground.jpg', 'routes.json'): print(f, round(os.path.getsize(f'{OUT}/{f}') / 1e6, 2), 'MB')
print({k: len(v) for k, v in part.items()}, 'head', len(json.dumps(base, ensure_ascii=False)) / 1e6, 'counts', {k: len(v) for k, v in base['port'].items() if v}, len(base['lamps']), len(base['signs']), len(base['marks']))
