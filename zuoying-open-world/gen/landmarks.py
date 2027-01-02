# executed inside vox.py: hand-made buildings and harbour structures
LM = {'halls': [], 'lifts': [], 'furn': [], 'doors': [], 'rooms': [], 'lamps': [], 'signs': [], 'cranes': [], 'ships': [], 'yards': [], 'rtg': [], 'points': {}}
exec(open('pond.py').read())
OURS = [Point(PL[k]).buffer(r) for k, r in (('dragonTower', 11), ('tigerTower', 11), ('spring', 8), ('autumn', 8), ('wuli', 11), ('statue', 15), ('pavN', 7), ('pavS', 7), ('gateN', 5), ('paifang', 6), ('wallM', 6), ('fountain', 6), ('cityGate', 7), ('eastGate', 7), ('dragonHead', 6), ('tigerHead', 6))] + [LineString(PL['dragon']).buffer(5)]      # the map has these as plain roofs; they are models of their own      # mapped roofs here are platform canopies, not houses
def cyl(x, z, r, n=20): return Polygon([(x + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n)) for i in range(n)])
def V_(x0, x1, z0, z1, y0, y1, n): V[z0:z1, x0:x1, y0:y1] = ID[n]
def fill(p, y0, y1, n, only=None):
    m, sub, x0, z0 = cellmask(p); z, x = np.nonzero(m if only is None else m & only[sub]); V[z + z0, x + x0, y0:y1] = ID[n] if isinstance(n, str) else n; return m, sub, x0, z0
LM['roofs'] = []; LM['mesh'] = []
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
            if not (2 < f[0] < W - 2 and 2 < f[1] < D - 2) or water[int(f[1]), int(f[0])] or abs(g[int(f[1]), int(f[0])] - base) > 1.1 or BID[int(f[1]), int(f[0])]: continue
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

# ---- mapped buildings that need more than the general rule
FL = {'左營軍區故事館': 1, '見城館': 2, '見城工作站': 1, '洲仔濕地生態解說中心': 1, '國軍南部地區人才招募中心': 3, '海光俱樂部餐廳': 3, '劉家酸菜白肉鍋創始店': 2, '高雄熊主題商店': 1, '薛家古厝': 1, '高雄市農會左營辦事處': 4, '左營南站郵局': 2, '左營區衛生所': 4, '中正堂電影院': 3,
      '152足體養生會館': 2, '軍事碉堡': 1, '舊碉堡': 1, '賞鳥房': 1, '艇庫碼頭公廁': 1, '小龜山公廁': 1, '四海一家住宿部': 4, '水蓮天': 15, '左營農會超市': 2, '全聯福利中心': 1, '信賓麵包蛋糕': 2, '七七宮廷料理': 2, '舊陶藝館': 1, '左營中華電信服務中心': 4}
for b in B:
    if b['n'] in FL: b['f'] = FL[b['n']]
for n_ in ('高雄左營孔子廟', '文昌祠', '五里亭', '鳳山縣舊城北門', '鳳山縣舊城東門--鳳儀門', '鳳山縣舊城南門-啟文門', '鳳山縣舊城西門--奠海門 遺址', '太普美術海', '戀戀愛情海'): SPEC[n_] = lambda b: None
SPEC['高雄靈糧堂'] = lambda b: (building(b['p'], 17, 'white', 'win_curtain', roof='roof_gray', per=4, ww=1.6, fh=5, wy=(1, 4)), 17)
SPEC['薛家古厝'] = lambda b: (building(b['p'], 5, 'brick_red', 'win_dark', roof='roof_red', per=4, ww=1.6, fh=4, wy=(1, 2.8), parapet=0), 5)
for n_, w_, v_, r_ in (('京城大道', 'stonebeige', 'win_blue', 'roof_gray'), ('長谷蓮青', 'cream', 'win_dark', 'roof_gray'), ('國泰YOO馥', 'white', 'win_blue', 'roof_gray'), ('皇苑雙星', 'tan', 'win_dark', 'roof_gray'), ('校園居易', 'wall_tile', 'win_dark', 'roof_gray'), ('京城玫瑰園', 'brick_pink', 'win_dark', 'roof_gray'), ('新光City', 'stonebeige', 'win_dark', 'roof_gray'), ('傲之邸', 'granite', 'win_blue', 'roof_gray')): SPEC[n_] = tower(w_, v_, r_)
exec(open('navybase.py').read()); exec(open('cityrooms.py').read())

