"""Checks every road and building outline against the others and against the ground; prints counts and writes audit.json."""
from common import *
import pickle, json, collections, sys
from scipy import ndimage as nd
from shapely import STRtree
A = np.load(f'{GEO}/s4a.npz'); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); R6 = pickle.load(open(f'{GEO}/s6.pkl', 'rb')); Z = np.load(f'{GEO}/s6v.npz'); V = np.load(f'{GEO}/s6V.npy', mmap_mode='r')
g, BID = Z['g'], Z['BID']; road, water, deck, tun, emb = A['road'], A['water'], A['deck'], A['tun'], A['embank']; o = {}
P = [p for p, n in R6['out'] if n > 0]; N = [n for p, n in R6['out'] if n > 0]; T = STRtree(P); at = lambda p: [int(p.centroid.x), int(p.centroid.y)]
RU = K['roadU']; shapely.prepare(RU)
# 1 building on carriageway
a = np.array([p.buffer(0).intersection(RU).area for p in P]); k = np.nonzero(a > .5)[0]; o['building_on_road'] = [len(k), round(float(a[k].sum())), sorted([[round(float(a[i])), *at(P[i])] for i in k], reverse=True)[:12]]
# 2 building on building
i, j = T.query(P, predicate='intersects'); m = i < j; i, j = i[m], j[m]; ov = np.array([P[x].buffer(0).intersection(P[y].buffer(0)).area for x, y in zip(i, j)]); k = np.nonzero(ov > .5)[0]; o['building_overlap'] = [len(k), round(float(ov[k].sum())), sorted([[round(float(ov[q])), *at(P[i[q]])] for q in k], reverse=True)[:12]]
# 3 building in water, on rail
SEA = K['sea']; a = np.array([p.buffer(0).intersection(SEA).area if p.intersects(SEA) else 0 for p in P]); o['building_on_water'] = [int((a > 1).sum()), [[round(float(a[q])), *at(P[q])] for q in np.argsort(-a)[:6] if a[q] > 1]]
rail = unary_union([r['g'].buffer(1.7) for r in load('segment') if r['subtype'] == 'rail' and '臨港' not in (r['name'] or '')]); a = np.array([p.buffer(0).intersection(rail).area if p.intersects(rail) else 0 for p in P]); o['building_on_rail'] = [int((a > 1).sum()), [[round(float(a[q])), *at(P[q])] for q in np.argsort(-a)[:6] if a[q] > 1]]
# 4 slivers and bad shapes
ar = np.array([p.area for p in P]); thin = np.array([p.buffer(-1.2).is_empty for p in P]); sharp = 0
for p in P:
    c = np.array(p.exterior.coords)[:-1]; u = np.roll(c, -1, 0) - c; w = c - np.roll(c, 1, 0); L = np.hypot(*u.T); cs = (u * w).sum(1) / np.maximum(1e-6, L * np.roll(L, 1)); sharp += bool((cs < -.7).any())
