"""Real map data -> world data. usage: world.py GEO_DIR OUT_DIR
Axes: x = east, z = south, metres, origin 120.2940E 22.6830N. Ground pieces never overlap, so nothing z-fights in the distance."""
import sys, json, math, numpy as np, pyarrow.parquet as pq, shapely, shapely.wkb as wkb, shapely.affinity as aff
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union, linemerge
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
G, OUT = sys.argv[1], sys.argv[2]
LO, LA, KX, KZ = 120.2940, 22.6830, 102790., 110740.
W0, E0, N0, S0 = -822, 822, -996, 996          # detailed box
R = np.random.default_rng(7)
P = lambda lo, la: ((lo-LO)*KX, -(la-LA)*KZ)
def tf(g): return shapely.transform(g, lambda a: np.c_[(a[:, 0]-LO)*KX, -(a[:, 1]-LA)*KZ])
def rd(n): return pq.read_table(f'{G}/{n}.parquet').to_pylist()
def nm(r): return (r['names'] or {}).get('primary') if r.get('names') else None
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) for p in polys(p)] if hasattr(g, 'geoms') else []
def lines(g):
    if g.is_empty: return []
    if g.geom_type in ('LineString', 'LinearRing'): return [LineString(g.coords)]
    return [q for p in getattr(g, 'geoms', []) for q in lines(p)]
BOX = box(W0, N0, E0, S0); BIG = box(-1430, -1660, 1230, 1660)
# ---------- landmark layout, read off the orthophoto (pixel -> metre)
def crop(la, lo, r):
    cx, cz = P(lo, la); k = 2*r/966
    return lambda x, y: (cx+(x-483)*k, cz+(y-483)*k)
D, Q, B, C = crop(22.6805, 120.2925, 75), crop(22.6823, 120.2932, 130), crop(22.6847, 120.2958, 110), crop(22.6886, 120.2988, 170)
L = dict(
  dragonTower=D(492, 432), tigerTower=D(430, 570), dragonHead=D(368, 418), tigerHead=D(346, 500),
  zig=[D(*p) for p in [(8, 352), (100, 328), (112, 412), (187, 341), (187, 445), (265, 367), (265, 470), (340, 508)]], zig2=[D(265, 380), D(300, 440), D(358, 412)],
  spring=Q(355, 441), autumn=Q(332, 567), fountain=Q(250, 490),
  ring=[Q(*p) for p in [(226, 420), (262, 414), (292, 408), (318, 430), (355, 441), (380, 452), (382, 478), (402, 484), (406, 520), (392, 526), (390, 548), (362, 556), (332, 567), (312, 582), (268, 584), (244, 562), (224, 580)]],
  dragon=[Q(*p) for p in [(296, 456), (300, 478), (294, 512), (308, 536), (326, 520), (334, 490), (352, 478), (370, 492), (374, 520), (380, 540)]],
  bridge5=[Q(400, 516), Q(845, 599)], wuli=Q(897, 608),
  bridgeN=[B(392, 306), B(664, 612)], statue=B(714, 655), pavN=B(678, 532), pavS=B(590, 618), gateN=B(385, 300),
  hall=C(580, 262), gateB=C(628, 170), gateF=C(493, 420), court=[C(545, 135), C(712, 215), C(575, 470), C(408, 385)], axisEnd=C(395, 610), paifang=C(254, 665), wallM=C(388, 626),
  zigN=[C(842, 590), C(868, 556), C(886, 590), C(906, 556), C(926, 590), C(946, 556), C(985, 566)],
  # the published point of the north gate falls inside a row of houses, so it stands on the lawn beside the lane
  cityGate=[-363.8, 345.9], eastGate=P(120.29045, 22.6751), start=D(-14, 262))
d2 = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1])
decks = unary_union([
  LineString(L['zig']).buffer(1.7, cap_style='flat', join_style='mitre'), LineString(L['zig2']).buffer(1.5, cap_style='square', join_style='mitre'),
  Point(L['dragonTower']).buffer(9.6, 6), Point(L['tigerTower']).buffer(9.2, 6), LineString([L['dragonTower'], D(516, 500), L['tigerTower']]).buffer(4.2, cap_style='flat', join_style='mitre'),
  LineString([L['dragonHead'], L['dragonTower']]).buffer(3.4, cap_style='square'), LineString([L['tigerHead'], L['tigerTower']]).buffer(3.4, cap_style='square'),
  LineString(L['ring']).buffer(1.6, cap_style='square', join_style='mitre'), Point(L['spring']).buffer(6.6, 2), Point(L['autumn']).buffer(6.6, 2),
  LineString([L['bridge5'][0], L['wuli']]).buffer(1.9, cap_style='square'), Point(L['wuli']).buffer(9.4, 2),
  LineString(L['bridgeN']).buffer(4.0, cap_style='square'), Point(L['statue']).buffer(13.2, 8), LineString([B(672, 612), L['statue']]).buffer(9, cap_style='square'),
  LineString([L['pavN'], L['pavS']]).buffer(3.2, cap_style='flat'), *[aff.rotate(box(p[0]-5.4, p[1]-5.4, p[0]+5.4, p[1]+5.4), 48, origin=p) for p in (L['pavN'], L['pavS'])],
  LineString(L['zigN']).buffer(1.5, cap_style='square', join_style='mitre')])
