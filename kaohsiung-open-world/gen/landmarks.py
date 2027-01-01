# executed inside s6_voxel.py: hand-made buildings and harbour structures
LM = {'halls': [], 'lifts': [], 'furn': [], 'doors': [], 'rooms': [], 'lamps': [], 'signs': [], 'cranes': [], 'ships': [], 'yards': [], 'rtg': [], 'points': {}, 'roofs': [], 'models': [], 'boats': [], 'pods': [], 'bridge': None}
SKIP = []
def cyl(x, z, r, n=20): return Polygon([(x + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n)) for i in range(n)])
def V_(x0, x1, z0, z1, y0, y1, n): V[z0:z1, x0:x1, y0:y1] = ID[n]
def fill(p, y0, y1, n, only=None):
    m, sub, x0, z0 = cellmask(p); z, x = np.nonzero(m if only is None else m & only[sub]); V[z + z0, x + x0, y0:y1] = ID[n] if isinstance(n, str) else n; return m, sub, x0, z0
def temple(p, b):
    base = building(p, 6, 'brick_red', 'win_dark', roof='roof_orange', per=4, ww=2, fh=5, wy=(.6, 3.2), parapet=0, bw_='granite', bh=1)
    if base is None: return None
    q = p.buffer(1.0); R_ = q.minimum_rotated_rectangle; ok = q.area / R_.area > .72
    if ok:  # a smooth tiled roof is drawn as a model; its voxels only stop people and cars
        e = np.array(R_.exterior.coords)[:4]; u = e[1] - e[0]; v = e[2] - e[1]; u, v = (u, v) if np.hypot(*u) >= np.hypot(*v) else (v, u); LM['roofs'].append([round(float(R_.centroid.x), 2), round(float(R_.centroid.y), 2), round(math.atan2(u[0], -u[1]), 4), round(float(np.hypot(*u)), 1), round(float(np.hypot(*v)), 1), 8 + base + 5, 't', 0])
    for i in range(6):
        if q.is_empty: break
        for r in polys(q):
            m, sub, x0, z0 = cellmask(r); m &= ~water[sub] & ((BID[sub] == nb) | (BID[sub] == 0)); own = m & (BID[sub] == nb); y_ = 8 + base + 5 + i
            z, x = np.nonzero(own); V[z + z0, x + x0, y_] = ID['ghost' if ok and i else 'roof_orange']
            z, x = np.nonzero(m & ~own); V[z + z0, x + x0, y_] = ID['ghost' if ok else 'roof_orange']      # past the wall the drawn roof is enough
        q = q.buffer(-1.9)
    return base
def roofbox(p):
    R_ = p.minimum_rotated_rectangle; e = np.array(R_.exterior.coords)[:4]; u = e[1] - e[0]; v = e[2] - e[1]; u, v = (u, v) if np.hypot(*u) >= np.hypot(*v) else (v, u); return R_, u, v
def gable(p, y, rise, col='roof_tin', kind='g'):
    """a pitched ('g') or vaulted ('v') roof: drawn as a model, its voxels only stop people and cars"""
    R_, u, v = roofbox(p); L, B_ = float(np.hypot(*u)), float(np.hypot(*v)); LM['roofs'].append([round(R_.centroid.x, 2), round(R_.centroid.y, 2), round(math.atan2(u[0], -u[1]), 4), round(L, 1), round(B_, 1), y, kind, round(rise, 2), col]); u, v = u / L, v / B_; c = np.array([R_.centroid.x, R_.centroid.y]); n = max(1, int(rise))
    for i in range(n):
        w_ = B_ * (1 - (i + .5) / rise) if kind == 'g' else B_ * math.sqrt(max(0, 1 - ((i + .5) / rise) ** 2)); q = Polygon([c + u * L / 2 + v * w_ / 2, c - u * L / 2 + v * w_ / 2, c - u * L / 2 - v * w_ / 2, c + u * L / 2 - v * w_ / 2]); m, sub, x0, z0 = cellmask(q); z, x = np.nonzero(m); V[z + z0, x + x0, y + i] = ID['ghost']
def model(k, x, z, y=None, a=0., s=1., gh=None):
    """a hand-made model placed by the page; gh = (radius, height) of its invisible stop"""
    y = 8 + int(round(g[int(z), int(x)])) if y is None else y; LM['models'].append([k, round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 4), s])
    if gh: m, sub, x0, z0 = cellmask(cyl(x, z, gh[0])); zz, xx = np.nonzero(m); t = V[zz + z0, xx + x0, y:y + gh[1]]; t[t == 0] = ID['ghost']; V[zz + z0, xx + x0, y:y + gh[1]] = t; NOTREE[sub] |= m
# ---- halls that can be entered: thin shell, floors, lift, doors on the long sides
exec(open('interiors.py').read())
def hall(b, floors, fh, wall, win, name, rooms, per=5., ww=3.6, typ=1, roof=None, bw_=None, furn=(), doors_every=26, wy=(.8, 3.2), base=None, plan=None):
    p = b['p']; h = floors * fh + 2; base = building(p, h, wall, win, base=base, roof=roof or b['roof'], per=per, ww=ww, fh=fh, wy=wy, bw_=bw_, bh=fh if bw_ else 0, skip=.8, typ=typ)
    m, sub, x0, z0 = cellmask(p); rim = m & ~nd.binary_erosion(m); inn = m & ~rim; zi, xi = np.nonzero(inn); y0 = 8 + base; X, Z = xi + x0, zi + z0
    for k in range(floors):
        V[Z, X, y0 + k * fh:y0 + (k + 1) * fh] = ID['indoor']; V[Z, X, y0 + (k + 1) * fh - 1] = np.where((X % 6 == 0) & (Z % 6 < 2), ID['ceil_light'], ID['wall_in'])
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
    if plan: dress(plan, name, p, y0, fh, floors, (o, u, v, float(L), float(Wd)), None if floors < 2 else (float((t - o) @ u), float((t - o) @ v)))
    for k in range(0 if plan else floors):
        for kind, s0, s1, st, off, da in furn:
            for a in np.arange(s0 * L, s1 * L, st):
                t = o + u * a + v * Wd * off
                if ex(*t) and V[int(t[1]), int(t[0]), y0 + k * fh] == ID['indoor']: LM['furn'].append((kind, y0 + k * fh, t[0], t[1], ang + da))
    # doors
    nd_ = 0
    for a, b_ in edges(p):
        d = b_ - a; l = np.hypot(*d)
        if l < 9: continue
        d /= l; n = np.array([d[1], -d[0]])
        for s in np.arange(min(l / 2, doors_every / 2), l - 3, doors_every):
            t = a + d * s; f = t + n * 2.4
            if not (2 < f[0] < W - 2 and 2 < f[1] < D - 2) or water[int(f[1]), int(f[0])] or abs(g[int(f[1]), int(f[0])] - base) > 1.1 or BID[int(f[1]), int(f[0])]: continue
            for q in np.arange(-1.3, 1.31, .3):
                for w_ in np.arange(-1.6, .9, .4):
                    x, z = int((t + d * q + n * w_)[0]), int((t + d * q + n * w_)[1])
                    if m[z - z0, x - x0]: V[z, x, y0:y0 + 3] = ID['indoor']
            LM['doors'].append((t[0] - n[0] * .3, t[1] - n[1] * .3, y0, math.atan2(n[1], n[0]), 0, 3.0)); nd_ += 1
    LM['halls'].append((name, float(c.x), float(c.y), y0, nd_)); say('hall', name, 'floors', floors, 'doors', nd_); return base, h