# ---- everything that is not a mapped building
def lamp(x, z, h=5):
    x, z = int(x), int(z)
    if not (4 < x < W - 4 and 4 < z < D - 4) or water[z, x] or road[z, x] or V[z, x, 8:].any() or deck[z, x] or BID[z, x]: return
    y = int(round(g[z, x])) + 8; V[z, x, y:y + h - 1] = ID['post']; V[z, x, y + h - 1] = ID['lamp']; LM['lamps'].append([x, y + h - 1, z])
def ring_(c, r0, r1, y0, y1, n='ghost'):
    """cells between two radii"""
    x0, z0 = int(c[0] - r1 - 2), int(c[1] - r1 - 2); k = int(2 * r1 + 5); zz, xx = np.mgrid[z0:z0 + k, x0:x0 + k]; d = np.hypot(xx + .5 - c[0], zz + .5 - c[1]); z, x = np.nonzero((d >= r0) & (d < r1)); a = V[z + z0, x + x0, y0:y1]; a[a == 0] = ID[n]; V[z + z0, x + x0, y0:y1] = a; return z + z0, x + x0
def clear_(p, y0, y1):
    m, sub, x0, z0 = cellmask(p); z, x = np.nonzero(m); V[z + z0, x + x0, y0:y1] = 0
def solid_(p, y0, y1, n='ghost'):
    m, sub, x0, z0 = cellmask(p); z, x = np.nonzero(m); a = V[z + z0, x + x0, y0:y1]; a[(a == 0) | (a == ID['rail'])] = ID[n]; V[z + z0, x + x0, y0:y1] = a; NOTREE[sub] |= m; return m, sub
LAKE = unary_union([r['g'] for r in load('water') if r['name'] == '蓮池潭']) if MODE == 'L' else Polygon()
def pond_decks():
    """walkways over the lake: one layer of paving level with the bank, rails where water is beside them"""
    al = np.zeros((D, W), bool)
    PI_R = [r['g'].buffer(1.6, cap_style='flat') for r in inf if r['class'] == 'pier' and r['g'].area == 0 and LAKE.buffer(20).contains(r['g'])] + [box(4676, 984, 4690, 1000), box(4664, 990, 4690, 994)]
    for n, q in [*DECKS.items(), ('deck_wood', unary_union(PI_R).difference(unary_union(list(DECKS.values()))))]:
        for p in polys(q):
            m, sub, x0, z0 = cellmask(p); w_ = m & water[sub]; z, x = np.nonzero(w_); V[z + z0, x + x0, 7] = ID[n]; V[z + z0, x + x0, 6] = ID['concrete']; al[sub] |= w_; r_ = m & ~water[sub] & ~road[sub]; S[sub][r_] = ID[n]; NOTREE[sub] |= m; FINE.append((p, m, x0, z0)); EID[sub][m] = 0
    near = nd.binary_dilation(water & ~al, structure=np.ones((3, 3))); z, x = np.nonzero(al & near & ~ras(unary_union(PI_R).buffer(.6))); V[z, x, 8] = ID['ghost']; K['DK'] = al
    # the balustrade is a model that follows the true edge of the deck; the cells only stop people
    U = unary_union(list(DECKS.values())).buffer(.06).buffer(-.06); RL = []; gap_ = [Point(p).buffer(3.4) for p in (PL['zig'][0], PL['zigN'][0], PL['zigN'][-1])] + [q.buffer(.7) for q in PI_R]
    for p in polys(U):
        for ring in (p.exterior, *p.interiors):
            C = np.array(ring.simplify(.12).coords); run = []
            for a, b in zip(C[:-1], C[1:]):
                L_ = float(np.hypot(*(b - a))); d_ = (b - a) / max(L_, 1e-6); n_ = np.array([d_[1], -d_[0]])
                if p.contains(Point(*((a + b) / 2 + n_ * .2))): n_ = -n_
                k = max(1, int(round(L_ / 1.8)))
                for i in range(k):
                    q0, q1 = a + (b - a) * i / k - n_ * .22, a + (b - a) * (i + 1) / k - n_ * .22; m_ = (q0 + q1) / 2 + n_ * 1.3; X, Z_ = int(m_[0]), int(m_[1]); ok = 0 < X < W and 0 < Z_ < D and water[Z_, X] and not al[Z_, X] and not any(u.contains(Point(*m_)) or u.contains(Point(*q0)) for u in gap_)
                    if ok: run = run or [q0]; run.append(q1)
                    elif run: RL.append(run); run = []
            if run: RL.append(run)
    LM['rails'] = [[[round(float(v), 2) for v in q] for q in r] for r in RL if len(r) > 1]; say('balustrades', len(LM['rails']), 'posts', sum(len(r) for r in LM['rails']))
    for z, x in ((int(p[1]), int(p[0])) for p in (PL['zig'][0], PL['zigN'][0], PL['zigN'][-1])): V[z - 3:z + 4, x - 3:x + 4, 8] = np.where(V[z - 3:z + 4, x - 3:x + 4, 8] == ID['ghost'], 0, V[z - 3:z + 4, x - 3:x + 4, 8])