# ---------- water
wat = [(nm(r), r.get('class'), tf(wkb.loads(r['geometry']))) for r in rd('water')]
lake = unary_union([g for n, c, g in wat if n == '蓮池潭']).buffer(0)
isl = [tf(wkb.loads(r['geometry'])) for r in rd('land') if r.get('class') == 'islet']
isl = unary_union([g for g in isl if g.geom_type in ('Polygon', 'MultiPolygon')] + [Point(C(770, 580)).buffer(17), ])
lake = lake.difference(isl).simplify(.5)
ponds = unary_union([g.buffer(0) for n, c, g in wat if n != '蓮池潭' and g.geom_type in ('Polygon', 'MultiPolygon') and c in ('pond', 'water', 'wastewater', 'lake', 'basin') or c == 'wetland']).intersection(BIG).difference(lake.buffer(6))
print('lake', round(lake.area), 'ponds', round(ponds.area))
# ---------- roads
Wd = dict(trunk=15, primary=15, secondary=13, tertiary=12, residential=7.2, unclassified=8.4, living_street=5, service=4.2, unknown=4)
Nw = {'左營大路': 13, '蓮潭路': 9.6, '勝利路': 11.5, '環潭路': 8, '新庄仔路': 10.5, '左營下路': 7, '店仔頂路': 8, '崇德路': 12, '孔營路': 9, '明潭路': 9, '介壽路': 11, '華夏路': 15, '翠華路': 13.5}
roads, foot = [], []
for r in rd('segment'):
    if r['subtype'] != 'road': continue
    g = tf(wkb.loads(r['geometry']));  c = r['class'] or 'unknown'; n = nm(r)
    if not g.intersects(BIG): continue
    if c in Wd:
        w = Nw.get(n, Wd[c]) if c != 'service' or n not in Nw else 5
        lv = max([x['value'] for x in (r['level_rules'] or [])] or [0])
        roads.append(dict(g=g, c=c, n=n, w=w, lv=lv))
    elif c in ('footway', 'path', 'cycleway', 'pedestrian'): foot.append((c, n, g))
bl = []
for r in rd('building'):
    g = tf(wkb.loads(r['geometry'])).buffer(0)
    if g.is_empty or not g.intersects(BIG): continue
    for p in polys(g): bl.append(dict(g=p, c=r['class'], n=nm(r), f=r['num_floors'] or (r['height'] and r['height']/3.2)))
skip = ('龍塔', '虎塔', '五里亭', '高雄左營孔子廟', '文昌祠', '鳳山縣舊城北門', '鳳山縣舊城東門--鳳儀門', '廁所')
keep = [L['dragonTower'], L['tigerTower'], L['spring'], L['autumn'], L['wuli'], L['statue'], L['pavN'], L['pavS'], L['paifang']]
conf = Polygon(L['court']).buffer(12); lakeB = lake.buffer(1)
bl = [b for b in bl if b['n'] not in skip and not any(b['g'].distance(Point(p)) < 7 for p in keep) and b['g'].centroid.distance(conf) > 0 and b['g'].intersection(lakeB).area < .2*b['g'].area and b['c'] not in ('roof', 'shelter')]
bu = unary_union([b['g'] for b in bl])
ground_roads = [r for r in roads if r['lv'] <= 0 or r['n'] in ('翠華路',)]
road = unary_union([r['g'].buffer(r['w']/2, cap_style='round', join_style='round', quad_segs=4) for r in ground_roads])
road = road.difference(bu.buffer(.6)).difference(lake.buffer(1.2)).buffer(-.7).buffer(1.4, quad_segs=3).buffer(-.7).intersection(BIG).simplify(.12)
road = unary_union([p for p in polys(road) if p.area > 60])
majors = unary_union([r['g'].buffer(r['w']/2) for r in ground_roads if r['c'] in ('primary', 'tertiary', 'trunk') or r['n'] in Nw])
walk = majors.buffer(3).intersection(BIG).difference(road).difference(bu).difference(lake.buffer(.7))
coping = lake.buffer(.7, join_style='mitre').difference(lake).difference(road)
prom = lake.buffer(4.3).difference(lake.buffer(.7, join_style='mitre')).difference(road).difference(bu)
prom = unary_union([prom, unary_union([g.buffer(1.3) for c, n, g in foot]).intersection(BIG).difference(road).difference(bu).difference(lake.buffer(.7))]).buffer(0)
walk = walk.difference(prom)
# plazas: temple squares and the pagoda forecourt
plz = unary_union([Polygon([B(170, 420), B(355, 118), B(470, 95), B(540, 230), B(520, 330), B(430, 420), B(330, 465), B(200, 450)]), Point(D(110, 660)).buffer(17), Polygon([D(-30, 420), D(40, 470), D(60, 520), D(-20, 560), D(-70, 480)]),
  Polygon([C(520, 440), C(470, 440), C(360, 640), C(330, 760), C(430, 800), C(480, 660)]), Polygon(L['court']).buffer(7, join_style='mitre')]).difference(lake.buffer(.7)).difference(road).difference(bu)
