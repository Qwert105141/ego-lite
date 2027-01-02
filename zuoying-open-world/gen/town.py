"""Buildings of one block: surveyed outlines first, then houses cut out of every built-up mass. Everything is drawn from the place itself, so blocks meet without a seam.
`town.py I J` writes b_I_J.pkl, `town.py join` gathers them. Needs ground.py."""
from common import *
from play import *
from ground import photo
import math, collections, sys, time
from scipy import ndimage as nd
from shapely import STRtree
from shapely.ops import polygonize
say = lambda *a: print(*a, flush=True)
# public buildings whose number of floors the map leaves out
KNOWN = {'高雄左營孔子廟': 2, '左營區公所': 5, '左營分局': 5, '高雄市立圖書館左新分館': 7, '中華電信左營服務中心': 4, '左營郵局': 4, '四海一家住宿部': 6, '四海一家餐飲部': 3, '中正堂電影院': 3, '彩虹市集': 4, '高雄靈糧堂': 5, '鐵道工程館': 2, '康乃爾大樓': 15, '亞洲巨星': 15, '京城玫瑰園': 14, '水蓮天': 15, '大匠之峰大樓': 15, '長谷蓮青': 20, '森林海大樓': 14, '新光City': 20, '皇苑雙星': 14, '傲之邸': 24, '桂冠春天': 14, '國泰YOO馥': 22, '京城大道': 15, '長谷富麗國': 20, '九品尊座': 14, '威尼斯': 14, '太普美術海': 15, '永信清曦流域': 15, '高雄榮民總醫院': 12, '漢神巨蛋購物廣場': 9, '高雄巨蛋': 5, '國家體育場': 4, '楠梓區公所': 4, '楠梓分局': 5}
DOWN = [(4750, 8300, 6700, 12000), (6950, 2500, 8400, 4700), (2900, 2900, 4700, 4700), (5400, 4300, 6900, 5600), (7300, 300, 8700, 1900)]      # newer quarters with taller rows
rects = lambda p: np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
def sides(p): c = rects(p); return sorted([np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))])
def tidy(p, r=.45): q = p.buffer(-r, join_style='mitre').buffer(r, join_style='mitre'); return [t for t in polys(q) if t.area > 9]
def RN(p, k=0): c = p.centroid; return np.random.default_rng([int(c.x * 4) & 0xfffff, int(c.y * 4) & 0xfffff, k])
def block(I, J):
    t0 = time.time(); core = box(I * BK, J * BK, min(W, I * BK + BK), min(D, J * BK + BK)); near = core.buffer(40, join_style='mitre'); big = core.buffer(330, join_style='mitre'); X0, Z0, X1, Z1 = [int(v) for v in big.intersection(WIN).bounds]; P1 = photo(X0, Z0, X1 - X0, Z1 - Z0).astype('f4'); lumS = nd.gaussian_filter(P1.mean(-1), .8); fl = np.load(f'{GEO}/G_fl.npy', mmap_mode='r')[Z0:Z1, X0:X1]; road = (fl & 1) > 0; water = (fl & 4) > 0
    E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); GP = pickle.load(open(f'{GEO}/G_poly.pkl', 'rb')); DK = pickle.load(open(f'{GEO}/decks.pkl', 'rb')); ST = pickle.load(open(f'{GEO}/stations.pkl', 'rb')); N0 = pickle.load(open(f'{GEO}/net0.pkl', 'rb')); hitb = lambda L, k=lambda g: g: [g for g in L if k(g).intersects(big)]; lu = hitb(load('land_use'), lambda r: r['g']); inf = hitb(load('infrastructure'), lambda r: r['g'])
    def med(p):
        x0, z0, x1, z1 = [int(v) for v in p.bounds]; x0, z0 = max(X0, x0), max(Z0, z0); m = ras(p.buffer(-.8), w=max(1, x1 - x0 + 2), d=max(1, z1 - z0 + 2), x0=x0, z0=z0); a = P1[z0 - Z0:z0 - Z0 + m.shape[0], x0 - X0:x0 - X0 + m.shape[1]]; m = m[:a.shape[0], :a.shape[1]]; return np.median(a[m], 0) if m.any() else np.array([140, 140, 140.])
    def shadow(g, dx=-.99, dz=.1, thr=88, mx=130):
        c = np.array(g.exterior.coords); o = []
        for (ax, az), (bx, bz) in zip(c[:-1], c[1:]):
            L = np.hypot(bx - ax, bz - az)
            for t in np.arange(.5, L, 2.):
                x, y = ax + (bx - ax) * t / L, az + (bz - az) * t / L
                if g.contains(Point(x + dx * 1.5, y + dz * 1.5)): continue
                k = np.arange(1, mx); X, Z = (x + dx * k).astype(int) - X0, (y + dz * k).astype(int) - Z0; ok = (X >= 0) & (Z >= 0) & (X < X1 - X0) & (Z < Z1 - Z0); v = np.zeros(len(k), bool); v[ok] = (lumS[Z[ok], X[ok]] < thr) & ~water[Z[ok], X[ok]]; miss = last = 0
                for i, q in enumerate(v):
                    if q: last = i + 1; miss = 0
                    else:
                        miss += 1
                        if miss > 3: break
                o.append(last)
        return np.percentile(o, 70) if o else 0
    def roofc(c, r_):
        r, g, b = c; l = (r + g + b) / 3
        if r > b + 22 and r > g + 10: return 'roof_orange' if g > b + 4 and l > 115 else 'roof_red'
        if b > r + 38 and b > g + 8: return 'roof_blue'
        if g > r + 20 and g > b + 4: return 'roof_green'
        if l > 192: return 'roof_white'
        return 'roof_tin' if l > 150 and r_.random() < .55 else 'roof_gray'
    U = lambda L: unary_union(L) if L else Polygon(); port = U([r['g'].buffer(0) for r in lu if r['class'] in ('industrial', 'brownfield', 'works', 'railway')] + [r['g'].buffer(0) for r in inf if r['class'] == 'plant']); school = U([r['g'].buffer(0) for r in lu if r['class'] in ('school', 'university')]); closed = unary_union([MIL.intersection(big), COAST.intersection(big)]); roadU = U(hitb(GP['roadU'])); wat = U(hitb(GP['wat']))
    low = U([g['p'] for g in DK['G'] if g['p'].intersects(big) and (g['h'].min() < 14)]); stn = U([q for g in ST['G'] for q in [g['p']] if g['k'] in ('plat', 'conc', 'stair') and g['h'].max() > -1 and q.intersects(big)] + [r[0] for r in ST['ROOF'] if r[0].intersects(big)]); cutU = U([c[0].buffer(.6) for c in ST['CUT'] if c[0].intersects(big)]); WALLS = U([r['g'].buffer(3.4) if r['g'].area == 0 else r['g'].buffer(1) for r in inf if r['class'] == 'city_wall']); keep = unary_union([wat.buffer(.3), roadU, low.buffer(.8), stn.buffer(.5), cutU, WALLS, closed, ISLE.buffer(4), CAUSE.buffer(2), *[LineString([a, b]).buffer(2.) for t in ST['TRK'] if t['c'] != 'subway' for a, b, y in zip(t['P'][:-1], t['P'][1:], t['y']) if y > -4.9 and box(*np.minimum(a, b), *np.maximum(a, b)).intersects(big)]]); shapely.prepare(keep)
    def cls_(r, p):
        n = r and r['name']; c_ = r and r['class']; s_ = r and r['subtype']
        if c_ in ('industrial', 'warehouse', 'hangar', 'garage', 'storage_tank') or port.intersection(p).area > .6 * p.area: return 'port'
        if c_ in ('school', 'university', 'dormitory', 'library', 'college') or s_ == 'education' or school.contains(p.centroid): return 'school'
        if c_ in ('temple', 'shrine') or (n and n[-1] in '廟宮寺堂' and c_ != 'church' and '紀念' not in n and '榮光' not in n): return 'temple'
        if c_ == 'church': return 'church'
        if c_ in ('roof', 'shed', 'service', 'shelter', 'carport'): return 'shed'
        return 'town'
    def floors(p, k, a, r_):
        if k == 'port': return 3 if a > 200 else 1
        if k == 'school': return 4 if a > 350 else 2
        if k in ('temple', 'church'): return 2
        if k == 'shed': return 1
        sh = shadow(p) if a > 150 else 0; f = 5 if a > 160 else int(r_.choice([2, 3, 4, 4])); f = max(f, min(24, round(sh / 1.5))) if sh > 6 else f; return 7 if a > 900 and f < 7 else f
    B = []
    def add(p, k, r=None, **q):
        n = r and r['name']; r_ = RN(p, 3); f = q.pop('f', None) or (r and (r['num_floors'] or KNOWN.get(n) or (r['height'] and max(1, round(r['height'] / 3.3))))) or floors(p, k, p.area, r_); B.append(dict(p=p, f=int(f), k=k, n=n, roof=roofc(med(p), r_), src=q.pop('src', 'emap'), a=p.area, ht=r and r['height'], cl=r and r['class'], **q))
    # ---- 1. named and measured buildings take the surveyed outline
    mass = [q for p in E0['build'] if p.intersects(near) for d in [p.difference(keep)] for q in tidy(d)]; mass = [p for p in mass if p.area > 14]; brg = U([p for p in polys(E0['bridge']) if p.intersects(big)]).buffer(1.6); mass = [p for p in mass if not (p.area < 260 and p.buffer(-2.4).is_empty and p.intersection(brg).area > .3 * p.area)]
    MT = STRtree(mass); rest = dict(enumerate(mass)); span = unary_union([near, *[box(*p.bounds) for p in mass]]); rows = [r for r in load('building') if r['g'].intersects(span)]; own, ml = [], []
    for r in sorted(rows, key=lambda r: (-(r['name'] is not None), -r['g'].area)):
        if not (r['name'] or r['num_floors'] or r['height']): ml.append(r); continue
        if r['class'] == 'train_station': continue
        for p in polys(r['g'].buffer(0).simplify(.4)):
            p = Polygon(p.exterior)
            if p.area < 14: continue
            hit = [i for i in MT.query(p, predicate='intersects') if i in rest]; q = unary_union([rest[i].intersection(p.buffer(1.2, join_style='mitre')) for i in hit]) if hit else Polygon(); full = [i for i in hit if rest[i].intersection(p).area > .6 * rest[i].area]; whole = unary_union([rest[i] for i in full]) if full else Polygon()
            if whole.area > .7 * p.area and whole.area < 1.5 * p.area: q = whole
            elif q.area < .45 * p.area:
                q = p.difference(keep)
                if q.area < .6 * p.area: continue
            t = tidy(q)
            if not t: continue
            q = polys(Polygon(max(t, key=lambda v: v.area).exterior).difference(keep))
            if not q: continue
            q = max(q, key=lambda v: v.area)
            if own and any(q.intersection(o).area > .3 * q.area for o in own if o.intersects(q)): continue
            for o in own:
                if q.intersects(o): q = q.difference(o.buffer(.02))
            t = tidy(q)
            if not t: continue
            q = max(t, key=lambda v: v.area); add(q, cls_(r, q), r, src='osm'); own.append(q)
            for i in hit: rest[i] = rest[i].difference(q.buffer(.02))
    mls = [Polygon(p.exterior) for r in ml for p in polys(r['g'].buffer(0).simplify(.4)) if p.area > 60]; TM = STRtree(mls); say('named', len(B), round(time.time() - t0, 1))
    # ---- 2. rows of houses cut along the street they face
    RP = roadU.buffer(4.5); shapely.prepare(RP); ax = [(s['g'], s['w']) for s in N0['S'] if not s['foot'] and not s['rail'] and s['s'] not in ('sidewalk', 'crosswalk') and s['g'].intersects(big)]; AX = STRtree([a[0] for a in ax]) if ax else None
    def street_w(x, z): i = AX.query_nearest(Point(x, z)) if ax else []; return ax[i[0]][1] if len(i) else 5
    def obb_split(p, lim, o, rng):
        if p.area < lim: o.append(p); return
        c = rects(p); u, v = c[1] - c[0], c[3] - c[0]
        if np.hypot(*u) < np.hypot(*v): u, v = v, u
        if np.hypot(*u) < 7: o.append(p); return
        t = float(rng.uniform(.42, .58)); a = c[0] + u * t; d = v / np.hypot(*v) * 400; h = u / np.hypot(*u) * 400; A_ = Polygon([a - d, a + d, a + d + h, a - d + h])
        for q in polys(p.intersection(A_)) + polys(p.difference(A_)): obb_split(q, lim, o, rng) if q.area > 1 else o.append(q)
    def thickness(p, m, n): x = lines(p.intersection(LineString([m + n * .2, m + n * 60]))); return min((l.length for l in x if l.distance(Point(m)) < .6), default=0)
    def subdivide(M):
        rng = RN(M); ms = M.simplify(.6); c = np.array(ms.exterior.coords); c = c[::-1] if ms.exterior.is_ccw else c; E = []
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
            d = th + 1.5 if th < 19 else th / 2 if th < 31 else float(rng.uniform(13, 16)); k = max(1, round(L / float(rng.uniform(4.7, 5.8)))); cuts = [L * i / k for i in range(k + 1)]; cuts[0] = -.3; cuts[-1] = L + .3; i = 0
            while i < k:
                w = 2 if k - i >= 2 and rng.random() < .16 else 1; s0, s1 = cuts[i], cuts[i + w]; i += w; r = Polygon([a + u * s0 - n * .7, a + u * s1 - n * .7, a + u * s1 + n * d, a + u * s0 + n * d]); q = [t for t in polys(left.intersection(r)) if t.area > 15 and t.distance(LineString([a + u * s0, a + u * s1])) < 1]
                if not q: continue
                q = max(q, key=lambda t: t.area); left = left.difference(q); out_.append([q, n, th])
        rem = []
        for q in polys(left): obb_split(q, float(rng.uniform(85, 125)), rem, rng)
        P = [[p, n, t] for p, n, t in out_] + [[p, None, 0] for p in rem]; small = lambda p: p.area < 20 or p.buffer(-1.25).is_empty; todo = sorted([i for i in range(len(P)) if small(P[i][0])], key=lambda i: P[i][0].area)
        if todo:
            T = STRtree([p[0] for p in P])
            for i in todo:
                if P[i] is None or not small(P[i][0]): continue
                b_, g_ = 0, None
                for j in T.query(P[i][0].buffer(.5)):
                    if j == i or P[j] is None or P[j][0].distance(P[i][0]) > .05: continue
                    l = P[j][0].buffer(.06).intersection(P[i][0].exterior).length
                    if l > b_: b_, g_ = l, j
                if g_ is not None and b_ > .8:
                    uu = [t for t in polys(unary_union([P[g_][0].buffer(.03, join_style='mitre'), P[i][0].buffer(.03, join_style='mitre')]).buffer(-.03, join_style='mitre')) if t.area > 1]
                    if uu: P[g_][0] = max(uu, key=lambda t: t.area)
                    P[i] = None
        return [p for p in P if p]
    dtown = nd.uniform_filter(road.astype('f4'), 91); QS = []
    for M0 in rest.values():
        for M in tidy(M0, .4):
            a = M.area
            if a < 14: continue
            M = Polygon(M.exterior, [h for h in M.interiors if Polygon(h).area > 6]); k = cls_(None, M); s0, s1 = sides(M)
            if k != 'town': add(M, k); continue
            j = [mls[i] for i in TM.query(M, predicate='intersects')] if mls else []; same = max((t.intersection(M).area / t.union(M).area for t in j), default=0)
            if a < 175 or (same > .72 and a > 260 and s0 > 13) or (a < 1500 and a / (s0 * s1) > .74 and s0 > 15.5 and s1 < 2.6 * s0): add(M, 'town' if a > 60 else 'lot', **({} if a > 60 else dict(fr=None, row=3))); continue
            for t in sorted((t for t in j if t.area > 330 and t.area < .75 * a and t.area > .8 * np.prod(sides(t)) and t.intersection(M).area > .85 * t.area), key=lambda t: -t.area):
                q = tidy(t.intersection(M), .8)
                if not q: continue
                q = max(q, key=lambda v: v.area)
                if q.area > .8 * t.area: add(q, 'town'); M = M.difference(q.buffer(.02))
            for m in polys(M):
                if m.area < 14: continue
                if m.area < 175: QS.append([m, None, 0]); continue
                QS += subdivide(m)
    say('rows', len(QS), round(time.time() - t0, 1)); last = 0
    for p, n, th in QS:
        p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 6])
        if p.area < 12: continue
        c = p.centroid; rng = RN(p, 1); dn = any(a < c.x < e and b < c.y < f for a, b, e, f in DOWN); dense = dtown[int(np.clip(c.y - Z0, 0, Z1 - Z0 - 1)), int(np.clip(c.x - X0, 0, X1 - X0 - 1))]
        if n is not None: f = rng.choice([3, 4, 4, 5, 5, 6, 7]) if dn and dense > .2 else rng.choice([2, 3, 3, 4, 4, 5])
        else: f = rng.choice([2, 3, 4, 4, 5]) if p.area > 60 and dn else rng.choice([1, 2, 2, 3, 3])
        if n is not None and last and rng.random() < .55: f = last
        last = f if n is not None else 0; add(p, 'lot', f=int(f), fr=n, row=0 if n is not None else 3)
    # ---- 3. straight walls shared by neighbours
    snap = [shapely.set_precision(b['p'], .05) for b in B]; faces = list(polygonize(shapely.union_all(np.array([p.boundary for p in snap]), grid_size=.05))); TS = STRtree(snap); grp = collections.defaultdict(list); rp = shapely.point_on_surface(np.array(faces)); fi, si = TS.query(rp, predicate='within'); seen = set()
    for f_, s_ in sorted(zip(fi.tolist(), si.tolist()), key=lambda t: (t[0], snap[t[1]].area)):
        if f_ not in seen: seen.add(f_); grp[s_].append(faces[f_])
    ks = sorted(grp); cov = np.array([unary_union(grp[k]) for k in ks]); sim = shapely.coverage_simplify(cov, 1.5); N, SL, bad = [], [], 0
    for k, p in zip(ks, sim):
        if p.is_empty: continue
        if p.intersects(keep) and p.intersection(keep).area > .15: p = p.difference(keep).simplify(.25)
        p = p.simplify(.14).buffer(0); q = p.buffer(-.75, join_style='mitre', mitre_limit=2).buffer(.75, join_style='mitre', mitre_limit=2).intersection(p); p0 = p; p = q if q.area > .85 * p.area else max(polys(q), key=lambda t: t.area) if q.area > 14 and polys(q) else p; SL += [s for s in polys(p0.difference(p.buffer(.05))) if s.area > .8]; q = polys(p.simplify(.12).buffer(0)); q = max(q, key=lambda t: t.area) if q else None
        if q is None or q.area < 12 or q.buffer(-.9).is_empty: bad += 1; continue
        b = B[k]; b['p'] = Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 8]); b['a'] = q.area; N.append(b)
    T_ = STRtree([b['p'] for b in N])
    for s in SL:
        c_ = [(N[j]['p'].intersection(s.buffer(.3)).area, j) for j in T_.query(s.buffer(.3))]
        for a_, j in sorted(c_, reverse=True)[:2]:
            p = N[j]['p']; u = p.union(s.buffer(.12, join_style='mitre')).difference(unary_union([N[i]['p'] for a2, i in c_ if i != j])).buffer(-.75, join_style='mitre', mitre_limit=2).buffer(.75, join_style='mitre', mitre_limit=2)
            if u.geom_type == 'Polygon' and u.area > p.area + .5 * s.area: N[j]['p'] = Polygon(u.simplify(.12).exterior, p.interiors); N[j]['a'] = N[j]['p'].area; break
    B[:] = N; TB = STRtree([b['p'] for b in B]); gone = set()
    for r in sorted(rows, key=lambda r: -r['g'].area):      # public buildings cut into houses above become one again
        if r['name'] or r['subtype'] not in ('civic', 'medical', 'education', 'commercial') or r['g'].area < 500: continue
        p = unary_union([Polygon(q.exterior) for q in polys(r['g'].buffer(0))]); i_ = [i for i in TB.query(p, predicate='intersects') if i not in gone and B[i]['p'].intersection(p).area > .5 * B[i]['p'].area]
        if len(i_) < 3 or any(B[i]['n'] for i in i_) or sum(B[i]['p'].intersection(p).area for i in i_) < .65 * p.area: continue
        q = polys(unary_union([B[i]['p'].buffer(.12, join_style='mitre') for i in i_]).buffer(-.12, join_style='mitre')); add(Polygon(max(q, key=lambda t: t.area).exterior).simplify(.3), cls_(r, p), {**r, 'name': None}, src='osm'); gone |= set(i_)
    o = [b for i, b in enumerate(B) if i not in gone and core.covers(Point(b['p'].centroid.coords[0])) and b['p'].area > 12]; pickle.dump(o, open(f'{GEO}/blk/b_{I}_{J}.pkl', 'wb')); say('block', I, J, 'buildings', len(o), collections.Counter(b['k'] for b in o), 'tall', sum(b['f'] > 9 for b in o), 'dropped', bad, round(time.time() - t0, 1), 's')
