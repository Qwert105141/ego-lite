"""Open-air public places laid out by hand from the aerial photographs of 2024/25: 潮境公園, 和平島公園 and the old hill batteries.

Positions are read off the photographs; what lies hidden under trees or cannot be made out from above is schematic, and the directory says so. Called at the end of public.Maker.grounds."""
import math
import numpy as np
from scipy import ndimage as nd
from shapely.geometry import LineString, Point, Polygon, box
class Site:
    def __init__(s, M, x0, z0, k): s.M, s.K, s.LM, s.o, s.k = M, M.K, M.LM, (x0 - M.X0, z0 - M.Z0), k
    def p(s, x, y): return s.o[0] + x * s.k, s.o[1] + y * s.k      # pixels of the crop the place was traced from -> cells of the block
    def poly(s, *P): return Polygon([s.p(*q) for q in P])
    def line(s, *P): return LineString([s.p(*q) for q in P])
    def disc(s, x, y, r): return Point(s.p(x, y)).buffer(r, 32)
    def mask(s, q, keep=True):
        m = s.K['ras']([q]); return m & (s.K['BID'] == 0) & ~s.K['water'] & ~(s.K['road'] if keep else False)
    def surf(s, q, name, keep=True, trees=False):
        m = s.mask(q, keep); s.K['S'][m] = s.K['ID'][name]
        if not trees: s.K['NOTREE'] |= s.K['ras']([q.buffer(1.5)])
        return m
    def clear(s, q): s.K['NOTREE'] |= s.K['ras']([q])
    def wall(s, l, w, h, mat, top=None, y=None):
        q = l.buffer(w / 2, cap_style='flat', join_style='mitre'); m, sub, x0, z0 = s.K['cellmask'](q)
        if not m.any(): return
        z, x = np.nonzero(m); V, g = s.K['V'], s.K['g']
        for a, b in zip(z + z0, x + x0):
            y0 = 8 + int(round(float(g[a, b]))) if y is None else 1; y1 = y0 + h if y is None else y; c = V[a, b, y0:y1]; c[c == 0] = s.K['ID'][mat]
            if top: V[a, b, y1 - 1] = s.K['ID'][top]
        s.K['FINE'].append((q, m, x0, z0)); s.clear(q.buffer(2))
    def prop(s, k, x, y, a=0., up=0., *r):
        X, Z = s.p(x, y)
        if 0 <= X < s.M.w and 0 <= Z < s.M.w: s.M.prop(k, X, Z, a, 8 + float(s.K['g'][int(Z), int(X)]) + up, *r)
    def pit(s, x, y, r, mat='stone', floor='rubble'):
        """a round gun position: a sunken floor inside a ring of cut stone"""
        q = s.disc(x, y, r); g = s.K['g']; m = s.K['ras']([q.buffer(1.2)])
        if not m.any(): return
        lv = float(np.median(g[m])); g[m] = lv; i = s.K['ras']([q]); g[i] = lv - 1.; s.K['S'][i] = s.K['ID'][floor]; s.wall(LineString(list(q.buffer(.6).exterior.coords)), 1.3, 1, mat); s.clear(q.buffer(7)); s.prop('gunring', x, y, 0, 0, round(r * .55, 1))
