# executed inside s6_voxel.py: hand-made buildings and harbour structures
LM = {'halls': [], 'lifts': [], 'furn': [], 'doors': [], 'rooms': [], 'lamps': [], 'signs': [], 'cranes': [], 'ships': [], 'yards': [], 'rtg': [], 'points': {}}
SKIP = [ras_p for ras_p in []]
def cyl(x, z, r, n=20): return Polygon([(x + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n)) for i in range(n)])
def V_(x0, x1, z0, z1, y0, y1, n): V[z0:z1, x0:x1, y0:y1] = ID[n]
def fill(p, y0, y1, n, only=None):
    m, sub, x0, z0 = cellmask(p); z, x = np.nonzero(m if only is None else m & only[sub]); V[z + z0, x + x0, y0:y1] = ID[n] if isinstance(n, str) else n; return m, sub, x0, z0
LM['roofs'] = []
def temple(p, b):
    base = building(p, 6, 'brick_red', 'win_dark', roof='roof_orange', per=4, ww=2, fh=5, wy=(.6, 3.2), parapet=0, bw_='granite', bh=1)
    if base is None: return None
    q = p.buffer(1.0); R_ = q.minimum_rotated_rectangle; ok = q.area / R_.area > .72
    if ok:  # a smooth tiled roof is drawn as a model; its voxels only stop people and cars
        e = np.array(R_.exterior.coords)[:4]; u = e[1] - e[0]; v = e[2] - e[1]; u, v = (u, v) if np.hypot(*u) >= np.hypot(*v) else (v, u); LM['roofs'].append([round(float(R_.centroid.x), 2), round(float(R_.centroid.y), 2), round(math.atan2(u[0], -u[1]), 4), round(float(np.hypot(*u)), 1), round(float(np.hypot(*v)), 1), 8 + base + 5])
    for i in range(6):
        if q.is_empty: break
        for r in polys(q): m, sub, x0, z0 = cellmask(r); m &= ~water[sub]; z, x = np.nonzero(m); V[z + z0, x + x0, 8 + base + 5 + i] = ID['ghost' if ok and i else 'roof_orange']
        q = q.buffer(-1.9)
    return base
# ---- halls that can be entered: thin shell, floors, lift, doors on the long sides
def hall(b, floors, fh, wall, win, name, rooms, per=5., ww=3.6, typ=1, roof=None, bw_=None, furn=(), doors_every=26, wy=(.8, 3.2), base=None):
    p = b['p']; h = floors * fh + 2; base = building(p, h, wall, win, base=base, roof=roof or b['roof'], per=per, ww=ww, fh=fh, wy=wy, bw_=bw_, bh=fh if bw_ else 0, skip=.8, typ=typ)
    m, sub, x0, z0 = cellmask(p); rim = m & ~nd.binary_erosion(m, structure=np.ones((3, 3))); inn = m & ~rim; zi, xi = np.nonzero(inn); y0 = 8 + base; X, Z = xi + x0, zi + z0
    for k in range(floors):
        V[Z, X, y0 + k * fh:y0 + (k + 1) * fh] = ID['indoor']; V[Z, X, y0 + (k + 1) * fh - 1] = np.where((X % 6 == 0) & (Z % 6 < 2), ID['ceil_light'], ID['ceil_plain'] if 'ceil_plain' in ID else ID['wall_in'])
        if k: V[Z, X, y0 + k * fh - 1] = np.where((X % 6 == 0) & (Z % 6 < 2), ID['ceil_light'], ID['floor_terrazzo'])
    S[Z, X] = ID['floor_terrazzo']; V[Z, X, y0 + floors * fh] = ID[roof or b['roof']]; V[Z, X, y0 + floors * fh + 1:] = 0
    # columns
    c = p.representative_point(); mr = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    if np.hypot(*(mr[1] - mr[0])) < np.hypot(*(mr[2] - mr[1])): mr = np.roll(mr, -1, 0)
    u = mr[1] - mr[0]; L = np.hypot(*u); u /= L; v = mr[3] - mr[0]; Wd = np.hypot(*v); v /= Wd; o = mr[0]; deep = p.buffer(-2.5).intersection(box(3, 3, W - 3, D - 3))
    for a in np.arange(9, L - 5, 12):
        for q in ([Wd * .3, Wd * .7] if Wd > 24 else [Wd * .5]):
            t = o + u * a + v * q
            if deep.contains(Point(t)):
                for k in range(floors): V[int(t[1]), int(t[0]), y0 + k * fh:y0 + (k + 1) * fh - 1] = ID['granite']
    ex = lambda x, z: deep.contains(Point(x, z)); ang = math.atan2(u[1], u[0]); bi = name
    # lift and room record
    if floors > 1:
        cand = sorted(((a, b) for a in np.arange(.1, .95, .05) for b in np.arange(.12, .9, .06)), key=lambda q: abs(q[0] - .5) * L + abs(q[1] * Wd - Wd * .5 - 2.2) * 2); cand.insert(0, (.5, .5 + 2.2 / Wd))
        for a, b_ in cand:
            t = o + u * L * a + v * Wd * b_
            if all(ex(*(t + u * i + v * j)) for i, j in ((0, 0), (2, 0), (-2, 0), (0, 1.5), (0, -1.5))): break
        LM['lifts'].append([bi, round(float(t[0]), 2), round(float(t[1]), 2), round(ang, 3), y0, fh, floors])
        for k in range(floors): LM['furn'].append(('lift', y0 + k * fh, t[0] - u[0] * .9, t[1] - u[1] * .9, ang))
    for k in range(floors): LM['rooms'].append((bi, rooms[min(k, len(rooms) - 1)], 0, float(c.x), float(c.y), L / 2, Wd / 2, ang, y0 + k * fh, fh, k + 1))
    for k in range(floors):
        for kind, s0, s1, st, off, da in furn:
            for a in np.arange(s0 * L, s1 * L, st):
                t = o + u * a + v * Wd * off
                if ex(*t) and V[int(t[1]), int(t[0]), y0 + k * fh] == ID['indoor']: LM['furn'].append((kind, y0 + k * fh, t[0], t[1], ang + da))
    # doors
    nd_ = 0
    for a, b_ in edges(p):
        d = b_ - a; l = np.hypot(*d)
        if l < 9: continue
        d /= l; n = np.array([-d[1], d[0]])
        for s in np.arange(min(l / 2, doors_every / 2), l - 3, doors_every):
            t = a + d * s; f = t + n * 2.4
            if not (8 < f[0] < W - 8 and 8 < f[1] < D - 8) or water[int(f[1]), int(f[0])] or abs(g[int(f[1]), int(f[0])] - base) > 1.1 or BID[int(f[1]), int(f[0])]: continue
            for q in np.arange(-1.3, 1.31, .3):
                for w_ in np.arange(-2.3, .9, .4):
                    x, z = int((t + d * q + n * w_)[0]), int((t + d * q + n * w_)[1])
                    if m[z - z0, x - x0]: V[z, x, y0:y0 + 3] = ID['indoor']
            LM['doors'].append((t[0] - n[0] * .3, t[1] - n[1] * .3, y0, math.atan2(n[1], n[0]), 0, 3.0)); nd_ += 1
    LM['halls'].append((name, float(c.x), float(c.y), y0, nd_)); return base, h