SEATS = (('seat', .2, .8, 5, .3, 0), ('seat', .2, .8, 5, .62, math.pi), ('plant', .08, .95, 17, .12, 0), ('bins', .15, .9, 40, .9, 0))
def tower(wall, win, roof='roof_gray', **k):
    def f(b):
        h = 3 * b['f'] + 5; q = dict(per=3.6, ww=2.6, wy=(.7, 2.5), bh=6, bw_='granite_dk', skip=2); q.update(k); return building(b['p'], h, wall, win, roof=roof, **q), h
    return f

WARE = (('crate', .1, .9, 9, .22, 0), ('box', .14, .9, 11, .78, 0), ('shelf', .2, .85, 13, .5, math.pi / 2)); SHOP = (('gondola', .12, .9, 7, .25, math.pi / 2), ('gondola', .12, .9, 7, .75, math.pi / 2), ('cashier', .3, .7, 20, .5, 0), ('plant', .1, .9, 21, .42, 0), ('coffee', .6, .85, 6, .58, 0)); ART = (('sculpt', .15, .85, 14, .5, 0), ('picture', .1, .9, 6, .06, 0), ('bench', .2, .8, 12, .36, 0))
def H_(floors, fh, wall, win, name, rooms, roofk=None, rise=.16, **k):
    def f(b):
        r = hall(b, floors, fh, wall, win, name, rooms, **k)
        if roofk and r[0] is not None: w_ = np.hypot(*roofbox(b['p'])[2]); gable(b['p'], 8 + r[0] + r[1] - 1, max(1.2, w_ * rise), k.get('roof') or 'roof_tin', roofk)
        return r
    return f
if ZID == 'z1':
    SPEC['高雄港旅運中心'] = H_(4, 6, 'steel_white', 'win_teal', '高雄港旅運中心', ['迎賓大廳', '通關大廳', '候船與展演', '辦公層'], roof='roof_metal', typ=2, per=5, ww=4.6, wy=(.4, 5.2), plan='port', furn=SEATS + (('counter', .3, .6, 4, .5, 0), ('gate', .65, .75, 3, .5, 0), ('screenL', .2, .8, 30, .5, 0)))
    SPEC['高雄展覽館'] = H_(1, 14, 'steel_white', 'win_teal', '高雄展覽館', ['展場'], roof='roof_white', typ=2, per=5, ww=4.6, wy=(.4, 9), plan='expo', furn=(('stand', .08, .92, 11, .2, 0), ('stand', .08, .92, 11, .4, 0), ('stand', .08, .92, 11, .6, 0), ('stand', .08, .92, 11, .8, 0), ('plant', .1, .9, 27, .5, 0)))
    SPEC['蓬萊旅運中心'] = H_(1, 7, 'steel_white', 'win_teal', '蓬萊國際旅運中心', ['旅客大廳'], per=6, ww=4.4, roof='roof_white', wy=(.8, 4.4), plan='port', furn=SEATS + (('counter', .3, .5, 4, .5, 0), ('gate', .55, .62, 3, .5, 0)))
    SPEC['棧貳庫'] = H_(2, 5, 'cream', 'win_dark', '棧貳庫 KW2', ['市集與餐飲', '展演空間'], 'g', roof='roof_tin', per=6, ww=3, plan='market', furn=SHOP)
    SPEC['棧叁庫'] = H_(1, 7, 'cream', 'win_dark', '棧叁庫 KW3', ['展演倉庫'], per=6, ww=3, roof='roof_gray', plan='gallery', furn=ART)
    for n_, t_ in (('棧伍庫 KW5', '棧伍庫 KW5'), ('棧陸庫 KW6', '棧陸庫 KW6'), ('棧柒庫 KW7', '棧柒庫 KW7'), ('棧拾庫 KW10', '棧拾庫 KW10')): SPEC[n_] = H_(1, 7, 'cream', 'win_dark', t_, ['碼頭倉庫'], 'g', roof='roof_tin', per=6, ww=2.6, plan='ware', furn=WARE)
    for n_ in ('大港倉4', '大港倉6', '大港倉7', '大港倉8', '大港倉9', '大港倉10'): SPEC[n_] = H_(1, 6, 'cream', 'win_dark', n_, ['市集'], 'g', rise=.12, roof='roof_white', per=5, ww=3, plan='market', furn=SHOP)
    for n_, pl_ in (('Live Warehouse', 'live'), ('Sunny Hills Lab', 'gallery'), ('誠品書局駁二店', 'book'), ('月光劇場', 'theatre'), ('in89駁二電影院', 'theatre')): SPEC[n_] = H_(1, 7, 'brick_red', 'win_dark', '駁二 ' + n_, ['展演倉庫'], 'g', roof='roof_tin', per=5, ww=2, wy=(1.6, 4), plan=pl_, furn=ART)
    SPEC['哈瑪星台灣鐵道館'] = H_(1, 7, 'brick_red', 'win_dark', '哈瑪星台灣鐵道館', ['鐵道模型展場'], 'g', roof='roof_tin', per=5, ww=2, wy=(1.6, 4), plan='rail', furn=(('lane', .1, .9, 5, .5, 0), ('lane', .1, .9, 5, .3, 0), ('bench', .2, .8, 9, .7, 0)))
    SPEC['旗津輪渡站'] = H_(2, 4, 'steel_white', 'win_teal', '旗津輪渡站', ['候船大廳', '二樓平台'], per=4, ww=3.4, roof='roof_white', plan='ferry', furn=(('gate', .4, .6, 3, .5, 0), ('seat', .1, .9, 5, .3, 0), ('vending', .2, .9, 15, .8, 0)))
    SPEC['澎湖輪旅客中心'] = H_(2, 5, 'steel_white', 'win_teal', '澎湖輪旅客中心', ['候船大廳', '辦公室'], per=5, ww=4, roof='roof_white', plan='port', furn=SEATS + (('counter', .3, .5, 4, .5, 0),))
    SPEC['高雄港港史館'] = H_(2, 5, 'tan', 'win_dark', '高雄港港史館', ['展示室', '收藏室'], per=3.2, ww=1.6, roof='roof_gray', wy=(1, 3.6), plan='gallery', furn=ART)
    SPEC['高雄流行音樂中心-礁群'] = lambda b: (building(b['p'], 8, 'white', 'win_teal', roof='roof_white', per=5, ww=4.4, fh=7, wy=(.4, 5.6), typ=2, parapet=0), 8)
    SPEC['旗後砲台'] = lambda b: (building(Polygon(b['p'].exterior, [b['p'].buffer(-5).exterior]) if b['p'].buffer(-5).geom_type == 'Polygon' else b['p'], 5, 'brick_red', 'win_dark', roof='brickpave', typ=0), 5)
    SPEC['打狗英國領事館官邸'] = lambda b: (building(b['p'], 9, 'brick_red', 'win_dark', roof='roof_red', per=3.2, ww=2.3, fh=4, wy=(.4, 3.2), bw_='granite', bh=1), 9)
    SPEC['高雄武德殿'] = lambda b: (temple(b['p'], b), 12)
    for n_ in ('光榮碼頭', '真愛碼頭'): SPEC[n_] = lambda b: (building(b['p'], 4, 'steel_white', 'win_teal', roof='roof_white', typ=2, per=3, ww=2.8, fh=4, wy=(.2, 3.4)), 4)
    for i in range(1, 7): SPEC[f'鯨魚0{i}館'] = lambda b: (building(b['p'], 6, 'wood', 'win_teal', roof='grass', typ=2, per=3, ww=2.6, fh=5, wy=(.2, 4), parapet=0), 6)
    for i in range(1, 6): SPEC[f'海豚0{i}館'] = lambda b: (building(b['p'], 6, 'white', 'win_teal', roof='roof_white', typ=2, per=3, ww=2.6, fh=5, wy=(.2, 4), parapet=0), 6)
    SPEC['駁二塔'] = lambda b: (building(b['p'], 23, 'steel_red', 'win_teal', roof='roof_gray', typ=2, per=3, ww=2.4, fh=4, wy=(.6, 3.4)), 23)
    for n_, w_ in (('國硯', 'stonebeige'), ('凱悅', 'cream'), ('漢來新世界中心', 'brick_pink'), ('海洋帝國', 'wall_tile'), ('台灣領航大樓', 'white'), ('台灣領袖企業大樓', 'white'), ('高雄福容大飯店', 'tan')): SPEC[n_] = tower(w_, 'win_blue' if w_ == 'white' else 'win_dark', per=4, ww=2.8)
    @spec('高雄流行音樂中心-高低塔')
    def _(b):
        base = building(b['p'], 15, 'steel_white', 'win_teal', roof='roof_white', typ=2, per=5, ww=4.6, fh=5, wy=(.3, 4.6), parapet=0)
        for x, z, r, h in ((2688, 972, 15, 78), (2668, 1007, 12, 46)):
            V[z - 20:z + 21, x - 20:x + 21, 22:] = 0; building(cyl(x, z, r, 6), h, 'steel_white', 'win_blue', roof='roof_white', typ=2, per=3.6, ww=3.3, fh=4, wy=(.3, 3.6), base=0)
        return base, 15
    @spec('高雄八五大樓')
    def _(b):
        p = b['p']; R_, u, v = roofbox(p); u, v = u / np.hypot(*u), v / np.hypot(*v); c = np.array([R_.centroid.x, R_.centroid.y]); base = building(p, 36, 'granite', 'win_teal', roof='roof_gray', per=4, ww=3, fh=4, wy=(.6, 3.2)); Q = lambda o, a, d: Polygon([o + u * a / 2 + v * d / 2, o - u * a / 2 + v * d / 2, o - u * a / 2 - v * d / 2, o + u * a / 2 - v * d / 2])
        for s_ in (-1, 1): building(Q(c + u * 33 * s_, 30, 38), 140, 'granite', 'win_teal', roof='roof_gray', per=3.6, ww=2.8, fh=4, wy=(.5, 3.1), base=base)
        ghostbox(c, u, 36, 36, 8 + base + 104, 198); model('sky85', c[0], c[1], 8 + base + 104, math.atan2(u[0], -u[1])); LM['points']['sky85'] = [float(c[0]), float(c[1]), 8 + base, math.atan2(u[0], -u[1])]; return base, 36