def chaojing(M):      # 潮境公園, traced from crop 6697,1595 (.1719 m a pixel)
    s = Site(M, 6697, 1595, .1719); g, K = s.K['g'], s.K; park = s.poly((60, 330), (100, 230), (190, 130), (400, 0), (560, 0), (520, 270), (330, 760), (230, 1020), (-20, 1290), (-170, 1290), (-60, 1100), (60, 700))
    s.surf(park, 'grass'); s.surf(s.disc(270, 322, 34).intersection(s.poly((95, 100), (480, 100), (480, 420), (330, 520), (95, 340))), 'tilepave'); s.surf(s.poly((410, 0), (560, 0), (516, 270), (330, 760), (235, 1010), (222, 1000), (310, 745), (490, 270), (535, 40), (410, 20)), 'paver')
    for a, b in (((590, 20), (440, 560)), ((606, 30), (455, 575))): s.surf(s.line(a, b).buffer(1.1), 'boardwalk')
    for l in (((95, 498), (180, 520), (260, 522), (350, 490), (410, 440), (455, 350)), ((350, 500), (360, 560), (330, 640), (250, 700), (120, 745)), ((120, 745), (190, 800), (230, 900)), ((60, 790), (150, 770), (240, 740))): s.surf(s.line(*l).buffer(.9), 'paver')
    for l in (((135, 240), (160, 285)), ((165, 215), (185, 240)), ((195, 180), (215, 225)), ((240, 180), (272, 205)), ((310, 135), (345, 185)), ((375, 160), (450, 290))): s.surf(s.line(*l).buffer(.6), 'boardwalk')
    # the stand: an arc of steps with its back to the sea, and the round stage it looks at
    cx, cz = s.p(300, 312); zz, xx = np.mgrid[0:M.w, 0:M.w] + .5; r = np.hypot(xx - cx, zz - cz); a = np.arctan2(zz - cz, xx - cx); m = (r > 15.4) & (r < 22.4) & (a > math.radians(-127)) & (a < math.radians(-19))
    if m.any():
        f = K['ras']([s.disc(270, 322, 36)]) & ~K['road']; lv = float(np.median(g[f])); g[f] += (lv - g[f]) * .9; g[m] = lv + np.clip((r[m] - 15.4) * .42, 0, 2.6); K['S'][m] = K['ID']['granite_dk']; X, Z = s.p(300, 312); M.prop('stand', X, Z, 0., 8 + lv, 15.6, 7, -126, -20)
        s.surf(s.disc(318, 350, 11.5), 'granite'); s.prop('stage', 318, 350, math.radians(-40), 0, 10.6); s.surf(s.disc(213, 400, 7.6), 'stonebeige'); s.prop('nautilus', 213, 400, math.radians(150)); s.surf(s.disc(212, 497, 2.6), 'granite_dk')
    for i, (x, y, a) in enumerate(((95, 850, .5), (135, 905, .9), (165, 850, .2), (120, 960, 1.3), (180, 930, .7))): s.prop('broom', x, y, a + 3.5, 0, 5.2 + i % 3)
    for i, (x, y, a) in enumerate(((20, 1060, .3), (52, 1085, .5), (34, 1120, .15))): s.prop('fishart', x, y, a, 0, 1 + .25 * (i % 2))
    for x, y in ((110, 640), (330, 600), (150, 1010), (420, 300)): s.prop('bench', x, y, 1.9)
    s.prop('infob', 92, 520, 0.)
def heping(M):      # 和平島公園, traced from crop 2565,-445 (.2344 m a pixel)
    s = Site(M, 2565, -445, .2344); K = s.K
    # the sea water pool: low walls on the reef around the basin, a cross wall, the deck of the life guards
    for l in (((375, 175), (470, 295)), ((195, 468), (115, 370)), ((115, 370), (180, 295)), ((180, 315), (250, 430)), ((180, 295), (330, 205)), ((330, 205), (375, 175))): s.wall(s.line(*l), 1.8, 0, 'concrete', y=7)
    q = s.poly((100, 165), (150, 145), (260, 140), (285, 128), (330, 130), (365, 168), (330, 200), (180, 290), (140, 245)); m, sub, x0, z0 = K['cellmask'](q)
    if m.any(): z, x = np.nonzero(m); z += z0; x += x0; h = 5 + (nd.gaussian_filter(M.rng().random((M.w, M.w)), 2.2)[z, x] > .5); K['V'][z, x, 1:5] = K['ID']['rock_dark']; k = h > 5; K['V'][z, x, 5] = K['ID']['rock']; K['V'][z[k], x[k], 6] = K['ID']['rock']
    s.prop('guard', 345, 408, math.radians(-32)); s.surf(s.poly((190, 540), (505, 340), (480, 295), (160, 515)), 'boardwalk'); s.surf(s.poly((235, 575), (450, 395), (500, 420), (560, 520), (520, 590), (420, 640), (310, 700), (270, 660)), 'sand'); s.surf(s.poly((240, 520), (440, 385), (450, 395), (290, 560)), 'paver')
    for x, y, L in ((288, 556, 10), (398, 490, 24), (458, 432, 10), (312, 562, 11), (425, 498, 30), (470, 452, 11)): s.prop('tentw', x, y, math.radians(-33), 0, L, 2.6, 2.5)
    c = Site(M, 2595, -295, .1719); K['NOTREE'] |= K['ras']([c.disc(297, 345, 30)])
    c.surf(c.disc(297, 345, 27.), 'tilepave'); c.surf(c.disc(297, 345, 19.9), 'stonebeige')
    for r in (19.6, 10.2): M.ring(c.disc(297, 345, r), 40, 1)
    c.surf(c.disc(297, 345, 10), 'granite_dk'); c.prop('plazac', 297, 345); lawn = c.poly((395, 260), (480, 210), (640, 180), (900, 120), (980, 330), (1060, 480), (860, 560), (560, 500), (400, 430)); c.surf(lawn, 'grass')
    for l in (((440, 205), (460, 260), (520, 290), (570, 370), (568, 450)), ((440, 420), (500, 430), (640, 430))): c.surf(c.line(*l).buffer(.8), 'paver')
    w = Site(M, 2594, -430, .40625); w.surf(w.poly((400, 170), (435, 130), (500, 170), (480, 200), (410, 265)), 'turf_a')
    for x, y, a in ((440, 155, -1.45), (428, 170, -1.45), (418, 185, -1.45), (477, 193, .2), (462, 205, .2), (450, 217, .2), (416, 243, -1.1), (405, 255, -1.1)): w.prop('tentw', x, y, a, 0, 5, 3, 2.4)
    w.prop('tentw', 423, 211, 0., 0, 10, 10, 3.6)