SEATS = (('seat', .2, .8, 5, .3, 0), ('seat', .2, .8, 5, .62, math.pi), ('plant', .08, .95, 17, .12, 0), ('bins', .15, .9, 40, .9, 0))
def tower(wall, win, roof='roof_gray', **k):
    def f(b):
        h = 3 * b['f'] + 5; q = dict(per=3.6, ww=2.6, wy=(.7, 2.5), bh=6, bw_='granite_dk', skip=2); q.update(k); return building(b['p'], h, wall, win, roof=roof, **q), h
    return f
SPEC['華冠大樓'] = tower('stonebeige', 'win_blue'); SPEC['基隆長榮桂冠酒店'] = tower('cream', 'win_dark', 'roof_green', per=4, ww=2.4); SPEC['東方帝景'] = tower('wall_tile', 'win_dark'); SPEC['世紀首席'] = tower('brick_pink', 'win_dark'); SPEC['國泰人壽大樓'] = tower('white', 'win_blue')
SPEC['基隆市政府'] = lambda b: (building(b['p'], 17, 'tan', 'win_dark', roof='roof_gray', per=4, ww=2.6, fh=4, wy=(1, 3), bh=4, bw_='granite'), 17)
SPEC['基隆關稅大廈'] = lambda b: (building(b['p'], 21, 'tan', 'win_dark', roof='roof_gray', per=3.6, ww=2.2, fh=4, wy=(1, 3), bh=4, bw_='granite'), 21)
SPEC['虎仔山大船入港迴車塔'] = lambda b: (building(b['p'], 28, 'white', 'win_teal', roof='roof_gray', per=5, ww=4.7, fh=4, wy=(1.2, 3.2)), 28)
SPEC['大佛禪院'] = lambda b: (temple(b['p'], b), 14)
SPEC['麗都蝶客花園'] = lambda b: None       # the name covers a whole block; its houses are filled in separately
SPEC['基隆燈塔'] = SPEC['球子山燈塔'] = SPEC['光華塔'] = SPEC['主普壇'] = SPEC['基隆塔'] = lambda b: None
SPEC['國門廣場玻璃屋'] = lambda b: (building(b['p'], 5, 'steel_white', 'win_teal', roof='roof_white', typ=2, per=2.4, ww=2.2, fh=4, wy=(.1, 3.6)), 5)
exec(open('navybase.py').read()); exec(open('cityrooms.py').read())
# ---- everything that is not a mapped building
def lamp(x, z, h=5):
    x, z = int(x), int(z)
    if not (4 < x < W - 4 and 4 < z < D - 4) or water[z, x] or road[z, x] or V[z, x, 8:].any() or deck[z, x] or BID[z, x]: return
    y = int(round(g[z, x])) + 8; V[z, x, y:y + h - 1] = ID['post']; V[z, x, y + h - 1] = ID['lamp']; LM['lamps'].append([x, y + h - 1, z])
def extra_structures():
    global S
    # oil tanks of the depot on the hill, white tanks at W12, silos and cement plant
    tanks = [r['g'] for r in inf if r['class'] == 'storage_tank' and r['g'].area > 0]
    for t in tanks:
        c = t.centroid; r = math.sqrt(t.area / math.pi); i = int(min(D - 1, c.y)), int(min(W - 1, c.x)); q = P1[i]; m, sub, *_r = cellmask(t); V[sub][m] = 0; EID[sub][m] = 0
        building(cyl(c.x, c.y, r), 13 if r > 12 else 10, 'white', 'win_dark', roof='roof_blue' if int(q[2]) > int(q[0]) + 24 else 'roof_red' if q[0] > q[2] else 'roof_green', typ=0, parapet=0)
    for i, (x, z) in enumerate([(455, 1818), (459, 1832), (463, 1849), (468, 1864), (473, 1820), (477, 1836), (482, 1852), (488, 1867), (546, 1810)][:8]): building(cyl(x * 1.0 + 92, z - 5, 6.2), 10, 'white', 'win_dark', roof='roof_white', typ=0, parapet=0, base=0)
    for x, z in ((746, 2088), (776, 2090)): building(cyl(x, z, 9), 26, 'steel_white', 'win_dark', roof='roof_white', typ=0, parapet=0, base=0)
    for x, z in ((1325, 313), (1311, 335)): building(cyl(x, z, 14), 34, 'concrete', 'win_dark', roof='roof_gray', typ=0, parapet=0, base=0)
    for t in np.linspace(0, 1, 160):   # blue covered conveyor from the cement silos to the quay
        x, z, y = 1312 + 46 * t, 366 + 101 * t, 30 - 12 * t; V[int(z), int(x) - 2:int(x) + 3, int(y):int(y) + 3] = ID['roof_blue']
        if int(t * 159) % 26 == 0: V[int(z), int(x), 8:int(y)] = ID['steel_blue']
    # the power station: four long halls and three striped stacks
    for r in inf:
        if r['class'] == 'generator' and r['g'].area > 0: building(Polygon(r['g'].simplify(3).exterior), 34, 'wall_gray', 'win_dark', roof='roof_gray', typ=0, base=0)
    for x, z in ((196, 176), (311, 266), (356, 301)):
        building(cyl(x, z, 5.4, 16), 140, 'white', 'win_dark', roof='steel_dark', typ=0, parapet=0, base=0); m, sub, x0, z0 = cellmask(cyl(x, z, 5.4, 16)); zz, xx = np.nonzero(m & ~nd.binary_erosion(m))
        for y in range(98, 146, 16): V[zz + z0, xx + x0, y:y + 8] = ID['steel_red']
        EID[sub][m] = 0
    keelung_tower(); cruise_deck(); trims(); station_canopy(); pudu(); decks_and_tunnels(); quayside(); platform(); navybase(); lights()
def station_canopy():
    p = Polygon([(207.6, 2997), (229.3, 3006.8), (226, 3016), (214.5, 3035.4), (195.7, 3054.6), (182.5, 3045.4), (188.4, 3023.6), (203.2, 3010)]); m, sub, x0, z0 = cellmask(p); m &= (BID[sub] == 0) & ~road[sub]; b = int(round(np.median(g[sub][m]))); z, x = np.nonzero(m); y = 8 + b
    V[z + z0, x + x0, y + 6] = ID['roof_white']; sky = ((x + z) % 9 < 2) & ((x - z) % 12 < 6); V[z[sky] + z0, x[sky] + x0, y + 6] = ID['win_teal']; S[z + z0, x + x0] = ID['tilepave']; FINE.append((p, m, x0, z0)); NOTREE[sub] |= m
    e = nd.binary_erosion(m, iterations=2)
    for a, c in zip(*np.nonzero(e)):
        if (a + z0) % 9 == 0 and (c + x0) % 9 == 0: V[a + z0, c + x0, y:y + 6] = ID['steel_white']
