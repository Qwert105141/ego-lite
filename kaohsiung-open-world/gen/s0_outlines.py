"""Building outlines: the split-building layer of the national e-map (thin lines, 4 px/m) turned back into polygons."""
from common import *
import pickle
from PIL import Image
from scipy import ndimage as nd
from rasterio.features import shapes
Image.MAX_IMAGE_PIXELS = None
a = np.asarray(Image.open(f'{GEO}/BX.png')).astype('i2'); q = 4
line = (np.abs(a[..., 0] - 255) + a[..., 1] + np.abs(a[..., 2] - 255)) > 20; del a        # also the pale pixels of the thin lines: a gap there and a whole row of houses runs together and is lost
line = nd.binary_dilation(line, structure=np.ones((3, 3)))          # closes one-pixel gaps left by resampling
lab, n = nd.label(~line); cnt = np.bincount(lab.ravel()); cnt[0] = 0
sl = nd.find_objects(lab); out = []; edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
for i in range(1, n + 1):
    A = cnt[i] / q / q
    if A < 7 or A > 90000 or i in edge and A > 6000: continue
    s = sl[i - 1]; h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
    if A < .16 * h * w / q / q and A > 1500: continue              # the space between buildings
    m = (lab[s] == i).astype('u1')
    if A < 400: m = np.pad(m, 1)
    else: m = np.pad(m, 1)
    m = nd.binary_fill_holes(m).astype('u1') if A < 3000 else m
    g = max((Polygon(c['coordinates'][0]) for c, v in shapes(m, mask=m > 0, transform=(1 / q, 0, (s[1].start - 1) / q, 0, 1 / q, (s[0].start - 1) / q))), key=lambda p: p.area)
    g = g.buffer(.46, join_style='mitre').simplify(.42)
    if g.geom_type != 'Polygon': g = max(polys(g), key=lambda p: p.area)
    if g.area > 8: out.append(g)
pickle.dump(out, open(f'{GEO}/s0.pkl', 'wb')); print(ZID, 'outlines', len(out), 'vertices', round(np.mean([len(g.exterior.coords) - 1 for g in out]), 1), 'area', int(sum(g.area for g in out)), flush=True)
