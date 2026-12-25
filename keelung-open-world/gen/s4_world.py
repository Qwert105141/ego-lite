"""Builds the voxel world of Keelung Harbour (1 cell = 1 m) and the exact outlines used by the realistic view."""
from common import *
from s3_roads import *
import json, math, pickle, sys, collections, heapq
from PIL import Image
from scipy import ndimage as nd
from shapely.affinity import rotate
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(20261225)
NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}
P1 = np.asarray(Image.open(f'{GEO}/PHOTO2025_1.png').convert('RGB'))
s1 = np.load(f'{GEO}/s1.npz'); water = s1['water'].copy(); veg = s1['veg']; e = s1['e']; lum = s1['lum']
say = lambda *a: print(*a, flush=True)

# ---------------------------------------------------------------- the fictional flight platform (open sea north of the coast)
PLAT = box(560, 12, 1306, 150); PLINK = Polygon([(884, 150), (916, 150), (916, 236), (884, 236)])
# land for the invented naval base beside it: an eastern yard behind the breakwater, a southern spit with two covered boat pens, and the launch area
NEAST = Polygon([(1306, 12), (1540, 12), (1540, 44), (1500, 66), (1450, 95), (1400, 123), (1352, 150), (1306, 150)]); NPEN = box(916, 150, 1000, 212).difference(unary_union([box(928, 160, 1001, 174), box(928, 184, 1001, 198)])); NWEST = box(780, 150, 884, 212)
land_extra = [PLAT, PLINK, NEAST, NPEN, NWEST]
BW = [LineString([(1306, 228), (1423, 168), (1613, 59)]).buffer(9, cap_style='flat'), LineString([(1561, 409), (1638, 420)]).buffer(5), LineString([(2167, 133), (2047, 313)]).buffer(6), LineString([(680, 242), (669, 235), (661, 232), (652, 230), (644, 230), (634, 232)]).buffer(4), LineString([(758, 238), (748, 220), (734, 204), (716, 191), (703, 183)]).buffer(4)]
sea = unary_union([r['g'].intersection(WIN) for r in load('water') if r['g'].area > 0 and r['class'] not in ('swimming_pool', 'basin') and '加蓋' not in (r['name'] or '')]).difference(unary_union(land_extra + BW))
E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); WHARF = [p for p in polys(sea.difference(E0['water'].buffer(1)).buffer(-4).buffer(4.3)) if 150 < p.area < 2e4 and p.intersection(E0['road']).area < .3 * p.area]      # decks over the water that the survey sheet shows as land
say('waterfront added', [(round(p.area), int(p.centroid.x), int(p.centroid.y)) for p in WHARF]); WHARF = unary_union(WHARF).buffer(.5); BOARD = WHARF.intersection(E0['green']).buffer(-1).buffer(1.3); sea = sea.difference(WHARF).difference(COVER)
sea = sea.buffer(-.6).buffer(.6); water = ras(sea); bw = ras(BW); plat = ras(land_extra)
dw = nd.distance_transform_edt(~water)

# ---------------------------------------------------------------- bare ground, metres above the quay
g = np.interp(e, [0, 12.5, 30, 60, 140], [0, 0, 23, 54.5, 134]); g = nd.gaussian_filter(g, 9)
coast = np.zeros((D, W), bool); coast[:470, 560:1200] = 1  # rocky north shore rises straight from the sea
g *= np.where(coast, np.clip((dw - 3) / 16, 0, 1), np.clip((dw - 14) / 45, 0, 1)); g[plat | bw | water] = 0
g = nd.gaussian_filter(g, 2.5)

