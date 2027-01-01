"""Shared helpers: projection, data loading, rasterising. 1 cell = 1 m, x east, z south."""
import os, numpy as np, pyarrow.parquet as pq, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point
from shapely.ops import unary_union, substring
import shapely.affinity as aff
from rasterio.features import rasterize
GEO = os.environ.get('KL_GEO') or './geo'; OUT = os.environ.get('KL_OUT', 'out')
W, D, H, G = 5824, 2048, 200, 7      # Zuoying: open sea and harbour mouth in the west, Lotus Pond and the high-speed rail station in the east
LA1, LO0, MX, MZ = 22.692108, 120.252614, 102790., 110740.; LA0, LO1 = LA1 - D / MZ, LO0 + W / MX
QC = 11      # exported outlines are stored in 1/11 m: 16 bits then reach 5957 m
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

# ---- fixed plan of this window
OFFSHORE = (-540, 1268)      # navybase.py is written in its own frame; this is where the invented island stands in the open sea south of the harbour mouth
CARRIER = (860 - 1695, 1540)
def at(p, o=OFFSHORE): return shapely.transform(p, lambda c: c + np.array(o, float))
# land inside the real base and barracks: public maps leave it blank, so does this world. Only the shoreline is real; the grey sheds and trees in it are filler at random places
MIL = Polygon([(900, -40), (3455, -40), (3455, 262), (3490, 300), (3520, 352), (3625, 352), (3640, 455), (3755, 455), (3785, 552), (3668, 625), (3483, 762), (3492, 1228), (3200, 1202), (2905, 1172), (2640, 1168), (2628, 1192), (2815, 1194), (2835, 1300), (2790, 1480), (2920, 1484), (2925, 1595), (3085, 1592), (3100, 1830), (3106, 2100), (900, 2100)]).difference(box(2610, 772, 2905, 1172))
LINK = [(955, 1328), (1185, 1328), (1330, 1396), (1560, 1482), (1900, 1498), (2250, 1436), (2500, 1262), (2640, 1180)]      # invented road from the end of Jieshou Road to the island
# hand-built places: no mapped house may stand in them (x0, z0, x1, z1)
LMZ = [(4072, 1262, 4120, 1318)]
def surface_rail():
    """tracks at ground level: the underground line and the metro are left out"""
    o = []
    for r in load('segment'):
        if r['subtype'] != 'rail' or r['class'] == 'subway': continue
        fl = {v for q in (r['rail_flags'] or []) for v in (q['values'] or [])}
        if 'is_tunnel' in fl or 'is_abandoned' in fl: continue
        o += [q for q in lines(r['g'].intersection(WIN)) if q.length > 8]
    return o