if ZID == 'z7':
    SPEC['打狗英國領事館官邸'] = lambda b: (building(b['p'], 9, 'brick_red', 'win_dark', roof='roof_red', per=3.2, ww=2.3, fh=4, wy=(.4, 3.2), bw_='granite', bh=1), 9)
    SPEC['逸仙館'] = H_(2, 7, 'brick_red', 'win_dark', '中山大學逸仙館', ['大廳', '觀眾席'], per=4, ww=2, roof='roof_red', plan='hall', furn=SEATS)
    SPEC['中山大學體育館'] = H_(1, 13, 'brick_red', 'win_dark', '中山大學體育館', ['球場'], per=4, ww=2, roof='roof_white', plan='court')
if ZID == 'z2':
    SPEC['夢時代購物中心'] = H_(9, 5, 'white', 'win_blue', '夢時代購物中心', ['水世界', '花卉區', '自然區', '宇宙區', '主題餐廳', '家居生活', '影城', '餐廳街', '時代會館'], per=6, ww=4.6, wy=(.8, 3.8), roof='roof_gray', plan='mall', furn=SHOP)
    SPEC['MLD 台鋁'] = H_(2, 6, 'wall_gray', 'win_dark', 'MLD 台鋁', ['書店與市集', '影城與宴會廳'], 'g', rise=.1, per=6, ww=4, roof='roof_tin', plan='mall', furn=SHOP)
    SPEC['好市多'] = H_(3, 5, 'wall_gray', 'win_dark', '好市多高雄店', ['賣場', '停車場'], per=8, ww=3, roof='asphalt', plan='costco', furn=SHOP)
    SPEC['旗津魚市場'] = H_(1, 7, 'steel_white', 'win_dark', '旗津魚市場', ['拍賣場'], 'g', roof='roof_blue', per=6, ww=4, plan='fish', furn=(('produce', .1, .9, 5, .3, 0), ('produce', .1, .9, 5, .7, 0)))
if ZID == 'z3':
    SPEC['前鎮漁市場'] = H_(2, 7, 'steel_white', 'win_teal', '前鎮魚市場', ['拍賣大廳', '辦公與參觀廊道'], per=6, ww=4.4, roof='roof_white', plan='fish', furn=(('produce', .05, .95, 5, .3, 0), ('produce', .05, .95, 5, .7, 0)))
    SPEC['前鎮觀光漁市'] = H_(1, 7, 'steel_white', 'win_dark', '前鎮觀光漁市', ['攤位'], 'g', roof='roof_blue', per=6, ww=4, plan='fish', furn=(('produce', .05, .95, 5, .5, 0),))
    SPEC['中洲輪渡站'] = H_(1, 5, 'steel_white', 'win_teal', '中洲輪渡站', ['候船室'], per=4, ww=3.2, roof='roof_white', plan='ferry', furn=(('seat', .1, .9, 4, .5, 0),))