o['shape'] = dict(n=len(P), under14=int((ar < 14).sum()), thinner_2_4m=int(thin.sum()), spike=int(sharp), short_edges=int(sum(LineString([a_, b_]).length < 1 for p in P for a_, b_ in zip(p.exterior.coords[:-1], p.exterior.coords[1:]))))
gap = 0
i, j = T.query([p.buffer(1.0) for p in P], predicate='intersects'); m = i < j; dd = np.array([P[x].distance(P[y]) for x, y in zip(i[m], j[m])]); o['gap_under_1m'] = int(((dd > .05) & (dd < 1)).sum())
# 5 things standing in the carriageway below 4.4 m
rd = road & ~tun; y = 8 + np.round(g).astype(int); hit = np.zeros((D, W), bool)
for q in range(4): hit |= np.take_along_axis(V, np.clip(y + q, 0, H - 1)[..., None], 2)[..., 0] > 0
hit &= rd; o['ramp_parapet_cells'] = int((hit & emb).sum()); hit &= ~emb; lb, n = nd.label(hit); c = collections.Counter(); 
for z, x in zip(*np.nonzero(hit)): c[int(V[z, x, y[z, x] + 1] or V[z, x, y[z, x]])] += 1
nm = json.load(open('names.json')); cm = nd.center_of_mass(hit, lb, range(1, n + 1)) if n else []; sz = nd.sum(hit, lb, range(1, n + 1)) if n else []; o['blocked_road_cells'] = [int(hit.sum()), n, {nm[q]: v for q, v in c.most_common(9)}, [[int(s), int(b[1]), int(b[0])] for s, b in sorted(zip(sz, cm), key=lambda t: -t[0])[:14]]]
# 6 steps in the road surface
r2 = road & ~deck; sx = np.abs(np.diff(g, axis=1)) * (r2[:, 1:] & r2[:, :-1]); sz_ = np.abs(np.diff(g, axis=0)) * (r2[1:] & r2[:-1]); st = np.zeros((D, W), bool); st[:, 1:] |= sx > .6; st[1:] |= sz_ > .6; ret = st & nd.binary_dilation(emb | tun, iterations=2); o['ramp_retaining_wall_cells'] = int(ret.sum()); st &= ~ret; lb, n = nd.label(nd.binary_dilation(st, iterations=2)); cm = nd.center_of_mass(st, lb, range(1, n + 1)); s_ = nd.sum(st, lb, range(1, n + 1)); o['road_step_over_0_6m'] = [int(st.sum()), n, [[int(s), int(b[1]), int(b[0])] for s, b in sorted(zip(s_, cm), key=lambda t: -t[0])[:14]]]
gt = np.where(A['troof'], A['hill'], g)   # surface over the tunnels
# slope along centre lines
bad = []; 
for s in K['S']:
    if s['foot'] or any(s['lv']) or s['s'] in ('sidewalk', 'crosswalk'): continue
    L = s['g'].length; t = np.arange(0, L, 6)
    q = [s['g'].interpolate(v) for v in t]; q = [(p.x, p.y) for p in q if 1 < p.x < W - 1 and 1 < p.y < D - 1]; on = [bool(road[int(b), int(a_)] and not deck[int(b), int(a_)]) for a_, b in q]; h = [float(gt[int(b), int(a_)]) for a_, b in q]
    for a_, b, p, u, v in zip(h[:-1], h[1:], q, on[:-1], on[1:]):
        if u and v and abs(a_ - b) / 6 > .2: bad.append([round(abs(a_ - b) / 6, 2), int(p[0]), int(p[1]), s['c'], s['name']])
o['grade_over_20pct'] = [len(bad), sorted(bad, key=lambda t: -t[0])[:12]]
# 7 dead ends that nearly touch another road
deg = collections.Counter(); 
for p in K['pieces']: deg[p['a']] += 1; deg[p['b']] += 1
car = [p for p in K['pieces'] if not p['s']['foot'] and p['lv'] == 0]; TL = STRtree([p['ln'] for p in car]); near = []
for p in car:
    for n_ in (p['a'], p['b']):
        if deg[n_] != 1: continue
        q = Point(K['nodes'][n_])
        if not (5 < q.x < W - 5 and 5 < q.y < D - 5): continue
        d_ = [car[k_]['ln'].distance(q) - car[k_]['s']['w'] / 2 for k_ in TL.query(q.buffer(14)) if car[k_]['s'] is not p['s'] and n_ not in (car[k_]['a'], car[k_]['b'])]
        if d_ and min(d_) < 5 and not any(RU.buffer(.05).contains(LineString([q, car[k_]['ln'].interpolate(car[k_]['ln'].project(q))])) for k_ in TL.query(q.buffer(14)) if car[k_]['s'] is not p['s']): near.append([round(min(d_), 1), int(q.x), int(q.y), p['s']['c'], p['s']['name']])
o['dead_end_near_road'] = [len(near), sorted(near)[:20]]
# 8 disconnected pieces of the car network
f = {}; 
def root(x):
    while f.setdefault(x, x) != x: x = f[x]
    return x
for p in K['pieces']:
    if not p['s']['foot']: f[root(p['a'])] = root(p['b'])
c = collections.Counter(); 
for p in K['pieces']:
    if not p['s']['foot'] and WIN.contains(p['ln']): c[root(p['a'])] += p['l']
o['road_parts_m'] = [round(v) for _, v in c.most_common(12)] + [len(c)]
# 9 free strip beside wide roads
dB = nd.distance_transform_edt(BID == 0); o['road_cells_touching_wall'] = int((road & (dB <= 1.5)).sum())
json.dump(o, open(f'{GEO}/audit.json', 'w'), ensure_ascii=False)
for k_, v in o.items(): print(k_, v)
