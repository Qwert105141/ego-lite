"""Buildings: mapped footprints first, then frontage lots wherever the photo shows built-up land."""
from common import *
import pickle, math, collections, json
from PIL import Image
from scipy import ndimage as nd
from s2_shadow import run
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(717)
A = np.load(f'{GEO}/s4a.npz'); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); P1 = np.asarray(Image.open(f'{GEO}/PHOTO2025_1.png').convert('RGB')).astype('f4'); veg = np.load(f'{GEO}/s1.npz')['veg']
water, road, foot, deck = A['water'], A['road'], A['foot'], A['deck']; lu = load('land_use'); inf = load('infrastructure')
B = []      # {p: polygon, f: floors, h: metres, k: kind, n: name, roof: name, src}
BIG = {'基隆塔', '基隆燈塔', '光華塔', '大佛禪院', '主普壇', '基隆美術館', '基隆車站（南站）', '基隆車站（北站）', '球子山燈塔', '中正公園牌樓', '大佛禪寺山門', '舊基隆車站雕花雨棚月台', '信二防空洞', '仙洞巖', '虎仔山大船入港迴車塔', '海港大樓', '基隆關稅大廈', '西二西三碼頭倉庫', '基港大樓', 'EAST COAST by BREEZE', '國門廣場玻璃屋', '麗都蝶客花園'}
KNOWN = {'國泰人壽大樓': 12, '基隆長榮桂冠酒店': 18, '基隆市政府': 4, '基隆市議會': 5, '東方帝景': 24, '世紀首席': 22, '基隆新光人壽大樓': 14, '親民大樓': 12, '明德大樓': 11, '至善大樓': 9, '仁愛市場大樓': 7, '博愛市場大樓': 11, '北都大飯店': 12, '第一商業銀行': 7, '土地銀行大樓': 11, '臺灣銀行': 3, '基隆二信銘傳商業大樓': 12, '欣隆大樓': 12, '忠孝大樓': 7, '基隆郵局': 5, '合作金庫基隆大樓': 7, '圖資大樓': 8, '崇上樓': 7, '華帥海景飯店': 9, '基隆港務警察總隊': 4, '中正國宅': 5, '仁正國宅': 5, '鑽石商城': 5, '明德商場': 4, '港埠工程處': 3}
def med(p):
    x0, z0, x1, z1 = [int(v) for v in p.bounds]; x0, z0 = max(0, x0), max(0, z0); m = ras(p.buffer(-.8), w=x1 - x0 + 2, d=z1 - z0 + 2, x0=x0, z0=z0); a = P1[z0:z0 + m.shape[0], x0:x0 + m.shape[1]]; m = m[:a.shape[0], :a.shape[1]]
    return np.median(a[m], 0) if m.any() else np.array([140, 140, 140.])
def roofc(c):
    r, g, b = c; l = (r + g + b) / 3
    if r > b + 22 and r > g + 10: return 'roof_orange' if g > b + 4 and l > 115 else 'roof_red'
    if b > r + 38 and b > g + 8: return 'roof_blue'
    if g > r + 20 and g > b + 4: return 'roof_green'
    if l > 192: return 'roof_white'
    if l > 150: return 'roof_tin' if rng.random() < .55 else 'roof_gray'
    return 'roof_gray'
