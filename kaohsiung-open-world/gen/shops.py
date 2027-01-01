# executed inside s6_voxel.py, before the houses go up: invented shops in real corner houses, night markets, and mapped street furniture
from shapely.strtree import STRtree as _T2
PI2 = math.pi / 2
# kind: (wall, band, window, floor, storey height, smallest and largest plan area, sign text colour, sign board, lowest depth)
SK = dict(conv=('white', 'steel_green', 'win_teal', 'floor_terrazzo', 4, 90, 420, '#ffffff', '#1f7a4a', 8), gun=('town_gray', 'granite_dk', 'win_dark', 'concrete', 4, 90, 460, '#ffd35a', '#2a2f33', 9), garage=('wall_gray', 'steel_blue', 'win_dark', 'concrete', 5, 150, 620, '#ffffff', '#1d4f8a', 11), bank=('stonebeige', 'granite', 'win_blue', 'marble', 5, 230, 900, '#ffe9a8', '#1c3b63', 15), police=('white', 'steel_blue', 'win_blue', 'floor_terrazzo', 4, 160, 700, '#ffffff', '#1c3f8f', 12), cloth=('cream', 'wood', 'win_teal', 'floor_wood', 4, 80, 420, '#ffffff', '#8a3d55', 8), food=('town_beige', 'awning', 'win_dark', 'floor_terrazzo', 4, 70, 380, '#fff3c4', '#a8382c', 8), house=('brick_pink', 'granite', 'win_curtain', 'floor_wood', 4, 90, 460, '#ffffff', '#4a5a3a', 8), pawn=('town_brown', 'granite_dk', 'win_dark', 'floor_carpet', 4, 80, 380, '#ffd35a', '#6a1f1a', 8), club=('granite_dk', 'steel_dark', 'win_dark', 'floor_carpet', 5, 180, 800, '#ff8ad8', '#25143a', 12), arcade=('town_pink', 'steel_red', 'win_teal', 'floor_carpet', 4, 110, 560, '#ffe14a', '#5a2a8a', 10))
SK.update(salon=('cream', 'steel_red', 'win_teal', 'marble', 4, 55, 340, '#ffffff', '#a8437a', 8), clinic=('white', 'steel_green', 'win_teal', 'floor_terrazzo', 4, 75, 420, '#ffffff', '#2a7f8c', 9), net=('town_gray', 'steel_dark', 'win_dark', 'floor_carpet', 4, 70, 460, '#6ff0ff', '#1c1c3a', 9), gym=('wall_gray', 'steel_red', 'win_dark', 'floor_gym', 4, 100, 620, '#ffd35a', '#22262a', 10), office=('town_gray', 'granite', 'win_blue', 'floor_carpet', 4, 80, 620, '#24303a', '#dfe4e6', 9), works=('wall_gray', 'rust', 'win_dark', 'concrete', 5, 100, 700, '#ffffff', '#6a4a24', 9), shrine=('brick_red', 'gold', 'win_dark', 'floor_terrazzo', 4, 55, 420, '#ffd35a', '#8c1f1a', 8), cafe=('wood', 'granite_dk', 'win_curtain', 'floor_wood', 4, 55, 380, '#fff2d0', '#4a3222', 8), school=('town_beige', 'steel_blue', 'win_blue', 'floor_terrazzo', 4, 80, 520, '#ffffff', '#2f6b45', 9), flat=('town_white', 'granite', 'win_curtain', 'floor_wood', 4, 50, 360, '#ffffff', '#5a5f58', 7))
# the ordinary places of a street: how many per zone, how far apart
SPOTS = dict(z1=(46, 95), z2=(26, 95), z3=(26, 95), z4=(3, 80), z5=(2, 80), z7=(8, 60), z9=(2, 60), z10=(5, 80), z11=(3, 80), z12=(5, 80)); SPOTK = ('flat', 'cafe', 'salon', 'office', 'clinic', 'flat', 'net', 'works', 'shrine', 'gym', 'school')
SPOTN = dict(flat=('港都老公寓', '巷尾透天厝', '三樓雅房', '碼頭宿舍'), cafe=('錨點咖啡', '潮汐咖啡', '倉庫咖啡'), salon=('波紋髮廊', '海風理髮', '剪刀石頭髮廊'), office=('順航報關行', '遠浪船務', '港聯物流'), clinic=('港安診所', '燈塔牙醫'), net=('藍屏網咖', '夜貓網咖'), works=('阿土鐵工廠', '火花焊接行', '鯨尾五金'), shrine=('巷口土地公', '碼頭福德祠'), gym=('鐵錨健身', '甲板拳館'), school=('燈塔補習班', '羅盤美語'))
ROOMN = dict(conv='賣場', gun='展售廳', garage='改裝車間', bank='營業大廳', police='值勤大廳', cloth='賣場', food='用餐區', house='住家', pawn='櫃檯', club='舞池', arcade='遊戲區', salon='美髮區', clinic='候診室', net='電競區', gym='訓練區', office='辦公室', works='工場', shrine='正殿', cafe='座位區', school='教室', flat='住家')
WANT = dict(
 z1=[('conv', '港角便利店 哈瑪星店', 930, 600), ('conv', '港角便利店 旗津店', 700, 1450), ('conv', '港角便利店 鹽埕店', 2140, 480), ('conv', '港角便利店 苓雅店', 3700, 1380), ('gun', '鐵砧軍品 鹽埕店', 1900, 430), ('gun', '鐵砧軍品 苓雅店', 3480, 1330), ('garage', '順風改裝 鹽埕廠', 2480, 430), ('garage', '順風改裝 苓雅廠', 3560, 1210), ('bank', '港都信用銀行', 2290, 560), ('police', '港區機動警隊 鹽埕分隊', 1380, 480), ('cloth', '浪花服飾', 2230, 360), ('food', '阿水意麵', 2030, 560), ('food', '旗后海產', 660, 1500), ('food', '哨船頭早餐', 1010, 500), ('house', '鹽埕老公寓', 2000, 300), ('house', '旗津透天厝', 620, 1590), ('pawn', '萬利當鋪', 1760, 520), ('club', '霓虹碼頭夜店', 3330, 1300), ('arcade', '銅板電玩', 2420, 640)],
 z2=[('conv', '港角便利店 前鎮店', 3300, 900), ('conv', '港角便利店 成功店', 3000, 260), ('conv', '港角便利店 中興店', 1000, 900), ('gun', '鐵砧軍品 前鎮店', 3400, 620), ('garage', '順風改裝 前鎮廠', 3180, 420), ('garage', '順風改裝 旗津廠', 860, 1200), ('bank', '港都信用銀行 前鎮分行', 3440, 860), ('police', '港區機動警隊 前鎮分隊', 3500, 420), ('cloth', '浪花服飾 前鎮店', 3560, 780), ('food', '加工區便當', 3060, 700), ('food', '風車海產', 1080, 1240), ('house', '前鎮套房', 3480, 1010), ('pawn', '萬利當鋪 前鎮店', 3250, 560), ('arcade', '銅板電玩 前鎮店', 3600, 600)],
 z3=[('conv', '港角便利店 草衙店', 3560, 900), ('conv', '港角便利店 小港店', 3500, 1700), ('conv', '港角便利店 中洲店', 900, 1080), ('gun', '鐵砧軍品 草衙店', 3620, 1150), ('garage', '順風改裝 草衙廠', 3400, 1050), ('garage', '順風改裝 中洲廠', 800, 1150), ('bank', '港都信用銀行 草衙分行', 3650, 760), ('police', '港區機動警隊 草衙分隊', 3450, 700), ('cloth', '浪花服飾 草衙店', 3700, 960), ('food', '漁港老灶', 3000, 1250), ('food', '中洲鮮魚湯', 880, 1000), ('house', '草衙公寓', 3560, 1300), ('pawn', '萬利當鋪 草衙店', 3700, 1330), ('club', '霓虹碼頭 草衙店', 3300, 850)],
 z4=[('conv', '港角便利店 南星店', 1900, 900), ('garage', '順風改裝 南星廠', 2200, 800), ('gun', '鐵砧軍品 南星店', 2100, 700), ('food', '紅毛港小吃', 1850, 1000), ('house', '南星工寮', 2300, 900)],
 z5=[('conv', '港角便利店 洲際店', 2800, 400), ('garage', '順風改裝 洲際廠', 2900, 500)],
 z7=[('conv', '港角便利店 西子灣店', 1180, 1100), ('food', '夕陽冰果室', 1150, 1700), ('house', '哨船頭民宿', 1240, 1900)])
