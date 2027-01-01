"""Road surface, building outlines and viaduct decks traced from the national e-map (NLSC EMAPX99 and EMAP16, 1/4 m cells). West of OX the sheets are blank but for the shoreline."""
from common import *
import pickle
from PIL import Image
from scipy import ndimage as nd
from rasterio.features import shapes
Image.MAX_IMAGE_PIXELS = None
KQ = 4; OX = 2690; rd_ = lambda n: np.asarray(Image.open(f'{GEO}/{n}.png').crop((OX * KQ, 0, W * KQ, D * KQ)).convert('RGB')).astype('i2'); a = rd_('EMAPX99'); b = rd_('EMAP16')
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
    for g, v in shapes(m.astype('u1'), mask=m, transform=(1 / KQ, 0, OX, 0, 1 / KQ, 0)):
        p = shapely.geometry.shape(g).simplify(tol).buffer(0); o += [q for q in polys(p) if q.area > 6]
    return o
grd = {n: unary_union(vec(clean(lab == N_.index(n) + 1, 60, 20), .5)) for n in ('school', 'parking', 'sport')}; print({n: round(p.area) for n, p in grd.items()})
R = dict(**grd, build=vec(bld, .42), road=unary_union(vec(rd, .35)), bridge=unary_union(vec(brg, .35)), green=unary_union(vec(clean(lab == N_.index('green') + 1, 40, 20), .5)), water=unary_union(vec(clean(np.isin(lab, (3, 4)), 40, 20), .5)))
# shoreline of the sea and the harbour basin west of OX, 1 m cells; the white labels of the blank sheet are filled
c_ = np.asarray(Image.open(f'{GEO}/EMAPX99.png').crop((0, 0, OX * KQ, D * KQ)).resize((OX, D), Image.BOX).convert('RGB')).astype('i2'); w_ = (c_[..., 2] - c_[..., 0]) > 30; w_[:, :384] = 1; w_ = nd.binary_closing(np.pad(w_, 9, mode='edge'), iterations=2)[9:-9, 9:-9]; w_ = clean(np.repeat(np.repeat(w_, 1, 0), 1, 1), 4, 20)
R['shore'] = unary_union([shapely.geometry.shape(g).simplify(1.2).buffer(0) for g, v in shapes(w_.astype('u1'), mask=w_)]); print('shore', R['shore'].geom_type, round(R['shore'].area))
pickle.dump(R, open(f'{GEO}/s0.pkl', 'wb')); ar = np.array([p.area for p in R['build']]); print('buildings', len(ar), 'percentiles', np.percentile(ar, [5, 25, 50, 75, 95, 99]).round(), 'total', ar.sum().round(), 'road', round(R['road'].area), 'bridge', round(R['bridge'].area))
