"""The part of the window that is built: both districts up to 90 m beyond the line, without the closed land by the coast. Blocks for parallel work, and the island of the invented base in the lake."""
from common import *
import math
MIL = pickle.load(open(f'{GEO}/mil.pkl', 'rb'))
_oc = [r['g'].buffer(0) for r in load('water') if r['class'] == 'ocean']
COAST = unary_union([box(-400, 3300, 620, D + 400), box(-400, 5150, 2690, D + 400), *[p for p in polys(MIL) if p.area > 1e6], *[g.intersection(WIN) for g in _oc]]).buffer(2)      # closed land and everything beyond it: no open sea in this world
PLAY = AREA.difference(COAST.buffer(-130)); PLAY = max(polys(PLAY.buffer(-20).buffer(20)), key=lambda p: p.area); shapely.prepare(PLAY)
BK = 1536; CHN = lambda: [(i, j) for j in range(-(-D // BK)) for i in range(W // BK) if PLAY.intersects(box(i * BK, j * BK, (i + 1) * BK, min(D, (j + 1) * BK)))]
TILES = [(i, j) for j in range(TD) for i in range(TW) if PLAY.intersects(box(i * TILE, j * TILE, (i + 1) * TILE, (j + 1) * TILE))]
# ---- island of the base: origin, u across the lake (east), v along the shore (south)
LAKE = max((p for r in load('water') if r['name'] == '蓮池潭' for p in polys(r['g'].buffer(0))), key=lambda p: p.area)
BC, BA = (4742., 7985.), math.radians(-19); BU, BV = (math.cos(BA), -math.sin(BA)), (math.sin(BA), math.cos(BA))      # u turned a little so that v follows the eastern shore
def bp(u, v): return BC[0] + BU[0] * u + BV[0] * v, BC[1] + BU[1] * u + BV[1] * v
def bbox(u0, v0, u1, v1): return Polygon([bp(u0, v0), bp(u1, v0), bp(u1, v1), bp(u0, v1)])
ISLE = bbox(-100, -135, 54, 125).buffer(-10, join_style='mitre').buffer(10, quad_segs=1); CAUSE = bbox(50, -66.5, 143, -53.5)      # the island and its causeway to the lakeside road
if __name__ == '__main__':
    print('built', round(PLAY.area / 1e6, 1), 'km2, tiles', len(TILES), 'blocks', len(CHN())); print('lake', round(LAKE.area), [round(v) for v in LAKE.bounds])
    for v in range(-170, 200, 20): print(v, ''.join('#' if LAKE.contains(Point(bp(u, v))) else '.' for u in range(-260, 200, 8)))