def pagoda(c, H_, r0, r1, door, top):
    """invisible shell of a tiled tower: walls, balconies with rails, a ladder from the door to the balcony of floor `top`; the visible tower is a model"""
    y = 8.; d_ = np.array([math.sin(door), math.cos(door)])
    for i, h in enumerate(H_):
        r = r0 + (r1 - r0) * i / (len(H_) - 1); yi = int(round(y)); ring_(c, 0, r, yi, int(round(y + h)))
        if i: ring_(c, r, r + 1.7, yi - 1, yi); ring_(c, r + 1.1, r + 1.9, yi, yi + 1)
        if i == top: yt = yi
        y += h
    ring_(c, 0, r1 + .5, int(round(y)), int(round(y)) + 3); q = np.array(c) + d_ * (r0 - .9)
    for s in np.arange(-1.2, 2.2, .4):      # the doorway
        for o in (-.8, 0, .8): t = q + d_ * s + np.array([d_[1], -d_[0]]) * o; V[int(t[1]), int(t[0]), 8:11] = np.where(V[int(t[1]), int(t[0]), 8:11] == ID['ghost'], 0, V[int(t[1]), int(t[0]), 8:11])
    return q, yt
def pond_landmarks():
    for k, hd, n in (('dragonTower', 'dragonHead', '龍塔'), ('tigerTower', 'tigerHead', '虎塔')):
        c = PL[k]; face = _a(c, PL[hd]); q, yt = pagoda(c, TOWH, 5.3, 3.5, face, 5); d_ = np.array([math.sin(face), math.cos(face)]); LM['lifts'].append([n, round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(d_[1], d_[0]), 3), 8, yt - 8, -2]); LM['points'][k] = [round(c[0], 1), round(c[1], 1), 8]
        V[int(q[1]) - 1:int(q[1]) + 2, int(q[0]) - 1:int(q[0]) + 2, yt:yt + 3] = 0
        h_ = PL[hd]; e_ = np.array([math.cos(face), -math.sin(face)])
        for s in (-1, 1): ring_(np.array(h_) + e_ * 2.1 * s, 0, .9, 8, 12)      # the jaws: walk through between them
        for s in (-1.6, 0, 1.6): ring_(np.array(h_) + e_ * s, 0, 1.2, 12, 15)
    for k, n in (('spring', '春閣'), ('autumn', '秋閣')):
        c = PL[k]; f = math.pi * .25; q, yt = pagoda(c, [4., 3.6, 3.4, 3.2], 3.7, 2.7, f, 2); d_ = np.array([math.sin(f), math.cos(f)]); LM['lifts'].append([n, round(float(q[0]), 2), round(float(q[1]), 2), round(math.atan2(d_[1], d_[0]), 3), 8, yt - 8, -2]); V[int(q[1]) - 1:int(q[1]) + 2, int(q[0]) - 1:int(q[0]) + 2, yt:yt + 3] = 0; LM['points'][k] = [round(c[0], 1), round(c[1], 1), 8]
    for a, b in zip(PL['dragon'][:4], PL['dragon'][1:5]):      # the dragon under Guanyin
        for t in np.linspace(0, 1, 8): ring_((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), 0, 1.1, 8, 11)
    ring_(PL['dragon'][1], 0, 1.3, 11, 16); ring_(PL['fountain'], 0, 5, 3, 7)
    c = PL['wuli']; ring_(c, 0, 4.4, 8, 12); ring_(c, 0, 5.9, 12, 13); ring_(c, 0, 3.4, 13, 17); ring_(c, 0, 4.4, 17, 19)
    c = PL['statue']; [ring_(c, 0, 8.2 - i * .9, 8, 9 + i) for i in range(3)]; ring_(c, 0, 4.2, 8, 30); LM['points']['statue'] = [round(c[0], 1), round(c[1], 1), 8]
    ry = _a(PL['bridgeN'][1], PL['bridgeN'][0])
    for p in (PL['pavN'], PL['pavS']):
        for a in range(4): t = ry + math.pi / 4 + a * math.pi / 2 + math.pi / 4; ring_((p[0] + math.sin(t) * 4.4, p[1] + math.cos(t) * 4.4), 0, .6, 8, 12)
        ring_(p, 0, 5.4, 12, 14)
    gate_posts((PL['bridgeN'][0][0] + math.sin(ry) * 3, PL['bridgeN'][0][1] + math.cos(ry) * 3), ry, 9, 7)
    gate_posts(PL['paifang'], _a(PL['paifang'], (PL['hall'][0], PL['hall'][1] + 40)) + math.pi, 13, 9)