SHOPS, SHOPSIGN = [], []; LM['points']['shops'] = SHOPS
_tb = _T2([b['p'] for b in B]); _rd = nd.binary_dilation(road, iterations=1)
def _front(b, gap=2.6, wide=5.5):
    """the wall that looks at a street with open ground before it: (score, a, d, l, n)"""
    best = None; p = b['p']
    for a, c in edges(p):
        d = c - a; l = float(np.hypot(*d))
        if l < wide: continue
        d = d / l; n = np.array([d[1], -d[0]]); m = a + d * l / 2; k = next((q for q in range(2, 15) if 2 < m[0] + n[0] * q < W - 2 and 2 < m[1] + n[1] * q < D - 2 and _rd[int(m[1] + n[1] * q), int(m[0] + n[0] * q)]), 0)
        if not k: continue
        s = Polygon([m + d * 1.6 + n * .3, m - d * 1.6 + n * .3, m - d * 1.6 + n * min(k, 6), m + d * 1.6 + n * min(k, 6)])
        if any(j for j in _tb.query(s) if B[j]['p'] is not p and B[j]['p'].intersects(s)): continue
        f = m + n * 2.5
        if water[int(f[1]), int(f[0])] or deck[int(f[1]), int(f[0])]: continue
        sc = min(l, 20) - k * .8
        if best is None or sc > best[0]: best = (sc, m, d, l, n, k)
    return best
