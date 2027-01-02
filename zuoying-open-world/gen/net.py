"""The road and rail network of both districts as lines with heights: streets on the ground, viaducts, ramps, river bridges, underpasses, high-speed rail, metro.
Every crossing of two levels is checked for clearance and every joint for a step. Writes net.pkl."""
from common import *
import heapq, collections, math, sys
from scipy.spatial import cKDTree
say = lambda *a: print(*a, flush=True)
WD = {'trunk': 11, 'motorway': 14.5, 'primary': 9.5, 'secondary': 9, 'tertiary': 9.5, 'residential': 7, 'living_street': 6, 'unclassified': 7, 'service': 4.6, 'unknown': 4, 'track': 3.6, 'footway': 2.4, 'pedestrian': 4, 'path': 1.6, 'steps': 2.4, 'cycleway': 3}
SUB = {'alley': 3.4, 'driveway': 3.6, 'parking_aisle': 5.4, 'sidewalk': 2, 'crosswalk': 3}
FOOT = {'footway', 'path', 'steps', 'pedestrian', 'cycleway'}
DROP = {'高雄市區監理所內道路', '北峰碉堡隧道', '高雄支線北側匝道引道'}
UNDER = {'大中地下道', '慈雲寺旁機車地下道', '惠民機車地下道', '機車專用道(往橋頭/後勁方向)', '機車專用道(往楠梓、燕巢方向)'}
# places where the drawn level is a slip of the pen or a bridge the bank road meets on the level: (name, class or None for any, x, z, radius, new level; None drops the piece)
FIX = [('大中一路', None, 7300, 8950, 400, 0), ('益群橋', None, 4535, 3510, 80, 0), ('德惠路', None, 5245, 3078, 90, 0), (None, 'unknown', 5120, 8248, 60, None), (None, 'unclassified', 7198, 2583, 30, None), (None, 'service', 5162, 8324, 12, 0), (None, 'steps', 7353, 3712, 30, None)]
GRADE = {'motorway': .045, 'trunk': .055, 'primary': .06, 'secondary': .065, 'tertiary': .07}
def oneway(r):
    for q in r['access_restrictions'] or []:
        w = q.get('when') or {}
        if q.get('access_type') == 'denied' and w.get('heading') and not w.get('using') and not w.get('mode') and not w.get('vehicle') and not w.get('during'): return 1 if w['heading'] == 'backward' else -1
    return 0
def level(r, t):
    for q in r['level_rules'] or []:
        b = q['between'] or [0, 1]
        if b[0] - 1e-6 <= t <= b[1] + 1e-6: return q['value'] or 0
    return 0
def flags(r, key, t):
    o = set()
    for q in r[key] or []:
        b = q['between'] or [0, 1]
        if b[0] - 1e-6 <= t <= b[1] + 1e-6: o |= set(q['values'] or [])
    return o