def keelung_tower():
    x, z = 1045, 2902; b = max(0, int(round(np.median(g[z - 6:z + 7, x - 7:x + 8])))); g[z - 8:z + 9, x - 9:x + 10] = b; y0 = 8 + b; O = 'seat_org'; NOTREE[z - 14:z + 15, x - 16:x + 17] = 1; S[z - 8:z + 9, x - 9:x + 10] = ID['tilepave']; V[z - 9:z + 10, x - 10:x + 11] = 0; EID[z - 9:z + 10, x - 10:x + 11] = 0
    for a in (-7, 5):
        for c in (-6, 4): V_(x + a, x + a + 2, z + c, z + c + 2, y0, y0 + 50, O)
    for y in range(y0 + 9, y0 + 50, 10):
        V_(x - 7, x + 7, z - 6, z - 5, y, y + 1, O); V_(x - 7, x + 7, z + 5, z + 6, y, y + 1, O); V_(x - 7, x - 6, z - 6, z + 6, y, y + 1, O); V_(x + 6, x + 7, z - 6, z + 6, y, y + 1, O)
    V_(x - 2, x + 3, z - 2, z + 3, y0, y0 + 50, 'win_teal'); V_(x - 1, x + 2, z - 1, z + 2, y0, y0 + 49, 'indoor')
    V_(x - 1, x + 2, z + 2, z + 3, y0, y0 + 3, 'indoor')
    ty = y0 + 48; V_(x - 12, x + 11, z - 9, z + 8, ty, ty + 1, 'steel_white'); V[z - 9:z + 8, x - 12, ty + 1] = V[z - 9:z + 8, x + 10, ty + 1] = V[z - 9, x - 12:x + 11, ty + 1] = V[z + 7, x - 12:x + 11, ty + 1] = ID['rail']
    V_(x - 2, x + 3, z - 2, z + 3, ty + 1, ty + 5, 'win_teal'); V_(x - 1, x + 2, z - 1, z + 2, ty, ty + 4, 'indoor'); V_(x - 1, x + 2, z + 2, z + 3, ty + 1, ty + 4, 'indoor'); V_(x - 1, x + 2, z - 1, z + 2, ty, ty + 1, 'steel_white')
    V_(x - 26, x + 20, z - 7, z - 5, ty + 9, ty + 11, O); V_(x - 26, x + 20, z + 4, z + 6, ty + 9, ty + 11, O)
    for a in (-24, -7, 5, 18): V_(x + a, x + a + 2, z - 7, z + 6, ty + 11, ty + 12, O)
    for a in (-7, 5):
        for c in (-7, 4): V_(x + a, x + a + 2, z + c, z + c + 2, ty, ty + 10, O)
    LM['lifts'].append(['基隆塔', x + .5, z + .5, math.pi / 2, y0, ty + 1 - y0, 2]); LM['points']['tower'] = [x, z, y0, ty + 1]
    # skybridge from the deck to the hill of the Zhupu altar
    e_ = (1062, 2962); plank((x + .5, z + 7), e_, ty, float(g[e_[1], e_[0]]) + 7, 3)
def plank(a, b, ya, yb, w, mat='deck_wood', rail=True):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; n = np.array([-d[1], d[0]]); bow = 0.
    for s in np.arange(6, L - 6, 1.):      # arch high enough to keep 5 m clear over any road below
        t = a + d * s; x, z = int(t[0]), int(t[1])
        if road[z, x]: bow = max(bow, (g[z, x] + 13.5 - ya - (yb - ya) * s / L) / math.sin(math.pi * s / L))
    if bow > .3 * L / math.pi * 1.6: say('steep footbridge', a, round(bow, 1)); bow = .48 * L / math.pi
    yy_ = lambda s: int(round(ya + (yb - ya) * s / L + bow * math.sin(math.pi * s / L)))
    for s in np.arange(0, L, .35):
        y = yy_(s)
        for q in np.arange(-w / 2 - .7, w / 2 + .71, .4):
            t = a + d * s + n * q; x, z = int(t[0]), int(t[1])
            if not (0 < x < W and 0 < z < D) or g[z, x] + 7 >= y + .5: continue
            side = abs(q) > w / 2
            if V[z, x, y] in (0, ID['rail']): V[z, x, y] = ID[mat]
            if rail and side and V[z, x, y + 1] == 0: V[z, x, y + 1:y + (3 if rail == 'ghost' else 2)] = ID['ghost' if rail == 'ghost' else 'rail']
            elif not side: V[z, x, y + 1:y + 4] = 0
    for s in np.arange(14, L - 8, 22):
        t = a + d * s; x, z = int(t[0]), int(t[1]); y = yy_(s); y1 = 8 + int(round(g[z, x]))
        if y - y1 > 2 and not road[z, x] and not BID[z, x]: V[z:z + 2, x:x + 2, y1:y] = ID['concrete']
def pudu():
    p = next(b['p'] for b in B if b['n'] == '主普壇'); base = int(round(np.median(g[cellmask(p)[1]]))); building(p, 5, 'granite', 'win_dark', base=base, roof='tilepave', per=4, ww=2, fh=4, wy=(.6, 3)); c = p.centroid
    q = cyl(c.x, c.y, 10, 8); fill(q, 13 + base, 19 + base, 'brick_red')
    for i in range(6):
        r = 12.5 - i * 1.9; fill(cyl(c.x, c.y, r, 8), 19 + base + i, 20 + base + i, 'ghost' if i else 'roof_orange')
    fill(cyl(c.x, c.y, 4, 8), 25 + base, 29 + base, 'brick_red')
    for i in range(4): fill(cyl(c.x, c.y, 6 - i * 1.6, 8), 29 + base + i, 30 + base + i, 'ghost' if i else 'roof_orange')
    LM['roofs'] += [[round(c.x, 2), round(c.y, 2), 0, 27, 0, 19 + base], [round(c.x, 2), round(c.y, 2), 0, 13.5, 0, 29 + base]]
    named['主普壇'] = [(c.x, c.y, 8 + base, 25, p)]
    # the Magpie Bridge between the altar hill and the Guanyin hill
    plank((1131, 2942), (1252, 2930), float(g[2942, 1129]) + 7, float(g[2930, 1256]) + 7, 3)
