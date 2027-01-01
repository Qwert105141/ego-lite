"""The sea and the coast around the mapped square: heights from the open terrain tiles, the shoreline and houses from Overture Maps, on a 32 m grid; Banping Hill again on a 8 m grid.

Reads $KL_GEO/outer/{outer.npy,water.parquet,building.parquet}; writes ../web/outer.json"""
import base64, gzip, json, math, os
import numpy as np, pyarrow.parquet as pq, scipy.ndimage as nd, shapely
from PIL import Image, ImageDraw
from shapely.geometry import box
from shapely.ops import transform, unary_union
G = os.environ['KL_GEO'] + '/outer/'; W, D = 5824, 2048; C = 32; X0, X1, Z0, Z1 = -6016, 9984, -5984, 8000
S = 20; H = np.load(G + 'outer.npy'); HX, HZ = -7000, -7000
xy = lambda lo, la, z=None: ((np.asarray(lo) - 120.252614) * 102790., (22.692108 - np.asarray(la)) * 110740.)
rows = lambda f, c: pq.read_table(G + f, columns=c).to_pylist()
sea = unary_union([transform(xy, g) for r in rows('water.parquet', ['geometry', 'subtype', 'class']) if (g := shapely.from_wkb(r['geometry'])).area > 0 and r['subtype'] in ('ocean', 'physical', 'water', 'canal')])
print('sea parts', sea.geom_type, round(sea.area / 1e6, 1), 'km2')
def mask(x0, z0, n, m, c):
    k = 4; im = Image.new('L', (n * k, m * k)); d = ImageDraw.Draw(im); p2 = lambda r: [((x - x0 + c / 2) / c * k, (z - z0 + c / 2) / c * k) for x, z in r.coords]
    w = sea.intersection(box(x0 - c, z0 - c, x0 + (n + 1) * c, z0 + (m + 1) * c))
    for g in getattr(w, 'geoms', [w]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(p2(g.exterior), fill=1)
        for h in g.interiors: d.polygon(p2(h), fill=0)
    return np.asarray(im).reshape(m, k, n, k).mean((1, 3)) < .5       # land
def grid(x0, x1, z0, z1, c):
    xs, zs = np.arange(x0, x1 + 1, c), np.arange(z0, z1 + 1, c); q = np.meshgrid((zs - HZ) / S, (xs - HX) / S, indexing='ij'); e = nd.map_coordinates(H, q, order=1); L = mask(x0, z0, len(xs), len(zs), c)
    y = np.interp(e, [0, 13, 18, 24, 36, 48, 114, 400], [.6, .6, 2, 9, 28, 50, 112, 398])      # the plain is flat in the game, the hills keep their height
    return np.where(L, np.clip(np.round(y / 1.45 + 1), 1, 255), 0).astype('u1'), xs, zs
g, xs, zs = grid(X0, X1, Z0, Z1, C); print('grid', g.shape, 'land', round((g > 0).mean(), 2), 'top', g.max())
IX0, IX1, IZ0, IZ1 = 4864, 7168, -2624, -64; i, _, _ = grid(IX0, IX1, IZ0, IZ1, 8)      # the hill behind the pond, seen from everywhere
q = np.unravel_index(i.argmax(), i.shape); print('hill', i.shape, 'top', i.max(), 'at', IX0 + q[1] * 8, IZ0 + q[0] * 8)
B = []; stad = []
for r in rows('building.parquet', ['geometry', 'height', 'num_floors', 'names']):
    p = transform(xy, shapely.from_wkb(r['geometry'])); x, z = p.centroid.x, p.centroid.y
    if (r['names'] or {}).get('primary') == '高雄國家體育場': stad = [[round(a, 1), round(b, 1)] for a, b in p.simplify(2.2).exterior.coords[:-1]]
    if p.area < 45 or -4 < x < W + 4 and -4 < z < D + 4 or not (X0 + 40 < x < X1 - 40 and Z0 + 40 < z < Z1 - 40): continue
    if math.hypot(max(-x, x - W, 0), max(-z, z - D, 0)) > 2600: continue
    if math.hypot(x - 4353, z + 1187) < 190: continue      # the national stadium has a model of its own
    m = np.array(p.minimum_rotated_rectangle.exterior.coords); a, b = m[1] - m[0], m[2] - m[1]; w, d = np.hypot(*a), np.hypot(*b); k = math.sqrt(p.area / max(1, w * d)); h = r['height'] or (r['num_floors'] or 0) * 3.2 or 7 + (hash((round(x), round(z))) % 5) * 1.6 + min(12, p.area / 60)
    B.append([round(x), round(z), round(w * k * 5), round(d * k * 5), round(math.degrees(math.atan2(a[1], a[0])) * 10), round(min(h, 120) * 5)])
B = np.array(B, 'i2'); print('houses outside', len(B))
o = {'c': C, 'x': X0, 'z': Z0, 'n': g.shape[1], 'm': g.shape[0], 'islet': {'c': 8, 'x': IX0, 'z': IZ0, 'n': i.shape[1], 'm': i.shape[0], 'top': [IX0 + int(q[1]) * 8, IZ0 + int(q[0]) * 8]}, 'nb': len(B), 'stad': stad}
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/outer.json'); json.dump([o, base64.b64encode(gzip.compress(B.tobytes() + g.tobytes() + i.tobytes(), 9, mtime=0)).decode()], open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f))
im = np.zeros(g.shape + (3,), 'u1'); im[:] = (60, 120, 190); L = g > 0; im[L] = np.c_[60 + g[L] * .7, 110 + g[L] * .5, 60 + g[L] * .4]; Image.fromarray(im).resize((g.shape[1] * 2, g.shape[0] * 2), 0).save(G + 'outer2.png')