if ZID == 'z4':
    SPEC['高雄港 VTC 塔台'] = lambda b: (model('vtc', b['p'].centroid.x, b['p'].centroid.y, 8, 0, 1.0, (6, 60)), None)[1] or (building(b['p'], 6, 'stonebeige', 'win_dark', roof='roof_gray', per=4, ww=2.4, base=0), 6)
    SPEC['船舶交通服務中心'] = lambda b: (building(b['p'], 12, 'stonebeige', 'win_dark', roof='roof_gray', per=4, ww=2.4, base=0), 12)
    SPEC['高字塔'] = lambda b: (building(cyl(b['p'].centroid.x, b['p'].centroid.y, 16, 28), 8, 'white', 'win_teal', roof='roof_white', per=4, ww=3.4, typ=2, base=0), model('gaozi', b['p'].centroid.x, b['p'].centroid.y, 16, 0, 1.0, (9, 26)), 8)[::2]
    SPEC['展示館'] = lambda b: (building(b['p'], 8, 'brick_red', 'win_dark', roof='roof_red', per=4, ww=2, parapet=0), 8)
    SPEC['高明貨櫃碼頭公司'] = lambda b: (building(b['p'], 21, 'white', 'win_blue', roof='roof_white', typ=2, per=4, ww=3.6, fh=4, wy=(.6, 3.4)), 21)
# ---- everything that is not a mapped building
def lamp(x, z, h=5):
    x, z = int(x), int(z)
    if not (4 < x < W - 4 and 4 < z < D - 4) or water[z, x] or road[z, x] or V[z, x, 8:].any() or deck[z, x] or BID[z, x]: return
    y = int(round(g[z, x])) + 8; V[z, x, y:y + h - 1] = ID['post']; V[z, x, y + h - 1] = ID['lamp']; LM['lamps'].append([x, y + h - 1, z])
def extra_structures():
    global S
    for r in inf:       # tanks as mapped, colours of their roofs from the photo
        if r['class'] not in ('storage_tank', 'gasometer') or r['g'].area < 6: continue
        t = r['g']; c = t.centroid; rr = math.sqrt(t.area / math.pi)
        if not (rr + 3 < c.x < W - rr - 3 and rr + 3 < c.y < D - rr - 3) or water[int(c.y), int(c.x)]: continue
        if r['class'] == 'gasometer': y = 8 + int(round(g[int(c.y), int(c.x)])); model('sphere', c.x, c.y, y, 0, round(rr, 2), (rr * .8, int(rr * 2.2))); continue
        q = P1[int(c.y), int(c.x)].astype(int); m, sub, *_r = cellmask(t); V[sub][m] = 0; EID[sub][m] = 0; building(cyl(c.x, c.y, rr, 28 if rr > 9 else 18), 17 if rr > 20 else 14 if rr > 10 else 10 if rr > 5 else 7, 'white', 'win_dark', roof='roof_blue' if q[2] > q[0] + 24 else 'roof_red' if q[0] > q[2] + 22 else 'steel_dark' if q.sum() < 210 else 'roof_white', typ=0, parapet=0)
    for x, z, rr in HB.TANKS: m, sub, *_r = cellmask(cyl(x, z, rr)); V[sub][m] = 0; EID[sub][m] = 0; building(cyl(x, z, rr, 40), 19, 'white', 'win_dark', roof='roof_white', typ=0, parapet=0)
    for x, z, rr, h_, c_ in HB.SILO: building(cyl(x, z, rr, 20), h_, 'steel_white' if c_ != 'concrete' else 'concrete', 'win_dark', roof=c_ if c_ != 'concrete' else 'roof_gray', typ=0, parapet=0, base=0)
    for x, z, L, B_, a in HB.SHEDS:
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); v = np.array([-u[1], u[0]]); c = np.array([x, z]); p = Polygon([c + u * L / 2 + v * B_ / 2, c - u * L / 2 + v * B_ / 2, c - u * L / 2 - v * B_ / 2, c + u * L / 2 - v * B_ / 2]); m, sub, *_r = cellmask(p)
        if (BID[sub][m] > 0).mean() < .25: V[sub][m] = 0; EID[sub][m] = 0; building(p, 14, 'steel_white', 'win_dark', roof='roof_white', typ=0, parapet=0, base=0); gable(p, 22, B_ * .1, 'roof_white')
    if ZID == 'z2':       # stacks of the gas-fired station; their height is an estimate
        for r in inf:
            if r['class'] == 'generator' and r['g'].area > 0: c = r['g'].minimum_rotated_rectangle.exterior.interpolate(.06, normalized=True); q = r['g'].centroid; x, z = q.x + (c.x - q.x) * .72, q.y + (c.y - q.y) * .72; m, sub, *_r = cellmask(cyl(x, z, 4)); EID[sub][m] = 0; building(cyl(x, z, 3.4, 16), 60, 'white', 'win_dark', roof='steel_dark', typ=0, parapet=0, base=0)
        model('rainbow', 165, 292, None, 0, 1.0); model('shell', 292, 441, None, .4, 1.0, (6, 7)); model('pearl', 418, 567, None, 0, 1.0, (4, 7)); model('wheel', 3669, 1107.5, 56, -.312, 1.0)
        z_ = 1640
        for i in range(7):
            z_ += 62; row = np.nonzero(~water[z_, :1600])[0]; x_ = int(row[row > 300][0]) + 70 if len(row[row > 300]) else 1290
            if not BID[z_, x_] and not road[z_, x_]: model('windmill', x_, z_, None, -1.4, 1.0, (1.6, 40))
    if ZID == 'z1':
        model('light', 262, 1248, None, 0, 1.0, (4, 12)); model('signal', 408, 1039, None, 0, 1.0, (3, 9)); model('light2', 640, 1240, 8, 0, 1.0, (3, 9)) if not water[1240, 640] else None
    for z_, k, x, z in (('z7', 'lgreen', 252, 1614), ('z7', 'lred', 194, 1972), ('z4', 'lgreen', 47, 853), ('z4', 'lred', 120, 1444), ('z6', 'lred', 113, 1317)):      # lights at the ends of the breakwaters: green to port, red to starboard when coming in, as on the photo
        if z_ == ZID: model(k, x, z, None, 0, 1.0, (2, 9))
    if ZID == 'z7': model('light', 1094, 2240, None, 0, 1.0, (4, 12)); model('signal', 1240, 2031, None, 0, 1.0, (3, 9))
    if ZID == 'z4': model('towerlt', 1905, 875, None, 0, 1.0)
    tunnels(); viaducts(); bridges(); quayside(); ZID in NOPLAT or platform(); ZID == 'z8' and navy(); lights()
