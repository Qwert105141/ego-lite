"""Sources of the whole city: map tiles, photo, elevation and Overture vectors, all in world metres (x east, z south, 1 cell = 1 m)."""
import glob, math, os, pickle
import numpy as np, pyarrow.parquet as pq, shapely
from PIL import Image
from rasterio.features import rasterize
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
CD = os.environ.get('KL_CITY', './citydata')      # parquet files, map tiles (t/), elevation grids, intermediate arrays
LA1, LO0 = 25.1590, 121.7366; MX, MZ = 2176 / .0216, 3456 / .0312
HOME = (0, 0, 2176, 3456); HBOX = box(*HOME)
P = 512                                            # a pack
def togrid(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] - LO0) * MX, (LA1 - c[:, 1]) * MZ])
def load(n):
    f = f'{CD}/arr/{n}.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    o = []
    for r in pq.read_table(f'{CD}/{n}.parquet').to_pylist():
        r['g'] = togrid(shapely.force_2d(shapely.from_wkb(r.pop('geometry')))); r['name'] = (r.get('names') or {}).get('primary'); o.append(r)
    pickle.dump(o, open(f, 'wb')); return o
def px(x, z, Z):
    """world metres to pixels of the tile pyramid"""
    lo = LO0 + np.asarray(x, float) / MX; la = np.radians(LA1 - np.asarray(z, float) / MZ); n = 2 ** Z * 256
    return (lo + 180) / 360 * n, (1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n
def tiles(layer, Z, x0, z0, w, d, res=1., mode=Image.BILINEAR, bg=(255, 255, 255)):
    """a piece of a tile layer as an array of d/res x w/res pixels"""
    a, b = px(x0, z0, Z); c, e = px(x0 + w, z0 + d, Z); i0, i1, j0, j1 = int(a // 256), int(c // 256), int(b // 256), int(e // 256); im = Image.new('RGB', ((i1 - i0 + 1) * 256, (j1 - j0 + 1) * 256), bg)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            f = f'{CD}/t/{layer}_{Z}/{i}_{j}'
            if os.path.exists(f):
                try: q = Image.open(f).convert('RGBA'); im.paste(q, ((i - i0) * 256, (j - j0) * 256), q)
                except Exception: pass
    W, D = round(w / res), round(d / res); return np.asarray(im.transform((W, D), Image.AFFINE, ((c - a) / W, 0, a - i0 * 256, 0, (e - b) / D, b - j0 * 256), mode))
def ras(geoms, touched=False, w=P, d=P, x0=0, z0=0, k=1):
    geoms = [g for g in (geoms if isinstance(geoms, (list, tuple, np.ndarray)) else [geoms]) if g is not None and not g.is_empty]
    if not geoms: return np.zeros((d * k, w * k), bool)
    return rasterize([(g, 1) for g in geoms], out_shape=(d * k, w * k), transform=(1 / k, 0, x0, 0, 1 / k, z0), all_touched=touched, dtype='uint8') > 0
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]
def lines(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in lines(q)]
def bound(): return pickle.load(open(f'{CD}/bound.pkl', 'rb'))
