"""Turns the solved network into structures: one unbroken surface per viaduct, railings along its free edges, retaining walls where it is low, piers that stand clear of
the streets, tracks and water below, and the depth of every underpass and railway cutting. Writes decks.pkl. All heights are metres above the street level of the plain."""
from common import *
import heapq, collections, math, sys
from shapely import STRtree
say = lambda *a: print(*a, flush=True)
K = pickle.load(open(f'{GEO}/net0.pkl', 'rb')); S, Q, h, hs = K['S'], K['Q'], K['h'], K['hs']; PX, EA, EB, EL, ES, lvE, rail, foot = [Q[k] for k in ('PX', 'EA', 'EB', 'EL', 'ES', 'lvE', 'rail', 'foot')]; N = len(PX)
E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); near_ = AREA.buffer(320); shapely.prepare(near_)
g4 = np.load(f'{GEO}/ground4.npy'); WP = [p for r in load('water') for p in polys(r['g'].buffer(0)) if r['class'] not in ('swimming_pool', 'fountain')]; waterM = ras(WP); roadM = ras(E0['road'])
def gnd(P):
    P = np.atleast_2d(P); x, z = np.clip(P[:, 0], 0, W - 1).astype(int), np.clip(P[:, 1], 0, D - 1).astype(int); return np.where(waterM[z, x], -2.3, g4[np.clip(z // 4, 0, g4.shape[0] - 1), np.clip(x // 4, 0, g4.shape[1] - 1)])
# ---- which edges are structures
TH = {'road': 1.3, 'rail': 1.9, 'foot': .35}; kind = np.where(rail, 'rail', np.where(foot, 'foot', 'road'))
inn = shapely.contains_xy(near_, PX[:, 0], PX[:, 1]); up = (lvE >= 0) & (inn[EA] | inn[EB]) & ((lvE > 0) | (np.maximum(h[EA] - hs[EA], h[EB] - hs[EB]) > .12)) & (EL > .2); up &= ~((kind == 'foot') & np.array([S[i]['c'] in ('path',) for i in ES]))
mid = (PX[EA] + PX[EB]) / 2; low = np.maximum(h[EA] - hs[EA], h[EB] - hs[EB]) < .12; wet = waterM[np.clip(mid[:, 1], 0, D - 1).astype(int), np.clip(mid[:, 0], 0, W - 1).astype(int)]
up &= ~low | wet | (lvE > 0) & ~foot      # a bridge over a dry ditch is just street; over water it stays a bridge
U = np.nonzero(up)[0]; say('edges on structures', len(U), {k: int((kind[U] == k).sum()) for k in ('road', 'rail', 'foot')})
wE = np.array([S[i]['w'] for i in ES]); wE = np.where(rail, 5.0, wE + np.where(foot, .6, 1.3)); wE = np.where((kind == 'rail') & np.array([S[i]['c'] == 'standard_gauge' for i in ES]), 6.2, wE)
# ---- mitred ribbons: neighbours share their end line
inc = collections.defaultdict(list)
for e in U: inc[(EA[e], kind[e])].append(e); inc[(EB[e], kind[e])].append(e)
dirE = (PX[EB] - PX[EA]) / EL[:, None]; dl = np.hypot(*dirE.T); dirE /= np.maximum(dl, 1e-6)[:, None]
def nrm(n, e):
    d = dirE[e]; L = [q for q in inc[(n, kind[e])] if q != e]; best = None
    for q in L:
        dq = dirE[q] if (EA[q] == n) != (EA[e] == n) else -dirE[q]; c = float(d @ dq)
        if c > .55 and (best is None or c > best[0]): best = (c, dq)
    m = d if best is None else (d + best[1]) / np.hypot(*(d + best[1])); k = 1 / max(.6, float(m @ d)); return np.array([-m[1], m[0]]) * k
QU = []
for e in U:
    a, b = EA[e], EB[e]; w = wE[e] / 2; na, nb = nrm(a, e), nrm(b, e); p = Polygon([PX[a] + na * w, PX[a] - na * w, PX[b] - nb * w, PX[b] + nb * w]); QU.append(p if p.is_valid else p.buffer(0) if p.buffer(0).area > .3 else LineString([PX[a], PX[b]]).buffer(w, cap_style='flat'))
QU = np.array(QU, object); n = len(U); hm = (h[EA[U]] + h[EB[U]]) / 2; T = STRtree(QU); ku = kind[U]
def he(k, x, z):      # height of edge k at the foot of a point
    e = U[k]; a, b = EA[e], EB[e]; t = np.clip(((x - PX[a, 0]) * (PX[b, 0] - PX[a, 0]) + (z - PX[a, 1]) * (PX[b, 1] - PX[a, 1])) / EL[e] ** 2, 0, 1); return h[a] + (h[b] - h[a]) * t
# ---- groups: pieces that form one surface. A ramp that loops over its own road is split into two
i_, j_ = T.query(QU, predicate='dwithin', distance=1.7); k_ = (i_ < j_) & (ku[i_] == ku[j_]); i_, j_ = i_[k_], j_[k_]; c_ = (np.array([QU[i].centroid.coords[0] for i in i_]) + np.array([QU[j].centroid.coords[0] for j in j_])) / 2
dh = np.array([abs(he(i, *c) - he(j, *c)) for i, j, c in zip(i_, j_, c_)]); link, conf = collections.defaultdict(list), collections.defaultdict(set)
for i, j, d in zip(i_, j_, dh):
    if d < 1.0: link[i].append(j); link[j].append(i)
    elif d > 1.6: conf[i].add(j); conf[j].add(i)
grp = np.full(n, -1); ng = 0
for s in sorted(range(n), key=lambda k: -wE[U[k]]):
    if grp[s] >= 0: continue
    bad = set(); grp[s] = ng; bad |= conf[s]; q = collections.deque([s])
    while q:
        u = q.popleft()
        for v in link[u]:
            if grp[v] < 0 and v not in bad: grp[v] = ng; bad |= conf[v]; q.append(v)
    ng += 1
say('surfaces', ng, 'pairs at the same level', int((dh < 1).sum()), 'above each other', int((dh > 1.6).sum()))
# ---- mesh of every surface
BOX = collections.defaultdict(list); G_ = []
for i in range(n): BOX[grp[i]].append(i)
def heights(idx, P):
    """height of a surface at points: the lanes near by, the closest counting most"""
    idx = np.array(idx); tr = STRtree([LineString([PX[EA[U[k]]], PX[EB[U[k]]]]) for k in idx]); o = np.zeros(len(P)); pi, li = tr.query(shapely.points(P), predicate='dwithin', distance=16); e = U[idx[li]]; a, b = PX[EA[e]], PX[EB[e]]; d = b - a; t = np.clip(((P[pi] - a) * d).sum(1) / np.maximum(1e-6, (d * d).sum(1)), 0, 1); r = np.hypot(*(a + d * t[:, None] - P[pi]).T); hh = h[EA[e]] + (h[EB[e]] - h[EA[e]]) * t; w = 1 / (np.maximum(0, r - .25 * wE[e]) + .35) ** 3; s = np.bincount(pi, w, len(P)); o = np.bincount(pi, w * hh, len(P)) / np.maximum(s, 1e-12)
    for k in np.nonzero(s == 0)[0]: m = tr.nearest(Point(P[k])); o[k] = he(idx[m], *P[k])
    return o
for g, idx in BOX.items():
    k = ku[idx[0]]; u = unary_union(QU[idx]); c = u.buffer(.9 if k == 'foot' else 1.5, join_style='mitre', mitre_limit=2).buffer(-(.9 if k == 'foot' else 1.5), join_style='mitre', mitre_limit=2); u = unary_union([u, c]).buffer(.02); u = unary_union([Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > 9]) for p in polys(u)])
    for p in polys(u.simplify(.06)):
        if p.area < 3: continue
        G_.append(dict(k=k, p=p, idx=idx))
TG = STRtree([g['p'] for g in G_]); TRI, WALL = [], []; lit = 0
def other(gi, x, z, y):      # another surface goes on here at the same level
    for j in TG.query(Point(x, z), predicate='dwithin', distance=.8):
        if j != gi and G_[j]['k'] == G_[gi]['k'] and abs(heights(G_[j]['idx'], np.array([[x, z]]))[0] - y) < .8: return True
    return False
for gi, g in enumerate(G_):
    p = shapely.segmentize(g['p'], 7.); t = shapely.constrained_delaunay_triangles(p); C = np.array([np.array(q.exterior.coords)[:3] for q in polys(t)])
    if not len(C): continue
    V_, inv = np.unique(C.reshape(-1, 2).round(4), axis=0, return_inverse=True); hv = heights(g['idx'], V_); gv = gnd(V_); g['V'] = V_; g['h'] = hv; g['t'] = inv.reshape(-1, 3); cen = C.mean(1); gc = gnd(cen); hc = hv[g['t']].mean(1); g['low'] = hc - gc < 2.6; look = dict(zip(map(tuple, V_), hv))
    for ring in [r for r in (p.exterior, *p.interiors)]:
        c = np.array(ring.coords).round(4); c = c[::-1] if ring.is_ccw == (ring is p.exterior) else c      # outside on the left hand
        for a, b in zip(c[:-1], c[1:]):
            L = np.hypot(*(b - a))
            if L < .05: continue
            ha, hb = look.get(tuple(a)), look.get(tuple(b))
            if ha is None or hb is None: ha, hb = heights(g['idx'], np.array([a, b]))
            nx, nz = (b - a)[1] / L, -(b - a)[0] / L; m = (a + b) / 2; q = m + np.array([nx, nz]) * .8
            if g['p'].contains(Point(q)): nx, nz = -nx, -nz; q = m + np.array([nx, nz]) * .8
            go = gnd(q)[0]; y = (ha + hb) / 2; join = other(gi, *q, y); lowW = y - go < 2.6 and go > -2; WALL.append((a[0], a[1], b[0], b[1], ha, hb, 0 if join or y - go < .45 else 1, 1 if lowW else 0, go, {'road': 0, 'rail': 1, 'foot': 2}[g['k']], nx, nz))
say('triangles', sum(len(g.get('t', [])) for g in G_), 'edge pieces', len(WALL), 'with a railing', sum(w[6] for w in WALL), 'walls down to the ground', sum(w[7] for w in WALL))
# ---- piers
railG = STRtree([LineString([PX[EA[e]], PX[EB[e]]]) for e in np.nonzero(rail & ~up & (lvE >= 0))[0]]); PIER = []; miss = 0; lens = 0
def under(x, z, y):      # another surface below this one
    return any(G_[j]['k'] and heights(G_[j]['idx'], np.array([[x, z]]))[0] < y - 2.5 for j in TG.query(Point(x, z), predicate='dwithin', distance=1.3))
def free(x, z, y, r=1.1):
    if not (2 < x < W - 2 and 2 < z < D - 2): return False
    xi, zi = int(x), int(z)
    if roadM[zi - 1:zi + 2, xi - 1:xi + 2].any() or len(railG.query(Point(x, z), predicate='dwithin', distance=2.9)): return False
    return not under(x, z, y)
ue = set(U.tolist())
for i, ch in Q['chains']:
    s = S[i]; k = 'rail' if s['rail'] else 'foot' if s['foot'] else 'road'
    if k == 'foot' and s['c'] == 'steps': continue
    P = PX[ch]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; hh = h[ch]
    if d[-1] < 6 or not inn[ch].any(): continue
    gap = {'road': 32, 'rail': 30, 'foot': 20}[k]; st = np.arange(gap / 2, d[-1], gap) if d[-1] > gap else [d[-1] / 2]; w = s['w']; r_ = None
    for t0 in st:
        x0, z0 = np.interp(t0, d, P[:, 0]), np.interp(t0, d, P[:, 1]); y0 = np.interp(t0, d, hh); gy = gnd([x0, z0])[0]
        if not inn[ch[min(len(ch) - 1, int(np.searchsorted(d, t0)))]] or y0 - max(gy, 0) < 3.4: continue
        lens += 1; done = False
        for o in (0, 3, -3, 6, -6, 9, -9, 12, -12, 15, -15):
            t = t0 + o
            if not 0 <= t <= d[-1]: continue
            x, z, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]), np.interp(t, d, hh); a, b = np.interp(t - 1, d, P[:, 0]) - np.interp(t + 1, d, P[:, 0]), np.interp(t - 1, d, P[:, 1]) - np.interp(t + 1, d, P[:, 1]); an = math.atan2(b, a); nx, nz = -math.sin(an), math.cos(an)
            for q in (0, w * .2, -w * .2):
                if free(x + nx * q, z + nz * q, y): PIER.append((x + nx * q, z + nz * q, an, y, max(-3, gnd([x, z])[0]), w, 0, {'road': 0, 'rail': 1, 'foot': 2}[k], -q)); done = True; break
            if done: break
        if not done and k != 'foot':      # no room in the middle: a portal with a leg on either side
            for o in (0, 4, -4, 8, -8, 12, -12):
                t = t0 + o
                if not 0 <= t <= d[-1]: continue
                x, z, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]), np.interp(t, d, hh); a, b = np.interp(t - 1, d, P[:, 0]) - np.interp(t + 1, d, P[:, 0]), np.interp(t - 1, d, P[:, 1]) - np.interp(t + 1, d, P[:, 1]); an = math.atan2(b, a); nx, nz = -math.sin(an), math.cos(an)
                R = [next((q for q in np.arange(w / 2 - .5, w / 2 + 7, .8) if free(x + sg * nx * q, z + sg * nz * q, y)), None) for sg in (1, -1)]
                if None not in R: PIER.append((x, z, an, y, max(-3, gnd([x, z])[0]), R[0], R[1], 3 + (k == 'rail'), 0)); done = True; break
        miss += not done