def cruise_deck():
    """the plaza over the canal mouth, the wide stairs, the deck across Zhongzheng Road and its looping ramps, after press photos of November 2026"""
    P = cruise; box_ = lambda s0, s1, t0, t1: Polygon([P(s0, t0), P(s0, t1), P(s1, t1), P(s1, t0)])
    def cells(p, ok=None): m, sub, x0, z0 = cellmask(p); m = m & (BID[sub] == 0) & ~water[sub]; z, x = np.nonzero(m); return z + z0, x + x0, m, sub, x0, z0
    for q, n in ((box_(-79, -1, -15.5, 15.5), 'granite'), (Polygon([(615.5, 3073), (633, 3046), (650, 3021), (664, 3034), P(33, -24), P(33, 26), (603, 3101), (600, 3098)]), 'granite')):
        z, x, m, sub, x0, z0 = cells(q); k = ~road[z, x]; z, x = z[k], x[k]; S[z, x] = ID[n]; NOTREE[z, x] = 1; V[z, x, 8:] = 0
    dk_ = Polygon([P(0, -16.5), P(26, -10.5), P(43, -13), P(46, -6), P(47, 10), P(41, 15.5), P(26, 12.5), P(0, 16.5)]); top_ = Polygon([P(0, -16.5), P(26, -10.5), P(43, -13), P(46, -6), P(47, 10), P(41, 15.5), P(26, 12.5), P(0, 16.5)])
    dk_ = unary_union([dk_, LineString([P(41, -10.6), P(56, -19), P(63.5, -9), P(64.5, 6), P(61, 21), P(51, 31)]).buffer(2.4, cap_style='flat', join_style='mitre'), LineString([P(38, 11), P(51, 30), P(51, 33)]).buffer(2.5, cap_style='flat', join_style='mitre')]); m, sub, x0, z0 = cellmask(dk_); z, x = np.nonzero(m); Z, X = z + z0, x + x0
    V[Z, X, 9:20] = 0; V[Z, X, 13] = ID['granite']; NOTREE[sub] |= m; FINE.append((dk_, m, x0, z0)); rim = m & ~nd.binary_erosion(m); z, x = np.nonzero(rim); s = -(x + x0 + .5 - 681) * .8535 - (z + z0 + .5 - 3094.5) * .521; t = -(x + x0 + .5 - 681) * .521 + (z + z0 + .5 - 3094.5) * .8535
    k = (s > 1.6) & ~((s > 49) & (s < 53) & (t > 31)); V[z[k] + z0, x[k] + x0, 14:16] = ID['ghost']
    for s in np.arange(-1, 48, 2.):          # legs stand on the kerbs only
        for t in (-9, 0, 9):
            a, b = P(s, t); a, b = int(a), int(b)
            if not road[b - 2:b + 3, a - 2:a + 3].any() and m[b - z0, a - x0] if (0 <= b - z0 < m.shape[0] and 0 <= a - x0 < m.shape[1]) else False:
                if not (V[b - 6:b + 7, a - 6:a + 7, 10] == ID['concrete']).any(): V[b - 1:b + 1, a - 1:a + 1, 8:13] = ID['concrete']
    for k in range(6): z, x, *_r = cells(box_(-12.6 + 2.1 * k, -10.5 + 2.1 * k + .3, -16.5, 16.5)); V[z, x, 8:20] = 0; V[z, x, 8:9 + k] = ID['ghost']; NOTREE[z, x] = 1
    for q in (-1, 1): z, x, *_r = cells(box_(-3.4, 1.6, 8.8 * q, 16 * q)); V[z, x, 14:18] = ID['ghost']
    for q in (P(56, -17), P(63, 0), P(60, 20), P(51, 28)): x, z = int(q[0]), int(q[1]); V[z:z + 1, x:x + 1, 7 if water[z, x] else 8:13] = ID['concrete']
    plank(P(51, 32), P(49, 66), 13, 7 + float(g[int(P(49, 66)[1]), int(P(49, 66)[0])]), 4.6, 'granite', 'ghost')
    for s in np.arange(-20, -78, -9.5):
        for t in (-12.8, 12.8): lamp(*P(s, t), 7)
        for t in (-14, 14): LM.setdefault('trees', []).append(P(s - 4.5, t))
    # fine parts, drawn as one model: x to the north-east, -z to the harbour
    M_ = []; bx = lambda x, y, z, w, h, d, col_, m=0, ry=0, rx=0, **o: M_.append([round(float(v), 3) for v in (x, y, z, w, h, d)] + [col_, m, round(float(ry), 4), round(float(rx), 4), o])
    for i in range(30): bx(0, 0, 12.6 - .42 * (i + .5), 33, .2 * (i + 1), .42, '#8f8878' if i % 2 else '#a39b89')
    for x in (-16.7, 16.7): bx(x, 0, 6.3, .3, 6.9, 12.8, '#d5d6d4')
    for x in (-10.5, -3.5, 3.5, 10.5): bx(x, 3.95, 6.3, .06, .06, 13.4, '#7d858a', 1, 0, .4445); [bx(x, .2 * i + .1, 12.6 - .42 * i - .2, .05, .95, .05, '#7d858a', 1) for i in range(1, 31, 5)]
    for q in (-1, 1):
        bx(q * 12.6, 6, .9, 7.6, 3.9, 5, '#8d9297', 1, tx=.62, sx=1.35 * q, bev=.5); bx(q * 15.4, 9.75, .9, 9, .32, 5.6, '#a3a8ac', 1, tx=.9)
        for i in range(11): bx(q * (9.02 + i * .31), 6.35 + i * .31, .9, .1, .12, 4.4, '#5f666b', 1)
        bx(q * 14.6, 6, 3.46, 1.6, 2.3, .08, '#2b3338', 2)
    rails = []
    for R_ in [dk_.exterior, *dk_.interiors]:
        q = np.array(R_.coords); q = np.c_[-(q[:, 0] - 681) * .8535 - (q[:, 1] - 3094.5) * .521, -(q[:, 0] - 681) * .521 + (q[:, 1] - 3094.5) * .8535]; rails += [(a, b, 6, 6) for a, b in zip(q[:-1], q[1:]) if not (max(a[0], b[0]) < 1) and not (min(a[1], b[1]) > 28 and abs(a[0] - b[0]) > 2.5 and max(a[1], b[1]) > 32.5)]
    for o in (-2.6, 2.6): rails.append((np.array([51 + o, 33.]), np.array([49 + o, 66.]), 6, .3))
    for a, b, ya, yb in rails:
        l = math.hypot(*(b - a)); n = max(1, round(l / 2.2)); ry = math.atan2(b[1] - a[1], b[0] - a[0]); rx = math.atan2(yb - ya, l); cx, cz = -(a[1] + b[1]) / 2, -(a[0] + b[0]) / 2
        if l < .4: continue
        for h_, w_ in ((1.12, .07), (.78, .03), (.5, .03), (.24, .03)): bx(cx, (ya + yb) / 2 + h_, cz, w_, w_, l, '#b9bfc2', 4, ry, rx, c=1)
        for i in range(n + (n < 2)): f = i / n; bx(-(a[1] + (b[1] - a[1]) * f), ya + (yb - ya) * f, -(a[0] + (b[0] - a[0]) * f), .05, 1.12, .1, '#aab1b5', 4, ry)
        bx(cx, (ya + yb) / 2 - .55, cz, .22, .9, l + .1, '#d9dcdc', 0, ry, rx, c=1)
    way = [(3, 15.6, 13), (26, 11.6, 13), (39, 13.4, 13), (51, 29, 13), (50, 48, 10)]
    for (s0, t0, y0), (s1, t1, y1) in zip(way[:-1], way[1:]):
        dx, dz = -(t1 - t0), -(s1 - s0); l = math.hypot(dx, dz); ry = math.atan2(-dx, -dz); rx = math.atan2(y1 - y0, l); n = max(2, round(l / 2.4)); cx, cz = -(t0 + t1) / 2, -(s0 + s1) / 2; nx, nz = -dz / l, dx / l
        for o in (-1.7, 1.7): bx(cx + nx * o, (y0 + y1) / 2 - 7 + 3.3, cz + nz * o, .16, .22, l + .2, '#d7dadb', 1, ry, rx, c=1)
        bx(cx, (y0 + y1) / 2 - 7 + 3.42, cz, 3.3, .05, l, '#b9cdd2', 2, ry, rx, c=1)
        for i in range(n + 1):
            f = i / n; a, b, y = -(t0 + (t1 - t0) * f), -(s0 + (s1 - s0) * f), y0 + (y1 - y0) * f - 7
            bx(a, y + 3.2, b, 3.6, .2, .16, '#d7dadb', 1, ry)
            for o in (-1.7, 1.7): bx(a + nx * o, y, b + nz * o, .13, 3.25, .13, '#d7dadb', 1, ry)
    LM['mesh'] = [dict(k='cruise', p=[681, 8, 3094.5], a=-1.0225, d=900, b=M_)]
    # the port building beside it: grey posts, dark glass, long black sun blades on the upper floors, a white porch and the roof sign
    p = next((b['p'] for b in B if b['n'] == '基港大樓'), None); M_ = []
    if p is None: say('no port building'); return
    c = np.array(p.simplify(1.2).exterior.coords); mid = np.array([p.centroid.x, p.centroid.y]); south = max(c, key=lambda q: q[1]); O_ = np.round(south); C_ = c if p.simplify(1.2).exterior.is_ccw else c[::-1]
    for a, b in zip(C_[:-1], C_[1:]):
        d = b - a; l = np.hypot(*d)
        if l < 5: continue
        d /= l; n = np.array([-d[1], d[0]]); h_ = (a + b) / 2
        if p.contains(Point(h_ + n * .6)): n = -n
        s0 = max(0, 0); q = [s for s in np.arange(0, l, 1.) if np.hypot(*(a + d * s - south)) < 62]
        if len(q) < 5: continue
        s0, s1 = q[0], min(l, q[-1] + 1); L = s1 - s0; k = a + d * (s0 + s1) / 2 - O_; ry = math.atan2(-d[0], -d[1])
        for i in range(10): o = .6 + .45 * (i % 3 == 0); bx(k[0] + n[0] * o, 8.6 + i * .84, k[1] + n[1] * o, 1.3, .16, L * (1 if i > 4 else .95) + 1.4, '#191c1f', 1, ry)
        for s in np.arange(0, l, 5): t = a + d * s - O_ + n * .3; bx(t[0], 0, t[1], .5, 16.6, .5, '#8f9494', 0, ry)
        bx(k[0] - n[0] * 1.2, 17, k[1] - n[1] * 1.2, .3, 2.2, max(2, L - 3), '#c9cccc', 1, ry)
    a, b = max(((a, b) for a, b in zip(C_[:-1], C_[1:]) if np.hypot(*(b - a)) > 8), key=lambda q: (q[0][1] + q[1][1]) - .0 * np.hypot(*(q[1] - q[0]))); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]); n = -n if p.contains(Point((a + b) / 2 + n * .6)) else n; k = (a + b) / 2 + n * 5.2 - O_; ry = math.atan2(-d[0], -d[1])
    bx(k[0], 4.6, k[1], 9.6, .7, 15, '#eef0ee', 0, ry)
    for u_ in (-5.5, 5.5): t = k + n * 3.4 + d * u_; bx(t[0], 0, t[1], .9, 4.6, .9, '#e3e5e3', 0, ry)
    LM['mesh'].append(dict(k='portb', p=[float(O_[0]), 8, float(O_[1])], a=0, d=900, b=M_))