port = unary_union([r['g'].buffer(0) for r in lu if r['class'] in ('industrial', 'brownfield', 'construction', 'railway', 'naval_base', 'base', 'military', 'barracks')] + [r['g'].buffer(0) for r in inf if r['class'] == 'pier' and r['g'].area > 0] + [r['g'].buffer(0) for r in inf if r['class'] == 'plant'])
mil = unary_union([r['g'].buffer(0) for r in lu if r['subtype'] == 'military'] + [r['g'].buffer(0) for r in lu if '海軍' in (r['name'] or '')])
occ = water | road | deck | A['embank'] | A['plat'] | A['bw']
seen = []
rows = sorted(load('building'), key=lambda r: -(r['name'] is not None) * 1e6 - r['g'].area)
bid = np.zeros((D, W), 'i4')
for r in rows:
    for p in polys(r['g'].buffer(0).simplify(.4)):
        if p.area < 14 or not WIN.buffer(-3).contains(p): continue
        n = r['name']; p = Polygon(p.exterior)
        x0, z0, x1, z1 = [int(v) for v in p.bounds]; m = ras(p, w=x1 - x0 + 2, d=z1 - z0 + 2, x0=x0, z0=z0); sub = np.s_[z0:z0 + m.shape[0], x0:x0 + m.shape[1]]; t = m.sum()
        if t == 0 or (bid[sub][m] > 0).mean() > .35 or water[sub][m].mean() > .3: continue
        if not n and (road[sub][m]).mean() > .45: continue
        if mil.intersects(p) and mil.intersection(p).area > .5 * p.area: kind = 'mil'
        elif r['class'] in ('industrial', 'warehouse', 'hangar', 'garage') or port.intersection(p).area > .6 * p.area: kind = 'port'
        elif r['class'] in ('school', 'university', 'dormitory', 'library') or r['subtype'] == 'education': kind = 'school'
        elif r['class'] in ('temple', 'shrine') or (n and n[-1] in '廟宮寺堂' and r['class'] != 'church' and '紀念' not in n and '榮光' not in n): kind = 'temple'
        elif r['class'] == 'church': kind = 'church'
        elif r['class'] in ('roof', 'shed', 'service', 'shelter', 'carport'): kind = 'shed'
        else: kind = 'town'
        c = med(p); a = p.area; f = r['num_floors'] or KNOWN.get(n); est = not f
        if not f:
            if kind in ('port', 'mil'): f = 3 if a > 200 else 1
            elif kind == 'school': f = 4 if a > 350 else 2
            elif kind in ('temple', 'church'): f = 2
            elif kind == 'shed': f = 1
            else:
                sh = run(p, -.99, .1) if a > 150 else 0; f = 5 if a > 160 else int(rng.choice([2, 3, 4, 4])); f = max(f, min(14, round(sh / 1.5))) if sh > 6 else f
                if a > 900 and f < 7: f = 7
        B.append(dict(p=p, f=int(f), k=kind, n=n, c=c, roof=roofc(c), src='osm' if n or r['num_floors'] else 'ml', est=est, a=a)); bid[sub][m] = len(B); occ[sub] |= m
print('mapped', len(B), collections.Counter(b['k'] for b in B), flush=True)

# ---- lots
no = unary_union([r['g'].buffer(1) for r in lu if r['class'] in ('school', 'university', 'pitch', 'track', 'park', 'plaza', 'pedestrian', 'cemetery', 'recreation_ground', 'marina', 'stadium', 'playground', 'grass', 'hospital')] + [r['g'].buffer(1) for r in inf if r['class'] in ('parking', 'parking_space', 'substation', 'motorcycle_parking', 'bus_station', 'platform') and r['g'].area > 0] + [port] + [mil] + [box(330, 2935, 440, 3060)])
rail = unary_union([r['g'].buffer(3.4) for r in load('segment') if r['subtype'] == 'rail' and '臨港' not in (r['name'] or '')])
blk = occ | ras(no) | ras(rail) | nd.binary_dilation(foot) | nd.binary_dilation(bid > 0)
blk |= nd.binary_dilation(road, iterations=1)
harb = unary_union([q for q in polys(K['sea']) if q.area > 60000]); dh = nd.distance_transform_edt(~nd.binary_opening(ras(harb), iterations=16)); blk |= dh < 45
blk |= nd.binary_dilation(water, iterations=11) | ras([Polygon([(395, 2240), (525, 2225), (620, 2440), (440, 2760), (395, 2760), (470, 2560), (462, 2430)]), box(285, 2925, 345, 3010), Polygon([(540, 1785), (612, 1785), (655, 1990), (600, 2005)]), box(728, 1525, 792, 1742), box(655, 1800, 704, 1970), Polygon([(105, 3080), (165, 3080), (150, 3210), (90, 3420), (60, 3300)])])
vfr = nd.uniform_filter(veg.astype('f4'), 41); L2 = nd.uniform_filter(P1.mean(-1), 7); blk |= (vfr > .33) & (L2 < 116)
yy = np.hypot(*np.gradient(nd.gaussian_filter(A['g'], 3))) > .75; free = ~blk & ~yy
vf = nd.uniform_filter(veg.astype('f4'), 5) > .5; ok = free & ~vf
l1 = nd.gaussian_filter(P1.mean(-1), 1); sat = P1.max(-1) - P1.min(-1)
from matplotlib.path import Path
def cells(q):
    x0, z0 = np.floor(q.min(0)).astype(int); x1, z1 = np.ceil(q.max(0)).astype(int) + 1
    if x0 < 3 or z0 < 3 or x1 > W - 3 or z1 > D - 3: return None
    X, Z = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1)); m = Path(q).contains_points(np.c_[X.ravel() + .5, Z.ravel() + .5]); return Z.ravel()[m], X.ravel()[m]
def tryq(q, need):
    c = cells(q)
    if c is None or len(c[0]) < 12: return None
    return c if ok[c].mean() >= need else None
lots = []
def put(q, c, front, row):
    ok[c] = False; free[c] = False; lots.append((q, front, row))
