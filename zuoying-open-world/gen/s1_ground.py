"""Water, vegetation and bare-earth height from the e-map sheet, the DEM and the orthophoto. Blank military land gets filler instead of pixels."""
from common import *
from PIL import Image
from scipy import ndimage as nd
import pickle
Image.MAX_IMAGE_PIXELS = None
im = np.asarray(Image.open(f'{GEO}/PHOTO2025_1.png').convert('RGB')).astype('f4').copy(); E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); wat = load('water')
pools = unary_union([r['g'] for r in wat if r['class'] in ('swimming_pool', 'basin')]).buffer(2)
inland = [p for p in polys(E0['water'].buffer(.6).buffer(-.6)) if p.area > 120 and p.intersection(pools).area < .4 * p.area and p.centroid.x > 3400]
sea = unary_union([E0['shore'].intersection(box(0, 0, 2690, D)), *inland]).buffer(.3).buffer(-.3); water = ras(sea); pickle.dump(sea, open(f'{GEO}/sea.pkl', 'wb'))
rng = np.random.default_rng(3); mil = ras(MIL) & ~water; n_ = nd.gaussian_filter(rng.random((D // 8 + 1, W // 8 + 1)), 2.2); n_ = nd.zoom((n_ - n_.mean()) / n_.std(), 8, order=1)[:D, :W]; wood = mil & (n_ > .15); im[mil] = (150, 148, 142); im[wood] = (66, 92, 60)
Image.fromarray(im.astype('u1')).save(f'{GEO}/P1.png'); R_, G_, B_ = im[..., 0], im[..., 1], im[..., 2]; lum = im.mean(-1); blur = nd.gaussian_filter
g1, r1, b1 = blur(G_, 1.2), blur(R_, 1.2), blur(B_, 1.2)
veg = (g1 - r1 > 4) & (g1 - b1 > -9) & (2 * g1 - r1 - b1 > .5) & (blur(lum, 1.2) < 136) & ~water; veg = nd.binary_opening(veg, iterations=1); veg = nd.binary_closing(veg, iterations=2); veg &= nd.uniform_filter(veg.astype('f4'), 5) > .5; veg |= wood
dem = np.load(f'{GEO}/dem.npy'); dem = np.where(dem < -5, 0, dem); low = nd.zoom(dem, .1, order=1); low = nd.gaussian_filter(nd.grey_opening(low, size=(4, 4)), .8); e = nd.zoom(low, (D / low.shape[0], W / low.shape[1]), order=1)[:D, :W]
# the plain is a few metres of gentle terrace and is laid flat; two coral-limestone hills rise from it: Guishan inside the old town and the foot of Banpingshan in the north-east
hill = np.zeros((D, W), 'f4'); hill[1180:1830, 3560:4140] = 1; hill[:470, 4990:] = 1; hill = nd.gaussian_filter(hill, 22); g = np.interp(e, [0, 17, 24, 36, 48, 114], [0, 0, 9, 28, 50, 112]) * np.clip(hill * 1.6 - .3, 0, 1)
print('forest', veg.sum(), 'water', water.sum(), 'hill cells', (g > 1).sum(), 'top', g.max())
np.savez_compressed(f'{GEO}/s1.npz', water=water, veg=veg, e=g.astype('f4'), lum=lum.astype('f4'), mil=mil)
v = np.stack([np.clip(g * 4, 0, 255), veg * 160, water * 200], -1).astype('uint8'); v[mil] = v[mil] // 2 + 60; Image.fromarray(v).resize((W // 3, D // 3)).save(f'{GEO}/s1.png')
