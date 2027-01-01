"""Trees, markings, kerbs, outlines, names -> world.json and extra.json; also a top-down picture to hold against the photo."""
from common import *
import json, math, pickle, gzip, base64, collections, sys
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import shape
rng = np.random.default_rng(5); say = lambda *a: print(*a, flush=True)
NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}; FURN = json.load(open('furn.json')); FI = {n: i for i, n in enumerate(FURN)}
Z = np.load(f'{GEO}/s6v.npz'); g, S, EID, BID, WB, NOT = [Z[k].copy() for k in ('g', 'S', 'EID', 'BID', 'WB', 'NOTREE')]; V = np.load(f'{GEO}/s6V.npy'); R6 = pickle.load(open(f'{GEO}/s6.pkl', 'rb')); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); A = np.load(f'{GEO}/s4a.npz'); LM = R6['LM']
road, water, deck, tun, emb = A['road'], A['water'].copy(), A['deck'], A['tun'], A['embank']; s1 = np.load(f'{GEO}/s1.npz'); veg = s1['veg']; e_ = s1['e']; water &= S == ID['mud']; lu = load('land_use'); inf = load('infrastructure')
# ---- courts
CT = []; QUAD = bytearray()
def quad(idn, pts): 
    QUAD.extend([ID[idn], len(pts)])
    for x, z in pts: QUAD.extend(int(round(x * QC)).to_bytes(2, 'little') + int(round(z * QC)).to_bytes(2, 'little'))
def court(t, n, x, z, a, L, Wd, col, lvl=None):
    q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [L / 2 + 1.6, Wd / 2 + 1.2]; c, s = math.cos(a), math.sin(a); P = np.c_[x + q[:, 0] * c - q[:, 1] * s, z + q[:, 0] * s + q[:, 1] * c]; m = ras(Polygon(P)); 
    if BID[m].any() or water[m].any(): say('court blocked', n); return
    y = int(round(np.median(g[m]))) if lvl is None else lvl; mm = nd.binary_dilation(m, iterations=1); g[mm] = y; S[m] = ID[col]; NOT[nd.binary_dilation(m, iterations=2)] = 1; V[mm, 8:20] = 0; CT.append(dict(t=t, n=n, x=x, z=z, a=round(a, 4), L=L, W=Wd, y=8 + y, i=0)); quad(col, P)
