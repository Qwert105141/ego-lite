"""Water, vegetation and bare-earth height from the DEM and the 2025 orthophoto."""
from common import *
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
im = np.asarray(Image.open(f'{GEO}/PHOTO2025_1.png').convert('RGB')).astype('f4'); R_, G_, B_ = im[..., 0], im[..., 1], im[..., 2]
lum = im.mean(-1)
wat = load('water'); W_ = [r['g'] for r in wat if r['g'].area > 0 and r['class'] not in ('swimming_pool', 'basin') and '加蓋' not in (r['name'] or '')]
sea = unary_union([g.intersection(WIN) for g in W_]); water = ras(sea)
blur = lambda a, s: nd.gaussian_filter(a, s)
g1, r1, b1 = blur(G_, 1.2), blur(R_, 1.2), blur(B_, 1.2)
veg = (g1 - r1 > 4) & (g1 - b1 > -9) & (2 * g1 - r1 - b1 > .5) & (blur(lum, 1.2) < 136) & ~water; veg = nd.binary_opening(veg, iterations=1); veg = nd.binary_closing(veg, iterations=2); veg &= nd.uniform_filter(veg.astype("f4"), 5) > .5
dem = np.load(f'{GEO}/dem.npy'); dem = np.where(dem < -5, 0, dem)
low = nd.zoom(dem, .1, order=1); low = nd.grey_opening(low, size=(7, 7)); low = nd.gaussian_filter(low, 1.0)
e = nd.zoom(low, (D / low.shape[0], W / low.shape[1]), order=1)[:D, :W]
print('forest', veg.sum(), 'water', water.sum(), 'land', (~water).sum())
np.savez_compressed(f'{GEO}/s1.npz', water=water, veg=veg, e=e.astype('f4'), lum=lum.astype('f4'))
for n, x, z in [('虎仔山', 84, 2633), ('主普壇', 1105, 2960), ('觀音', 1401, 2836), ('火號山', 691, 1448), ('白米甕', 774, 375), ('火車站', 181, 3010), ('西岸', 1450, 1400), ('愛三路', 600, 3300), ('海洋廣場', 458, 3093), ('義二路', 900, 2800), ('東岸貨櫃', 1870, 1963), ('信二路東', 1700, 3300), ('協和', 200, 200), ('居仁', 300, 1700)]: print(n, round(float(e[z, x]), 1))
v = np.stack([np.clip(e * 2, 0, 255), veg * 160, water * 200], -1).astype('uint8'); Image.fromarray(v).resize((W // 2, D // 2)).save(f'{GEO}/s1.png')
