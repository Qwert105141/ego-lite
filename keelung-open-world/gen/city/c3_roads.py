"""Carriageway outlines, decks, tunnels, rail beds and water of the city as polygons, 1024 m at a time -> arr/road.pkl

Needs c1_trace.py join and c2_net.py."""
import collections, sys, time
from multiprocessing import Pool
from src import *
B, M = 1024, 60
t0 = time.time(); say = lambda *a: print(round(time.time() - t0), *a, flush=True)
def setup():
    global TR, N, TT, ET, EL, EG, mode, IN_
    TR = pickle.load(open(f'{CD}/arr/trace.pkl', 'rb')); N = pickle.load(open(f'{CD}/arr/net.pkl', 'rb')); TT = {k: (np.array(v), shapely.STRtree(v)) for k, v in TR.items()}
    X, A, E, h = N['X'], N['A'], N['B'], N['h']; EL = shapely.linestrings(np.stack([X[A], X[E]], 1)); ET = shapely.STRtree(EL); mode = N['mode']
def near(k, X): v, t = TT[k]; return [q for p in shapely.clip_by_rect(v[t.query(X)], *X.bounds) for q in polys(shapely.make_valid(p))]      # the street surface of a district is one polygon: only the piece in view
def square(q):
    i, j = q; x0, z0 = i * B, j * B; core = box(x0, z0, x0 + B, z0 + B); X = core.buffer(M, join_style='mitre'); E = ET.query(X); md = mode[E]; sg = N['sg'][E]; w = N['w'][E]; foot = N['foot'][E]; rail = N['rail'][E]; S = N['segs']; ln = EL[E]
    wat = unary_union(list(near('water', X))); OFF = unary_union(list(near('road', X))).difference(wat); BRG = unary_union(list(near('bridge', X))); BL = [p for p in near('build', X) if p.area > 14]; BLD = unary_union(BL)
    g = (md == 0) & ~foot & ~rail; emb = (md == 1) & ~foot & ~rail; offs = np.array([S[k]['off'] for k in sg], bool); m_ = ras(OFF, w=B + 2 * M, d=B + 2 * M, x0=x0 - M, z0=z0 - M); q_ = np.stack([shapely.get_coordinates(shapely.line_interpolate_point(ln, t, normalized=True)) for t in (0, .25, .5, .75, 1)]); cover = m_[np.clip(q_[..., 1] - z0 + M, 0, B + 2 * M - 1).astype(int), np.clip(q_[..., 0] - x0 + M, 0, B + 2 * M - 1).astype(int)].all(0); polys_ = []      # cover: the sheet has a surface all along
    k = np.nonzero(g & ~cover)[0]; a = k[offs[k]]; b = k[~offs[k]]
    polys_ += list(shapely.buffer(ln[a], w[a] / 2, quad_segs=3)); pa = np.array([S[s]['s'] == 'parking_aisle' for s in sg[b]], bool) if len(b) else np.zeros(0, bool); polys_ += list(shapely.buffer(ln[b], np.where(pa, np.minimum(w[b], 5.6), w[b]) / 2, quad_segs=3))
    k = np.nonzero(emb)[0]; EMB = unary_union(list(shapely.buffer(ln[k], (w[k] + 1) / 2, quad_segs=3))).buffer(1).buffer(-1)
    cut = np.nonzero((md == 3) & ~foot & ~rail)[0]; CUT = unary_union(list(shapely.buffer(ln[cut], (w[cut] + 1) / 2, quad_segs=3)))      # open approach of an underpass or tunnel
    ap = np.nonzero(g | emb | (md == 3) & ~rail)[0]; tn = np.nonzero((md == 4) & ~foot & ~rail)[0]; te = unary_union(list(shapely.buffer(ln[tn], 4))) if len(tn) else Polygon(); k = ap[shapely.intersects(ln[ap], te)] if len(tn) else ap[:0]; APR = unary_union(list(shapely.buffer(ln[k], 2.3))); BLD = BLD.difference(unary_union([APR, CUT, EMB.buffer(-1)])); solid = BLD.buffer(.35, join_style='mitre')
    extra = unary_union(polys_ + [APR]).difference(OFF).difference(solid)
    # a lane that stops a few metres short of the next street is led into it
    dg = N['deg']; joins = []; gk = np.nonzero(g)[0]
    if len(gk):
        T = shapely.STRtree(ln[gk])
        for e in gk:
            for s in (N['A'][E[e]], N['B'][E[e]]):
                if dg[s] != 1: continue
                p = Point(N['X'][s]); c = [(ln[gk[t]].distance(p), t) for t in T.query(p.buffer(14)) if sg[gk[t]] != sg[e]]
                if c and min(c)[0] - w[gk[min(c)[1]]] / 2 < 5: l = ln[gk[min(c)[1]]]; joins.append(LineString([p, l.interpolate(l.project(p))]).buffer(min(w[e], 4.4) / 2))
    extra = unary_union([extra, unary_union(joins).difference(solid)]); R = unary_union([OFF, extra, EMB, CUT]); R = unary_union([R, R.buffer(9).buffer(-9).intersection(BRG.buffer(.6))]).buffer(.5, quad_segs=2).buffer(-.5, quad_segs=2); R = R.difference(wat.buffer(.3)).difference(BLD); R = R.buffer(-.7).buffer(.7, quad_segs=2)
    axis = shapely.STRtree(ln[g | emb | (md == 3)]) if (g | emb).any() else None; o = []
    for p in polys(R):
        if p.area < 25: continue
        hit = axis is not None and len(axis.query(p, predicate='intersects'))
        if p.area > 900 or hit and p.area > (60 if p.intersects(OFF) else 260) or not X.buffer(-3).contains(p) and hit: o.append(Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 45 or Polygon(h).intersects(BLD)]))
    R = unary_union(o); bed = np.nonzero(rail & np.isin(md, (0, 1, 3)))[0]; BED = unary_union(list(shapely.buffer(ln[bed], 1.9, cap_style='flat'))).buffer(1.3).buffer(-1.3); fk = np.nonzero(foot & np.isin(md, (0, 1, 3)))[0]; FT = unary_union(list(shapely.buffer(ln[fk], w[fk] / 2, quad_segs=2))).difference(R)
    clip = lambda g_: [p for p in polys(g_.intersection(core)) if p.area > .5]
    return q, dict(road=clip(R), rail=clip(BED), foot=clip(FT), build=[p for p in polys(BLD.intersection(core)) if p.area > 6], emb=clip(EMB))