def segments(MIL):
    """segments cut at their connectors, with level, one-way sense and width"""
    S = []; mb = MIL.buffer(-4); shapely.prepare(mb)
    for r in load('segment'):
        g = r['g']
        if r['subtype'] not in ('road', 'rail') or g.geom_type != 'LineString' or g.length < .5 or not AREA.intersects(g) or r['name'] in DROP: continue
        if r['subtype'] == 'road' and mb.intersects(g) and g.intersection(mb).length > min(30, .3 * g.length): continue      # nothing inside closed land is drawn
        rail = r['subtype'] == 'rail'; fk = 'rail_flags' if rail else 'road_flags'
        if any('is_abandoned' in (q['values'] or []) or 'is_disused' in (q['values'] or []) for q in r[fk] or []): continue
        c, s = r['class'], r['subclass']; ow = 0 if rail else oneway(r); w = 3.2 if rail else SUB.get(s) or WD.get(c, 4)
        if s == 'link': w = 7 if c in ('motorway', 'trunk', 'primary') else 6.5
        elif c in ('primary', 'secondary') and not ow: w = 15
        elif c == 'tertiary' and ow: w = 7.5
        elif c in ('residential', 'unclassified') and ow: w = 5.6
        elif c == 'trunk' and not ow: w = 18
        L = g.length; cut = sorted({(max(0, min(1, q['at'])), q['connector_id']) for q in r['connectors'] or []})
        if not cut or cut[0][0] > 1e-6: cut = [(0., r['id'] + 'a')] + cut
        if cut[-1][0] < 1 - 1e-6: cut = cut + [(1., r['id'] + 'b')]
        tc = [t for t, _ in cut] + [b for q in r['level_rules'] or [] for b in (q['between'] or [])]
        P = [(shapely.line_locate_point(g, Point(p)) / L, None, p) for p in g.simplify(.3).coords]; P += [(t, None, (g.interpolate(t, normalized=True).x, g.interpolate(t, normalized=True).y)) for t in tc[len(cut):]]
        P = [p for p in P if all(abs(p[0] - t) * L > .4 for t, _ in cut)]; pts = sorted(P + [(t, i, (g.interpolate(t, normalized=True).x, g.interpolate(t, normalized=True).y)) for t, i in cut], key=lambda p: p[0])
        q = [pts[0]]
        for p in pts[1:]:
            if p[1] or (p[0] - q[-1][0]) * L > .3: q.append(p)
        pts = q; lv = [level(r, (a[0] + b[0]) / 2) for a, b in zip(pts[:-1], pts[1:])]; fl = [flags(r, fk, (a[0] + b[0]) / 2) for a, b in zip(pts[:-1], pts[1:])]
        for n_, cc, x, z, rr, v in FIX:
            if r['name'] == n_ and cc in (None, c) and (any(lv) or v is None) and g.distance(Point(x, z)) < rr: lv = [None] if v is None else [(v if l_ > 0 else l_) for l_ in lv]
        if None in lv: continue
        S.append(dict(id=r['id'], name=r['name'], c=c, s=s, w=w, w0=w, ow=ow, pts=pts, lv=lv, br=['is_bridge' in f for f in fl], tu=['is_tunnel' in f for f in fl], foot=not rail and c in FOOT, rail=rail, g=g))
    return S
