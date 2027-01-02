"""The part of the window that is built: both districts up to 90 m beyond the line, without the closed land by the coast. Blocks for parallel work, and the island of the invented base in the lake."""
from common import *
import math
MIL = pickle.load(open(f'{GEO}/mil.pkl', 'rb'))
_oc = [r['g'].buffer(0) for r in load('water') if r['class'] == 'ocean']
COAST = unary_union([box(-400, 3300, 620, D + 400), box(-400, 5150, 2690, D + 400), *[p for p in polys(MIL) if p.area > 1e6], *[g.intersection(WIN) for g in _oc]]).buffer(2)      # closed land and everything beyond it: no open sea in this world
PLAY = AREA.difference(COAST.buffer(-130)); PLAY = max(polys(PLAY.buffer(-20).buffer(20)), key=lambda p: p.area); shapely.prepare(PLAY)
BK = 1536; CHN = lambda: [(i, j) for j in range(-(-D // BK)) for i in range(W // BK) if PLAY.intersects(box(i * BK, j * BK, (i + 1) * BK, min(D, (j + 1) * BK)))]
TILES = [(i, j) for j in range(TD) for i in range(TW) if PLAY.intersects(box(i * TILE, j * TILE, (i + 1) * TILE, (j + 1) * TILE))]
# ---- island of the base: origin, u east, v south
LAKE = max((p for r in load('water') if r['name'] == '蓮池潭' for p in polys(r['g'].buffer(0))), key=lambda p: p.area)
IO = (4600, 7830)      # origin of the base's own frame; it lies along the grid, so that its rooms do too
ibox = lambda u0, v0, u1, v1: box(IO[0] + u0, IO[1] + v0, IO[0] + u1, IO[1] + v1)
ISLE = unary_union([ibox(50, 5, 215, 122), ibox(10, 120, 190, 217), ibox(0, 215, 160, 320)]); CAUSE = ibox(213, 104, 320, 117)      # the island and its causeway to the lakeside road
if __name__ == '__main__':
    print('built', round(PLAY.area / 1e6, 1), 'km2, tiles', len(TILES), 'blocks', len(CHN())); print('lake', round(LAKE.area), [round(v) for v in LAKE.bounds])
    print('island', round(ISLE.area), 'inside', LAKE.buffer(-14).contains(ISLE), 'nearest bank', round(ISLE.distance(LAKE.exterior), 1))
