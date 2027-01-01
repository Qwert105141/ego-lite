"""Runs after s6_voxel.py in the same process. Trees, markings, kerbs, outlines, names -> world.json and extra.json; also a top-down picture to hold against the photo."""
from common import *
import json, math, pickle, gzip, base64, collections, sys
from PIL import Image
from scipy import ndimage as nd
rng = np.random.default_rng(5); say = lambda *a: print(*a, flush=True)
FI = {n: i for i, n in enumerate(FURN)}; NOT = NOTREE; R6 = dict(FAC=FAC, out=out, named=named)
veg = TREE; ghostbridge = (V[:, :, 7] == ID['ghost']); water &= S == ID['mud']; OX, OZ = PX, PZ
# ---- courts
CT = []; QUAD = bytearray()
def quad(idn, pts): 
    QUAD.extend([ID[idn], len(pts)])
    for x, z in pts: QUAD.extend(int(round(x * 16)).to_bytes(2, 'little') + int(round(z * 16)).to_bytes(2, 'little'))
def court(t, n, x, z, a, L, Wd, col, lvl=None):
    if x < -9000: return          # no platform in this window
    q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [L / 2 + 1.6, Wd / 2 + 1.2]; c, s = math.cos(a), math.sin(a); P = np.c_[x + q[:, 0] * c - q[:, 1] * s, z + q[:, 0] * s + q[:, 1] * c]; m = ras(Polygon(P)); 
    if BID[m].any() or water[m].any(): say('court blocked', n); return
    y = int(round(np.median(g[m]))) if lvl is None else lvl; mm = nd.binary_dilation(m, iterations=1); g[mm] = y; S[m] = ID[col]; NOT[nd.binary_dilation(m, iterations=2)] = 1; V[mm, 8:20] = 0; CT.append(dict(t=t, n=n, x=x, z=z, a=round(a, 4), L=L, W=Wd, y=8 + y, i=0)); quad(col, P)
def fit(r, t, L, Wd, col, n):
    R_ = r['g'].minimum_rotated_rectangle; e = np.array(R_.exterior.coords)[:4]; u, v = e[1] - e[0], e[2] - e[1]; u = u if np.hypot(*u) >= np.hypot(*v) else v; k = min(1, (max(np.hypot(*(e[1] - e[0])), np.hypot(*(e[2] - e[1]))) - 1) / L); c = R_.centroid
    if 30 < c.x < W - 30 and 30 < c.y < D - 30: court(t, n, round(c.x, 1), round(c.y, 1), math.atan2(u[1], u[0]), round(L * k, 2), round(Wd * k, 2), col)
CNT = collections.Counter(); PT = [r for r in lu if r['class'] == 'pitch' and r['g'].area > 120 and WIN.contains(r['g'])]; PT.sort(key=lambda r: (r['name'] is None, -r['g'].area))
for r in PT:
    n, a_ = r['name'] or '', r['g'].area; ty = 'tn' if '網球' in n else 'vb' if '排球' in n else 'bd' if '羽球' in n else 'bk' if '籃球' in n else None if n and '足球' not in n else 'fb' if a_ > 2600 else 'bk' if a_ > 330 else 'vb'
    if ty is None or CNT[ty] > dict(bk=9, tn=4, vb=5, bd=3, fb=3)[ty]: continue
    CNT[ty] += 1; nm = n or dict(bk='籃球場', vb='排球場', fb='足球場', tn='網球場', bd='羽球場')[ty] + f' {CNT[ty]}'
    if ty == 'fb': fit(r, 'fb', min(100, math.sqrt(a_ * 1.4)), min(64, math.sqrt(a_ / 1.5)), 'turf_a', nm)
    elif ty == 'bk': fit(r, 'bk', 28, 15, 'court_blue' if CNT[ty] % 2 else 'court_green', nm)
    elif ty == 'tn': fit(r, 'tn', 23.77, 10.8, 'court_green', nm)
    elif ty == 'vb': fit(r, 'vb', 18, 9, 'court_blue', nm)
    else: fit(r, 'bd', 13.4, 6.1, 'court_green', nm)