def gate_posts(c, ry, w, h):
    for e in (-1.45, -.52, .52, 1.45): ring_((c[0] + math.cos(ry) * e * w / 2.9, c[1] - math.sin(ry) * e * w / 2.9), 0, .7, 8 + int(round(g[int(c[1]), int(c[0])])), 8 + int(h * .7))
    solid_(rect(c, ry, w, 1.4), 8 + int(h * .7), 8 + h)
def confucius():
    """the temple court: terrace, halls, galleries and the red wall; the main hall can be entered"""
    P = rect(CC_, CRY, CW + 2, CD + 2); m, sub, x0, z0 = cellmask(P); m &= ~road[sub] & ~water[sub]; g[sub][m] = 0; V[sub][m] = 0; EID[sub][m] = 0; BID[sub][m] = 0; S[sub][m] = ID['tilepave']; NOTREE[sub] |= m; WB[sub] |= m
    hv = -CD * .2; c = court(0, hv)
    for i in range(2): solid_(rect(c, CRY, 35 - i * 1.8, 24 - i * 1.8), 8 + i, 9 + i, 'concrete'); FINE.append((rect(c, CRY, 35 - i * 1.8, 24 - i * 1.8), cellmask(rect(c, CRY, 35 - i * 1.8, 24 - i * 1.8))[0], *cellmask(rect(c, CRY, 35 - i * 1.8, 24 - i * 1.8))[2:]))
    s_ = court(0, hv + 13.2); solid_(rect(s_, CRY, 7, 2.2), 8, 9, 'stair')
    solid_(rect(c, CRY, 26, 15), 10, 17)
    for i in range(6): solid_(rect(c, CRY, 33 - i * 5, 22 - i * 3.6), 17 + i, 18 + i)
    for v in (CD / 2 - 5, -CD / 2 + 5):
        c = court(0, v); solid_(rect(c, CRY, 24, 9), 8, 9, 'concrete')
        for s in (-1, 1): solid_(rect(court(s * 7.6, v), CRY, 8.6, 4.4), 9, 14)
        clear_(rect(c, CRY, 5, 14), 8, 13); solid_(rect(c, CRY, 26, 9.6), 14, 16)
    for s in (-1, 1):
        solid_(rect(court(s * (CW / 2 - 4), 0), CRY, 8, CD - 8), 8, 9, 'concrete'); solid_(rect(court(s * (CW / 2 - 2.6), 0), CRY, 4, CD - 8), 9, 13); solid_(rect(court(s * (CW / 2 - 4), 0), CRY, 8, CD - 8), 13, 15)
    for u0, v0, u1, v1 in ((-CW / 2, -CD / 2, -12, -CD / 2), (12, -CD / 2, CW / 2, -CD / 2), (-CW / 2, -CD / 2, -CW / 2, CD / 2), (CW / 2, -CD / 2, CW / 2, CD / 2), (-CW / 2, CD / 2, -13, CD / 2), (13, CD / 2, CW / 2, CD / 2)):
        a, b_ = court(u0, v0), court(u1, v1); solid_(_ln([a, b_], .6), 8, 12)
    c = PL['wallM']; solid_(rect(c, CRY, 16, 1.6), 8, 13)
    p = rect((4769, 502), CRY, 26, 16); base = temple(p, dict(n='文昌祠')); named['文昌祠'] = [(4769, 502, 8, 7, p)]
    c = court(0, hv); LM['points']['confucius'] = [round(c[0], 1), round(c[1], 1), 8]