def trims():
    """what photographs of 2025 and 2026 show on four fronts by the harbour, as one drawn model each, and the season's tree on the Ocean Plaza"""
    def start(n):
        if n not in named: say('no', n); return None
        cx, cz, y0, h, p = named[n][0]; M_ = []; O_ = np.round([cx, cz]); E_ = []
        for a, b in edges(p):
            a, b = np.array(a), np.array(b)
            d = b - a; l = float(np.hypot(*d))
            if l < 1.5: continue
            d = d / l; n_ = np.array([-d[1], d[0]]); n_ = -n_ if p.contains(Point((a + b) / 2 + n_ * .5)) else n_; E_.append((a, d, n_, l, math.atan2(-d[0], -d[1])))
        def bx(x, y, z, w, h, d, col_, m=0, ry=0, rx=0, **o): M_.append([round(float(v), 3) for v in (x - O_[0], y, z - O_[1], w, h, d)] + [col_, m, round(float(ry), 4), round(float(rx), 4), o])
        LM.setdefault('mesh', []).append(dict(k='t%d' % len(LM['mesh']), p=[float(O_[0]), float(y0), float(O_[1])], a=0, d=800, b=M_)); return p, h, E_, bx, O_, y0
    def along(e, s, o): t = e[0] + e[1] * s + e[2] * o; return t[0], t[1]
    q = start('基隆市文化中心')
    if q:      # white box with hardly a window on a granite arcade, slate band between them, three dark strips of glass towards the canal
        p, h, E_, bx, O_, y0 = q
        for e in E_:
            a, d, n, l, ry = e
            if l < 9: continue
            x, z = along(e, l / 2, 1.0); bx(x, 5.7, z, 2.4, 1.7, l + 1.8, '#5d6a79', 1, ry); x, z = along(e, l / 2, .1); bx(x, .1, z, .16, 4.9, l - 2, '#1d262d', 2, ry)
            for s in np.arange(1.2, l, 5.6): x, z = along(e, s, 1.35); bx(x, 0, z, 1.05, 5.8, 1.05, '#b5aa99', 0, ry)
            if n @ np.array([-.521, .853]) > .9 and l > 40:
                sg = 1 if d[0] > 0 else -1
                for k in range(3):
                    s = (l * .5 - sg * (l * .5 - (12 + 6.4 * k))); x, z = along(e, s, .3); bx(x, 8.2, z, .7, h - 9.4, 2.9, '#2a3340', 1, ry)
                    for f in range(7): x, z = along(e, s, .7); bx(x, 8.9 + f * 2.3, z, .08, 1.5, 2.2, '#7d97a8', 2, ry)
        c_ = np.array(p.centroid.coords[0]); u = np.array([.853, .521]); v = np.array([-.521, .853]); r = Polygon([c_ + u * a + v * b for a, b in ((8, -13), (30, -13), (30, 14), (8, 14))]).intersection(p.buffer(-3))
        if r.area > 50: m, sub, x0, z0 = cellmask(r); z, x = np.nonzero(m); V[z + z0, x + x0, y0 + h - 2:y0 + h + 5] = ID['steel_white']; V[z + z0, x + x0, y0 + h + 5] = ID['roof_gray']; FINE.append((r, m, x0, z0))
    q = start('海港大樓')
    if q:      # pale bands round every floor and the round tower on the corner towards the station
        p, h, E_, bx, O_, y0 = q
        for e in E_:
            for f in range(1, 6): x, z = along(e, e[3] / 2, .18); bx(x, f * 4 - .25, z, .5, .3, e[3] + .4, '#efe9da', 0, e[4])
        t = h - .6; bx(375.2, t + 2.6, 2883, 5.6, 5.2, 0, '#ece6d8', 0, k='c'); bx(375.2, t + 3.1, 2883, 5.68, 1.5, 0, '#35505c', 2, k='c'); bx(375.2, t + 5.5, 2883, 6.1, .5, 0, '#f3efe4', 0, k='c'); bx(375.2, t + 9.5, 2883, .07, 8, 0, '#c9ced0', 1, k='c'); bx(376.3, t + 12, 2883, 2.1, 1.3, .05, '#c8352b', 0)
        for i in range(12): a = i * math.pi / 6; bx(375.2 + 5.66 * math.cos(a), t + 2.3, 2883 + 5.66 * math.sin(a), .3, 1.6, .3, '#ece6d8', 0, -a)
    q = start('陽明海洋文化藝術館')
    if q:      # arches below, tall windows between flat pilasters above, a heavy cornice
        p, h, E_, bx, O_, y0 = q
        for e in E_:
            a, d, n, l, ry = e; x, z = along(e, l / 2, .3); bx(x, h - .9, z, .9, .5, l + .7, '#f0e9d8', 0, ry); bx(x, 5.0, z, .7, .4, l + .6, '#f0e9d8', 0, ry)
            if l < 6: continue
            k = max(1, int((l - 1.6) / 4.2 + .001)); o0 = (l - k * 4.2) / 2      # the same bays as the painted windows
            for i in range(k + 1):
                x, z = along(e, o0 + i * 4.2, .15); bx(x, 5.4, z, .36, h - 6.4, .6, '#e9e0cb', 0, ry)
                if i == k: break
                s_ = o0 + (i + .5) * 4.2; x, z = along(e, s_, .14); bx(x, .62, z, .42, .2, 2.5, '#efe7d4', 0, ry)
                for j in range(9): b_ = math.pi * (j + .5) / 9; x, z = along(e, s_ + 1.08 * math.cos(b_), .14); bx(x, 3.0 + 1.08 * math.sin(b_), z, .3, .36, .46, '#efe7d4', 0, ry, b_ - math.pi / 2, c=1)
                for w_ in (-1.05, 1.05): x, z = along(e, s_ + w_, .14); bx(x, .8, z, .3, 2.25, .32, '#efe7d4', 0, ry)
    x, z = 470, 3098; best = min(((math.hypot(a - x, b - z), a, b) for a in range(430, 520, 2) for b in range(3060, 3135, 2) if not water[b - 6:b + 7, a - 6:a + 7].any() and not road[b - 6:b + 7, a - 6:a + 7].any() and not V[b - 6:b + 7, a - 6:a + 7, 9:16].any() and not BID[b - 6:b + 7, a - 6:a + 7].any()), default=None)
    if best:
        _, x, z = best; y0 = 8 + int(round(g[z, x])); M_ = []; r_ = np.random.default_rng(17); NOTREE[z - 7:z + 8, x - 7:x + 8] = 1; LM['points']['xmas'] = [x, z]
        def bx(x, y, z, w, h, d, col_, m=0, ry=0, rx=0, **o): M_.append([round(float(v), 3) for v in (x, y, z, w, h, d)] + [col_, m, round(float(ry), 4), round(float(rx), 4), o])
        bx(0, .15, 0, 4.8, .3, 0, '#e8edf2', 0, k='c'); 
        for i in range(5): bx(0, 1.7 + i * 2.95, 0, 4.35 - i * .82, 3.0, 0, ['#14306f', '#183a82'][i % 2], 0, k='c', r2=round(4.35 - i * .82 - .95, 2))
        for i in range(16):      # inside: green walls with flowers
            a = 2 * math.pi * i / 16
            if abs(math.sin(a) - 1) < .1: continue
            bx(3.22 * math.cos(a), .3, 3.22 * math.sin(a), .12, 2.75, 1.32, ['#2f6b3a', '#3a7d45'][i % 2], 0, -a)
            for k in range(5): b_ = a + r_.uniform(-.17, .17); bx(3.08 * math.cos(b_), r_.uniform(.6, 2.8), 3.08 * math.sin(b_), .13, .13, .13, ['#f3a6c8', '#ffe28a', '#ffffff', '#e2607f'][k % 4], 3 if k % 2 else 0, k='s')
        for i in range(360):
            t = r_.random() ** 1.25; a = r_.random() * 6.283; r = (4.42 - t * 4.1); s = .07 + .08 * r_.random(); bx(r * math.cos(a), .5 + t * 14.4, r * math.sin(a), s, s, s, ['#8fd0ff', '#ffffff', '#5aa4ff', '#c9e8ff'][i % 4], 3, c=1)
        for i in range(26):      # snowflakes of light
            t = (i + .5) / 27; a = i * 2.4; r = 4.5 - t * 4.1
            for k in range(3): bx(r * math.cos(a), .9 + t * 13.6, r * math.sin(a), .07, .07, 1.05 - t * .5, '#eaf6ff', 3, -a, k * math.pi / 3, c=1)
        for i in range(14): a = -.9 + i * .13 + (.9 if i > 6 else 0); s = [.75, .45, .6, .35][i % 4]; bx(4.3 * math.sin(a), .5 + s + (i % 3) * .55, 4.3 * math.cos(a), s, s, s, ['#d45bf0', '#a94be0', '#f08be8'][i % 3], 3, k='s')
        bx(0, .3, 4.15, 1.7, 2.3, .5, '#123322', 0); bx(0, 2.6, 4.15, .85, .5, 0, '#123322', 0, k='c', ax=2)
        for j in range(15): b_ = math.pi * j / 14; bx(1.0 * math.cos(b_), 2.6 + 1.0 * math.sin(b_), 4.4, .2, .2, .2, '#ffc65a', 3, c=1)
        for w_ in (-1, 1): bx(w_, .3, 4.4, .16, 2.3, .16, '#ffc65a', 3)
        for k in range(4): bx(0, 16.1, 0, .2, .2, 1.7 if k % 2 else 2.5, '#ffcf5e', 3, math.pi / 2, k * math.pi / 4, c=1)
        LM['mesh'].append(dict(k='xmas', p=[x + .5, float(y0), z + .5], a=.35, d=1300, b=M_)); say('tree of lights at', x, z)
