"""Ground, roads, viaducts and tunnels of one harbour window (1 cell = 1 m)."""
from common import *
from s3_roads import *
import json, math, pickle, sys, collections, heapq
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
s1 = np.load(f'{GEO}/s1.npz'); water = s1['water'].copy(); veg = s1['veg']; e = s1['e']; lum = s1['lum']
say = lambda *a: print(ZID, *a, flush=True)
# ---------------------------------------------------------------- sea, breakwaters, pontoons, the fictional flight platform
inf = load('infrastructure'); BW = []; PON = []
for r in inf:
    if r['class'] in ('breakwater', 'groyne'): BW.append(r['g'] if r['g'].area > 0 else r['g'].buffer(6, cap_style='round'))
    elif r['class'] == 'pier' and ZID in ('z1', 'z7'): PON.append(r['g'].buffer(0) if r['g'].area > 0 else r['g'].buffer(1.3, cap_style='flat'))
    elif r['class'] == 'pier' and r['g'].area > 0: PON.append(r['g'].buffer(0))
if ZID == 'z4': BW.append(LineString([(702, 168), (560, 292), (420, 425), (300, 545), (190, 655), (95, 775), (42, 862)]).buffer(10))      # the caisson breakwater north of the entrance, traced from the photo
if ZID == 'z6': BW += [LineString([(98, 1322), (358, 1290), (852, 1925)]).buffer(12, join_style='mitre', cap_style='flat'), LineString([(358, 1290), (390, 1211)]).buffer(11, cap_style='flat')]
BW = [b.intersection(WIN) for b in BW]; PON = [b.intersection(WIN) for b in PON]
W_ = [r['g'] for r in load('water') if r['g'].area > 0 and r['class'] not in ('swimming_pool', 'basin', 'pond', 'bay') and r['name'] != '戲水區']
raw = unary_union([g.intersection(WIN) for g in W_]); S_ = network()
if ZID == 'z8': import navy_plan as NP; raw = WIN.difference(NP.LAND_); BW = [NP.MOLE]; PON = []
# service roads on a dyke or causeway: solid ground, not a bridge
for s in S_:
    if not s['foot'] and not any(s['lv']):
        q = s['g'].intersection(raw.buffer(-2))
        if q.length > 6: BW.append(q.buffer(s['w'] / 2 + 3, cap_style='square'))