# ---------------------------------------------------------------- roads
OFF = E0['road'].difference(sea); BLD = unary_union([p for p in E0['build'] if p.area > 14]); BRG = E0['bridge']; oprep = shapely.prepared.prep(OFF)
offM = ras(OFF); offW = nd.distance_transform_edt(ras([OFF, BRG], w=W * 2, d=D * 2) if 0 else (offM | ras(BRG)))   # half the free width, metres
S_ = network(); say('segments', len(S_))
for s in S_:   # width of each road as surveyed, measured at its centre line
    s['w0'] = s['w']; s['off'] = False
    if s['foot'] or s['s'] in ('sidewalk', 'crosswalk') or s['g'].length < 2: continue
    q = [s['g'].interpolate(v) for v in np.arange(1, s['g'].length, 2.)]; v = np.array([offW[int(p.y), int(p.x)] for p in q if 1 < p.x < W - 1 and 1 < p.y < D - 1])
    if len(v) and (v > .5).mean() > .6: s['off'] = True; s['w'] = float(np.clip(2 * np.percentile(v[v > .5], 45) - .4, .65 * s['w0'], 1.9 * s['w0']))
say('roads on the surveyed surface', sum(s['off'] for s in S_), 'of', sum(not s['foot'] for s in S_))
GR, EL, TU, RB = [], [], [], []   # ground, elevated, tunnel, river-bridge pieces
nodes, nid = [], {}
def node(key, p):
    if key not in nid: nid[key] = len(nodes); nodes.append([p[0], p[1]])
    return nid[key]
pieces = []
for s in S_:
    if s['s'] in ('sidewalk', 'crosswalk'): continue
    P = s['pts']
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; ln = LineString([a[2], b[2]])
        if ln.length < .05 or not ln.intersects(box(-60, -60, W + 60, D + 60)): continue
        ka = a[1] or (s['id'], i); kb = b[1] or (s['id'], i + 1)
        pieces.append(dict(a=node(ka, a[2]), b=node(kb, b[2]), l=ln.length, lv=s['lv'][i], s=s, ln=ln))
# deck height along elevated roads: 0 where they meet the ground, never steeper than 9 %
adj = collections.defaultdict(list)
for k, p in enumerate(pieces): adj[p['a']].append(k); adj[p['b']].append(k)
big = [p for p in pieces if p['lv'] > 0 and not p['s']['foot'] and p['l'] > 0]
cvr = collections.defaultdict(lambda: [1e-6, 0.]); BRb = BRG.buffer(1)
for p in big:
    if p['ln'].intersects(WIN): cvr[p['s']['name']][0] += p['l']; cvr[p['s']['name']][1] += p['ln'].intersection(BRb).length
FLAT = {n for n, (l_, u_) in cvr.items() if u_ < .1 * l_}; say('bridges the sheet draws at street level', FLAT)
els = [k for k, p in enumerate(pieces) if p['lv'] > 0 and not p['s']['foot'] and p['s']['c'] in ('motorway', 'primary', 'trunk', 'tertiary') and p['s']['name'] not in ('中山三路',) and p['s']['name'] not in FLAT]
elset = set(els)
touch = {n for n in range(len(nodes)) if any(k in elset for k in adj[n]) and any(k not in elset and not pieces[k]['s']['foot'] and pieces[k]['lv'] >= 0 for k in adj[n])}
dist = {n: 0. for n in touch}; hq = [(0., n) for n in touch]
while hq:
    d0, n = heapq.heappop(hq)
    if d0 > dist.get(n, 1e9): continue
    for k in adj[n]:
        if k not in elset: continue
        p = pieces[k]; m = p['b'] if p['a'] == n else p['a']; q = d0 + p['l']
        if q < dist.get(m, 1e9): dist[m] = q; heapq.heappush(hq, (q, m))