def decks_and_tunnels():
    dk = deck & ~emb; y = 8 + 7
    z, x = np.nonzero(dk); V[z, x, y - 2:y - 1] = ID['concrete']; V[z, x, y - 1] = ID['asphalt']; V[z, x, y:y + 4] = 0; WB[emb] = 1
    e_ = nd.binary_erosion(dk, structure=np.ones((3, 3))); mouth = nd.binary_dilation(tunM, iterations=2); in_ = nd.binary_erosion(dk | emb, structure=np.ones((3, 3))); rim = dk & ~in_ & ~mouth; z, x = np.nonzero(rim); V[z, x, y] = ID['concrete']
    rim = emb & ~in_ & ~mouth; hi = nd.binary_closing(rim & (g - nd.minimum_filter(g, 3) > 1.3), np.ones((13, 13))) & rim; lb, _ = nd.label(hi, np.ones((3, 3))); rim = hi & (np.bincount(lb.ravel()) >= 7)[lb]; z, x = np.nonzero(rim); r_ = np.round(g[z, x]); g[z, x] = np.maximum(g[z, x], r_); V[z, x, 8 + r_.astype(int)] = ID['concrete']      # parapet of the ramps, no gap below it
    FINE.append((K['embU'].buffer(-1.25, join_style='mitre'), in_ & emb, 0, 0)); EID[dk] = 0; NOTREE[nd.binary_dilation(dk, iterations=3)] = 1
    out.append((K['deckU'], -1)); out.append((K['embU'], -2)); FINE.append((K['deckU'].buffer(-1.25, join_style='mitre'), nd.binary_erosion(deck, structure=np.ones((3, 3))), 0, 0))
    acc = 0
    for k in K['elset']:
        p = K['pieces'][k]; ln = p['ln']; s = 0
        while acc + ln.length - s >= 24:
            s += 24 - acc; acc = 0; q = ln.interpolate(s); X, Z = int(q.x), int(q.y)
            if 3 < X < W - 3 and 3 < Z < D - 3 and dk[Z, X] and not road[Z - 1:Z + 2, X - 1:X + 2].any() and not BID[Z, X]:
                y1 = 2 if water[Z, X] else 8 + int(round(g[Z, X])); V[Z - 1:Z + 1, X - 1:X + 1, y1:13] = ID['concrete']
        acc += ln.length - s
    # tunnels: the hill closes over the road again
    fl = np.round(g).astype(int); face = nd.binary_dilation((road | tunM) & ~troof & nd.binary_dilation(tunM, iterations=3), iterations=13) & ~A['tover']   # head wall over the portal
    for z, x in zip(*np.nonzero(troof)):
        f = fl[z, x] + 14; t = max(f, min(int(round(hill[z, x])) + 7, H - 3)); c = V[z, x]
        if BID[z, x]: q = c[f:t + 1]; q[q == 0] = ID['stone']
        else: c[f:t] = ID['concrete' if face[z, x] else 'stone']; c[t] = ID['asphalt' if A['tover'][z, x] else 'concrete' if face[z, x] else 'forest']
        c[f - 6:f] = 0
    m = troof; WB[nd.binary_dilation(tunM, iterations=2)] = 1; por = m & ~nd.binary_erosion(m) & nd.binary_dilation((road | tunM) & ~troof, iterations=1); z, x = np.nonzero(por); V[z[:, None], x[:, None], fl[z, x][:, None] + np.arange(13, 16)] = ID['concrete']
    # small bridges over the canal
    for q, s in K['RB']:
        mm, sub, x0, z0 = cellmask(q); mm &= water[sub] & ~dk[sub]; z, x = np.nonzero(mm)
        if not len(z): continue
        V[z + z0, x + x0, 7] = ID['deck_wood' if s['foot'] else 'asphalt']; V[z + z0, x + x0, 6] = np.where(V[z + z0, x + x0, 6] == 0, ID['concrete'], V[z + z0, x + x0, 6])
    al = np.zeros((D, W), bool)
    for q, s in K['RB']: mm, sub, *_r = cellmask(q); al[sub] |= mm & water[sub]
    al &= ~dk; near = nd.binary_dilation(water & ~al); r_ = al & near; z, x = np.nonzero(r_); V[z, x, 8] = ID['rail']
