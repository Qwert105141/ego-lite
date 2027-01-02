"""Sea and inland water -> arr/water.pkl: polygons of the sea and of rivers and lakes, and the level of inland water on the 4 m grid of the terrain"""
from scipy import ndimage as nd
from src import *
GX, GZ, K = -11264, -4608, 4
G4 = np.load(f'{CD}/arr/ground4.npy'); h, w = G4.shape; W = pickle.load(open(f'{CD}/arr/trace.pkl', 'rb'))['water']; T, CITY = bound()
m = ras(W, w=w * K // 4, d=h, x0=GX / 4, z0=GZ / 4) if 0 else rasterize([(p, 1) for p in W], out_shape=(h, w), transform=(4, 0, GX, 0, 4, GZ), dtype='uint8') > 0
zz = np.arange(h)[:, None] * 4 + GZ; low = (G4 < .8) & (zz < 3600)      # the coast lies north of z = 3600, lower ground farther south is the plain of the Keelung river
sea = (zz < 3600) & np.where(m, G4 < 3, (G4 < .8) & (nd.distance_transform_edt(~m) > 12)); lb, n = nd.label(sea); sz = np.bincount(lb.ravel()); q = np.bincount(lb[low & sea], minlength=n + 1); ok = (sz > 60) & (q > .2 * sz); ok[0] = 0; sea = ok[lb]; print('sea cells', int((sea & m).sum()), 'water', int(m.sum()))
S = []; L = []; wm = nd.distance_transform_edt(~sea)
for p in W:
    c = ras(p, w=1, d=1) if 0 else None; x0, z0, x1, z1 = p.bounds; i0, j0 = int((x0 - GX) // 4), int((z0 - GZ) // 4); q = np.s_[max(0, j0):int((z1 - GZ) // 4) + 1, max(0, i0):int((x1 - GX) // 4) + 1]
    if sea[q].size == 0: continue
    r = rasterize([(p, 1)], out_shape=sea[q].shape, transform=(4, 0, GX + max(0, i0) * 4, 0, 4, GZ + max(0, j0) * 4), dtype='uint8', all_touched=True) > 0; f = sea[q][r].mean() if r.any() else 0
    if f > .97 or f > .15 and not p.buffer(-30).is_empty: S.append(p)      # wide water that is mostly at sea level is sea, whatever a spot height on a pier says
    elif f < .03: L.append(p)
    else:      # a river that runs into the sea: cut at the head of the tide
        from rasterio.features import shapes; from shapely.geometry import shape
        t = unary_union([shape(s).buffer(.01) for s, v in shapes(sea[q].astype('uint8'), mask=sea[q], transform=(4, 0, GX + max(0, i0) * 4, 0, 4, GZ + max(0, j0) * 4))]); S += polys(p.intersection(t)); L += [a for a in polys(p.difference(t)) if a.area > 20]
inl = rasterize([(p, 1) for p in L], out_shape=(h, w), transform=(4, 0, GX, 0, 4, GZ), dtype='uint8', all_touched=True) > 0
# the level: lowest ground along the shore within 40 m, evened out along the water; a lake has one level
near = nd.binary_dilation(inl, iterations=2); g = np.where(near, G4, 999.); lo = nd.minimum_filter(g, 15); a = np.where(inl, np.minimum(lo, 900), 0); b = nd.gaussian_filter(a, 8); c = nd.gaussian_filter(inl.astype('f4'), 8); lv = np.where(inl, np.maximum(b / np.maximum(c, 1e-4), .5), 0).astype('f4'); lb, n = nd.label(inl); ix = nd.find_objects(lb); big = 0
for k in range(1, n + 1):
    q = ix[k - 1]; r = lb[q] == k; A = r.sum() * 16
    if A < 400: lv[q][r] = np.median(lv[q][r]); continue
    d = nd.distance_transform_edt(np.pad(r, 1))[1:-1, 1:-1].max() * 4
    if A / (d * d) < 22 and A > 1500: v = np.percentile(lo[q][r], 20); v = max(v, .5); lv[q][r] = v; big += 1; print('lake', round(A), 'm2 level', round(float(v), 1), 'at', GX + q[1].start * 4, GZ + q[0].start * 4)
print('sea', len(S), 'inland', len(L), 'lakes', big, 'levels', np.percentile(lv[inl], [1, 25, 50, 75, 99]).round(1)); pickle.dump(dict(sea=S, inland=L, lv=lv), open(f'{CD}/arr/water.pkl', 'wb'))