sea0 = raw.difference(unary_union([g for g in BW + PON if not g.is_empty]))
dl = nd.distance_transform_edt(ras(sea0)); PW, PD = 746, 138
from numpy.lib.stride_tricks import sliding_window_view as swv
q = nd.minimum_filter(dl[::4, ::4], size=(PD // 4 + 1, PW // 4 + 1), mode='nearest'); c = nd.uniform_filter(dl[::4, ::4], size=(PD // 4 + 1, PW // 4 + 1)); ocean = np.zeros(dl[::4, ::4].shape, bool); zx = dict(z1=(900, 2100), z2=(1200, 1200), z3=(1300, 1500), z4=(1300, 1700), z5=(1300, 1400), z6=(1300, 100), z7=(760, 60), z8=(900, 100)).get(ZID, (0, 0)); ocean[zx[1] // 4:, :zx[0] // 4] = 1
ok = (q >= 34) & ocean; ok[:(PD // 2 + 12) // 4 + 1] = 0; ok[-(PD // 2 + 12) // 4:] = 0; ok[:, :(PW // 2 + 12) // 4 + 1] = 0; ok[:, -(PW // 2 + 12) // 4:] = 0
c[~ok] = 1e9; i = np.unravel_index(c.argmin(), c.shape); PX, PZ = int(i[1] * 4 - PW // 2) - 560, int(i[0] * 4 - PD // 2) - 12; PX -= PX % 2
if ZID == 'z1': PX, PZ = -554, 2258      # just fits between the beach and the window's corner
elif ZID in ('z6', 'z7'): PX, PZ = (-546, 108) if ZID == 'z6' else (-546, 888)      # open water, clear of the fairway
elif ZID == 'z8': PX, PZ = NP.PLAT8
elif ZID in NOPLAT: PX = PZ = -20000        # a filled-in corner has no platform
elif not ok.any(): raise SystemExit('no room for the platform')
PLAT = box(560 + PX, 12 + PZ, 1306 + PX, 150 + PZ) if ZID not in NOPLAT else Polygon(); say('platform offset', PX, PZ, PLAT.bounds)
sea = sea0.difference(PLAT).buffer(-.6).buffer(.6); water = ras(sea); bw = ras(BW) & ~water; pon = ras(PON) & ~water; plat = ras(PLAT); dw = nd.distance_transform_edt(~water)
# ---------------------------------------------------------------- bare ground, metres above the quay
g = np.interp(e, [0, 7, 20, 45, 90, 172], [0, 0, 14, 41, 86, 168]) if e.max() > 0 else np.zeros((D, W)); g = nd.gaussian_filter(g, 5) * np.clip((dw - 3) / 26, 0, 1); g[plat | bw | pon | water] = 0; g = np.where(water, 0, nd.gaussian_filter(g, 2))
g[g < .25] = 0
# ---------------------------------------------------------------- roads cut into pieces
nodes, nid, pieces = [], {}, []
def node(key, p):
    if key not in nid: nid[key] = len(nodes); nodes.append([p[0], p[1]])
    return nid[key]
for s in S_:
    if s['s'] in ('sidewalk', 'crosswalk'): continue
    P = s['pts']
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; ln = LineString([a[2], b[2]])
        if ln.length < .05 or not ln.intersects(box(-60, -60, W + 60, D + 60)): continue
        pieces.append(dict(a=node(a[1] or (s['id'], i), a[2]), b=node(b[1] or (s['id'], i + 1), b[2]), l=ln.length, lv=s['lv'][i], s=s, ln=ln))
adj = collections.defaultdict(list)
for k, p in enumerate(pieces): adj[p['a']].append(k); adj[p['b']].append(k)
# connected runs above ground: long ones are viaducts, short ones over water are ordinary bridges, the rest lies on the ground
els = {k for k, p in enumerate(pieces) if p['lv'] > 0 and not p['s']['foot'] and ZID not in ('z1', 'z7')}; seen, elset, short = set(), set(), set()
for k0 in els:
    if k0 in seen: continue
    st, run = [k0], []; seen.add(k0)
    while st:
        k = st.pop(); run.append(k)
        for n in (pieces[k]['a'], pieces[k]['b']):
            for j in adj[n]:
                if j in els and j not in seen: seen.add(j); st.append(j)
    L_ = sum(pieces[k]['l'] for k in run); hop = L_ <= 230 and L_ > 120 and any(q['lv'] > 0 and not q['s']['foot'] and j not in run and not {q['a'], q['b']} & {n for k in run for n in (pieces[k]['a'], pieces[k]['b'])} and any(q['ln'].intersects(pieces[k]['ln']) for k in run) for j, q in enumerate(pieces))      # a short flyover over another ramp
    if hop:
        for k in run: pieces[k]['sl'] = .14
    (elset if L_ > 230 or hop else short).update(run)
# slip roads keep climbing on their own ground part, so the main line stays level
for _ in range(2):
    far_ = {}; hq = [(0., n) for k in elset if pieces[k]['s']['s'] == 'link' for n in (pieces[k]['a'], pieces[k]['b'])]; heapq.heapify(hq); add = set()
    while hq:
        v, n = heapq.heappop(hq)
        if v >= far_.get(n, 1e9) or v > 85: continue
        far_[n] = v
        for k in adj[n]:
            if k not in elset and pieces[k]['s']['s'] == 'link' and pieces[k]['lv'] == 0: add.add(k); heapq.heappush(hq, (v + pieces[k]['l'], pieces[k]['a'] + pieces[k]['b'] - n))
    elset |= add; break
TGT = {0: 7., 1: 7., 2: 13., 3: 19.}; SL = .075
hh = {}
for n in range(len(nodes)):
    ks = adj[n]; e_ = [k for k in ks if k in elset]
    if not e_: continue
    x, z = nodes[n]; edge_ = x < 1 or z < 1 or x > W - 1 or z > D - 1
    onground = any(k not in elset and not pieces[k]['s']['foot'] and pieces[k]['lv'] <= 0 for k in ks) or any(k in short for k in ks)
    hh[n] = 0. if onground else min(TGT[max(0, min(3, pieces[k]['lv']))] for k in e_)
hq = [(v, n) for n, v in hh.items()]; heapq.heapify(hq)
while hq:
    v, n = heapq.heappop(hq)
    if v > hh[n] + 1e-9: continue
    for k in adj[n]:
        if k not in elset: continue
        p = pieces[k]; m = p['b'] if p['a'] == n else p['a']; q = v + p['l'] * (p.get('sl') or (.1 if p['s']['s'] == 'link' else SL))
        if q < hh[m] - 1e-6: hh[m] = q; heapq.heappush(hq, (q, m))
# ---------------------------------------------------------------- tunnels: covered pieces and the open ramps that lead to them
TN = ('過港隧道', '過港隧道(機車專用道)', '中山四路', '中山四路機慢車道', '機車專用道', '新生路')
cov = {k for k, p in enumerate(pieces) if p['lv'] < 0 and p['s']['name'] in TN and ZID == 'z3'}
seaP = shapely.prepared.prep(sea)
# a street that crosses the open ramp of an underpass needs a lid there: the covered part is carried on to just past the crossing
from shapely.ops import substring as _sub
for k in [k for k, p in enumerate(pieces) if k not in cov and p['lv'] == 0 and not p['s']['foot'] and p['s']['name'] in TN and ZID == 'z3']:
    p = pieces[k]; ha_, hb_ = (any(j in cov for j in adj[p[e]]) for e in 'ab')
    if ha_ == hb_: continue
    x_ = [t for j, q in enumerate(pieces) if j != k and j not in elset and j not in cov and not q['s']['foot'] and q['lv'] >= 0 and not {q['a'], q['b']} & {p['a'], p['b']} and q['ln'].intersects(p['ln']) for t in [p['ln'].project(q['ln'].intersection(p['ln']).representative_point())]]
    x_ = [t if ha_ else p['l'] - t for t in x_]; x_ = [t for t in x_ if t < 75]
    if not x_ or max(x_) + 9 > p['l'] - 12: continue
    c_ = max(x_) + 9; c_ = c_ if ha_ else p['l'] - c_; pt = p['ln'].interpolate(c_); nodes.append((pt.x, pt.y)); m = len(nodes) - 1; q = dict(p); b0 = p['b']
    q.update(a=m, ln=_sub(p['ln'], c_, p['l']), l=p['l'] - c_); p.update(b=m, ln=_sub(p['ln'], 0, c_), l=c_); pieces.append(q); n_ = len(pieces) - 1; adj[b0] = [n_ if j == k else j for j in adj[b0]]
    if isinstance(adj, list): adj.append([k, n_])
    else: adj[m] = [k, n_]
    cov.add(k if ha_ else n_); say('covered on to', round(c_), 'of', round(q['l'] + p['l']), p['s']['name'])
def direction(k, n): p = pieces[k]; a, b = nodes[p['a']], nodes[p['b']]; d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.hypot(*d) or 1; return d if p['a'] == n else -d
PORTAL, RAMP = -5., .062; dep = {}; ts = []
for n in range(len(nodes)):
    if any(k in cov for k in adj[n]) and any(k not in cov for k in adj[n]): dep[n] = PORTAL
opened = set(); hq = []
for n in dep:
    ic = next(k for k in adj[n] if k in cov); d0 = -direction(ic, n)
    for k in adj[n]:
        if k not in cov and not pieces[k]['s']['foot'] and direction(k, n) @ d0 > .75: hq.append((0., n, k, -1))
odep = dict(dep)
while hq:
    s0, n, k, up_ = heapq.heappop(hq); p = pieces[k]
    if k in opened or k in elset: continue
    m = p['b'] if p['a'] == n else p['a']; opened.add(k); s1_ = s0 + p['l']; p['up'], p['run'], p['at'], kids = up_, (s0, s1_), n, 0
    if s1_ * RAMP < -PORTAL:
        d0 = -direction(k, m)
        for j in adj[m]:
            if j not in opened and j not in cov and not pieces[j]['s']['foot'] and direction(j, m) @ d0 > .75: heapq.heappush(hq, (s1_, m, j, k)); kids += 1
    p['leaf'] = not kids and s1_ * RAMP < -PORTAL
# a short ramp (the scooter underpasses) climbs as steeply as it must to reach the street it ends on
for k in opened:
    if pieces[k]['leaf']:
        r_, j = min(.4, -PORTAL / max(1., pieces[k]['run'][1])), k
        while j >= 0: pieces[j]['rs'] = max(pieces[j].get('rs', 0), r_); j = pieces[j]['up']
for k in opened: p = pieces[k]; r_ = max(RAMP, p.get('rs', 0)); d_ = [min(0., PORTAL + v * r_) for v in p['run']]; p['dep'] = tuple(d_ if p['a'] == p['at'] else d_[::-1])
# inside, depth goes on to the bottom under the harbour
idep = {n: 0. for n in dep}; hq = [(0., n) for n in dep]
while hq:
    v, n = heapq.heappop(hq)
    if v > idep[n] + 1e-9: continue
    for k in adj[n]:
        if k in cov:
            p = pieces[k]; m = p['b'] if p['a'] == n else p['a']; q = v + p['l']
            if q < idep.get(m, 1e9): idep[m] = q; heapq.heappush(hq, (q, m))
deepRun = set()
for k in cov:
    if '過港隧道' in pieces[k]['s']['name']: deepRun.add(k)
# ---------------------------------------------------------------- shapes
road_poly, foot_poly, RB, LAY, TU, OP = [], [], [], [], [], []
for k, p in enumerate(pieces):
    s, w_, ln = p['s'], p['s']['w'], p['ln']
    if k in elset:
        ha, hb = hh[p['a']], hh[p['b']]; n = max(1, int(math.ceil(p['l'] / 4))); tg = TGT[min(3, p['lv'])]
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; A_, B_ = ln.interpolate(t0, normalized=True), ln.interpolate(t1, normalized=True); sl = p.get('sl') or (.1 if s['s'] == 'link' else SL); f = lambda t: min(ha + t * p['l'] * sl, hb + (1 - t) * p['l'] * sl, tg)
            LAY.append((A_.x, A_.y, f(t0), B_.x, B_.y, f(t1), w_ + 1.2))
    elif k in cov:
        n = max(1, int(math.ceil(p['l'] / 6)))
        for i in range(n):
            q = LineString([ln.interpolate(i / n, normalized=True), ln.interpolate((i + 1) / n, normalized=True)]); t = (i + .5) / n; d_ = min(idep.get(p['a'], 1e9) + t * p['l'], idep.get(p['b'], 1e9) + (1 - t) * p['l']); TU.append((q.buffer(w_ / 2 + .7, cap_style='square' if i in (0, n - 1) else 'flat'), max(-7. if k in deepRun else PORTAL, PORTAL - max(0, d_ - 6) * RAMP), k in deepRun))
    elif k in opened:
        da, db = p['dep']; n = max(1, int(math.ceil(p['l'] / 3)))
        for i in range(n): q = LineString([ln.interpolate(i / n, normalized=True), ln.interpolate((i + 1) / n, normalized=True)]); t = (i + .5) / n; OP.append((q.buffer(w_ / 2 + .5, cap_style='square' if i in (0, n - 1) else 'flat'), min(0., da + (db - da) * t)))
        road_poly.append((ln.buffer(w_ / 2, quad_segs=3), s))
    elif seaP.intersects(ln) and (p['lv'] > 0 or k in short or seaP.context.intersection(ln).length > 3): RB.append((ln.buffer((w_ + (2 if not s['foot'] else 1.6)) / 2, cap_style='flat'), s))
    elif s['foot']: foot_poly.append((ln.buffer(w_ / 2, cap_style='round', quad_segs=2), s))
    else: road_poly.append((ln.buffer(w_ / 2, quad_segs=3), s))
roadU = unary_union([q for q, _ in road_poly]).buffer(1.2, quad_segs=2).buffer(-1.2, quad_segs=2).difference(sea.buffer(.3)); road = ras(roadU) & ~water; foot = ras([q for q, _ in foot_poly]) & ~water & ~road
rbM = ras([q for q, _ in RB])
def small(q, touched=False):
    x0, z0, x1, z1 = q.bounds; x0, z0, x1, z1 = max(0, int(x0) - 1), max(0, int(z0) - 1), min(W, int(x1) + 2), min(D, int(z1) + 2)
    if x1 <= x0 or z1 <= z0: return None
    return ras(q, w=x1 - x0, d=z1 - z0, x0=x0, z0=z0, touched=touched), np.s_[z0:z1, x0:x1]
# elevated surfaces: up to three layers per cell
L3 = np.full((3, D, W), np.nan, 'f4'); LD = np.full((3, D, W), 9., 'f4')      # LD: how far off its own centre line the strip in that layer is
for x0, z0, h0, x1, z1, h1, w_ in sorted(LAY, key=lambda t: t[2] + t[5]):
    l = math.hypot(x1 - x0, z1 - z0)
    if l < .01: continue
    u = ((x1 - x0) / l, (z1 - z0) / l); r_ = small(LineString([(x0 - u[0] * .7, z0 - u[1] * .7), (x1 + u[0] * .7, z1 + u[1] * .7)]).buffer(w_ / 2, cap_style='flat'))
    if not r_: continue
    m, sub = r_; zz, xx = np.nonzero(m); Z_, X_ = zz + sub[0].start, xx + sub[1].start; t = np.clip(((X_ + .5 - x0) * u[0] + (Z_ + .5 - z0) * u[1]) / l, 0, 1); h = h0 + (h1 - h0) * t; done = np.zeros(len(h), bool); ld = np.abs(-(X_ + .5 - x0) * u[1] + (Z_ + .5 - z0) * u[0]) / (w_ / 2)
    for i in range(3):
        c = L3[i, Z_, X_]; near = ~done & ~np.isnan(c) & (np.abs(c - h) < 2.6); done |= near; cl_ = near & (ld < LD[i, Z_, X_] - .05); L3[i, Z_[cl_], X_[cl_]] = h[cl_]; LD[i, Z_[cl_], X_[cl_]] = ld[cl_]
        new = ~done & np.isnan(c); L3[i, Z_[new], X_[new]] = h[new]; LD[i, Z_[new], X_[new]] = ld[new]; done |= new
# where a ramp starts beside a street at grade, each keeps the ground nearest to its own line
from scipy.spatial import cKDTree as _KD
def _pts(ks): q = [np.array([pieces[k]['ln'].interpolate(v).coords[0] for v in np.arange(0, pieces[k]['l'] + .5, 1.)]) for k in ks]; return _KD(np.concatenate(q)) if q else None
_drv = [k for k, p in enumerate(pieces) if not p['s']['foot']]; _sf = _pts([k for k in _drv if k not in elset and k not in cov and k not in opened and pieces[k]['lv'] == 0 and pieces[k]['s']['w'] > 3.5]); _el = _pts([k for k in _drv if k in elset]); _op = _pts([k for k in _drv if k in opened])
def _mine(m, own):
    zz, xx = np.nonzero(m)
    if own is None or _sf is None or not len(zz): return m
    c = np.c_[xx + .5, zz + .5]; o = m.copy(); o[zz, xx] = own.query(c)[0] <= _sf.query(c)[0] + .3; return o
low = np.nanmin(np.where(np.isnan(L3), 1e3, L3), 0); _m = low < 3.3; _off = _m & ~_mine(_m, _el)
for i in range(3): L3[i][_off & (L3[i] < 3.3)] = np.nan
low = np.nanmin(np.where(np.isnan(L3), 1e3, L3), 0); embank = (low < 3.3) & ~water; deck = (~np.isnan(L3)).any(0) & ~embank
# roads get a gentle profile, the hillside leans against them
if g.max() > 0:
    # every road on the hill follows its own line: node heights first, then a slope no vehicle would mind, never mixing the two arms of a hairpin
    from scipy.spatial import cKDTree
    gd = nd.gaussian_filter(g, 3); at_ = lambda x, z: nd.map_coordinates(gd, [np.clip(np.atleast_1d(z), 0, D - 1), np.clip(np.atleast_1d(x), 0, W - 1)], order=1); MAXS = .26
    use = [(k, p) for k, p in enumerate(pieces) if k not in elset and k not in cov and k not in opened and p['l'] > .3]; nh = at_(np.array([n_[0] for n_ in nodes]), np.array([n_[1] for n_ in nodes])).astype(float)
    a_ = np.array([p['a'] for _, p in use]); b_ = np.array([p['b'] for _, p in use]); l_ = np.array([p['l'] for _, p in use]); ft_ = np.array([.55 if p['s']['foot'] else MAXS for _, p in use])
    for _ in range(400):
        df = nh[a_] - nh[b_]; ex = np.sign(df) * np.maximum(0, np.abs(df) - ft_ * l_) * .5
        if np.abs(ex).max() < .02: break
        ad = np.zeros(len(nh)); ct = np.zeros(len(nh)); np.add.at(ad, a_, -ex); np.add.at(ad, b_, ex); np.add.at(ct, a_, ex != 0); np.add.at(ct, b_, ex != 0); nh += ad / np.maximum(1, ct)
    pxy, ph = [], []
    for k, p in use:
        n_ = max(2, int(p['l'] / 1.5) + 1); t = np.linspace(0, 1, n_); c = np.array([p['ln'].interpolate(v, normalized=True).coords[0] for v in t]); h = at_(c[:, 0], c[:, 1]).astype(float); h = nd.gaussian_filter1d(h, 6 / 1.5, mode='nearest') if n_ > 4 else h; h += (nh[p['a']] - h[0]) * (1 - t) + (nh[p['b']] - h[-1]) * t; st = p['l'] / (n_ - 1); mx = (.55 if p['s']['foot'] else MAXS) * 1.05 * st
        lo = np.maximum(nh[p['a']] - mx * np.arange(n_), nh[p['b']] - mx * np.arange(n_)[::-1]); hi = np.minimum(nh[p['a']] + mx * np.arange(n_), nh[p['b']] + mx * np.arange(n_)[::-1]); h = np.clip(h, np.minimum(lo, hi), np.maximum(lo, hi))
        for i in range(1, n_): h[i] = min(max(h[i], h[i - 1] - mx), h[i - 1] + mx)
        for i in range(n_ - 2, -1, -1): h[i] = min(max(h[i], h[i + 1] - mx), h[i + 1] + mx)
        h[0] = nh[p['a']]; h[-1] = nh[p['b']]; pxy.append(c); ph.append(h)
    tr_ = cKDTree(np.concatenate(pxy)); ph = np.concatenate(ph); rm = (road | foot) & ~water; zz, xx = np.nonzero(rm); dd, ii = tr_.query(np.c_[xx + .5, zz + .5], k=3); wt = 1 / (dd + .3) ** 2; wt[dd > dd[:, :1] + 1.6] = 0; prof = np.zeros((D, W), 'f4'); prof[zz, xx] = np.maximum(0, (ph[ii] * wt).sum(1) / wt.sum(1))
    dr, idx = nd.distance_transform_edt(~rm, return_indices=True); near = prof[idx[0], idx[1]]; k = np.clip((dr - .7) / 9, 0, 1); k = k * k * (3 - 2 * k); g = np.where(water, 0, near * (1 - k) + g * k)
    say('hill roads', len(use), 'node heights moved up to', round(float(np.abs(nh - at_(np.array([n_[0] for n_ in nodes]), np.array([n_[1] for n_ in nodes]))).max()), 1))
g = np.where(embank, np.maximum(low, 0), g); road |= embank
# the cut: open ramps and the covered tube
tun = np.zeros((D, W), bool); cut = np.zeros((D, W), bool); fl = np.zeros((D, W), 'f4'); deepM = np.zeros((D, W), bool)
if ZID == 'z8':       # dry dock, missile silos and the way down to the launch control bunker
    OP.append((NP.DOCK, -5.)); OP += [(Point(x, z).buffer(4.2), -7.) for x, z in NP.SILOS]; a_, b_ = NP.RAMP; l_ = b_[0] - a_[0]
    for i in range(0, l_, 2): OP.append((box(a_[0] + i, a_[1] - 3, a_[0] + i + 2, a_[1] + 3), -6. * (1 - i / l_)))
    TU.append((NP.BUNKER, -6., False)); TU.append((box(a_[0] - 6, a_[1] - 3, a_[0] + 8, a_[1] + 3), -6., False))
for q, h in OP:
    r_ = small(q)
    if r_: m, sub = r_; m &= ~water[sub]; fl[sub][m] = np.minimum(fl[sub][m], h); cut[sub] |= m
for q, h, dp in TU:
    r_ = small(q)
    if r_: m, sub = r_; fl[sub][m] = np.minimum(fl[sub][m], h); tun[sub] |= m; deepM[sub] |= m & dp
over = tun & water; cut &= ~tun; cut = _mine(cut, _op); g[cut | tun] = fl[cut | tun]; water = water & ~tun; troad = tun | cut; hiroad = road & tun; road = road | troad
say('road', int(road.sum()), 'deck', int(deck.sum()), 'bank', int(embank.sum()), 'tube', int(tun.sum()), 'under water', int(over.sum()), 'open cut', int(cut.sum()), 'bridges', int(rbM.sum()), 'layers', [int((~np.isnan(l)).sum()) for l in L3])
np.savez(f'{GEO}/s4a.npz', g=g.astype('f4'), road=road, foot=foot, deck=deck, tun=tun, over=over, cut=cut, rb=rbM, water=water, embank=embank, bw=bw, pon=pon, plat=plat, dw=dw.astype('f4'), L3=L3, hiroad=hiroad)
pickle.dump(dict(pieces=pieces, nodes=nodes, elset=elset, cov=cov, opened=opened, hh=hh, idep=idep, LAY=LAY, roadU=roadU, sea=sea, RB=RB, foot=foot_poly, S=S_, PLAT=PLAT, OFF=(PX, PZ), BW=BW, PON=PON), open(f'{GEO}/s4a.pkl', 'wb'))
hs = np.clip(140 + (np.gradient(g)[1] + np.gradient(g)[0]) * 60, 0, 255); v = np.stack([hs] * 3, -1); v[water] = (60, 90, 120); v[road] = v[road] * .3 + 20; v[~np.isnan(L3[0])] = (240, 180, 40); v[~np.isnan(L3[1])] = (250, 90, 40); v[embank] = (250, 130, 200); v[cut] = (0, 220, 60); v[tun] = (200, 0, 200); v[rbM] = (0, 255, 200); v[foot] = (90, 160, 90); v[plat | bw | pon] = (200, 200, 220)
Image.fromarray(v.astype('uint8')).resize((W // 2, D // 2), 1).save(f'{GEO}/s4as.png')