def shore_at(x, z):
    q = main.exterior.interpolate(main.exterior.project(Point(x, z))); s = main.exterior.project(q); a, b = main.exterior.interpolate(s - 6), main.exterior.interpolate(s + 6); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); n = np.array([-d[1], d[0]])
    if not main.contains(Point(q.x + n[0] * 4, q.y + n[1] * 4)): n = -n
    return np.array([q.x, q.y]), d, n                      # point on the quay edge, along, towards the water
def ghostbox(c, u, L, B_, y0, y1, v=None):
    v = np.array([-u[1], u[0]]) if v is None else v; q = Polygon([c + u * L / 2 + v * B_ / 2, c - u * L / 2 + v * B_ / 2, c - u * L / 2 - v * B_ / 2, c + u * L / 2 - v * B_ / 2]); m, sub, x0, z0 = cellmask(q); z, x = np.nonzero(m); a = V[z + z0, x + x0, y0:y1]; a[a == 0] = ID['ghost']; a[a == ID['water']] = ID['ghost']; V[z + z0, x + x0, y0:y1] = a; NOTREE[sub] |= m
def hull(L, B_): return np.array([(L * .5, 0), (L * .46, B_ * .2), (L * .38, B_ * .42), (L * .3, B_ * .5), (-L * .44, B_ * .5), (-L * .5, B_ * .4), (-L * .5, -B_ * .4), (-L * .44, -B_ * .5), (L * .3, -B_ * .5), (L * .38, -B_ * .42), (L * .46, -B_ * .2)])
CC = {'red': (150, 62, 52), 'brown': (120, 78, 62), 'orange': (205, 112, 60), 'white': (222, 224, 222), 'blue': (62, 92, 140), 'sky': (110, 160, 195), 'green': (70, 130, 105), 'pink': (205, 95, 125), 'yellow': (205, 165, 80), 'gray': (150, 155, 160)}; CN = list(CC)
def quayside():
    V[water, 2:6] = np.where(V[water, 2:6] == 0, ID['water'], V[water, 2:6])
    for x, z, col, up in PORT.CRANES:
        p, d, n = shore_at(x, z); q = p + d * ((np.array([x, z]) - p) @ d); s = q - n * 4.5; r = q - n * 30.5
        for t in (-1, 1):
            for c in (s, r): ghostbox(c + d * t * 8.5, d, 2, 2, 8, 44)
        LM['cranes'].append([round(float(s[0]), 2), round(float(s[1]), 2), round(math.atan2(n[0], -n[1]), 4), col, up])
    for name, kind, x, z, L, Bm, hd, fb, col in PORT.SHIPS:
        p, d, n = shore_at(x, z); d = d if d @ np.array(hd) > 0 else -d; s = p + d * ((np.array([x, z]) - p) @ d) + n * (Bm / 2 + 1.6); v = np.array([-d[1], d[0]]); dk = 6 + fb
        poly = Polygon([s + d * a + v * b for a, b in hull(L, Bm)]); m, sub, x0, z0 = cellmask(poly); m &= water[sub]; zz, xx = np.nonzero(m); V[zz + z0, xx + x0, 3:dk] = ID['ghost']
        bays = []
        if kind == 'cont':
            rows = int((Bm - 2) // 2.5); u = -L * .40; house = -L * .24
            while u < L * .36:
                if abs(u - house) > 13:
                    k = float(np.clip((L * .5 - abs(u)) / (L * .16), .35, 1)); rw = max(4, int(rows * min(1, k + .1))); t = int(rng.choice([1, 2, 3, 3, 4, 5]))
                    if t: bays.append([round(u, 1), rw, t]); ghostbox(s + d * u, d, 12.2, rw * 2.5, dk, dk + int(round(t * 2.6)))
                u += 13.6
            ghostbox(s + d * house, d, 12, Bm - 2, dk, dk + 24)
        elif kind == 'tank': ghostbox(s - d * L * .40, d, 22, Bm - 4, dk, dk + 16)
        elif kind == 'cruise': ghostbox(s - d * L * .03, d, L * .78, Bm - 4, dk, dk + 26)
        elif kind == 'ferry': ghostbox(s - d * L * .02, d, L * .62, Bm - 3, dk, dk + 11)
        elif kind == 'work': ghostbox(s - d * L * .1, d, 18, 8, dk, dk + 7)
        else: ghostbox(s + d * 2, d, 9, 6, dk, dk + 6)
        LM['ships'].append(dict(n=name, k=kind, x=round(float(s[0]), 2), z=round(float(s[1]), 2), a=round(math.atan2(d[0], -d[1]), 4), L=L, B=Bm, d=dk, c=col, bays=bays))
    P3 = Image.open(f'{GEO}/PHOTO2025_3.png').convert('RGB'); tot = 0; pal = np.array([CC[c] for c in CN], float); used = np.zeros((D, W), bool)
    for pts, ang, dense in PORT.YARDS:
        P = Polygon(pts); a = math.radians(ang); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); q = np.array(pts, float); o = q.mean(0); U = (q - o) @ u; Vv = (q - o) @ v
        x0, z0, x1, z1 = P.bounds; x0, z0 = int(x0) - 3, int(z0) - 3; im = np.asarray(P3.crop((x0 * 3, z0 * 3, int(x1 + 4) * 3, int(z1 + 4) * 3))).astype(float); rec = []
        for vv in np.arange(Vv.min() + 1.4, Vv.max() - 1, 2.75):
            uu = U.min() + 3.1; prev = None
            while uu < U.max() - 2:
                c = o + u * uu + v * vv
                if not P.buffer(.8).contains(Point(c)) or road[int(c[1]), int(c[0])] or BID[int(c[1]), int(c[0])]: uu += 1.5; prev = None; continue
                s_ = [im[min(im.shape[0] - 1, max(0, int((w_[1] - z0) * 3))), min(im.shape[1] - 1, max(0, int((w_[0] - x0) * 3)))] for w_ in (c + u * e1 + v * e2 for e1 in (-2, -1, 0, 1, 2) for e2 in (-.5, 0, .5))]
                k = np.median(s_, 0); mx, mn = k.max(), k.min(); l = k.mean(); bluish = k[2] - k[0]; good = l > 186 or k[0] - k[2] > 12 or bluish > 42 or k[1] - k[0] > 26 and k[1] > k[2] or (dense and l > 172)
                if good:
                    ci = int(np.argmin(((pal - k) ** 2).sum(1))); h_ = int(rng.choice([3, 4, 4, 5] if dense else [1, 2, 2, 3])) if not (prev and prev[3] > 0 and rng.random() < .75) else prev[3]
                    if prev and prev[4] == ci and prev[2] == 1: prev[2] = 2; prev[0] = round(prev[0] + 3.05, 2); prev = None if 0 else [0, 0, 2, prev[3], ci]; uu += 6.1; continue
                    r_ = [round(uu, 2), round(vv, 2), 1, h_, ci]; rec.append(r_); prev = r_
                else: prev = None
                uu += 6.1
        for r_ in rec: ghostbox(o + u * r_[0] + v * r_[1], u, 6.1 * r_[2], 2.44, 8, 8 + int(round(r_[3] * 2.6)))
        tot += sum(r_[3] for r_ in rec); LM['yards'].append(dict(x=round(float(o[0]), 2), z=round(float(o[1]), 2), a=round(a, 4), s=rec))
    say('containers', tot, 'stacks', sum(len(y['s']) for y in LM['yards']))
    for x, z, ang, L in PORT.RTG:
        a = math.radians(ang); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, z], float)
        for s in (-1, 1):
            for t in (-1, 1): ghostbox(c + v * s * L / 2 + u * t * 5.5, u, 1.2, 1.2, 8, 24)
        LM['rtg'].append([x, z, round(a, 4), L])
    for n_, x, z, h_ in (('red', 1628, 427, 14), ('green', 2050, 309, 14), ('white', 1606, 63, 13), ('ball', 730, 1415, 12), ('kl', 1111, 407, 22), ('vts', 1604, 414, 30), ('guanyin', 1401, 2834, 24)):
        y = 8 + int(round(g[z, x])); y += 0; g[z - 5:z + 6, x - 5:x + 6] = y - 8; water[z - 5:z + 6, x - 5:x + 6] = 0; V[z - 5:z + 6, x - 5:x + 6] = 0; S[z - 5:z + 6, x - 5:x + 6] = ID['quay']; ghostbox(np.array([x + .5, z + .5]), np.array([1., 0]), 4 if h_ < 30 else 6, 4 if h_ < 30 else 6, y, y + h_ - 1); LM['points'][n_] = [x + .5, z + .5, y]; NOTREE[z - 9:z + 10, x - 9:x + 10] = 1; BID[z - 3:z + 4, x - 3:x + 4] = 0
