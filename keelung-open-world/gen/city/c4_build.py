"""Every building of the city outside the harbour map: outline, floors, kind, name -> arr/build.pkl

Outlines come from the 1:1000 sheet (c1, c3). Mapped buildings with a name or a public use keep one outline; the other blocks are cut into houses along the street
by the same rules as in the harbour (gen/s5_build.py). Floors: mapped, else known, else from the shadow on the photo, else by kind and density."""
import collections, re, sys, time
from multiprocessing import Pool
from scipy import ndimage as nd
from src import *
from reuse import take
from sun import shade
from shapely import STRtree
B_ = 1024; t0 = time.time(); say = lambda *a: print(round(time.time() - t0), *a, flush=True)
def sheet():
    import json; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public.json'); return json.load(open(f)) if os.path.exists(f) else {}
RULE = [('fire', r'消防|分隊$'), ('police', r'派出所|警察|分局$|警局|巡防|岸巡|調查'), ('hospital', r'醫院|醫療大樓|長庚'), ('station', r'車站(?!前)|站房'), ('depot', r'公車|客運|轉運|調車場|機廠|監理'), ('library', r'圖書'), ('museum', r'博物|海科館|主題館|探索館|海洋劇場|海洋館|典藏|紀念館|美術|文化中心|遊客中心|解說'), ('market', r'市場|[漁魚]市|飲食街|商場'),
        ('sport', r'體育館|運動中心|游泳|風雨操場|育樂|球館|攀爬'), ('plant', r'焚化|[污汙]水|淨水|變電|開關場|電廠|自來水|水資源'), ('gov', r'公所|行政大樓|戶政|稅|法院|司法|檢察|地政|衛生|里民|活動中心|郵局|福利|市政|辦事處|就業|電信|機房|漁會|農會|公務|局$|處$'), ('uni', r'系館|學系|學院|大學|研究中心|實驗'), ('crem', r'火化|殯儀|納骨|寶塔|生命紀念')]
CL = {'hospital': 'hospital', 'clinic': 'hospital', 'train_station': 'station', 'library': 'library', 'university': 'uni', 'college': 'uni', 'school': 'school', 'kindergarten': 'school', 'dormitory': 'school', 'temple': 'temple', 'shrine': 'temple', 'church': 'church', 'post_office': 'gov', 'public': 'gov', 'government': 'gov', 'civic': 'gov', 'office': 'office', 'industrial': 'port', 'warehouse': 'port', 'hangar': 'port', 'factory': 'port', 'roof': 'shed', 'shed': 'shed', 'service': 'shed', 'shelter': 'shed', 'carport': 'shed', 'storage_tank': 'tank', 'fire_station': 'fire', 'police': 'police', 'sports_centre': 'sport', 'sports_hall': 'sport', 'museum': 'museum', 'parking': 'parking', 'religious': 'temple', 'commercial': 'office', 'retail': 'office', 'hotel': 'office', 'supermarket': 'office', 'bunker': 'mil', 'military': 'mil'}
def kind(n, c, p, LU):
    lu = {k: any(q.contains(p.representative_point()) for q in t.geometries[t.query(p, predicate='intersects')]) for k, t in LU.items()}
    if lu['mil']: return 'mil'
    if n:
        if re.search(r'[廟宮寺殿祠堂壇巖庵]$|精舍|道場|佛', n) and c != 'church' and not re.search('教堂|紀念|禮堂|天主|食堂', n): return 'temple'
        if re.search('教會|教堂|天主堂|禮拜', n): return 'church'
        for k, r in RULE:
            if re.search(r, n): return 'uni' if k in ('gov', 'library', 'sport', 'uni') and lu['uni'] else 'school' if k in ('gov', 'library') and lu['school'] else k
    if c in CL: return CL[c]
    return 'uni' if lu['uni'] else 'school' if lu['school'] else 'port' if lu['port'] else 'town'
def setup():
    global R, TR, LU, E
    R = pickle.load(open(f'{CD}/arr/road.pkl', 'rb')); lu = load('land_use'); g = lambda f: shapely.STRtree([q for r in lu if r['g'].area > 0 and f(r) for q in polys(r['g'].buffer(0))])
    LU = dict(mil=g(lambda r: r['subtype'] == 'military' or '海軍' in (r['name'] or '')), uni=g(lambda r: r['class'] in ('university', 'college')), school=g(lambda r: r['class'] in ('school', 'kindergarten')), port=g(lambda r: r['class'] in ('industrial', 'brownfield', 'construction', 'railway')))
