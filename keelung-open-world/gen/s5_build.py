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
school = unary_union([r['g'].buffer(0) for r in lu if r['class'] in ('school', 'university')])
from shapely import STRtree
E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); roadU = K['roadU']; rail = unary_union([r['g'].buffer(1.9) for r in load('segment') if r['subtype'] == 'rail' and '臨港' not in (r['name'] or '')])
tanks = unary_union([r['g'].buffer(1) for r in inf if r['class'] == 'storage_tank' and r['g'].area > 0] + [r['g'].buffer(1) for r in inf if r['class'] == 'generator' and r['g'].area > 0] + [Point(x, z).buffer(r) for x, z, r in ((196, 176, 9), (311, 266, 9), (356, 301, 9), (1325, 313, 15), (1311, 335, 15), (746, 2088, 10), (776, 2090, 10), *[(a + 92, b - 5, 7.2) for a, b in ((455, 1818), (459, 1832), (463, 1849), (468, 1864), (473, 1820), (477, 1836), (482, 1852), (488, 1867))])])
keep = unary_union([K['sea'].buffer(.3), roadU, K['PLAT'], K['PLINK'], tanks, Polygon([(1026, 2888), (1066, 2888), (1066, 2912), (1026, 2912)])]); shapely.prepare(keep)
rects = lambda p: np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
def sides(p): c = rects(p); return sorted([np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))])
def tidy(p, r=.45):   # drop whiskers thinner than 2r, keep corners sharp
    q = p.buffer(-r, join_style='mitre').buffer(r, join_style='mitre'); return [t for t in polys(q) if t.area > 9]
def cls_(r, p):
    n = r and r['name']; c_ = r and r['class']; s_ = r and r['subtype']
    if mil.intersects(p) and mil.intersection(p).area > .5 * p.area: return 'mil'
    if c_ in ('industrial', 'warehouse', 'hangar', 'garage') or port.intersection(p).area > .6 * p.area: return 'port'
    if c_ in ('school', 'university', 'dormitory', 'library') or s_ == 'education' or school.contains(p.centroid): return 'school'
    if c_ in ('temple', 'shrine') or (n and n[-1] in '廟宮寺堂' and c_ != 'church' and '紀念' not in n and '榮光' not in n): return 'temple'
    if c_ == 'church': return 'church'
    if c_ in ('roof', 'shed', 'service', 'shelter', 'carport'): return 'shed'
    return 'town'
def floors(p, k, a):
    if k in ('port', 'mil'): return 3 if a > 200 else 1
    if k == 'school': return 4 if a > 350 else 2
    if k in ('temple', 'church'): return 2
    if k == 'shed': return 1
    sh = run(p, -.99, .1) if a > 150 else 0; f = 5 if a > 160 else int(rng.choice([2, 3, 4, 4])); f = max(f, min(14, round(sh / 1.5))) if sh > 6 else f; return 7 if a > 900 and f < 7 else f
def add(p, k, r=None, **q):
    n = r and r['name']; c = med(p); f = q.pop('f', None) or (r and (r['num_floors'] or KNOWN.get(n))) or floors(p, k, p.area); B.append(dict(p=p, f=int(f), k=k, n=n, c=c, roof=roofc(c), src=q.pop('src', 'emap'), est=not (r and r['num_floors']), a=p.area, **q))