SL = .085; OFFb = OFF.buffer(.6)
seaP = shapely.prepared.prep(sea)
road_poly, foot_poly, tun, ramps, decks, dln = [], [], [], [], [], []
for k, p in enumerate(pieces):
    s, w_, ln = p['s'], p['s']['w'], p['ln']
    if k in elset:
        da, db = dist.get(p['a'], 1e9), dist.get(p['b'], 1e9); n = max(1, int(p['l'] / 3))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; q = LineString([ln.interpolate(t0, normalized=True), ln.interpolate(t1, normalized=True)]); t = (t0 + t1) / 2; d_ = min(da + t * p['l'], db + (1 - t) * p['l']); h = min(DECKH, d_ * SL)
            if h >= DECKH - .01: dln.append(q)
            (decks if h >= DECKH - .01 else ramps).append((q.buffer((s['w'] + 1) / 2, cap_style='square' if i in (0, n - 1) else 'flat'), h))
    elif p['lv'] < 0 and s['name'] and ('隧道' in s['name'] or s['name'] in ('文化橋', '基隆港東岸聯外道路')): tun.append((p, ln.buffer(3.5 if s['w'] < 5 else 4.6 if s['w'] < 8 else 5, cap_style='flat')))
    elif s['rb'] or (seaP.intersects(ln) and not s['foot']): RB.append((ln.buffer((s['w'] + (2 if not s['foot'] else .6)) / 2, cap_style='flat'), s))
    elif s['foot']: foot_poly.append((ln.buffer(s['w'] / 2, cap_style='round', quad_segs=2), s))
    elif s['off'] and p['lv'] == 0 and ln.difference(OFFb).length > 1: road_poly.append((unary_union([ln.buffer(s['w'] / 2, quad_segs=3), ln.difference(OFFb).buffer(s['w'] / 2 + 1.4, quad_segs=3)]), s))   # map lettering hides the lane here
    elif not oprep.covers(ln): road_poly.append((ln.buffer(min(s['w'], 5.6 if s['s'] == 'parking_aisle' else s['w']) / 2, quad_segs=3), s))
te = collections.Counter(q for p, _ in tun for q in (p['a'], p['b'])); ap, st_ = [], [(n, 0.) for n, c_ in te.items() if c_ == 1]; sn_ = set()      # lanes that lead to a tunnel stay open
while st_:
    n, d_ = st_.pop()
    for k in adj[n]:
        p = pieces[k]
        if k in sn_ or d_ > 45 or p['lv'] != 0 or p['s']['foot'] or not any(p['s']['name'] == pieces[j]['s']['name'] or d_ == 0 for j in adj[n] if j != k): continue
        sn_.add(k); ap.append(p['ln'].buffer(2.3)); st_.append((p['b'] if p['a'] == n else p['a'], d_ + p['l']))
APR = unary_union(ap); BLD = BLD.difference(APR); road_poly.append((APR, None)); BP = shapely.prepared.prep(BLD)
extra = unary_union([q for q, _ in road_poly]).difference(OFF).difference(BLD.buffer(.35, join_style='mitre'))   # lanes the survey sheet leaves out: ports, yards, drives
car_ = [p for p in pieces if not p['s']['foot'] and p['lv'] == 0]; TC = shapely.STRtree([p['ln'] for p in car_]); dg_ = collections.Counter(q for p in pieces for q in (p['a'], p['b'])); joins = []
for p in car_:      # a lane that stops a few metres short of the next street is led into it
    for e in (p['a'], p['b']):
        if dg_[e] != 1: continue
        q = Point(nodes[e]); c_ = [(car_[k]['ln'].distance(q), k) for k in TC.query(q.buffer(14)) if car_[k]['s'] is not p['s'] and e not in (car_[k]['a'], car_[k]['b'])]
        if c_ and min(c_)[0] - car_[min(c_)[1]]['s']['w'] / 2 < 5: l_ = car_[min(c_)[1]]['ln']; joins.append(LineString([q, l_.interpolate(l_.project(q))]).buffer(min(p['s']['w'], 4.4) / 2))