def tunnels():
    """the cross-harbour tunnel: floor at the depth of s4, concrete box, water or ground above"""
    tb = tun; z, x = np.nonzero(tb); E_ = np.round(8 + g[z, x]).astype(int); V[z, x, :9] = 0; HG_ = E_ - 1; ce = np.where(over[z, x], 4, np.minimum(HG_ + 5, 7))
    for y in range(1, 8): k = (y >= ce) & (y < np.where(over[z, x], 5, 8)); V[z[k], x[k], y] = ID['concrete']
    k = over[z, x]; V[z[k], x[k], 5] = ID['water']; k = ~over[z, x]; V[z[k], x[k], 7] = np.where(hiroad[z[k], x[k]], ID['asphalt'], np.where(veg[z[k], x[k]], ID['grass'], ID['concrete']))
    rim = tb & nd.binary_dilation(water, structure=np.ones((3, 3))); z, x = np.nonzero(rim); V[z, x, 1:5] = ID['concrete']; V[z, x, 5] = ID['water']      # side walls under the harbour
    S[tun | cut] = ID['asphalt']; inn = nd.distance_transform_edt(tun); z, x = np.nonzero((inn > 3) & (inn < 4.2) & ((np.arange(W)[None] + np.arange(D)[:, None]) % 9 < 2)); yy = np.where(over[z, x], 4, np.minimum(np.round(8 + g[z, x]).astype(int) + 4, 7)); k = (V[z, x, yy] == ID['concrete']) & ~((yy == 7)); V[z[k], x[k], yy[k]] = ID['ceil_light']
    n0 = 0
    for zz, xx in zip(*np.nonzero(inn > 4.5)):
        if xx % 14 == 0 and zz % 14 == 0: LM['lamps'].append([int(xx), int(round(8 + g[zz, xx])) + 2, int(zz)]); n0 += 1
    say('tunnel cells', int(tb.sum()), 'lamps', n0)
if ZID == 'z8': exec(open('navy.py').read())
RIB = []
def viaducts():
    """elevated roads: smooth ribbons drawn by the page; the voxels under them are invisible stops"""
    lay = []
    for q in K['LAY']:
        x0, z0, h0, x1, z1, h1, w_ = q; l = math.hypot(x1 - x0, z1 - z0)
        if l < .05: continue
        if lay:
            p = lay[-1]; L = math.hypot(p[3] - p[0], p[4] - p[1])
            if abs(p[3] - x0) + abs(p[4] - z0) < .02 and p[6] == w_ and L + l < 12.5 and ((p[3] - p[0]) * (x1 - x0) + (p[4] - p[1]) * (z1 - z0)) / L / l > .99995 and abs((p[5] - p[2]) / L - (h1 - h0) / l) < .002: lay[-1] = (*p[:3], x1, z1, h1, w_); continue
        lay.append(q)
    top = np.nanmax(np.where(np.isnan(L3), -9, L3), 0); dk = deck; low = np.nanmin(np.where(np.isnan(L3), 1e3, L3), 0); z, x = np.nonzero(dk); yb = np.floor(8 + low[z, x] - 2).astype(int)
    for y in range(8, H): k = y >= yb; V[z[k], x[k], y] = 0
    k = nd.binary_dilation(dk, iterations=1); EID[k] = 0; NOTREE[nd.binary_dilation(dk, iterations=4)] = 1
    for i in range(3):
        z, x = np.nonzero((dk | emb & (L3[i] > 3.6)) & ~np.isnan(L3[i])); h = L3[i][z, x]; V[z, x, np.ceil(8 + h - 1e-3).astype(int) - 1] = ID['ghost']
    z, x = np.nonzero(tun & emb); h = np.round(np.maximum(low[z, x], 0)).astype(int)      # a ramp that starts on the lid of an underpass is built up on that lid
    for i in range(4): k = h > i; V[z[k], x[k], 8 + i] = ID['asphalt']
    def side(x, z, h):
        xi, zi = int(x), int(z)
        if not (0 <= xi < W and 0 <= zi < D): return 1
        q = L3[:, zi, xi]; return bool((np.abs(q[~np.isnan(q)] - h) < 1.6).any()) or abs(max(g[zi, xi], 0) - h) < 1.2
    acc = 0; pil = 0
    for x0, z0, h0, x1, z1, h1, w_ in lay:
        if max(h0, h1) < 2.9 or not (1 < x0 < W - 1 and 1 < z0 < D - 1 and 1 < x1 < W - 1 and 1 < z1 < D - 1): continue
        l = math.hypot(x1 - x0, z1 - z0); d = ((x1 - x0) / l, (z1 - z0) / l); n = (-d[1], d[0]); fl = 0
        for b_, s_ in ((1, 1), (2, -1)):
            hit = sum(side(x0 + (x1 - x0) * t + n[0] * s_ * (w_ / 2 + .9), z0 + (z1 - z0) * t + n[1] * s_ * (w_ / 2 + .9), h0 + (h1 - h0) * t) for t in (.1, .5, .9)); fl |= b_ if hit < 2 else 0
        RIB.append((x0, z0, h0, x1, z1, h1, w_, fl)); acc += l
        if acc > 27:
            acc = 0; x, z = int((x0 + x1) / 2), int((z0 + z1) / 2); hm = (h0 + h1) / 2; y0_ = 2 if water[z, x] else 8 + int(round(max(0, g[z, x]))); sub = np.s_[z - 1:z + 1, x - 1:x + 1]
            if hm > 4.5 and not road[z - 1:z + 2, x - 1:x + 2].any() and not tun[sub].any() and not cut[sub].any():
                q = L3[:, z, x]; q = q[~np.isnan(q)]; q = q[q < hm - 1.5]
                if not len(q): V[z - 1:z + 1, x - 1:x + 1, y0_:int(8 + hm) - 2] = ID['concrete']; pil += 1; model('cap', (x0 + x1) / 2, (z0 + z1) / 2, 8 + hm - 1.2, math.atan2(d[0], -d[1]), round(w_ * .8, 1))
    WB[emb] = 1; say('ribbon', len(RIB), 'piers', pil)
