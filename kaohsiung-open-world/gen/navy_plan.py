"""Plan of the invented naval base (zone z8, 2048 x 1952 m, local metres). It copies no real installation."""
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
PLAT8 = (-420, 128)                                   # offset of the flight platform: x 140-886, z 140-278
MAIN = unary_union([box(100, 276, 1500, 900), box(884, 200, 1500, 280), box(100, 890, 522, 1082)])
PIERS = [box(x, 890, x + 26, 1130) for x in (700, 900, 1100)] + [box(1260, 890, 1284, 1010)]
PENS = [box(404, z, 530, z + 19) for z in (932, 974, 1016)]                      # flooded slips inside the submarine pens
CAUSE = box(250, 1075, 292, 1250)
LAUNCH = Polygon([(130, 1240), (700, 1240), (780, 1320), (780, 1760), (700, 1840), (200, 1840), (120, 1760), (120, 1250)])
MOLE = LineString([(770, 1540), (1120, 1500), (1500, 1370)]).buffer(11, join_style='mitre', cap_style='flat')
LAND_ = unary_union([MAIN, *PIERS, CAUSE, LAUNCH]).difference(unary_union(PENS))
DOCK = box(1362, 712, 1402, 896)                      # dry dock, floor 5 m down
BUNKER = box(166, 1300, 214, 1340); RAMP = [(214, 1320), (262, 1320)]            # underground launch control, reached by a ramp from the east
SILOS = [(x, z) for z in (1590, 1690) for x in (470, 560, 650)]
PAD = (560, 1400)                                     # the space rocket's launch pad
NODES = dict(a1=(150, 600), a2=(420, 600), a3=(700, 600), a4=(980, 600), a5=(1220, 600), a6=(1460, 600),
    b1=(150, 316), b2=(420, 316), b3=(700, 316), b4=(980, 316), b5=(1220, 316), b6=(1460, 316),
    c1=(150, 866), c0=(271, 866), c2=(420, 866), c3=(700, 866), c4=(980, 866), c5=(1220, 866), c6=(1310, 866),
    g=(1460, 760), h=(1500, 780), i=(1770, 917.85), j=(2110, 1091.44), d1=(271, 1110), d2=(271, 1275), e1=(160, 1275), e2=(430, 1275), e3=(690, 1275), f1=(160, 1500), f2=(300, 1500), f3=(740, 1500), k1=(160, 1800), k2=(430, 1800), k3=(740, 1800), l1=(740, 1330), m1=(430, 1500))
STREETS = [('鐵錨大道', 'secondary', 12, ['a1', 'a2', 'a3', 'a4', 'a5', 'a6'], None), ('北環路', 'tertiary', 9, ['b1', 'b2', 'b3', 'b4', 'b5', 'b6'], None), ('碼頭路', 'tertiary', 9, ['c1', 'c0', 'c2', 'c3', 'c4', 'c5', 'c6'], None),
    ('西營路', 'tertiary', 9, ['b1', 'a1', 'c1'], None), ('司令路', 'tertiary', 9, ['b2', 'a2', 'c2'], None), ('軍械路', 'tertiary', 9, ['b3', 'a3', 'c3'], None), ('營舍路', 'tertiary', 9, ['b4', 'a4', 'c4'], None), ('運動場路', 'tertiary', 9, ['b5', 'a5', 'c5'], None), ('航艦路', 'tertiary', 9, ['b6', 'a6', 'g'], None),
    ('鐵錨大橋', 'primary', 14, ['g', 'h', 'i', 'j'], [2, 2, 2]), ('發射場路', 'tertiary', 9, ['c0', 'd1', 'd2'], None), ('發射場北路', 'tertiary', 9, ['e1', 'd2', 'e2', 'e3'], None), ('發射場西路', 'tertiary', 9, ['e1', 'f1', 'k1'], None), ('發射井路', 'tertiary', 9, ['k1', 'k2', 'k3'], None), ('發射場東路', 'tertiary', 9, ['e3', 'l1', 'f3', 'k3'], None), ('組裝廠路', 'tertiary', 9, ['f1', 'f2', 'm1', 'f3'], None)]
BRIDGE = ((-62., 1028.13), (1203, 1674))             # in z6 metres: the same line carried on past the border