def solve(S, ground, MIL, water):
    """heights: samples every few metres, the lowest profile that clears everything below it, no steeper than its class allows"""
    PX, IX, E, SG = [], {}, [], []      # sample points, node ids, edges (a, b, length, grade), segment of a sample
    def nid(k, p, s):
        if k not in IX: IX[k] = len(PX); PX.append(p); SG.append(s)
        return IX[k]
    chains = []
    for i, s in enumerate(S):
        if s['s'] in ('sidewalk', 'crosswalk'): continue
        ch = []; P = s['pts']
        for j in range(len(P) - 1):
            a, b = np.array(P[j][2]), np.array(P[j + 1][2]); l = float(np.hypot(*(b - a))); n = max(1, int(round(l / 4)))
            if not ch: ch.append(nid(P[j][1] or (i, j, 0), tuple(a), i))
            for k in range(1, n + 1):
                q = nid(P[j + 1][1] or (i, j + 1, 0), tuple(b), i) if k == n else nid((i, j, k), tuple(a + (b - a) * k / n), i)
                if q != ch[-1]: E.append((ch[-1], q, max(l / n, .05), i, j)); ch.append(q)
        chains.append((i, ch))
    PX = np.array(PX); EA, EB, EL, ES, EJ = map(np.array, zip(*E)); N = len(PX); say('samples', N, 'edges', len(EA))
    lvE = np.array([S[i]['lv'][j] for i, j in zip(ES, EJ)]); rail = np.array([S[i]['rail'] for i in ES]); foot = np.array([S[i]['foot'] for i in ES]); cls = [S[i]['c'] for i in ES]
    gr = np.array([.030 if S[i]['rail'] and S[i]['c'] == 'standard_gauge' else .035 if S[i]['rail'] else .5 if S[i]['c'] == 'steps' else .16 if S[i]['foot'] else .065 if S[i]['s'] == 'link' else GRADE.get(S[i]['c'], .085) for i in ES])
    adj = collections.defaultdict(list)
    for e, (a, b) in enumerate(zip(EA, EB)): adj[a].append((b, e)); adj[b].append((a, e))
    g0 = ground(PX); g0 = np.maximum(g0, 0); tu_ = rail & (lvE < 0); g0[EA[tu_]] = g0[EB[tu_]] = 0      # tunnels run under the hill
    # ---- streets on the ground: smooth, then held
    hs = g0.copy(); gg = np.array([.45 if f else .05 if c in ('motorway', 'trunk', 'primary', 'secondary') else .09 if c == 'tertiary' else .16 for f, c in zip(foot, cls)]); gg[rail] = .03; dg = np.maximum(1, np.bincount(EA, minlength=N) + np.bincount(EB, minlength=N)); hill = g0 > .05
    for it in range(1500):
        d = hs[EB] - hs[EA]; ex = np.sign(d) * np.maximum(0, np.abs(d) - gg * EL) * .5; mv = (np.bincount(EA, ex, N) - np.bincount(EB, ex, N)) / np.sqrt(dg) * 1.1
        if it % 8 == 0 and it < 1100: av = (np.bincount(EA, hs[EB], N) + np.bincount(EB, hs[EA], N)) / dg; mv = mv + (av - hs) * .35 + (g0 - hs) * .06
        hs += mv
    hs[~hill & (np.abs(hs) < .05)] = 0; hs = np.maximum(hs, 0); d = np.abs(hs[EB] - hs[EA]) / EL; say('street grades', np.percentile(d[~foot], [50, 90, 99, 100]).round(3), 'moved', np.percentile(np.abs(hs - g0), [50, 95, 100]).round(1))
    # ---- which samples may rise: everything drawn above the ground, and the way up to it
    up = lvE > 0; isup = np.zeros(N, bool); isup[EA[up]] = 1; isup[EB[up]] = 1; grd = np.zeros(N, bool); grd[EA[lvE == 0]] = 1; grd[EB[lvE == 0]] = 1
    top = np.zeros(N, int); np.maximum.at(top, EA, lvE); np.maximum.at(top, EB, lvE); low = np.full(N, 9); np.minimum.at(low, EA, lvE); np.minimum.at(low, EB, lvE)
    return dict(PX=PX, EA=EA, EB=EB, EL=EL, ES=ES, EJ=EJ, lvE=lvE, rail=rail, foot=foot, gr=gr, adj=adj, hs=hs, g0=g0, chains=chains, IX=IX, isup=isup, grd=grd, top=top, low=low, SG=np.array(SG))
def trace(par, i, n=40):
    o = []
    while i in par and len(o) < n: o.append(par[i]); i = par[i][1]
    return o
def raise_all(Q, lb, gaps, fixed, gr):
    """smallest heights >= lb that keep every grade and every clearance; returns heights and the places where a held street would have to move"""
    N = len(lb); h = lb.copy(); adj = Q['adj']; EL = Q['EL']; over = collections.defaultdict(list); bad = {}
    for u, l, g in gaps: over[l].append((u, g))
    hq = [(-h[i], i) for i in range(N) if h[i] > 0 and not fixed[i] or i in over]; heapq.heapify(hq)
    par = {}
    def lift(j, v, why):
        if v <= h[j] + 1e-4: return
        par[j] = why
        if fixed[j]:
            if v - h[j] > bad.get(j, (0,))[0]: bad[j] = (v - h[j], why)
            return
        h[j] = v; heapq.heappush(hq, (-v, j))
    n = 0
    while hq:
        v, i = heapq.heappop(hq)
        if -v < h[i] - 1e-6: continue
        n += 1
        if -v > lb[i] + 34:      # two statements that contradict each other: give up the weaker one of the loop
            tr = trace(par, i, 400); return None, tr
        for j, e in adj[i]: lift(j, h[i] - gr[e] * EL[e], ('e', i))
        for j, l, g in Q['tie'][i]: lift(j, h[i] - .004 - g * l, ('t', i))
        for u, g in over[i]: lift(u, h[i] + g, ('x', i))
    return h, bad
