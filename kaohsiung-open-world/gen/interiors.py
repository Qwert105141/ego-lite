# executed inside landmarks.py: plans for the floors of the big public halls. Store names are invented.
PI2 = math.pi / 2
# store kind: (room label, names, wall, floor, [(piece, where, spacing)], till)   where: b back wall, s side walls, m free standing rows, f in the shop window
ST = {
 'cloth': ('服飾店', ('浪花服飾', '靛藍工房', '潮間帶', '北堤選物'), 'wall_in', 'floor_wood', (('wardrobe', 'b', 2.1), ('clrack', 's', 2.2), ('clrack', 'm', 3.2), ('mannq', 'f', 2.2), ('mirror', 's', 6)), 'cashier'),
 'shoes': ('鞋店', ('碼頭鞋舖', '踏浪鞋行'), 'wall_sand', 'floor_carpet', (('shoes', 'b', 1.6), ('shoes', 's', 1.8), ('bench', 'm', 3.4), ('mannq', 'f', 3)), 'cashier'),
 'jewel': ('珠寶鐘錶', ('燈塔珠寶', '潮汐鐘錶'), 'wall_blue', 'floor_carpet', (('dispj', 's', 2.6), ('dispj', 'm', 3.4), ('pictureL', 'b', 3), ('safe', 'b', 6), ('dispj', 'f', 4)), 'counter'),
 'perf': ('美妝香氛', ('鹽花香氛', '海霧美妝'), 'wall_pink', 'marble', (('perfume', 'm', 3.4), ('perfume', 's', 2.8), ('mirror', 'b', 2), ('poster', 'b', 3)), 'cashier'),
 'elec': ('數位家電', ('光點數位', '港都電器'), 'wall_gray', 'floor_terrazzo', (('tvwallL', 'b', 3.2), ('etable', 'm', 3.4), ('fridge', 's', 1.4), ('washer', 's', 1.3), ('tv', 'f', 3)), 'cashier'),
 'toy': ('玩具模型', ('小船長玩具', '齒輪模型'), 'wall_sand', 'floor_wood', (('toysh', 'b', 2.7), ('toysh', 's', 2.8), ('claw', 'f', 1.6), ('gondola', 'm', 3.4)), 'cashier'),
 'book': ('書店', ('北岸書坊', '慢船書店'), 'wall_in', 'floor_wood', (('bookwall', 'b', 2.2), ('bookwall', 's', 2.4), ('shelf', 'm', 3), ('table', 'f', 3), ('stool', 'm', 6)), 'cashier'),
 'sport': ('運動用品', ('破浪運動', '長堤單車'), 'wall_blue', 'floor_gym', (('shoes', 'b', 1.8), ('clrack', 's', 2.4), ('spinbike', 'f', 1.8), ('weights', 'm', 3.4), ('treadmill', 'm', 4.6)), 'cashier'),
 'home': ('家具家飾', ('拾貝家居', '木麻黃傢俱'), 'wall_sand', 'floor_wood', (('sofaset', 'm', 5.4), ('dbed', 'b', 3), ('wardrobe', 's', 2.4), ('flamp', 'f', 2.4), ('rug', 'm', 7)), 'cashier'),
 'mart': ('超市', ('港角超市',), 'wall_in', 'floor_terrazzo', (('fridgew', 'b', 3.7), ('gondola', 'm', 3), ('produce', 'f', 2.6), ('drinks', 's', 1.6)), 'cashier'),
 'plant': ('花藝園藝', ('風箏花店', '綠堤園藝'), 'wall_mint', 'tilepave', (('plant', 's', 1.1), ('plantS', 'b', 1.0), ('bigpot', 'm', 4.2), ('produce', 'f', 2.6), ('shelf', 'b', 4)), 'cashier'),
 'cafe': ('咖啡甜點', ('錨點咖啡', '落日甜點'), 'wall_sand', 'floor_wood', (('counterS', 'b', 5), ('coffee', 'm', 2.8), ('cakes', 's', 3.4), ('poster', 's', 3), ('plant', 'f', 4)), None),
 'rest': ('餐廳', ('漁港食堂', '燈籠魚居酒屋', '船塢牛排', '南風火鍋', '麵匠小館'), 'wall_pink', 'floor_wood', (('kitchen', 'b', 2.2), ('table', 'm', 2.9), ('sofa', 's', 2.4), ('neon', 'b', 4), ('plant', 'f', 4)), 'counterS'),
 'arc': ('電玩間', ('銅板電玩',), 'wall_blue', 'floor_carpet', (('arcade', 'b', 1.2), ('arcade', 's', 1.2), ('claw', 'm', 2.6), ('pooltbl', 'm', 6), ('claw', 'f', 1.4)), 'cashier'),
 'cine': ('影廳', ('一號廳', '二號廳', '三號廳', '五號廳', '六號廳', '七號廳'), 'wall_blue', 'floor_carpet', (), None),
 'gym': ('健身房', ('鐵錨健身',), 'wall_gray', 'floor_gym', (('treadmill', 'b', 1.5), ('gymrk', 'm', 4), ('weights', 's', 2.4), ('spinbike', 'f', 1.6), ('mirror', 's', 2)), 'reception'),
 'sal': ('美髮沙龍', ('波紋髮廊',), 'wall_mint', 'marble', (('salon', 's', 2), ('salon', 'b', 2), ('sofa', 'f', 3), ('sink', 'm', 5)), 'cashier'),
 'bank': ('銀行櫃台', ('港都信用銀行',), 'wall_in', 'marble', (('counter', 'b', 2.2), ('atm', 's', 1.6), ('bigseat', 'm', 4.4), ('plant', 'f', 3)), None),
 'duty': ('免稅店', ('港門免稅店',), 'wall_in', 'marble', (('perfume', 'm', 3.4), ('dispj', 's', 2.6), ('shelf', 'b', 1.8), ('mannq', 'f', 3)), 'cashier'),
 'kids': ('兒童遊戲區', ('小水手樂園',), 'wall_sand', 'floor_gym', (('kidpl', 'm', 6.5), ('toysh', 'b', 2.8), ('bench', 'f', 3), ('claw', 's', 1.6)), 'cashier'),
 'expo': ('特展室', ('港邊特展室',), 'white', 'floor_wood', (('panelw', 'm', 4.6), ('picture', 's', 2.2), ('sculpt', 'f', 3), ('pictureL', 'b', 3.4)), None),
 'off': ('辦公室', ('行政辦公室', '業務辦公室', '資訊室', '值班室'), 'wall_in', 'floor_carpet', (('pcdesk', 'm', 2.8), ('cabinet', 'b', 1.3), ('shelf', 's', 2), ('copier', 's', 7), ('plant', 'f', 4)), None),
 'meet': ('會議室', ('第一會議室', '第二會議室', '簡報室'), 'wall_sand', 'floor_carpet', (('bigscreen', 'b', 9), ('meet', 'm', 5), ('plant', 'f', 3), ('water', 's', 8), ('picture', 's', 3)), None),
 'ware': ('倉儲間', ('倉儲間',), 'wall_gray', 'concrete', (('palrack', 'b', 3.3), ('palrack', 'm', 4.4), ('pallet', 's', 1.8)), None),
}
WALLR = {}      # partition walls, pulled straight on export
SGNC = [('#ffffff', '#b8322a'), ('#ffffff', '#24507c'), ('#fff2c0', '#2f6b45'), ('#2b2622', '#f2d27a'), ('#ffffff', '#5a3a7c'), ('#ffffff', '#2b2f33'), ('#ffffff', '#c26a24')]
class Floor:
    """one storey of a hall in its own axes: s along, t across"""
    def __init__(f, name, p, y, fh, k, axes, lift):
        f.name, f.p, f.y, f.fh, f.k, f.lift = name, p, y, fh, k, lift; f.o, f.u, f.v, f.L, f.W = axes; f.ang = math.atan2(f.u[1], f.u[0]); f.deep = p.buffer(-1.3); f.in_ = p.buffer(-4.2); f.n = 0; f.used = []; f.ns = {}
        m, sub, x0, z0 = cellmask(p); q = m & nd.binary_erosion(m); zi, xi = np.nonzero(q); f.X, f.Z = xi + x0, zi + z0; f.S = (f.X + .5 - f.o[0]) * f.u[0] + (f.Z + .5 - f.o[1]) * f.u[1]; f.T = (f.X + .5 - f.o[0]) * f.v[0] + (f.Z + .5 - f.o[1]) * f.v[1]
    def at(f, s, t): return f.o + f.u * s + f.v * t
    def put(f, kind, s, t, da=0.):
        """da: 0 faces +s, pi/2 faces +t"""
        q = f.at(s, t); x, z = int(q[0]), int(q[1])
        if not f.deep.contains(Point(q)) or V[z, x, f.y] != ID['indoor'] or f.lift is not None and abs(s - f.lift[0]) < 3.4 and abs(t - f.lift[1]) < 3.2: return False
        LM['furn'].append((kind, f.y, float(q[0]), float(q[1]), f.ang + da)); f.n += 1; return True
    def free(f, s0, s1, t0, t1, lift=1):
        if lift and f.lift is not None and s0 - 4 < f.lift[0] < s1 + 4 and t0 - 3 < f.lift[1] < t1 + 3: return False
        if any(s0 < b and s1 > a and t0 < d and t1 > c for a, b, c, d in f.used): return False
        return all(f.in_.contains(Point(f.at(s, t))) for s in (s0, (s0 + s1) / 2, s1) for t in (t0, (t0 + t1) / 2, t1))
    def cells(f, s0, s1, t0, t1): w = (f.S >= s0) & (f.S < s1) & (f.T >= t0) & (f.T < t1); return f.Z[w], f.X[w]
    def wall(f, s0, s1, t0, t1, mat='wall_in', h0=0, h1=None):
        z, x = f.cells(s0, s1, t0, t1); q = [f.at(*c) for c in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]; WALLR.setdefault(tuple(int(c * 4) for p_ in q[::2] for c in p_), (Polygon(q), z, x))
        for h in range(h0, f.fh - 1 if h1 is None else h1): q = V[z, x, f.y + h] == ID['indoor']; V[z[q], x[q], f.y + h] = ID[mat]
    def hang(f, kind, s, t, da=0., drop=2):
        """something under the ceiling"""
        q = f.at(s, t); y = f.y + f.fh - 1 - drop
        if f.deep.contains(Point(q)) and V[int(q[1]), int(q[0]), y] == ID['indoor']: LM['furn'].append((kind, y, float(q[0]), float(q[1]), f.ang + da)); f.n += 1
    def floor(f, s0, s1, t0, t1, mat):
        z, x = f.cells(s0, s1, t0, t1)
        if f.k: q = np.isin(V[z, x, f.y - 1], [ID[n_] for n_ in ('floor_terrazzo', *set(COVER.values()))]); V[z[q], x[q], f.y - 1] = ID[mat]
        else: S[z, x] = ID[mat]
    def room(f, label, s0, s1, t0, t1, num=0): c = f.at((s0 + s1) / 2, (t0 + t1) / 2); LM['rooms'].append((f.name, label, num, float(c[0]), float(c[1]), (s1 - s0) / 2, (t1 - t0) / 2, f.ang, f.y, f.fh, f.k + 1))
    def sign(f, text, s, t, up, w, h=.9, y=3.25, i=0, seek=0):
        """up: 1 reads from the +t side, -1 from the -t side, 2 from +s, -2 from -s"""
        sg = up if abs(up) == 1 else up / 2; ok = lambda a, b: all(f.in_.contains(Point(f.at(a + e, b + sg * .8) if abs(up) == 1 else f.at(a + sg * .8, b + e))) for e in (-w / 2, 0, w / 2))
        for k in range(int(max(f.W, f.L) * 2) if seek else 0):        # a hall that is not a rectangle: the sign moves in until all of it hangs indoors
            if ok(s, t): break
            if abs(up) == 1: t += sg * .5
            else: s += sg * .5
        else:
            if seek: print('sign left out', text, round(s), round(t)); return
        n = f.v * up if abs(up) == 1 else f.u * (up / 2); q = f.at(s, t) + n * .06; c = SGNC[(len(text) * 3 + i) % len(SGNC)]
        if f.fh >= 5: LM['signs'].append(dict(t=text, p=[round(float(q[0]), 2), round(f.y + min(y, f.fh - 2.1), 2), round(float(q[1]), 2)], a=round(math.degrees(math.atan2(n[0], n[1])), 1), w=round(w, 2), h=h, c=c[0], b=c[1], v=0, i=1))
    def store(f, kind, s0, s1, t0, t1, up, walls=1):
        """a shop unit: open front towards up (+1: front at t1, -1: front at t0)"""
        label, names, wall, fl, items, till = ST[kind]; w, dep = s1 - s0, t1 - t0; F_ = lambda a, d: (s0 + a, t1 - d) if up > 0 else (s1 - a, t0 + d); fa = PI2 * up; i = f.ns.get(kind, 0); f.ns[kind] = i + 1; nm = names[(i + f.k) % len(names)]; f.used.append((s0, s1, t0, t1)); f.floor(s0, s1, t0 - (.5 if up < 0 else 0), t1 + (.5 if up > 0 else 0), fl)
        if walls:
            f.wall(s0 - .5, s0 + .5, t0, t1, wall); f.wall(s1 - .5, s1 + .5, t0, t1, wall); bk = t0 if up > 0 else t1; f.wall(s0, s1, bk - .5, bk + .5, wall); fr = t1 if up > 0 else t0
            if f.fh >= 5: f.wall(s0, s1, fr - .5, fr + .5, wall, 3)
            f.sign(nm, (s0 + s1) / 2, fr + .55 * up, up, min(w * .7, len(nm) * 1.1 + .8), i=i)
        f.room(label, s0, s1, t0, t1, (f.k + 1) * 100 + len(f.used) % 99); q = lambda k_, a, d, da: f.put(k_, *F_(a, d), fa + da)
        if kind == 'cine': return f.cinema(s0, s1, t0, t1, up)
        rows = {}
        for k_, wh, st in items: rows.setdefault(wh, []).append((k_, st))
        def line(L_, items_, fn):
            a = .9; j = 0
            while a < L_ - .5: k_, st = items_[j % len(items_)] if len(items_) < 3 or j % 5 else items_[-1]; fn(k_, a + st / 2 - .5); a += st; j += 1
        if 'b' in rows: line(w - 1.4, rows['b'], lambda k_, a: q(k_, a + .6, dep - 1.1, 0))
        if 's' in rows:
            line(dep - 4.2, rows['s'], lambda k_, d: q(k_, 1.15, d + 1.6, -PI2 * 1)); line(dep - 4.2, rows['s'][::-1], lambda k_, d: q(k_, w - 1.15, d + 1.6, PI2 * 1))
        if 'm' in rows:
            d = 4.0; j = 0
            while d < dep - 2.9:
                k_, st = rows['m'][j % len(rows['m'])]; a = 3.6
                while a < w - 3.2: q(k_, a, d, (0 if k_ in ('table', 'coffee', 'pcdesk', 'bigseat', 'bench', 'sofaset') else PI2)); a += max(st, 2.5)
                d += max(st, 2.7); j += 1
        if 'f' in rows and w > 8:
            k_, st = rows['f'][0]
            for a in np.arange(1.4, w / 2 - 2.2, max(st, 1.6)): q(k_, a, 1.2, 0); q(k_, w - a, 1.2, 0)
        if till: q(till, w - 2.6, 2.9, PI2 if till == 'cashier' else 0)
    def cinema(f, s0, s1, t0, t1, up):
        w, dep = s1 - s0, t1 - t0; F_ = lambda a, d: (s0 + a, t1 - d) if up > 0 else (s1 - a, t0 + d); fa = PI2 * up; fr = t1 if up > 0 else t0
        c = (s0 + s1) / 2; f.wall(s0, c - 1.8, fr - .5, fr + .5, 'wall_blue', 0, 3); f.wall(c + 1.8, s1, fr - .5, fr + .5, 'wall_blue', 0, 3)
        f.put('screenC' if w > 13 and f.fh > 6 else 'bigscreen', *F_(w / 2, dep - 1.1), fa)
        for d in np.arange(3.6, dep - 5, 1.35):
            for a in np.arange(2.2, w - 1.6, 2.3):
                if abs(a - w / 2) > 1.3: f.put('cseat', *F_(a, d), fa + math.pi)
    def grid(f, kinds, w=13., dep=11., aisle=6., hole=None, every=4, edge=6.):
        """back-to-back shop units in rows, with aisles between them"""
        pitch = 2 * dep + aisle; n = max(1, int((f.W - 2 * edge + aisle) // pitch)); rest = (f.W - 2 * edge + aisle - n * pitch) / 2; j = 0
        for r in range(n):
            t = edge + rest + r * pitch; m_ = max(1, int((f.L - 2 * edge) // (every * w + aisle))); m_ = max(m_, 1); s = edge + (f.L - 2 * edge - (m_ * (every * w + aisle) - aisle)) / 2
            for b_ in range(m_):
                for q in range(every):
                    a0 = s + b_ * (every * w + aisle) + q * w
                    if kinds[j % len(kinds)] == 'cine' and f.free(a0 + .1, a0 + w - .1, t + .1, t + 2 * dep - .1) and not (hole and a0 < hole[1] and a0 + w > hole[0] and t < hole[3] and t + 2 * dep > hole[2]): f.store('cine', a0, a0 + w, t, t + 2 * dep, -1); j += 1; continue
                    for t0, up in ((t, -1), (t + dep, 1)):
                        if hole and a0 < hole[1] and a0 + w > hole[0] and t0 < hole[3] and t0 + dep > hole[2]: continue
                        if f.free(a0 + .1, a0 + w - .1, t0 + .1, t0 + dep - .1): f.store(kinds[j % len(kinds)], a0, a0 + w, t0, t0 + dep, up); j += 1
                    j += 1
        f.lanes(edge)
    def lanes(f, edge):
        """benches, planters, bins and information along the walk round the edge"""
        for i, s in enumerate(np.arange(edge + 4, f.L - edge, 9.)):
            for t, a in ((2.6, PI2), (f.W - 2.6, -PI2)): f.put(('bench', 'plant', 'bench', 'bins', 'vending', 'kiosk')[i % 6], s, t, a)
def lay_atrium(fs, s0, s1, t0, t1):
    """one tall space through all floors: railings, moving stairs from floor to floor, a fountain below"""
    f0 = fs[0]
    for f in fs[1:]:
        z, x = f.cells(s0, s1, t0, t1); V[z, x, f.y - 1] = ID['indoor']
        z, x = f.cells(s0 - 1, s1 + 1, t0 - 1, t1 + 1); w = (V[z, x, f.y - 1] != ID['indoor']) & (V[z, x, f.y] == ID['indoor']); V[z[w], x[w], f.y] = ID['win_teal']
    top = fs[-1]; z, x = top.cells(s0, s1, t0, t1); V[z, x, top.y + top.fh - 1] = ID['ceil_light']
    for i, (a, b) in enumerate(zip(fs, fs[1:])):
        # up along s, one block per block, two wide; landings are cut through the railing
        side = i % 2; tt = t0 + 1.2 if side == 0 else t1 - 3.2; fh = a.fh; e = (s1 - .6, -1) if side == 0 else (s0 + .6, 1)
        for h in range(fh):
            c0 = e[0] + e[1] * (fh - 1 - h + .0); lo_, hi_ = sorted((c0, c0 + e[1])); z, x = a.cells(lo_, hi_, tt, tt + 2)
            for q in range(h + 1): V[z, x, a.y + q] = np.where(V[z, x, a.y + q] == ID['indoor'], ID['steel_white' if q == h else 'chrome'], V[z, x, a.y + q])
        far = (s1 - 1, s1 + 1.6) if side == 0 else (s0 - 1.6, s0 + 1); z, x = b.cells(far[0], far[1], tt - .2, tt + 2.2); w = V[z, x, b.y] == ID['win_teal']; V[z[w], x[w], b.y] = ID['indoor']
    for f in fs: f.used.append((s0 - 3, s1 + 3, t0 - 3, t1 + 3))
    c = ((s0 + s1) / 2, (t0 + t1) / 2); f0.put('fountn', c[0] - 6, c[1]); f0.put('stage', c[0] + 8, c[1], math.pi)
    for q in (-13, 1, 15): f0.put('bigpot', c[0] + q, c[1] + 5.6); f0.put('bigpot', c[0] + q, c[1] - 5.6)
def rows_(f, kind, s0, s1, ds, t0, t1, dt, da=0., skip=None):
    for i, s in enumerate(np.arange(s0, s1, ds)):
        for j, t in enumerate(np.arange(t0, t1, dt)):
            if skip and skip(s, t): continue
            k_ = kind if isinstance(kind, str) else kind[(i * 3 + j) % len(kind)]
            if not any(a - .8 < s < b + .8 and c - .8 < t < d + .8 for a, b, c, d in f.used): f.put(k_, s, t, da)
MALL = [['mart', 'cafe', 'perf', 'jewel', 'cloth', 'plant', 'shoes', 'bank'], ['cloth', 'plant', 'jewel', 'shoes', 'cloth', 'perf', 'cafe'], ['sport', 'cloth', 'shoes', 'toy', 'plant', 'cafe'], ['elec', 'toy', 'book', 'arc', 'sport', 'cafe'], ['rest', 'rest', 'cafe', 'rest', 'kids'], ['home', 'home', 'elec', 'home', 'cafe'], ['cine', 'cine', 'arc', 'cine', 'rest'], ['rest', 'cafe', 'rest', 'rest', 'arc'], ['gym', 'sal', 'expo', 'cafe', 'kids', 'meet']]
def plan_mall(fs):
    f = fs[0]; c, m = f.L / 2, f.W / 2; hole = None
    for dc in (0, 20, -20, 40, -40):
        if f.free(c + dc - 20, c + dc + 20, m - 9, m + 9): hole = (c + dc - 20, c + dc + 20, m - 9, m + 9); break
    if hole and len(fs) > 1: lay_atrium(fs, *hole)
    for f in fs:
        k = MALL[f.k % 9]
        if k[0] == 'cine': f.grid(k); [f.put('popc', f.L * a, 3.2, PI2) for a in (.3, .5, .7)]
        else: f.grid(k)
def plan_market(fs):
    for f in fs:
        if f.k and len(fs) > 1: plan_gallery([f]); continue
        K_ = ('foodct', 'foodct', 'counterS')
        for s in np.arange(9, f.L - 7, 5.2): f.put(K_[int(s) % 3], s, 3.4, PI2); f.put(K_[int(s + 1) % 3], s, f.W - 3.4, -PI2)
        if f.W > 17: rows_(f, ('table', 'table', 'clrack', 'coffee', 'produce', 'toysh', 'plant'), 9, f.L - 8, 3.6, 8.4, f.W - 7.6, 3.3)
        f.put('claw', 5.2, f.W * .4); f.put('claw', 5.2, f.W * .4 + 1.3); f.put('rstage', f.L - 8, f.W / 2, math.pi)
def plan_gallery(fs):
    for f in fs:
        n = 0
        for s in np.arange(9, f.L - 7, 7.2):
            for t in np.arange(5, f.W - 4, 6.4):
                k_ = ('panelw', 'instal', 'panelw', 'shipm', 'sculpt', 'easel', 'panelw')[n % 7]; f.put(k_, s, t, 0 if n % 2 else PI2); n += 1
        for s in np.arange(6, f.L - 5, 4.4): f.put('picture', s, 1.9, PI2); f.put('pictureL' if int(s) % 2 else 'picture', s, f.W - 1.9, -PI2)
        for s in np.arange(12.6, f.L - 9, 14.4): f.put('bench', s, f.W / 2 + 1.8, PI2)
        f.put('reception', 5.4, f.W / 2); f.put('stand', 5.2, f.W / 2 + 4)
def plan_ware(fs):
    for f in fs:
        off = min(16., f.L * .2); f.store('off', 5.2, 5.2 + off, 3.2, min(12.5, f.W * .45), 1)
        for j, t in enumerate(np.arange(5, f.W - 3.4, 5.6)): rows_(f, 'palrack', off + 11, f.L - 12, 3.25, t, t + .1, 1, PI2, lambda s, _: 10 < (s - off) % 26 < 14)
        rows_(f, ('pallet', 'crate', 'pallet', 'barrel', 'box'), f.L - 10, f.L - 4, 2.1, 4, f.W - 3.6, 2.2); rows_(f, ('pallet', 'pallet', 'crate'), 6.5, off + 7, 2.2, max(14.5, f.W * .5), f.W - 3.4, 2.4)
        for s, t in ((off + 8.4, f.W * .5), (off + 24.5, f.W * .5), (f.L - 13, f.W * .72)): f.put('forklift', s, t, .4)
        f.put('scale', off + 8.4, f.W * .7); f.put('workb', off + 8, 3, PI2); f.put('toolcart', off + 8.4, 5.4)
def plan_live(fs):
    for f in fs:
        f.put('rstage', f.L - 6.4, f.W / 2, math.pi); f.put('screenC' if f.fh > 6 else 'bigscreen', f.L - 2.2, f.W / 2, math.pi)
        for s in np.arange(f.L - 24, f.L - 12, 4.2): f.put('dancefl', s, f.W / 2, 0)
        for s in np.arange(7, 20, 2.5): f.put('barctr', s, 3.4, PI2)
        rows_(f, ('coffee', 'sofa', 'coffee', 'stool'), 8, f.L - 27, 3.4, 7.2, f.W - 5, 3.4)
        for s in np.arange(6, f.L - 12, 6.2): f.put('neon', s, 1.8, PI2); f.put('neon', s, f.W - 1.8, -PI2)
        f.put('dj', f.L - 9.6, f.W / 2 + 6.4, math.pi); f.put('popc', 5, f.W / 2, 0)
def plan_theatre(fs):
    for f in fs:
        f.put('stage', f.L - 5, f.W / 2, math.pi); f.put('screenC' if f.fh > 6 and f.W > 14 else 'bigscreen', f.L - 2.2, f.W / 2, math.pi)
        for s in np.arange(9.5, f.L - 11, 1.5):
            for t in np.arange(3.4, f.W - 2.6, 2.3):
                if abs(t - f.W / 2) > 1.4: f.put('cseat', s, t, 0)
        f.put('popc', 4.2, f.W * .3, 0); f.put('kiosk', 4.4, f.W * .62); f.put('kiosk', 4.4, f.W * .62 + 1.2); f.put('poster', 3, f.W * .8, 0)
def plan_rail(fs):
    for f in fs:
        rows_(f, 'trainm', 9, f.L - 7, 5.4, 6, f.W - 5, 7.6); rows_(f, ('panelw', 'shipm'), 6, f.L - 5, 5.4, 2.8, 3, 9, PI2); f.put('reception', 4.6, f.W / 2); f.put('engine', f.L - 5, f.W / 2)
        for s in np.arange(6, f.L - 4, 4.6): f.put('picture', s, f.W - 1.8, -PI2)
def plan_book(fs):
    for f in fs:
        rows_(f, ('bookwall', 'shelf', 'bookwall'), 13, f.L - 13, 2.6, 6, f.W - 5, 3.4, PI2, lambda s, _: abs(s - f.L / 2) < 3)
        for s in np.arange(5, f.L - 4, 2.3): f.put('bookwall', s, 1.9, PI2); f.put('bookwall', s, f.W - 1.9, -PI2)
        rows_(f, ('coffee', 'table'), f.L - 11, f.L - 4, 3.2, 5.4, f.W - 5, 3.3); f.put('counterS', f.L - 3.2, f.W / 2, math.pi); f.put('cashier', 6, f.W / 2); f.put('etable', 9.4, f.W * .3); f.put('table', 9.4, f.W * .7)
def plan_expo(fs):
    f = fs[0]
    for j, t in enumerate(np.arange(13, f.W - 11, 13.5)):
        for i, s in enumerate(np.arange(14, f.L - 12, 8.4)):
            big = (i // 5 + j) % 4 == 3
            if big:
                if i % 5 == 2: f.put('yachtd' if (i // 5) % 3 else 'showcar', s, t, 0 if j % 2 else math.pi); f.put('queue', s, t + 5.6, PI2)
                elif i % 5 in (0, 4): f.put(('showcar', 'drone', 'aquar', 'shipm')[(i + j) % 4], s, t, PI2)
            else: f.put('booth', s, t, PI2); f.put('booth', s, t + 5.4, -PI2) if j % 2 == 0 else f.put('etable', s, t + 4.6, 0)
    for s in np.arange(16, f.L - 14, 5.6): f.put('foodct', s, 4.4, PI2) if s > f.L * .66 else f.put(('checkin', 'kiosk')[int(s) % 2], s, 4.6, PI2)
    for s in np.arange(f.L * .66, f.L - 14, 3.2): f.put('table', s, 8.4)
    f.put('rstage', f.L / 2, f.W - 8, -PI2); f.put('screenC', f.L / 2, f.W - 4, -PI2); f.used.append((f.L / 2 - 14, f.L / 2 + 14, f.W - 26, f.W - 11))
    for s in np.arange(f.L / 2 - 12, f.L / 2 + 12.1, 2.3):
        for t in np.arange(f.W - 24, f.W - 12, 1.5): f.put('cseat', s, t, PI2)
    f.lanes(6)
def plan_port(fs):
    for f in fs:
        k = f.k % 4 if len(fs) > 2 else (4 if f.k == 0 else 3); m = f.W / 2
        if k in (0, 4):
            for s in np.arange(f.L * .28, f.L * .72, 3.1): f.put('checkin', s, m + 2, PI2)
            rows_(f, 'queue', f.L * .28, f.L * .72, 4.2, m + 8.6, m + 9, 9, PI2); rows_(f, 'bigseat', 12, f.L * .24, 5.2, 8, f.W - 7, 3.6, 0); rows_(f, 'bigseat', f.L * .76, f.L - 9, 5.2, 8, f.W - 7, 3.6, 0)
            for s in np.arange(f.L * .3, f.L * .7, 16.): f.put('screenL', s, m - 1.2, -PI2); f.put('kiosk', s, m - 6); f.put('kiosk', s + 1.2, m - 6)
            for i, s in enumerate(np.arange(f.L * .3, f.L * .68, 13.)):
                if f.W > 40 and f.free(s + .1, s + 12.9, 6, 15): f.store(('cafe', 'duty', 'mart', 'bank')[i % 4], s, s + 13, 6, 15, 1)
            if k == 4: rows_(f, 'gate', f.L * .42, f.L * .58, 2.6, f.W - 8, f.W - 7.9, 5, PI2)
            if len(fs) == 1: # one great floor: stores, seats and works of art where the crooked plan leaves room
                for i, (s, t) in enumerate([(s, t) for t in np.arange(7, f.W - 17, 15.) for s in np.arange(8, f.L - 20, 19.)]):
                    if f.free(s + .1, s + 12.9, t + .1, t + 8.9): f.store(('cafe', 'duty', 'mart', 'rest', 'book', 'off')[i % 6], s, s + 13, t, t + 9, 1 if t < m else -1)
                rows_(f, 'bigseat', 7, f.L - 6, 5.6, 6, f.W - 5, 5.2, 0)
        elif k == 1:
            rows_(f, 'xray', f.L * .12, f.L * .3, 6.2, m - 6, m + 9, 7.4, 0); rows_(f, 'queue', f.L * .06, f.L * .1, 4.6, m - 7, m + 9, 6.2); rows_(f, 'passport', f.L * .36, f.L * .38, 9, 8, f.W - 7, 3.9); rows_(f, 'queue', f.L * .32, f.L * .34, 9, 8, f.W - 7, 6); rows_(f, 'carousel', f.L * .72, f.L * .92, 9.6, m - 9, m + 10, 11, 0)
            for i, s in enumerate(np.arange(f.L * .42, f.L * .66, 13.)):
                for t0, up in ((m - 13, 1), (m + 3, -1)):
                    if f.free(s + .1, s + 12.9, t0 + .1, t0 + 10.9): f.store(('duty', 'jewel', 'duty', 'perf')[(i * 2 + (up > 0)) % 4], s, s + 13, t0, t0 + 11, up)
        elif k == 2:
            for i, s in enumerate(np.arange(f.L * .36, f.L * .64, 13.)):
                for t0, up in ((m - 14, 1), (m + 3, -1)):
                    if f.free(s + .1, s + 12.9, t0 + .1, t0 + 10.9): f.store(('cafe', 'expo', 'book', 'rest')[(i * 2 + (up > 0)) % 4], s, s + 13, t0, t0 + 11, up)
            rows_(f, 'bigseat', 11, f.L - 9, 5.2, 7, f.W - 6, 3.6, 0); f.put('rstage', f.L - 9, m, math.pi); rows_(f, 'gate', f.L * .1, f.L * .3, 9, 4, 4.1, 5, PI2)
        else: f.grid(('off', 'off', 'meet', 'off', 'off', 'ware'), 11, 9.5, 4, None, 4, 5.)
        f.lanes(5)
def plan_fish(fs):
    for f in fs:
        if f.k: f.grid(('off', 'meet', 'expo', 'off'), 12, 10, 5, None, 4, 7.); [f.put('panelw', s, f.W - 4.4, PI2) for s in np.arange(9, f.L - 8, 7)]; continue
        big = f.W > 34; step = 4.8 if big else 3.4
        for j, t in enumerate(np.arange(6.5, f.W - 5, 4.6)):
            for i, s in enumerate(np.arange(9, f.L - 8, step)):
                if i % 9 == 8 or (big and j % 5 == 4): continue
                f.put('tunaf' if big and (j // 5) % 2 and i % 3 else ('fishbox', 'fishbox', 'produce', 'fishbox')[(i + j) % 4], s, t, 0 if big else PI2)
        for s in np.arange(12, f.L - 10, 36.): f.put('forklift', s, 3.4); f.put('scale', s + 4, 3.2, PI2); f.put('scale', s + 14, f.W - 3.4, -PI2); f.put('pallet', s + 8, 3.2); f.put('fridgew', s + 20, 2.6, PI2)
        for s in np.arange(14, f.L - 14, 24.): f.sign(('拍賣一區', '拍賣二區', '拍賣三區', '拍賣四區', '拍賣五區')[int(s / 24) % 5], s, 2.0, 1, 5.4, 1.1, 4, seek=1)
def plan_costco(fs):
    for f in fs:
        if f.k:
            for t in np.arange(6, f.W - 5, 5.4): rows_(f, 'pcar', 8, f.L - 7, 2.7, t, t + .1, 1, 0 if int(t / 5.4) % 2 else math.pi, lambda s, _: int(s * 7 + t * 3) % 5 == 0 or int(t / 5.4) % 3 == 2)
            f.floor(3, f.L - 3, 3, f.W - 3, 'asphalt'); f.put('kiosk', 5, f.W / 2); continue
        for t in np.arange(12, f.W - 9, 5.2): rows_(f, ('palrack', 'palrack', 'palrack', 'gondola'), 30, f.L - 12, 3.25, t, t + .1, 1, PI2, lambda s, _: 0 < (s - 30) % 32 < 4.4)
        for s in np.arange(12, f.L - 10, 3.8): f.put('fridgew', s, f.W - 2.4, -PI2); f.put('fridgew', s, 2.4, PI2) if s > 40 else None
        for t in np.arange(10, f.W * .62, 3.2): f.put('cashier', 21, t, PI2); f.put('gate', 25, t)
        rows_(f, 'table', 7, 18, 3.4, f.W * .66, f.W - 7, 3.2); [f.put('foodct', s, f.W - 6.4, -PI2) for s in (8, 12.2, 16.4)]; rows_(f, ('pallet', 'pallet', 'produce'), 28, 29, 5, 10, f.W - 8, 3); rows_(f, ('etable', 'tv', 'sofaset'), 7, 18, 5.2, 8, f.W * .55, 5)
def plan_ferry(fs):
    for f in fs:
        if f.k and len(fs) > 1:
            (f.grid(('off', 'cafe', 'off', 'expo'), 10, 8, 4, None, 3, 4.5) if f.W > 24 else rows_(f, ('table', 'coffee', 'bigseat'), 7, f.L - 6, 4, 4, f.W - 3.4, 3.6)); f.lanes(4); continue
        rows_(f, 'bigseat', f.L * .12, f.L * .4, 4.2, 4.4, f.W - 4, 3.5, 0); rows_(f, 'gate', f.L * .5, f.L * .51, 5, 4, f.W - 3.4, 1.9); rows_(f, 'queue', f.L * .56, f.L * .72, 4.4, 5, f.W - 4.6, 5.4); rows_(f, 'checkin', f.L * .84, f.L * .85, 5, 5, f.W - 4, 3.1, math.pi)
        f.put('kiosk', f.L * .46, 3); f.put('screenL', f.L * .5, 1.8, PI2); f.put('drinks', f.L * .2, 2.2, PI2); f.put('vending', f.L * .24, 2.2, PI2); f.put('notice', f.L * .3, 1.8, PI2); f.put('stand', f.L * .44, f.W - 2.4, -PI2); f.put('counterS', f.L * .3, f.W - 2.8, -PI2)
def plan_court(fs):
    f = fs[0]; m, c = f.W / 2, f.L / 2; f.floor(4, f.L - 4, 4, f.W - 4, 'floor_gym'); a, b = 14., 7.5
    z, x = f.cells(c - a, c + a, m - b, m + b); S[z, x] = ID['court_blue']; s_, t_ = (x + .5 - f.o[0]) * f.u[0] + (z + .5 - f.o[1]) * f.u[1], (x + .5 - f.o[0]) * f.v[0] + (z + .5 - f.o[1]) * f.v[1]; e = (np.abs(np.abs(s_ - c) - a + .5) < .5) | (np.abs(np.abs(t_ - m) - b + .5) < .5) | (np.abs(s_ - c) < .5) | (np.abs(np.hypot(s_ - c, t_ - m) - 2) < .5); S[z[e], x[e]] = ID['line_white']
    f.put('hoop', c - a + .6, m, 0); f.put('hoop', c + a - .6, m, math.pi)
    for i, (t, q) in enumerate(((m - b - 4.2, PI2), (m + b + 4.2, -PI2))):
        for s in np.arange(c - 13, c + 13.1, 3.1): f.put('bleacher', s, t, q)
    f.put('screenL', 2.2, m, 0); f.put('clockL', f.L - 2, m, math.pi); f.put('judge', c, m - b - 1.4, PI2); rows_(f, ('treadmill', 'gymrk', 'weights', 'spinbike'), 5, 9, 3, 5, f.W - 4, 3); rows_(f, ('lbench', 'locker', 'locker'), f.L - 7, f.L - 4, 2.4, 5, f.W - 4, 2.6, math.pi)
def plan_hall(fs):
    f = fs[0]; f.floor(4, f.L - 4, 4, f.W - 4, 'marble'); f.put('reception', f.L * .3, f.W * .5); f.put('instal', f.L * .5, f.W * .5); rows_(f, ('bigseat', 'plant'), 8, f.L - 7, 5, 5, 5.1, 9); rows_(f, 'panelw', 9, f.L - 8, 6, f.W - 6, f.W - 5.9, 9, PI2); f.put('counterS', f.L * .7, f.W * .3, PI2); f.put('piano', f.L * .62, f.W * .62); f.lanes(5); f.put('queue', f.L * .4, f.W * .5)
    if len(fs) > 1: plan_theatre(fs[1:]); fs[1].floor(4, f.L - 4, 4, f.W - 4, 'floor_carpet')
PLANS = dict(mall=plan_mall, market=plan_market, gallery=plan_gallery, ware=plan_ware, live=plan_live, theatre=plan_theatre, rail=plan_rail, book=plan_book, expo=plan_expo, port=plan_port, fish=plan_fish, costco=plan_costco, ferry=plan_ferry, court=plan_court, hall=plan_hall)
COVER = dict(market='tilepave', gallery='floor_wood', ware='concrete', live='floor_wood', theatre='floor_carpet', rail='floor_wood', book='floor_wood', expo='concrete', fish='concrete', costco='concrete', port='marble')
def ceiling(f, plan):
    """beams, ducts, lamps and banners under the ceilings"""
    m = f.W / 2; tall = f.fh > 6
    if plan in ('ware', 'market', 'live', 'rail', 'fish', 'costco', 'expo', 'court', 'gallery', 'book') and tall:
        for s in np.arange(6, f.L - 4, 12. if f.L > 90 else 6.):
            for t in np.arange(5.4, f.W - 4, 10.): f.hang('truss', s, t)
        for s in np.arange(9, f.L - 8, 8.): f.hang('duct', s, f.W * .25, PI2)
    if plan in ('market', 'live', 'book', 'gallery', 'rail', 'ferry'): [f.hang('pend', s, t) for s in np.arange(7.6, f.L - 5, 7.) for t in np.arange(4.4, f.W - 3, 6.4)]
    if plan in ('expo', 'port', 'fish', 'mall'):
        for i, s in enumerate(np.arange(16, f.L - 12, 26.)): f.hang('banner', s, m + (9 if i % 2 else -9) * (f.W > 30), 0 if i % 2 else PI2)
def dress(plan, name, p, y0, fh, floors, axes, lift):
    fs = [Floor(name, p, y0 + k * fh, fh, k, axes, lift) for k in range(floors)]
    if plan in COVER: [f.floor(0, f.L, 0, f.W, COVER[plan]) for f in fs]
    PLANS[plan](fs); [ceiling(f, plan) for f in fs]; say('interior', name, plan, 'pieces', sum(f.n for f in fs), 'units', sum(len(f.used) for f in fs))