for i, (x, z) in enumerate(((3970.6, 1922.7), (3994, 1941.7), (4017.4, 1960.6))): court('bk', f'大義國中籃球場 {i + 1}', x, z, math.radians(39), 28, 15, 'court_blue' if i % 2 else 'court_green')
court('vb', '大義國中排球場', 4043.7, 1980.7, math.radians(37), 18, 9, 'court_blue'); court('bk', '海青工商籃球場', 3247, 2007, math.radians(90), 28, 15, 'court_green'); court('bk', '永清國小籃球場', 3431.4, 1981.8, math.radians(53.6), 26, 14, 'court_blue')
court('tn', '中正堂網球場', 2768.9, 1088, math.radians(-24), 23.77, 10.97, 'court_green'); court('bd', '左營大路羽球場', 3519, 1617.4, 0, 13.4, 6.1, 'court_green'); court('fb', '勝利路足球場', 4178.8, 1746.6, math.radians(-49.1), 88, 48, 'turf_a')
ox, oz = OFFSHORE; court('vb', '平臺排球場', 1200 + ox, 80 + oz, 0, 18, 9, 'court_blue', 0); court('bk', '平臺籃球場', 1245 + ox, 82 + oz, 0, 28, 15, 'court_green', 0)
for i in range(2): court('bd', f'平臺羽球場 {i + 1}', 1190 + i * 18 + ox, 95 + oz, 0, 13.4, 6.1, 'court_green', 0)
court('pk', '平臺匹克球場', 1235 + ox, 98 + oz, 0, 13.4, 6.1, 'court_blue', 0); court('tt', '平臺桌球桌', 1262 + ox, 98 + oz, 0, 2.74, 1.525, 'court_blue', 0)
court('fb', '平臺足球場', 620 + ox, 107 + oz, 0, 78, 52, 'turf_a', 0)
# ---- trees
PIC = '--pic' in sys.argv; LEAF = []; TR = []; LV = [ID['leaf_dark'], ID['leaf_mid'], ID['leaf_light']]; vf = nd.uniform_filter(veg.astype('f4'), 7); occ = NOT | water | road | (V[:, :, 8:].any(2)); near = nd.distance_transform_edt(~occ); noise = nd.gaussian_filter(rng.random((D // 16, W // 16)), 2); noise = (noise - noise.min()) / np.ptp(noise)
def tree(x, z, r, h, c, k):
    xi, zi = int(x), int(z); y = 8 + int(round(g[zi, xi])); TR.append((x, z, r, h, c, k)); R_ = int(math.ceil(r)); x0, x1, z0, z1 = xi - R_, xi + R_ + 1, zi - R_, zi + R_ + 1
    if x0 < 0 or z0 < 0 or x1 > W or z1 > D: return
    if not PIC: return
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
lake = max((p for r in load('water') if r['name'] == '蓮池潭' for p in polys(r['g'])), key=lambda p: p.area).buffer(6.5).exterior      # a loose row along the lakeside walk, palms here and there
for t in np.arange(0, lake.length, 9.5):
    p = lake.interpolate(t + rng.uniform(-2, 2)); x, z = p.x, p.y
    if 4 < x < W - 5 and 4 < z < D - 5 and near[int(z), int(x)] > 1.2: q = rng.random(); tree(x, z, *((2.3, float(rng.integers(6, 9)), 1.5, 4) if q < .34 else (rng.uniform(2.2, 3.2), 3., rng.uniform(1.8, 2.6), int(rng.integers(0, 3)))))
for x, z in R6['LM'].get('trees', []): tree(x, z, 1.5, 4, 1.3, 4)
say('trees', len(TR))
# ---- ground arrays
E = 8 + g; HG = (np.round(E) - 1).astype(int); HF = np.clip(np.round((E - np.round(E)) * 254), -127, 127).astype('i1'); HG[water] = 1; HF[water] = 0; HG = HG.astype('u1')
wmask = WB | (nd.binary_dilation(water, iterations=2) & ~water & (g < 1.5) & (S != ID['rock']))
# voxels that ended up inside the hill are dropped
yy = np.arange(H, dtype='i4'); say('max top', HG.max())
# ---- markings
LN = []; CB = []
def ln_(a, b, w, c): LN.append((a[0], a[1], b[0], b[1], w, c))
def dash(g_, on, off, w, c):
    t = 1.
    while t < g_.length - 1:
        a, b = g_.interpolate(t), g_.interpolate(min(t + on, g_.length)); ln_((a.x, a.y), (b.x, b.y), w, c); t += on + off
okp = lambda x, z: 1 < x < W - 1 and 1 < z < D - 1
def solid(g_, w, c):
    P = np.array(g_.simplify(.12).coords)
    for a, b in zip(P[:-1], P[1:]):
        if okp(*a) and okp(*b): ln_(a, b, w, c)
RIN = K['roadU'].buffer(-.25)
J = collections.Counter(); 
for s in K['S']:
    if s['foot']: continue
    for i in (0, -1): J[s['pts'][i][1]] += 1
jn = [Point(p[2]) for s in K['S'] if not s['foot'] and s['w'] > 5.5 for p in s['pts'] if p[1]]; cnt = collections.Counter(p[1] for s in K['S'] if not s['foot'] and s['w'] > 4 for p in s['pts'] if p[1]); inter = unary_union([Point(p[2]).buffer(s['w'] / 2 + 4) for s in K['S'] if not s['foot'] and s['w'] > 5.5 for p in s['pts'] if p[1] and cnt[p[1]] > 2]); win = box(2, 2, W - 2, D - 2)
xw = [s for s in K['S'] if s['s'] == 'crosswalk']; xz = unary_union([s['g'].buffer(2.6) for s in xw])
for s in K['S']:
    if s['foot'] or s['w'] < 5.5 or s['s'] in ('parking_aisle', 'driveway') or any(v < 0 for v in s['lv']): continue
    for q in lines(s['g'].intersection(win).difference(inter).difference(xz)):
        if q.length < 5: continue
        hw = s['w'] / 2
        if any(s['lv']) and all(s['lv']): continue
        off_ = lambda o: [r for l in lines(q.offset_curve(o)) for r in lines(l.intersection(RIN))] if abs(o) > .01 else [q]
        if s['ow']:
            n_ = max(1, int(round((s['w'] - .6) / 3.4)))
            for k in range(1, n_):
                for r in off_(-hw + .3 + (s['w'] - .6) * k / n_): dash(r, 4, 6, 11, 0)
        elif s['w'] > 6.4:
            n_ = max(1, int(round((hw - .5) / 3.4)))
            if s['c'] in ('primary', 'secondary') or n_ > 1:
                for o in (-.18, .18):
                    for r in off_(o): solid(r, 11, 1)
                for k in range(1, n_):
                    for sg in (-1, 1):
                        for r in off_(sg * (hw - .3) * k / n_): dash(r, 4, 6, 11, 0)
            elif s['c'] == 'tertiary': solid(q, 12, 1)
            else: dash(q, 4, 4, 11, 1)
        if s['w'] > 7:
            for o in (-hw + .45, hw - .45):
                for r in off_(o):
                    if r.length > 3: solid(r, 12, 0)
EMB = K['embU'].buffer(1.2); RIN = K['roadU'].buffer(-.3); shapely.prepare(RIN)
for s in xw:
    bb = box(*s['g'].bounds).buffer(3); q = s['g'].intersection(shapely.clip_by_rect(RIN, *bb.bounds)).difference(EMB)
    for q in lines(q):
        t = .5
        while t < q.length - .3:
            a, b = q.interpolate(t), q.interpolate(min(q.length, t + .5)); d = np.array([b.x - a.x, b.y - a.y]); l = np.hypot(*d)
            if l > .1 and okp(a.x, a.y): n = np.array([-d[1], d[0]]) / l * 1.5; ln_((a.x - n[0], a.y - n[1]), (a.x + n[0], a.y + n[1]), 42, 0)
            t += .95
for r in surface_rail():
    for o in (-.55, .55):
        for q in lines(r.intersection(win)):
            for u in lines(q.offset_curve(o)): solid(u, 8, 2)
for r in inf:
    if r['class'] == 'parking_space' and r['g'].area > 4 and win.contains(r['g']):
        c = np.array(r['g'].exterior.coords)
        for a, b in zip(c[:-1], c[1:]): ln_(a, b, 9, 0)
for c in CT:
    ca, sa = math.cos(c['a']), math.sin(c['a']); P = [(c['x'] + u * ca - v * sa, c['z'] + u * sa + v * ca) for u, v in ((-c['L'] / 2, -c['W'] / 2), (c['L'] / 2, -c['W'] / 2), (c['L'] / 2, c['W'] / 2), (-c['L'] / 2, c['W'] / 2))]
    if c['t'] == 'tt': continue
    for i in range(4): ln_(P[i], P[(i + 1) % 4], 6, 0)
    ln_(((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2), ((P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2), 6, 0)
wide = unary_union([s['g'].buffer(s['w'] / 2 + 5, cap_style='flat') for s in K['S'] if not s['foot'] and s['w'] > 5.5 and s['s'] != 'parking_aisle' and not any(s['lv'])]); nok = unary_union([xz, K['deckU'].buffer(.3), K['sea'].buffer(1.2)]); keepk = wide.difference(nok).intersection(win.buffer(-1)); shapely.prepare(keepk)
def solo(a, b):
    n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / (np.hypot(*n) + 1e-9); c = [(np.array(a) + b) / 2 + n * k for k in (-1.3, 1.3)]; return not all(0 <= x < W and 0 <= z < D and road[int(z), int(x)] for x, z in c)
for p in polys(K['roadU'].intersection(win)):      # the kerb runs along the surveyed edge, but not where a lane goes on behind it
    for ring in [p.exterior, *p.interiors]:
        for q in lines(LineString(ring.coords).simplify(.12).intersection(keepk)):
            if q.length < 1.5: continue
            c = np.array(q.coords)
            for a, b in zip(c[:-1], c[1:]):
                n_ = max(1, int(np.hypot(*(b - a)) // 3)); t = [a + (b - a) * i / n_ for i in range(n_ + 1)]; k_ = [solo(t[i], t[i + 1]) for i in range(n_)]; i = 0
                while i < n_:
                    j = i
                    while j < n_ and k_[j]: j += 1
                    if j > i: CB.append((*t[i], *t[j]))
                    i = j + 1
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
from rasterio import features as rf_
ex_ = road & ~tun & ~deck & ~ras(K['roadU'].buffer(.3)); ex_ = nd.binary_opening(ex_, structure=np.ones((3, 3))); say('lanes beyond the survey', int(ex_.sum()))
EX = unary_union([shape(q).buffer(.9).simplify(.7).buffer(-.9) for q, v in rf_.shapes(ex_.astype('u1'), mask=ex_) if v]); R_ = unary_union([K['roadU'], EX]); R_ = R_.union(EX.buffer(2).intersection(R_.buffer(1.3, quad_segs=2).buffer(-1.3, quad_segs=2)))
hard = np.isin(S, [ID[n] for n in ('grass', 'drygrass', 'dirt', 'forest', 'rock', 'mud')]); iw = nd.distance_transform_edt(water, return_distances=False, return_indices=True); hard = hard[iw[0], iw[1]]   # the edge of the water takes the kind of ground next to it
G_ = nd.distance_transform_edt(~hard) - nd.distance_transform_edt(hard); G_ -= np.sign(G_) * .5; sdf = np.stack([np.clip(np.round(128 + sd(road, R_) / 5.3125 * 255), 0, 255), np.clip(np.round(128 + nd.gaussian_filter(G_, .7) / 5.3125 * 255), 0, 255)], -1).astype('u1')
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
    if n < 0: straighten(p, deck if n == -1 else emb, None, 0, 0); continue
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - 1)), int(max(1, math.floor(z0) - 1)); x1, z1 = int(min(W - 1, math.ceil(x1) + 1)), int(min(D - 1, math.ceil(z1) + 1)); m_ = BID[z0:z1, x0:x1] == n; straighten(p, m_, None, x0, z0)
    if n in R6['par']:   # inner edge of the parapet
        q = p.buffer(-1.25, join_style='mitre')
        if not q.is_empty: straighten(q, nd.binary_erosion(m_, structure=np.ones((3, 3))), None, x0, z0, 1.2)
for p, m_, x0, z0 in R6['fine']: straighten(p, m_, None, x0, z0, .9)
straighten(K['sea'], water, None, 0, 0)
disp = np.clip(np.round(DX * 64), -127, 127).astype('i1'); say('straightened corners', int((np.abs(disp).sum(-1) > 0).sum()))
# ---- runs
T = np.zeros((D, W), 'u1'); hdr = np.zeros((D // 16) * (W // 16), 'u4'); buf = []; NAMESEEN = set()
for cz in range(D // 16):
    v = V[cz * 16:cz * 16 + 16].copy(); hg = HG[cz * 16:cz * 16 + 16]; v[(yy[None, None] <= hg[..., None]) | (v == ID['water'])] = 0
    d = np.diff(np.pad(v, ((0, 0), (0, 0), (1, 1))).astype('i2'), axis=2) != 0; z, x, y = np.nonzero(d); same = np.zeros(len(z), bool); same[:-1] = (z[1:] == z[:-1]) & (x[1:] == x[:-1]); k = np.nonzero(same)[0]; y0 = y[k]; n = y[k + 1] - y0; i_ = v[z[k], x[k], y0]; u = i_ > 0; z0, x0, y0, n, i_ = z[k][u], x[k][u], y0[u], n[u], i_[u]
    c = x0 // 16; o = np.argsort(c * 256 + (z0 * 16 + x0 % 16), kind='stable'); hdr[cz * (W // 16):(cz + 1) * (W // 16)] = np.bincount(c, minlength=W // 16); buf.append(np.c_[(z0 * 16 + x0 % 16)[o], y0[o], n[o], i_[o]].astype('u1')); NAMESEEN |= set(np.unique(i_).tolist())
runs = np.concatenate(buf); say('runs', len(runs), 'raw MB', round((len(runs) * 4 + 2 * W * D) / 1e6, 1))
exec(open('names_marks.py').read())
# ---- road graph
P_ = K['pieces']; used = {}; RN, RE = [], []
def nd_(i):
    if i not in used: used[i] = len(RN); x, z = K['nodes'][i]; RN.append([round(x, 1), round(z, 1)])
    return used[i]
cls = {'trunk': 0, 'motorway': 0, 'primary': 0, 'secondary': 0, 'tertiary': 1}
for k, p in enumerate(P_):
    s = p['s']; a, b = K['nodes'][p['a']], K['nodes'][p['b']]
    if s['foot'] or p['a'] == p['b'] or not (0 < a[0] < W and 0 < b[0] < W and 0 < a[1] < D and 0 < b[1] < D): continue
    ok = int(k not in K['elset'] and p['lv'] >= 0 and not s['rb'] or s['rb']); c = 3 if s['s'] == 'parking_aisle' else cls.get(s['c'], 2); i, j = nd_(p['a']), nd_(p['b'])
    if s['ow'] < 0: i, j = j, i
    RE.append([i, j, s['w'], int(s['ow'] != 0), c, ok])
say('graph', len(RN), len(RE))
u16 = lambda a: np.asarray(np.clip(np.round(np.asarray(a, float) * QC), 0, 65535), '<u2').tobytes()
F = np.array(R6['FAC'], float); fo = np.zeros((len(F), 18), '<u2'); fo[:, :4] = np.round(F[:, :4] * QC); fo[:, 4:10] = F[:, 4:10]; fo[:, 10:17] = np.round(F[:, 10:17] * 32); fo[:, 17] = F[:, 17]
rt = []; rti = lambda n: rt.index(n) if n in rt else (rt.append(n), len(rt) - 1)[1]; tau = 2 * math.pi; ang = lambda a: int(round((a % tau) / tau * 256)) % 256
lifts = [[rti(l[0]), *[round(float(v), 3) for v in l[1:4]], *map(int, l[4:])] for l in LM['lifts']]
room = b''.join(bytes([rti(b), rti(n)]) + int(num).to_bytes(2, 'little') + u16([x, z, u, v]) + bytes([ang(a), y, h, f]) for b, n, num, x, z, u, v, a, y, h, f in LM['rooms'])
door = b''.join(u16([x, z]) + bytes([y, ang(a), k, int(h * 10)]) for x, z, y, a, k, h in LM['doors'])
furn = b''.join(bytes([FI[k], int(y)]) + u16([x, z]) + bytes([ang(a)]) for k, y, x, z, a in LM['furn'] if k in FI)
tree_ = b''.join(u16([x, z]) + bytes([min(255, int(r * 30)), int(h), min(255, int(c * 20)), k]) for x, z, r, h, c, k in TR)
LN += [q[:6] for q in LM['base'].get('paint', []) if q[6] == 8]; LM['base']['paint'] = [q for q in LM['base'].get('paint', []) if q[6] != 8]      # the base's own markings; those on the carrier keep their height
la = np.array(LN); lo = np.zeros((len(la), 6), '<u2'); lo[:, :4] = np.clip(np.round(la[:, :4] * QC), 0, 65535); lo[:, 4:] = la[:, 4:]
h16 = HG.astype('i4') * 16 + np.clip(np.round(HF / 254. * 16), -8, 7).astype('i4'); d2 = np.diff(np.diff(h16, axis=1, prepend=0), axis=0, prepend=0); zz_ = ((d2 << 1) ^ (d2 >> 31)).astype('u4').astype('<u2'); hbytes = (zz_ & 255).astype('u1').tobytes() + (zz_ >> 8).astype('u1').tobytes()
sq = ((sdf // 5) * 5 + 2 * (sdf > 0)).astype('u1'); eh = EID > 65535; eq = np.where(eh, EID - 65535, EID).astype('<u2')
parts = dict(disp=disp.transpose(2, 0, 1).tobytes(), eid=(eq & 255).astype('u1').tobytes() + (eq >> 8).astype('u1').tobytes(), eidh=np.packbits(eh).tobytes(), fac=fo.tobytes(), furn=furn, tree=tree_, line=lo.tobytes(), sdf=sq.transpose(2, 0, 1).tobytes(), quad=bytes(QUAD), wall=np.packbits(wmask).tobytes(), curb=u16(CB), door=door, room=room)
pad = lambda b: b + b'\0' * (-len(b) % 4)
def pack(meta, raw, path):
    z = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode(); n = 1 << 20; json.dump([meta, *[z[i:i + n] for i in range(0, len(z), n)]], open(path, 'w'), ensure_ascii=False, separators=(',', ':')); say(path, round(len(z) / 1e6, 2), 'MB, raw', round(len(raw) / 1e6, 1))
dl_, il_ = nd.distance_transform_edt(water, return_indices=True); ring = water & (dl_ < 2.3); S[ring] = S[il_[0][ring], il_[1][ring]]   # straightened quays reach a little over the water cells
raw = hdr.tobytes() + hbytes + S.tobytes() + runs.T.tobytes(); os.makedirs(OUT, exist_ok=True)
pack(dict(W=W, D=D, H=H, G=G, names=NAMES, lamps=LM['lamps'], signs=LM['signs'], marks=MARKS, lat0=LA1, lon0=LO0, mlat=round(MZ, 2), mlon=round(MX, 2), runs=len(runs), raw=len(raw)), raw, f'{OUT}/world.json')
pack(dict(courts=CT, rt=rt, lifts=lifts, furn=FURN, roads=dict(n=RN, e=RE), sizes={k: len(v) for k, v in parts.items()}, port=dict(cranes=LM['cranes'], ships=LM['ships'], yards=LM['yards'], rtg=LM['rtg'], roofs=LM['roofs'], pts=LM['points'], base=LM['base'], mesh=LM.get('mesh', [])), rails=R6['LM'].get('rails', []), pl={k: (np.round(np.array(v, float), 2).tolist()) for k, v in _p['PL'].items()}), b''.join(pad(v) for v in parts.values()), f'{OUT}/extra.json')
say({k: round(len(v) / 1e6, 2) for k, v in parts.items()})
# ---- picture from above
if not PIC: sys.exit()
V[water, 5] = np.where(V[water, 5] == 0, ID['water'], V[water, 5])
for b, a, t, l in LEAF: V[b, a, t] = l
tx = {'ghost': (150, 90, 70), 'water': (62, 92, 112), 'asphalt': (92, 96, 102), 'asphalt_w': (200, 200, 200), 'asphalt_y': (200, 170, 70), 'concrete': (168, 168, 162), 'forest': (52, 78, 50), 'grass': (96, 130, 78), 'leaf_dark': (58, 88, 52), 'leaf_mid': (74, 108, 60), 'leaf_light': (98, 132, 72), 'roof_gray': (140, 144, 146), 'roof_tin': (168, 176, 178), 'roof_white': (226, 228, 226), 'roof_red': (160, 72, 58), 'roof_orange': (214, 120, 50), 'roof_blue': (86, 140, 190), 'roof_green': (96, 142, 118), 'apron': (182, 182, 176), 'quay': (196, 196, 190), 'rock': (110, 108, 100), 'paver': (176, 160, 150), 'tilepave': (190, 180, 170), 'ballast': (120, 112, 104), 'turf_a': (92, 150, 72), 'runway': (70, 72, 76), 'seat_org': (230, 120, 40), 'dirt': (140, 118, 90), 'drygrass': (150, 146, 100)}
pal = np.full((256, 3), 150, 'u1')
for n, c in tx.items(): pal[ID[n]] = c
top = np.zeros((D, W), 'u1'); hgt = HG.astype(int).copy(); top[:] = S
for z in range(0, D, 64):
    v = V[z:z + 64]; nz = v != 0; nz &= yy[None, None] > HG[z:z + 64, :, None]; an = nz.any(2); t = H - 1 - nz[:, :, ::-1].argmax(2); q = np.take_along_axis(v, t[..., None], 2)[..., 0]; top[z:z + 64] = np.where(an, q, S[z:z + 64]); hgt[z:z + 64] = np.where(an, t, HG[z:z + 64])
im = pal[top].astype(float); sh = np.clip((np.roll(hgt, (1, 1), (0, 1)) - hgt), 0, 12)[..., None]; im = im * (1 - sh * .035); Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(f'{GEO}/top.png'); np.save(f'{GEO}/top_h.npy', hgt.astype('u1'))