def rect(o, u, n, w, d0, d1): return np.array([o + n * d0, o + u * w + n * d0, o + u * w + n * d1, o + n * d1])
segs = [(s, s['g'].simplify(1.2)) for s in K['S'] if not s['foot'] and s['s'] not in ('sidewalk', 'crosswalk', 'parking_aisle') and not any(v for v in s['lv'])]
segs.sort(key=lambda t: -t[0]['w'])
for row, need in ((0, .8), (1, .82), (2, .85)):
    for s, g in segs:
        P = np.array(g.coords)
        for a, b in zip(P[:-1], P[1:]):
            L = np.hypot(*(b - a))
            if L < 6: continue
            u = (b - a) / L; hw = s['w'] / 2 + (2.6 if s['w'] > 8 else 1.3)
            for sd in (1, -1):
                n = np.array([-u[1], u[0]]) * sd; t = 1.
                while t < L - 4.2:
                    w = float(rng.choice([4.6, 5, 5, 5.6, 6.4, 7.4])); w = min(w, L - t); done = 0
                    for d in ((15, 12, 9.5) if row == 0 else (11, 8.5)):
                        o = a + u * t; off = hw + row * 15.8; q = rect(o, u, n, w, off, off + d); c = tryq(q, need)
                        if c: put(q, c, n * -1, row); done = 1; break
                    t += w if done else 1.6
                    if done and rng.random() < .12: t += 1.4
print('frontage', len(lots), flush=True)
# what is left between them: small houses that follow the nearest street
rs = np.zeros((D, W), 'f4'); ang = np.zeros((D, W), 'f4'); from rasterio.features import rasterize
sh = []
for s, g in segs:
    P = np.array(g.coords)
    for a, b in zip(P[:-1], P[1:]):
        if np.hypot(*(b - a)) > 2: sh.append((LineString([a, b]), math.atan2(b[1] - a[1], b[0] - a[0]) + 10))
ar = rasterize(sh, out_shape=(D, W), all_touched=True, dtype='float32', fill=0); ix = nd.distance_transform_edt(ar == 0, return_distances=True, return_indices=True); ang = ar[ix[1][0], ix[1][1]] - 10; dr = ix[0]
for w, d, need in ((11, 13, .93), (8, 10, .92), (6.5, 7.5, .9), (5, 6, .88)):
    er = nd.uniform_filter(ok.astype('f4'), 5) > .95; z, x = np.nonzero(er & (dr < 140)); o = rng.permutation(len(z))[:60000]
    for i in o:
        if not ok[z[i], x[i]]: continue
        t = ang[z[i], x[i]]; u = np.array([math.cos(t), math.sin(t)]); n = np.array([-u[1], u[0]]); c0 = np.array([x[i] + .5, z[i] + .5]); q = rect(c0 - u * w / 2, u, n, w, -d / 2, d / 2); c = tryq(q, need)
        if c: put(q, c, n, 3)
print('lots', len(lots), flush=True)
dtown = nd.gaussian_filter(road.astype('f4') * 1., 45)  # dense street grid = downtown = taller
for q, fr, row in lots:
    p = Polygon(q); c = med(p); a = p.area; cx, cz = p.centroid.x, p.centroid.y; dense = dtown[int(cz), int(cx)]; dn = cz > 2650 and cx > 200
    if row == 0: f = rng.choice([3, 4, 4, 5, 5, 6, 7]) if dn and dense > .2 else rng.choice([2, 3, 3, 4, 4, 5])
    elif row < 3: f = rng.choice([3, 3, 4, 4, 5]) if dn else rng.choice([1, 2, 3, 3, 4])
    else: f = rng.choice([2, 3, 4, 5]) if a > 100 else rng.choice([1, 2, 2, 3, 3])
    B.append(dict(p=p, f=int(f), k='lot', n=None, c=c, roof=roofc(c), src='fill', est=True, a=a, fr=fr, row=row))
pickle.dump(B, open(f'{GEO}/s5.pkl', 'wb'))
im = P1.copy()
m = ras([b['p'] for b in B if b['src'] == 'fill']); m2 = ras([b['p'] for b in B if b['src'] != 'fill']); im[m] = im[m] * .5 + np.array([255, 140, 0]) * .5; im[m2] = im[m2] * .5 + np.array([0, 160, 255]) * .5
ed = ras([b['p'].exterior for b in B], touched=True); im[ed] = im[ed] * .6
im = Image.fromarray(im.astype('uint8')); im.crop((0, 2600, 1100, 3456)).save(f'{GEO}/s5a.jpg'); im.crop((0, 1000, 1100, 2600)).resize((880, 1280)).save(f'{GEO}/s5b.jpg'); im.crop((1000, 2200, 2176, 3456)).save(f'{GEO}/s5c.jpg')