def bridges():
    dk = deck; cells = []
    for q, s in K['RB']:
        mm, sub, x0, z0 = cellmask(q); mm &= water[sub] & ~dk[sub]; z, x = np.nonzero(mm)
        if not len(z): continue
        if s['name'] == '大港橋': cells.append((z + z0, x + x0)); continue
        V[z + z0, x + x0, 7] = ID['deck_wood' if s['foot'] else 'asphalt']; V[z + z0, x + x0, 6] = np.where(V[z + z0, x + x0, 6] == 0, ID['concrete'], V[z + z0, x + x0, 6])
    al = np.zeros((D, W), bool)
    for q, s in K['RB']: mm, sub, *_r = cellmask(q); al[sub] |= mm & water[sub]
    al &= ~dk; near = nd.binary_dilation(water & ~al); gb = np.zeros((D, W), bool)
    if ZID == 'z1':       # the swing bridge is a model; its deck cells are taken away while it stands open
        A_, B_ = np.array([2222., 912.]), np.array([2174., 1022.]); u = (B_ - A_) / np.hypot(*(B_ - A_)); n = np.array([-u[1], u[0]]); L = float(np.hypot(*(B_ - A_))); p = Polygon([A_ - u * 2 + n * 3.4, B_ + u * 2 + n * 3.4, B_ + u * 2 - n * 3.4, A_ - u * 2 - n * 3.4]); m, sub, x0, z0 = cellmask(p); m &= water[sub]; z, x = np.nonzero(m); V[z + z0, x + x0, 7:12] = 0; V[z + z0, x + x0, 7] = ID['ghost']; gb[sub] |= m; LM['bridge'] = dict(x=round(float((A_ + B_)[0] / 2), 2), z=round(float((A_ + B_)[1] / 2), 2), a=round(math.atan2(u[0], -u[1]), 4), L=round(L, 1), c=np.c_[x + x0, z + z0].ravel().tolist())
    r_ = al & near & ~gb & ~nd.binary_dilation(gb, iterations=3); z, x = np.nonzero(r_); V[z, x, 8] = ID['rail']
RINGS = [LineString(r) for p in polys(sea) if p.area > 3000 for r in (p.exterior, *p.interiors)]; frame = box(2, 2, W - 2, D - 2); SHORE = [l for r in RINGS for l in lines(r.intersection(frame)) if l.length > 14]
from shapely.strtree import STRtree
SHT = STRtree(SHORE); SEAP = shapely.prepared.prep(sea)
def shore_at(x, z):
    r = SHORE[SHT.nearest(Point(x, z))]; s = r.project(Point(x, z)); q = r.interpolate(s); a, b = r.interpolate(max(0, s - 7)), r.interpolate(min(r.length, s + 7)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d) or 1; n = np.array([-d[1], d[0]])
    if not SEAP.contains(Point(q.x + n[0] * 4, q.y + n[1] * 4)): n = -n
    return np.array([q.x, q.y]), d, n                      # point on the quay edge, along, towards the water
def ghostbox(c, u, L, B_, y0, y1, v=None):
    v = np.array([-u[1], u[0]]) if v is None else v; q = Polygon([c + u * L / 2 + v * B_ / 2, c - u * L / 2 + v * B_ / 2, c - u * L / 2 - v * B_ / 2, c + u * L / 2 - v * B_ / 2]); m, sub, x0, z0 = cellmask(q); z, x = np.nonzero(m); a = V[z + z0, x + x0, y0:y1]; a[a == 0] = ID['ghost']; a[a == ID['water']] = ID['ghost']; V[z + z0, x + x0, y0:y1] = a; NOTREE[sub] |= m
def hull(L, B_): return np.array([(L * .5, 0), (L * .46, B_ * .2), (L * .38, B_ * .42), (L * .3, B_ * .5), (-L * .44, B_ * .5), (-L * .5, B_ * .4), (-L * .5, -B_ * .4), (-L * .44, -B_ * .5), (L * .3, -B_ * .5), (L * .38, -B_ * .42), (L * .46, -B_ * .2)])
CC = {'red': (150, 62, 52), 'brown': (120, 78, 62), 'orange': (205, 112, 60), 'white': (222, 224, 222), 'blue': (62, 92, 140), 'sky': (110, 160, 195), 'green': (70, 130, 105), 'pink': (205, 95, 125), 'yellow': (205, 165, 80), 'gray': (150, 155, 160)}; CN = list(CC)
from PIL import ImageFilter
def yard_angle(im, mask):
    """direction of the long side of the boxes: their long edges give most of the gradient"""
    l = nd.gaussian_filter(im.mean(-1), .7); gx, gz = nd.sobel(l, 1), nd.sobel(l, 0); m = np.hypot(gx, gz); k = mask & (m > np.percentile(m[mask], 60)); t = np.degrees(np.arctan2(gz[k], gx[k])) % 180; h = np.histogram(t, 180, (0, 180), weights=m[k])[0]; h = nd.gaussian_filter1d(h, 1.5, mode='wrap'); return (float(h.argmax()) + .5 + 90) % 180, float(h.max() / h.mean())