prom, walk = prom.difference(plz), walk.difference(plz)
parks = [tf(wkb.loads(r['geometry'])).buffer(0) for r in rd('land_use') if r.get('class') in ('park', 'nature_reserve', 'grass', 'religious', 'garden', 'recreation_ground', 'pitch', 'stadium') or r.get('subtype') in ('park', 'protected', 'recreation', 'golf')]
woods = [tf(wkb.loads(r['geometry'])).buffer(0) for r in rd('land') if r.get('class') in ('wood', 'forest', 'grass', 'grassland', 'scrub', 'wetland', 'shrubbery') or r.get('subtype') in ('forest', 'grass', 'wetland', 'shrub')]
hill = unary_union([tf(wkb.loads(r['geometry'])).buffer(0) for r in rd('land') if nm(r) == '壽山國家自然公園(大小龜山園區)']).buffer(-2)
allhard = unary_union([road, lake.buffer(.7, join_style='mitre'), prom, walk, plz])
# canopy and lawn from the orthophoto
ph = np.asarray(Image.open(f'{G}/photo.png').convert('RGB').resize((1645, 2005), Image.BOX)).astype(float)
pw, phh = 1645, 2005; px0, pz0 = (120.286-LO)*KX, -(22.692-LA)*KZ
r_, g_, b_ = ph[..., 0], ph[..., 1], ph[..., 2]; lum = ph.mean(2)
veg = ((g_ - r_ > 7) & (g_ - b_ > 0) & (lum < 125)); tree = veg & (lum < 84)
from scipy import ndimage as nd
tree = nd.binary_opening(nd.median_filter(tree.astype(np.uint8), 5) > 0, iterations=1); vegs = nd.binary_closing(nd.median_filter(veg.astype(np.uint8), 5) > 0, iterations=2)
import cv2
def vec(m, eps):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    return unary_union([Polygon([(px0+q[0][0]+.5, pz0+q[0][1]+.5) for q in c]).buffer(0).simplify(eps) for c in cs if len(c) > 8 and cv2.contourArea(c) > 60])
green = unary_union([*parks, *woods, vec(vegs, 1.2)]).intersection(BIG).difference(allhard).difference(bu).difference(ponds).difference(hill)
green = unary_union([p for p in polys(green.buffer(-.4).buffer(.4)) if p.area > 12]).simplify(.25)
hillG = hill.difference(road).difference(lake.buffer(4.4)).difference(bu)
yard = BIG.difference(unary_union([allhard, green, ponds, hillG])).simplify(.1)
decks = decks.difference(lake.buffer(.7, join_style='mitre').exterior.buffer(.01)) if False else decks.intersection(lake.buffer(.02))
layers = dict(road=road, walk=walk, prom=prom, coping=coping, plaza=plz, grass=green, yard=yard, deck=decks, hill=hillG)
def q(pts): return [int(round(v*10)) for p in pts for v in p[:2]]
def pj(g, a=1.2): return [[q(p.exterior.coords[:-1])]+[q(i.coords[:-1]) for i in p.interiors if Polygon(i).area > .5] for p in polys(g) if p.area > a]
# ---------- class raster, 0.5 m: collision, footsteps, grass, minimap
MW, MH = (E0-W0)*2, (S0-N0)*2
im = Image.new('L', (MW, MH), 6); dr = ImageDraw.Draw(im)
def fill(g, v):
    for p in polys(g.intersection(BOX)):
        t = Image.new('1', (MW, MH)) if len(p.interiors) else None; pt = lambda c: [((x-W0)*2, (z-N0)*2) for x, z in c]
        if t:
            dd = ImageDraw.Draw(t); dd.polygon(pt(p.exterior.coords), fill=1)
            for i in p.interiors: dd.polygon(pt(i.coords), fill=0)
            im.paste(v, (0, 0), t)
        else: dr.polygon(pt(p.exterior.coords), fill=v)
CL = dict(water=1, road=2, walk=3, prom=4, plaza=5, yard=6, grass=7, deck=8, building=9, coping=10, hill=11, pond=1)
for k, g in (('grass', green), ('hill', hillG), ('walk', walk), ('prom', prom), ('plaza', plz), ('road', road), ('building', bu), ('water', lake), ('pond', ponds), ('coping', coping), ('deck', decks)): fill(g, CL[k])
im.save(f'{OUT}/mask.png', optimize=True); M = np.asarray(im)
def cls(x, z):
    i, j = int((x-W0)*2), int((z-N0)*2); return int(M[j, i]) if 0 <= i < MW and 0 <= j < MH else 0
# ---------- buildings: split block-sized outlines into street houses
old = lambda c: c.x < 330 and c.y < (520 if c.x < -330 else 420)
out = []
def add(p, kind, fl, n=None):
    p = p.simplify(.25)
    if p.area < 9 or p.geom_type != 'Polygon': return
    out.append([kind, int(fl), q(shapely.geometry.polygon.orient(p, 1).exterior.coords[:-1])] + ([n] if n else []))
