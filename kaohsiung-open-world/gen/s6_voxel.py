"""Turns ground, roads, buildings and harbour objects into voxel runs plus the exact data of the realistic view."""
from common import *
import json, math, pickle, collections, sys, re
from PIL import Image
from scipy import ndimage as nd
import harbour as HB
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(99); say = lambda *a: print(*a, flush=True)
NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}; FURN = json.load(open('furn.json'))
A = np.load(f'{GEO}/s4a.npz'); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); B = pickle.load(open(f'{GEO}/s5.pkl', 'rb')); s1 = np.load(f'{GEO}/s1.npz'); veg = s1['veg']; P1 = np.asarray(Image.open(f'{GEO}/P1.png').convert('RGB'))
g, road, foot, deck, tun, over, cut, rbM, water, emb, bw, pon, plat, hiroad = [A[k].copy() for k in ('g', 'road', 'foot', 'deck', 'tun', 'over', 'cut', 'rb', 'water', 'embank', 'bw', 'pon', 'plat', 'hiroad')]; L3 = A['L3']; PX, PZ = K['OFF']
lu = load('land_use'); inf = load('infrastructure'); seg = load('segment'); plc = load('place')
sea = K['sea']
V = np.zeros((D, W, H), 'u1')                      # everything above the ground
EID = np.zeros((D, W), 'u4'); FAC = []; BID = np.zeros((D, W), 'i4'); WB = np.zeros((D, W), bool); out = []   # outlines used to straighten walls
NOTREE = road | foot | deck | water | plat | tun | cut | over | rbM | bw | pon
_f = P1.astype('f4'); _b = [nd.uniform_filter(_f[..., k], 5) for k in range(3)]; lum = P1.mean(-1); exg = 2 * _b[1] - _b[0] - _b[2]; gr = _b[1] / np.maximum(_b[0], 4); _m = nd.uniform_filter(lum, 9); rough = np.sqrt(np.maximum(0, nd.uniform_filter(lum * lum, 9) - _m * _m)); del _f
TREE = (exg > 15) & (gr > 1.17) & (rough > 7.5) & ~water; TREE = nd.binary_opening(TREE, iterations=1); veg = ((exg > 13) & (gr > 1.11) & (lum < 135) | TREE) & ~water; veg = nd.binary_opening(veg, iterations=1); yardM = ras([Polygon(q).buffer(10) for q, _ in HB.YARDS]); TREE &= ~yardM; veg &= ~yardM; NOTREE |= yardM
if ZID in ('z1', 'z7', 'i1', 'i9'):       # the survey blurs parts of the hill, yet it is forest all over: fill in crowns wherever nothing is built
    hill = (g > 11) & ~water & (gr > 1.02) & ~nd.binary_dilation(road | foot, iterations=2); _n = nd.gaussian_filter(np.random.default_rng(5).random((D // 8, W // 8)), 1.2); _n = nd.zoom((_n - _n.mean()) / _n.std(), 8, order=1)[:D, :W]; hill &= _n > -.9; TREE |= hill; veg |= hill
S = np.full((D, W), ID['concrete'], 'u1'); lum = P1.mean(-1); lum5 = nd.uniform_filter(lum, 5)

# ================================================================ ground surface
ptype = lambda *c: unary_union([r['g'].buffer(0) for r in lu if r['class'] in c and r['g'].area > 0])
ind = ras(ptype('industrial', 'brownfield', 'construction')) | ras([r['g'].buffer(0) for r in inf if r['class'] == 'pier' and r['g'].area > 0]) | ras([Polygon(q).buffer(14) for q, _ in HB.YARDS])
S[ind] = np.where(lum5[ind] > 128, ID['apron'], ID['asphalt'])
S[ras([r['g'] for r in inf if r['class'] in ('parking', 'motorcycle_parking', 'bus_station') and r['g'].area > 0])] = ID['asphalt']
S[ras(ptype('plaza', 'pedestrian', 'marina'))] = ID['tilepave']
if ZID == 'i6':       # the airport: aprons, taxiways and the runway of the survey
    _a = [r for r in inf if r.get('subtype') == 'airport']; _w = lambda c, b: ras([r['g'].buffer(0) if r['g'].area > 0 else r['g'].buffer(b, cap_style='flat') for r in _a if r['class'] == c])
    _c = nd.binary_dilation(_w('runway', 110) | _w('taxiway', 30) | _w('apron', 1), iterations=10) & _w('international_airport', 1); TREE &= ~_c; veg = (veg | _c) & ~(_w('runway', 30) | _w('taxiway', 11.5) | _w('apron', 1))      # nothing tall beside the runway
    S[_w('international_airport', 1)] = ID['grass']; S[_w('apron', 1)] = ID['apron']; S[_w('taxiway', 11.5)] = ID['asphalt']; S[_w('runway', 30)] = ID['runway']
    from shapely.ops import substring
    for r in _a:
        if r['class'] != 'runway' or r['g'].area > 0: continue
        for t in np.arange(20, r['g'].length - 20, 60): S[ras(substring(r['g'], t, t + 30).buffer(.8, cap_style='flat'))] = ID['runway_w']
        for o in (-27, 27): S[ras(r['g'].offset_curve(o).buffer(.5, cap_style='flat'))] = ID['runway_w']
dw = nd.distance_transform_edt(~water); vf = nd.uniform_filter(veg.astype('f4'), 9)
if ZID in ('z4', 'z5'): S[(exg > 9) & (gr < 1.12) & (lum5 > 92) & ~yardM & (dw > 30)] = ID['drygrass']
if ZID in ('z1', 'z2', 'z3', 'z7'):       # the beaches on the seaward side of Cijin
    land = nd.binary_opening(~water & ~bw & ~plat & ~pon, iterations=4); land[:1290 if ZID == 'z1' else 0] = 0; land[1400:2130 if ZID == 'z7' else 0] = 0; first = np.where(land.any(1), land.argmax(1), 10 ** 6); do = np.arange(W)[None] - first[:, None]; S[(do > -8) & (do < 120) & ~water & ~bw & ~plat & (vf < .5) & (lum5 > 74)] = ID['dirt']; say('beach', int((S == ID['dirt']).sum()))
if HB.NEWYARD: m_ = ras(Polygon([(3000, 755), (3560, 330), (3950, 350), (3960, 560), (3250, 1080)])); S[m_] = ID['apron']; veg &= ~m_; TREE &= ~m_
S[veg] = ID['grass']; forest = nd.uniform_filter(TREE.astype('f4'), 9) > .6; S[forest] = ID['forest']
slope = np.hypot(*np.gradient(nd.gaussian_filter(np.maximum(g, 0), 1.5))); S[(slope > .9) & ~veg & ~road & ~cut] = ID['drygrass']
S[ras(ptype('grass'))] = ID['grass']; S[ras([r['g'].buffer(0) for r in lu if ZID in LIGHT and r['class'] in ('park', 'village_green', 'garden', 'recreation_ground', 'golf_course') and 0 < r['g'].area < 1.5e6]) & (S != ID['tilepave']) & (S != ID['forest'])] = ID['grass']; S[bw] = ID['quay']; S[plat] = ID['apron']; S[pon] = ID['deck_wood']
RAIL = [r for r in seg if r['subtype'] == 'rail' and not any('is_tunnel' in (q['values'] or []) for q in (r.get('rail_flags') or [])) and r['class'] != 'subway']
S[ras([r['g'].buffer(1.7) for r in RAIL if r['class'] != 'light_rail']) & ~road] = ID['ballast']; S[ras([r['g'].buffer(1.9) for r in RAIL if r['class'] == 'light_rail']) & ~road] = ID['grasspave']
S[foot] = ID['paver']; S[road] = ID['asphalt']; S[water] = ID['mud']
S[ras([q for q, r in K['foot'] if r['c'] in ('path',)]) & ~road & ~water] = ID['dirt']
for r in lu:
    if r['class'] == 'track' and r['g'].area > 400: S[ras(r['g']) & ~water & ~road] = ID['track_red']
quay = (dw < 1.5) & ~water & (S != ID['dirt']); S[quay & ~road] = ID['quay']; g[quay & (g < 3) & (g > 0)] = 0
WB |= nd.binary_dilation(cut | tun, iterations=2)
say('ground ok')

# ================================================================ buildings
def flat(m, sub, base):
    a = g[sub]; a[m] = base
def cellmask(p, pad=1):
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - pad)), int(max(1, math.floor(z0) - pad)); x1, z1 = int(min(W - 1, math.ceil(x1) + pad)), int(min(D - 1, math.ceil(z1) + pad)); m = ras(p, w=x1 - x0, d=z1 - z0, x0=x0, z0=z0); return m, np.s_[z0:z1, x0:x1], x0, z0
def edges(p):
    o = []
    for i_, ring in enumerate([p.exterior, *p.interiors]):
        c = np.array(ring.coords)
        if ring.is_ccw == (i_ > 0): c = c[::-1]            # outward normal = (dz, -dx), x right and z down; courtyards run the other way round
        for a, b in zip(c[:-1], c[1:]):
            if np.hypot(*(b - a)) > .5: o.append((a, b))
    return o
nb = 0
def building(p, h, wall, win, base=None, roof='roof_gray', typ=1, bw_=None, per=3.19, ww=2.09, fh=3., wy=(.9, 2.34), bh=0., skip=.56, kind=1, blank=None, hollow=0, parapet=1, topcol=None, fronts=None, solid='concrete'):
    """one prism; returns its base level (metres above the quay)"""
    global nb
    m, sub, x0, z0 = cellmask(p); m &= ~water[sub]
    if m.sum() < 6: return None
    gg = g[sub][m]; base = int(round(np.percentile(gg, 35))) if base is None else base; base = max(0, base); y0 = 8 + base; h = int(min(h, H - 2 - y0)); nb += 1; BID[sub][m] = nb; WB[sub] |= m; flat(m, sub, base); NOTREE[sub] |= nd.binary_dilation(m, iterations=2)
    E_ = edges(p); f0 = len(FAC); wi, wn, bi = ID[wall], ID[win], ID[bw_ or wall]
    for i, (a, b) in enumerate(E_):
        L = np.hypot(*(b - a)); mid = (a + b) / 2; ok = typ and (fronts is None or any(abs(np.dot((b - a) / L, [f[1], -f[0]])) > .9 for f in fronts)) and L > 2.4
        FAC.append([a[0], a[1], b[0], b[1], y0, h, typ if ok else 0, wi, wn, bi, per, ww, fh, wy[0], wy[1], bh, skip, kind])
    er = nd.binary_erosion(m, structure=np.ones((3, 3))) if parapet else nd.binary_erosion(m); rim = m & ~nd.binary_erosion(m)
    ri = ID[roof]; inner = m & ~rim
    zi, xi = np.nonzero(inner); top = y0 + h - 1 - (1 if parapet and h > 4 else 0)
    if hollow:
        pass
    else: V[zi + z0, xi + x0, y0:top + 1] = ID[solid]
    V[zi + z0, xi + x0, top] = ri
    zr, xr = np.nonzero(rim)
    if len(zr):
        P = np.c_[xr + x0 + .5, zr + z0 + .5]; best = np.full(len(P), 1e9); w_ = np.zeros(len(P), int); u_ = np.zeros(len(P))
        for i, (a, b) in enumerate(E_):
            d = b - a; L2 = d @ d; t = np.clip(((P - a) @ d) / L2, 0, 1); q = np.hypot(*(P - a - t[:, None] * d).T); k = q < best - 1e-6; best[k] = q[k]; w_[k] = i; u_[k] = (t * math.sqrt(L2))[k]
        EID[zr + z0, xr + x0] = f0 + w_ + 1; pass  # window rows are painted by the page from the facade table
        for j in range(len(zr)):
            F = FAC[f0 + w_[j]]; c = np.full(h, wi, 'u1')
            if bh: c[:int(round(bh))] = bi
            V[zr[j] + z0, xr[j] + x0, y0:y0 + h] = c
        if not parapet and h > 3 and not hollow: V[zr + z0, xr + x0, y0 + h - 1] = ri    # the roof runs to the eaves, or slanted walls show as teeth from above
    out.append((p, nb)); return base
TW = [('town_white', .3), ('town_beige', .22), ('town_gray', .16), ('town_brown', .1), ('town_pink', .1), ('town_green', .07), ('brick_red', .05)]; TWn = [t[0] for t in TW]; TWp = np.array([t[1] for t in TW]); TWp /= TWp.sum()
BIGW = [('cream', 'win_dark'), ('white', 'win_blue'), ('stonebeige', 'win_dark'), ('wall_gray', 'win_dark'), ('wall_tile', 'win_teal'), ('brick_pink', 'win_dark'), ('tan', 'win_dark')]
SHEDS = []
def shed_on(p, base, h, col):
    q = p.buffer(-1.6)
    if q.is_empty or q.area < 9: return
    q = max(polys(q), key=lambda t: t.area); mr = q.minimum_rotated_rectangle; c = np.array(mr.exterior.coords)[:4]
    if np.hypot(*(c[1] - c[0])) < np.hypot(*(c[2] - c[1])): c = np.roll(c, -1, 0)
    t = rng.uniform(.4, .8); r = Polygon([c[0], c[0] + (c[1] - c[0]) * t, c[3] + (c[2] - c[3]) * t, c[3]]).intersection(q); 
    if r.is_empty: return
    m, sub, x0, z0 = cellmask(r); z, x = np.nonzero(m); y = 8 + base + h - 1
    if y > H - 4: return
    V[z + z0, x + x0, y:y + 2] = ID['town_gray']; V[z + z0, x + x0, y + 2] = ID[col]; SHEDS.append((r, z + z0, x + x0))
def tank_on(p, base, h):
    c = p.representative_point(); x, z = int(c.x + rng.integers(-2, 3)), int(c.y + rng.integers(-2, 3))
    if BID[z, x] == nb: V[z, x, 8 + base + h - 2:8 + base + h + 1] = ID['chrome']
SPEC = {}
def spec(*n):
    def d(f):
        for q in n: SPEC[q] = f
        return f
    return d
named = {}
def note(b, base, h): named.setdefault(b['n'], []).append((b['p'].centroid.x, b['p'].centroid.y, 8 + base, h, b['p']))
exec(open('landmarks.py').read())
exec(open('lanes.py').read())
def real_places():
    """names of real temples, churches, schools, libraries, markets and offices (Overture places) on the house at that spot"""
    from shapely import STRtree
    try: L = json.load(open('places.json')).get(ZID, [])
    except FileNotFoundError: return
    if not L or not B: return
    BAD = re.compile('幼兒園|動物|影城|茶|酒|眼鏡|百貨|旗山|凹仔|雪霸|行動站|舊址'); KIND = {'廟宇', '教會', '學校', '圖書館', '博物館', '市場', '醫療', '公務'}; core = lambda n: re.sub('^(高雄市立|高雄市|高雄港|高雄|高市|旗津區|旗津|旗后|旗後|哈瑪星|鹽埕|鼓山|前鎮|新?草衙|小港|市立|台灣基督長老教會|財團法人)+', '', n)
    T_ = STRtree([b['p'] for b in B]); have = [(core(b['n']), b['p'].centroid.x, b['p'].centroid.y) for b in B if b['n']]; c = collections.Counter()
    for n, k, x, z in L:
        q = core(n) or n
        if k not in KIND or len(n) > 16 or BAD.search(n) or any(q == u or len(q) > 2 and len(u) > 2 and (q in u or u in q) for u, i, j in have if math.hypot(i - x, j - z) < 320): continue
        P_ = Point(x, z); best = None
        for i in T_.query(P_.buffer(14)):
            b = B[i]; d = b['p'].distance(P_); f, a = b['f'], b['a']
            if b['n'] or 'shop' in b or d > 14 or b['k'] in ('mil', 'shed') or a < 45: continue
            if k == '學校' and a < 160 or k in ('醫療', '圖書館', '市場') and a < 90: continue
            s_ = d + (abs(f - 2) * 1.5 if k in ('廟宇', '教會') else 0) - (4 if k == '學校' and b['k'] == 'school' else 0) + (6 if k == '廟宇' and a > 900 else 0)
            if best is None or s_ < best[0]: best = (s_, b)
        if not best: continue
        b = best[1]; b['n'] = n; have.append((q, x, z)); c[k] += 1
        if k == '廟宇' and b['f'] <= 3 and b['a'] < 900 and b['k'] in ('town', 'lot'): b['k'] = 'temple'; b['f'] = 2; c['temple roofs'] += 1
        elif k == '教會' and b['f'] <= 3 and 80 < b['a'] < 900 and b['k'] in ('town', 'lot'): b['k'] = 'church'; b['f'] = 2
    say('real places on houses', dict(c), 'of', len(L))
real_places()
if ZID == 'z1':      # 鼓波洋樓, a two-storey villa of the 1930s: the house at the place Overture gives
    q_ = min(B, key=lambda b: b['p'].distance(Point(799.1, 631.2))); q_.update(n='鼓波洋樓', k='gubo', f=2)
exec(open('shops.py').read())
def axis(p):
    """long axis of an outline: start, unit vector, length, mean width"""
    c = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    if np.hypot(*(c[1] - c[0])) < np.hypot(*(c[2] - c[1])): c = np.roll(c, -1, 0)
    u = c[1] - c[0]; L = float(np.hypot(*u)); return (c[0] + c[3]) / 2, u / L, L, p.area / max(L, 1)
def canopy(p, h=4):
    """a platform roof on posts, open on all sides"""
    global nb
    m, sub, x0, z0 = cellmask(p); zz, xx = np.nonzero(m); nb += 1; BID[sub][m] = nb; y0 = 8 + int(max(0, round(np.percentile(g[sub][m], 35)))); V[zz + z0, xx + x0, y0 + h] = ID['steel_white']; o, u, L, _ = axis(p)
    for t in np.arange(2, L - 1, 7): q = o + u * t; V[int(q[1]), int(q[0]), y0:y0 + h] = ID['post']
    return y0 - 8, h
def skywalk(p, end, top=6):
    """a raised walk that climbs from the ground at one end, so it can be walked"""
    global nb
    m, sub, x0, z0 = cellmask(p); zz, xx = np.nonzero(m); nb += 1; BID[sub][m] = nb; o, u, L, _ = axis(p)
    if np.hypot(*(o - end)) > np.hypot(*(o + u * L - end)): o, u = o + u * L, -u
    s_ = (xx + x0 + .5 - o[0]) * u[0] + (zz + z0 + .5 - o[1]) * u[1]; hh_ = np.clip(np.floor(s_ * .28), 0, top).astype(int); edge_ = m & ~nd.binary_erosion(m)
    for x, z, h, t in zip(xx + x0, zz + z0, hh_, s_):
        V[z, x, 8:8 + top + 3] = 0
        if h: V[z, x, 8 + h - 1] = ID['wood']
        if h and h < 3: V[z, x, 8:8 + h] = ID['concrete']
        if h == top and int(t) % 12 == 0 and edge_[z - z0, x - x0]: V[z, x, 8:8 + top - 1] = ID['steel_white']
    return 0, top
for b in B:
    p, f, k = b['p'], b['f'], b['k']; ax_ = axis(p)
    if ZID == 'z4' and (b['n'] == '天空步道' or p.contains(Point(1758, 1040))): r = skywalk(p, np.array([1832., 950.] if b['n'] else [1733., 1060.])); b['n'] and note(b, *r); continue
    if ZID == 'z5' and ax_[3] < 7 and box(2375, 445, 2445, 520).contains(p.centroid): say('dropped, not on the photo', p.centroid); continue
    if ax_[3] < 6.5 and ax_[2] > 25 and b['n'] and ('站' in b['n'] or b['n'] == '哈瑪星'): r = canopy(p); note(b, *r); continue
    if 'shop' in b: shop(b); continue
    if b['n'] in SPEC: r = SPEC[b['n']](b); (r and r[0] is not None and note(b, *r)); continue
    if any(t.contains(p.centroid) for t in SKIP): continue
    if k in ('town', 'lot'):
        f = min(f, 60)          # the grid of blocks ends at 200 m
        col = str(rng.choice(TWn, p=TWp)); big = b['a'] > 330 or f > 7; h = 3 * f + 1
        if f == 1: h = 4
        if big and k == 'town':
            w_, n_ = BIGW[int(rng.integers(len(BIGW)))]; base = building(p, h + 1, w_, n_, roof=b['roof'], per=4., ww=2.4, fh=3., wy=(.8, 2.4), bh=4 if f > 3 else 0, bw_='granite' if f > 3 else None, skip=1.5, kind=1); h += 1
        else: base = building(p, h, col, 'town_win', roof=b['roof'], fronts=[b['fr']] if k == 'lot' and b['row'] < 3 else None, kind=1 if f > 1 else 0)
        if base is None: continue
        if f > 2 and b['a'] > 40:
            if rng.random() < .5: shed_on(p, base, h, str(rng.choice(['roof_tin', 'roof_tin', 'roof_green', 'roof_red', 'roof_blue'])))
            if rng.random() < .6: tank_on(p, base, h)
        if big and f > 9: shed_on(p, base, h, 'roof_gray')
    elif k == 'port':
        a_ = b['a']; h = int(np.clip(round(f * 3.3), 5, 18)) + (3 if a_ > 1500 else 0) if a_ > 130 else 4; mr = p.minimum_rotated_rectangle; e = np.array(mr.exterior.coords)[:3]; wd = min(np.hypot(*(e[1] - e[0])), np.hypot(*(e[2] - e[1]))); wall = str(rng.choice(['louver_gray', 'steel_white', 'wall_gray', 'town_white']))
        if f > 3 and a_ < 1500: base = building(p, 3 * f + 1, 'cream', 'win_dark', roof=b['roof'], per=4, ww=2.4, skip=1)
        elif a_ > 180 and 9 < wd < 75 and a_ / mr.area > .9: base = building(p, h, wall, 'win_dark', roof=b['roof'], typ=0, parapet=0); base is not None and gable(p, 8 + base + h, wd * .11, b['roof'])
        else: base = building(p, h, wall, 'win_dark', roof=b['roof'], typ=0 if h > 5 else 1, parapet=0)
    elif k == 'mil': h = 10 if b['a'] > 260 else 5; base = building(p, h, 'wall_gray', 'win_dark', roof='roof_gray', typ=0, parapet=0)
    elif k == 'school': h = 3.6 * f; h = int(round(h)) + 1; base = building(p, h, 'cream', 'win_dark', roof=b['roof'], per=3.6, ww=2.8, fh=3.6 if 0 else 4 if f < 3 else 3, wy=(.9, 2.6), skip=.8)
    elif k == 'temple': h = 7; base = temple(p, b)
    elif k == 'gubo': h = 9; base = building(p, h, 'cream', 'win_curtain', roof='roof_gray', per=3.6, ww=1.8, fh=4, wy=(.9, 3.1))
    elif k == 'church': h = 9; base = building(p, h, 'white', 'win_curtain', roof='roof_red', per=4, ww=1.4, fh=4, wy=(1, 3.4))
    else: h = 4; base = building(p, h, 'steel_white', 'win_dark', roof=b['roof'], typ=0, parapet=0)
    if base is not None and b['n']: note(b, base, h)
def close_gaps():
    """slits of a few cells between two houses that touch: closed up to the lower roof, or every one of them gets its own ring of parapet"""
    M = BID > 0; lab, n = nd.label(~M); sz = np.bincount(lab.ravel()); small = (sz <= 9) & (np.arange(len(sz)) > 0); c = 0
    for i, sl in enumerate(nd.find_objects(lab)):
        if sl is None or not small[i + 1]: continue
        z0, z1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if z0 < 1 or x0 < 1 or z1 > D - 1 or x1 > W - 1: continue
        cells = np.argwhere(lab[sl] == i + 1) + [z0, x0]; nbr = {(z + a, x + b) for z, x in cells for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))} - {tuple(q) for q in cells}
        if any(road[z, x] or water[z, x] or deck[z, x] for z, x in cells) or any(EID[q] == 0 and V[q[0], q[1], 9] == ID['indoor'] for q in nbr): continue
        ids = {int(BID[q]) for q in nbr}
        if len(ids) < 2: continue            # a light well inside one house stays open
        tops = {}
        for q in nbr: col = np.nonzero(V[q[0], q[1], 8:])[0]; tops.setdefault(int(BID[q]), []).append((8 + int(col[-1]) if len(col) else 8, q))
        lo = min(tops, key=lambda k: max(t for t, _ in tops[k])); t, q = max(tops[lo], key=lambda e: e[0])
        if t < 11: continue
        r = [V[z, x, t - 1] for z, x in {(q[0] + a, q[1] + b) for a in range(-2, 3) for b in range(-2, 3)} if 0 <= z < D and 0 <= x < W and BID[z, x] == lo and EID[z, x] == 0 and V[z, x, t] == 0 and V[z, x, t - 1]]
        if not r: continue
        for z, x in cells: V[z, x, 8:] = 0; V[z, x, 8:t - 1] = ID['concrete']; V[z, x, t - 1] = r[0]; BID[z, x] = lo; NOTREE[z, x] = 1; c += 1
    say('gaps closed', c)