if __name__ == '__main__':
    n = pickle.load(open(f'{CD}/arr/net.pkl', 'rb')); X, A, E, h, lv = n['X'], n['A'], n['B'], n['h'], n['lv']; G4 = np.load(f'{CD}/arr/ground4.npy'); from scipy import ndimage as nd
    at = lambda x, z: nd.map_coordinates(G4, ((z + 4608) / 4 - .5, (x + 11264) / 4 - .5), order=1, mode='nearest') - 2.3
    tr = pickle.load(open(f'{CD}/arr/trace.pkl', 'rb')); mid = (X[A] + X[E]) / 2; gm = at(mid[:, 0], mid[:, 1]); hm = (h[A] + h[E]) / 2; WT = shapely.STRtree(tr['water']); ov = np.zeros(len(A), bool); ov[WT.query(shapely.points(mid), predicate='intersects')[0]] = 1
    # 0 on the ground, 1 raised bank, 2 deck, 3 open cut, 4 tunnel
    m = np.zeros(len(A), 'i1'); up = lv > 0; m[up] = np.where((hm[up] - gm[up] > 2.7) | ov[up], 2, 1); dn = lv < 0; m[dn] = np.where(gm[dn] - hm[dn] > (5 if 0 else 6.2), 4, 3); m[(lv == 0) & ov] = 2      # lanes drawn across a river without a level are bridges too
    # a lone piece of bank between two decks belongs to the deck, and so on for the tunnels
    for a_, b_ in ((1, 2), (3, 4)):
        for _ in range(3):
            c = np.bincount(np.r_[A[m == b_], E[m == b_]], minlength=len(X)) > 0; k = (m == a_) & c[A] & c[E]; m[k] = b_
    n['mode'] = m; car = ~n['rail']; n['deg'] = np.bincount(np.r_[A[car], E[car]], minlength=len(X)); pickle.dump(n, open(f'{CD}/arr/net.pkl', 'wb')); L = n['L']; say('km ground/bank/deck/cut/tunnel', [round(L[m == k].sum() / 1000, 1) for k in range(5)], 'rail', [round(L[(m == k) & n['rail']].sum() / 1000, 1) for k in range(5)])
    SQ = sorted({(int(t[0]) // 4, int(t[1]) // 4) for t in pickle.load(open(f'{CD}/tiles.pkl', 'rb'))}); setup()
    if len(sys.argv) > 2: q, r = square(tuple(map(int, sys.argv[1:3]))); say({k: (len(v), round(sum(p.area for p in v))) for k, v in r.items()}); sys.exit()
    out = collections.defaultdict(list)
    with Pool(4) as p:
        for k, (q, r) in enumerate(p.imap_unordered(square, SQ)):
            for a, v in r.items(): out[a] += v
            if k % 40 == 0: say(k, len(SQ))
    for k, v in out.items():
        v = np.array(v); b = shapely.bounds(v); e = np.zeros(len(v), bool)
        for c in range(4): e |= np.abs(b[:, c] / B - np.round(b[:, c] / B)) * B < .02
        u = polys(shapely.union_all(shapely.buffer(v[e], .03, join_style='mitre')).buffer(-.03, join_style='mitre')); out[k] = [p.simplify(.05) for p in u if p.area > 4] + list(v[~e]); say(k, len(out[k]), round(sum(p.area for p in out[k]) / 1e6, 2), 'km2')
    pickle.dump(dict(out), open(f'{CD}/arr/road.pkl', 'wb'))