def floors(a, c): return int(np.clip(R.normal(3.1 if a < 120 else 3.6, .9), 1, 6))
SPLIT = 0
for b in bl:
    g, c, n, f = b['g'], b['c'], b['n'], b['f']; a = g.area; ce = g.centroid; inb = BOX.contains(ce)
    t = n or ''
    if c == 'temple' or any(k in t for k in ('宮', '廟', '寺', '堂')) and c != 'school': add(g, 4, f or 1, t); continue
    if c in ('school', 'university'): add(g, 3, f or (4 if a > 300 else 1), n); continue
    if f and f >= 8: add(g, 5, f, n); continue
    if t.startswith('高雄物產館') or c == 'retail': add(g, 2, f or 2, n); continue
    mr = g.minimum_rotated_rectangle; co = list(mr.exterior.coords); e1, e2 = d2(co[0], co[1]), d2(co[1], co[2]); solid = a/max(mr.area, 1)
    if n is None and a > 150 and old(ce) and max(e1, e2) > 9 and f is None:
        if a > 900 and solid > .8 and R.random() < .1: add(g, 6, 1); continue
        SPLIT += 1; u = (np.array(co[1])-co[0])/e1 if e1 > e2 else (np.array(co[2])-co[1])/e2; v = np.array([-u[1], u[0]]); Ln, Wn = max(e1, e2), min(e1, e2)
        o = np.array(mr.centroid.coords[0]); rows = max(1, round(Wn/13)); s = -Ln/2; w = R.uniform(4.2, 5.8)
        for rr in range(rows):
            s = -Ln/2; w = R.uniform(4.2, 5.6)
            while s < Ln/2-2:
                ww = min(w*R.choice([1, 1, 1, 1.5]), Ln/2-s) if Ln/2-s-w > 3 else Ln/2-s
                t0, t1 = -Wn/2+Wn/rows*rr, -Wn/2+Wn/rows*(rr+1)
                cell = Polygon([o+u*s+v*t0, o+u*(s+ww)+v*t0, o+u*(s+ww)+v*t1, o+u*s+v*t1]).intersection(g)
                for p in polys(cell): add(p, 0, floors(p.area, ce))
                s += ww
        continue
    if inb or a > 140: add(g, 1 if a > 170 else 0, f or (floors(a, ce) if a < 400 or old(ce) else R.integers(4, 9)) , n)
# the outline data is thin in the old settlement; line its lanes with street houses where the photo shows roofs, not trees
tr = shapely.STRtree([Polygon(np.array(b[2]).reshape(-1, 2)/10) for b in out]); new = []; blocked = shapely.prepared.prep(unary_union([road, green.buffer(-1), plz, hill, prom.buffer(.3), walk]))
def vegf(p):
    x, z = p.centroid.coords[0]; i, j = int(x-px0), int(z-pz0); return vegs[max(0, j-4):j+5, max(0, i-4):i+5].mean() if 5 < i < pw-5 and 5 < j < phh-5 else 1
n0 = len(out)
for r in sorted(ground_roads, key=lambda r: -r['w']):
    g = r['g']
    if g.length < 12 or r['c'] in ('primary', 'trunk'): continue
    for sd in (1, -1):
        s = R.uniform(1, 4)
        while s < g.length-4:
            w = R.uniform(4.1, 5.7); p, p2 = g.interpolate(s), g.interpolate(min(s+w, g.length)); m = p.distance(p2)
            if m < 3 or not old(p) or not BOX.contains(p): s += w; continue
            u = np.array([(p2.x-p.x)/m, (p2.y-p.y)/m]); v = np.array([-u[1], u[0]])*sd; o = np.array([p.x, p.y])+v*(r['w']/2+(3.5 if r['n'] in Nw or r['c'] == 'tertiary' else .9)); dep = R.uniform(10, 15)
            for k in range(2):
                a = o+v*(k*(dep+.6)); lot = Polygon([a, a+u*m, a+u*m+v*dep, a+v*dep])
                if lake.distance(lot) < 9 or conf.intersects(lot) or blocked.intersects(lot) or vegf(lot) > .3 or len(tr.query(lot, 'intersects')) or any(q_.intersects(lot) for q_ in new[-60:]): break
                new.append(lot.buffer(-.03, join_style='mitre')); s += 0
            s += m+(R.uniform(1, 4) if R.random() < .07 else 0)
keepN = []; nt = shapely.STRtree(new); dead = set()
for i, p in enumerate(new):
    if i in dead: continue
    keepN.append(p); dead |= {int(j) for j in nt.query(p.buffer(-.25), 'intersects') if j > i}