def dawulun(M):      # 大武崙砲台, crop -2963,-95 (.34375)
    s = Site(M, -2963, -95, .34375); s.clear(s.poly((285, 250), (440, 270), (505, 312), (440, 345), (350, 375), (300, 360)))
    for l, h in ((((300, 268), (370, 281), (432, 290), (488, 315)), 3), (((488, 315), (444, 332), (432, 292)), 2)): s.wall(s.line(*l), 1.4, h, 'stone')
    s.surf(s.line((330, 345), (372, 318), (430, 322), (470, 318)).buffer(1.6), 'dirt'); yard = s.poly((306, 335), (350, 322), (372, 345), (330, 366)); s.surf(yard, 'dirt')
    for l in (((312, 336), (350, 325)), ((350, 325), (367, 344)), ((367, 344), (345, 354)), ((330, 361), (312, 336)), ((331, 331), (348, 352))): s.wall(s.line(*l), 1., 2, 'rock')
    s.surf(s.line((250, 160), (300, 262), (330, 345)).buffer(1.2), 'dirt'); s.surf(s.line((145, 115), (190, 130), (245, 158), (300, 95)).buffer(1.6), 'dirt')
    for x, y in ((182, 262), (208, 236), (242, 238), (270, 262)): s.pit(x, y, 4.2)
    s.surf(s.line((470, 322), (500, 380), (540, 440)).buffer(1.), 'paver'); s.prop('infob', 505, 425, .4); s.prop('bench', 352, 312, .2)
def ganziliao(M):      # 槓子寮砲台, crop 4397,1539 (.4375)
    s = Site(M, 4397, 1539, .4375); s.surf(s.poly((60, 145), (80, 120), (105, 105), (122, 115), (118, 145)), 'dirt'); s.surf(s.poly((322, 305), (345, 300), (392, 345), (392, 360), (335, 335)), 'grass'); s.surf(s.poly((287, 345), (318, 340), (322, 365), (292, 380)), 'dirt')
    s.surf(s.line((105, 130), (160, 90), (210, 125), (295, 200), (305, 270), (330, 310), (385, 350), (455, 385), (462, 430), (475, 505)).buffer(1.1), 'dirt')
    for x, y in ((196, 112), (222, 138), (292, 205), (300, 240), (340, 314), (366, 338)): s.pit(x, y, 4.6)
    for l in (((289, 347), (317, 342)), ((317, 342), (321, 364)), ((321, 364), (294, 378)), ((291, 368), (289, 347)), ((303, 345), (306, 372))): s.wall(s.line(*l), 1., 2, 'stone')
    for l in (((62, 146), (82, 121), (104, 107)), ((104, 107), (121, 117), (117, 144)), ((88, 146), (62, 146))): s.wall(s.line(*l), 1.1, 2, 'stone')
    s.prop('infob', 470, 470, .5)
def shenaokeng(M):      # 深澳坑砲台, crop 4570,4620 (.34375)
    s = Site(M, 4570, 4620, .34375); s.surf(s.poly((62, 225), (95, 208), (125, 240), (118, 270), (80, 258)), 'dirt'); s.surf(s.poly((190, 510), (200, 470), (230, 460), (235, 485), (200, 540)), 'dirt'); s.surf(s.line((110, 245), (190, 200), (268, 215), (275, 250)).buffer(1.1), 'dirt'); s.surf(s.line((215, 480), (262, 425), (275, 250)).buffer(1.1), 'dirt')
    for x, y in ((262, 222), (274, 252), (252, 440), (270, 418)): s.pit(x, y, 4.)
    for l in (((64, 226), (94, 210)), ((94, 210), (120, 238)), ((120, 238), (114, 262)), ((100, 262), (64, 226))): s.wall(s.line(*l), 1., 2, 'stone')
    s.prop('infob', 180, 215, .5)
def lake(M): s = Site(M, 0, 0, 1); s.prop('deckview', -2984, 838, .4); s.prop('bench', -2952, 866, 2.); s.prop('infob', -2990, 846, 1.)
SITES = [((6600, 1550, 6880, 1860), chaojing), ((2540, -470, 2860, -150), heping), ((-2980, -110, -2740, 120), dawulun), ((4380, 1530, 4680, 1840), ganziliao), ((4550, 4600, 4760, 4840), shenaokeng), ((-3040, 800, -2900, 900), lake)]
def run(M):
    for b, f in SITES:
        if box(*b).intersects(box(M.X0, M.Z0, M.X0 + M.w, M.Z0 + M.w)): f(M)