def crossings(Q, S, lenS):
    """pairs of samples where a higher line passes over a lower one"""
    PX, EA, EB, lvE, rail, foot, ES = [Q[k] for k in ('PX', 'EA', 'EB', 'lvE', 'rail', 'foot', 'ES')]
    ln = shapely.linestrings(np.stack([PX[EA], PX[EB]], 1)); T = shapely.STRtree(ln); up = np.nonzero(lvE > 0)[0]; a, b = T.query(ln[up], predicate='crosses'); a = up[a]; k = lvE[a] > lvE[b]; a, b = a[k], b[k]; gaps = []
    for p, q in zip(a, b):
        u_, v_ = PX[EB[p]] - PX[EA[p]], PX[EB[q]] - PX[EA[q]]
        if abs(u_ @ v_) > .965 * np.hypot(*u_) * np.hypot(*v_) and not rail[p] and not rail[q]: continue      # lanes weaving into each other
        if lvE[q] < 0 and (rail[q] or S[ES[q]]['name'] in UNDER): continue      # really below the ground
        if foot[q] and lenS[p] < 150: continue      # a footpath along the bank goes down under a short bridge
        g = clear(rail[p], foot[p], rail[q], foot[q], S[ES[q]]['c'])
        for u in (EA[p], EB[p]):
            for l in (EA[q], EB[q]): gaps.append((u, l, g))
    return gaps, (a, b)
def clear(ru, fu, rl, fl, c):
    """from surface to surface: free height over the lower line plus the depth of the upper deck"""
    return (3.2 if fl else 6.6 if rl and c == 'standard_gauge' else 5.6 if rl else 4.9) + (1.9 if ru else .5 if fu else 1.5)
def near_net(Q, src, lim):
    d = {src: 0.}; hq = [(0., src)]
    while hq:
        v, i = heapq.heappop(hq)
        if v > d[i]: continue
        for j, e in Q['adj'][i]:
            w = v + Q['EL'][e]
            if w < lim and w < d.get(j, 1e9) and not Q['foot'][e]: d[j] = w; heapq.heappush(hq, (w, j))
    return d
