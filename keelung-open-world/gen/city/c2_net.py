"""All roads, paths and railways of the city as one network of 5 m samples with heights: slopes, bridge clearances and tunnel floors solved together.

-> arr/net.pkl: segs, pieces, nodes, samples (x, z, h above the quay), edges"""
import collections, sys, time
from multiprocessing import Pool
from scipy import ndimage as nd
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.linalg import splu, cg
from scipy.spatial import cKDTree
from src import *
t0 = time.time(); say = lambda *a: print(round(time.time() - t0), *a, flush=True)
WD = {'trunk': 8.5, 'motorway': 8, 'primary': 9.5, 'secondary': 9, 'tertiary': 9.5, 'residential': 7, 'living_street': 6, 'unclassified': 7, 'service': 4.6, 'unknown': 4, 'track': 3.6, 'footway': 2, 'pedestrian': 4, 'path': 1.6, 'steps': 2, 'cycleway': 2.6}
SUB = {'alley': 3.4, 'driveway': 3.6, 'parking_aisle': 5.4, 'sidewalk': 2, 'crosswalk': 3, 'link': 6}
FOOT = {'footway', 'path', 'steps', 'pedestrian', 'cycleway'}
QUAY = 2.3      # the quay stands this far above the sea
def oneway(r):
    for q in r['access_restrictions'] or []:
        w = q.get('when') or {}
        if q.get('access_type') == 'denied' and w.get('heading') and not w.get('using') and not w.get('mode') and not w.get('vehicle') and not w.get('during'): return 1 if w['heading'] == 'backward' else -1
    return 0
def rule(L, t, f):
    for q in L or []:
        b = q['between'] or [0, 1]
        if b[0] - 1e-6 <= t <= b[1] + 1e-6:
            v = f(q)
            if v is not None: return v
    return None
def surface(q):      # half the free width of the surveyed road surface, 1/8 m
    i, j = q; B, M = 1024, 32; w = B + 2 * M; x0, z0 = i * B - M, j * B - M; X = box(x0, z0, x0 + w, z0 + w); g = [A_[k] for k in T_.query(X)]
    m = ras(g, w=w, d=w, x0=x0, z0=z0) if g else np.zeros((w, w), bool); return q, np.clip(nd.distance_transform_edt(m)[M:-M, M:-M] * 8, 0, 255).astype('u1')