say('short gaps closed', len(joins)); extra = unary_union([extra, unary_union(joins).difference(BLD.buffer(.35, join_style='mitre'))])
roadU = unary_union([OFF, extra]); roadU = unary_union([roadU, roadU.buffer(9).buffer(-9).intersection(BRG.buffer(.6))]).buffer(.5, quad_segs=2).buffer(-.5, quad_segs=2)   # carriageway goes on under the viaducts
roadU = roadU.difference(sea.buffer(.3)).difference(BLD); roadU = unary_union([p for p in polys(roadU.buffer(-.7).buffer(.7, quad_segs=2)) if p.area > 25])
axis = shapely.STRtree([s['g'] for s in S_ if not s['foot'] and s['s'] not in ('sidewalk', 'crosswalk')])   # paving no mapped lane runs through is a yard, not a road
roadU = unary_union([p for p in polys(roadU) if p.area > 900 or (len(axis.query(p, predicate='intersects')) and p.area > (60 if p.intersects(OFF) else 260))])
roadU = unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 45 or Polygon(h).intersects(BLD)]) for p in polys(roadU)])   # pinholes left by map lettering
road = ras(roadU) & ~water; foot = ras([q for q, _ in foot_poly]) & ~water & ~road
pts = [(q.centroid.x, q.centroid.y, h) for q, h in decks + ramps]; from scipy.spatial import cKDTree
kd = cKDTree(np.array(pts)[:, :2]); pinkM = ras(BRG); zz, xx = np.nonzero(pinkM); dd, ii = kd.query(np.c_[xx + .5, zz + .5]); ph = np.array(pts)[:, 2]
hm = np.full((D, W), -1., 'f4'); k_ = dd < 11; hm[zz[k_], xx[k_]] = ph[ii[k_]]
lost = [(q, h) for q, h in decks + ramps if q.intersection(BRG).area < .3 * q.area]   # elevated pieces the sheet does not colour keep their own outline
for q, h in lost:
    m = ras(q) if 0 else None
    x0, z0, x1, z1 = [int(v) for v in q.bounds]; x0, z0 = max(0, x0 - 1), max(0, z0 - 1); w_, d_ = min(W, x1 + 2) - x0, min(D, z1 + 2) - z0
    if w_ < 2 or d_ < 2: continue
    m = ras(q, w=w_, d=d_, x0=x0, z0=z0); a_ = hm[z0:z0 + d_, x0:x0 + w_]; a_[m] = np.maximum(a_[m], h)
say('elevated pieces', len(pts), 'without surveyed outline', len(lost))
from rasterio.features import shapes as _sh
vec_ = lambda m: [shapely.geometry.shape(q) for q, v in _sh(m.astype('u1'), mask=m)]
# slits between lanes of one structure belong to it
cl_ = nd.binary_closing(np.pad(hm >= 0, 6), np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.2)[6:-6, 6:-6] & (hm < 0) & ~ras(BLD); iz = nd.distance_transform_edt(hm < 0, return_distances=False, return_indices=True); hm[cl_] = hm[iz[0][cl_], iz[1][cl_]]
lostU = unary_union([q for q, h in lost if h >= DECKH - .01]); hiM = hm >= DECKH - .01
deckP = unary_union([q.buffer(6) for q, _ in decks]); deckU = unary_union([BRG.intersection(deckP), lostU, unary_union(dln).buffer(1.9)]).buffer(2.4).buffer(-2.4).difference(BLD); deckU = unary_union([p for p in polys(deckU) if p.area > 20]); deck = ras(deckU); lb_, n_l = nd.label((hm > 0) & ~deck); sz_l = np.bincount(lb_.ravel()); spk = ((sz_l < 90)[lb_] & (lb_ > 0) & nd.binary_dilation(deck, iterations=8) | (hm >= DECKH - .01) & ~deck & pinkM) & ~cl_   # crumbs left between deck pieces
deckU = unary_union([deckU] + [q.buffer(.1) for q in vec_(spk)]).buffer(.4).buffer(-.4); deck = ras(deckU); rampH = np.where((hm > 0) & ~deck & ~(hm >= DECKH - .01), hm, 0).astype('f4')
tunM = nd.binary_closing(ras([q for _, q in tun]), np.ones((7, 7))); rbM = ras([q for q, _ in RB])
say('road m2', road.sum(), 'deck', deck.sum(), 'ramp', (rampH > 0).sum(), 'tunnel', tunM.sum(), 'river bridge', rbM.sum())
# roads get a gentle profile, the hillside leans against them
def smooth_in(a, m, s): w_ = nd.gaussian_filter(m.astype('f4'), s); return nd.gaussian_filter(np.where(m, a, 0).astype('f4'), s) / np.maximum(w_, 1e-4)
road |= ras([q for q, r in RB if not r['foot']]) & ~water & ~ras(BLD)
# heights along the network: samples every 5 m, no steeper than 16 % for cars and 45 % for steps, joined at every crossing
gs = nd.gaussian_filter(g, 4); PX, PI = [], {}; EA, EB, EL_, EM = [], [], [], []
def pn(k, x, z):
    if k not in PI: PI[k] = len(PX); PX.append((x, z))
    return PI[k]