def old_city():
    """coral-stone walls of the old Fengshan county town, two gates, the shelter over the west gate remains"""
    W_ = [*NWALL]; GW_ = dict(cityGate=10., eastGate=14., southGate=12.)
    for r in inf:
        if r['class'] == 'city_wall':
            for p in (polys(r['g']) if r['g'].area else [r['g'].buffer(2.3, cap_style='flat')]):
                if p.centroid.y > 1400: W_.append(p)
    W_ = polys(unary_union(W_).buffer(.01))
    gt = [rect(PL[k], ry, GW_[k] - 1, 12) for k, _, ry, _h in GATES]
    for p in W_:
        for q in polys(p.difference(unary_union(gt)).difference(roadU_).simplify(.3)):
            if q.area > 14: building(q, 6, 'rock', 'win_dark', roof='stone_floor' if 'stone_floor' in ID else 'slab' if 'slab' in ID else 'concrete', typ=0)
    for (k, n, ry, _h), q in zip(GATES, gt):
        c = PL[k]; m, sub, x0, z0 = cellmask(q); V[sub][m] = 0; EID[sub][m] = 0; b = max(0, int(round(np.median(g[sub][m])))); g[sub][m] = b; S[sub][m] = ID['paver']; NOTREE[sub] |= m; y = 8 + b
        w_ = GW_[k] / 2 - 1.8; o_ = 1.8 + w_ / 2
        for s in (-1, 1): solid_(rect((c[0] + math.cos(ry) * s * o_, c[1] - math.sin(ry) * s * o_), ry, w_, 9), y, y + 5)
        solid_(rect(c, ry, GW_[k], 9), y + 4, y + 5); LM['points'][k] = [c[0], c[1], y, ry]
        for s in (-1, 1): solid_(rect((c[0] + math.sin(ry) * s * 4.2, c[1] + math.cos(ry) * s * 4.2), ry, GW_[k], .8), y + 5, y + 6)
    p = Polygon([(3239, 1812.6), (3252.6, 1814), (3250.4, 1838), (3236.4, 1836)]); m, sub, x0, z0 = cellmask(p); b = int(round(np.median(g[sub][m]))); z, x = np.nonzero(m); S[z + z0, x + x0] = ID['dirt']; V[z + z0, x + x0, 13 + b] = ID['roof_gray']; FINE.append((p, m, x0, z0)); NOTREE[sub] |= m; g[sub][m] = b
    for a, c in ((3240, 1814), (3250, 1815), (3238, 1825), (3250, 1826), (3237, 1834), (3249, 1836)): V[c, a, 8 + b:13 + b] = ID['steel_white']
    for a, c, d, e in ((3241, 1817, 3248, 1820), (3240, 1822, 3243, 1832), (3246, 1823, 3249, 1833)): V[c:e, a:d, 8 + b:9 + b] = ID['rock']
