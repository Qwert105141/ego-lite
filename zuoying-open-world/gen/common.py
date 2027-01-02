"""Shared helpers: projection, data loading, rasterising. 1 cell = 1 m, x east, z south. The window holds all of Zuoying and Nanzih districts."""
import os, json, pickle, numpy as np, pyarrow.parquet as pq, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point
from shapely.ops import unary_union, substring
import shapely.affinity as aff
from rasterio.features import rasterize
GEO = os.environ.get('KL_GEO') or './geo'; OUT = os.environ.get('KL_OUT', 'out')
W, D, H, G = 9216, 11776, 256, 7
OX, OZ = 48, 7248      # hand-built places (landmarks.py, statues.py ...) are written in the frame of the first map; this is where its corner lies here
MX, MZ = 102790., 110740.; LO0 = 120.252614 - OX / MX; LA1 = 22.692108 + OZ / MZ; LA0, LO1 = LA1 - D / MZ, LO0 + W / MX
TILE = 512; TW, TD = W // TILE, D // TILE      # the page loads the world in tiles of this size
QC = 64      # outlines are stored per tile in 1/64 m, measured from 256 m before the corner of the tile
WIN = box(0, 0, W, D)
BW, BD, BPAD = 1536, 1472, 40      # sheets of the downloaded maps
def togrid(g): return shapely.transform(g, lambda c: np.c_[(c[:, 0] - LO0) * MX, (LA1 - c[:, 1]) * MZ])
_cache = {}
def load(n):
    if n in _cache: return _cache[n]
    o = []
    for r in pq.read_table(f'{GEO}/{n}.parquet').to_pylist():
        g = togrid(shapely.force_2d(shapely.from_wkb(r['geometry'])))
        if g.intersects(WIN): r['g'] = g; r['name'] = (r.get('names') or {}).get('primary'); o.append(r)
    _cache[n] = o; return o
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
# ---- the two districts
ADM = {k.split('|')[0]: shapely.from_wkt(v) for k, v in json.load(open(f'{GEO}/adm.json')).items()}
CITY = unary_union(list(ADM.values())); CITY = max(polys(CITY), key=lambda p: p.area); EDGE = 90      # streets are built this far beyond the district line
AREA = CITY.buffer(EDGE); shapely.prepare(AREA); shapely.prepare(CITY)