def fits(b, kind):
    """the street wall and the depth of a house that can hold this kind of place, or nothing"""
    w_ = SK[kind]
    if not w_[5] < b['a'] < w_[6]: return None
    R_ = b['p'].minimum_rotated_rectangle; e = np.array(R_.exterior.coords)[:3]; mn = min(np.hypot(*(e[1] - e[0])), np.hypot(*(e[2] - e[1])))
    if mn < (6.6 if kind in ('flat', 'cafe', 'shrine', 'salon') else 7.5) or b['a'] / R_.area < .8: return None
    f = _front(b, wide=7.5 if kind == 'garage' else 5.6)
    if not f: return None
    dep = 0; q = f[1] - f[4] * .6
    while dep < 46 and b['p'].contains(Point(q - f[4] * dep)): dep += .5
    if dep < w_[9]: return None
    # not where a raised road, a crane or a stack of boxes stands in the way
    gb = int(round(max(0, g[int((f[1] + f[4] * 1.6)[1]), int((f[1] + f[4] * 1.6)[0])]))); pm, ps, _, _ = cellmask(b['p']); front = Polygon([f[1] + f[2] * 3 + f[4] * .8, f[1] - f[2] * 3 + f[4] * .8, f[1] - f[2] * 3 + f[4] * 6, f[1] + f[2] * 3 + f[4] * 6]); fm, fs_, _, _ = cellmask(front)
    return None if (V[ps][pm][:, 9 + gb:13 + gb] != 0).any() or (V[fs_][fm][:, 9 + gb:12 + gb] != 0).any() else (f, dep)
