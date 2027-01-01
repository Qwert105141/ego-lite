"""Water, vegetation and bare-earth height from the DEM and the 2025 orthophoto."""
from common import *
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
im = np.asarray(Image.open(f'{GEO}/P1.png').convert('RGB')).astype('f4'); R_, G_, B_ = im[..., 0], im[..., 1], im[..., 2]
lum = im.mean(-1); wat = load('water'); W_ = [r['g'] for r in wat if r['g'].area > 0 and r['class'] not in ('swimming_pool', 'basin', 'pond', 'bay') and r['name'] != '戲水區']
sea = unary_union([g.intersection(WIN) for g in W_]); water = ras(sea)
blur = lambda a, s: nd.gaussian_filter(a, s); g1, r1, b1 = blur(G_, 1.2), blur(R_, 1.2), blur(B_, 1.2)
veg = (g1 - r1 > 4) & (g1 - b1 > -9) & (2 * g1 - r1 - b1 > .5) & (blur(lum, 1.2) < 136) & ~water; veg = nd.binary_opening(veg, iterations=1); veg = nd.binary_closing(veg, iterations=2); veg &= nd.uniform_filter(veg.astype('f4'), 5) > .5
# the port and the old town are flat; only 壽山 and 旗後山 are hills (the terrain tiles carry roofs and noise everywhere else)
dem = np.load(f'{GEO}/dem4.npy'); dem = np.clip(dem, 0, 172 if ZID in ('z7', 'i1', 'i9') else 90); e = np.zeros((D, W), 'f4')
if ZID == 'z1':
    a = nd.gaussian_filter(dem, 1.2); a = nd.zoom(a, (D / a.shape[0], W / a.shape[1]), order=1)[:D, :W]
    m = np.zeros((D, W), 'f4'); m[:, :] = ras([Polygon([(330, -10), (1560, -10), (1530, 330), (1000, 340), (880, 180), (740, 230), (700, 760), (380, 1040), (330, 700)]), Polygon([(-5, 1190), (330, 1190), (330, 1330), (190, 1690), (-5, 1700)])])
    e = a * nd.gaussian_filter(m, 14)
if ZID in ('i1', 'i9'):      # the back of 壽山, told from the city by its breadth: roofs are narrower than 90 m
    a = nd.gaussian_filter(dem, 1.2); a = nd.zoom(a, (D / a.shape[0], W / a.shape[1]), order=1)[:D, :W]; m = nd.binary_opening(nd.grey_opening(dem, 23) > 13, iterations=6); l_, n_ = nd.label(m); m = l_ == 1 + int(np.argmax(nd.sum(m, l_, range(1, n_ + 1)))) if n_ else m
    m = nd.zoom(nd.binary_dilation(m, iterations=6).astype('f4'), 4, order=0)[:D, :W]; e = a * nd.gaussian_filter(m, 14)
if ZID == 'z7':      # 壽山 with the campus at its foot, and 旗後山 across the entrance; the same outline as z1 where the two overlap
    a = nd.gaussian_filter(dem, 1.2); a = nd.zoom(a, (D / a.shape[0], W / a.shape[1]), order=1)[:D, :W]; q = lambda *p: Polygon([(x + 832, z + 992) for x, z in p])
    m = ras([Polygon([(300, -10), (420, 100), (540, 200), (615, 310), (700, 350), (760, 420), (800, 490), (868, 520), (890, 640), (930, 760), (1010, 740), (1110, 772), (1200, 790), (1262, 850), (1300, 1000), (1262, 1240), (1190, 1260), (1184, 1500), (1174, 1610), (1225, 1720), (1360, 1720), (1360, -10)]),
         q((330, -10), (1560, -10), (1530, 330), (1000, 340), (880, 180), (740, 230), (700, 760), (380, 1040), (330, 700)), Polygon([(1052, 2136), (1162, 2182), (1162, 2322), (1022, 2410), (850, 2410), (960, 2230)])]).astype('f4')
    e = a * nd.gaussian_filter(m, 10)
np.savez_compressed(f'{GEO}/s1.npz', water=water, veg=veg, e=e.astype('f4'), lum=lum.astype('f4')); print(ZID, 'veg', int(veg.sum()), 'water', int(water.sum()), 'land', int((~water).sum()), 'peak', float(e.max()))