def named():
    """mapped buildings with a name, a floor count or a public use, set on the surveyed outline"""
    setup(); T, K = bound(); K = K.buffer(40); shapely.prepare(K); HB = HBOX.buffer(-3); mass = np.array([q for p in R['build'] if p.area > 14 for q in polys(p.difference(HB) if p.intersects(HB) else p)]); MT = STRtree(mass); rest = {}; own = []; OT = []; RT = STRtree(R['road']); net = pickle.load(open(f'{CD}/arr/trace.pkl', 'rb')); WT = STRtree(net['water'])
    get = lambda i: rest.get(i, mass[i]); pub = set(CL) - {'industrial', 'warehouse', 'roof', 'shed', 'service', 'shelter', 'carport', 'hangar', 'factory'}; rows = [r for r in load('building') if r['g'].area > 20 and K.contains(r['g'].centroid) and not HB.contains(r['g'].centroid) and (r['name'] or r['num_floors'] or r['class'] in pub or r['class'] in ('apartments', 'residential') and r['g'].area > 200 or r['subtype'] in ('civic', 'medical', 'education', 'religious') and r['g'].area > 150)]
    taken = []; TX = None
    for r in sorted(rows, key=lambda r: (-(r['name'] is not None), -r['g'].area)):
        for p in polys(r['g'].buffer(0).simplify(.4)):
            p = Polygon(p.exterior)
            if p.area < 14: continue
            hit = list(MT.query(p, predicate='intersects')); loc = [get(i) for i in hit]; q = unary_union([g.intersection(p.buffer(1.2, join_style='mitre')) for g in loc]) if hit else Polygon(); full = [g for g in loc if g.area > 0 and g.intersection(p).area > .6 * g.area]; whole = unary_union(full) if full else Polygon()
            if whole.area > .7 * p.area and whole.area < 1.5 * p.area: q = whole
            elif q.area < .45 * p.area:
                b_ = p.buffer(2).bounds; q = p.difference(unary_union([shapely.make_valid(shapely.clip_by_rect(R['road'][i], *b_)) for i in RT.query(p)] + [shapely.make_valid(shapely.clip_by_rect(net['water'][i], *b_)) for i in WT.query(p)]))
                if q.area < .6 * p.area: continue
            t = [v for v in polys(q.buffer(-.45, join_style='mitre').buffer(.45, join_style='mitre')) if v.area > 9]
            if not t: continue
            q = Polygon(max(t, key=lambda v: v.area).exterior); near = [o for o in taken if o[1][0] < q.bounds[2] and o[1][2] > q.bounds[0] and o[1][1] < q.bounds[3] and o[1][3] > q.bounds[1]]
            if any(q.intersection(o[0]).area > .3 * q.area for o in near): continue
            for o in near:
                if q.intersects(o[0]): q = q.difference(o[0].buffer(.02))
            t = [v for v in polys(q) if v.area > 12]
            if not t: continue
            q = max(t, key=lambda v: v.area); taken.append((q, q.bounds)); own.append(dict(p=q, f=r['num_floors'], k=kind(r['name'], r['class'], q, LU), n=r['name'], c=r['class'], src='map'))
            for i in hit: rest[i] = get(i).difference(q.buffer(.02))
    return own, [q for i in range(len(mass)) for q in polys(get(i)) if q.area > 9]
