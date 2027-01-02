"""Road surface, building outlines, viaducts, water and open ground traced from the national e-map (NLSC EMAPX99 and EMAP16, 1/4 m cells), 1024 m at a time.

c1_trace.py            all squares, four at once -> $KL_CITY/arr/trace/{i}_{j}.pkl
c1_trace.py join       the pieces of all squares put together -> $KL_CITY/arr/trace.pkl"""
import sys, time
from multiprocessing import Pool
from scipy import ndimage as nd
from rasterio.features import shapes
from src import *
B, M, K = 1024, 48, 4
COL = dict(build=(233, 226, 233), bridge=(255, 213, 213), water=(165, 220, 242), canal=(152, 214, 252), green=(207, 231, 192), white=(255, 255, 255), route=(255, 235, 180), school=(249, 245, 236), parking=(220, 220, 220), orange=(255, 230, 197), sport=(240, 224, 255)); N_ = list(COL); ix = N_.index
def clean(m, keep, hole):   # drop specks, close pinholes left by lettering
    l, n = nd.label(m); s = np.bincount(l.ravel()); m = (s >= keep * 16)[l] & (l > 0); l, n = nd.label(~m); s = np.bincount(l.ravel()); return m | ((s < hole * 16)[l] & (l > 0))
def square(q):
    i, j = q; x0, z0 = i * B - M, j * B - M; w = B + 2 * M; f = f'{CD}/arr/trace/{i}_{j}.pkl'
    if os.path.exists(f): return q, 0
    a = tiles('EMAPX99', 19, x0, z0, w, w, 1 / K, Image.NEAREST, (0, 0, 0)).astype('i2'); b = tiles('EMAP16', 19, x0, z0, w, w, 1 / K, Image.NEAREST, (0, 0, 0)).astype('i2'); none = a.max(-1) == 0
    cls = np.full(a.shape[:2], 255, 'u1'); best = np.full(a.shape[:2], 22, 'i2')
    for k, c in enumerate(COL.values()): d = np.abs(a - np.array(c, 'i2')).max(-1); m = d < best; cls[m] = k; best[m] = d[m]
    lo, hi = a.min(-1), a.max(-1); pu = (np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) > 11; cls[pu & (lo > 195)] = ix('sport')
    lum = b.min(-1); wh = cls == ix('white'); road = wh & (lum >= 252); blk = wh & (lum >= 244) & (lum < 251); lab = np.zeros(cls.shape, 'u1')
    for k, n in enumerate(N_):
        if n not in ('white', 'route', 'orange'): lab[cls == k] = k + 1
    way = (cls == ix('route')) | (cls == ix('orange')); lab[road | way] = 20; lab[blk] = 21; text = nd.binary_dilation(nd.binary_opening(lo - lum > 45, np.ones((2, 2), bool)), iterations=4); lab[text & wh] = 0
    kerb = (lo <= 246) & (hi - lo < 8) & (lo > 200) & (cls != ix('parking')); rg, n_ = nd.label((wh | way) & ~kerb & (lab != 1)); r_ = np.bincount(rg[lab == 20], minlength=n_ + 1); k_ = np.bincount(rg[lab == 21], minlength=n_ + 1); sh = r_ / np.maximum(1, r_ + k_); sh[0] = .5
    hid = nd.binary_dilation(text, iterations=10); near = hid & wh & ~kerb & (rg > 0); s_ = np.where(sh > .7, 20, np.where(sh < .3, 21, 0)).astype('u1')[rg]; Kx = np.nonzero((sh > .7) & (sh < .985) & (r_ + k_ > 16000))[0]; BX = nd.find_objects(rg) if len(Kx) else None
    for k in Kx:      # a surface that leaks into the block next to it is judged by what lies within 10 m
        u, v = BX[k - 1]; q4 = np.s_[u.start // 4 * 4:u.stop:4, v.start // 4 * 4:v.stop:4]; m = (rg[q4] == k) & ~hid[q4]; L4 = lab[q4]; loc = nd.uniform_filter((m & (L4 == 21)).astype('f4'), 21) > nd.uniform_filter((m & (L4 == 20)).astype('f4'), 21); q1 = np.s_[u.start // 4 * 4:u.stop, v.start // 4 * 4:v.stop]; r1 = rg[q1] == k; a_ = s_[q1]; a_[r1 & np.repeat(np.repeat(loc, 4, 0), 4, 1)[:r1.shape[0], :r1.shape[1]]] = 21
    near &= s_ > 0; lab[near] = s_[near]; lab[none] = 22
    idx = nd.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); lab = lab[idx[0], idx[1]]
    bld = clean(nd.uniform_filter((lab == 1).astype('f4'), 5) > .5, 8, 16); brg = clean(lab == 2, 30, 30); rd = clean((nd.median_filter((lab == 20).astype('u1'), 5) > 0) & ~bld, 25, 12) & ~bld
    core = box(i * B, j * B, i * B + B, j * B + B)
    def vec(m, tol, least=2):
        o = []
        if not m.any(): return o
        for g, v in shapes(m.astype('u1'), mask=m, transform=(1 / K, 0, x0, 0, 1 / K, z0)): o += [q for q in polys(shapely.geometry.shape(g).simplify(tol).buffer(0).intersection(core)) if q.area > least]
        return o
    R = dict(build=vec(bld, .42), road=vec(rd, .35), bridge=vec(brg, .35)); R.update({n: vec(clean(lab == ix(n) + 1, 40, 20), .5) for n in ('school', 'parking', 'sport', 'green')}); R['water'] = vec(clean(np.isin(lab, (ix('water') + 1, ix('canal') + 1)), 20, 20), .5); pickle.dump(R, open(f, 'wb')); return q, len(R['build'])
def squares():
    T = pickle.load(open(f'{CD}/tiles.pkl', 'rb')); return sorted({(int(t[0]) // 4, int(t[1]) // 4) for t in T})
if __name__ == '__main__':
    os.makedirs(f'{CD}/arr/trace', exist_ok=True); t0 = time.time(); Q = squares()
    if sys.argv[1:] == ['join']:
        A = {}
        for i, j in Q:
            for k, v in pickle.load(open(f'{CD}/arr/trace/{i}_{j}.pkl', 'rb')).items(): A.setdefault(k, []).extend(v)
        for k, v in A.items():      # pieces that were cut at the edge of a square become one again
            v = np.array(v); b = shapely.bounds(v); e = np.zeros(len(v), bool)
            for c in range(4): r = np.abs(b[:, c] / B - np.round(b[:, c] / B)) * B; e |= r < .02
            u = polys(shapely.union_all(shapely.buffer(v[e], .03, join_style='mitre')).buffer(-.03, join_style='mitre')); A[k] = [p.simplify(.1) for p in u if p.area > 6] + list(v[~e]); print(k, len(v), '->', len(A[k]), round(sum(p.area for p in A[k]) / 1e6, 2), 'km2', flush=True)
        pickle.dump(A, open(f'{CD}/arr/trace.pkl', 'wb')); sys.exit()
    if len(sys.argv) > 1: print(square(tuple(map(int, sys.argv[1:3]))), round(time.time() - t0, 1)); sys.exit()
    with Pool(4) as p:
        for k, (q, n) in enumerate(p.imap_unordered(square, Q)):
            if k % 10 == 0: print(k, len(Q), q, n, round(time.time() - t0), flush=True)
    print('END', round(time.time() - t0))