for k, p in enumerate(pieces):
    if k in elset or p['lv'] < 0 or p['lv'] > 0 and p['s']['foot']: continue
    n = max(1, int(round(p['l'] / 5))); prev = pn(('n', p['a']), *nodes[p['a']])
    for i in range(1, n + 1):
        q = p['ln'].interpolate(i / n, normalized=True); cur = pn(('n', p['b']), *nodes[p['b']]) if i == n else pn((k, i), q.x, q.y); EA.append(prev); EB.append(cur); EL_.append(p['l'] / n); EM.append(.45 if p['s']['foot'] else .14 if p['s']['c'] in ('trunk', 'primary', 'secondary', 'tertiary') else .22); prev = cur
PX = np.array(PX); EA, EB, EL_, EM = map(np.array, (EA, EB, EL_, EM)); xi, zi = np.clip(PX[:, 0], 0, W - 1).astype(int), np.clip(PX[:, 1], 0, D - 1).astype(int); h0 = gs[zi, xi].astype(float); hs_ = h0.copy(); dgr = np.maximum(1, np.bincount(EA, minlength=len(PX)) + np.bincount(EB, minlength=len(PX)))
insd = (PX[:, 0] > 0) & (PX[:, 1] > 0) & (PX[:, 0] < W) & (PX[:, 1] < D); carn = np.zeros(len(PX), bool); carn[EA[EM < .3]] = True; carn[EB[EM < .3]] = True
# lanes that lie side by side on one surface are tied together, else the paving would break along the seam
ci = np.nonzero(carn & insd)[0]; pr = cKDTree(PX[ci]).query_pairs(13, output_type='ndarray'); pr = ci[pr]; mid = [(PX[pr[:, 0]] * (1 - t) + PX[pr[:, 1]] * t) for t in (.15, .3, .5, .7, .85)]; rd0 = road | ras(OFF); okl = np.all([rd0[np.clip(m[:, 1].astype(int), 0, D - 1), np.clip(m[:, 0].astype(int), 0, W - 1)] for m in mid], 0); pr = pr[okl]; pl = np.hypot(*(PX[pr[:, 0]] - PX[pr[:, 1]]).T); say('side ties', len(pr))
EA0, EB0, EL0, EM0 = EA, EB, EL_, EM; EA, EB, EL_, EM = np.r_[EA, pr[:, 0]], np.r_[EB, pr[:, 1]], np.r_[EL_, np.maximum(pl, 1)], np.r_[EM, np.full(len(pr), .13)]; dgr = np.maximum(1, np.bincount(EA, minlength=len(PX)) + np.bincount(EB, minlength=len(PX)))
fixed = insd & ((deck[zi, xi] & (h0 < 26)) | ((hm[zi, xi] >= 0) & (h0 < 7)) | ((dw[zi, xi] < 5) & (h0 < 7))); hs_[fixed] = np.minimum(hs_[fixed], .6)
for it in range(2500):
    d = hs_[EB] - hs_[EA]; ex = np.sign(d) * np.maximum(0, np.abs(d) - EM * EL_) * .5; mv = np.bincount(EA, ex, len(PX)) - np.bincount(EB, ex, len(PX)); mv = mv / np.sqrt(dgr) * 1.1; mv[fixed] = 0
    if it % 10 == 0 and it < 1500:   # keep it smooth and near the hillside
        av = (np.bincount(EA, hs_[EB], len(PX)) + np.bincount(EB, hs_[EA], len(PX))) / dgr; mv = mv + np.where(fixed, 0, (av - hs_) * .35 + (h0 - hs_) * .06)
    hs_ += mv
