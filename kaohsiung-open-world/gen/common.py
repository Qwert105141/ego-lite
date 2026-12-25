"""Shared helpers: projection, data loading, rasterising. 1 cell = 1 m, x east, z south. ZONE picks the window."""
import os, sys, numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point
from shapely.ops import unary_union
from rasterio.features import rasterize
from zones import *
ZID = os.environ.get('ZONE', 'z1'); ROOT = os.environ.get('KH_GEO', './geo'); GEO = f'{ROOT}/{ZID}'; OUT = os.environ.get('KH_OUT', 'out')
ZNAME, X0G, Z0G, W, D = ZONES[ZID]; H, G = 200, 7
LA1, LO0, LA0, LO1 = bounds(ZID); MX, MZ = MLON, MLAT
WIN = box(0, 0, W, D)
def togrid(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] - LO0) * MX, (LA1 - c[:, 1]) * MZ])
def ll(lon, lat): return (lon - LO0) * MX, (LA1 - lat) * MZ
def load(n, pad=80):
    t = pq.read_table(f'{ROOT}/{n}.parquet'); b = t['bbox'].combine_chunks()
    x0, x1, y0, y1 = [np.asarray(b.field(k)) for k in ('xmin', 'xmax', 'ymin', 'ymax')]
    t = t.filter((x1 > LO0 - pad / MX) & (x0 < LO1 + pad / MX) & (y1 > LA0 - pad / MZ) & (y0 < LA1 + pad / MZ)); o = []
    for r in t.to_pylist():
        r['g'] = togrid(shapely.force_2d(shapely.from_wkb(r['geometry']))); r['name'] = (r.get('names') or {}).get('primary'); o.append(r)
    return o
def ras(geoms, touched=False, w=None, d=None, x0=0, z0=0):
    w = W if w is None else w; d = D if d is None else d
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