def pick_shops():
    taken = set()
    for kind, name, ax, az in WANT.get(ZID, []):
        w_ = SK[kind]; c = []
        for i, b in enumerate(B):
            if i in taken or b['n'] or b['k'] not in ('town', 'lot', 'port') or b['k'] == 'port' and ZID in ('z1', 'z2', 'z3') or not w_[5] < b['a'] < w_[6] or b['f'] > 12: continue
            q = b['p'].centroid; dd = math.hypot(q.x - ax, q.y - az)
            if dd < 700: c.append((dd, i))
        c.sort(); hit = None
        for n_i, (dd, i) in enumerate(c):
            if n_i > 260 and hit: break
            b = B[i]; h_ = fits(b, kind)
            if not h_: continue
            f, dep = h_
            sc = dd + f[5] * 6 + abs(dep - w_[9] * 1.4) * 2
            if hit is None or sc < hit[0]: hit = (sc, i, f, dep)
        if hit is None: say('no house for', name, len(c)); continue
        taken.add(hit[1]); B[hit[1]]['shop'] = (kind, name, hit[2], hit[3])
    n_, gap = SPOTS.get(ZID, (0, 0)); at_ = [(B[i]['p'].centroid.x, B[i]['p'].centroid.y) for i in taken]; k_ = 0; cn = collections.Counter()
    if not n_: return
    order = [i for i, b in enumerate(B) if i not in taken and not b['n'] and b['k'] in ('town', 'lot') and 50 < b['a'] < 700 and b['f'] <= 9]; np.random.RandomState(11).shuffle(order)
    # close to the places people go first, then the rest of the town
    hub = [(q[2], q[3]) for q in WANT.get(ZID, [])] or [(W / 2, D / 2)]; order.sort(key=lambda i: int(min(math.hypot(B[i]['p'].centroid.x - x, B[i]['p'].centroid.y - z) for x, z in hub) // 260))
    for i in order:
        if k_ >= n_: break
        b = B[i]; q = b['p'].centroid
        if any(math.hypot(q.x - x, q.y - z) < gap for x, z in at_): continue
        kind = SPOTK[k_ % len(SPOTK)]; h_ = fits(b, kind)
        if not h_: kind = 'flat' if k_ % 3 else 'cafe'; h_ = fits(b, kind)
        if not h_: continue
        nm = SPOTN[kind][cn[kind] % len(SPOTN[kind])]; cn[kind] += 1; b['shop'] = (kind, nm, *h_); at_.append((q.x, q.y)); k_ += 1
    say('ordinary places', dict(cn))
def shop(b):
    kind, name, (_, m, d, l, n, k_), dep = b['shop']; wall, band, win, fl, fh, *_r = SK[kind]; p = b['p']; one = kind in ('garage', 'club'); fs = 1 if one else max(1, int(round(3 * b['f'] / 4))); h = fh * fs + 2
    # the front floor sits level with the pavement, so nobody trips over the threshold
    f = m + n * 1.6; base = int(round(max(0, g[int(f[1]), int(f[0])])))
    base = building(p, h, wall, win, base=base, roof='roof_gray', per=4 if kind not in ('house', 'flat') else 3.2, ww=3.3 if kind not in ('house', 'flat') else 1.6, fh=fh, wy=(.5, fh - .9), bw_=band, bh=fh, skip=.6, kind=1 if fs == 1 else 4)
    if base is None: return None
    y0 = 8 + base; mm, sub, x0, z0 = cellmask(p); inn = nd.binary_erosion(mm); zi, xi = np.nonzero(inn); X, Z = xi + x0, zi + z0
    V[Z, X, y0:y0 + fh] = ID['indoor']; V[Z, X, y0 + fh - 1] = np.where((X % 5 == 0) & (Z % 5 < 2), ID['ceil_light'], ID['wall_in']); S[Z, X] = ID[fl]
    if fs > 1 and h > fh + 1: V[Z, X, y0 + fh] = np.where(V[Z, X, y0 + fh] == ID['indoor'], ID['concrete'], V[Z, X, y0 + fh])
    P_ = lambda s, t: m + d * s - n * t; deep = p.buffer(-1.05); ao, ai, al, ar_ = math.atan2(n[1], n[0]), math.atan2(-n[1], -n[0]), math.atan2(d[1], d[0]), math.atan2(-d[1], -d[0]); used = []
    lo = hi = 0
    while lo > -30 and p.contains(Point(P_(lo - .5, dep * .45))): lo -= .5
    while hi < 30 and p.contains(Point(P_(hi + .5, dep * .45))): hi += .5
    lo += .4; hi -= .4; ang = {'o': ao, 'i': ai, 'r': al, 'l': ar_}      # 'r' looks along +s, 'l' the other way
    def put(k, s, t, a, gap=1.1):
        q = P_(s, t)
        if t < 1.2 or not deep.contains(Point(q)) or V[int(q[1]), int(q[0]), y0] != ID['indoor'] or abs(s) < 1.5 and t < 4.2 or any(math.hypot(s - u, t - v) < gap for u, v in used): return False
        used.append((s, t)); LM['furn'].append((k, y0, float(q[0]), float(q[1]), ang[a])); return True
    def run(ks, s0, s1, st, t, a, gap=1.1):
        for i, s in enumerate(np.arange(s0, s1 + .01, st)): put(ks[i % len(ks)], s, t, a, gap)
    def side(ks, t0, t1, st, left, off=.9, gap=1.1):
        for i, t in enumerate(np.arange(t0, t1 + .01, st)): put(ks[i % len(ks)], lo + off if left else hi - off, t, 'r' if left else 'l', gap)
    cs, ct = 0., dep - 3.4; ks_, kt = 0., dep - 1.7; ex = {}
    if kind == 'conv':
        cs, ct = hi - 2.4 if hi > 4.5 else hi - 1.8, 3.6; ks_, kt = cs + 1.3, ct; used += [(ks_, kt)]; put('cashier', cs, ct, 'l'); put('coffee', cs + .2, ct + 2, 'l'); put('atm', lo + .9, 2.2, 'r'); put('copier', lo + .9, 3.8, 'r'); run(['drinks', 'fridge', 'drinks'], lo + 1.2, hi - 1, 1.5, dep - .9, 'o'); side(['shelf', 'drinks'], 5.6, dep - 2.4, 1.6, 1); cs -= 1.5
        for t in np.arange(5.4, dep - 2.6, 2.5): run(['gondola'], lo + 3, hi - 2.4, 2.2, t, 'o', 2)
    elif kind == 'gun':
        run(['gunwall'], lo + 1.6, hi - 1.2, 2.2, dep - .7, 'o'); run(['counter'], -2.4 if hi > 3.6 else -1.4, 2.5, 1.9, ct, 'o'); side(['riflerack', 'uniform', 'helmetr', 'ammobox'], 2.4, dep - 4.2, 1.8, 1); side(['armsterm', 'mgtable', 'riflerack', 'mortar'], 2.4, dep - 4.2, 2.1, 0); run(['ammobox', 'crate'], lo + 2.6, lo + 4, 1.4, 6, 'o'); ct -= 1.4
    elif kind == 'garage':
        cs, ct = 0, dep * .5; ks_, kt = hi - 1.4, 2.6; side(['workb', 'toolcart', 'tyres', 'panel', 'engine'], 3, dep - 2, 2.1, 1); side(['tyres', 'workb', 'weldr', 'steelp', 'barrel'], 4.8, dep - 2, 2.1, 0); run(['tyres', 'engine', 'shelf', 'barrel'], lo + 1.6, hi - 1.6, 1.9, dep - .9, 'o')
        for q in ((-1.45, ct - 2.2), (1.45, ct - 2.2), (-1.45, ct + 2.2), (1.45, ct + 2.2)): z_ = P_(*q); S[int(z_[1]) - 0, int(z_[0])] = ID['asphalt_y']
    elif kind == 'bank':
        vt = dep - 6.; cs, ct = 0, vt - 3.6; ks_, kt = 0, vt - 1.7; A_, T_ = (X + .5 - m[0]) * d[0] + (Z + .5 - m[1]) * d[1], -((X + .5 - m[0]) * n[0] + (Z + .5 - m[1]) * n[1]); w_ = (T_ >= vt) & (T_ < vt + 1.3); dr = w_ & (np.abs(A_) < 1.5)
        for h_ in range(fh - 1): V[Z[w_], X[w_], y0 + h_] = ID['granite']; V[Z[dr], X[dr], y0 + h_] = ID['steel_dark'] if h_ < 3 else ID['granite']
        run(['counter'], -3.8 if hi > 5 else -1.9, 3.9, 1.9, ct, 'o'); run(['pcdesk'], lo + 1.4, lo + 3.2, 1.8, vt - 5.4, 'r'); side(['atm', 'atm', 'plant', 'notice'], 2, vt - 6, 1.7, 1); side(['sofa', 'plant', 'water'], 2.6, vt - 5, 2.3, 0); run(['seat'], -2, 2.1, 2, 5.6, 'i')
        run(['safe'], lo + 1.2, hi - 1, 1.7, dep - .9, 'o'); run(['cashp', 'goldbar'], lo + 2, hi - 1.8, 2.1, vt + 3, 'o'); LM['rooms'].append((name, '金庫', 0, *P_((lo + hi) / 2, vt + 3.4).tolist(), (hi - lo) / 2, 2.4, al, y0, fh, 1)); q = P_(0, vt + 2.6); ex['v'] = [round(float(q[0]), 2), round(float(q[1]), 2)]; q = P_(0, vt + .6); ex['d'] = [round(float(q[0]), 2), round(float(q[1]), 2)]; ct -= 1.4
    elif kind == 'police':
        cs, ct = 0, 5.2; ks_, kt = 0, 6.6; run(['reception'], 0, .1, 2, ct + .2, 'o'); side(['notice', 'bench', 'bench', 'locker'], 2, dep - 5, 2.1, 1); side(['notice', 'vending', 'riflerack', 'locker'], 2, dep - 5, 2.1, 0)
        for t in np.arange(8.6, dep - 4.4, 2.6): run(['pcdesk'], lo + 2.8, hi - 2.6, 2.6, t, 'o', 2)
        A_, T_ = (X + .5 - m[0]) * d[0] + (Z + .5 - m[1]) * d[1], -((X + .5 - m[0]) * n[0] + (Z + .5 - m[1]) * n[1]); w_ = (T_ >= dep - 4) & (T_ < dep - 2.7) & (np.abs(A_) > 1.3)
        for s in np.arange(lo + 1, hi, 1.9): put('bars', s, dep - 3.4, 'o', .5) if abs(s) > 1.2 else None
        run(['cellbed'], lo + 2, hi - 1.6, 3, dep - 1.3, 'o'); q = P_(lo + 2.4, dep - 2.2); ex['cell'] = [round(float(q[0]), 2), round(float(q[1]), 2)]; ct -= 1.6
    elif kind == 'cloth':
        run(['wardrobe', 'uniform', 'shoes'], lo + 1.4, hi - 1.2, 1.7, dep - .9, 'o'); side(['uniform', 'shoes', 'wardrobe'], 2.2, dep - 2.6, 1.7, 1); side(['mirror', 'wardrobe', 'shoes'], 2.2, dep - 4.4, 1.7, 0); cs, ct = hi - 2.2, dep - 3.2; ks_, kt = cs, ct + 1.3; put('cashier', cs, ct, 'o'); put('rug', 0, dep * .5, 'o'); put('sofa', lo + 3.2, dep * .5, 'r'); ct -= 1.4
    elif kind == 'food':
        cs, ct = 0, dep - 3; ks_, kt = 0, dep - 1.9; run(['foodbar'], -1.6 if hi > 3 else 0, 1.7, 3.2, ct, 'o'); run(['kitchen', 'fridge', 'kitchen'], lo + 1.3, hi - 1, 1.8, dep - .8, 'o', .9); put('tv', lo + .8, 2.6, 'r'); put('drinks', hi - .9, 2.4, 'l'); ct -= 1.5
        for t in np.arange(4.6, dep - 4.6, 2.5): run(['table'], lo + 1.9, hi - 1.6, 2.7, t, 'o', 2.2)
    elif kind == 'house':
        cs, ct = 0, 3.2; ks_, kt = 0, -1; put('sofa', lo + 1.1, 4.4, 'r'); put('rug', lo + 2.8, 4.4, 'r'); put('tvwall', hi - .3, 4.4, 'l'); put('plant', hi - .9, 2.2, 'l'); put('dbed', lo + 1.8, dep - 1.6, 'o'); put('wardrobe', lo + 4.2, dep - .9, 'o'); put('kitchen', hi - 1.6, dep - .8, 'o'); put('fridge', hi - 3.4, dep - .8, 'o'); put('table', hi - 2.4, dep - 3.6, 'o'); put('bookwall', lo + .6, 7, 'r'); put('safe', lo + 6, dep - .9, 'o'); put('flamp', lo + .9, 2.4, 'r'); put('riflerack', hi - .8, 6.8, 'l')
    elif kind == 'pawn':
        cs, ct = 0, dep - 3.6; ks_, kt = 0, dep - 1.9; run(['counter'], -1.9, 2, 1.9, ct, 'o'); run(['safe', 'shelf'], lo + 1.2, hi - 1, 1.7, dep - .8, 'o'); side(['trophy', 'shelf', 'piano', 'clock'], 2.2, dep - 4.4, 1.8, 1); side(['shelf', 'tv', 'trophy'], 2.2, dep - 4.4, 1.8, 0); ct -= 1.4
    elif kind in ('flat', 'cafe', 'salon', 'clinic', 'net', 'gym', 'office', 'works', 'shrine', 'school'):
        mid = (lo + hi) / 2
        if kind == 'flat':
            j = int(m[0] * 7 + m[1]) % 3; cs, ct = 0, 3.2; ks_, kt = 0, -1; put('sofa' if j else 'sofaset', lo + (1.1 if j else 2.6), 4.4, 'r'); put('tvwall', hi - .3, 4.4, 'l'); put('plant', hi - .9, 2.2, 'l'); put('shoes', lo + .7, 2.0, 'r'); put('dbed', lo + 1.8, dep - 1.6, 'o'); put('wardrobe', lo + 4.2, dep - .9, 'o'); put('kitchen', hi - 1.6, dep - .8, 'o'); put('fridge', hi - 3.4, dep - .8, 'o'); put('table', hi - 2.4, dep - 3.6, 'o'); put(('bookwall', 'shrine', 'piano')[j], lo + .7, 7, 'r'); put('washer', hi - .8, 6.6, 'l'); put('desk', hi - 1, 8.6, 'l'); put('flamp', lo + .9, 2.9, 'r'); put('fan', hi - .8, 5.4, 'l')
        elif kind == 'cafe':
            cs, ct = 0, dep - 3; ks_, kt = 0, dep - 1.8; put('counterS', 0, ct, 'o'); run(['fridge', 'shelf', 'cakes'], lo + 1.2, hi - 1, 1.7, dep - .8, 'o'); side(['sofa', 'bookwall', 'plant'], 2.6, dep - 4.6, 2.3, 1); side(['picture', 'poster', 'flamp'], 2.4, dep - 4.6, 1.9, 0, .5); ct -= 1.5
            for t in np.arange(4.4, dep - 4.6, 2.4): run(['table', 'coffee'], lo + 2.6, hi - 1.6, 2.5, t, 'o', 2)
        elif kind == 'salon':
            cs, ct = 0, 4.6; ks_, kt = 0, 6.; put('cashier', 0, 4.8, 'o'); side(['salon'], 3, dep - 1.6, 2.1, 1); side(['salon', 'salon', 'sink'], 3, dep - 1.6, 2.1, 0); run(['sofa', 'shelf', 'plant'], lo + 2, hi - 1.6, 2.4, dep - 1, 'o'); ct -= 1.4
        elif kind == 'clinic':
            cs, ct = 0, 5.6; ks_, kt = 0, 7.; put('reception', 0, 5.8, 'o'); side(['bench', 'water', 'bench', 'cabinet'], 2.4, dep - 4, 2.1, 1); side(['notice', 'bench', 'bookwall', 'cabinet'], 2.4, dep - 4, 2.1, 0); run(['dental' if '牙' in name else 'medbed', 'instr'], lo + 2, hi - 1.4, 2.7, dep - 1.8, 'o'); ct -= 1.6
        elif kind == 'net':
            cs, ct = hi - 2.6, 3.4; ks_, kt = hi - 1.4, 3.4; put('cashier', cs, ct, 'l'); put('drinks', lo + .9, 2.4, 'r'); put('vending', lo + .9, 4, 'r'); run(['neon'], lo + 1.8, hi - 1.6, 3.4, dep - .4, 'o'); cs -= 1.4
            for t in np.arange(6., dep - 1.4, 2.5): run(['pcgame'], lo + 1.4, hi - 1, 1.6, t, 'i' if int(t * 2) % 2 else 'o', 1.5)
        elif kind == 'gym':
            cs, ct = 0, 3.8; ks_, kt = 0, 5.2; put('reception', 0, 4.0, 'o'); side(['treadmill', 'treadmill', 'spinbike'], 3, dep - 2, 2.1, 1); side(['weights', 'mirror', 'lbench'], 3, dep - 2, 2.1, 0); ct -= 1.5; run(['ring' if dep > 17 and hi - lo > 11 and '拳' in name else 'gymrk'], 0 if '拳' in name else lo + 3.4, .1 if '拳' in name else hi - 3, 3.4, dep - 5.2, 'o', 2); run(['gymrk', 'locker'], lo + 3.4, hi - 2.8, 2.9, 8., 'o', 2)
        elif kind == 'office':
            cs, ct = 0, 4.; ks_, kt = 0, 5.6; put('reception', 0, 4.4, 'o'); side(['sofa', 'cabinet', 'copier', 'cabinet'], 2.6, dep - 2, 2, 1); side(['water', 'cabinet', 'shelf', 'plant'], 2.6, dep - 2, 2, 0); run(['flags', 'desk', 'safe'], -2.4, 2.6, 2.4, dep - 1.4, 'o'); ct -= 1.5
            for t in np.arange(7.6, dep - 3, 2.7): run(['pcdesk'], lo + 2.8, hi - 2.4, 2.5, t, 'o', 2)
        elif kind == 'works':
            cs, ct = 0, dep * .5; ks_, kt = 1.6, dep * .5; side(['workb', 'steelp', 'toolcart', 'barrel'], 2.6, dep - 1.6, 2.1, 1); side(['weldr', 'panel', 'workb', 'genset'], 2.6, dep - 1.6, 2.2, 0); run(['steelp', 'shelf', 'crate'], lo + 1.8, hi - 1.4, 2.2, dep - 1, 'o')
            for t in np.arange(5.4, dep - 3, 3.2): run(['lathe'], lo + 3.6, hi - 3, 3.2, t, 'r', 2.4)
        elif kind == 'shrine':
            cs, ct = 0, dep - 4.2; ks_, kt = hi - 1.8, 3.4; put('shrine', 0, dep - 1.4, 'o'); put('table', 0, dep - 3.2, 'o'); side(['bench', 'cabinet', 'plant'], 2.6, dep - 2.6, 2.2, 1); side(['notice', 'bench', 'shelf'], 2.6, dep - 2.6, 2.2, 0); [put('flamp', s_, dep - 1.2, 'o') for s_ in (-2.2, 2.2)]
        else:
            cs, ct = 0, dep - 2.6; ks_, kt = 1.4, dep - 1.7; put('board', 0, dep - .5, 'o'); put('podium', -1.6, dep - 2, 'o'); side(['bookwall', 'notice', 'aircon'], 2.6, dep - 3, 2.2, 1, .6); side(['shelf', 'poster', 'water'], 2.6, dep - 3, 2.2, 0, .6)
            for t in np.arange(3.6, dep - 4, 1.9): run(['desk'], lo + 2, hi - 1.6, 1.9, t, 'i', 1.5)
    elif kind == 'club':
        cs, ct = hi - 2.6, dep * .5; ks_, kt = hi - 1.2, dep * .5; put('dj', 0, dep - 1.8, 'o'); put('dancefl', 0, dep * .55, 'o', 0); [put('barctr', hi - 2, t, 'l') for t in np.arange(dep * .3, dep * .8, 2.4)]; side(['sofa', 'coffee'], 3, dep - 2.4, 2.2, 1); run(['neon'], lo + 1.6, hi - 1.6, 3.2, dep - .5, 'o'); put('screen', lo + 2, dep - 1, 'o'); cs -= 1
    else:
        run(['arcade'], lo + 1.2, hi - 1, 1.3, dep - .9, 'o'); side(['arcade'], 2.4, dep - 2.4, 1.3, 1); side(['drinks', 'vending', 'arcade', 'arcade'], 2.4, dep - 2.4, 1.5, 0); cs, ct = 0, dep * .5
        for t in np.arange(5.6, dep - 3, 3): run(['pooltbl'], -.5, .6, 4, t, 'r', 2)
        ks_, kt = hi - 2.2, 3.4
    # the doorway; a garage gets one wide enough to drive through
    hw_, dh = (2.7, 4) if kind == 'garage' else (1.4, 3)
    for q in np.arange(-hw_, hw_ + .01, .3):
        for w_ in np.arange(-1.7, .95, .35):
            t = m + d * q + n * w_; x, z = int(t[0]), int(t[1])
            if mm[z - z0, x - x0]: V[z, x, y0:y0 + dh] = ID['indoor']
    if kind != 'garage': LM['doors'].append((m[0] - n[0] * .3, m[1] - n[1] * .3, y0, ao, 0, 3.0))
    c = p.representative_point(); LM['rooms'].append((name, ROOMN[kind], 0, *P_((lo + hi) / 2, dep / 2).tolist(), (hi - lo) / 2, dep / 2, al, y0, fh, 1)); LM['halls'].append((name, float(c.x), float(c.y), y0, 1))
    if kt > 0 and not deep.buffer(.6).contains(Point(P_(ks_, kt))): kt = ct + 1.2
    q, r_, o_ = P_(cs, max(1.6, ct)), P_(ks_, kt), m + n * 3.2; r2 = lambda v: [round(float(v[0]), 2), round(float(v[1]), 2)]
    SHOPS.append(dict(k=kind, n=name, y=y0, c=r2(q), q=r2(r_) if kt > 0 else None, o=r2(o_), a=round(math.atan2(n[0], -n[1]), 3), dep=round(float(dep), 1), wd=round(float(hi - lo), 1), **ex))
    h2 = 1.15; wd = min(l * .92, len(name.split(' ')[0]) * h2 * 1.25 + .6); SHOPSIGN.append((name.split(' ')[0], m + n * .32, y0 + (4.35 if kind == 'garage' else 3.35), math.degrees(math.atan2(n[0], n[1])), wd, h2, _r[2], _r[3])); return base, h
pick_shops()

# ---- mapped street furniture: bus stops, bicycle docks, benches, hydrants, post boxes, toilets, drinking fountains
def street():
    solid_ = road | water | deck | tun | cut | over; bl = ras([b['p'] for b in B]); free = ~solid_ & ~bl & ~nd.binary_dilation(rbM, iterations=1); dr = nd.distance_transform_edt(~road); n_ = collections.Counter(); seen = {}
    KN = dict(bus_stop=('st_bus', 2.6, 14, 1), bicycle_rental=('st_bike', 5, 20, 1), bench=('st_bench', 1.2, 4, 0), fire_hydrant=('st_hyd', .5, 6, 1), post_box=('st_post', .6, 8, 1), drinking_water=('st_tap', .6, 6, 0), toilets=('st_wc', 3, 16, 1), charging_station=('st_ev', .8, 6, 1), information=('st_info', .8, 8, 0), vending_machine=('st_vend', .8, 6, 1), atm=None)
    for r in inf:
        k = KN.get(r['class'])
        if not k: continue
        q = r['g'].representative_point(); x, z = q.x, q.y
        if not (8 < x < W - 8 and 8 < z < D - 8) or any(math.hypot(x - a, z - b_) < k[2] for a, b_ in seen.get(k[0], [])): continue
        R0 = 9; xi, zi = int(x), int(z); y_, x_ = np.mgrid[max(3, zi - R0):min(D - 3, zi + R0 + 1), max(3, xi - R0):min(W - 3, xi + R0 + 1)]; need = nd.minimum_filter(free[y_[0, 0]:y_[-1, 0] + 1, x_[0, 0]:x_[0, -1] + 1], size=3 if k[1] > 1 else 1); cost = np.hypot(x_ + .5 - x, y_ + .5 - z) + (np.abs(dr[y_, x_] - 2.2) * .8 if k[3] else 0); cost[~need] = 1e9
        i = np.unravel_index(np.argmin(cost), cost.shape)
        if cost[i] > 1e8: continue
        X, Z = float(x_[i]) + .5, float(y_[i]) + .5; w_ = 8; s_ = road[int(Z) - w_:int(Z) + w_ + 1, int(X) - w_:int(X) + w_ + 1]; zz, xx = np.nonzero(s_); a = 0.
        if len(zz): j = np.argmin((zz - w_) ** 2 + (xx - w_) ** 2); a = math.atan2(xx[j] - w_, -(zz[j] - w_))
        seen.setdefault(k[0], []).append((x, z)); model(k[0], X, Z, None, a, 1., {'st_bus': (.8, 3), 'st_bike': (.8, 1), 'st_wc': (2, 3), 'st_vend': (.6, 2), 'st_ev': (.5, 2)}.get(k[0])); n_[k[0]] += 1
    say('street furniture', dict(n_))
# ---- night markets on open paving: two rows of stalls along a lane
MARKET = dict(z1=[('港邊夜市', 3090, 1290, 9), ('旗津海產街夜市', 700, 1560, 7)], z2=[('前鎮夜市', 3250, 760, 8)], z3=[('草衙夜市', 3500, 1000, 8)])
def markets():
    bl = ras([b['p'].buffer(.8) for b in B]); ok = ~(road | water | deck | tun | cut | over | rbM) & ~bl & (np.abs(slope) < .35); LM['points']['market'] = []
    for name, ax, az, n in MARKET.get(ZID, []):
        best = None; L_ = n * 4.4 + 2
        for a in np.arange(0, math.pi, math.pi / 12):
            u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); s, t = np.meshgrid(np.arange(-L_ / 2, L_ / 2 + .1, 2.), np.arange(-6.5, 6.6, 2.)); dx, dz = s * u[0] + t * v[0], s * u[1] + t * v[1]
            for x in range(max(30, ax - 520), min(W - 30, ax + 521), 8):
                for z in range(max(30, az - 520), min(D - 30, az + 521), 8):
                    dd = math.hypot(x - ax, z - az)
                    if best and dd > best[0] or not ok[z, x]: continue
                    q = ok[np.clip((z + dz).astype(int), 0, D - 1), np.clip((x + dx).astype(int), 0, W - 1)]
                    if q.mean() > .985: best = (dd, x, z, a)
        if not best: say('no room for', name); continue
        _, x, z, a = best; u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, z]) + .5; q = Polygon([c + u * L_ / 2 + v * 7, c - u * L_ / 2 + v * 7, c - u * L_ / 2 - v * 7, c + u * L_ / 2 - v * 7]); mk = ras(q) & ok; S[mk] = ID['paver']; NOTREE[mk] = 1; ST = []
        for i in range(n):
            for s_ in (-1, 1):
                t = c + u * (i - (n - 1) / 2) * 4.4 + v * s_ * 4.6; k = (i * 2 + (s_ > 0)) % 8; f = -v * s_; model(f'stall{k}', t[0], t[1], None, math.atan2(f[0], -f[1]), 1., (1.5, 3)); ST.append([round(float(t[0] + f[0] * 2), 2), round(float(t[1] + f[1] * 2), 2), k])
        for s_ in (-1, 1): t = c + u * s_ * (L_ / 2 + .6); model('mkgate', t[0], t[1], None, math.atan2(u[0] * s_, -u[1] * s_), 1.)
        LM['points']['market'].append(dict(n=name, x=float(c[0]), z=float(c[1]), a=round(float(a), 3), L=L_, s=ST)); say('market', name, x, z, round(best[0]))