for p in keepN: add(p, 0, floors(p.area, p.centroid))
print('infill', len(out)-n0); bu = unary_union([bu, *keepN]); fill(unary_union(keepN), CL['building']); im.save(f'{OUT}/mask.png', optimize=True); M = np.asarray(im)
print('buildings', len(out), 'split', SPLIT)
# ---------- trees from canopy
dist = nd.distance_transform_edt(tree); T = []; occ = np.zeros(tree.shape, bool)
ys, xs = np.nonzero(tree); o = np.argsort(-dist[ys, xs]+R.random(len(ys))*1.6); yy, xx = np.ogrid[:phh, :pw]
hp = shapely.prepared.prep(hill)
for i in o:
    y, x = ys[i], xs[i]
    if occ[y, x]: continue
    wx, wz = px0+x+R.random(), pz0+y+R.random(); on = hp.contains(Point(wx, wz)); rad = float(np.clip(dist[y, x]*1.05+1.2, 2.2, 5.6))*R.uniform(.85, 1.15)
    gp = rad*(1.55 if not on else 1.75); y0, y1, x0_, x1_ = max(0, int(y-gp)), int(y+gp+1), max(0, int(x-gp)), int(x+gp+1)
    k = cls(wx, wz)
    if k in (6, 7, 11, 5, 3, 4, 0): 
        occ[y0:y1, x0_:x1_] |= ((yy[y0:y1]-y)**2+(xx[:, x0_:x1_]-x)**2) < gp*gp; T.append([wx, wz, rad])
sh = lake.exterior if lake.geom_type == 'Polygon' else max(polys(lake), key=lambda p: p.area).exterior; mainlake = Polygon(sh)
trees = []
for x, z, r in T:
    p = Point(x, z); ds = sh.distance(p); u = R.random(); k = cls(x, z)
    # 0 banyan 1 flame tree 2 royal palm 3 madagascar almond 4 golden shower 5 willow 6 coconut
    if k == 11: s = 0 if u < .7 else 3
    elif ds < 7: s = 5 if u < .38 else 6 if u < .55 else 0 if u < .82 else 4
    elif ds < 32: s = 0 if u < .4 else 1 if u < .58 else 3 if u < .75 else 4 if u < .85 else 6
    else: s = 0 if u < .46 else 3 if u < .7 else 1 if u < .84 else 4 if u < .93 else 2
    trees += [int(x*10), int(z*10), int(min(r, 3.2 if s in (2, 5, 6) else 9)*10), s]
