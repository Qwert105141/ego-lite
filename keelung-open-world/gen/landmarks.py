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
    u = mr[1] - mr[0]; L = np.hypot(*u); u /= L; v = mr[3] - mr[0]; Wd = np.hypot(*v); v /= Wd; o = mr[0]; deep = p.buffer(-2.5)
    for a in np.arange(9, L - 5, 12):
        for q in ([Wd * .3, Wd * .7] if Wd > 24 else [Wd * .5]):
            t = o + u * a + v * q
            if deep.contains(Point(t)):
                for k in range(floors): V[int(t[1]), int(t[0]), y0 + k * fh:y0 + (k + 1) * fh - 1] = ID['granite']
    ex = lambda x, z: deep.contains(Point(x, z)); ang = math.atan2(u[1], u[0]); bi = name
    # lift and room record
    if floors > 1:
        for a in np.arange(.5, .95, .05):
            t = o + u * L * a + v * (Wd * .5 + 2.2)
            if ex(*t) and ex(*(t + u * 2)): break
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
            if not (2 < f[0] < W - 2 and 2 < f[1] < D - 2) or water[int(f[1]), int(f[0])] or abs(g[int(f[1]), int(f[0])] - base) > 1.1 or BID[int(f[1]), int(f[0])]: continue
            for q in np.arange(-1.3, 1.31, .3):
                for w_ in np.arange(-2.3, .9, .4):
                    x, z = int((t + d * q + n * w_)[0]), int((t + d * q + n * w_)[1])
                    if m[z - z0, x - x0]: V[z, x, y0:y0 + 3] = ID['indoor']
            LM['doors'].append((t[0] - n[0] * .3, t[1] - n[1] * .3, y0, math.atan2(n[1], n[0]), 0, 3.0)); nd_ += 1
    LM['halls'].append((name, float(c.x), float(c.y), y0, nd_)); return base, h
SEATS = (('seat', .2, .8, 5, .3, 0), ('seat', .2, .8, 5, .62, math.pi), ('plant', .08, .95, 17, .12, 0), ('bins', .15, .9, 40, .9, 0))
@spec('基港大樓')
def _(b): return hall(b, 3, 5, 'white', 'win_teal', '基隆港東岸旅客中心', ['出境大廳', '入境與海關', '辦公層'], roof='turf_a', per=6, ww=5, wy=(.6, 4.2), furn=SEATS + (('counter', .3, .6, 4, .5, 0), ('gate', .65, .75, 3, .5, 0), ('screenL', .2, .8, 30, .5, 0)))
@spec('西二西三碼頭倉庫')
def _(b): return hall(b, 2, 5, 'brick_pink', 'win_dark', '西岸旅客碼頭（西2、西3）', ['旅客大廳', '候船室'], roof='roof_gray', per=6, ww=3, furn=SEATS + (('counter', .3, .5, 4, .5, 0), ('gate', .55, .62, 3, .5, 0)))
@spec('基隆車站（南站）')
def _(b): return hall(b, 2, 5, 'steel_white', 'win_teal', '基隆車站南站', ['售票大廳', '月台聯絡層'], roof='roof_white', per=4, ww=3.4, typ=2, furn=(('gate', .3, .6, 3, .5, 0), ('vending', .2, .8, 8, .8, -math.pi / 2), ('seat', .2, .8, 6, .3, 0), ('plant', .1, .9, 11, .15, 0)))
@spec('基隆車站（北站）')
def _(b): return hall(b, 2, 5, 'steel_white', 'win_teal', '基隆車站北站', ['大廳', '候車層'], roof='roof_white', per=4, ww=3.4, typ=2, furn=(('gate', .4, .6, 3, .5, 0), ('seat', .2, .8, 6, .3, 0), ('plant', .1, .9, 11, .2, 0)))
@spec('EAST COAST by BREEZE')
def _(b): return hall(b, 4, 5, 'white', 'win_blue', '東岸廣場 EAST COAST', ['商店街', '服飾與生活', '餐廳', '影音與停車'], roof='roof_white', per=6, ww=4.6, wy=(.8, 3.8), furn=(('gondola', .12, .9, 7, .25, math.pi / 2), ('gondola', .12, .9, 7, .75, math.pi / 2), ('cashier', .3, .7, 20, .5, 0), ('plant', .1, .9, 21, .42, 0), ('coffee', .6, .85, 6, .58, 0)))
@spec('海港大樓')
def _(b): return hall(b, 5, 4, 'tan', 'win_dark', '海港大樓', ['門廳', '辦公室'], roof='roof_gray', per=3.6, ww=2.2, wy=(1, 3), bw_='granite', furn=(('desk', .1, .9, 6, .3, 0), ('cabinet', .1, .9, 9, .1, math.pi / 2), ('plant', .1, .9, 15, .8, 0)))
@spec('基隆城際轉運站')
def _(b): return hall(b, 4, 4, 'wall_gray', 'win_teal', '基隆城際轉運站', ['候車大廳', '停車場'], roof='roof_tin', per=5, ww=4, typ=1, furn=(('seat', .1, .9, 5, .5, 0), ('vending', .2, .9, 25, .8, 0)))
def tower(wall, win, roof='roof_gray', **k):
    def f(b):
        h = 3 * b['f'] + 5; q = dict(per=3.6, ww=2.6, wy=(.7, 2.5), bh=6, bw_='granite_dk', skip=2); q.update(k); return building(b['p'], h, wall, win, roof=roof, **q), h
    return f
SPEC['華冠大樓'] = tower('stonebeige', 'win_blue'); SPEC['基隆長榮桂冠酒店'] = tower('cream', 'win_dark', 'roof_green', per=4, ww=2.4); SPEC['東方帝景'] = tower('wall_tile', 'win_dark'); SPEC['世紀首席'] = tower('brick_pink', 'win_dark'); SPEC['國泰人壽大樓'] = tower('white', 'win_blue')
SPEC['基隆市政府'] = lambda b: (building(b['p'], 17, 'brick_pink', 'win_dark', roof='roof_gray', per=4, ww=2.6, fh=4, wy=(1, 3), bh=4, bw_='granite'), 17)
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
    keelung_tower(); station_canopy(); pudu(); decks_and_tunnels(); quayside(); platform(); navybase(); lights()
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
            if rail and side and V[z, x, y + 1] == 0: V[z, x, y + 1] = ID['rail']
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