def quayside():
    V[water, 2:6] = np.where(V[water, 2:6] == 0, ID['water'], V[water, 2:6])
    for x, z, col, up in HB.CRANES:
        p, d, n = shore_at(x, z); q = p + d * ((np.array([x, z]) - p) @ d)
        if np.hypot(*(q - np.array([x, z]))) > 70: say('crane far from the quay', x, z); continue
        small_ = ZID == 'z1'; s = q - n * 4.5; r = q - n * (30.5 if not small_ else 20.5)
        for t in (-1, 1):
            for c in (s, r): ghostbox(c + d * t * 8.5, d, 2, 2, 8, 44 if not small_ else 28)
        LM['cranes'].append([round(float(s[0]), 2), round(float(s[1]), 2), round(math.atan2(n[0], -n[1]), 4), col, up, 1 if not small_ else .62])
    for x, z, a in HB.JIBS: model('jib', x, z, None, math.radians(a), 1.0, (3, 18))
    for name, kind, x, z, L, Bm, hd, fb, col, snap in HB.SHIPS:
        p, d, n = shore_at(x, z); hv = np.array(hd, float); hv /= np.hypot(*hv); s = np.array([x, z], float)
        if snap == 1 and np.hypot(*(p - s)) < Bm + 45 and abs(d @ hv) > .8: d = d if d @ hv > 0 else -d; s = p + d * ((s - p) @ d) + n * (Bm / 2 + 1.6)
        else: d = hv
        v = np.array([-d[1], d[0]]); dk = 6 + fb; poly = Polygon([s + d * a + v * b for a, b in hull(L, Bm)]); m, sub, x0, z0 = cellmask(poly); wet = (water[sub] & m).sum() / max(1, m.sum())
        if snap < 2:
            if wet < .8: say('ship aground', name, x, z, round(float(wet), 2))
            m &= water[sub]
        zz, xx = np.nonzero(m)
        if kind == 'dockf':
            for t in (-1, 1): ghostbox(s + v * t * (Bm / 2 - 2.5), d, L, 5, 3, 18)
            V[zz + z0, xx + x0, 3:7] = ID['ghost']; LM['ships'].append(dict(n=name, k=kind, x=round(float(s[0]), 2), z=round(float(s[1]), 2), a=round(math.atan2(d[0], -d[1]), 4), L=L, B=Bm, d=dk, c=col)); NOTREE[sub] |= m; continue
        t_ = V[zz + z0, xx + x0, 3:dk]; t_[(t_ == 0) | (t_ == ID['water'])] = ID['ghost']; V[zz + z0, xx + x0, 3:dk] = t_; NOTREE[sub] |= m
        if snap == 2: V[zz + z0, xx + x0, 8:dk] = ID['ghost']; EID[zz + z0, xx + x0] = 0
        bays = []
        if kind == 'cont':
            rows = int((Bm - 2) // 2.5); u = -L * .40; house = -L * .24
            while u < L * .36:
                if abs(u - house) > 13:
                    k = float(np.clip((L * .5 - abs(u)) / (L * .16), .35, 1)); rw = max(4, int(rows * min(1, k + .1))); t = int(rng.choice([1, 2, 3, 4, 5, 6] if L > 300 else [1, 2, 3, 3, 4, 5]))
                    if t: bays.append([round(u, 1), rw, t]); ghostbox(s + d * u, d, 12.2, rw * 2.5, dk, dk + int(round(t * 2.6)))
                u += 13.6
            ghostbox(s + d * house, d, 12, Bm - 2, dk, dk + 24)
        elif kind == 'tank': ghostbox(s - d * L * .40, d, 22, Bm - 4, dk, dk + 16)
        elif kind == 'bulk': ghostbox(s - d * L * .41, d, L * .1, Bm - 4, dk, dk + 15); ghostbox(s + d * L * .06, d, L * .7, Bm * .6, dk, dk + 2)
        elif kind == 'roro': ghostbox(s, d, L * .9, Bm - 1, dk, dk + 14)
        elif kind == 'cruise': ghostbox(s - d * L * .03, d, L * .78, Bm - 4, dk, dk + 26)
        elif kind == 'ferry': ghostbox(s - d * L * .02, d, L * .62, Bm - 3, dk, dk + 11)
        elif kind == 'cg': ghostbox(s - d * L * .02, d, L * .4, Bm - 3, dk, dk + 7)
        elif kind == 'work': ghostbox(s - d * L * .1, d, 18, 8, dk, dk + 7)
        elif kind == 'barge': pass
        elif kind in ('ss', 'ssb'): ghostbox(s + d * L * .12, d, L * .14, 3, dk, dk + 5)
        elif kind in ('ddg', 'ffg', 'ffl', 'cga', 'lpd', 'aoe', 'cor', 'mine', 'pgg'): f_, w_ = dict(ddg=(.44, .74), ffg=(.5, .72), ffl=(.46, .74), cga=(.42, .72), lpd=(.5, .8), aoe=(.2, .8), cor=(.4, .5), mine=(.4, .7), pgg=(.36, .6))[kind]; o_ = -.28 if kind == 'aoe' else .06 if kind == 'lpd' else .03; ghostbox(s + d * L * o_, d, L * f_, Bm * w_, dk, dk + (3 if kind == 'pgg' else 5 if kind in ('cor', 'mine') else 10))
        else: ghostbox(s + d * 2, d, 9, 6, dk, dk + 6)
        LM['ships'].append(dict(n=name, k=kind, x=round(float(s[0]), 2), z=round(float(s[1]), 2), a=round(math.atan2(d[0], -d[1]), 4), L=L, B=Bm, d=dk, c=col, bays=bays))
    for a, b, n_, hd, L in HB.FLEET:
        hv = np.array(hd, float); hv /= np.hypot(*hv) or 1
        for i in range(n_):
            c = np.array(a, float) + (np.array(b, float) - np.array(a, float)) * (i / max(1, n_ - 1)); Bm = max(3.2, L * .19); q = Polygon([c + hv * p_ + np.array([-hv[1], hv[0]]) * r_ for p_, r_ in hull(L, Bm)]); m, sub, x0, z0 = cellmask(q)
            if (water[sub] & m).sum() < .75 * m.sum(): continue
            m &= water[sub]; zz, xx = np.nonzero(m); V[zz + z0, xx + x0, 3:7 + (L > 30)] = ID['ghost']; LM['boats'].append([round(float(c[0]), 2), round(float(c[1]), 2), round(math.atan2(hv[0], -hv[1]) + float(rng.normal(0, .02)), 4), L])
    say('cranes', len(LM['cranes']), 'ships', len(LM['ships']), 'boats', len(LM['boats']))
    P3 = Image.open(f'{GEO}/P3.png').convert('RGB'); tot = 0; pal = np.array([CC[c] for c in CN], float); busy = nd.binary_dilation(road, iterations=1) | (BID > 0) | water | deck | tun | cut; quayz = dw < 40
    def emit(o, u, a, rec):
        nonlocal tot
        for r_ in rec: ghostbox(o + u * r_[0] + np.array([-u[1], u[0]]) * r_[1], u, 6.1 * r_[2], 2.44, 8, 8 + int(round(r_[3] * 2.6)))
        tot += sum(r_[3] for r_ in rec); q = collections.defaultdict(list)
        for r_ in rec: q[(int(r_[0] // 110), int(r_[1] // 110))].append(r_)
        for k_, l_ in q.items(): cu, cv = np.mean([r_[0] for r_ in l_]), np.mean([r_[1] for r_ in l_]); c = o + u * cu + np.array([-u[1], u[0]]) * cv; LM['yards'].append(dict(x=round(float(c[0]), 2), z=round(float(c[1]), 2), a=round(a, 4), s=[[round(float(r_[0] - cu), 1), round(float(r_[1] - cv), 1), r_[2], r_[3], r_[4]] for r_ in l_]))
    for pts, ang in HB.YARDS:
        P = Polygon(pts).buffer(0); x0, z0, x1, z1 = P.bounds; x0, z0 = max(0, int(x0) - 3), max(0, int(z0) - 3); im = np.asarray(P3.crop((x0 * 3, z0 * 3, min(W, int(x1 + 4)) * 3, min(D, int(z1 + 4)) * 3))).astype('f4'); msk = ras(P, w=im.shape[1] // 3, d=im.shape[0] // 3, x0=x0, z0=z0).repeat(3, 0).repeat(3, 1); im = im[:msk.shape[0], :msk.shape[1]]
        if ang is None: ang, qf = yard_angle(im, msk); say('yard', int(P.centroid.x), int(P.centroid.y), 'angle', round(ang, 1), 'contrast', round(qf, 1))
        a = math.radians(ang); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); q = np.array(P.exterior.coords, float); o = np.array([P.centroid.x, P.centroid.y]); U = (q - o) @ u; Vv = (q - o) @ v; md = np.stack([nd.uniform_filter(im[..., k], 5) for k in range(3)], -1); rec = []; Pp = shapely.prepared.prep(P)
        for vv in np.arange(Vv.min() + 1.4, Vv.max() - 1, 2.75):
            uu = U.min() + 3.1; prev = None
            while uu < U.max() - 2:
                c = o + u * uu + v * vv; xi, zi = int(c[0]), int(c[1])
                if not (3 < xi < W - 3 and 3 < zi < D - 3) or not Pp.contains(Point(c)) or busy[zi, xi] or quayz[zi, xi]: uu += 1.5; prev = None; continue
                k = np.median([md[min(md.shape[0] - 1, max(0, int((c[1] + u[1] * e - z0) * 3))), min(md.shape[1] - 1, max(0, int((c[0] + u[0] * e - x0) * 3)))] for e in (-2.1, -1, 0, 1, 2.1)], 0); l = k.mean(); good = l > 158 or k[0] - k[2] > 14 and l > 44 or k[2] - k[0] > 36 or k[1] - k[0] > 17 and k[1] > k[2] + 2
                if good:
                    ci = int(np.argmin(((pal - k * (1.12 if l < 150 else 1.2)) ** 2).sum(1))); h_ = int(rng.choice([2, 3, 3, 4, 4, 5])) if not (prev and rng.random() < .8) else prev[3]
                    if prev and prev[4] == ci and prev[2] == 1: prev[2] = 2; prev[0] = round(prev[0] + 3.05, 2); prev = [0, 0, 2, prev[3], ci]; uu += 6.1; continue
                    r_ = [round(uu, 2), round(vv, 2), 1, h_, ci]; rec.append(r_); prev = r_
                else: prev = None
                uu += 6.1
        emit(o, u, a, rec)
    if HB.NEWYARD:
        q = HB.NEWYARD; u, v = np.array(q['u']), np.array(q['v']); u /= np.hypot(*u); v = v - u * (v @ u); v /= np.hypot(*v)
        for i in range(q['n']):
            rec = []; o = np.array(q['o'], float) + u * q['step'] * (i % 7) + v * (120 + (i // 7) * 270)
            for r_ in range(q['rows']):
                e = -115.
                while e < 115:
                    c = o + v * e + u * (r_ * 2.75); xi, zi = int(c[0]), int(c[1])
                    if rng.random() < .8 and 3 < xi < W - 3 and 3 < zi < D - 3 and not busy[zi, xi] and not quayz[zi, xi] and V[zi, xi, 8] == 0: rec.append([round(e, 2), round(-r_ * 2.75, 2), 2, int(rng.choice([1, 2, 3, 4, 5])), int(rng.integers(0, 10))])
                    e += 12.6
            if rec:
                a = math.atan2(v[1], v[0]); vv = np.array([-v[1], v[0]]); sg = 1 if vv @ -u > 0 else -1; rec = [[r_[0], r_[1] * sg, *r_[2:]] for r_ in rec]; emit(o, v, a, rec)
    say('containers', tot, 'stacks', sum(len(y['s']) for y in LM['yards']), 'blocks', len(LM['yards']))
    ya = {}
    for lst, L, k_ in ((HB.RTG, 23.5, 't'), (HB.RMG, 31, 'm')):
        for x, z in lst:
            c = np.array([x, z], float); y = min(LM['yards'], key=lambda y: math.hypot(y['x'] - x, y['z'] - z)); a = y['a']; u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])
            for s in (-1, 1):
                for t in (-1, 1): ghostbox(c + v * s * L / 2 + u * t * 5.5, u, 1.2, 1.2, 8, 24)
            LM['rtg'].append([x, z, round(a, 4), L, k_])
    for q in K['BW']:       # concrete armour blocks on the outside of the breakwaters
        for p in polys(q):
            r = p.exterior
            if p.area < 1500: continue
            for s in np.arange(0, r.length, 24):
                c = r.interpolate(s); x, z = int(c.x), int(c.y)
                if 12 < x < W - 12 and 12 < z < D - 12 and water[z - 6:z + 7, x - 6:x + 7].mean() > .35 and not deck[z, x]: LM['pods'].append([round(c.x, 1), round(c.y, 1)])
def platform():
    # runway, taxiway, hangars, proving ground; all of it invented
    ox, oz = PX, PZ; S[20 + oz:48 + oz, 572 + ox:1294 + ox] = ID['runway']; S[33 + oz:35 + oz, 590 + ox:1276 + ox] = np.where((np.arange(590, 1276) // 12) % 2 == 0, ID['runway_w'], ID['runway'])[None]; S[56 + oz:64 + oz, 590 + ox:1290 + ox] = ID['asphalt']; WB[plat] = 1; NOTREE[plat] = 1
    for i, x in enumerate((1010, 1070, 1130)): hangar(x + ox, 100 + oz)
    building(box(960 + ox, 104 + oz, 972 + ox, 116 + oz), 26, 'white', 'win_teal', roof='roof_white', typ=2, per=3, ww=2.8, fh=4, wy=(.5, 3.6), base=0)
    for x in range(560 + ox, 1306 + ox):
        for z in (12 + oz, 149 + oz): V[z, x, 8] = ID['rail']
    if ZID == 'z8': V[149 + oz, 560 + ox:1306 + ox, 8] = 0        # the base lies right behind the platform
    for z in range(12 + oz, 150 + oz): V[z, 560 + ox, 8] = V[z, 1305 + ox, 8] = ID['rail']
def hangar(x, z):
    building(box(x, z, x + 44, z + 34), 13, 'hangar', 'win_dark', roof='roof_metal', typ=0, parapet=0, base=0); V[z + 1:z + 33, x + 1:x + 43, 8:19] = ID['indoor']; V[z:z + 1, x + 4:x + 40, 8:17] = ID['indoor']; S[z:z + 34, x:x + 44] = ID['floor_terrazzo']
    for a in range(x + 6, x + 40, 8): V[z + 8:z + 28:6, a, 18] = ID['ceil_light']
def lights():
    for s in K['S']:
        if s['foot'] or s['c'] not in ('primary', 'secondary', 'tertiary', 'trunk', 'residential') or any(s['lv']): continue
        g_ = s['g']; big = s['c'] != 'residential'; st = 50 if big else 110
        for t in np.arange(10, g_.length, st):
            a, b = g_.interpolate(t), g_.interpolate(t + 1); d = np.array([b.x - a.x, b.y - a.y])
            if np.hypot(*d) < .2: continue
            d /= np.hypot(*d)
            for o in (s['w'] / 2 + 1.2, s['w'] / 2 + 2.2):
                n0 = len(LM['lamps']); lamp(a.x - d[1] * o, a.y + d[0] * o, 6)
                if len(LM['lamps']) > n0: break
    for x in range(600, 1300, 60) if ZID not in NOPLAT else (): lamp(x + PX, 146 + PZ, 5)
    for r in SHORE:         # the quay itself, away from the crane rails
        for t in np.arange(20, r.length, 90):
            q = r.interpolate(t)
            if 5 < q.x < W - 5 and 5 < q.y < D - 5:
                p, d, n = shore_at(q.x, q.y); lamp(p[0] - n[0] * 5, p[1] - n[1] * 5, 5)
    say('lamps', len(LM['lamps']))