# parallel lanes of one deck: piers of neighbours line up, doubles go
keep, seen = [], STRtree([Point(p[:2]) for p in PIER]); dead = set()
for i, p in enumerate(PIER):
    if i in dead: continue
    keep.append(p)
    for j in seen.query(Point(p[:2]), predicate='dwithin', distance=3.2 if p[7] != 1 else 6.5):
        if j > i and abs(PIER[j][3] - p[3]) < 1.5: dead.add(j)
say('piers', len(keep), 'places', lens, 'left without', miss)
# ---- below the ground: depth of underpasses and railway cuttings
bel = lvE < 0; dist = np.full(N, 1e9); surf = np.zeros(N, bool); surf[EA[~bel]] = 1; surf[EB[~bel]] = 1; isb = np.zeros(N, bool); isb[EA[bel]] = 1; isb[EB[bel]] = 1; hq = [(0., int(i)) for i in np.nonzero(surf & isb)[0]]; dist[[i for _, i in hq]] = 0; heapq.heapify(hq); adj = Q['adj']
while hq:
    v, i = heapq.heappop(hq)
    if v > dist[i]: continue
    for j, e in adj[i]:
        if bel[e] and v + EL[e] < dist[j]: dist[j] = v + EL[e]; heapq.heappush(hq, (dist[j], j))
CUTS = collections.defaultdict(list)
for i, ch in Q['chains']:
    s = S[i]; b = [lvE[e] < 0 for e in []]
    if not any(v < 0 for v in s['lv']) or not inn[ch].any(): continue
    d = dist[ch]; CUTS[(s['name'], s['c'], 'rail' if s['rail'] else 'road')].append(dict(P=PX[ch], d=d, w=s['w'], ow=s['ow'], i=i, below=isb[ch]))
for k, v in CUTS.items(): say('below', k, len(v), 'm', round(sum(np.hypot(*np.diff(c['P'][c['below']], axis=0).T).sum() for c in v)), 'deepest run', round(max(float(c['d'][c['d'] < 1e8].max(initial=0)) for c in v)), [int(t) for t in v[0]['P'][0]], [int(t) for t in v[0]['P'][-1]])
for g in G_: g.pop('idx')
pickle.dump(dict(G=[g for g in G_ if 't' in g], WALL=WALL, PIER=keep, CUTS=dict(CUTS), up=up), open(f'{GEO}/decks.pkl', 'wb')); say('END')