def square(a):
    """houses of one 1024 m square"""
    (i, j), own, rest = a; bb = np.array([p.bounds for p in [*rest, *(o['p'] for o in own)]]); x0, z0 = np.floor(bb[:, :2].min(0)).astype(int).tolist(); x0 -= 60; z0 -= 60; w = int(np.ceil(max(bb[:, 2].max() - x0, bb[:, 3].max() - z0))) + 60; rng = np.random.default_rng((i + 50) * 1000 + j + 50); im = tiles('PHOTO2025', 18, x0, z0, w, w).astype('f4'); lum = nd.gaussian_filter(im.mean(-1), .8); loc = lambda p: shapely.transform(p, lambda c: c - [x0, z0]); back = lambda p: shapely.transform(p, lambda c: c + [x0, z0]); X = box(x0, z0, x0 + w, z0 + w)
    road = unary_union([q for p in shapely.clip_by_rect(R['road'][RT.query(X)], *X.bounds) for q in polys(shapely.make_valid(loc(p)))]); rr = ras(road, w=w, d=w); ns = dict(np=np, rng=rng, math=math, shapely=shapely, Polygon=Polygon, Point=Point, LineString=LineString, unary_union=unary_union, polys=polys, lines=lines, ras=lambda g, w=w, d=w, x0=0, z0=0: ras(g, w=w, d=d, x0=x0, z0=z0), P1=im, lum=lum, W=w, D=w, water=np.zeros((w, w), bool)); take('s5_build.py', ['med', 'roofc', 'rects', 'sides', 'tidy', 'obb_split', 'thickness', 'subdivide'], ns); RP = road.buffer(4.5); shapely.prepare(RP); ns['RP'] = RP
    e = ET.query(X); e = e[~N['foot'][e] & ~N['rail'][e] & (N['mode'][e] < 2)]; AX = STRtree([loc(l) for l in EL[e]]) if len(e) else None; W_ = N['w'][e]
    def street_w(x, z): q = AX.query_nearest(Point(x, z)) if AX else []; return W_[q[0]] if len(q) else 5
    ns['street_w'] = street_w; B = []; blk = ras([loc(p) for p in rest] + [loc(o['p']) for o in own], w=w, d=w).astype('u1'); dens = nd.gaussian_filter(blk.astype('f4'), 45); SX, SZ, SF = SUN.get((i, j), SUN[min(SUN, key=lambda q: (q[0] - i) ** 2 + (q[1] - j) ** 2)])
    def floors(p, k, a):
        c = p.centroid; dn = dens[min(w - 1, max(0, int(c.y))), min(w - 1, max(0, int(c.x)))]
        if k in ('port', 'mil', 'depot', 'plant'): return 3 if a > 200 else 1
        if k in ('school', 'uni'): return (4 if k == 'school' else 5) if a > 350 else 2
        if k in ('temple', 'church', 'station', 'market', 'sport', 'museum', 'library', 'fire', 'police'): return 3 if k in ('fire', 'police', 'library', 'market') else 2
        if k == 'hospital': return 8
        if k in ('shed', 'tank'): return 1
        sh = (shade(lum, blk, p, SX, SZ) or 0) if a > 110 else 0; f = (5 if dn > .22 else 3 if dn > .1 else 2) if a > 160 else int(rng.choice([2, 3, 4, 4] if dn > .15 else [1, 2, 2, 3])); f = max(1, min(24 if dn > .12 else f + 2, round(sh / SF))) if 4.5 < sh < 42 else f; return f
    def add(p, k, n=None, f=None, **q): c = ns['med'](p); B.append(dict(p=p, k=k, n=n, f=int(f or floors(p, k, p.area)), est=not f, roof=ns['roofc'](c), a=p.area, **q))
    for o in own: add(loc(o['p']), o['k'], o['n'], o['f'], src=o['src'], c=o['c'])
    def whole(M, s0, s1):      # one big roof or a block of houses? a roof has one colour and no dark yards
        if s0 < 26 or M.area < 1200 or M.area / (s0 * s1) < .6: return None
        bx, bz, cx_, cz_ = [int(v) for v in M.bounds]; c = im[bz:cz_ + 1, bx:cx_ + 1]; m = ras(M.buffer(-2), w=c.shape[1], d=c.shape[0], x0=bx, z0=bz); q = np.maximum(nd.uniform_filter(m.astype('f4'), 7), 1e-3); sd = np.stack([nd.uniform_filter(c[..., t] * m, 7) / q for t in range(3)], -1)[m].std(0).mean(); l = c.mean(-1)[m]; dark = (l < .72 * np.median(l)).mean()
        if not (sd < 14 or sd < 25 and dark < .035): return None
        md = np.median(c[m], 0); return 'port' if s0 > 24 and (dark < .03 and (md.mean() > 150 or np.ptp(md) > 16) or M.area > 5000) else 'town'
    QS = []; lk = {k: [loc(q) for q in t.geometries[t.query(X)]] for k, t in LU.items()}; LT = {k: STRtree(v) for k, v in lk.items()}
    for M0 in rest:
        for M in ns['tidy'](loc(M0), .4):
            a_ = M.area
            if a_ < 14: continue
            M = Polygon(M.exterior, [h for h in M.interiors if Polygon(h).area > 6]); k = kind(None, None, M, LT); s0, s1 = ns['sides'](M); w1 = whole(M, s0, s1)
            if w1 and k in ('town', 'port'): add(M, w1); continue
            if k != 'town' and a_ < 6000: add(M, k); continue
            if a_ < 175 or a_ < 1500 and a_ / (s0 * s1) > .74 and s0 > 15.5 and s1 < 2.6 * s0: add(M, 'town' if a_ > 60 else 'lot', **({} if a_ > 60 else dict(fr=None, row=3))); continue
            QS += ns['subdivide'](M)
    last = 0
    for p, n, th in QS:
        p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 6])
        if p.area < 12: continue
        c = p.centroid; dn = dens[min(w - 1, max(0, int(c.y))), min(w - 1, max(0, int(c.x)))]
        if n is not None: f = rng.choice([3, 4, 4, 5, 5, 6] if dn > .3 else [2, 3, 3, 4, 4, 5] if dn > .16 else [1, 2, 2, 3])
        else: f = rng.choice([2, 3, 4, 4, 5] if p.area > 60 and dn > .3 else [1, 1, 2, 2, 3])
        if n is not None and last and rng.random() < .55: f = last
        last = f if n is not None else 0; add(p, 'lot', f=int(f), fr=None if n is None else [float(v) for v in n], row=0 if n is not None else 3)
    # straight walls: noded together and simplified as one coverage, so neighbours keep one common wall
    if not B: return (i, j), []
    from shapely.ops import polygonize
    snap = [shapely.set_precision(b['p'], .05) for b in B]; faces = list(polygonize(shapely.union_all(np.array([p.boundary for p in snap]), grid_size=.05))); TS = STRtree(snap); grp = collections.defaultdict(list); rp = shapely.point_on_surface(np.array(faces)); fi, si = TS.query(rp, predicate='within'); seen = set()
    for f_, s_ in sorted(zip(fi.tolist(), si.tolist()), key=lambda t: (t[0], snap[t[1]].area)):
        if f_ not in seen: seen.add(f_); grp[s_].append(faces[f_])
    ks = sorted(grp); cov = []
    for k in ks: u = unary_union(grp[k]); cov.append(u if u.geom_type == 'Polygon' else max(polys(u), key=lambda t: t.area))
    try: sim = shapely.coverage_simplify(np.array(cov), 1.5)
    except Exception: sim = cov
    o = []
    for k, p in zip(ks, sim):
        if p.is_empty: continue
        if p.intersects(road) and p.intersection(road).area > .15: p = p.difference(road).simplify(.25)
        p = p.simplify(.14).buffer(0); q = p.buffer(-.75, join_style='mitre', mitre_limit=2).buffer(.75, join_style='mitre', mitre_limit=2).intersection(p); p = q if q.area > .85 * p.area else max(polys(q), key=lambda t: t.area) if q.area > 14 else p; q = polys(p.simplify(.12).buffer(0)); q = max(q, key=lambda t: t.area) if q else None
        if q is None or q.area < 12 or q.buffer(-.9).is_empty: continue
        b = B[k]; b['p'] = back(Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 8])); b['a'] = q.area; o.append(b)
    return (i, j), o
