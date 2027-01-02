"""Road surface, building outlines and viaduct decks traced from the national e-map (NLSC EMAPX99 and EMAP16, 1/4 m cells), one sheet at a time: s0_emap.py I J; s0_emap.py join puts the sheets together."""
from common import *
import pickle
from PIL import Image
from scipy import ndimage as nd
from rasterio.features import shapes
Image.MAX_IMAGE_PIXELS = None
import sys, glob, collections
if sys.argv[1] == 'join':
    R = collections.defaultdict(list); cut = unary_union([LineString([(i * BW, -50), (i * BW, D + 50)]) for i in range(1, W // BW)] + [LineString([(-50, j * BD), (W + 50, j * BD)]) for j in range(1, D // BD)]).buffer(.3); shapely.prepare(cut)
    for f in sorted(glob.glob(f'{GEO}/raw/s0_*.pkl')):
        for k, v in pickle.load(open(f, 'rb')).items(): R[k] += v if isinstance(v, list) else polys(v)
    for k in R:      # what the sheet border cut in two is one piece again
        a_ = [p for p in R[k] if cut.intersects(p)]; R[k] = [p for p in R[k] if not cut.intersects(p)] + polys(unary_union([p.buffer(.08, join_style='mitre') for p in a_]).buffer(-.08, join_style='mitre')); print(k, len(R[k]), 'joined', len(a_), round(sum(p.area for p in R[k])))
    pickle.dump({k: v if k == 'build' else unary_union(v) for k, v in R.items()}, open(f'{GEO}/s0.pkl', 'wb')); sys.exit()
BI, BJ = int(sys.argv[1]), int(sys.argv[2]); X0, Z0 = BI * BW - BPAD, BJ * BD - BPAD; CORE = box(BI * BW, BJ * BD, BI * BW + BW, BJ * BD + BD)
KQ = 4; rd_ = lambda n: np.asarray(Image.open(f'{GEO}/raw/{n}_{BI}_{BJ}.png').convert('RGB')).astype('i2'); a = rd_('EMAPX99'); b = rd_('EMAP16')
COL = dict(build=(233, 226, 233), bridge=(255, 213, 213), water=(165, 220, 242), canal=(152, 214, 252), green=(207, 231, 192), white=(255, 255, 255), route=(255, 235, 180), school=(249, 245, 236), parking=(220, 220, 220), orange=(255, 230, 197), sport=(240, 224, 255)); N_ = list(COL)
cls = np.full(a.shape[:2], 255, 'u1'); best = np.full(a.shape[:2], 22, 'i2')
for i, c in enumerate(COL.values()):
    d = np.abs(a - np.array(c, 'i2')).max(-1); m = d < best; cls[m] = i; best[m] = d[m]
pu = (np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) > 11; cls[pu & (a.min(-1) > 195)] = N_.index('sport'); del pu
print({n: round(float((cls == i).sum()) / 16) for i, n in enumerate(N_)}, 'unknown', round(float((cls == 255).sum()) / 16), flush=True)
W4 = N_.index('white'); RT = N_.index('route')
# white is carriageway where the second sheet stays white, ground of the block where it is grey
lum = b.min(-1); wh = cls == W4; road = wh & (lum >= 252); blk = wh & (lum >= 244) & (lum < 251); lab = np.zeros(cls.shape, 'u1')
for i, n in enumerate(N_):
    if n not in ('white', 'route', 'orange'): lab[cls == i] = i + 1
lab[road | (cls == RT) | (cls == N_.index('orange'))] = 20; lab[blk] = 21
text = nd.binary_dilation(nd.binary_opening(a.min(-1) - lum > 45, np.ones((2, 2), bool)), iterations=4); lab[text & wh] = 0
kerb = (a.min(-1) <= 246) & (a.max(-1) - a.min(-1) < 8) & (a.min(-1) > 200) & (cls != N_.index('parking'))      # kerb lines of the sheet without lettering fence every surface in
rg, n_ = nd.label((wh | (cls == RT) | (cls == N_.index('orange'))) & ~kerb & (lab != 1)); r_ = np.bincount(rg[lab == 20], minlength=n_ + 1); k_ = np.bincount(rg[lab == 21], minlength=n_ + 1); sh = r_ / np.maximum(1, r_ + k_); sh[0] = .5
hid = nd.binary_dilation(text, iterations=10); near = hid & wh & ~kerb & (rg > 0); s_ = np.where(sh > .7, 20, np.where(sh < .3, 21, 0)).astype('u1')[rg]
for i in np.nonzero((sh > .7) & (sh < .985) & (r_ + k_ > 16000))[0]:      # a surface that leaks into the block next to it is judged by what lies within 10 m
    q = (slice(None, None, 4),) * 2; m = (rg[q] == i) & ~hid[q]; loc = nd.uniform_filter((m & (lab[q] == 21)).astype('f4'), 21) > nd.uniform_filter((m & (lab[q] == 20)).astype('f4'), 21); s_[(rg == i) & np.repeat(np.repeat(loc, 4, 0), 4, 1)[:rg.shape[0], :rg.shape[1]]] = 21
near &= s_ > 0; lab[near] = s_[near]; del rg, s_, near, hid
print('lettering', round(float((text & wh).sum()) / 16))      # street names on the second sheet hide the surface below them
# lettering, icons and outlines take the class of what surrounds them
def fill(lab):
    idx = nd.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); return lab[idx[0], idx[1]]
lab = fill(lab)
def clean(m, keep, hole):   # drop specks, close pinholes left by lettering
    l, n = nd.label(m); s = np.bincount(l.ravel()); m = (s >= keep * 16)[l] & (l > 0); l, n = nd.label(~m); s = np.bincount(l.ravel()); return m | ((s < hole * 16)[l] & (l > 0))
bld = clean(nd.uniform_filter((lab == 1).astype('f4'), 5) > .5, 8, 16); brg = clean(lab == 2, 30, 30); rd = clean((nd.median_filter((lab == 20).astype('u1'), 5) > 0) & ~bld, 25, 12) & ~bld
def vec(m, tol):
    o = []
    for g, v in shapes(m.astype('u1'), mask=m, transform=(1 / KQ, 0, X0, 0, 1 / KQ, Z0)):
        p = shapely.geometry.shape(g).simplify(tol).buffer(0).intersection(CORE); o += [q for q in polys(p) if q.area > 6]
    return o
grd = {n: unary_union(vec(clean(lab == N_.index(n) + 1, 60, 20), .5)) for n in ('school', 'parking', 'sport')}; print({n: round(p.area) for n, p in grd.items()})
R = dict(**grd, build=vec(bld, .42), road=unary_union(vec(rd, .35)), bridge=unary_union(vec(brg, .35)), green=unary_union(vec(clean(lab == N_.index('green') + 1, 40, 20), .5)), water=unary_union(vec(clean(np.isin(lab, (3, 4)), 40, 20), .5)))
pickle.dump(R, open(f'{GEO}/raw/s0_{BI}_{BJ}.pkl', 'wb')); print('sheet', BI, BJ, 'buildings', len(R['build']), 'road', round(R['road'].area), 'bridge', round(R['bridge'].area))