def parks():
    """play things, pavilions and reeds on mapped parks; positions inside each park are chosen by the program"""
    for x, z in ((5086, 470), (5020, 440), (4930, 1210), (4640, 360), (3470, 1740), (4170, 1390), (4990, 1150)):      # small garden pavilions
        if water[z - 4:z + 5, x - 4:x + 5].any() or road[z - 4:z + 5, x - 4:x + 5].any() or BID[z - 4:z + 5, x - 4:x + 5].any(): continue
        y = 8 + int(round(g[z, x])); g[z - 4:z + 5, x - 4:x + 5] = y - 8; S[z - 4:z + 5, x - 4:x + 5] = ID['tilepave']; NOTREE[z - 5:z + 6, x - 5:x + 6] = 1
        for a in (-3, 3):
            for c in (-3, 3): V[z + c, x + a, y:y + 4] = ID['steel_red']
        for i in range(4): V[z - 4 + i:z + 5 - i, x - 4 + i:x + 5 - i, y + 4 + i] = ID['roof_orange']

# ---- the invented base is drawn in its own frame, then laid down on the platform at sea
def shifted(fn, off, x0, x1, z0, z1):
    global V, S, g, EID, BID, WB, NOTREE, water, road, deck, plat, troof, hill, W, D, FINE
    dx, dz = off; names = ('V', 'S', 'g', 'EID', 'BID', 'WB', 'NOTREE', 'water', 'road', 'deck', 'plat', 'troof', 'hill'); G_ = globals(); big = {k: G_[k] for k in names}; W0_, D0_ = W, D; wsub = np.s_[z0 + dz:z1 + dz, x0 + dx:x1 + dx]; lsub = np.s_[z0:z1, x0:x1]
    for k, a in big.items(): t = np.zeros((z1 + 8, x1 + 8, *a.shape[2:]), a.dtype); t[lsub] = a[wsub]; G_[k] = t
    W, D = x1 + 8, z1 + 8; n = {k: len(LM[k]) for k in ('lifts', 'furn', 'doors', 'rooms', 'lamps', 'halls', 'signs')}; nf, nF, no = len(FAC), len(FINE), len(out); nk = set(named); pk = set(LM['points']); nN = {k: len(NB[k]) for k in NB}
    fn()
    for k, a in big.items(): a[wsub] = G_[k][lsub]; G_[k] = a
    W, D = W0_, D0_; mv = lambda p: aff.translate(p, dx, dz)
    for f in FAC[nf:]: f[0] += dx; f[1] += dz; f[2] += dx; f[3] += dz
    FINE[nF:] = [(mv(p), m, a + dx, b + dz) for p, m, a, b in FINE[nF:]]; out[no:] = [(mv(p), i) for p, i in out[no:]]
    for k in set(named) - nk: named[k] = [(x + dx, z + dz, y, h, mv(p)) for x, z, y, h, p in named[k]]
    for k in set(LM['points']) - pk: q = LM['points'][k]; q[0] += dx; q[1] += dz
    def sh(L, a, ix, iz):
        for i in range(a, len(L)): q = list(L[i]); q[ix] += dx; q[iz] += dz; L[i] = type(L[i])(q)
    sh(LM['lifts'], n['lifts'], 1, 2); sh(LM['furn'], n['furn'], 2, 3); sh(LM['doors'], n['doors'], 0, 1); sh(LM['rooms'], n['rooms'], 3, 4); sh(LM['lamps'], n['lamps'], 0, 2); sh(LM['halls'], n['halls'], 1, 2)
    for k, ix, iz in (('spots', 1, 3), ('racks', 2, 4), ('silos', 0, 2), ('pads', 0, 2), ('props', 1, 3)): sh(NB[k], nN.get(k, 0), ix, iz)