close_gaps()
exec(open('fronts.py').read())
say('buildings', nb, 'facades', len(FAC))
def clear_doors():
    """no partition and no furniture right behind a street door"""
    n = 0; pts = []
    for x, z, y, a, k, *_ in LM['doors']:
        if k: continue
        nx, nz = math.cos(a), math.sin(a); pts.append((x - nx * 1.6, z - nz * 1.6, y, nx, nz))
        for w_ in np.arange(.9, 2.9, .35):
            for q in np.arange(-1.1, 1.11, .35):
                i, j = int(x - nx * w_ - nz * q), int(z - nz * w_ + nx * q); t = V[j, i, y:y + 3] == ID['wall_in']
                if t.any(): V[j, i, y:y + 3][t] = ID['indoor']; n += 1
    keep = []
    for f in LM['furn']:
        b = next((1 for x, z, y, nx, nz in pts if abs(f[1] - y) < 2 and abs((f[2] - x) * nz - (f[3] - z) * nx) < 1.35 and abs((f[2] - x) * nx + (f[3] - z) * nz) < 1.7), 0)
        if not b or f[0] in ('lift', 'gate'): keep.append(f)
    say('door ways cleared', n, 'pieces moved out', len(LM['furn']) - len(keep)); LM['furn'][:] = keep
extra_structures()
clear_doors()
street(); markets()
say('voxels done')