# ---- 1. named and measured buildings: their name goes to the surveyed outline
mass = [q for p in E0['build'] for d in [p.difference(keep).difference(K['CUT'])] for q in tidy(d)]; mass = [q for p in mass for q in polys(p.intersection(WIN.buffer(-3)))]; mass = [p for p in mass if p.area > 14 and not (mil.contains(p.centroid))]
brg_ = unary_union([E0['bridge'], K['deckU']]).buffer(1.6); mass = [p for p in mass if not (p.area < 260 and p.buffer(-2.4).is_empty and p.intersection(brg_).area > .3 * p.area)]   # parapets of ramps drawn like buildings
MT = STRtree(mass); rest = {i: p for i, p in enumerate(mass)}; rows = [r for r in load('building')]; own = []; ml = []
for r in sorted(rows, key=lambda r: (-(r['name'] is not None), -r['g'].area)):
    if not (r['name'] or r['num_floors']): ml.append(r); continue
    for p in polys(r['g'].buffer(0).simplify(.4)):
        p = Polygon(p.exterior); w_ = p.intersection(WIN.buffer(-3)); p = w_ if w_.geom_type == 'Polygon' and w_.area > .6 * p.area else p
        if p.area < 14 or not WIN.buffer(-3).contains(p): continue
        hit = [i for i in MT.query(p, predicate='intersects') if i in rest]; q = unary_union([rest[i].intersection(p.buffer(1.2, join_style='mitre')) for i in hit]) if hit else Polygon(); full = [i for i in hit if rest[i].intersection(p).area > .6 * rest[i].area]; whole = unary_union([rest[i] for i in full]) if full else Polygon()
        if whole.area > .7 * p.area and whole.area < 1.5 * p.area: q = whole
        elif q.area < .45 * p.area:   # the sheet has no such building: keep the mapped one if it stands clear of the road
            q = p.difference(keep)
            if q.area < .6 * p.area and r['name'] not in BIG: continue
        if r['name'] and '車站（' in r['name']: q = p.difference(keep)      # the sheet merges the platforms or leaves out the canopy
        t = tidy(q)
        if not t: continue
        q = Polygon(max(t, key=lambda v: v.area).exterior).difference(keep); q = max(polys(q), key=lambda v: v.area)
        if own and any(q.intersection(o).area > .3 * q.area for o in own): continue
        for o in own:
            if q.intersects(o): q = q.difference(o.buffer(.02))
        t = tidy(q)
        if not t: continue
        q = max(t, key=lambda v: v.area); add(q, cls_(r, q), r, src='osm'); own.append(q)
        for i in hit: rest[i] = rest[i].difference(q.buffer(.02))
print('named', len(B), flush=True)
for i in list(rest):      # forecourt of the south station: open square and glass canopy, not a building
    rest[i] = unary_union([q for q in polys(rest[i]) if not q.contains(Point(200, 3045))])
# schematic blocks inside military land stay as they were: machine-traced boxes, no surveyed detail
for r in ml:
    p = Polygon(r['g'].buffer(0).simplify(.4).exterior) if r['g'].geom_type == 'Polygon' else None
    if p is None or not mil.contains(p.centroid) or not WIN.buffer(-3).contains(p) or p.area < 30: continue
    for q in tidy(p.difference(keep)):
        if any(q.intersects(o) for o in own): q = q.difference(unary_union([o for o in own if o.intersects(q)]).buffer(.02))
        for q in tidy(q): add(q, 'mil', r, src='ml'); own.append(q)
mls = [Polygon(p.exterior) for r in ml for p in polys(r['g'].buffer(0).simplify(.4)) if p.area > 60]; TM = STRtree(mls)
# ---- 2. every other surveyed outline: one building, or a row of town houses cut along the street
RP = roadU.buffer(4.5); shapely.prepare(RP); ax = [(s['g'], s['w'], s['name']) for s in K['S'] if not s['foot'] and s['s'] not in ('sidewalk', 'crosswalk')]; AX = STRtree([a[0] for a in ax])
def street_w(x, z):
    i = AX.query_nearest(Point(x, z)); return ax[i[0]][1] if len(i) else 5
def obb_split(p, lim, o):
    if p.area < lim: o.append(p); return
    c = rects(p); u, v = c[1] - c[0], c[3] - c[0]
    if np.hypot(*u) < np.hypot(*v): u, v = v, u
    if np.hypot(*u) < 7: o.append(p); return
    t = float(rng.uniform(.42, .58)); a = c[0] + u * t; d = v / np.hypot(*v) * 400; h = u / np.hypot(*u) * 400
    A_ = Polygon([a - d, a + d, a + d + h, a - d + h]); 
    for q in polys(p.intersection(A_)) + polys(p.difference(A_)): obb_split(q, lim, o) if q.area > 1 else o.append(q)