EA, EB, EL_, EM = EA0, EB0, EL0, EM0; d = np.abs(hs_[EB] - hs_[EA]) / np.maximum(EL_, .5); say('grade percentiles', np.percentile(d, [50, 90, 99, 100]).round(3), 'moved', np.percentile(np.abs(hs_ - h0), [50, 95, 100]).round(1))
isf = np.ones(len(PX), bool); isf[EA[EM < .3]] = False; isf[EB[EM < .3]] = False
tt = np.linspace(0, 1, 6)[None]; sx_ = (PX[EA, 0][:, None] * (1 - tt) + PX[EB, 0][:, None] * tt).ravel(); sz_ = (PX[EA, 1][:, None] * (1 - tt) + PX[EB, 1][:, None] * tt).ravel(); sh_ = (hs_[EA][:, None] * (1 - tt) + hs_[EB][:, None] * tt).ravel(); sf_ = np.repeat(EM > .3, 6)
def near_h(m, sel):
    zz, xx = np.nonzero(m); d_, i_ = cKDTree(np.c_[sx_[sel], sz_[sel]]).query(np.c_[xx + .5, zz + .5], k=6); w_ = 1 / (d_ - d_[:, :1] + .8) ** 2 * (d_ < d_[:, :1] + 4); o = np.zeros((D, W), 'f4'); o[zz, xx] = (sh_[sel][i_] * w_).sum(1) / w_.sum(1); return o
rm = (road | foot) & ~water; prof = np.where(road, near_h(road, ~sf_), near_h(foot & ~road, np.ones(len(sf_), bool))); prof = np.where(road, smooth_in(prof, road, 1.6), smooth_in(prof, rm, 1.2))
dr, idx = nd.distance_transform_edt(~rm, return_indices=True); near = prof[idx[0], idx[1]]
k = np.clip((dr - .7) / nd.gaussian_filter(np.where(g < 9, 30., 9.), 6), 0, 1); k = k * k * (3 - 2 * k); g = np.where(water, 0, near * (1 - k) + g * k)
# viaducts leave from hills too: ground under a deck may not reach it
cut = nd.distance_transform_edt(~deck); g = np.where((cut < 14) & ~(road & (cut > 1.5)), np.minimum(g, 1.0 + np.maximum(0, cut - 1.5) * 1.6), g)
lo_ = 1 + .16 * np.maximum(0, cut - 1.5); g = np.where(road & (cut < 40), g - np.clip((9 - g) / 3, 0, 1) * np.maximum(0, g - lo_), g)      # streets beside a viaduct come down to the ground below it
hill = g.copy()      # surface that stays above the tunnels
# tunnel floors run evenly from the road at one portal to the road at the other
tp = [p for p, _ in tun]; ta = collections.defaultdict(list); th = {}
for i, p in enumerate(tp): ta[p['a']].append(i); ta[p['b']].append(i)
def portal(n):
    if any(k in elset for k in adj[n]): return float(DECKH)
    x, z = nodes[n]
    if not (4 < x < W - 4 and 4 < z < D - 4): return None
    s_ = np.s_[int(z) - 4:int(z) + 5, int(x) - 4:int(x) + 5]; m_ = road[s_] & ~deck[s_]; return float(np.median(g[s_][m_])) if m_.any() else float(g[int(z), int(x)])
