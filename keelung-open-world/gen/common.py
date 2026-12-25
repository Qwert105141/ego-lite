"""Shared helpers: projection, data loading, rasterising. 1 cell = 1 m, x east, z south."""
import os, numpy as np, pyarrow.parquet as pq, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point
from shapely.ops import unary_union
from rasterio.features import rasterize
GEO = os.environ.get('KL_GEO') or './geo'; OUT = os.environ.get('KL_OUT', 'out')
W, D, H, G = 2176, 3456, 200, 7
LA1, LO0, LA0, LO1 = 25.1590, 121.7366, 25.1278, 121.7582
MX, MZ = W / (LO1 - LO0), D / (LA1 - LA0)
WIN = box(0, 0, W, D)
def togrid(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] - LO0) * MX, (LA1 - c[:, 1]) * MZ])
def load(n):
    o = []
    for r in pq.read_table(f'{GEO}/{n}.parquet').to_pylist():
        g = togrid(shapely.force_2d(shapely.from_wkb(r['geometry'])))
        if g.intersects(WIN): r['g'] = g; r['name'] = (r.get('names') or {}).get('primary'); o.append(r)
    return o
def ras(geoms, touched=False, w=W, d=D, x0=0, z0=0):
    geoms = [g for g in (geoms if isinstance(geoms, (list, tuple)) else [geoms]) if g is not None and not g.is_empty]
    if not geoms: return np.zeros((d, w), bool)
    return rasterize([(g, 1) for g in geoms], out_shape=(d, w), transform=(1, 0, x0, 0, 1, z0), all_touched=touched, dtype='uint8') > 0
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]
def lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in lines(q)]

# the mouth of the Tianliao canal was roofed over by the civic plaza; frame of the new deck over Zhongzheng Road: s runs to the harbour, t to the south-west
def cruise(s, t): return 681 - .8535 * s - .521 * t, 3094.5 - .521 * s + .8535 * t
COVER = Polygon([(615, 3074), (633, 3045.5), cruise(40, -22), cruise(20, -15), cruise(-80, -15), cruise(-80, 15), cruise(20, 15), cruise(40, 22)])