def thickness(p, m, n):
    x = p.intersection(LineString([m + n * .2, m + n * 60])); x = lines(x); return min((l.length for l in x if l.distance(Point(m)) < .6), default=0)
def subdivide(M):
    """cuts one built-up mass into houses that share party walls: no gaps, no overlaps"""
    c = np.array(M.simplify(.6).exterior.coords); c = c[::-1] if M.simplify(.6).exterior.is_ccw else c; E = []
    for a, b in zip(c[:-1], c[1:]):
        L = np.hypot(*(b - a))
        if L < 4: continue
        u = (b - a) / L; n = np.array([-u[1], u[0]]); m = (a + b) / 2
        if M.contains(Point(m - n * .8)) and not M.contains(Point(m + n * .8)): n = -n
        if RP.contains(Point(m - n * 1.0)): E.append((street_w(*m) * 4 + L, a, u, n, L))
    E.sort(key=lambda e: -e[0]); left = M; out_ = []
    for _, a, u, n, L in E:
        th = thickness(left, a + u * L / 2, n)
        if th < 4: continue
        d = th + 1.5 if th < 19 else th / 2 if th < 31 else float(rng.uniform(13, 16)); k = max(1, round(L / float(rng.uniform(4.7, 5.8)))); cuts = [L * i / k for i in range(k + 1)]; cuts[0] = -.3; cuts[-1] = L + .3; f0 = None
        i = 0
        while i < k:
            w = 2 if k - i >= 2 and rng.random() < .16 else 1; s0, s1 = cuts[i], cuts[i + w]; i += w
            r = Polygon([a + u * s0 - n * .7, a + u * s1 - n * .7, a + u * s1 + n * d, a + u * s0 + n * d]); q = [t for t in polys(left.intersection(r)) if t.area > 15 and t.distance(LineString([a + u * s0, a + u * s1])) < 1]
            if not q: continue
            q = max(q, key=lambda t: t.area); left = left.difference(q); out_.append([q, n, th])
    rem = []
    for q in polys(left): obb_split(q, float(rng.uniform(85, 125)), rem)
    P = [[p, n, t] for p, n, t in out_] + [[p, None, 0] for p in rem]
    # leftovers too small to live in join the neighbour they share most wall with
    small = lambda p: p.area < 20 or p.buffer(-1.25).is_empty
    todo = sorted([i for i in range(len(P)) if small(P[i][0])], key=lambda i: P[i][0].area)
    for i in todo:
        if P[i] is None or not small(P[i][0]): continue
        b_, g_ = 0, None
        for j in range(len(P)):
            if j == i or P[j] is None or P[j][0].distance(P[i][0]) > .05: continue
            l = P[j][0].buffer(.06).intersection(P[i][0].exterior).length
            if l > b_: b_, g_ = l, j
        if g_ is not None and b_ > .8:
            u_ = unary_union([P[g_][0].buffer(.03, join_style='mitre'), P[i][0].buffer(.03, join_style='mitre')]).buffer(-.03, join_style='mitre'); uu = [t for t in polys(u_) if t.area > 1]
            if uu: P[g_][0] = max(uu, key=lambda t: t.area)
            P[i] = None
    return [p for p in P if p]