if __name__ == '__main__':
    tr = pickle.load(open(f'{CD}/arr/trace.pkl', 'rb')); SQ = {(int(t[0]) // 4, int(t[1]) // 4) for t in pickle.load(open(f'{CD}/tiles.pkl', 'rb'))}; A_ = np.array(tr['road'] + tr['bridge']); T_ = shapely.STRtree(A_)
    bi = np.array(sorted(SQ)); I0, J0 = bi.min(0); I1, J1 = bi.max(0) + 1; OW = np.zeros(((J1 - J0) * 1024, (I1 - I0) * 1024), 'u1')
    with Pool(4) as p:
        for (i, j), a in p.imap_unordered(surface, sorted(SQ)): OW[(j - J0) * 1024:(j - J0 + 1) * 1024, (i - I0) * 1024:(i - I0 + 1) * 1024] = a
    say('surface', OW.shape); zone = unary_union([box(i * 1024, j * 1024, i * 1024 + 1024, j * 1024 + 1024) for i, j in SQ]).intersection(unary_union([bound()[1].buffer(90), HBOX])).simplify(4); shapely.prepare(zone)
    ow = lambda x, z: np.where((x >= I0 * 1024) & (x < I1 * 1024) & (z >= J0 * 1024) & (z < J1 * 1024), OW[np.clip(z - J0 * 1024, 0, OW.shape[0] - 1).astype(int), np.clip(x - I0 * 1024, 0, OW.shape[1] - 1).astype(int)], 0) / 8.
    # ---------------------------------------------------------------- pieces between shape points and crossings
    segs, pieces, nodes, nid = [], [], [], {}
    def node(k, p):
        if k not in nid: nid[k] = len(nodes); nodes.append((p[0], p[1]))
        return nid[k]
    for r in load('segment'):
        g = r['g']
        if g.geom_type != 'LineString' or not zone.intersects(g) or g.length < .3: continue
        rail = r['subtype'] == 'rail'; c, s = r['class'], r['subclass']
        if r['subtype'] not in ('road', 'rail') or c == 'subway' or r['name'] in ('虎仔山迴車塔(上行)', '虎仔山迴車塔(下行)'): continue
        F = r['rail_flags' if rail else 'road_flags'] or []; al = {v for q in F for v in q['values'] or []}
        if 'is_abandoned' in al or 'is_under_construction' in al or 'is_indoor' in al or (rail and 'is_disused' in al and '臨港' in (r['name'] or '')): continue
        ow_ = oneway(r) if not rail else 0; w = 3.4 if rail else SUB.get(s) or WD.get(c, 4)
        if s == 'link' and c in ('primary', 'motorway', 'trunk'): w = 6.5
        if c in ('primary', 'secondary', 'trunk') and not ow_: w = 14
        if c == 'tertiary' and ow_: w = 7.5
        if c in ('residential', 'unclassified') and ow_: w = 5.6
        L = g.length; cut = sorted({(max(0, min(1, q['at'])), q['connector_id']) for q in r['connectors']}); P0 = [(shapely.line_locate_point(g, Point(p)) / L, None, p) for p in g.simplify(.35).coords]; P0 = [p for p in P0 if all(abs(p[0] - t) * L > .4 for t, _ in cut)]
        pts = sorted(P0 + [(t, i, (g.interpolate(t, normalized=True).x, g.interpolate(t, normalized=True).y)) for t, i in cut], key=lambda p: p[0]); foot = c in FOOT
        sg = dict(id=r['id'], name=r['name'], c=c, s=s, ow=ow_, foot=foot, rail=rail, g=g, w0=w, w=w, off=False, pts=pts, lv=[], fl=al); k_ = len(segs); segs.append(sg)
        if not rail and not foot and s not in ('sidewalk', 'crosswalk') and L > 2:      # the width as surveyed, measured at the centre line
            q = shapely.get_coordinates(g.interpolate(np.arange(1, L, 2.))); v = ow(q[:, 0], q[:, 1])
            if len(v) and (v > .5).mean() > .6: sg['off'] = True; sg['w'] = float(np.clip(2 * np.percentile(v[v > .5], 45) - .4, .65 * w, 1.9 * w))
        for a, b in zip(pts[:-1], pts[1:]):
            t = (a[0] + b[0]) / 2; fl = {v for q in F for v in (q['values'] or []) if (q['between'] or [0, 1])[0] - 1e-6 <= t <= (q['between'] or [0, 1])[1] + 1e-6}; lv = rule(r['level_rules'], t, lambda q: q['value']) or 0
            if 'is_bridge' in fl: lv = max(lv, 1)
            if 'is_tunnel' in fl and 'is_covered' not in fl: lv = min(lv, -1)
            if r['name'] and '隧道' in r['name'] and not foot and '聯絡' not in r['name'] and lv <= 0 and 'is_bridge' not in fl and not rail: lv = -1
            sg['lv'].append(lv); l = math.hypot(b[2][0] - a[2][0], b[2][1] - a[2][1])
            if l > .05 and s not in ('sidewalk', 'crosswalk') and shapely.contains_xy(zone, (a[2][0] + b[2][0]) / 2, (a[2][1] + b[2][1]) / 2): pieces.append((node(a[1] or (k_, a[0]), a[2]), node(b[1] or (k_, b[0]), b[2]), l, lv, k_))
    say('segments', len(segs), 'pieces', len(pieces), 'nodes', len(nodes), 'on the surveyed surface', sum(s['off'] for s in segs)); nodes = np.array(nodes)
    # ---------------------------------------------------------------- samples every 5 m
    X, K_, A, B_, LN_, PC = [tuple(p) for p in nodes], None, [], [], [], []
    for k, (a, b, l, lv, s) in enumerate(pieces):
        n = max(1, int(round(l / 5))); prev = a; pa, pb = nodes[a], nodes[b]
        for i in range(1, n + 1):
            if i < n: X.append(tuple(pa + (pb - pa) * i / n)); cur = len(X) - 1
            else: cur = b
            A.append(prev); B_.append(cur); LN_.append(l / n); PC.append(k); prev = cur
    X = np.array(X); A, B_, LN_, PC = map(np.array, (A, B_, LN_, PC)); n = len(X); lv = np.array([p[3] for p in pieces])[PC]; sg = np.array([p[4] for p in pieces])[PC]; foot = np.array([s['foot'] for s in segs])[sg]; rail = np.array([s['rail'] for s in segs])[sg]; cl = np.array([s['c'] for s in segs])[sg]; wd = np.array([s['w'] for s in segs])[sg]; say('samples', n, 'edges', len(A), 'km', round(LN_.sum() / 1000))
    G4 = np.load(f'{CD}/arr/ground4.npy'); G4s = nd.gaussian_filter(G4, 1.2); gat = lambda F, x, z: nd.map_coordinates(F, ((z + 4608) / 4 - .5, (x + 11264) / 4 - .5), order=1, mode='nearest')
    g0 = np.maximum(gat(G4s, X[:, 0], X[:, 1]) - QUAY, 0)
    z4 = np.load(os.environ['KL_GEO'] + '/s4a.npz'); hg = np.where(z4['troof'], z4['hill'], z4['g']); hdk = z4['deck'] | z4['embank']; inn = (X[:, 0] > 1) & (X[:, 1] > 1) & (X[:, 0] < 2175) & (X[:, 1] < 3455); ii, jj = X[inn, 1].astype(int), X[inn, 0].astype(int); hh = np.full(n, np.nan); hh[inn] = np.where(z4['deck'][ii, jj], 7., z4['g'][ii, jj])
    sup = np.zeros(n); np.maximum.at(sup, A, (lv != 0) * 1.); np.maximum.at(sup, B_, (lv != 0) * 1.); gnd = np.zeros(n, bool); gnd[A[lv == 0]] = 1; gnd[B_[lv == 0]] = 1      # samples that lie on the ground: every one a ground piece touches
    isf = np.ones(n, bool); isf[A[~foot]] = 0; isf[B_[~foot]] = 0; big = np.zeros(n, bool); m = np.isin(cl, ['motorway', 'trunk']) | rail; big[A[m]] = 1; big[B_[m]] = 1
    wg = np.where(gnd, np.where(isf, 1.5, np.where(big, .35, 1.)), 0.); tgt = g0.copy(); gnd_in = inn & gnd; tgt[gnd_in] = hh[gnd_in]; wg[gnd_in] = 60; dk_in = inn & ~gnd; k = dk_in & np.isfinite(hh); hi_ = np.zeros(n); np.maximum.at(hi_, A, lv); np.maximum.at(hi_, B_, lv); k &= hi_ > 0; tgt[k] = hh[k]; wg[k] = 8
    gr = np.where(rail, .03, np.where(foot, .48, np.where(np.isin(cl, ['motorway', 'trunk']), .065, np.where(np.isin(cl, ['primary', 'secondary', 'tertiary']), .13, .24)))); stiff = np.where(rail, .02, np.where(foot, .5, np.where(np.isin(cl, ['motorway', 'trunk']), .04, np.where(np.isin(cl, ['primary', 'secondary', 'tertiary']), .1, .17)))); stiff = np.where((lv != 0) & ~foot, np.minimum(stiff, .07), stiff)
    # bending at every sample that two edges share in line
    inc = collections.defaultdict(list)
    for e, (a, b) in enumerate(zip(A.tolist(), B_.tolist())): inc[a].append((e, b)); inc[b].append((e, a))
    BI = []
    for c, L in inc.items():
        if len(L) == 2: q = [(L[0], L[1])]
        else:
            q = []; d = [(X[o] - X[c]) / (np.hypot(*(X[o] - X[c])) + 1e-6) for _, o in L]
            for i in range(len(L)):
                for j in range(i): 
                    if d[i] @ d[j] < -.9 and foot[L[i][0]] == foot[L[j][0]]: q.append((L[i], L[j]))
        for (e1, a), (e2, b) in q: BI.append((a, c, b, max(LN_[e1], .5), max(LN_[e2], .5), 1 / max(stiff[e1], stiff[e2])))
    BI = np.array(BI); ia, ic, ib = BI[:, :3].astype(int).T; l1, l2, wb = BI[:, 3:].T; sc = 10 / (l1 + l2); c1, c2 = 5 / l1 * 1., 5 / l2 * 1.; say('bends', len(BI))
    R_ = np.arange(len(BI)); MB = csr_matrix((np.r_[c1, -(c1 + c2), c2], (np.r_[R_, R_, R_], np.r_[ia, ic, ib])), (len(BI), n)); MB = diags(wb) @ MB
    # lanes that lie side by side on one surface are tied together
    car = np.zeros(n, bool); m = ~foot & ~rail & (lv == 0); car[A[m]] = 1; car[B_[m]] = 1; ci = np.nonzero(car)[0]; pr = ci[cKDTree(X[ci]).query_pairs(13, output_type='ndarray')]; okl = np.ones(len(pr), bool)
    for t in (.15, .3, .5, .7, .85): q = X[pr[:, 0]] * (1 - t) + X[pr[:, 1]] * t; okl &= ow(q[:, 0], q[:, 1]) > 0
    pr = pr[okl]; pl = np.hypot(*(X[pr[:, 0]] - X[pr[:, 1]]).T) + 1; wt = np.minimum(1 / (.05 * pl), 3); R_ = np.arange(len(pr)); MT = csr_matrix((np.r_[wt, -wt], (np.r_[R_, R_], np.r_[pr[:, 0], pr[:, 1]])), (len(pr), n)); say('side ties', len(pr))
    # who passes over whom
    sl = shapely.linestrings(np.stack([X[A], X[B_]], 1)); TS = shapely.STRtree(sl); hiE = np.nonzero((lv > 0) | (lv < 0))[0]; q = TS.query(shapely.buffer(sl[hiE], np.where(foot[hiE], 1, np.minimum(wd[hiE] / 2, 6))), predicate='intersects'); e1, e2 = hiE[q[0]], q[1]; k = lv[e1] > lv[e2]; u = np.r_[np.c_[e1[k], e2[k]], np.c_[e2[lv[e1] < lv[e2]], e1[lv[e1] < lv[e2]]]]; u = np.unique(u, axis=0)
    near = [(A[u[:, 0]], A[u[:, 1]]), (A[u[:, 0]], B_[u[:, 1]]), (B_[u[:, 0]], A[u[:, 1]]), (B_[u[:, 0]], B_[u[:, 1]])]; u = u[np.all([a != b for a, b in near], 0)]
    # parts of one road that meet again within a few samples are no crossing
    nbr = collections.defaultdict(set)
    for a, b in zip(A.tolist(), B_.tolist()): nbr[a].add(b); nbr[b].add(a)
    def close(e, f, d=7):
        S_ = {A[e], B_[e]}; T2 = {A[f], B_[f]}; fr = set(S_)
        for _ in range(d):
            fr = {y for x in fr for y in nbr[x]} - S_
            if fr & T2: return True
            S_ |= fr
        return False
    u = np.array([p for p in u.tolist() if not close(*p)]); need = np.where(rail[u[:, 1]], 7.2, np.where(foot[u[:, 1]] & ~foot[u[:, 0]], 4, 6.2)) * 1.; need[foot[u[:, 1]] & foot[u[:, 0]]] = 3.5; say('crossings', len(u))
    bm = np.zeros(n); W0 = diags(wg); base = (MB.T @ MB + MT.T @ MT + W0 + diags(np.full(n, 1e-5))).tocsc(); rhs0 = wg * tgt + 1e-5 * g0; h = None; aG = np.zeros(len(A)); aC = np.zeros(len(u))
    DE = csr_matrix((np.r_[np.ones(len(A)), -np.ones(len(A))], (np.r_[np.arange(len(A))] * 1 if 0 else np.r_[np.arange(len(A)), np.arange(len(A))], np.r_[B_, A])), (len(A), n)); mid = .5; DC = csr_matrix((np.r_[np.full(2 * len(u), .5), np.full(2 * len(u), -.5)], (np.tile(np.arange(len(u)), 4), np.r_[A[u[:, 0]], B_[u[:, 0]], A[u[:, 1]], B_[u[:, 1]]])), (len(u), n)); sgn = np.zeros(len(A))
    for it in range(30):
        if it > 2: soft = 1 / np.sqrt(1 + ((h - tgt) / 2.2) ** 2); soft[inn] = 1; base = (MB.T @ MB + MT.T @ MT + diags(wg * soft + 1e-5)).tocsc(); rhs0 = wg * soft * tgt + 1e-5 * g0      # a wrong spot of the terrain must not bend a road
        M = base + DE.T @ diags(aG) @ DE + DC.T @ diags(aC) @ DC; r = rhs0 + DE.T @ (aG * sgn * gr * LN_) + DC.T @ (aC * need); h = splu(M.tocsc(), permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.).solve(r); d = DE @ h; sgn = np.where(aG > 0, sgn, np.sign(d)); v = np.abs(d) > gr * LN_ * 1.03 + .02; aG = np.where(v, np.minimum(np.maximum(aG * 2.2, 2.), 6000), np.where(np.abs(d) < gr * LN_ * .9, aG * .4, aG)); aG[aG < .3] = 0; cv = DC @ h; vc = cv < need - .15; aC = np.where(vc, np.minimum(np.maximum(aC * 2.5, 2.), 6000), np.where(cv > need + .4, aC * .5, aC)); aC[aC < .2] = 0
        it % 5 == 4 and say('round', it, 'too steep', int(v.sum()), 'low crossings', int(vc.sum()), 'worst', round(float((need - cv).max()), 1) if len(u) else 0)
    g1 = gat(G4, X[:, 0], X[:, 1]) - QUAY; m = gnd & ~inn; say('ground minus road', np.percentile((h - g1)[m], [1, 5, 25, 50, 75, 95, 99]).round(1)); sl_ = np.abs(DE @ h) / np.maximum(LN_, .5); say('slope', np.percentile(sl_[~foot], [50, 90, 99, 100]).round(3), 'rail', np.percentile(sl_[rail], [50, 99, 100]).round(3))
    pickle.dump(dict(segs=segs, pieces=pieces, nodes=nodes, X=X, h=h, A=A, B=B_, L=LN_, PC=PC, lv=lv, sg=sg, foot=foot, rail=rail, w=wd, gnd=gnd, g1=g1), open(f'{CD}/arr/net.pkl', 'wb')); say('saved')
    k = np.argsort(-np.abs(h - g1) * m)[:3000]; seen = []
    for i in k:
        if all(np.hypot(*(X[i] - X[j])) > 120 for j in seen): seen.append(i)
    print('largest cuts and fills', [(int(X[i][0]), int(X[i][1]), round(float(g1[i]), 1), round(float(h[i]), 1)) for i in seen[:16]])
