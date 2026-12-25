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
land_extra = [PLAT, PLINK]
BW = [LineString([(1306, 228), (1423, 168), (1613, 59)]).buffer(9, cap_style='flat'), LineString([(1561, 409), (1638, 420)]).buffer(5), LineString([(2167, 133), (2047, 313)]).buffer(6), LineString([(680, 242), (669, 235), (661, 232), (652, 230), (644, 230), (634, 232)]).buffer(4), LineString([(758, 238), (748, 220), (734, 204), (716, 191), (703, 183)]).buffer(4)]
sea = unary_union([r['g'].intersection(WIN) for r in load('water') if r['g'].area > 0 and r['class'] not in ('swimming_pool', 'basin') and '加蓋' not in (r['name'] or '')]).difference(unary_union(land_extra + BW))
sea = sea.buffer(-.6).buffer(.6); water = ras(sea); bw = ras(BW); plat = ras(land_extra)
dw = nd.distance_transform_edt(~water)

# ---------------------------------------------------------------- bare ground, metres above the quay
g = np.interp(e, [0, 12.5, 30, 60, 140], [0, 0, 23, 54.5, 134]); g = nd.gaussian_filter(g, 9)
coast = np.zeros((D, W), bool); coast[:470, 560:1200] = 1  # rocky north shore rises straight from the sea
g *= np.where(coast, np.clip((dw - 3) / 16, 0, 1), np.clip((dw - 14) / 45, 0, 1)); g[plat | bw | water] = 0
g = nd.gaussian_filter(g, 2.5)

# ---------------------------------------------------------------- roads
S_ = network(); say('segments', len(S_))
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
els = [k for k, p in enumerate(pieces) if p['lv'] > 0 and not p['s']['foot'] and p['s']['c'] in ('motorway', 'primary', 'trunk', 'tertiary') and p['s']['name'] not in ('中山三路',)]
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
SL = .085
seaP = shapely.prepared.prep(sea)
road_poly, foot_poly, tun, ramps, decks = [], [], [], [], []
for k, p in enumerate(pieces):
    s, w_, ln = p['s'], p['s']['w'], p['ln']
    if k in elset:
        da, db = dist.get(p['a'], 1e9), dist.get(p['b'], 1e9); n = max(1, int(p['l'] / 3))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; q = LineString([ln.interpolate(t0, normalized=True), ln.interpolate(t1, normalized=True)]); t = (t0 + t1) / 2; d_ = min(da + t * p['l'], db + (1 - t) * p['l']); h = min(DECKH, d_ * SL)
            (decks if h >= DECKH - .01 else ramps).append((q.buffer((s['w'] + 1) / 2, cap_style='square' if i in (0, n - 1) else 'flat'), h))
    elif p['lv'] < 0 and s['name'] and ('隧道' in s['name'] or s['name'] in ('文化橋', '基隆港東岸聯外道路')): tun.append((p, ln.buffer(4.6 if s['w'] < 8 else 5, cap_style='flat')))
    elif s['rb'] or (seaP.intersects(ln) and not s['foot']): RB.append((ln.buffer((s['w'] + (2 if not s['foot'] else .6)) / 2, cap_style='flat'), s))
    elif s['foot']: foot_poly.append((ln.buffer(s['w'] / 2, cap_style='round', quad_segs=2), s))
    else: road_poly.append((ln.buffer(s['w'] / 2, quad_segs=3), s))
roadU = unary_union([q for q, _ in road_poly]).buffer(1.2, quad_segs=2).buffer(-1.2, quad_segs=2).difference(sea.buffer(.3))
road = ras(roadU) & ~water; foot = ras([q for q, _ in foot_poly]) & ~water & ~road
deckU = unary_union([q for q, _ in decks]).buffer(.6).buffer(-.6); deck = ras(deckU); rampH = np.zeros((D, W), 'f4')
for q, h in ramps:
    x0, z0, x1, z1 = [int(v) for v in q.bounds]; x0 -= 1; z0 -= 1; w_, d_ = x1 - x0 + 3, z1 - z0 + 3
    if x0 < 0 or z0 < 0 or x0 + w_ > W or z0 + d_ > D: continue
    m = ras(q, w=w_, d=d_, x0=x0, z0=z0, touched=True); a = rampH[z0:z0 + d_, x0:x0 + w_]; a[m] = np.maximum(a[m], h)
tunM = ras([q for _, q in tun]); rbM = ras([q for q, _ in RB])
say('road m2', road.sum(), 'deck', deck.sum(), 'ramp', (rampH > 0).sum(), 'tunnel', tunM.sum(), 'river bridge', rbM.sum())
# roads get a gentle profile, the hillside leans against them
def smooth_in(a, m, s): w_ = nd.gaussian_filter(m.astype('f4'), s); return nd.gaussian_filter(np.where(m, a, 0).astype('f4'), s) / np.maximum(w_, 1e-4)
road |= ras([q for q, r in RB if not r['foot']]) & ~water
rm = (road | foot) & ~water; prof = smooth_in(g, road | (foot & ~nd.binary_dilation(road, iterations=6)), 9)
dr, idx = nd.distance_transform_edt(~rm, return_indices=True); near = prof[idx[0], idx[1]]
k = np.clip((dr - .7) / 9, 0, 1); k = k * k * (3 - 2 * k); g = np.where(water, 0, near * (1 - k) + g * k)
# viaducts leave from hills too: ground under a deck may not reach it
cut = nd.distance_transform_edt(~deck); g = np.where(cut < 14, np.minimum(g, 1.0 + np.maximum(0, cut - 1.5) * 1.6), g)
hill = g.copy()      # surface that stays above the tunnels
tunM &= ~water & ~deck & ~road; g = np.where(tunM, 0, g); troof = tunM & (hill >= 6.6); road |= tunM
rampH = np.where(rampH > 0, nd.gaussian_filter(rampH, 1) / np.maximum(nd.gaussian_filter((rampH > 0).astype('f4'), 1), 1e-3), 0)
ground_road_below = road & (rampH > 3.2)
embank = (rampH > 0) & ~water
g = np.where(embank, np.maximum(rampH, np.minimum(g, rampH + .5)), g); road |= embank
np.savez(f'{GEO}/s4a.npz', g=g.astype('f4'), road=road, foot=foot, deck=deck, tun=tunM, rb=rbM, water=water, embank=embank, hill=hill.astype('f4'), troof=troof, bw=bw, plat=plat, dw=dw.astype('f4'))
pickle.dump(dict(pieces=pieces, nodes=nodes, elset=elset, roadU=roadU, deckU=deckU, sea=sea, RB=RB, tun=tun, foot=foot_poly, S=S_, PLAT=PLAT, PLINK=PLINK, BW=BW), open(f'{GEO}/s4a.pkl', 'wb'))
say('max ground', g.max(), 'slope road', np.percentile(np.hypot(*np.gradient(g))[road], [50, 95, 99.5]).round(2))
from PIL import Image as I
hs = np.clip(140 + (np.gradient(g)[1] + np.gradient(g)[0]) * 70, 0, 255); v = np.stack([hs] * 3, -1); v[water] = (60, 90, 120); v[road] = v[road] * .3 + 20; v[deck] = (240, 180, 40); v[embank] = (240, 90, 40); v[tunM] = (200, 0, 200); v[rbM] = (0, 255, 200); v[foot] = (90, 160, 90); v[plat] = (200, 200, 220)
I.fromarray(v.astype('uint8')).save(f'{GEO}/s4a.png'); I.fromarray(v.astype('uint8')).resize((W // 2, D // 2), 1).save(f'{GEO}/s4as.png')