dtown = nd.gaussian_filter(road.astype('f4') * 1., 45); cnt = collections.Counter(); QS = []
for M0 in rest.values():
    for M in tidy(M0, .4):
        a = M.area
        if a < 14: continue
        M = Polygon(M.exterior, [h for h in M.interiors if Polygon(h).area > 6]); k = cls_(None, M); c = M.representative_point(); s0, s1 = sides(M)
        if k != 'town': add(M, k); cnt['one ' + k] += 1; continue
        j = [mls[i] for i in TM.query(M, predicate='intersects')]; same = max((t.intersection(M).area / t.union(M).area for t in j), default=0)
        if a < 175 or (same > .72 and a > 260 and s0 > 13) or (a < 1500 and a / (s0 * s1) > .74 and s0 > 15.5 and s1 < 2.6 * s0): add(M, 'town' if a > 60 else 'lot', **({} if a > 60 else dict(fr=None, row=3))); cnt['one town'] += 1; continue
        for t in sorted((t for t in j if t.area > 330 and t.area < .75 * a and t.area > .8 * np.prod(sides(t)) and t.intersection(M).area > .85 * t.area), key=lambda t: -t.area):   # large blocks recognisable inside a dense quarter
            q = tidy(t.intersection(M), .8)
            if not q: continue
            q = max(q, key=lambda v: v.area)
            if q.area > .8 * t.area: add(q, 'town'); M = M.difference(q.buffer(.02)); cnt['big inside'] += 1
        for m in polys(M):
            if m.area < 14: continue
            if m.area < 175: QS.append([m, None, 0]); continue
            QS += subdivide(m); cnt['cut'] += 1
print(cnt, 'houses in rows', len(QS), flush=True)
last = 0
for p, n, th in QS:
    p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 6])
    if p.area < 12: continue
    c = p.centroid; cx, cz = min(W - 1, c.x), min(D - 1, c.y); dn = cz > 2650 and cx > 200; dense = dtown[int(cz), int(cx)]
    if n is not None: f = rng.choice([3, 4, 4, 5, 5, 6, 7]) if dn and dense > .2 else rng.choice([2, 3, 3, 4, 4, 5])
    else: f = rng.choice([2, 3, 4, 4, 5]) if p.area > 60 and dn else rng.choice([1, 2, 2, 3, 3])
    if n is not None and last and rng.random() < .55: f = last      # neighbours were often built together
    last = f if n is not None else 0
    add(p, 'lot', f=int(f), fr=n if n is not None else None, row=0 if n is not None else 3)
# ---- 3. straight walls: all outlines are noded together and simplified as one coverage, so neighbours keep one common wall
from shapely.ops import polygonize
print('corners before', sum(len(b['p'].exterior.coords) for b in B), flush=True)
snap = [shapely.set_precision(b['p'], .05) for b in B]; faces = list(polygonize(shapely.union_all(np.array([p.boundary for p in snap]), grid_size=.05))); TS = STRtree(snap); grp = collections.defaultdict(list)
rp = shapely.point_on_surface(np.array(faces)); fi, si = TS.query(rp, predicate='within'); seen = set()
for f_, s_ in sorted(zip(fi.tolist(), si.tolist()), key=lambda t: (t[0], snap[t[1]].area)):
    if f_ not in seen: seen.add(f_); grp[s_].append(faces[f_])
ks = sorted(grp); cov = [unary_union(grp[k]) for k in ks]
sim = shapely.coverage_simplify(np.array(cov), 1.5); N = []


bad = 0; SL = []
for k, p in zip(ks, sim):
    if p.is_empty: continue
    if p.intersects(keep) and p.intersection(keep).area > .15: p = p.difference(keep).simplify(.25)
    p = p.simplify(.14).buffer(0); q = p.buffer(-.75, join_style='mitre', mitre_limit=2).buffer(.75, join_style='mitre', mitre_limit=2).intersection(p); p0 = p; p = q if q.area > .85 * p.area else max(polys(q), key=lambda t: t.area) if q.area > 14 else p      # blunt needle-sharp tips
    SL += [s for s in polys(p0.difference(p.buffer(.05))) if s.area > .8]
    q = polys(p.simplify(.12).buffer(0)); q = max(q, key=lambda t: t.area) if q else None
    if q is None or q.area < 12 or q.buffer(-.9).is_empty: bad += 1; continue
    b = B[k]; b['p'] = Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 8]); b['a'] = q.area; N.append(b)