def platform():
    # runway along z = 34, taxiway, hangars, proving ground; all of it invented
    S[20:48, 572:1294] = ID['runway']; S[33:35, 590:1276:1] = np.where((np.arange(590, 1276) // 12) % 2 == 0, ID['runway_w'], ID['runway'])[None]; S[56:64, 590:1290] = ID['asphalt']; WB[plat] = 1; S[150:236, 896:904] = np.where(plat[150:236, 896:904], ID['asphalt'], S[150:236, 896:904])
    for i, x in enumerate((1010, 1070, 1130)): hangar(x, 100)
    building(box(960, 104, 972, 116), 26, 'white', 'win_teal', roof='roof_white', typ=2, per=3, ww=2.8, fh=4, wy=(.5, 3.6), base=0); out[-1:] = out[-1:]
    for x in range(560, 1306): 
        for z in (12, 149):
            if not (884 <= x < 916 and z == 149): V[z, x, 8] = ID['rail']
    for z in range(12, 150): V[z, 560, 8] = V[z, 1305, 8] = ID['rail']
def hangar(x, z):
    building(box(x, z, x + 44, z + 34), 13, 'hangar', 'win_dark', roof='roof_metal', typ=0, parapet=0, base=0); V[z + 1:z + 33, x + 1:x + 43, 8:19] = ID['indoor']; V[z:z + 1, x + 4:x + 40, 8:17] = ID['indoor']; S[z:z + 34, x:x + 44] = ID['floor_terrazzo']
    for a in range(x + 6, x + 40, 8): V[z + 8:z + 28:6, a, 18] = ID['ceil_light']
def lights():
    for s in K['S']:
        if s['foot'] or s['c'] not in ('primary', 'secondary', 'tertiary', 'trunk', 'residential') or any(s['lv']): continue
        g_ = s['g']; st = 46 if s['c'] in ('primary', 'secondary', 'tertiary', 'trunk') else 74
        for t in np.arange(10, g_.length, st):
            a, b = g_.interpolate(t), g_.interpolate(t + 1); d = np.array([b.x - a.x, b.y - a.y])
            if np.hypot(*d) < .2: continue
            d /= np.hypot(*d); 
            for o in (s['w'] / 2 + 1.2, s['w'] / 2 + 2.2):
                n0 = len(LM['lamps']); lamp(a.x - d[1] * o, a.y + d[0] * o, 6)
                if len(LM['lamps']) > n0: break
    for x in range(600, 1300, 60): lamp(x, 146, 5)
    for a, b in (((372, 3042), (520, 3146)), ((345, 2990), (420, 2940)), ((1080, 2952), (1130, 2950)), ((730, 2880), (660, 3000))):
        for t in np.linspace(0, 1, 7): lamp(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 4)
    say('lamps', len(LM['lamps']))