def join():
    B = []
    for I, J in CHN(): B += pickle.load(open(f'{GEO}/blk/b_{I}_{J}.pkl', 'rb'))
    T = STRtree([b['p'] for b in B]); i, j = T.query(np.array([b['p'] for b in B]), predicate='intersects'); k = i < j; bad = set()
    for a, b in zip(i[k], j[k]):      # two blocks may disagree about a house on their common line
        if B[a]['p'].intersection(B[b]['p']).area > .35 * min(B[a]['a'], B[b]['a']): bad.add(b if B[a]['a'] >= B[b]['a'] else a)
    B = [b for q, b in enumerate(B) if q not in bad]; g = np.load(f'{GEO}/G_g.npy', mmap_mode='r')
    for b in B:      # one level for the whole house, whichever sheet it is drawn on
        x0, z0, x1, z1 = b['p'].bounds; x0, z0 = max(0, int(x0)), max(0, int(z0)); a = g[z0:min(D, int(z1) + 1), x0:min(W, int(x1) + 1)]; b['base'] = 0
        if a.size and a.max() > .3: m = ras(b['p'], w=a.shape[1], d=a.shape[0], x0=x0, z0=z0); b['base'] = max(0, int(round(float(np.percentile(a[m] if m.any() else a, 35)))))
    pickle.dump(B, open(f'{GEO}/town.pkl', 'wb')); say('buildings', len(B), 'doubles', len(bad), collections.Counter(b['k'] for b in B), 'area', round(sum(b['a'] for b in B)), 'END')
if __name__ == '__main__': join() if sys.argv[1] == 'join' else block(int(sys.argv[1]), int(sys.argv[2]))