for a_ in [n for n in ta if len(ta[n]) == 1]:
    if a_ in th: continue
    ds = {a_: 0.}; st_ = [a_]
    while st_:
        n = st_.pop()
        for i in ta[n]:
            q = tp[i]['b'] if tp[i]['a'] == n else tp[i]['a']
            if q not in ds: ds[q] = ds[n] + tp[i]['l']; st_.append(q)
    b_ = max((n for n in ds if len(ta[n]) == 1), key=ds.get); ha, hb = portal(a_), portal(b_); ha = hb if ha is None else ha; hb = ha if hb is None else hb
    for n in ds: th[n] = ha + (hb - ha) * ds[n] / max(ds[b_], 1)
    say('tunnel', tp[ta[a_][0]]['s']['name'], round(ds[b_]), 'm', round(ha, 1), '->', round(hb, 1))
ts = np.array([(*np.array(p['ln'].interpolate(t, normalized=True).coords[0]), th[p['a']] * (1 - t) + th[p['b']] * t) for p in tp for t in np.linspace(0, 1, max(2, int(p['l'])))]); zz, xx = np.nonzero(tunM); tf = np.zeros((D, W), 'f4'); tf[zz, xx] = ts[cKDTree(ts[:, :2]).query(np.c_[xx + .5, zz + .5])[1], 2]
tunM &= ~water & ~deck & ~(road & (hill < tf + 6.6) & (cut > 9)); over = tunM & road; g = np.where(tunM, tf, g); troof = tunM & (hill >= tf + 6.6); road |= tunM
rampH = np.where(rampH > 0, nd.gaussian_filter(rampH, 1) / np.maximum(nd.gaussian_filter((rampH > 0).astype('f4'), 1), 1e-3), 0)
rampH = rampH + np.clip((rampH - 2) / 3, 0, 1) * np.maximum(0, DECKH - .09 * cut - rampH)   # ramps meet the deck without a kerb
embank = (rampH > 0) & ~water
g = np.where(embank, np.maximum(rampH, np.minimum(g, rampH + .5)), g); road |= embank
np.savez(f'{GEO}/s4a.npz', g=g.astype('f4'), road=road, foot=foot, deck=deck, tun=tunM, rb=rbM, water=water, embank=embank, hill=hill.astype('f4'), troof=troof, tover=over, bw=bw, plat=plat, dw=dw.astype('f4'), off=offM)
embU = unary_union([BRG] + [q for q, _ in lost]).buffer(2.4).buffer(-2.4).difference(deckU).difference(BLD).intersection(unary_union(vec_(embank)).buffer(1.1)).buffer(-.6).buffer(.6); pickle.dump(dict(BOARD=BOARD, CUT=unary_union([APR, unary_union(vec_(tunM & ~troof)).buffer(.3)]), embU=embU, OFF=OFF, BLD=BLD, pieces=pieces, nodes=nodes, elset=elset, roadU=roadU, deckU=deckU, sea=sea, RB=RB, tun=tun, foot=foot_poly, S=S_, PLAT=PLAT, PLINK=PLINK, BW=BW), open(f'{GEO}/s4a.pkl', 'wb'))
say('max ground', g.max(), 'slope road', np.percentile(np.hypot(*np.gradient(g))[road], [50, 95, 99.5]).round(2))
from PIL import Image as I
hs = np.clip(140 + (np.gradient(g)[1] + np.gradient(g)[0]) * 70, 0, 255); v = np.stack([hs] * 3, -1); v[water] = (60, 90, 120); v[road] = v[road] * .3 + 20; v[deck] = (240, 180, 40); v[embank] = (240, 90, 40); v[tunM] = (200, 0, 200); v[rbM] = (0, 255, 200); v[foot] = (90, 160, 90); v[plat] = (200, 200, 220)
I.fromarray(v.astype('uint8')).save(f'{GEO}/s4a.png'); I.fromarray(v.astype('uint8')).resize((W // 2, D // 2), 1).save(f'{GEO}/s4as.png')
k = np.argsort(-np.abs(hs_ - h0))[:400]; seen_ = []
for i in k:
    if all(np.hypot(*(PX[i] - PX[j])) > 60 for j in seen_): seen_.append(i)
say('largest moves', [(int(PX[i][0]), int(PX[i][1]), round(h0[i], 1), round(hs_[i], 1)) for i in seen_[:14]])