_gx, _gz = L['cityGate']
trees = [v for i in range(0, len(trees), 4) for v in trees[i:i+4] if not (abs(trees[i]/10-_gx) < 23 and abs(trees[i+1]/10-_gz) < 8 or abs(trees[i]/10-_gx) < 6 and abs(trees[i+1]/10-_gz) < 30)]
print('trees', len(trees)//4)
# ---------- props along lines
P_ = {}
def put(k, x, z, a=0, s=1, v=0): P_.setdefault(k, []).extend([int(round(x*20)), int(round(z*20)), int(round((a % (2*math.pi))*1000)), int(s*100), int(v)])
def along(line, step, jit, fn, start=0):
    s = start+step*.5; i = 0
    while s < line.length-.5:
        p = line.interpolate(s); p2 = line.interpolate(min(s+.4, line.length)); dx, dz = p2.x-p.x, p2.y-p.y; m = math.hypot(dx, dz) or 1; fn(p.x, p.y, dx/m, dz/m, i); i += 1; s += step*(1+R.uniform(-jit, jit))
ang = lambda dx, dz: math.atan2(dx, dz)
# balustrade on decks, steel rail on the lake edge; openings where decks meet land or each other
def rail(line, k, L0):
    for ln in lines(line):
        co = np.array(ln.coords)
        for a, b in zip(co, co[1:]):
            m = np.linalg.norm(b-a)
            if m < .5: continue
            n = max(1, round(m/L0)); d = (b-a)/m
            for i in range(n):
                c = a+(b-a)*(i+.5)/n; put(k, c[0], c[1], ang(d[0], d[1]), m/n/L0)
inner = decks.buffer(-.18, join_style='mitre'); open_ = unary_union([Point(p).buffer(3.2) for p in (L['dragonHead'], L['tigerHead'])])
for p in polys(inner): rail(p.exterior.difference(lake.exterior.buffer(1.3) if lake.geom_type == 'Polygon' else sh.buffer(1.3)).difference(open_), 'balus', 1.8); [rail(LineString(i.coords), 'balus', 1.8) for i in p.interiors if Polygon(i).area > 6]
edge = lake.buffer(.35, join_style='mitre'); el = [LineString(p.exterior.coords) for p in polys(edge)]
seg = max(el, key=lambda l: l.length).simplify(.6).difference(decks.buffer(1.6))
for ln in lines(seg):
    along(ln, 60, 0, lambda x, z, a, b, i: None)
    n = int(ln.length//60)+1
    for i in range(n):
        if R.random() < .72 or Point(ln.interpolate(i*60)).distance(Point(L['start'])) < 220: rail(shapely.ops.substring(ln, i*60, min((i+1)*60-1.2, ln.length)), 'rail', 2.0)
pl = LineString(lake.buffer(2.6).exterior.coords if lake.geom_type == 'Polygon' else mainlake.buffer(2.6).exterior.coords)
pin = LineString((mainlake).buffer(4.75).exterior.coords)
ok = lambda x, z, *k: cls(x, z) in k
def lampP(x, z, a, b, i):
    if ok(x, z, 4, 7, 5, 3): put('lampG', x, z, ang(-b, a), R.uniform(.96, 1.05), i % 2)
along(pin, 17, .06, lampP)
def bench(x, z, a, b, i):
    if ok(x, z, 7, 4, 5) and not any(d2((x, z), p) < 12 for p in keep):
        put('bench', x, z, ang(-b, a)+R.uniform(-.06, .06), 1, i % 3)
        if i % 2 == 0: put('bin', x+a*1.9, z+b*1.9, ang(-b, a), 1)
along(LineString(mainlake.buffer(5.3).exterior.coords), 27, .22, bench)
def lowL(x, z, a, b, i):
    if ok(x, z, 7, 4): put('bollardL', x, z, 0, R.uniform(.95, 1.05))
along(LineString(mainlake.buffer(4.5).exterior.coords), 8.5, .12, lowL, 3)
def shrub(x, z, a, b, i):
    if ok(x, z, 7) : put('shrub', x+R.uniform(-.4, .4), z+R.uniform(-.4, .4), R.uniform(0, 6), R.uniform(.7, 1.35), R.integers(0, 4))
for off, st in ((5.9, 1.5), (7.6, 2.6)): along(LineString(mainlake.buffer(off).exterior.coords), st, .35, shrub)
def lotus(x, z, a, b, i):
    if R.random() < .75 and ok(x, z, 1) and Point(x, z).distance(decks) > 2: put('lotus', x, z, R.uniform(0, 6), R.uniform(.7, 1.4), R.integers(0, 3))
wl = [lines(LineString(mainlake.buffer(-o).exterior.coords if mainlake.buffer(-o).geom_type == 'Polygon' else max(polys(mainlake.buffer(-o)), key=lambda p: p.area).exterior.coords))[0] for o in (1.6, 2.7, 3.9, 5.2)]
rng = [Point(Q(250, 560)).buffer(60), Point(D(60, 250)).buffer(38), Point(B(120, 520)).buffer(70), Point(C(600, 760)).buffer(75), Point(P(120.2985, 22.6850)).buffer(60)]; zone = unary_union(rng)
for ln in wl:
    for g in lines(ln.intersection(zone)): along(g, 1.7, .4, lotus)
# street lamps, trees in grates, parked scooters, poles along roads
done = []
def lampR(x, z, a, b, i, w):
    sd = 1 if i % 2 else -1
    for s in (sd, -sd):
        X, Z = x-b*s*(w/2+.7), z+a*s*(w/2+.7)
        if ok(X, Z, 3, 6, 7, 4, 5) and not any(d2((X, Z), q) < 17 for q in done): done.append((X, Z)); put('lampR', X, Z, ang(b*s, -a*s), R.uniform(.97, 1.05), 0); return
for r in ground_roads:
    if r['c'] in ('primary', 'tertiary', 'trunk') or r['n'] in Nw or r['c'] == 'residential': along(r['g'], 27, .07, lambda x, z, a, b, i, w=r['w']: lampR(x, z, a, b, i, w) if BOX.contains(Point(x, z)) else None)
pdone = []
def pole(x, z, a, b, i, w):
    for s in (1, -1):
        X, Z = x-b*s*(w/2+.25), z+a*s*(w/2+.25)
        if ok(X, Z, 6, 3) and not any(d2((X, Z), q) < 14 for q in pdone): pdone.append((X, Z)); put('pole', X, Z, ang(a, b), R.uniform(.9, 1.08), 0); return
for r in ground_roads:
    if r['c'] in ('service', 'residential', 'unknown') and r['n'] not in ('翠華路', '環潭路') and r['g'].length > 30: along(r['g'], 31, .1, lambda x, z, a, b, i, w=r['w']: pole(x, z, a, b, i, w) if BOX.contains(Point(x, z)) and x < 400 else None)
def scoot(x, z, a, b, i, w):
    for s in (1, -1):
        if R.random() < .55: continue
        X, Z = x-b*s*(w/2-.55), z+a*s*(w/2-.55); nb = cls(x-b*s*(w/2+4.4), z+a*s*(w/2+4.4))
        if ok(X, Z, 2) and nb == 9:
            for k in range(R.integers(1, 6)): put('scooter', X+a*k*.78, Z+b*k*.78, ang(b*s, -a*s)+R.normal(0, .09)+.25*s, 1, R.integers(0, 6))
for r in ground_roads:
    if r['c'] in ('residential', 'tertiary', 'unclassified') and r['n'] not in ('翠華路', '環潭路', '楠海路'): along(r['g'], 9, .3, lambda x, z, a, b, i, w=r['w']: scoot(x, z, a, b, i, w) if BOX.contains(Point(x, z)) else None)
def pcar(x, z, a, b, i, w):
    s = 1; X, Z = x-b*s*(w/2-1.05), z+a*s*(w/2-1.05)
    if R.random() < .4 and ok(X, Z, 2) and ok(X+a*2, Z+b*2, 2) and ok(X-a*2, Z-b*2, 2) and not any(abs(p-X) < 5.2 and abs(q_-Z) < 5.2 for p, q_ in cars): cars.append((X, Z)); put('car', X, Z, ang(a, b)+R.normal(0, .02), 1, R.integers(0, 40))
cars = []
for r in ground_roads:
    if r['w'] >= 8 and r['c'] not in ('primary', 'trunk'): along(r['g'], 11, .2, lambda x, z, a, b, i, w=r['w']: pcar(x, z, a, b, i, w) if BOX.contains(Point(x, z)) else None)
# curb line faces, manholes, drains
def man(x, z, a, b, i, w):
    if ok(x, z, 2): put('manhole', x-b*R.uniform(-1.6, 1.6), z+a*R.uniform(-1.6, 1.6), R.uniform(0, 6), 1, R.integers(0, 3))
    X, Z = x-b*(w/2-.28), z+a*(w/2-.28)
    if i % 2 == 0 and ok(X, Z, 2): put('drain', X, Z, ang(a, b), 1)
for r in ground_roads: along(r['g'], 24, .3, lambda x, z, a, b, i, w=r['w']: man(x, z, a, b, i, w) if BOX.contains(Point(x, z)) else None)
def srv(x, z, a, b, i): 
    if ok(x, z, 3, 4, 5, 6): put(['hydrant', 'ebox', 'sign', 'planter', 'sign', 'ebox'][i % 6], x, z, ang(-b, a), R.uniform(.95, 1.06), R.integers(0, 8))
for p in polys(road.buffer(1.1)):
    if p.area > 500: along(LineString(p.exterior.coords), 34, .3, srv); [along(LineString(i.coords), 34, .3, srv) for i in p.interiors if Polygon(i).area > 900]
# YouBike stations at their mapped places
for r in rd('infrastructure'):
    g = tf(wkb.loads(r['geometry'])).centroid; c = r.get('class')
    if not BOX.contains(g): continue
    if c in ('bicycle_rental', 'bus_stop'):
        ln = min((x for x in ground_roads if x['g'].distance(g) < 45 and x['w'] > 6.9), key=lambda x: x['g'].distance(g), default=None)
        if not ln: continue
        s = ln['g'].project(g); p, p2 = ln['g'].interpolate(s), ln['g'].interpolate(min(s+.5, ln['g'].length)); m = p.distance(p2) or 1; dx, dz = (p2.x-p.x)/m, (p2.y-p.y)/m; sd = 1 if (g.x-p.x)*-dz+(g.y-p.y)*dx > 0 else -1
        for o in (1.5, 2.2, 3.2):
            X, Z = p.x-dz*sd*(ln['w']/2+o), p.y+dx*sd*(ln['w']/2+o)
            if ok(X, Z, 3, 4, 5, 6, 7): put('youbike' if c == 'bicycle_rental' else 'busstop', X, Z, ang(dz*sd, -dx*sd), 1, 0); break
# stalls and lantern strings near the temples on the route
start = Point(L['start']); 
for (cx, cz), n, r0 in ((D(-26, 300), 4, 1), (Q(212, 470), 5, 1), (B(230, 330), 7, 1)): 
    for i in range(n*6):
        X, Z = cx+R.normal(0, 13), cz+R.normal(0, 13)
        if ok(X, Z, 5, 3, 4, 6) and ok(X+1.6, Z, 5, 3, 4, 6) and ok(X-1.6, Z, 5, 3, 4, 6) and ok(X, Z+1.4, 5, 3, 4, 6) and ok(X, Z-1.4, 5, 3, 4, 6) and lake.distance(Point(X, Z)) > 5.2 and not any(d2((X, Z), (p/20, q_/20)) < 4 for p, q_ in zip(P_.get('stall', [])[0::5], P_.get('stall', [])[1::5])):
            nr = road.exterior if road.geom_type == 'Polygon' else road; pt = shapely.ops.nearest_points(road, Point(X, Z))[0]; put('stall', X, Z, ang(pt.x-X, pt.y-Z), 1, R.integers(0, 8))
            if len(P_['stall'])//5 >= sum((4, 5, 7)[:1+[4, 5, 7].index(n)]): break
# crossings: where footways meet roads of the lake street, plus junction legs
xw = []
for r in ground_roads:
    if r['w'] < 8: continue
    g = r['g']
    for o in ground_roads:
        if o is r or o['w'] < 6.5 or not o['g'].intersects(g): continue
        for s in ([g.project(p) for p in (getattr(g.intersection(o['g']), 'geoms', [g.intersection(o['g'])])) if p.geom_type == 'Point']):
            for sg in (1, -1):
                s2 = s+sg*(o['w']/2+3.6)
                if 2 < s2 < g.length-2:
                    p, p2 = g.interpolate(s2), g.interpolate(min(s2+.3, g.length)); m = p.distance(p2) or 1; dx, dz = (p2.x-p.x)/m, (p2.y-p.y)/m
                    if BOX.contains(p) and not any(d2((p.x, p.y), (q_[0], q_[1])) < 9 for q_ in xw) and ok(p.x-dz*(r['w']/2-1), p.y+dx*(r['w']/2-1), 2) and ok(p.x+dz*(r['w']/2-1), p.y-dx*(r['w']/2-1), 2): xw.append((p.x, p.y, dx, dz, r['w'], sg))
for s in (.12, .2, .38, .6, .8): 
    for r in ground_roads:
        if r['n'] == '蓮潭路' and r['g'].length > 60:
            p, p2 = r['g'].interpolate(s, normalized=True), r['g'].interpolate(s+.003, normalized=True); m = p.distance(p2) or 1
            if not any(d2((p.x, p.y), (q_[0], q_[1])) < 25 for q_ in xw): xw.append((p.x, p.y, (p2.x-p.x)/m, (p2.y-p.y)/m, r['w'], 0))
sig = []
for x in xw:
    if x[5] != 0 and x[4] >= 9 and not any(d2(x, y) < 13 for y in sig): sig.append(x)
for x in sig: put('signal', x[0]-x[3]*(x[4]/2+.8)*-x[5], x[1]+x[2]*(x[4]/2+.8)*-x[5], ang(x[2]*x[5], x[3]*x[5]), 1, 1 if abs(x[2]) > abs(x[3]) else 0)
# ---------- walk paths for pedestrians
paths = [q(l.simplify(.4).coords) for l in lines(LineString(mainlake.buffer(2.4).exterior.coords).difference(decks.buffer(3).buffer(0) if False else Point(0, 9e9).buffer(1)))]
wk = [q(l.simplify(.4).coords) for l in lines(unary_union([LineString(p.exterior.coords) for p in polys(majors.buffer(1.7).difference(lake.buffer(4)))]+[LineString(i.coords) for p in polys(majors.buffer(1.7).difference(lake.buffer(4))) for i in p.interiors if i.length > 90]).intersection(BOX)) if l.length > 40]
dk = [q(L['zig'][:]), q(L['ring']), q([*L['bridge5']]), q([*L['bridgeN']])]
RD = [[q(r['g'].simplify(.15).coords), int(r['w']*10), dict(primary=3, trunk=3, tertiary=2, residential=1, unclassified=1).get(r['c'], 0), r['n'] or '', r['lv']] for r in ground_roads if r['g'].intersects(BIG)]
# overpasses of the expressway
OV = [[q(r['g'].simplify(.3).coords), int(r['w']*10)] for r in roads if r['lv'] > 0 and r['c'] in ('trunk',)]
# ---------- terrain: Gueishan inside the park outline, far mountains outside
dz = np.load(f'{G}/dem.npz'); Dm = np.clip(dz['D'], 0, 400)
def dem(x, z):
    lo, la = LO+x/KX, LA-z/KZ; n = 2**int(dz['z'])*256; px = (lo+180)/360*n-dz['x0']; py = (1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-dz['y0']
    return nd.map_coordinates(Dm, [np.atleast_1d(py), np.atleast_1d(px)], order=1, mode='nearest')
hx0, hz0, hx1, hz1 = [int(v) for v in hill.bounds]; hs = 6; gx, gz = np.arange(hx0-hs, hx1+2*hs, hs), np.arange(hz0-hs, hz1+2*hs, hs)
Hh = np.zeros((len(gz), len(gx)))
for j, z in enumerate(gz):
    for i, x in enumerate(gx):
        p = Point(x, z)
        if hill.contains(p): e = hill.exterior.distance(p) if hill.geom_type == 'Polygon' else min(h.exterior.distance(p) for h in hill.geoms if h.contains(p)); Hh[j, i] = max(0, float(dem(x, z)[0])-9)*min(1, e/34)**1.15+.15
Hh = nd.gaussian_filter(Hh, .8); Hh[Hh < .4] = np.minimum(Hh[Hh < .4], .15); print('hill max', Hh.max())
fs = 75; fx, fz = np.arange(-3900, 4900, fs), np.arange(-5600, 4300, fs); XX, ZZ = np.meshgrid(fx, fz); F = dem(XX.ravel(), ZZ.ravel()).reshape(XX.shape); F = nd.gaussian_filter(F, .5); F = np.where(F > 24, F-20, F*.0)
inn = (XX > -1500) & (XX < 1300) & (ZZ > -1720) & (ZZ < 1720); F[inn] = 0; print('far max', F.max())
json.dump(dict(box=[W0, N0, E0, S0], big=[-1430, -1660, 1230, 1660], L={k: [[round(a, 2) for a in p] for p in v] if isinstance(v[0], (tuple, list)) else [round(a, 2) for a in v] for k, v in L.items()},
  ground={k: pj(g) for k, g in layers.items()}, lake=pj(lake), ponds=pj(ponds), b=out, t=trees, p=P_, xw=[[round(v, 2) for v in x] for x in xw], roads=RD, over=OV, paths=paths, walks=wk, dk=dk,
  hill=dict(x=int(gx[0]), z=int(gz[0]), s=hs, w=len(gx), h=len(gz), d=[int(v*10) for v in Hh.ravel()]), far=dict(x=int(fx[0]), z=int(fz[0]), s=fs, w=len(fx), h=len(fz), d=[int(v) for v in F.ravel()])),
  open(f'{OUT}/world.json', 'w'), separators=(',', ':'), ensure_ascii=False)
import os; print('json', os.path.getsize(f'{OUT}/world.json')//1024, 'KB mask', os.path.getsize(f'{OUT}/mask.png')//1024, 'KB', {k: len(v)//5 for k, v in P_.items()}, 'xw', len(xw), 'sig', len(sig), 'start', L['start'], 'cls', cls(*L['start']))