def init():
    global N, EL, ET, RT, SUN
    setup(); SUN = pickle.load(open(f'{CD}/arr/sun.pkl', 'rb')); N = pickle.load(open(f'{CD}/arr/net.pkl', 'rb')); EL = shapely.linestrings(np.stack([N['X'][N['A']], N['X'][N['B']]], 1)); ET = STRtree(EL); R['road'] = np.array(R['road']); RT = STRtree(R['road'])
if __name__ == '__main__':
    own, rest = named(); say('named', len(own), collections.Counter(o['k'] for o in own).most_common(), 'masses', len(rest)); G = collections.defaultdict(lambda: ([], []))
    for o in own: c = o['p'].centroid; G[int(c.x // B_), int(c.y // B_)][0].append(o)
    for p in rest: c = p.centroid; G[int(c.x // B_), int(c.y // B_)][1].append(p)
    out = []
    with Pool(4, init) as P_:
        for k, (q, b) in enumerate(P_.imap_unordered(square, [(q, *v) for q, v in sorted(G.items(), key=lambda t: -len(t[1][1]))])):
            out += b
            if k % 20 == 0: say(k, len(G), len(out))
    PB = sheet(); n = 0
    for b in out:      # floors that are known from public descriptions
        r = PB.get(b['n'] or '')
        if r: b['f'] = r.get('f', b['f']); b['k'] = r.get('k', b['k']); b['est'] = b['est'] and 'f' not in r; n += 1
    pickle.dump(out, open(f'{CD}/arr/build.pkl', 'wb')); say(len(out), 'buildings', collections.Counter(b['k'] for b in out).most_common(), 'area', round(sum(b['a'] for b in out)), 'known', n)
