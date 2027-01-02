"""Plan of the invented offshore base (zone z8, 2048 x 1952 m, local metres): decks on piles, fourteen metres above the sea bed line of this model. It copies no real installation."""
import numpy as np
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
PLAT8 = (-420, 128)                                   # offset of the flight platform: x 140-886, z 140-278
MAIN = unary_union([box(100, 276, 1500, 900), box(884, 140, 1500, 280), box(100, 890, 522, 1082)])
STATION = box(1690, 700, 1850, 860); LINK = box(1490, 766, 1696, 794)               # coast guard forward station and the road to it
RIG = box(1700, 1440, 1820, 1560)                                                 # gas platform
TOWERS = [box(x, z, x + 32, z + 32) for x, z in ((28, 150), (1650, 150), (30, 1180), (1010, 1690))]     # outer air defence
LOWP = [box(1744, 850, 1766, 972), box(1752, 1550, 1768, 1616)]                   # low landings of the station and of the rig
PIERS = [box(x, 890, x + 26, 1130) for x in (700, 900, 1100)] + [box(1260, 890, 1284, 1010)]
PENS = [box(404, z, 530, z + 19) for z in (932, 974, 1016)]                      # flooded slips inside the submarine pens
CAUSE = box(250, 1075, 292, 1250)
LAUNCH = Polygon([(130, 1240), (700, 1240), (780, 1320), (780, 1760), (700, 1840), (200, 1840), (120, 1760), (120, 1250)])
LAND_ = unary_union([MAIN, *PIERS, CAUSE, LAUNCH, STATION, LINK, RIG, *TOWERS, *LOWP]).difference(unary_union(PENS))
UP = 6                                                # the decks lie this much above the quays of the harbour
PENB, COURT, PRAMP = (394, 922, 530, 1045), (366, 924, 394, 1045), (306, 974, 366, 990)        # submarine pens, the low yard before their doors, the ramp down to it
def lift(W, D):
    """metres that every column of the window goes up, after everything was built as if on the ground"""
    x, z = np.meshgrid(np.arange(W) + .5, np.arange(D) + .5); L = np.full((D, W), float(UP)); ease = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); inb = lambda b: (x > b[0]) & (x < b[2]) & (z > b[1]) & (z < b[3])
    for p in PIERS: a = p.bounds; m = inb((a[0], 900, a[2], a[3])); L[m] = UP * (1 - ease((z[m] - 900) / (48 if a[3] < 1100 else 62)))
    m = inb((1744, 860, 1766, 972)); L[m] = UP * (1 - ease((z[m] - 860) / 56)); m = inb((1752, 1560, 1768, 1616)); L[m] = UP * (1 - ease((z[m] - 1560) / 40))
    for b in (PENB, COURT): L[inb(b)] = 0
    m = inb(PRAMP); L[m] = UP * (1 - ease((x[m] - 308) / 57)); return L
DOCK = box(1362, 712, 1402, 896)                      # dry dock, floor 5 m down
BUNKER = box(166, 1300, 214, 1340); RAMP = [(214, 1320), (262, 1320)]            # underground launch control, reached by a ramp from the east
SILOS = [(x, z) for z in (1590, 1690) for x in (470, 560, 650)]
PAD = (560, 1400)                                     # the space rocket's launch pad
NODES = dict(a1=(150, 600), a2=(420, 600), a3=(700, 600), a4=(980, 600), a5=(1220, 600), a6=(1460, 600),
    b1=(150, 316), b2=(420, 316), b3=(700, 316), b4=(980, 316), b5=(1220, 316), b6=(1460, 316),
    c1=(150, 866), c0=(271, 866), c2=(420, 866), c3=(700, 866), c4=(980, 866), c5=(1220, 866), c6=(1310, 866),
    g=(1460, 760), h=(1500, 780), i=(1700, 780), j=(1770, 780), d1=(271, 1110), d2=(271, 1275), e1=(160, 1275), e2=(430, 1275), e3=(690, 1275), f1=(160, 1500), f2=(300, 1500), f3=(740, 1500), k1=(160, 1768), k2=(430, 1768), k3=(740, 1768), l1=(740, 1330), m1=(430, 1500))
STREETS = [('鐵錨大道', 'secondary', 12, ['a1', 'a2', 'a3', 'a4', 'a5', 'a6'], None), ('北環路', 'tertiary', 9, ['b1', 'b2', 'b3', 'b4', 'b5', 'b6'], None), ('碼頭路', 'tertiary', 9, ['c1', 'c0', 'c2', 'c3', 'c4', 'c5', 'c6'], None),
    ('西營路', 'tertiary', 9, ['b1', 'a1', 'c1'], None), ('司令路', 'tertiary', 9, ['b2', 'a2', 'c2'], None), ('軍械路', 'tertiary', 9, ['b3', 'a3', 'c3'], None), ('營舍路', 'tertiary', 9, ['b4', 'a4', 'c4'], None), ('運動場路', 'tertiary', 9, ['b5', 'a5', 'c5'], None), ('航艦路', 'tertiary', 9, ['b6', 'a6', 'g'], None),
    ('海巡聯絡道', 'tertiary', 9, ['g', 'h', 'i', 'j'], None), ('發射場路', 'tertiary', 9, ['c0', 'd1', 'd2'], None), ('發射場北路', 'tertiary', 9, ['e1', 'd2', 'e2', 'e3'], None), ('發射場西路', 'tertiary', 9, ['e1', 'f1', 'k1'], None), ('發射井路', 'tertiary', 9, ['k1', 'k2', 'k3'], None), ('發射場東路', 'tertiary', 9, ['e3', 'l1', 'f3', 'k3'], None), ('組裝廠路', 'tertiary', 9, ['f1', 'f2', 'm1', 'f3'], None)]
