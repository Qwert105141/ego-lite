"""The structures on the lake and around it, read off the orthophoto (pixel of a square crop -> grid metre). Shared by the voxel step and the exported layout."""
import math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely.affinity as aff
def _crop(la, lo, r):
    cx, cz = (lo - 120.252614) * 102790., (22.692108 - la) * 110740.; k = 2 * r / 966
    return lambda x, y: (cx + (x - 483) * k, cz + (y - 483) * k)
D_, Q_, B_, C_ = _crop(22.6805, 120.2925, 75), _crop(22.6823, 120.2932, 130), _crop(22.6847, 120.2958, 110), _crop(22.6886, 120.2988, 170)
PL = dict(
  dragonTower=D_(492, 432), tigerTower=D_(430, 570), dragonHead=D_(368, 418), tigerHead=D_(346, 500),
  zig=[D_(*p) for p in [(8, 352), (100, 328), (112, 412), (187, 341), (187, 445), (265, 367), (265, 470), (340, 508)]], zig2=[D_(265, 380), D_(300, 440), D_(358, 412)],
  spring=Q_(355, 441), autumn=Q_(332, 567), fountain=Q_(250, 490),
  ring=[Q_(*p) for p in [(226, 420), (262, 414), (292, 408), (318, 430), (355, 441), (380, 452), (382, 478), (402, 484), (406, 520), (392, 526), (390, 548), (362, 556), (332, 567), (312, 582), (268, 584), (244, 562), (224, 580)]],
  dragon=[Q_(*p) for p in [(296, 456), (300, 478), (294, 512), (308, 536), (326, 520), (334, 490), (352, 478), (370, 492), (374, 520), (380, 540)]],
  bridge5=[Q_(400, 516), Q_(845, 599)], wuli=Q_(897, 608),
  bridgeN=[B_(392, 306), B_(664, 612)], statue=B_(714, 655), pavN=B_(678, 532), pavS=B_(590, 618), gateN=B_(385, 300),
  hall=C_(580, 262), gateB=C_(628, 170), gateF=C_(493, 420), court=[C_(545, 135), C_(712, 215), C_(575, 470), C_(408, 385)], axisEnd=C_(395, 610), paifang=C_(254, 665), wallM=C_(388, 626),
  zigN=[C_(842, 590), C_(868, 556), C_(886, 590), C_(906, 556), C_(926, 590), C_(946, 556), C_(985, 566)],
  cityGate=(3848.6, 1318.9), eastGate=(3887., 1882.5))
_ln = lambda p, w, c='flat', j='mitre': LineString(p).buffer(w, cap_style=c, join_style=j)
DECKS = dict(   # walkway polygons by paving
  tilepave=unary_union([Point(PL['dragonTower']).buffer(9.6, 6), Point(PL['tigerTower']).buffer(9.2, 6), _ln([PL['dragonTower'], D_(516, 500), PL['tigerTower']], 4.2), _ln([PL['dragonHead'], PL['dragonTower']], 3.4, 'square'), _ln([PL['tigerHead'], PL['tigerTower']], 3.4, 'square'),
    Point(PL['spring']).buffer(6.6, 2), Point(PL['autumn']).buffer(6.6, 2), Point(PL['wuli']).buffer(9.4, 2), Point(PL['statue']).buffer(13.2, 8), _ln([B_(672, 612), PL['statue']], 9, 'square'), _ln([PL['pavN'], PL['pavS']], 3.2), _ln(PL['bridgeN'], 4., 'square'), *[aff.rotate(box(p[0] - 5.4, p[1] - 5.4, p[0] + 5.4, p[1] + 5.4), 48, origin=p) for p in (PL['pavN'], PL['pavS'])]]),
  brickpave=unary_union([_ln(PL['zig'], 1.9), _ln(PL['zig2'], 1.7, 'square'), _ln(PL['ring'], 1.8, 'square'), _ln([PL['bridge5'][0], PL['wuli']], 2.1, 'square'), _ln(PL['zigN'], 1.7, 'square')]))
DECKS['brickpave'] = DECKS['brickpave'].difference(DECKS['tilepave'].buffer(.05))
_a = lambda a, b: math.atan2(b[0] - a[0], b[1] - a[1])
# court of the Confucius temple: centre, turn, size; u runs along the halls, v from the back gate to the front gate
_m = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
_A, _B = _m(*PL['court'][:2]), _m(*PL['court'][2:]); CRY = _a(_A, _B); CW, CD = math.dist(*PL['court'][:2]), math.dist(_A, _B); CC_ = _m(_A, _B)
def court(u, v): return CC_[0] + math.cos(CRY) * u + math.sin(CRY) * v, CC_[1] - math.sin(CRY) * u + math.cos(CRY) * v
def rect(c, ry, w, d): s, k = math.sin(ry), math.cos(ry); return Polygon([(c[0] + k * a * w / 2 + s * b * d / 2, c[1] - s * a * w / 2 + k * b * d / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
TOWH = [4.7, 4.1, 3.9, 3.7, 3.5, 3.3, 3.0]      # storey heights of the twin towers
# the old city: north wall with its gate, east wall polygon comes from the map
NWALL = [_ln([(3814, 1325), (3846.5, 1319.4)], 2.3), _ln([(3855.5, 1317.6), (3885, 1313.4), (3930, 1311.4), (3967, 1314)], 2.3)]
GATES = [('cityGate', '拱辰門', .12, 7), ('eastGate', '鳳儀門', 1.38, 7)]
STN = unary_union([Polygon([(5655, 428), (5735, 392), (5812, 388), (5800, 440), (5775, 495), (5748, 524), (5700, 480)]), Polygon([(5745, 522), (5805, 522), (5800, 560), (5745, 606), (5650, 706), (5560, 724), (5540, 690), (5600, 650), (5660, 620)]), Polygon([(5540, 560), (5575, 585), (5625, 640), (5600, 668), (5540, 690)])])
