"""Streets as the game drives them: a graph with heights, every crossing with its approaches, stop lines, signal phases and zebra crossings, lane paint, real street names and the public things the map marks along them.
Reads net0.pkl, G_*.npy; writes streets.pkl (paint, signals, things) and ../web/streets.json (graph, signals, names)."""
from common import *
from play import *
import math, collections, base64, gzip, re
from shapely import STRtree
from scipy.spatial import cKDTree
say = lambda *a: print(*a, flush=True); N0 = pickle.load(open(f'{GEO}/net0.pkl', 'rb')); S, Q, h = N0['S'], N0['Q'], N0['h']; PX, EA, EB, EL, ES, lvE = [Q[k] for k in ('PX', 'EA', 'EB', 'EL', 'ES', 'lvE')]; DK = pickle.load(open(f'{GEO}/decks.pkl', 'rb')); up = DK['up']
g = np.load(f'{GEO}/G_g.npy', mmap_mode='r'); fl = np.load(f'{GEO}/G_fl.npy', mmap_mode='r'); cell = lambda a, x, z: a[min(D - 1, max(0, int(z))), min(W - 1, max(0, int(x)))]
MINOR = {'service', 'unknown', 'track'}; minor = lambda s: s['c'] in MINOR or s['s'] in ('alley', 'driveway', 'parking_aisle')
# ---- 1. pieces between places where streets meet or change
car = np.array([not s['rail'] and not s['foot'] for s in S])[ES]; E_ = np.nonzero(car)[0]; adj = collections.defaultdict(list)
for e in E_: adj[EA[e]].append((EB[e], e)); adj[EB[e]].append((EA[e], e))
def sense(e, a): o = S[ES[e]]['ow']; return 0 if not o else 1 if (EA[e] == a) == (o > 0) else -1      # along the one-way sense when leaving a?
def brk(v):
    q = adj[v]
    if len(q) != 2: return True
    a, b = S[ES[q[0][1]]], S[ES[q[1][1]]]; return a['w'] != b['w'] or a['name'] != b['name'] or a['c'] != b['c'] or bool(up[q[0][1]]) != bool(up[q[1][1]]) or sense(q[0][1], v) * -1 != sense(q[1][1], v)
BR = {v for v in adj if brk(v)}; used = set(); PC = []
def walk(v, w, e):
    P = [v, w]; used.add(e); L = [e]
    while P[-1] not in BR:
        n_ = [(x, k) for x, k in adj[P[-1]] if k != L[-1]]
        if not n_ or n_[0][1] in used: break
        P.append(n_[0][0]); L.append(n_[0][1]); used.add(n_[0][1])
    return P, L