court('vb', '平臺排球場', 1200 + OX, 80 + OZ, 0, 18, 9, 'court_blue', 0); court('bk', '平臺籃球場', 1245 + OX, 82 + OZ, 0, 28, 15, 'court_green', 0); court('tn', '平臺網球場', 1160 + OX, 80 + OZ, 0, 23.77, 10.8, 'court_green', 0)
for i in range(2): court('bd', f'平臺羽球場 {i + 1}', 1190 + i * 18 + OX, 95 + OZ, 0, 13.4, 6.1, 'court_green', 0)
court('pk', '平臺匹克球場', 1235 + OX, 98 + OZ, 0, 13.4, 6.1, 'court_blue', 0); court('tt', '平臺桌球桌', 1262 + OX, 98 + OZ, 0, 2.74, 1.525, 'court_blue', 0); court('fb', '平臺足球場', 620 + OX, 107 + OZ, 0, 78, 52, 'turf_a', 0)
# ---- trees
PIC = '--pic' in sys.argv; LEAF = []; TR = []; LV = [ID['leaf_dark'], ID['leaf_mid'], ID['leaf_light']]; vf = nd.uniform_filter(veg.astype('f4'), 7); occ = NOT | water | road | (V[:, :, 8:].any(2)); near = nd.distance_transform_edt(~occ); noise = nd.gaussian_filter(rng.random((D // 16, W // 16)), 2); noise = (noise - noise.min()) / np.ptp(noise)
def tree(x, z, r, h, c, k):
    xi, zi = int(x), int(z); y = 8 + int(round(g[zi, xi])); TR.append((x, z, r, h, c, k)); R_ = int(math.ceil(r)); x0, x1, z0, z1 = xi - R_, xi + R_ + 1, zi - R_, zi + R_ + 1
    return
    X, Zz = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1)); q = 1 - ((X + .5 - x) ** 2 + (Zz + .5 - z) ** 2) / (r + .3) ** 2; m = q > 0; top = y + h + c * .9 + np.sqrt(np.maximum(q, 0)) * c * .75; bot = y + h + c * .5 - np.sqrt(np.maximum(q, 0)) * c * .55; l = LV[k if k < 3 else 1]
    for a, b, t, u in zip(X[m], Zz[m], np.round(top[m]).astype(int), np.round(bot[m]).astype(int)):
        if BID[b, a] or deck[b, a]: continue
        col = V[b, a]
        LEAF.append((b, a, t, l))
for sp, cond, rr in ((8.8, vf > .7, (4.1, 5.0)), (6.6, (vf > .38) & (vf <= .7), (2.3, 3.1))):
    row = 0
    for z in np.arange(4, D - 4, sp * .87):
        row += 1
        for x in np.arange(4 + (row % 2) * sp / 2, W - 4, sp):
            a, b = x + rng.uniform(-1, 1) * sp * .28, z + rng.uniform(-1, 1) * sp * .28
            if not (4 < a < W - 5 and 4 < b < D - 5): continue
            i, j = int(b), int(a)
            if not cond[i, j] or near[i, j] < (2.2 if sp > 8 else 1.6): continue
            n_ = noise[min(i // 16, noise.shape[0] - 1), min(j // 16, noise.shape[1] - 1)]; k = int(rng.choice([0, 1, 2], p=[.55 - .3 * n_, .3, .15 + .3 * n_])); r = min(rng.uniform(*rr), near[i, j] + 1.6); tree(a, b, r, float(rng.integers(2, 5) if sp > 8 else 2), r * rng.uniform(.75, .95), k)
say('trees', len(TR))
# ---- ground arrays
E = 8 + g; HG = np.maximum(0, np.round(E) - 1).astype(int); HF = np.clip(np.round((E - np.round(E)) * 254), -127, 127).astype('i1'); HG[water] = 1; HF[water] = 0; HG = HG.astype('u1')
HG[tun & over & (HG > 1)] = 1; wmask = WB | (nd.binary_dilation(water, iterations=2) & ~water & (g < 1.5) & (S != ID['rock']) & (S != ID['dirt']))
# voxels that ended up inside the hill are dropped
yy = np.arange(H, dtype='i4'); say('max top', HG.max())
# ---- markings
LN = []; CB = []
def ln_(a, b, w, c): a[0] < -9000 or LN.append((a[0], a[1], b[0], b[1], w, c))
def dash(g_, on, off, w, c):
    t = 1.
    while t < g_.length - 1:
        a, b = g_.interpolate(t), g_.interpolate(min(t + on, g_.length)); ln_((a.x, a.y), (b.x, b.y), w, c); t += on + off
okp = lambda x, z: 1 < x < W - 1 and 1 < z < D - 1
def solid(g_, w, c):
    P = np.array(g_.simplify(.12).coords)
    for a, b in zip(P[:-1], P[1:]):
        if okp(*a) and okp(*b): ln_(a, b, w, c)
J = collections.Counter(); 
for s in K['S']:
    if s['foot']: continue
    for i in (0, -1): J[s['pts'][i][1]] += 1
jn = [Point(p[2]) for s in K['S'] if not s['foot'] and s['w'] > 5.5 for p in s['pts'] if p[1]]; cnt = collections.Counter(p[1] for s in K['S'] if not s['foot'] and s['w'] > 4 for p in s['pts'] if p[1]); inter = unary_union([Point(p[2]).buffer(s['w'] / 2 + 4) for s in K['S'] if not s['foot'] and s['w'] > 5.5 for p in s['pts'] if p[1] and cnt[p[1]] > 2]); win = box(2, 2, W - 2, D - 2)
xw = [s for s in K['S'] if s['s'] == 'crosswalk']; xz = unary_union([s['g'].buffer(2.6) for s in xw]); _it, _xt = shapely.STRtree(polys(inter)), shapely.STRtree(polys(xz))
for s in K['S']:
    if s['foot'] or s['w'] < 5.5 or s['s'] in ('parking_aisle', 'driveway') or any(v < 0 for v in s['lv']) and ZID != 'z3': continue
    _i = _it.query(s['g'], 'intersects'); _z = _xt.query(s['g'], 'intersects')
    for q in lines(s['g'].intersection(win).difference(unary_union(list(_it.geometries[_i]))).difference(unary_union(list(_xt.geometries[_z])))):
        if q.length < 5: continue
        hw = s['w'] / 2
        if any(s['lv']) and all(s['lv']): continue
        if s['ow']: dash(q, 4, 6, 12, 0)
        elif s['c'] in ('primary', 'secondary'):
            for o in (-.18, .18):
                for r in lines(q.parallel_offset(o) if o > 0 else q.offset_curve(o)): solid(r, 11, 1)
            for o in (-hw / 2, hw / 2):
                for r in lines(q.offset_curve(o)): dash(r, 4, 6, 11, 0)
        elif s['w'] > 6.4: solid(q, 12, 1) if s['c'] == 'tertiary' else dash(q, 4, 4, 11, 1)
        if s['w'] > 7:
            for o in (-hw + .45, hw - .45):
                for r in lines(q.offset_curve(o)): solid(r, 12, 0)
_ru = K['roadU'].buffer(-.3); _ru = shapely.STRtree(polys(_ru)) if xw else None
for s in xw:
    q = unary_union([s['g'].intersection(_ru.geometries[i]) for i in _ru.query(s['g'], 'intersects')])
    for q in lines(q):
        t = .5
        while t < q.length - .3:
            a, b = q.interpolate(t), q.interpolate(min(q.length, t + .5)); d = np.array([b.x - a.x, b.y - a.y]); l = np.hypot(*d)
            if l > .1 and okp(a.x, a.y): n = np.array([-d[1], d[0]]) / l * 1.5; ln_((a.x - n[0], a.y - n[1]), (a.x + n[0], a.y + n[1]), 42, 0)
            t += .95
for r in RAIL:
    if 1:
        for o in (-.55, .55):
            for q in lines(r['g'].intersection(win)):
                for u in lines(q.offset_curve(o)): solid(u, 8, 2)
for r in inf:
    if r['class'] == 'parking_space' and r['g'].area > 4 and win.contains(r['g']):
        c = np.array(r['g'].exterior.coords)
        for a, b in zip(c[:-1], c[1:]): ln_(a, b, 9, 0)
for x in range(590, 1276, 24): ln_((x + OX, 34 + OZ), (x + 12 + OX, 34 + OZ), 60, 0)
for z in (22, 46): ln_((574 + OX, z + OZ), (1292 + OX, z + OZ), 40, 0)
for x in (578, 1288):
    for i in range(8): ln_((x - 5 + OX, 24.5 + i * 2.7 + OZ), (x + 5 + OX, 24.5 + i * 2.7 + OZ), 110, 0)
ln_((592 + OX, 60 + OZ), (1288 + OX, 60 + OZ), 15, 1)
if ZID == 'i6':       # paint on the runway of the airport: edges, centre line, threshold bars and the two aiming blocks at each end
    from shapely.ops import substring
    for r in inf:
        if r['class'] != 'runway' or r['g'].area > 0: continue
        q = r['g']; L_ = q.length
        for o in (-28, 28): e_ = q.offset_curve(o); [ln_(tuple(e_.interpolate(t).coords[0]), tuple(e_.interpolate(min(t + 40, e_.length)).coords[0]), 90, 0) for t in np.arange(0, e_.length, 40)]
        for t in np.arange(90, L_ - 90, 60): a, b = q.interpolate(t), q.interpolate(t + 30); ln_((a.x, a.y), (b.x, b.y), 90, 0)
        for t0, t1 in ((8, 38), (L_ - 38, L_ - 8)):
            for o in (*range(-26, -2, 4), *range(5, 29, 4)):
                e_ = q.offset_curve(o); a, b = e_.interpolate(t0), e_.interpolate(t1); ln_((a.x, a.y), (b.x, b.y), 180, 0)
        for t0 in (300, L_ - 350):
            for o in (-10, -8, 8, 10): e_ = q.offset_curve(o); a, b = e_.interpolate(t0), e_.interpolate(t0 + 50); ln_((a.x, a.y), (b.x, b.y), 190, 0)
for c in CT:
    ca, sa = math.cos(c['a']), math.sin(c['a']); P = [(c['x'] + u * ca - v * sa, c['z'] + u * sa + v * ca) for u, v in ((-c['L'] / 2, -c['W'] / 2), (c['L'] / 2, -c['W'] / 2), (c['L'] / 2, c['W'] / 2), (-c['L'] / 2, c['W'] / 2))]
    if c['t'] == 'tt': continue
    for i in range(4): ln_(P[i], P[(i + 1) % 4], 6, 0)
    ln_(((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2), ((P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2), 6, 0)
wide = unary_union([s['g'].buffer(s['w'] / 2, quad_segs=3) for s in K['S'] if not s['foot'] and s['w'] > 6.4 and not any(s['lv'])]).buffer(1.2).buffer(-1.2); small = unary_union([s['g'].buffer(s['w'] / 2) for s in K['S'] if not s['foot'] and s['w'] <= 6.4 and not any(s['lv'])])
_sm = shapely.STRtree(polys(small.buffer(.2))); _fr = Polygon(win.exterior.buffer(1).exterior, []).difference(win.buffer(-1))
for p in polys(wide.intersection(win)):
    for ring in [p.exterior, *p.interiors]:
        _l = LineString(ring.coords).simplify(.12)
        for q in lines(_l.difference(unary_union(list(_sm.geometries[_sm.query(_l, 'intersects')]))).difference(unary_union(list(_xt.geometries[_xt.query(_l, 'intersects')]))).difference(_fr)):
            c = np.array(q.coords)
            for a, b in zip(c[:-1], c[1:]): CB.append((*a, *b))
say('lines', len(LN), 'kerbs', len(CB))
for x0, z0, x1, z1, w, c in LN:    # block style wears its paint in the cells
    if w < 9 or w > 60 or c > 1: continue
    n = int(max(1, np.hypot(x1 - x0, z1 - z0) / .6))
    for t in np.linspace(0, 1, n + 1):
        x, z = int(x0 + (x1 - x0) * t), int(z0 + (z1 - z0) * t)
        if 0 < x < W and 0 < z < D and S[z, x] == ID['asphalt']: S[z, x] = ID['asphalt_w' if c == 0 else 'asphalt_y']
# ---- signed distance to the road edge and to the edge of hard ground, half-metre samples
def sd(m, geo):
    o = np.zeros((D, W), 'f4')
    for z0 in range(0, D, 864):
        a, b = max(0, z0 - 8), min(D, z0 + 872); from rasterio.features import rasterize
        q = rasterize([(p, 1) for p in polys(geo)], out_shape=((b - a) * 3, W * 3), transform=(1 / 3, 0, 0, 0, 1 / 3, a), dtype='uint8') > 0; d = (nd.distance_transform_edt(q) - nd.distance_transform_edt(~q)) / 3; o[z0:min(D, z0 + 864)] = d[1::3, 1::3][z0 - a:z0 - a + min(864, D - z0)]
    return o
R_ = K['roadU']; hard = np.isin(S, [ID[n] for n in ('grass', 'drygrass', 'dirt', 'forest', 'rock', 'mud')]); G_ = nd.distance_transform_edt(~hard) - nd.distance_transform_edt(hard); G_ -= np.sign(G_) * .5; sdf = np.stack([np.clip(np.round(128 + sd(road, R_) / 5.3125 * 255), 0, 255), np.clip(np.round(128 + nd.gaussian_filter(G_, .7) / 5.3125 * 255), 0, 255)], -1).astype('u1')
# ---- corners pulled onto the exact outlines
DX = np.zeros((D + 1, W + 1, 2), 'f4'); DB = np.full((D + 1, W + 1), 9., 'f4')
def straighten(p, mask, sub, x0, z0, lim=.95):
    m = np.pad(mask, 1); c = m[:-1, :-1].astype(int) + m[1:, :-1] + m[:-1, 1:] + m[1:, 1:]; cz, cx = np.nonzero((c > 0) & (c < 4)); 
    if not len(cz): return
    P = np.c_[cx + x0, cz + z0].astype(float); best = np.full(len(P), 1e9); Q = P.copy(); vs = []
    for ring in [r for q in polys(p) for r in (q.exterior, *q.interiors)]:
        C = np.array(ring.coords); vs.append(C[:-1])
        for a, b in zip(C[:-1], C[1:]):
            d = b - a; L2 = d @ d
            if L2 < 1e-6: continue
            lo, hi = np.minimum(a, b) - 2, np.maximum(a, b) + 2; k = np.nonzero((P[:, 0] > lo[0]) & (P[:, 1] > lo[1]) & (P[:, 0] < hi[0]) & (P[:, 1] < hi[1]))[0]
            if not len(k): continue
            t = np.clip(((P[k] - a) @ d) / L2, 0, 1); q = a + t[:, None] * d; r = np.hypot(*(P[k] - q).T); u = r < best[k]; best[k[u]] = r[u]; Q[k[u]] = q[u]
    if len(P) < 4000:
        for v in np.concatenate(vs):
            r = np.hypot(*(P - v).T); i = r.argmin()
            if r[i] < .9: Q[i] = v; best[i] = r[i] * .2
    for i in np.nonzero(best < lim)[0]:
        x, z = int(P[i, 0]), int(P[i, 1])
        if 0 < x < W and 0 < z < D and best[i] < DB[z, x]: DB[z, x] = best[i]; DX[z, x] = Q[i] - P[i]
for p, n in R6['out']:
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - 1)), int(max(1, math.floor(z0) - 1)); x1, z1 = int(min(W - 1, math.ceil(x1) + 1)), int(min(D - 1, math.ceil(z1) + 1)); straighten(p, BID[z0:z1, x0:x1] == n, None, x0, z0)
for p, z, x in [*SHEDS, *WALLR.values()]:      # roof sheds and partition walls run straight too
    if not len(z): continue
    x0, z0 = max(1, int(x.min()) - 1), max(1, int(z.min()) - 1); q = np.zeros((int(z.max()) - z0 + 2, int(x.max()) - x0 + 2), bool); q[z - z0, x - x0] = True; straighten(p, q, None, x0, z0)
straighten(K['sea'], water, None, 0, 0)
disp = np.clip(np.round(DX * 64), -127, 127).astype('i1'); say('straightened corners', int((np.abs(disp).sum(-1) > 0).sum()))
# ---- runs
T = np.zeros((D, W), 'u1'); hdr = np.zeros((D // 16) * (W // 16), 'u4'); buf = []; NAMESEEN = set()
for cz in range(D // 16):
    v = V[cz * 16:cz * 16 + 16].copy(); hg = HG[cz * 16:cz * 16 + 16]; v[(yy[None, None] <= hg[..., None]) | (v == ID['water']) & water[cz * 16:cz * 16 + 16, :, None]] = 0
    d = np.diff(np.pad(v, ((0, 0), (0, 0), (1, 1))).astype('i2'), axis=2) != 0; z, x, y = np.nonzero(d); same = np.zeros(len(z), bool); same[:-1] = (z[1:] == z[:-1]) & (x[1:] == x[:-1]); k = np.nonzero(same)[0]; y0 = y[k]; n = y[k + 1] - y0; i_ = v[z[k], x[k], y0]; u = i_ > 0; z0, x0, y0, n, i_ = z[k][u], x[k][u], y0[u], n[u], i_[u]
    c = x0 // 16; o = np.argsort(c * 256 + (z0 * 16 + x0 % 16), kind='stable'); hdr[cz * (W // 16):(cz + 1) * (W // 16)] = np.bincount(c, minlength=W // 16); buf.append(np.c_[(z0 * 16 + x0 % 16)[o], y0[o], n[o], i_[o]].astype('u1')); NAMESEEN |= set(np.unique(i_).tolist())
runs = np.concatenate(buf); say('runs', len(runs), 'raw MB', round((len(runs) * 4 + 2 * W * D) / 1e6, 1))
exec(open('names_marks.py').read())
# ---- road graph
P_ = K['pieces']; used = {}; RN, RE = [], []
_low = {n for k in set(K['cov']) | set(K['opened']) for n in (P_[k]['a'], P_[k]['b'])}      # only what really runs below: a street crossing on top of a tunnel stays up
def nd_(i):
    if i not in used:
        used[i] = len(RN); x, z = K['nodes'][i]; h = K['hh'].get(i, 0); q = [round(x, 1), round(z, 1)]
        if h > .4: q.append(round(8 + h, 2))
        elif i in _low and g[int(z), int(x)] < -.3: q.append(round(8 + float(g[int(z), int(x)]), 2))
        RN.append(q)
    return used[i]
cls = {'trunk': 0, 'motorway': 0, 'primary': 0, 'secondary': 0, 'tertiary': 1}
for k, p in enumerate(P_):
    s = p['s']; a, b = K['nodes'][p['a']], K['nodes'][p['b']]
    if s['foot'] or s['name'] == '大港橋' or p['a'] == p['b'] or not (0 < a[0] < W and 0 < b[0] < W and 0 < a[1] < D and 0 < b[1] < D): continue
    ok = int(p['lv'] >= 0 or k in K['cov'] or k in K['opened']); c = 3 if s['s'] == 'parking_aisle' else cls.get(s['c'], 2); i, j = nd_(p['a']), nd_(p['b'])
    if s['ow'] < 0: i, j = j, i
    RE.append([i, j, s['w'], int(s['ow'] != 0), c, ok])
    if k in OFFE: RE[-1][5] = 0
# drive every lane once on the finished blocks: what is walled off by a stack, a crane leg or a pillar is closed
_SOFT = np.zeros(256, bool); _SOFT[[ID[n] for n in NAMES if n in ('water', 'indoor', 'reed', 'flower_o', 'flower_r', 'ceil_light')] + [0]] = True; _bad = []
for r_ in RE:
    a, b = RN[r_[0]], RN[r_[1]]
    if not r_[5] or r_[4] == 3 or len(a) > 2 and a[2] > 8 or len(b) > 2 and b[2] > 8: continue
    l_ = math.hypot(b[0] - a[0], b[1] - a[1])
    if l_ < .5: continue
    ux, uz = (b[0] - a[0]) / l_, (b[1] - a[1]) / l_; o = r_[2] * .25 if r_[2] > 6 else min(1.4, r_[2] * .2); t = np.arange(0, l_, .7); blk = False
    for sg in ((1,) if r_[3] else (1, -1)):
        for e in (-.8, .8):
            x = a[0] + ux * t - uz * (o * sg + e); z = a[1] + uz * t + ux * (o * sg + e); xi, zi = np.clip(x.astype(int), 0, W - 1), np.clip(z.astype(int), 0, D - 1); h = 8 + np.round(np.maximum(g[zi, xi], -7)).astype(int); blk |= bool((~_SOFT[V[zi, xi, np.minimum(H - 1, h + 1)]] & ~_SOFT[V[zi, xi, h]]).any())
    x = a[0] + ux * t; z = a[1] + uz * t; q_ = g[np.clip(z.astype(int), 0, D - 1), np.clip(x.astype(int), 0, W - 1)]; blk |= r_[4] == 2 and len(q_) > 1 and bool((np.abs(np.diff(q_)) > 1.3).any())
    if blk: r_[5] = 0; _bad.append((r_[4], round(a[0]), round(a[1]), r_[2]))
say('lanes closed by what stands on them', len(_bad), 'of', len(RE), 'main ones', [q for q in _bad if q[0] < 2][:40])
say('graph', len(RN), len(RE))
u16 = lambda a: np.asarray(np.clip(np.round(np.asarray(a, float) * 16), 0, 65535), '<u2').tobytes()
def rooms_behind():
    """which windows look into real rooms: 1 all floors, 4 the ground floor only, 0 none (those get a painted room instead of a hole)"""
    n = 0
    for f in R6['FAC']:
        a, b, y0, h, fh = np.array(f[:2], float), np.array(f[2:4], float), int(round(f[4])), f[5], max(2.5, f[12]); d = b - a; L = np.hypot(*d)
        if L < .5: f[17] = 0; continue
        q = np.array([-d[1], d[0]]) / L; hit = [0, 0]
        for k, y in enumerate((y0 + 1, int(y0 + fh + 1))):
            if k and (h < fh + 3 or y >= V.shape[2]): hit[1] = hit[0]; continue
            for t in (.5, .25, .75, .1, .9):
                for w_ in (1.5, 2.3, -1.5, -2.3):
                    p_ = a + d * t + q * w_; i, j = int(p_[1]), int(p_[0])
                    if 0 <= i < V.shape[0] and 0 <= j < V.shape[1] and V[i, j, y] == ID['indoor']: hit[k] = 1
        f[17] = 1 if hit[1] else 4 if hit[0] else 0; n += f[17] > 0
    say('facades with rooms behind', n, 'of', len(R6['FAC']))
rooms_behind()
F = np.array(R6['FAC'], float) if R6['FAC'] else np.zeros((0, 18)); fo = np.zeros((len(F), 18), '<u2'); fo[:, :4] = np.round(F[:, :4] * 16); fo[:, 4:10] = F[:, 4:10]; fo[:, 10:17] = np.round(F[:, 10:17] * 32); fo[:, 17] = F[:, 17]
rt = []; rti = lambda n: rt.index(n) if n in rt else (rt.append(n), len(rt) - 1)[1]; tau = 2 * math.pi; ang = lambda a: int(round((a % tau) / tau * 256)) % 256
lifts = [[rti(l[0]), *[round(float(v), 3) for v in l[1:4]], *map(int, l[4:])] for l in LM['lifts']]
room = b''.join(bytes([rti(b), rti(n)]) + int(num).to_bytes(2, 'little') + u16([x, z, u, v]) + bytes([ang(a), y, h, f]) for b, n, num, x, z, u, v, a, y, h, f in LM['rooms'])
door = b''.join(u16([x, z]) + bytes([y, ang(a), k, int(h * 10)]) for x, z, y, a, k, h in LM['doors'])
furn = b''.join(bytes([FI[k], int(y)]) + u16([x, z]) + bytes([ang(a)]) for k, y, x, z, a in LM['furn'] if k in FI)
tree_ = b''.join(u16([x, z]) + bytes([min(255, int(r * 30)), int(h), min(255, int(c * 20)), k]) for x, z, r, h, c, k in TR)
la = np.array(LN, float).reshape(-1, 6); lo = np.zeros((len(la), 6), '<u2'); lo[:, :4] = np.clip(np.round(la[:, :4] * 16), 0, 65535); lo[:, 4:] = la[:, 4:]
h16 = HG.astype('i4') * 16 + np.clip(np.round(HF / 254. * 16), -8, 7).astype('i4'); d2 = np.diff(np.diff(h16, axis=1, prepend=0), axis=0, prepend=0); zz_ = ((d2 << 1) ^ (d2 >> 31)).astype('u4').astype('<u2'); hbytes = (zz_ & 255).astype('u1').tobytes() + (zz_ >> 8).astype('u1').tobytes()
sq = ((sdf // 5) * 5 + 2 * (sdf > 0)).astype('u1'); eq = EID.astype('<u4')
rb_ = np.array([[x0 * 16, z0 * 16, h0 * 64, x1 * 16, z1 * 16, h1 * 64, w * 64, f] for x0, z0, h0, x1, z1, h1, w, f in RIB], float).reshape(-1, 8)
parts = dict(disp=disp.transpose(2, 0, 1).tobytes(), eid=(eq & 255).astype('u1').tobytes() + (eq >> 8 & 255).astype('u1').tobytes() + ((eq >> 16).astype('u1').tobytes() if len(FAC) > 65535 else b''), fac=fo.tobytes(), furn=furn, tree=tree_, line=lo.tobytes(), sdf=sq.transpose(2, 0, 1).tobytes(), quad=bytes(QUAD), wall=np.packbits(wmask).tobytes(), curb=u16(CB), door=door, room=room, rib=np.round(rb_).astype('<u2').tobytes())
pad = lambda b: b + b'\0' * (-len(b) % 4)
def pack(meta, raw, path):
    z = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode(); n = 1 << 20; json.dump([meta, *[z[i:i + n] for i in range(0, len(z), n)]], open(path, 'w'), ensure_ascii=False, separators=(',', ':')); say(path, round(len(z) / 1e6, 2), 'MB, raw', round(len(raw) / 1e6, 1))
raw = hdr.tobytes() + hbytes + S.tobytes() + runs.T.tobytes(); os.makedirs(OUT, exist_ok=True)
tram = []
lr = [r['g'].intersection(box(3, 3, W - 3, D - 3)) for r in RAIL if r['class'] == 'light_rail']
if lr:
    q = shapely.line_merge(unary_union([l for r in lr for l in lines(r)])); tram = [[round(float(v), 1) for c in l.simplify(.3).coords for v in c] for l in lines(q) if l.length > 260]
say('tram lines', [int(len(t) / 2) for t in tram])
pack(dict(zid=ZID, zn=ZNAME, gx=X0G, gz=Z0G, off=[OX, OZ], W=W, D=D, H=H, G=G, names=NAMES, lamps=LM['lamps'], signs=LM['signs'], marks=MARKS, lat0=LA1, lon0=LO0, mlat=round(MZ, 2), mlon=round(MX, 2), runs=len(runs), raw=len(raw)), raw, f'{OUT}/{ZID}-world.json')
pack(dict(courts=CT, rt=rt, lifts=lifts, furn=FURN, roads=dict(n=RN, e=RE), sizes={k: len(v) for k, v in parts.items()}, port=dict(cranes=LM['cranes'], ships=LM['ships'], yards=LM['yards'], rtg=LM['rtg'], roofs=LM['roofs'], pts=LM['points'], models=LM['models'], boats=LM['boats'], pods=LM['pods'], bridge=LM['bridge'], tram=tram, jibs=HB.JIBS)), b''.join(pad(v) for v in parts.values()), f'{OUT}/{ZID}-extra.json')
say({k: round(len(v) / 1e6, 2) for k, v in parts.items()})
# ---- picture from above
for x, z, r, h, c, k in TR:
    i, j = int(z), int(x); q = max(1, int(r)); t = min(H - 1, 8 + int(round(g[i, j])) + int(h + c)); o_ = V[i - q:i + q + 1, j - q:j + q + 1, t]; o_[o_ == 0] = LV[k if k < 3 else 1]
tx = {'ghost': (150, 90, 70), 'water': (62, 92, 112), 'asphalt': (92, 96, 102), 'asphalt_w': (200, 200, 200), 'asphalt_y': (200, 170, 70), 'concrete': (168, 168, 162), 'forest': (52, 78, 50), 'grass': (96, 130, 78), 'leaf_dark': (58, 88, 52), 'leaf_mid': (74, 108, 60), 'leaf_light': (98, 132, 72), 'roof_gray': (140, 144, 146), 'roof_tin': (168, 176, 178), 'roof_white': (226, 228, 226), 'roof_red': (160, 72, 58), 'roof_orange': (214, 120, 50), 'roof_blue': (86, 140, 190), 'roof_green': (96, 142, 118), 'apron': (182, 182, 176), 'quay': (196, 196, 190), 'rock': (110, 108, 100), 'paver': (176, 160, 150), 'tilepave': (190, 180, 170), 'ballast': (120, 112, 104), 'turf_a': (92, 150, 72), 'runway': (70, 72, 76), 'seat_org': (230, 120, 40), 'dirt': (140, 118, 90), 'drygrass': (150, 146, 100)}
tx.update({'grasspave': (110, 140, 90), 'track_red': (170, 80, 60), 'deck_wood': (150, 120, 90), 'court_blue': (60, 100, 170), 'court_green': (60, 140, 100), 'town_white': (220, 216, 208), 'rail': (150, 160, 165), 'dirt': (128, 116, 100)}); pal = np.full((256, 3), 150, 'u1')
for n, c in tx.items(): pal[ID[n]] = c
top = np.zeros((D, W), 'u1'); hgt = HG.astype(int).copy(); top[:] = S
for z in range(0, D, 64):
    v = V[z:z + 64]; nz = v != 0; nz &= yy[None, None] > HG[z:z + 64, :, None]; an = nz.any(2); t = H - 1 - nz[:, :, ::-1].argmax(2); q = np.take_along_axis(v, t[..., None], 2)[..., 0]; top[z:z + 64] = np.where(an, q, S[z:z + 64]); hgt[z:z + 64] = np.where(an, t, HG[z:z + 64])
im = pal[top].astype(float); sh = np.clip((np.roll(hgt, (1, 1), (0, 1)) - hgt), 0, 12)[..., None]; im = im * (1 - sh * .035); im[deck] = (112, 114, 118); im[tun & over] = pal[ID['water']]; Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(f'{GEO}/top.png'); np.save(f'{GEO}/top_h.npy', hgt.astype('u1')); json.dump(dict(cranes=LM['cranes'], models=LM['models'], tram=tram, ribbon=[[round(float(v), 1) for v in r[:7]] for r in RIB]), open(f'{GEO}/lm.json', 'w'))