if __name__ == '__main__':
    from s1_ground import heights
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    MIL = pickle.load(open(f'{GEO}/mil.pkl', 'rb')); cf = f'{GEO}/netA.pkl'
    if '--again' in sys.argv and os.path.exists(cf): S, Q = pickle.load(open(cf, 'rb'))
    else: S = segments(MIL); say('segments', len(S)); Q = solve(S, heights(), MIL, None); pickle.dump((S, Q), open(cf, 'wb'))
    PX, EA, EB, EL, ES, lvE, rail, foot, hs, adj, gr = [Q[k] for k in ('PX', 'EA', 'EB', 'EL', 'ES', 'lvE', 'rail', 'foot', 'hs', 'adj', 'gr')]; N = len(PX); W_ = np.array([s['w'] for s in S]); hw = np.zeros(N); np.maximum.at(hw, EA, W_[ES] / 2); np.maximum.at(hw, EB, W_[ES] / 2)
    gr = Q['gr'] = np.maximum(gr, np.abs(hs[EA] - hs[EB]) / EL * 1.02 + .002)      # never stricter than the street as it lies
    isup = Q['isup']; top = Q['top']
    # ---- how high each elevated stretch runs when nothing makes it climb
    up = np.nonzero(lvE > 0)[0]; n_, lab = connected_components(coo_matrix((np.ones(len(up)), (EA[up], EB[up])), shape=(N, N)), directed=False); len_ = np.bincount(lab[EA[up]], EL[up], n_); gaps, (ga, gb) = crossings(Q, S, len_[lab[EA]]); say('crossings', len(ga), 'gaps', len(gaps)); ngap = np.zeros(n_)
    for u, l, g in gaps: ngap[lab[u]] += 1
    isr = np.zeros(N, bool); isr[EA[rail]] = 1; isr[EB[rail]] = 1; isf = np.zeros(N, bool); nf = np.zeros(N, bool); isf[EA[foot]] = isf[EB[foot]] = 1; nf[EA[~foot]] = nf[EB[~foot]] = 1; isf &= ~nf
    base = np.zeros(N); L_ = len_[lab]; G_ = ngap[lab] > 0
    base[isup] = np.where(isr[isup], np.where(L_[isup] > 300, 10., 0), np.where(isf[isup], 0, np.where(G_[isup], np.where(L_[isup] > 250, 7.2, 0), np.clip(L_[isup] / 90, .4, 3.2))))
    # ---- who may move: elevated lines, motorways, ramps, and streets on their way up to the next junction
    c_ = [S[i]['c'] for i in ES]; deg = np.zeros(N, int); drv = ~foot & ~rail; np.add.at(deg, EA[drv], 1); np.add.at(deg, EB[drv], 1)
    hwy = np.array([c in ('motorway', 'trunk') or S[i]['s'] == 'link' for c, i in zip(c_, ES)]); ord_ = np.zeros(N, bool); ord_[EA[~hwy & (lvE <= 0) & ~foot & ~rail]] = 1; ord_[EB[~hwy & (lvE <= 0) & ~foot & ~rail]] = 1
    isup &= ~(isf & (hs > .8) & (PX[:, 0] > 5000)); free = isup | isr;      # paths on the hills follow the hill
    hn = np.zeros(N, bool); hn[EA[hwy]] = 1; hn[EB[hwy]] = 1; free |= hn & ~ord_
    d = {i: 0. for i in np.nonzero(isup & ~isf)[0]}; hq = [(0., i) for i in d]; heapq.heapify(hq)
    while hq:
        v, i = heapq.heappop(hq)
        if v > d[i] or v > 0 and deg[i] > 2: continue
        free[i] = 1
        for j, e in adj[i]:
            if lvE[e] == 0 and not foot[e] and not rail[e] and v + EL[e] < 170 and v + EL[e] < d.get(j, 1e9): d[j] = v + EL[e]; heapq.heappush(hq, (d[j], j))
    below = np.zeros(N, bool); below[EA[rail & (lvE < 0)]] = 1; below[EB[rail & (lvE < 0)]] = 1; below &= ~isup; 
    pd_ = np.full(N, 1e9); src = np.nonzero(isup & isr)[0]; pd_[src] = 0; hq = [(0., i) for i in src]; heapq.heapify(hq)      # the metro climbs out of its tunnel over the last few hundred metres
    while hq:
        v, i = heapq.heappop(hq)
        if v > pd_[i]: continue
        for j, e in adj[i]:
            if rail[e] and v + EL[e] < min(pd_[j], 420): pd_[j] = v + EL[e]; heapq.heappush(hq, (pd_[j], j))
    below &= pd_ > 400; free &= ~below; fixed = ~free; say('free samples', free.sum())
    # ---- neighbours on one deck
    fi = np.nonzero(free & ~isf)[0]; T_ = cKDTree(PX[fi]); tie = collections.defaultdict(list); nt = ns = 0; stk = []; seg = Q['SG']
    for i in np.nonzero((isup | hn) & ~isf & free)[0]:
        c = [fi[k] for k in T_.query_ball_point(PX[i], 2 * hw[i] + 9) if fi[k] > i and seg[fi[k]] != seg[i]]; c = [j for j in c if np.hypot(*(PX[i] - PX[j])) < hw[i] + hw[j] + 1.2]
        if not c: continue
        nn = near_net(Q, i, 130)
        for j in c:
            l = float(np.hypot(*(PX[i] - PX[j]))); same = isr[i] == isr[j] and (top[i] == top[j] or S[seg[i]]['s'] != 'link' and S[seg[j]]['s'] != 'link' and S[seg[i]]['name'] and S[seg[i]]['name'] == S[seg[j]]['name'])      # two carriageways of one road run on one deck whatever level is written
            if j in nn or same: q_ = .02 if j in nn else .22; tie[i].append((j, l, q_)); tie[j].append((i, l, q_)); nt += 1
            elif l < hw[i] + hw[j] - 1.5 and top[i] != top[j]:
                stk.append((i, j, l)) if l < .75 * (hw[i] + hw[j]) else None
    pair = {(min(seg[i], seg[j]), max(seg[i], seg[j])) for i in tie for j, *_ in tie[i]}
    for i, j, l in stk:      # lines really lying over each other; two that share a deck a few metres on do not
        if top[i] < top[j]: i, j = j, i
        t1 = {k for k, *_ in tie[i]} | {i}; t2 = {k for k, *_ in tie[j]} | {j}
        if t1 & t2 or any(k2 in t2 for k in t1 for k2, *_ in tie[k]) or (min(seg[i], seg[j]), max(seg[i], seg[j])) in pair: continue
        gaps.append((i, j, clear(isr[i], 0, isr[j], 0, S[seg[j]]['c']))); ns += 1
    nn_ = {}; n0 = len(gaps) - ns; cg = []
    for u, l, g in gaps[:n0]:      # two lines that cross a little before they join are one surface
        if u not in nn_: nn_[u] = near_net(Q, u, 110)
        if l not in nn_[u]: cg.append((u, l, g))
    say('crossings at a merge', n0 - len(cg)); gaps = cg + gaps[n0:]; cr = {(u, l) for u, l, _ in cg}
    for u, l, _ in cg: tie[u] = [q for q in tie[u] if q[0] != l]; tie[l] = [q for q in tie[l] if q[0] != u]
    Q['tie'] = tie; say('side ties', nt, 'stacked samples', ns)
    # ---- the base profile comes down to the ground no steeper than the class allows
    gd = np.where(fixed, hs, np.maximum(hs, 0)); lb = gd.copy(); dist = np.full(N, 1e9); src = np.nonzero((Q['grd'] | fixed) & isup | (isup & ord_))[0]; dist[src] = 0; hq = [(0., i) for i in src]; heapq.heapify(hq)
    while hq:
        v, i = heapq.heappop(hq)
        if v > dist[i]: continue
        for j, e in adj[i]:
            if lvE[e] > 0 and v + gr[e] * EL[e] < dist[j]: dist[j] = v + gr[e] * EL[e]; heapq.heappush(hq, (dist[j], j))
    lb = np.maximum(lb, gd + np.minimum(base, dist * .92) * isup)
    ng = len(gaps) - ns; weak = set(range(ng, len(gaps))); drop = collections.Counter()
    while True:
        h, bad = raise_all(Q, lb, gaps, fixed, gr); 
        if h is not None: break
        pr = {(bad[k][1], bad[k - 1][1] if k else None) for k in range(len(bad)) if bad[k][0] == 'x'}; w_ = [k for k in range(ng, len(gaps)) if (gaps[k][1], gaps[k][0]) in pr]
        nl = drop['loops'] = drop['loops'] + 1; nl < 9 and say('loop', len(w_), [(q[0], int(PX[q[1]][0]), int(PX[q[1]][1]), S[seg[q[1]]]['name'], int(top[q[1]])) for q in bad[:7]])
        if w_:
            for k in w_[::-1]: drop[(S[seg[gaps[k][0]]]['name'], S[seg[gaps[k][1]]]['name'])] += 1; del gaps[k]
        else:
            for k in range(1, len(bad)):
                if bad[k][0] == 't': i, j = bad[k][1], bad[k - 1][1]; tie[i] = [q for q in tie[i] if q[0] != j]; tie[j] = [q for q in tie[j] if q[0] != i]; drop['tie ' + str(PX[i].round())] += 1
            if not any(q[0] == 't' for q in bad): say('loop of crossings only', [(q[0], PX[q[1]].round()) for q in bad[:12]]); break
    say('given up', len(drop), list(drop.items())[:20]); say('highest', h.max().round(1), 'street samples that would have to move', len(bad))
    # ---- where a street leaves too little room the end of the bridge is steeper
    g2 = np.array([.05 if r else .75 if c == 'steps' else .3 if f else .12 for r, f, c in zip(rail, foot, c_)]); g2 = np.maximum(g2, gr); ub = np.where(fixed, hs, 1e9); hq = [(ub[i], i) for i in np.nonzero(fixed)[0] if any(free[j] for j, _ in adj[i])]; heapq.heapify(hq)
    while hq:
        v, i = heapq.heappop(hq)
        if v > ub[i]: continue
        for j, e in adj[i]:
            if v + g2[e] * EL[e] < ub[j]: ub[j] = v + g2[e] * EL[e]; heapq.heappush(hq, (ub[j], j))
    low_ = h > ub + .01; h = np.minimum(h, ub); say('samples brought down', low_.sum())
    # ---- round the kinks: every sample moves towards its neighbours as far as clearance, grade and the street ends allow
    mv_ = free & (h > hs + .02); lo = np.maximum(hs, np.where(isup & ~fixed, 0, hs)); dg = np.maximum(1, np.bincount(EA, minlength=N) + np.bincount(EB, minlength=N)); ov = np.array([(u, l, g) for u, l, g in gaps]); ou, ol = ov[:, 0].astype(int), ov[:, 1].astype(int); need = np.minimum(ov[:, 2], h[ou] - h[ol]); ti = np.array([(i, j) for i in tie for j, _, q_ in tie[i] if i < j and q_ < .1]); td = np.maximum(1, np.bincount(ti[:, 0], minlength=N) + np.bincount(ti[:, 1], minlength=N))
    for it in range(700):
        a_ = (np.bincount(EA, h[EB], N) + np.bincount(EB, h[EA], N)) / dg; d = np.where(mv_ & (dg > 1), (a_ - h) * .5, 0); h = h + d
        d = h[ti[:, 1]] - h[ti[:, 0]]; m = (np.bincount(ti[:, 0], d, N) - np.bincount(ti[:, 1], d, N)) / td * .5; h = h + np.where(mv_, m, 0)
        s_ = h[ol] + need - h[ou]; k = s_ > 0; up_ = np.zeros(N); np.maximum.at(up_, ou[k], s_[k]); h = h + np.where(mv_, up_, 0); h = np.maximum(h, lo); h[~mv_] = np.where(fixed, hs, h)[~mv_]
    # a hump left by the smoothing: the lower side comes up until the slope is one a car can drive
    g3 = np.where(rail, .035, np.where(foot, 2., .085)); g3 = np.maximum(g3, gr); hq = [(-h[i], i) for i in np.nonzero(mv_)[0]]; heapq.heapify(hq)
    while hq:
        v, i = heapq.heappop(hq)
        if -v < h[i] - 1e-9: continue
        for j, e in adj[i]:
            w = min(-v - g3[e] * EL[e], ub[j])
            if mv_[j] and w > h[j] + 1e-6: h[j] = w; heapq.heappush(hq, (-w, j))
    al = np.abs(h[EB] - h[EA]) / EL; hi_ = (lvE > 0) | (h[EA] > hs[EA] + .05); say('grades on ramps and decks', {k: np.percentile(al[hi_ & m_], [50, 90, 99, 100]).round(3).tolist() for k, m_ in (('road', ~foot & ~rail), ('rail', rail), ('foot', foot))})
    # ---- the check: free height at every crossing, a step at any joint, a slope nobody could drive
    sh = [(round(float(g - (h[u] - h[l])), 1), u, l) for u, l, g in gaps if h[u] - h[l] < g - .4]; sh.sort(reverse=True); seen = []
    for v, u, l in sh:
        if all(np.hypot(*(PX[u] - PX[k])) > 40 for k in seen): seen.append(u); say('  low', v, 'left', round(float(h[u] - h[l]), 1), PX[u].round(), S[seg[u]]['name'], S[seg[u]]['c'], 'over', S[seg[l]]['name'], S[seg[l]]['c'])
    seen = []
    for e in np.argsort(-al):
        if al[e] < (.06 if rail[e] else .125) or foot[e]: continue
        if hi_[e] and all(np.hypot(*(PX[EA[e]] - PX[k])) > 40 for k in seen): seen.append(EA[e]); say('  steep', round(float(al[e]), 3), PX[EA[e]].round(), S[ES[e]]['name'], S[ES[e]]['c'])
    bad = low_
    pickle.dump(dict(S=S, Q=Q, gaps=gaps, hw=hw, h=h, fixed=fixed, isr=isr, isf=isf, hs=hs, bad=bad), open(f'{GEO}/net0.pkl', 'wb'))