for v in list(BR) + list(adj):
    for w_, e in adj[v]:
        if e in used: continue
        P, L = walk(v, w_, e); s = S[ES[e]]; o = sense(e, v)
        if o < 0: P, L = P[::-1], L[::-1]
        u = bool(up[L[len(L) // 2]]); tn = bool(lvE[L[len(L) // 2]] < 0); c = PX[P]; y = h[P] if u or tn else np.array([cell(g, *p) for p in c]); c = np.c_[c, y]
        PC.append(dict(a=P[0], b=P[-1], P=c, s=s, ow=bool(o), up=u, tn=tn, w=s['w'], mi=minor(s)))
def simp(c):      # fewer points where the line is straight, in plan and in height
    l = LineString(c * [1, 1, 1]); q = np.c_[c[:, 0], c[:, 1]]; keep = [0]; i = 0; n = len(c)
    while i < n - 1:
        j = min(n - 1, i + 24)
        while j > i + 1:
            a, b = c[i], c[j]; d = b - a; L2 = max(1e-6, d[:2] @ d[:2]); m = c[i + 1:j]; t = np.clip(((m - a)[:, :2] @ d[:2]) / L2, 0, 1); r = m - a - t[:, None] * d
            if (np.hypot(r[:, 0], r[:, 1]) < .22).all() and (np.abs(r[:, 2]) < .10).all(): break
            j -= 1
        keep.append(j); i = j
    return c[keep]
RT = lambda d: np.array([-d[1], d[0]])      # right-hand side of a heading, x east z south
A260 = AREA.buffer(260); shapely.prepare(A260)
def geo(p): p['C'] = simp(p['P']); p['g'] = LineString(p['C'][:, :2]); p['L'] = p['g'].length
for p in PC: geo(p); p['w0'] = p['w']
PC = [p for p in PC if p['L'] > .3 and A260.intersects(p['g'])]; RANK = {'motorway': 5, 'trunk': 5, 'primary': 4, 'secondary': 4, 'tertiary': 3, 'residential': 2, 'unclassified': 2, 'living_street': 1}
# true width and middle of every street, read off the surveyed surface: how far does the paving reach on either side, and where does the next carriageway begin
rd = (np.asarray(fl) & 1) > 0; GD = [i for i, p in enumerate(PC) if not p['up'] and not p['tn']]; q_ = [(i, *PC[i]['g'].interpolate(t).coords[0]) for i in GD for t in np.arange(.7, max(.8, PC[i]['L'] - .5), 1.5)]; own = np.array([v[0] for v in q_]); KT = cKDTree(np.array([v[1:] for v in q_])); TT = np.arange(.75, 15.1, .5); rows = []
for i in GD:
    p = PC[i]; L = p['L']
    for t in (np.arange(7, L - 6.9, 5) if L > 16 else [L / 2] if L > 9 else []): a, b = p['g'].interpolate(t - .8), p['g'].interpolate(t + .8); d = np.array([b.x - a.x, b.y - a.y]); d /= max(1e-6, np.hypot(*d)); rows.append((i, (a.x + b.x) / 2, (a.y + b.y) / 2, d[0], d[1]))
R_ = np.array(rows); ri = R_[:, 0].astype(int); HW = {}
for sg in (-1, 1):
    X = R_[:, 1, None] - R_[:, 4, None] * sg * TT; Z = R_[:, 2, None] + R_[:, 3, None] * sg * TT; on = rd[np.clip(Z, 0, D - 1).astype(int), np.clip(X, 0, W - 1).astype(int)]; d_, k_ = KT.query(np.stack([X, Z], -1)); oth = own[k_] != ri[:, None]; mine = ~oth | (d_ > TT - .4); stop = ~on | ~mine; f_ = np.where(stop.any(1), stop.argmax(1), len(TT) - 1); half = TT[f_] - .25; nb_ = np.where(stop.any(1) & on[np.arange(len(f_)), f_], own[k_][np.arange(len(f_)), f_], -1); HW[sg] = (half, nb_)
by = collections.defaultdict(list); [by[i].append(k) for k, i in enumerate(ri)]
def dir_at(i, x, z): q = PC[i]['g']; t = q.project(Point(x, z)); a, b = q.interpolate(max(0, t - .8)), q.interpolate(min(q.length, t + .8)); d = np.array([b.x - a.x, b.y - a.y]); return d / max(1e-6, np.hypot(*d))
for i, ks in by.items():
    p = PC[i]; hs = {}; gp = {}; h0_ = p['w0'] / 2
    for sg in (-1, 1):
        half, nb_ = HW[sg]; v = half[ks]; nbs = [nb_[k] for k in ks]; par_ = [n >= 0 and not PC[n]['mi'] and abs(float(dir_at(n, *R_[k, 1:3]) @ R_[k, 3:5])) > .94 for n, k in zip(nbs, ks)]; free = [x for x, n in zip(v, nbs) if n < 0]
        if np.mean(par_) > .5 and not p['mi']: m_ = float(np.percentile([x for x, y in zip(v, par_) if y], 45)); hs[sg] = min(m_, h0_ + (.35 if p['ow'] else 1.5)); gp[sg] = m_ - hs[sg] if m_ - hs[sg] > .45 else 0
        else: hs[sg] = float(np.clip(np.percentile(free or v, 38), .7 * h0_, max(1.95 * h0_, h0_ + 2.5))); gp[sg] = 0
    if p['mi'] and p['w0'] < 5: t_ = min(hs[-1], hs[1], h0_ + 1); hs = {-1: t_, 1: t_}
    p['o'] = float(np.clip((hs[1] - hs[-1]) / 2, -2.6, 2.6)); p['w'] = round(min(25., hs[1] + hs[-1]), 2); p['gap'] = gp; p['me'] = 1
for _ in range(3):      # short pieces take after the longer one they go on from
    nd_ = collections.defaultdict(list); [nd_[v].append(i) for i, p in enumerate(PC) for v in (p['a'], p['b'])]
    for i in GD:
        p = PC[i]
        if p.get('me'): continue
        c_ = [PC[j] for v in (p['a'], p['b']) for j in nd_[v] if j != i and PC[j].get('me') and PC[j]['s']['c'] == p['s']['c'] and PC[j]['ow'] == p['ow'] and PC[j]['s']['name'] == p['s']['name'] and not PC[j]['up']]
        if c_: q = max(c_, key=lambda q: q['L']); p['w'] = q['w']; p['me'] = 2; p['o'] = 0
mv = {}
for v, ks in nd_.items():      # crossings move with the streets
    if any(PC[i]['up'] or PC[i]['tn'] for i in ks): continue
    M, B_ = np.eye(2) * .3, np.zeros(2)
    for i in ks:
        p = PC[i]
        if p.get('me') != 1: continue
        e = p['b'] == v and p['a'] != v; q = p['g']; a, b = (q.interpolate(0), q.interpolate(min(12, q.length))) if not e else (q.interpolate(max(0, q.length - 12)), q.interpolate(q.length)); d = np.array([b.x - a.x, b.y - a.y]); d /= max(1e-6, np.hypot(*d)); n = RT(d); M += np.outer(n, n) * p['w']; B_ += n * p['o'] * p['w']
    mv[v] = np.clip(np.linalg.solve(M, B_), -2.6, 2.6)
for i in GD:
    p = PC[i]; P = p['P'][:, :2]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = l[-1]; d = np.gradient(P, axis=0); d /= np.maximum(1e-6, np.hypot(*d.T))[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; f = np.clip(np.minimum(l, L - l) / 12, 0, 1); f = (f * f * (3 - 2 * f))[:, None]; u = (l / max(L, 1e-6))[:, None]; A_, B_ = mv.get(p['a'], np.zeros(2)), mv.get(p['b'], np.zeros(2)); Q_ = P + n * p.get('o', 0) * f + (A_ * (1 - u) + B_ * u) * (1 - f); p['P'] = np.c_[Q_, [cell(g, *c) for c in Q_]]; geo(p)
PC = [p for p in PC if p['L'] > .3]; PX = PX.copy()
for v, d in mv.items(): PX[v] += d
def plan(p):      # lanes each way and the strip at the kerb where cars and scooters stand
    r = RANK.get(p['s']['c'], 1); u = p['w'] - .6 if p['ow'] else p['w'] / 2 - .46
    if p['up'] or p['s']['s'] == 'link' or p['mi']: n, m = max(1, int(round(u / 3.3))), 0
    elif r >= 4: n = max(1, int(u / 3.1)); m = u - n * 3.5
    else: n = max(1, int((u - 1.8) / 3.)); n = min(n, 1 + (r > 2) + p['ow']); m = u - n * 3.4
    p['n'] = n; p['m'] = round(min(m, 2.7), 2) if m >= 1.5 else 0
for p in PC: plan(p)
say('pieces', len(PC), 'points', sum(len(p['C']) for p in PC), 'measured', len(by), 'width against the map', np.percentile([p['w'] / p['w0'] for p in PC if p.get('me') == 1 and not p['mi']], [5, 50, 95]).round(2), 'moved', np.percentile([abs(p['o']) for p in PC if p.get('me') == 1], [50, 95]).round(2), 'strips', sum(p['m'] > 0 for p in PC))
inc = collections.defaultdict(list)
for i, p in enumerate(PC): inc[p['a']].append((i, 0)); inc[p['b']].append((i, 1))
# ---- 2. crossings: joints of real streets, drawn together where carriageways run side by side
maj = lambda i: not PC[i]['mi'] and PC[i]['w'] >= 5.5
def arms(v): return [(i, e) for i, e in inc[v] if maj(i)]
JN = [v for v in inc if len(arms(v)) >= 3 and not any(PC[i]['tn'] for i, _ in inc[v])]
def out_dir(i, e, r=9):
    p = PC[i]; q = p['g']; t = min(r, q.length); a = q.interpolate(0 if not e else q.length); b = q.interpolate(t if not e else q.length - t); d = np.array([b.x - a.x, b.y - a.y]); return d / max(1e-6, np.hypot(*d))
def merge(v):      # a ramp or a parting of ways, no crossing
    q = [out_dir(*k) for k in arms(v)]
    if any(PC[i]['up'] for i, _ in arms(v)) and len(q) == 3: pass
    elif not any(PC[i]['s']['s'] == 'link' or PC[i]['ow'] for i, _ in arms(v)): return False
    return len(q) == 3 and min(math.degrees(math.acos(max(-1, min(1, float(a @ b))))) for k, a in enumerate(q) for b in q[:k]) < 42
JS = [v for v in JN if not merge(v)]; par = {v: v for v in JS}
def root(v):
    while par[v] != v: par[v] = par[par[v]]; v = par[v]
    return v
js = set(JS)
def between(i):      # a link across the gap between two carriageways of one street
    p = PC[i]; d = p['C'][-1, :2] - p['C'][0, :2]; d = d / max(1e-6, np.hypot(*d)); q = [{PC[j]['s']['name'] for j, f in arms(v) if j != i and PC[j]['ow'] and abs(float(out_dir(j, f) @ d)) < .6} for v in (p['a'], p['b'])]; return bool(q[0] & q[1])
for i, p in enumerate(PC):
    if p['a'] in js and p['b'] in js and maj(i) and (p['L'] < (26 if p['ow'] else 15) or p['L'] < 42 and between(i)): par[root(p['a'])] = root(p['b'])
xy = np.array([PX[v] for v in JS]); hv = np.array([h[v] for v in JS])
for a, b in cKDTree(xy).query_pairs(13):
    if abs(hv[a] - hv[b]) < 1.5: par[root(JS[a])] = root(JS[b])
CL = collections.defaultdict(list)
for v in JS: CL[root(v)].append(v)
inf = load('infrastructure'); A40 = AREA.buffer(40); shapely.prepare(A40); pt = lambda c: np.array([q.coords[0] for q in (r['g'].centroid for r in inf if r['class'] == c) if A40.contains(q)]); SGP = pt('traffic_signals'); CRP = pt('crossing'); say('crossings', len(CL), 'mapped signal heads', len(SGP), 'mapped zebras', len(CRP)); tS = cKDTree(SGP); usedS = np.zeros(len(SGP), bool)
XS = []
for vs in CL.values():
    c = PX[vs].mean(0); inside = set(vs); ap = []; inn = []; hull = shapely.MultiPoint(PX[vs]).convex_hull.buffer(4)
    for v in list(vs):      # short links between two carriageways, whatever they are cut into
        for i, e in inc[v]:
            o = PC[i]['b'] if not e else PC[i]['a']
            if o not in inside and o not in js and len(vs) > 1 and PC[i]['L'] < 30 and hull.contains(Point(PX[o])) and any((PC[j]['b'] if not f else PC[j]['a']) in inside - {v} for j, f in inc[o] if j != i): inside.add(o); vs.append(o)
    for v in vs:
        for i, e in arms(v):
            p = PC[i]; other = p['b'] if not e else p['a']
            if other in inside and p['L'] < 34: inn.append(i); continue
            ap.append((i, e))
    if len(ap) < 3: continue
    near = {k for v in vs for k in tS.query_ball_point(PX[v], 24)}; rk = sorted({(round(math.degrees(math.atan2(*out_dir(i, e))) % 180 / 50), RANK.get(PC[i]['s']['c'], 1)) for i, e in ap}, key=lambda q: -q[1]); sig = len(near) > 0 or len({q[0] for q in rk}) > 1 and sorted((RANK.get(PC[i]['s']['c'], 1) for i, e in ap), reverse=True)[2] >= 3
    usedS[list(near)] = 1; [PC[i].update(inn=1) for i in inn]; XS.append(dict(vs=vs, c=c, y=float(np.mean([h[v] if any(PC[i]['up'] for i, _ in arms(v)) else cell(g, *PX[v]) for v in vs])), ap=ap, inn=set(inn), sig=sig, up=any(PC[i]['up'] for i, _ in ap)))
say('real crossings', len(XS), 'with signals', sum(x['sig'] for x in XS), 'signal heads elsewhere', int((~usedS).sum()))
# where each arm leaves the crossing
strip = lambda i, e, r, k=0.: substring(PC[i]['g'], 0, min(r, PC[i]['L'])).buffer(PC[i]['w'] / 2 + k, cap_style='flat') if not e else substring(PC[i]['g'], max(0, PC[i]['L'] - r), PC[i]['L']).buffer(PC[i]['w'] / 2 + k, cap_style='flat')
T0 = np.zeros((len(PC), 2)); STOP, ZEB, SIG = [], [], []
def along(i, e, t):      # point, outward direction and height t metres out on an arm
    p = PC[i]; L = p['L']; s = t if not e else L - t; s = max(0, min(L, s)); a = p['g'].interpolate(s); b = p['g'].interpolate(min(L, s + .6)); c = p['g'].interpolate(max(0, s - .6)); d = np.array([b.x - c.x, b.y - c.y]); d /= max(1e-6, np.hypot(*d)); return np.array([a.x, a.y]), d if not e else -d, hgt(p, s)
def hgt(p, s):
    C = p['C']; l = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; return float(np.interp(s, l, C[:, 2]))
lanes = lambda p: p['n']
for k, x in enumerate(XS):
    D_ = {q: out_dir(*q, 14) for q in x['ap']}; x['arm'] = []
    for i, e in x['ap']:
        d = D_[(i, e)]; oth = [strip(j, f, 34) for j, f in x['ap'] if (j, f) != (i, e) and abs(float(D_[(j, f)] @ d)) < .88] + [PC[j]['g'].buffer(PC[j]['w'] / 2, cap_style='flat') for j in x['inn'] if PC[j]['L'] > 1 and abs(float((PC[j]['C'][-1, :2] - PC[j]['C'][0, :2]) @ d)) / PC[j]['L'] < .8]; me = strip(i, e, 34); t = 1.
        if oth:
            q = me.intersection(unary_union(oth))
            for r in polys(q): t = max(t, max(PC[i]['g'].project(Point(c)) if not e else PC[i]['L'] - PC[i]['g'].project(Point(c)) for c in r.exterior.coords))
        t = min(t, 26., max(1., PC[i]['L'] * .45 if PC[i]['L'] < 26 else PC[i]['L'] - 12)); x['arm'].append(dict(i=i, e=e, t=t, d=d))
    # two phases: arms along the first street, arms across it
    a0 = max(x['arm'], key=lambda a: (RANK.get(PC[a['i']]['s']['c'], 1), PC[a['i']]['w']))['d']
    for a in x['arm']: a['ph'] = 0 if abs(float(a['d'] @ a0)) > .72 else 1
    if x['sig'] and len({a['ph'] for a in x['arm']}) < 2: x['sig'] = len(x['arm']) > 3
    for a in x['arm']:
        p = PC[a['i']]; inb = not p['ow'] or a['e'] == 1; zeb = (x['sig'] or RANK.get(p['s']['c'], 1) >= 3 or any(PC[b['i']]['w'] > 9 for b in x['arm'])) and p['w'] >= 5.5 and not p['up'] and p['L'] > a['t'] + 7; a['z'] = a['t'] + 1.2 if zeb else None; box_ = x['sig'] and inb and lanes(p) >= 2 and p['L'] > a['t'] + 24 and not p['up']; a['s'] = (a['z'] + 4. if zeb else a['t'] + 1.) + (3.2 if box_ else 0) if inb else None; a['box'] = box_; T0[a['i'], a['e']] = (a['s'] if inb else (a['z'] + 3.6 if zeb else a['t']))
# signals in the middle of a block: a zebra with a light of its own
TP = STRtree([p['g'] for p in PC]); MID = []; rest = [tuple(q) for q in SGP[~usedS]]; done = []
for q in rest + [tuple(c) for c in CRP]:
    lit = len(MID) < 0 or q in rest[:0] or q in set(rest)
    if any(math.dist(q, o) < 26 for o in done) or min((math.dist(q, x['c']) for x in XS), default=99) < 30: continue
    ix = [i for i in TP.query(Point(q).buffer(12), predicate='intersects') if maj(i) and not PC[i]['up'] and not PC[i]['tn'] and PC[i]['L'] > 30]
    if not ix: continue
    i = min(ix, key=lambda i: PC[i]['g'].distance(Point(q))); s = PC[i]['g'].project(Point(q))
    if not T0[i, 0] + 12 < s < PC[i]['L'] - T0[i, 1] - 12: continue
    done.append(q); MID.append((i, s, lit))
say('zebras between crossings', len(MID), 'lit', sum(m[2] for m in MID))
# ---- 3. islands between carriageways
IS_ = []
for i, p in enumerate(PC):
    for sg, gp in p.get('gap', {}).items():
        a, b = T0[i, 0], p['L'] - T0[i, 1]
        if gp <= 0 or b - a < 6: continue
        m = substring(p['g'], a, b); u, v = m.offset_curve(sg * (p['w'] / 2 - .1)), m.offset_curve(sg * (p['w'] / 2 + gp + .15))
        if u.geom_type == v.geom_type == 'LineString' and not u.is_empty and not v.is_empty: IS_.append(Polygon([*u.coords, *list(v.coords)[::-1]]).buffer(0))
LANE = unary_union([p['g'].buffer(p['w'] / 2 + .05, cap_style='flat') for p in PC if not p['up'] and not p['tn']]); ZONE = [shapely.MultiPoint([c + RT(d) * s_ * PC[a['i']]['w'] / 2 for a in x['arm'] for c, d, _ in [along(a['i'], a['e'], a['s'] or (a['z'] or a['t']) + 3.4)] for s_ in (-1, 1)]).convex_hull for x in XS if not x['up']]
ISLES = unary_union(IS_).buffer(.15).difference(unary_union([LANE, *ZONE])).buffer(-.45).buffer(.45, quad_segs=3); ISLES = [p.simplify(.08) for p in polys(ISLES) if p.area > 7]; say('islands', len(ISLES), round(sum(p.area for p in ISLES)), 'm2')
# ---- 3b. paint
LN, DL = [], []      # on the ground: x0 z0 x1 z1 width(cm) colour; on decks with heights
def emit(a, b, w, c, p=None, sa=None, sb=None):
    if p is not None and (p['up'] or p['tn']): DL.append((a[0], hgt(p, sa), a[1], b[0], hgt(p, sb), b[1], w, c))
    else: LN.append((a[0], a[1], b[0], b[1], w, c))
WS = STRtree([p['g'].buffer(p['w'] / 2 - .15, cap_style='flat') for p in PC]); STRIP = WS.geometries; mh = np.array([p['C'][:, 2].mean() for p in PC])
def cutters(i, edge):
    p = PC[i]; o = []
    for j in WS.query(STRIP[i], predicate='intersects'):
        q = PC[j]
        if j == i or abs(q['up'] - p['up']) and not {p['a'], p['b']} & {q['a'], q['b']}: continue
        if p['up'] and abs(mh[j] - mh[i]) > 3.5 and not {p['a'], p['b']} & {q['a'], q['b']}: continue
        if p['tn'] != q['tn']: continue
        c = {p['a'], p['b']} & {q['a'], q['b']}; ang = 0
        if c: v = next(iter(c)); ang = abs(float(out_dir(i, int(p['b'] == v)) @ out_dir(j, int(q['b'] == v))))
        if c and ang > .985 and abs(p['w'] - q['w']) < 3 and not (p['s']['s'] == 'link') != (q['s']['s'] == 'link'): continue
        if q['w'] > p['w'] + .5 or (edge and (not q['mi'] or q['w'] > 4.5)) or p['s']['s'] == 'link' and q['s']['s'] != 'link': o.append(STRIP[j])
    return unary_union(o) if o else None
def stroke(p, t0, t1, off, w, c, on=0, gap=0, cut=None):
    """a line beside the middle of a piece, from t0 to t1, `off` to the right of its direction"""
    if t1 - t0 < 1.2: return
    m = substring(p['g'], t0, t1); q = m if abs(off) < .01 else m.offset_curve(off)
    if cut is not None: q = q.difference(cut)
    for l in lines(q):
        if l.length < .8: continue
        ss = []
        if on:
            t = 0.
            while t < l.length - .8: ss.append(substring(l, t, min(l.length, t + on))); t += on + gap
        else: ss = [l]
        for r in ss:
            C = np.array((r if p['up'] else r.simplify(.06)).coords)
            if p['up'] or p['tn']:
                n_ = max(2, int(r.length // 5) + 2); u = np.linspace(0, r.length, n_); C = np.array([r.interpolate(v).coords[0] for v in u])
            for a, b in zip(C[:-1], C[1:]): emit(a, b, w, c, p, p['g'].project(Point(a)) if p['up'] or p['tn'] else None, p['g'].project(Point(b)) if p['up'] or p['tn'] else None)
def arrow(c, d, kind, p, s):      # painted arrow pointing along d
    n = RT(d); f = lambda u, v: c + d * u + n * v; em = lambda a, b, w: emit(a, b, w, 0, p, s, s)
    if 's' in kind: em(f(-2, 0), f(1.1, 0), 15); [em(f(1.2 + .3 * k, 0), f(1.5 + .3 * k, 0), 75 - 24 * k) for k in range(3)]
    for q, sg in (('l', -1), ('r', 1)):
        if q in kind:
            if 's' not in kind: em(f(-2, 0), f(.5, 0), 15)
            a = f(-.6 if 's' in kind else .45, 0); em(a, a + n * sg * .55, 15); b = a + n * sg * .55; [em(b + n * sg * .2 * k, b + n * sg * (.2 * k + .2), 66 - 22 * k) for k in range(3)]
def zebra(c, d, w, p=None):      # bars along the traffic, 3 m deep, across a street of width w
    n = RT(d)
    for o in np.arange(-w / 2 + .5, w / 2 - .3, .9): LN.append((*(c + n * o), *(c + n * o + d * 3.), 42, 0))
ZB = []
for x in XS:
    for a in x['arm']:
        p = PC[a['i']]; hw = p['w'] / 2
        if a['z']: c, d, _ = along(a['i'], a['e'], a['z']); zebra(c, d, p['w']); ZB.append((c + d * 1.5, d, p['w']))
        if a['s'] and (x['sig'] or RANK.get(p['s']['c'], 1) < max(RANK.get(PC[b['i']]['s']['c'], 1) for b in x['arm'])):
            c, d, y = along(a['i'], a['e'], a['s']); n = RT(-d); l, r = (-hw + .35, hw - .35) if p['ow'] else (.15, hw - .35); emit(c + n * l, c + n * r, 40, 0, p, *(2 * [p['g'].project(Point(c))]))
            if a['box']:      # waiting box for scooters in front of the cars
                e_ = c - d * 3.; LN += [(*(e_ + n * l), *(e_ + n * r), 20, 0), (*(c + n * l), *(e_ + n * l), 15, 0), (*(c + n * r), *(e_ + n * r), 15, 0)]
            k_ = lanes(p); W_ = (r - l - p['m']) / k_
            if k_ >= 2 and p['L'] > a['s'] + 30:
                other = [b for b in x['arm'] if b is not a]; turn = lambda sg: any(float(RT(-d) @ b['d']) * sg > .55 for b in other); go = any(float(b['d'] @ -d) > .6 for b in other)
                for m in range(k_):
                    kd = ('l' if m == 0 and turn(-1) else '') + ('r' if m == k_ - 1 and turn(1) else ''); kd = kd + ('s' if go and not (m == 0 and kd == 'l' and k_ > 2) else ''); kd = kd or 's'
                    for t_ in (9, 30):
                        q, e2, y2 = along(a['i'], a['e'], a['s'] + t_); arrow(q + RT(-e2) * (l + W_ * (m + .5)), -e2, kd, p, p['g'].project(Point(q)))
for i, s, lit in MID:
    c, d, y = along(i, 0, s - 1.5); zebra(c, d, PC[i]['w']); ZB.append((c + d * 1.5, d, PC[i]['w']))
    for sg in (1, -1) if not PC[i]['ow'] else (1,): q = c + d * (1.5 - sg * 2.9); n = RT(d * sg); hw = PC[i]['w'] / 2; l = -hw + .35 if PC[i]['ow'] else .15; LN.append((*(q + n * l), *(q + n * (hw - .35)), 40, 0))
zz_ = unary_union([LineString([c - RT(d) * w / 2, c + RT(d) * w / 2]).buffer(2.6) for c, d, w in ZB]); ZT = STRtree(polys(zz_))
for i, p in enumerate(PC):
    if p.get('inn') or p['w'] < 5.5 or p['s']['s'] in ('parking_aisle', 'driveway', 'alley') or p['mi'] and p['w'] < 7 or p['tn'] and p['L'] < 3: continue
    hw = p['w'] / 2; m_ = p['m']; t0, t1 = T0[i, 0], p['L'] - T0[i, 1]; n_ = lanes(p); big = RANK.get(p['s']['c'], 1) >= 4; cz = [ZT.geometries[k] for k in ZT.query(STRIP[i], predicate='intersects')]; ce = cutters(i, True); cm = cutters(i, False); zc = unary_union(cz) if cz else None; jn = lambda a, b: a if b is None else b if a is None else a.union(b); ce, cm = jn(ce, zc), jn(cm, zc)
    if p['ow']:
        for k in range(1, n_): stroke(p, t0, t1, -hw + .3 + (p['w'] - .6 - m_) * k / n_, 11, 0, 4, 6, cm)
    elif p['w'] > 6.4:
        if big or n_ > 1:
            for o in (-.16, .16): stroke(p, t0, t1, o, 11, 1, cut=cm)
            for k in range(1, n_):
                for sg in (-1, 1): stroke(p, t0, t1, sg * (.16 + (hw - .46 - m_) * k / n_), 11, 0, 4, 6, cm)
        elif p['s']['c'] == 'tertiary': stroke(p, t0, t1, 0, 12, 1, cut=cm)
        else: stroke(p, t0, t1, 0, 11, 1, 4, 6, cm)
    if m_:
        for sg in (1,) if p['ow'] else (1, -1): stroke(p, t0, t1, sg * (hw - .3 - m_), 12, 0, cut=ce)
    if p['w'] > 7 and not m_ or p['up'] or p['s']['s'] == 'link' or p['ow'] and p['w'] > 6:
        if not m_: stroke(p, t0, t1, hw - .45, 14, 0, cut=ce)
        stroke(p, t0, t1, -hw + .45, 14, 1 if p['ow'] and (p['up'] or p['s']['c'] in ('motorway', 'trunk')) else 0, cut=ce)
    if not p['up'] and not p['tn'] and RANK.get(p['s']['c'], 1) >= 2:      # no stopping: red along the kerb beside a crossing
        for e, t in ((0, T0[i, 0]), (1, T0[i, 1])):
            if t <= 0 or p['L'] < t + 14: continue
            a, b = (t, t + 10) if not e else (p['L'] - t - 10, p['L'] - t)
            for sg in (-1, 1): stroke(p, a, b, sg * (hw - .14), 10, 4, cut=ce)
a_ = np.array([q[:4] for q in LN]); ok_ = rd[np.clip((a_[:, 1] + a_[:, 3]) / 2, 0, D - 1).astype(int), np.clip((a_[:, 0] + a_[:, 2]) / 2, 0, W - 1).astype(int)]; LN = [q for q, k in zip(LN, ok_) if k]; say('paint', len(LN), 'on decks', len(DL), 'off the paving', int((~ok_).sum()))
# ---- 4. signals: a mast beside every arm that enters, on the far side where there is room, and lights for people at the zebras
mast = []; GR = []      # crossing, x, z, y, heading the lamps look to, arm length, phase, kind 0 cars 1 people
def spot(c, d, n, lim=7.5):      # nearest cell beside the street that nothing stands on
    for o in np.arange(0, lim, .4):
        for a in (0, .8, -.8, 1.6, -1.6, 2.6, -2.6):
            q = c + n * o + d * a; f = cell(fl, *q)
            if not f & (1 | 4 | 32 | 64): return q
    return None
for k, x in enumerate(XS):
    if not x['sig']: continue
    GR.append(x); gi = len(GR) - 1; x['gi'] = gi; L_ = {}
    for a in x['arm']:
        p = PC[a['i']]; hw = p['w'] / 2; z_ = a['z'] or a['t']
        if a['s'] is not None:
            c, d, y = along(a['i'], a['e'], z_ + 4); f = -d; n = RT(f); opp = [b for b in x['arm'] if float(b['d'] @ f) > .8]; q = None
            if opp and not x['up']: b = min(opp, key=lambda b: abs(float((along(b['i'], b['e'], b['t'])[0] - c) @ n))); pb = PC[b['i']]; ce, de, ye = along(b['i'], b['e'], (b['z'] or b['t']) + 3.9); ho = abs(float((ce - c) @ n)) < hw + 9; q = spot(ce + n * (pb['w'] / 2 + .9), de, n) if ho else None
            far = q is not None
            if q is None: q = spot(c + n * (hw + .9), d, n) if not p['up'] else c + n * (hw + .35)
            if q is None: q = spot(c - n * (hw + .9), d, -n); 
            if q is None: continue
            mast.append((gi, q[0], q[1], y if p['up'] else float(cell(g, *q)), math.atan2(d[1], d[0]), min(6.5, max(3.2, hw * (.95 if p['ow'] else .55))), a['ph'], 0, int(p['up'])))
        if a['z']:
            c, d, y = along(a['i'], a['e'], a['z'] + 1.5)
            for sg in (-1, 1):
                q = spot(c + RT(d) * sg * (hw + .8), d, RT(d) * sg)
                if q is not None and all(math.dist(q, v) > 4 for v in L_.values()): L_[len(L_)] = q; mast.append((gi, q[0], q[1], float(cell(g, *q)), math.atan2(-RT(d)[1] * sg, -RT(d)[0] * sg), 0, a['ph'], 1, 0))
for i, s, lit in MID:
    if not lit: continue
    GR.append(dict(c=np.array(along(i, 0, s)[0]), arm=[dict(i=i, e=e, t=0, s=s2, ph=0, z=None, mid=1) for e, s2 in ((0, None), (1, None))], mid=(i, s), y=0)); gi = len(GR) - 1; p = PC[i]; c, d, y = along(i, 0, s)
    for sg in (1, -1) if not p['ow'] else (1,): f = d * sg; n = RT(f); q = spot(c + f * 3 + n * (p['w'] / 2 + .9), f, n); q is not None and mast.append((gi, q[0], q[1], float(cell(g, *q)), math.atan2(-f[1], -f[0]), min(5, p['w'] * .4), 0, 0, 0))
    for sg in (-1, 1): q = spot(c - d * 1.9 + RT(d) * sg * (p['w'] / 2 + .8), d, RT(d) * sg); q is not None and mast.append((gi, q[0], q[1], float(cell(g, *q)), math.atan2(-RT(d)[1] * sg, -RT(d)[0] * sg), 0, 1, 1, 0))      # people walk in the other phase
no = [x['gi'] for x in XS if x.get('sig') and sum(1 for a in x['arm'] if a['s'] is not None) > sum(1 for m in mast if m[0] == x['gi'] and m[7] == 0)]; say('signal groups', len(GR), 'masts', sum(m[7] == 0 for m in mast), 'lights for people', sum(m[7] == 1 for m in mast), 'groups missing a mast', len(no))
# ---- 5. public things the map marks
TH = []; KEEP = {'bus_stop': 0, 'bicycle_rental': 1, 'fire_hydrant': 2, 'post_box': 3, 'drinking_water': 4, 'vending_machine': 5, 'toilets': 6, 'information': 7, 'bench': 8, 'atm': 9, 'recycling': 10, 'power_tower': 11, 'motorcycle_parking': 12, 'bicycle_parking': 13, 'flagpole': 14, 'viewpoint': 15}; seen = collections.defaultdict(list); RP = STRtree([p['g'] for p in PC if not p['up'] and not p['tn']]); RQ = [p for p in PC if not p['up'] and not p['tn']]; CLEAN = lambda n: re.sub(r'\(.*?\)|（.*?）', '', n or '').strip()
for r in inf:
    k = KEEP.get(r['class']); c = r['g'].centroid
    if k is None or not AREA.contains(c) or COAST.contains(c): continue
    q = np.array([c.x, c.y])
    if any(math.dist(q, o) < (18 if k == 0 else 6) for o in seen[k]): continue
    j = RP.nearest(c); p = RQ[j]; s = p['g'].project(c); m = p['g'].interpolate(s); a = p['g'].interpolate(max(0, s - .5)); b = p['g'].interpolate(min(p['L'], s + .5)); d = np.array([b.x - a.x, b.y - a.y]); d /= max(1e-6, np.hypot(*d)); n = RT(d); sg = 1 if float((q - [m.x, m.y]) @ n) >= 0 else -1; dist = math.dist(q, (m.x, m.y))
    if k not in (11, 15) and dist < 30 and (cell(fl, *q) & 1 or k in (0, 1) and dist < 14): q = spot(np.array([m.x, m.y]) + n * sg * (p['w'] / 2 + .8), d, n * sg); 
    if q is None or cell(fl, *q) & (4 | 1 | 32): continue
    seen[k].append(q); TH.append((k, float(q[0]), float(q[1]), float(cell(g, *q)), math.atan2(-n[1] * sg, -n[0] * sg), CLEAN(r['name']) if k in (0, 1, 7, 15) else ''))
say('things', collections.Counter(t[0] for t in TH))
# ---- 6. the graph for the page
nid = {}; ND = []
def nd_(v, c):
    if v not in nid: nid[v] = len(ND); ND.append(c)
    return nid[v]
names = []; ni = {}
def nm(n):
    n = CLEAN(n)
    if not n: return 65535
    if n not in ni: ni[n] = len(names); names.append(n)
    return ni[n]
CLS = {'motorway': 0, 'trunk': 1, 'primary': 2, 'secondary': 2, 'tertiary': 3, 'residential': 4, 'unclassified': 4, 'living_street': 4, 'service': 5, 'unknown': 6, 'track': 6}; ED = []; eid = [[] for _ in PC]
for i, p in enumerate(PC):
    C = p['C']; pr = nd_(p['a'], C[0]); c = CLS.get(p['s']['c'], 5); c = 7 if p['s']['s'] == 'parking_aisle' else 5 if p['s']['s'] in ('alley', 'driveway') else c; f = int(p['ow']) | int(p['up']) << 1 | int(p['tn']) << 2 | int(p['s']['s'] == 'link') << 3
    for k in range(1, len(C)): q = nd_(p['b'] if k == len(C) - 1 else (i, k), C[k]); ED.append((pr, q, int(round(p['w'] * 10)), f, c, nm(p['s']['name']), p['n'], int(round(p['m'] * 10)))); eid[i].append(len(ED) - 1); pr = q
say('graph', len(ND), len(ED), 'names', len(names))
SG = []      # for every group: centre, height, seed, arms (edge that enters, metres before its end where cars stop, phase)
for x in GR:
    A = []
    for a in x['arm']:
        i, e = a['i'], a['e']; p = PC[i]
        if 'mid' in x: s0 = x['mid'][1]; t = (p['L'] - s0 if e else s0) + 2.9; A.append((eid[i][-1] if e else eid[i][0], round(t, 1), 0, e)) if not (p['ow'] and not e) else None
        elif a['s'] is not None: A.append((eid[i][-1] if e else eid[i][0], round(a['s'], 1), a['ph'], e))
    SG.append((round(float(x['c'][0]), 1), round(float(x['c'][1]), 1), A, int('mid' in x)))
bd = lambda a, t: np.asarray(a).astype(t).tobytes(); n_ = np.array(ND); e_ = np.array(ED); dl = lambda a: np.diff(np.round(a).astype('i4'), prepend=0).astype('<i4').tobytes()
raw = dl(n_[:, 0] * 10) + dl(n_[:, 1] * 10) + bd(np.round(n_[:, 2] * 50), '<i2') + b'\0' * (len(n_) % 2 * 2) + dl(e_[:, 0]) + dl(e_[:, 1]) + bd(e_[:, 2], 'u1') + bd(e_[:, 3], 'u1') + bd(e_[:, 4], 'u1') + bd(e_[:, 6], 'u1') + bd(e_[:, 7], 'u1') + b'\0' * (-5 * len(e_) % 2) + bd(e_[:, 5], '<u2')
z = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode(); json.dump([dict(src='© OpenStreetMap contributors (ODbL), Overture Maps 2026-12', n=len(n_), e=len(e_), names=names, sg=[[a, b, *[v for q in c for v in q]] + ([-1] if m else []) for a, b, c, m in SG]), *[z[i:i + (1 << 20)] for i in range(0, len(z), 1 << 20)]], open('../web/streets.json', 'w'), ensure_ascii=False, separators=(',', ':')); say('streets.json', os.path.getsize('../web/streets.json'))
pickle.dump(dict(LN=LN, DL=DL, mast=mast, things=TH, zebra=[(tuple(c), tuple(d), w) for c, d, w in ZB], zz=zz_, isles=ISLES, PC=[dict(n=p['n'], m=p['m'], g=p['g'], C=p['C'], w=p['w'], up=p['up'], tn=p['tn'], ow=p['ow'], c=p['s']['c'], s=p['s']['s'], name=p['s']['name'], mi=p['mi']) for p in PC], X=[dict(c=x['c'], sig=x['sig'], t=[(a['i'], a['e'], a['t'], a['s'], a['z']) for a in x['arm']]) for x in XS]), open(f'{GEO}/streets.pkl', 'wb')); say('END')