# thin slivers cut off above go to the neighbour they lean on, if they fit it
T_ = STRtree([b['p'] for b in N]); ns = 0
for s in SL:
    c_ = [(N[j]['p'].intersection(s.buffer(.3)).area, j) for j in T_.query(s.buffer(.3))]
    for a_, j in sorted(c_, reverse=True)[:2]:
        p = N[j]['p']; u = p.union(s.buffer(.12, join_style='mitre')).difference(unary_union([N[i]['p'] for a2, i in c_ if i != j])).buffer(-.75, join_style='mitre', mitre_limit=2).buffer(.75, join_style='mitre', mitre_limit=2)
        if u.geom_type == 'Polygon' and u.area > p.area + .5 * s.area: u = Polygon(u.simplify(.12).exterior, p.interiors); N[j]['p'] = u; N[j]['a'] = u.area; ns += 1; break
print('slivers', len(SL), 'given to a neighbour', ns, flush=True)
B = N
# ---- 4. public buildings the sheet leaves nameless were cut into houses above: one outline, one building again
TB = STRtree([b['p'] for b in B]); gone = set(); st_ = rng.bit_generator.state
for r in sorted(rows, key=lambda r: -r['g'].area):
    if r['name'] or r['subtype'] not in ('civic', 'medical', 'education', 'commercial') or r['g'].area < 500: continue
    p = unary_union([Polygon(q.exterior) for q in polys(r['g'].buffer(0))]); i_ = [i for i in TB.query(p, predicate='intersects') if i not in gone and B[i]['p'].intersection(p).area > .5 * B[i]['p'].area]
    if len(i_) < 3 or any(B[i]['n'] and B[i]['n'] != '基隆美術館' for i in i_) or sum(B[i]['p'].intersection(p).area for i in i_) < .65 * p.area: continue
    q = unary_union([B[i]['p'].buffer(.12, join_style='mitre') for i in i_]).buffer(-.12, join_style='mitre'); q = Polygon(max(polys(q), key=lambda t: t.area).exterior).simplify(.3); arts = any(B[i]['n'] == '基隆美術館' for i in i_)
    n_ = len(B); add(q, cls_(None, q) if arts else cls_(r, q), dict(name='基隆市文化中心' if arts else None, num_floors=None), src='osm'); gone |= set(i_); print('whole again', r['class'], round(q.area), len(i_), [int(v) for v in q.bounds], flush=True)
B = [b for i, b in enumerate(B) if i not in gone]; rng.bit_generator.state = st_; print('corners after', sum(len(b['p'].exterior.coords) for b in B), 'dropped', bad, flush=True)
pickle.dump(B, open(f'{GEO}/s5.pkl', 'wb')); print('total', len(B), collections.Counter(b['k'] for b in B), 'area', round(sum(b['a'] for b in B)))
im = P1.copy(); m = ras([b['p'] for b in B if b['k'] == 'lot']); m2 = ras([b['p'] for b in B if b['k'] != 'lot']); im[m] = im[m] * .6 + np.array([255, 140, 0]) * .4; im[m2] = im[m2] * .6 + np.array([0, 160, 255]) * .4
ed = ras([b['p'].exterior for b in B], touched=True); im[ed] = im[ed] * .5; re_ = ras([p.exterior for p in polys(roadU)], touched=True); im[re_] = (255, 240, 0)
im = Image.fromarray(im.astype('uint8')); o = Image.new('RGB', (2000, 2000))
for i, (x, z, w) in enumerate([(430, 3050, 330), (100, 2280, 330), (1300, 3020, 330), (820, 2760, 330)]): o.paste(im.crop((x, z, x + w, z + w)).resize((1000, 1000)), (i % 2 * 1000, i // 2 * 1000))
o.save(f'{GEO}/s5q.png')
