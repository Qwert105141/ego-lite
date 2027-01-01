# executed inside landmarks.py: the invented naval base. Nothing here copies a real installation: the ground, the plan and every room are made up for the game.
NB = {'spots': [], 'racks': [], 'silos': [], 'pads': [], 'props': []}; LM['base'] = NB
_E3 = np.ones((3, 3))
def spot_(kind, x, y, z, label, r=2.2): NB['spots'].append([kind, round(float(x), 2), round(float(y), 2), round(float(z), 2), label, r])
def prism(p, y0, h, wall, win='win_dark', typ=0, per=4., ww=2.6, fh=4., wy=(1, 2.8), bw_=None, bh=0, skip=.8, roof='roof_gray', solid='concrete'):
    """like building(), at any height and also over water"""
    m, sub, x0, z0 = cellmask(p); rim = m & ~nd.binary_erosion(m, structure=_E3); E_ = edges(p); f0 = len(FAC); wi, wn, bi = ID[wall], ID[win], ID[bw_ or wall]
    for a, b in E_: FAC.append([a[0], a[1], b[0], b[1], y0, h, typ if np.hypot(*(b - a)) > 2.4 else 0, wi, wn, bi, per, ww, fh, wy[0], wy[1], bh, skip, 1])
    z, x = np.nonzero(m); V[z + z0, x + x0, y0:y0 + h] = ID[solid]; V[z + z0, x + x0, y0 + h - 1] = ID[roof]
    zr, xr = np.nonzero(rim); P = np.c_[xr + x0 + .5, zr + z0 + .5]; best = np.full(len(P), 1e9); w_ = np.zeros(len(P), int)
    for i, (a, b) in enumerate(E_):
        d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = np.hypot(*(P - a - t[:, None] * d).T); k = q < best - 1e-6; best[k] = q[k]; w_[k] = i
    for j in range(len(zr)):
        zz, xx = zr[j] + z0, xr[j] + x0; V[zz, xx, y0:y0 + h - 1] = wi
        if bh: V[zz, xx, y0:y0 + int(bh)] = bi
        if EID[zz, xx] == 0: EID[zz, xx] = f0 + w_[j] + 1
    return m, sub, x0, z0
# ---- furnishing by use. Each rule: ('wall', kind, sides, step[, inset]) along the walls, ('grid', kind, dx, dz, turn) over the floor, ('one', kind, u, v, turn) at a fraction of the room
PI_ = math.pi
FIT = {
 'office': [('wall', 'cabinet', 'n', 2.4), ('grid', 'pcdesk', 3.2, 2.4, 0), ('wall', 'notice', 'e', 5, .02), ('one', 'plant', .06, .92, 0), ('one', 'water', .94, .92, PI_)],
 'chief': [('wall', 'bookwall', 'w', 3.3), ('one', 'desk', .62, .5, PI_), ('one', 'sofa', .3, .84, -PI_ / 2), ('one', 'coffee', .3, .62, 0), ('wall', 'picture', 'e', 3, .02), ('one', 'plant', .92, .1, PI_), ('one', 'rug', .4, .6, 0)],
 'ops': [('wall', 'tvwall', 'n', 1.4, .02), ('grid', 'console', 2.6, 3.0, -PI_ / 2), ('wall', 'server', 'e', 1.0), ('one', 'holo', .5, .3, 0)],
 'radar': [('wall', 'screenL', 'n', 3.2, .02), ('grid', 'console', 2.6, 2.8, -PI_ / 2), ('wall', 'panel', 'w', 2.3)],
 'brief': [('one', 'podium', .5, .1, PI_ / 2), ('wall', 'board', 'n', 9, .02), ('grid', 'seat', 1.3, 1.5, -PI_ / 2)],
 'meet': [('one', 'meet', .5, .5, 0), ('wall', 'tvwall', 'n', 2.4, .02), ('one', 'plant', .07, .1, 0), ('wall', 'cabinet', 's', 4)],
 'lobby': [('one', 'reception', .5, .22, PI_ / 2), ('wall', 'sofa', 'ew', 2.6), ('one', 'plant', .07, .08, 0), ('one', 'plant', .93, .08, PI_), ('wall', 'picture', 'n', 4, .02)],
 'bunk': [('wall', 'bunk', 'ns', 2.3, 1.08), ('wall', 'locker', 'e', 1.1), ('one', 'table', .5, .5, 0)],
 'mess': [('wall', 'foodbar', 'n', 3.3, .9), ('grid', 'table', 3.4, 3.2, 0), ('wall', 'drinks', 'e', 2.8), ('wall', 'bins', 's', 6)],
 'kitchen': [('wall', 'kitchen', 'nw', 2.7), ('wall', 'fridge', 'e', .9), ('one', 'workb', .5, .55, 0)],
 'gym': [('wall', 'treadmill', 'n', 1.4, 1.1), ('wall', 'weights', 's', 2.1, 1.0), ('wall', 'mirror', 'e', 1.7, .02), ('grid', 'lbench', 4, 3, 0), ('wall', 'spinbike', 'w', 1.2, .7)],
 'wash': [('wall', 'sink', 'n', 2.0), ('wall', 'shower', 's', 1.15, .55), ('wall', 'toilet', 'w', 1.15, .8)],
 'med': [('wall', 'medbed', 'n', 2.6, 1.1), ('wall', 'cabinet', 's', 2.2), ('one', 'desk', .85, .6, PI_), ('one', 'instr', .1, .85, 0)],
 'store': [('grid', 'shelf', 1.9, 3.0, 0), ('one', 'bookcart', .9, .9, 0)],
 'crates': [('grid', 'crate', 2.0, 1.9, 0), ('wall', 'ammo', 'ns', 1.7)],
 'servers': [('grid', 'server', 1.9, .8, 0), ('wall', 'panel', 'n', 2.4)],
 'rifles': [('wall', 'gunrack', 'nsew', 2.6, .3), ('grid', 'gstand', 2.6, 2.7, 0)],
 'missiles': [('grid', 'missile', 6.2, 2.4, 0), ('wall', 'toolcart', 'w', 3)],
 'torps': [('grid', 'torpedo', 7.2, 2.2, 0), ('wall', 'workb', 'n', 3.4)],
 'bombs': [('grid', 'bombs', 3.4, 2.6, 0), ('wall', 'panel', 'e', 3.4)],
 'shop': [('wall', 'workb', 'n', 2.6), ('wall', 'toolcart', 's', 2.4), ('grid', 'engine', 4.4, 3.6, 0), ('wall', 'panel', 'e', 2.6)],
 'power': [('grid', 'trafo', 2.8, 2.8, 0), ('wall', 'panel', 'n', 2.3)],
 'cells': [('wall', 'bed', 'n', 3.6, 1.05), ('one', 'toilet', .92, .8, PI_)],
 'launch': [('wall', 'tvwall', 'n', 1.4, .02), ('grid', 'launchc', 2.8, 3.2, -PI_ / 2), ('wall', 'server', 'e', 1.0), ('wall', 'panel', 'w', 2.4)],
 'range': [('wall', 'crate', 's', 3)], 'hall': [], 'pass': [], 'locker': [('wall', 'locker', 'ns', 1.0), ('wall', 'clothes', 'e', 1.9), ('wall', 'mirror', 'w', 2, .02), ('grid', 'lbench', 3.6, 2.8, 0)],
 'lounge': [('wall', 'sofa', 'w', 2.4), ('one', 'tv', .92, .5, PI_), ('one', 'pool', .55, .5, 0), ('wall', 'arcade', 'n', 1.3), ('one', 'plant', .08, .92, 0)],
'cold': [('wall', 'fridge', 'nsew', .9), ('grid', 'shelf', 2.4, 2.4, 0)], 'honor': [('wall', 'bookwall', 'w', 3.3), ('grid', 'pedestal', 2.6, 2.6, 0), ('wall', 'picture', 'ns', 3, .02), ('one', 'sculpt', .5, .5, 0), ('one', 'rug', .5, .5, 0)],
 'chapel': [('grid', 'bench', 1.9, 2.4, -PI_ / 2)], 'class': [('wall', 'board', 'n', 9, .02), ('grid', 'desk', 1.9, 1.6, -PI_ / 2)] }
def furnish(kind, a0, b0, a1, b1, yb, holes=(), fh=4):
    """fills one axis-parallel room; holes are the door middles to be kept clear"""
    used = []; put_ = lambda k, x, z, a, r=.6: (used.append((x, z, r)), LM['furn'].append((k, yb, x, z, a % (2 * PI_))))
    clear = lambda x, z, r: a0 + .3 <= x <= a1 - .3 and b0 + .3 <= z <= b1 - .3 and all(math.hypot(x - h[0], z - h[1]) > 1.5 + r * .6 for h in holes) and all(math.hypot(x - q[0], z - q[1]) > max(r, q[2]) for q in used)
    big = {'missile': 2.3, 'torpedo': 2.3, 'meet': 2.2, 'pool': 1.5, 'foodbar': 1.5, 'holo': 1.4, 'medbed': 1.1, 'engine': 1.3, 'kitchen': 1.25, 'reception': 1.5}
    for rule in FIT.get(kind, []):
        t, k = rule[:2]; r = big.get(k, .9)
        if t == 'one': 
            x, z = a0 + (a1 - a0) * rule[2], b0 + (b1 - b0) * rule[3]
            if clear(x, z, .3): put_(k, x, z, rule[4], r)
        elif t == 'wall':
            st, ins = rule[3], rule[4] if len(rule) > 4 else .45
            for s in rule[2]:
                L = (a1 - a0) if s in 'ns' else (b1 - b0); n = int((L - .9) // st); o = (L - (n - 1) * st) / 2 if n else 0
                for i in range(n):
                    q = o + i * st; x, z, a = {'n': (a0 + q, b0 + ins, PI_ / 2), 's': (a0 + q, b1 - ins, -PI_ / 2), 'w': (a0 + ins, b0 + q, 0), 'e': (a1 - ins, b0 + q, PI_)}[s]
                    flat_ = ins < .1
                    if all(math.hypot(x - h[0], z - h[1]) > 1.35 + st * .35 for h in holes) and (flat_ or all(math.hypot(x - q_[0], z - q_[1]) > min(st, max(.75, q_[2])) * .98 for q_ in used)):
                        LM['furn'].append((k, yb, x, z, a % (2 * PI_)))
                        if not flat_: used.append((x, z, st * .5))
        elif t == 'grid':
            dx, dz, a = rule[2:5]; nx, nz = int((a1 - a0 - 2.6) // dx) + 1, int((b1 - b0 - 2.8) // dz) + 1
            for i in range(nx):
                for j in range(nz):
                    x, z = (a0 + a1) / 2 + (i - (nx - 1) / 2) * dx, (b0 + b1) / 2 + (j - (nz - 1) / 2) * dz
                    if all(math.hypot(x - h[0], z - h[1]) > 1.7 for h in holes) and all(math.hypot(x - q[0], z - q[1]) > q[2] + .55 for q in used): LM['furn'].append((k, yb, x, z, a % (2 * PI_)))
def rooms_(name, x0, z0, x1, z1, y0, fh, plan, wall='wall_in', deck_=False):
    """interior of a box: solid partitions, then rooms, openings, doors and furniture. plan: floors of (rooms, openings), all in cells from the inner corner"""
    X0, Z0, X1, Z1 = x0 + 1, z0 + 1, x1 - 1, z1 - 1
    for k, (R_, O_) in enumerate(plan):
        yb = y0 + k * fh; V[Z0:Z1, X0:X1, yb:yb + fh - 1] = ID[wall]; zz, xx = np.mgrid[Z0:Z1, X0:X1]; V[Z0:Z1, X0:X1, yb + fh - 1] = np.where((xx % 5 == 2) & (zz % 5 < 2), ID['ceil_light'], ID['wall_in']); holes = []
        for a, b, d, *w in O_:      # d: x or z is the run of the wall; capitals are wide open passages
            w = w[0] if w else 2; c = (X0 + a + w / 2, Z0 + b + .5) if d in 'xX' else (X0 + a + .5, Z0 + b + w / 2); holes.append(c)
        for nm, a0, b0, a1, b1, fl, kind in R_:
            xa, za, xb, zb = X0 + a0, Z0 + b0, X0 + a1, Z0 + b1; V[za:zb, xa:xb, yb:yb + fh - 1] = ID['indoor']
            if k or deck_: V[za:zb, xa:xb, yb - 1] = np.where(V[za:zb, xa:xb, yb - 1] == ID['ceil_light'], ID['ceil_light'], ID[fl])
            else: S[za:zb, xa:xb] = ID[fl]
            LM['rooms'].append((name, nm, 0, (xa + xb) / 2, (za + zb) / 2, (xb - xa) / 2, (zb - za) / 2, 0, yb, fh, k + 1)); furnish(kind, xa, za, xb, zb, yb, holes, fh)
        for (a, b, d, *w), c in zip(O_, holes):
            w = w[0] if w else 2; xa, za = X0 + a, Z0 + b
            if d in 'xX': V[za, xa:xa + w, yb:yb + (fh - 1 if d == 'X' else 2)] = ID['indoor']
            else: V[za:za + w, xa, yb:yb + (fh - 1 if d == 'Z' else 2)] = ID['indoor']
            if d in 'xz': LM['doors'].append((c[0], c[1], yb, PI_ / 2 if d == 'x' else 0., 1, 2.1))
            if not k and not deck_: S[int(c[1]), int(c[0]) - (d in 'xX'):int(c[0]) + 1] = ID['floor_terrazzo']
def entry(x, z, nx, nz, y):
    """glass sliding door through an outer wall; x, z is the wall line and n points out"""
    for q in (-1, 0, 1):
        for w_ in (-1.5, -.5, .5):
            a, b = x - nz * q + nx * w_, z + nx * q + nz * w_
            if BID[int(b), int(a)] or V[int(b), int(a), y]: V[int(b), int(a), y:y + 3] = ID['indoor']
    LM['doors'].append((x - nx * .3, z - nz * .3, y, math.atan2(nz, nx), 0, 3.0))
def gate_(x0, x1, z0, z1, y0, h): V[z0:z1, x0:x1, y0:y0 + h] = ID['indoor']      # a wide opening for vehicles
def lift_(name, x, z, a, y0, fh, n):
    LM['lifts'].append([name, x, z, a, y0, fh, n])
    if n > 0:
        for k in range(n): LM['furn'].append(('lift', y0 + k * fh, x - math.cos(a) * .95, z - math.sin(a) * .95, a))
def block(name, x0, z0, x1, z1, fh, plan, wall='wall_gray', win='win_dark', roof='roof_gray', per=4., ww=2.6, wy=(1, 2.6), bw_='granite_dk', typ=1, extra=2):
    h = len(plan) * fh + extra; base = building(box(x0, z0, x1, z1), h, wall, win, base=0, roof=roof, per=per, ww=ww, fh=fh, wy=wy, bw_=bw_, bh=1, skip=1.2, typ=typ); rooms_(name, x0, z0, x1, z1, 8, fh, plan); named[name] = [((x0 + x1) / 2, (z0 + z1) / 2, 8, h, box(x0, z0, x1, z1))]; return 8 + h
def fence(pts, y=8, h=3, gaps=()):
    """post and wire: two rows of railing on a low wall"""
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(xb - xa, zb - za)
        for s in np.arange(0, L + .01, .5):
            x, z = int(xa + (xb - xa) * s / L), int(za + (zb - za) * s / L)
            if any(a <= x <= c and b <= z <= d for a, b, c, d in gaps) or not (0 < x < W and 0 < z < D) or water[z, x] or BID[z, x]: continue
            V[z, x, y] = ID['concrete']; V[z, x, y + 1:y + h] = ID['rail']
def watch(x, z, y=8):      # corner post: legs, cabin, search light
    for a in (0, 4):
        for c in (0, 4): V_(x + a, x + a + 1, z + c, z + c + 1, y, y + 8, 'steel_dark')
    V_(x - 1, x + 6, z - 1, z + 6, y + 8, y + 9, 'steel_dark'); V_(x, x + 5, z, z + 5, y + 9, y + 12, 'win_teal'); V_(x + 1, x + 4, z + 1, z + 4, y + 9, y + 12, 'indoor'); V_(x - 1, x + 6, z - 1, z + 6, y + 12, y + 13, 'roof_metal'); V_(x + 2, x + 3, z + 4, z + 5, y + 9, y + 11, 'indoor')
    LM['lifts'].append(['崗塔', x + 2.5, z + 2.5, 0., y, 9, -2]); V[z + 2, x + 2, y + 8] = ID['steel_dark']
def yard():
    """parade ground, roads, pads and paint of the eastern yard"""
    S[13:58, 1308:1392] = ID['paver']; S[56:64, 1290:1500] = ID['asphalt']; S[64:146, 1366:1374] = ID['asphalt']; S[14:56, 1396:1536] = ID['apron']
    for x in range(1306, 1500, 12): S[59:61, x:x + 5] = ID['asphalt_y']
    for cx in (1412, 1440, 1468):      # helipads
        zz, xx = np.mgrid[20:48, cx - 14:cx + 14]; r = np.hypot(xx + .5 - cx, zz + .5 - 34); S[20:48, cx - 14:cx + 14] = np.where((r < 12.4) & (r > 11.2), ID['line_white'], np.where(r < 11.2, ID['asphalt'], S[20:48, cx - 14:cx + 14])); S[29:40, cx - 4:cx - 2] = S[29:40, cx + 2:cx + 4] = ID['line_white']; S[33:36, cx - 4:cx + 4] = ID['line_white']; spot_('air', cx, 8, 34, '直升機坪：選一架飛機', 9)
    V[12:151, 1303:1308, 8] = np.where(V[12:151, 1303:1308, 8] == ID['rail'], 0, V[12:151, 1303:1308, 8])
    fence([(1307, 13), (1307, 149)], gaps=[(1300, 55, 1310, 65)]); fence([(1539, 14), (1539, 42)])
    for x, z in ((1311, 50), (1311, 66), (1531, 34)): watch(x, z)
    building(box(1300, 66, 1305, 71), 4, 'white', 'win_teal', base=0, roof='roof_blue', typ=2, per=2.4, ww=2.2, fh=3, wy=(.8, 2.6), parapet=0); V_(1302, 1303, 53, 55, 8, 10, 'steel_red')
    V_(1349, 1350, 19, 20, 8, 27, 'steel_white'); V_(1350, 1355, 19, 20, 23, 26, 'steel_blue'); V_(1346, 1353, 16, 23, 8, 9, 'granite'); spot_('info', 1349.5, 8, 26, '基地導覽', 3)
    for x in range(1316, 1386, 10): V_(x, x + 1, 46, 47, 8, 9, 'granite')
    for x, z in ((1316, 30), (1384, 30), (1396, 52), (1454, 52), (1500, 52), (1370, 100), (1370, 140), (1350, 58)): lamp(x, z, 7)
    # vehicle shelter along the parade ground
    for x in range(1318, 1390, 12): V_(x, x + 1, 40, 41, 8, 13, 'steel_dark'); V_(x, x + 1, 52, 53, 8, 13, 'steel_dark')
    V_(1316, 1392, 39, 54, 13, 14, 'roof_metal'); spot_('motor', 1354, 8, 46, '車場：叫一輛軍用車輛', 5)
def headquarters():
    # 48 x 24, four floors: lobby and briefing, offices, operations, command deck
    c = lambda n: (n, 0, 10, 46, 13, 'floor_terrazzo', 'pass')
    f1 = ([c('大廳走廊'), ('接待大廳', 16, 14, 31, 22, 'floor_terrazzo', 'lobby'), ('簡報室', 0, 0, 14, 9, 'floor_carpet', 'brief'), ('媒體室', 15, 0, 25, 9, 'floor_carpet', 'meet'), ('海圖室', 26, 0, 36, 9, 'floor_wood', 'class'), ('洗手間', 37, 0, 46, 9, 'wall_tile', 'wash'), ('勤務中心', 0, 14, 15, 22, 'floor_terrazzo', 'office'), ('總務室', 32, 14, 46, 22, 'floor_terrazzo', 'office')],
          [(6, 9, 'x'), (19, 9, 'x'), (30, 9, 'x'), (41, 9, 'x'), (6, 13, 'x'), (22, 13, 'X', 4), (38, 13, 'x')])
    f2 = ([c('走廊'), ('人事組', 0, 0, 14, 9, 'floor_carpet', 'office'), ('情報組', 15, 0, 29, 9, 'floor_carpet', 'office'), ('後勤組', 30, 0, 46, 9, 'floor_carpet', 'office'), ('通信中心', 0, 14, 15, 22, 'floor_terrazzo', 'servers'), ('會議室', 16, 14, 31, 22, 'floor_carpet', 'meet'), ('檔案室', 32, 14, 46, 22, 'floor_terrazzo', 'store')],
          [(6, 9, 'x'), (21, 9, 'x'), (37, 9, 'x'), (6, 13, 'x'), (22, 13, 'x'), (38, 13, 'x')])
    f3 = ([c('走廊'), ('聯合作戰中心', 0, 0, 30, 9, 'floor_carpet', 'ops'), ('雷達情報室', 31, 0, 46, 9, 'floor_carpet', 'radar'), ('資安機房', 0, 14, 15, 22, 'floor_terrazzo', 'servers'), ('值更室', 16, 14, 31, 22, 'floor_wood', 'bunk'), ('兵棋推演室', 32, 14, 46, 22, 'floor_carpet', 'meet')],
          [(13, 9, 'X', 3), (37, 9, 'x'), (6, 13, 'x'), (22, 13, 'x'), (38, 13, 'x')])
    f4 = ([c('走廊'), ('司令辦公室', 0, 0, 16, 9, 'floor_wood', 'chief'), ('副司令室', 17, 0, 30, 9, 'floor_wood', 'chief'), ('貴賓接待室', 31, 0, 46, 9, 'floor_carpet', 'lobby'), ('榮譽室', 0, 14, 15, 22, 'floor_wood', 'honor'), ('瞭望廳', 16, 14, 46, 22, 'floor_wood', 'lounge')],
          [(6, 9, 'x'), (22, 9, 'x'), (38, 9, 'x'), (6, 13, 'x'), (28, 13, 'X', 4)])
    top = block('基地司令部', 1316, 66, 1364, 90, 4, [f1, f2, f3, f4], 'white', 'win_blue', roof='roof_white', per=4, ww=3, wy=(.9, 2.9)); lift_('基地司令部', 1361.4, 78.5, PI_, 8, 4, 4)
    entry(1341, 90, 0, 1, 8); entry(1316, 78.5, -1, 0, 8); entry(1364, 78.5, 1, 0, 8) if 0 else None
    # radar mast on the roof: lattice, platform and a dome; the turning antenna is a model
    x, z = 1326, 74; 
    for a in (0, 5):
        for c_ in (0, 5): V_(x + a, x + a + 1, z + c_, z + c_ + 1, top - 1, top + 13, 'steel_white')
    for y in (top + 4, top + 9): V_(x, x + 6, z, z + 1, y, y + 1, 'steel_white'); V_(x, x + 6, z + 5, z + 6, y, y + 1, 'steel_white'); V_(x, x + 1, z, z + 6, y, y + 1, 'steel_white'); V_(x + 5, x + 6, z, z + 6, y, y + 1, 'steel_white')
    V_(x - 1, x + 7, z - 1, z + 7, top + 13, top + 14, 'steel_white'); NB['props'].append(['radar', x + 3, top + 14, z + 3, 0]); NB['props'].append(['dome', 1352, top - 1, 80, 0]); NB['props'].append(['dish', 1342, top - 1, 72, .6])
    spot_('console', 1331.6, 16, 72, '作戰中心：選擇打擊方式'); spot_('sea', 1355, 16, 71.5, '雷達情報：海上目標'); spot_('info', 1338, 8, 84, '服務台：基地導覽'); spot_('bed', 1340, 16, 84.5, '值更床位：休息'); spot_('stash', 1322, 20, 71, '司令保險箱')
def quarters():
    c = lambda n: (n, 0, 6, 46, 8, 'floor_terrazzo', 'pass')
    f1 = ([c('走廊'), ('中山室', 0, 9, 22, 14, 'floor_wood', 'lounge'), ('健身房', 23, 9, 46, 14, 'floor_gym', 'gym'), ('寢室 101', 0, 0, 11, 5, 'floor_wood', 'bunk'), ('寢室 102', 12, 0, 23, 5, 'floor_wood', 'bunk'), ('寢室 103', 24, 0, 35, 5, 'floor_wood', 'bunk'), ('浴廁', 36, 0, 46, 5, 'wall_tile', 'wash')], [(4, 5, 'x'), (16, 5, 'x'), (28, 5, 'x'), (40, 5, 'x'), (10, 8, 'X', 3), (33, 8, 'X', 3)])
    fn = lambda k: ([c('走廊'), *[(f'寢室 {k}0{i + 1}', i * 12, 0, min(46, i * 12 + 11), 5, 'floor_wood', 'bunk') for i in range(3)], ('浴廁', 36, 0, 46, 5, 'wall_tile', 'wash'), *[(f'寢室 {k}0{i + 4}', i * 12, 9, i * 12 + 11, 14, 'floor_wood', 'bunk') for i in range(3)], ('置物室', 36, 9, 46, 14, 'floor_terrazzo', 'locker')], [(4, 5, 'x'), (16, 5, 'x'), (28, 5, 'x'), (40, 5, 'x'), (4, 8, 'x'), (16, 8, 'x'), (28, 8, 'x'), (40, 8, 'x')])
    block('官兵宿舍', 1316, 96, 1364, 112, 4, [f1, fn(2), fn(3)], 'cream', 'win_dark', roof='roof_green', per=4, ww=2.2); lift_('官兵宿舍', 1361.4, 104, PI_, 8, 4, 3); entry(1316, 104, -1, 0, 8); spot_('bed', 1322, 8, 100, '床位：睡到早上或晚上'); spot_('wardrobe', 1356, 12, 109, '置物櫃：換裝'); spot_('gym', 1350, 8, 108.5, '健身房：鍛鍊體力')
    f1 = ([('餐廳', 0, 0, 30, 13, 'floor_terrazzo', 'mess'), ('廚房', 31, 0, 46, 8, 'wall_tile', 'kitchen'), ('冷藏庫', 31, 9, 46, 13, 'steel_white', 'cold'), ('走廊', 0, 14, 46, 16, 'floor_terrazzo', 'pass'), ('福利社', 0, 17, 14, 20, 'floor_terrazzo', 'konbini'), ('牢房', 15, 17, 30, 20, 'concrete', 'cells'), ('警衛室', 31, 17, 46, 20, 'floor_terrazzo', 'office')], [(12, 13, 'X', 4), (30, 3, 'z'), (38, 8, 'x'), (6, 16, 'x'), (22, 16, 'x'), (38, 16, 'x')])
    f2 = ([('診間', 0, 0, 14, 9, 'floor_terrazzo', 'med'), ('病房', 15, 0, 34, 9, 'floor_terrazzo', 'med'), ('手術室', 35, 0, 46, 9, 'wall_tile', 'med'), ('走廊', 0, 10, 46, 13, 'floor_terrazzo', 'pass'), ('藥局', 0, 14, 14, 20, 'floor_terrazzo', 'store'), ('禮堂', 15, 14, 34, 20, 'floor_wood', 'chapel'), ('洗手間', 35, 14, 46, 20, 'wall_tile', 'wash')], [(6, 9, 'x'), (23, 9, 'x'), (40, 9, 'x'), (6, 13, 'x'), (23, 13, 'X', 3), (40, 13, 'x')])
    block('餐廳與醫務所', 1316, 118, 1364, 140, 4, [f1, f2], 'stonebeige', 'win_dark', roof='roof_tin', per=4, ww=2.4); lift_('餐廳與醫務所', 1361.4, 134.4, PI_, 8, 4, 2); lift_ and entry(1316, 134, -1, 0, 8); spot_('food', 1331, 8, 121.6, '自助餐台：吃一頓'); spot_('med', 1324, 12, 123.5, '診間：治療'); spot_('shopf', 1323, 8, 137.5, '福利社')
def armoury():
    # 60 x 32: army, navy and air force halls on the ground floor, heavy ordnance and range above
    f1 = ([('中央走道', 0, 14, 58, 17, 'floor_terrazzo', 'pass'), ('陸軍武器庫', 0, 0, 19, 13, 'concrete', 'rifles'), ('海軍武器庫', 20, 0, 38, 13, 'concrete', 'rifles'), ('空軍武器庫', 39, 0, 58, 13, 'concrete', 'rifles'), ('飛彈庫', 0, 18, 24, 30, 'concrete', 'missiles'), ('魚雷庫', 25, 18, 42, 30, 'concrete', 'torps'), ('航彈庫', 43, 18, 58, 30, 'concrete', 'bombs')], [(8, 13, 'X', 4), (27, 13, 'X', 4), (47, 13, 'X', 4), (10, 17, 'X', 4), (32, 17, 'X', 4), (49, 17, 'X', 4)])
    f2 = ([('走道', 0, 14, 58, 17, 'floor_terrazzo', 'pass'), ('室內靶場', 0, 0, 40, 13, 'concrete', 'range'), ('整備工廠', 41, 0, 58, 13, 'concrete', 'shop'), ('彈藥庫', 0, 18, 18, 30, 'concrete', 'crates'), ('裝備室', 19, 18, 38, 30, 'floor_terrazzo', 'locker'), ('戰略武器管制室', 39, 18, 58, 30, 'floor_carpet', 'launch')], [(18, 13, 'X', 4), (48, 13, 'x'), (8, 17, 'x'), (27, 17, 'x'), (47, 17, 'x')])
    block('三軍聯合武器庫', 1376, 64, 1436, 96, 5, [f1, f2], 'steel_green', 'win_dark', roof='roof_green', per=6, ww=2, wy=(2.2, 3.6), bw_='concrete'); lift_('三軍聯合武器庫', 1433.4, 80.5, PI_, 8, 5, 2); entry(1376, 80.5, -1, 0, 8); entry(1406, 96, 0, 1, 8) if 0 else None
    for svc, x0, x1, t in (('a', 1378, 1396, '陸軍'), ('n', 1398, 1415, '海軍'), ('f', 1417, 1435, '空軍')):
        spot_('arms', (x0 + x1) / 2, 8, 71.5, f'{t}武器架：開啟{t}武器庫', 3.2)
    k_ = {}
    for q in LM['furn']:      # a real weapon model stands on every pedestal
        if q[0] == 'gstand' and 1376 < q[2] < 1436: s_ = 'a' if q[2] < 1397 else 'n' if q[2] < 1416.5 else 'f'; k_[s_] = k_.get(s_, -1) + 1; NB['racks'].append([s_, k_[s_], round(q[2], 2), q[1], round(q[3], 2), 90])
    spot_('ammo', 1386, 13, 88.6, '彈藥箱：補滿彈藥與護甲', 3); spot_('range', 1397, 13, 77, '靶場：開始射擊測驗', 3); spot_('console', 1425, 13, 87, '戰略武器管制台'); spot_('wardrobe', 1405, 13, 94, '裝備室：換裝')
    V_(1377, 1379, 66, 78, 13, 17, 'rubble')
    for z in range(68, 78, 2): NB['props'].append(['mark', 1380.4, 13, z, 0])
def magazines():
    for i, x in enumerate((1444, 1458)):      # earth-covered magazines
        building(box(x, 66, x + 11, 80 - i * 4), 6, 'concrete', 'win_dark', base=0, roof='grass', typ=0, parapet=0); rooms_('彈藥掩體', x, 66, x + 11, 80 - i * 4, 8, 5, [([(f'{i + 1} 號掩體', 0, 0, 9, 12 - i * 4, 'concrete', 'missiles' if i else 'crates')], [])]); gate_(x + 3, x + 8, 65, 68, 8, 4)
        for q in (x - 1, x + 11): V_(q, q + 1, 66, 79 - i * 4, 8, 11, 'grass')
SEAQUAY = (664, 860, 1027, 1175, 1315, 1450)      # beside the middle of each ship moored there
def quays():
    """berths, bollards and lamps; a small ramp for landing craft"""
    S[142:150, 1008:1304] = ID['quay']
    for x in range(1010, 1304, 14): NB['props'].append(['bollard', x + .5, 8, 148.7, 0])
    V[149, 1006:1306, 8] = np.where(V[149, 1006:1306, 8] == ID['rail'], 0, V[149, 1006:1306, 8]); V[149, 1306:1352, 8] = 0
    for x in (1030, 1090, 1150, 1210, 1270): V_(x, x + 4, 143, 145, 8, 10, 'steel_blue'); V[143:145, x, 8:10] = ID['steel_red']
    for (xa, za), (xb, zb) in (((1352, 149), (1400, 122)), ((1400, 122), (1450, 94)), ((1450, 94), (1500, 65)), ((1500, 65), (1538, 45))):
        L = math.hypot(xb - xa, zb - za)
        for s in np.arange(4, L, 13): x, z = xa + (xb - xa) * s / L, za + (zb - za) * s / L - 1.6; NB['props'].append(['bollard', round(x, 2), 8, round(z, 2), 0])
    # the sea quay: the whole north face, straight onto open water, for the ships that are too long for the inner basin
    V[12, 561:1540, 8] = 0; S[12:19, 561:1540] = ID['quay']; S[18, 561:1540] = ID['asphalt_y']
    for x in range(566, 1536, 14): NB['props'].append(['bollard', x + .5, 8, 13.4, 0])
    for x in SEAQUAY: spot_('ship', x, 8, 15.5, '外海碼頭：選一艘軍艦', 8)
    spot_('ship', 1200, 8, 146, '軍港碼頭：選一艘軍艦', 7); spot_('ship', 1060, 8, 146, '軍港碼頭：選一艘軍艦', 7); spot_('ship', 1440, 8, 97, '軍港碼頭：選一艘軍艦', 6)
def pens():
    """two covered slips, 14 m wide, open to the basin on the east"""
    p = box(916, 156, 996, 206); m, sub, x0, z0 = cellmask(p); Q = [(928, 160, 1000, 174), (928, 184, 1000, 198)]
    prism(p, 19, 4, 'concrete', roof='roof_gray')
    for a, b, c, d in ((916, 156, 996, 158), (916, 204, 996, 206), (916, 156, 918, 206), (918, 178, 990, 180)): V_(a, c, b, d, 8, 19, 'concrete')
    V[158:178, 918:996, 8:19] = np.where(V[158:178, 918:996, 8:19] == 0, ID['indoor'], V[158:178, 918:996, 8:19]); V[180:204, 918:996, 8:19] = np.where(V[180:204, 918:996, 8:19] == 0, ID['indoor'], V[180:204, 918:996, 8:19])
    for a, b, c, d in Q: V[b:d, a:min(c, 996), 6:8] = ID['indoor']
    zz, xx = np.mgrid[158:204, 918:996]; V[158:204, 918:996, 19] = np.where((xx % 6 == 1) & (zz % 6 < 2), ID['ceil_light'], ID['steel_dark'])
    for x in range(922, 994, 12):
        for z in (158, 176, 180, 202): V_(x, x + 1, z, z + 2, 8, 19, 'granite')
    for x in (930, 946, 962, 978): 
        for z in (177, 200): LM['furn'].append(('toolcart', 8, x + 4.5, z + .2, 0)); LM['furn'].append(('workb', 8, x, z + .6, -PI_ / 2))
    LM['rooms'].append(('潛艦庇護塢', '一號船塢', 0, 957, 168, 39, 10, 0, 8, 12, 1)); LM['rooms'].append(('潛艦庇護塢', '二號船塢', 0, 957, 192, 39, 12, 0, 8, 12, 1))
    gate_(919, 925, 155, 158, 8, 4); gate_(918, 924, 178, 180, 8, 4); BID[sub][m & ~water[sub]] = nb + 1; WB[sub] |= m & ~water[sub]; named['潛艦庇護塢'] = [(956, 181, 8, 15, p)]
    for z in (164, 188): spot_('sub', 924, 8, z + 3, '潛艦碼頭：登上潛艦', 4)
    S[150:156, 916:1000] = ID['asphalt']; fence([(999, 150), (999, 157)]); fence([(917, 207), (917, 211)]); lamp(1001, 152, 6)
    for x in range(920, 1000, 16): NB['props'].append(['bollard', x + .5, 8, 210.6, 0])
def launch():
    """hardened block with four silos, a control bunker and a rocket pad"""
    x0, z0, x1, z1 = 786, 158, 842, 206
    f1 = ([('主通道', 0, 21, 54, 25, 'floor_terrazzo', 'pass'), ('發射井廳', 0, 0, 34, 20, 'concrete', 'hall'), ('飛彈整備間', 35, 0, 54, 20, 'concrete', 'missiles'), ('發射管制中心', 0, 26, 24, 38, 'floor_carpet', 'launch'), ('電力室', 25, 26, 36, 38, 'concrete', 'power'), ('除污室', 37, 26, 44, 38, 'wall_tile', 'locker'), ('守備隊寢室', 45, 26, 54, 38, 'floor_wood', 'bunk'), ('後走道', 0, 39, 54, 41, 'floor_terrazzo', 'pass'), ('備品庫', 0, 42, 26, 46, 'concrete', 'crates'), ('逃生通道', 27, 42, 54, 46, 'concrete', 'crates')],
          [(15, 20, 'X', 5), (43, 20, 'X', 5), (10, 25, 'X', 3), (29, 25, 'x'), (40, 25, 'x'), (49, 25, 'x'), (10, 38, 'x'), (30, 38, 'x'), (40, 38, 'x'), (12, 41, 'x'), (40, 41, 'x'), (34, 9, 'Z', 4)])
    f2 = ([('觀測廊', 0, 21, 54, 25, 'floor_terrazzo', 'pass'), ('井廳上層', 0, 0, 34, 20, 'steel_dark', 'hall'), ('通訊機房', 35, 0, 54, 20, 'floor_terrazzo', 'servers'), ('指揮觀察室', 0, 26, 24, 38, 'floor_carpet', 'ops'), ('密碼室', 25, 26, 36, 38, 'floor_carpet', 'servers'), ('簡報室', 37, 26, 54, 38, 'floor_carpet', 'brief'), ('後走道', 0, 39, 54, 41, 'floor_terrazzo', 'pass'), ('儲藏室', 0, 42, 54, 46, 'concrete', 'store')],
          [(15, 20, 'X', 5), (43, 20, 'x'), (10, 25, 'X', 3), (29, 25, 'x'), (45, 25, 'x'), (10, 38, 'x'), (40, 38, 'x'), (12, 41, 'x')])
    block('戰略飛彈陣地', x0, z0, x1, z1, 6, [f1, f2], 'concrete', 'win_dark', roof='roof_gray', typ=0, extra=2, bw_='granite_dk'); lift_('戰略飛彈陣地', 839.4, 181.5, PI_, 8, 6, 2); LM['lifts'].append(['屋頂爬梯', 788.5, 198.8, 0., 14, 7, -2]); V_(788, 790, 198, 200, 19, 22, 'indoor')
    for i, (cx, cz) in enumerate(((797, 164), (797, 173), (811, 164), (811, 173))):      # silos: 6 x 6 clear shafts through both floors, lids on the roof are models
        V_(cx - 4, cx + 4, cz - 4, cz + 4, 13, 14, 'steel_dark'); V_(cx - 3, cx + 3, cz - 3, cz + 3, 8, 22, 'indoor'); g[cz - 3:cz + 3, cx - 3:cx + 3] = -4; S[cz - 3:cz + 3, cx - 3:cx + 3] = ID['steel_dark']
        for a in range(cx - 4, cx + 4):
            for c in (cz - 4, cz + 3): V[c, a, 14] = ID['rail']; V[c, a, 8] = ID['rail']
        for c in range(cz - 4, cz + 4):
            for a in (cx - 4, cx + 3): V[c, a, 14] = ID['rail']; V[c, a, 8] = ID['rail']
        V_(cx - 4, cx + 4, cz - 4, cz + 4, 19, 22, 'concrete'); V_(cx - 3, cx + 3, cz - 3, cz + 3, 19, 22, 'indoor'); NB['silos'].append([cx, 22, cz, 4])
    entry(842, 181.5, 1, 0, 8); entry(786, 181.5, -1, 0, 8); spot_('console', 798.5, 8, 189.5, '發射管制台：核彈與飛彈', 3); spot_('console', 798.5, 14, 189.5, '指揮觀察台：核彈與飛彈', 3); spot_('info', 812, 8, 181.5, '陣地告示：設施說明')
    # rocket pad: hardstand, flame trench, gantry
    S[174:206, 848:880] = ID['apron']; S[186:194, 856:872] = ID['steel_dark']; px, pz = 864, 190
    for a in (0, 6):
        for c in (0, 6): V_(px - 14 + a, px - 13 + a, pz - 3 + c, pz - 2 + c, 8, 46, 'steel_red')
    for y in range(13, 46, 6):
        V_(px - 14, px - 7, pz - 3, pz + 4, y, y + 1, 'steel_dark'); V_(px - 13, px - 8, pz - 2, pz + 3, y + 1, y + 5, 'air') if 0 else None
        V[pz - 3, px - 14:px - 7, y + 1] = V[pz + 3, px - 14:px - 7, y + 1] = V[pz - 3:pz + 4, px - 14, y + 1] = ID['rail']
    V_(px - 7, px - 3, pz, pz + 1, 31, 32, 'steel_dark'); V_(px - 7, px - 3, pz, pz + 1, 43, 44, 'steel_dark'); V_(px - 11, px - 10, pz, pz + 1, 46, 56, 'steel_white')
    LM['lifts'].append(['發射塔', px - 10.5, pz + .5, 0., 8, 6, -7]); NB['pads'].append([px + .5, 8, pz + .5]); V_(848, 880, 204, 205, 8, 10, 'concrete'); spot_('console', 852, 8, 178, '火箭發射台控制箱', 3); NB['props'].append(['kiosk', 852, 8, 176.4, PI_])
    fence([(781, 151), (781, 211), (883, 211), (883, 151)], gaps=[(878, 160, 890, 170)]); S[150:158, 782:900] = ID['asphalt']; S[158:172, 844:884] = ID['asphalt']; V[149, 782:884, 8] = np.where(V[149, 782:884, 8] == ID['rail'], 0, V[149, 782:884, 8]); fence([(782, 151), (876, 151)]); watch(874, 154); watch(782, 152)
    for x, z in ((790, 154), (820, 154), (846, 172), (878, 172), (846, 208), (878, 208)): lamp(x, z, 7)
def main_gate():
    """the way in from the coast road, over the causeway on the east side"""
    building(box(1545, 66, 1552, 72), 5, 'white', 'win_teal', base=0, roof='roof_blue', typ=2, per=2.4, ww=2.2, fh=3, wy=(.8, 2.6))
    for z in (52, 66): V_(1541, 1543, z, z + 1, 8, 15, 'granite')
    V_(1541, 1543, 52, 67, 14, 16, 'steel_blue'); fence([(1541, 47), (1541, 51)]); fence([(1541, 68), (1541, 73)]); spot_('info', 1548, 8, 63.6, '虛構海軍基地入口', 4); S[56:64, 1496:1740] = ID['asphalt']; NOTREE[46:75, 1488:1740] = 1
    for x in range(1552, 1740, 6): S[59:61, x:x + 3] = ID['asphalt_y']
    for x in range(1496, 1738): V[46, x, 8] = V[73, x, 8] = ID['rail']
    for x in range(1560, 1736, 30): lamp(x, 49, 6); lamp(x + 15, 70, 6)
def carrier():
    """an anchored flat-top, 312 m, built as a walkable structure: hangar, crew rooms, flight deck and island"""
    c = 1695; R_ = lambda L: Polygon([(c + a, b) for a, b in L]); sl = 5
    hull = R_([(-3, 72), (3, 72), (9, 96), (14, 130), (17, 170), (18, 230), (18, 366), (-18, 366), (-18, 230), (-17, 170), (-14, 130), (-9, 96)]); deck_ = R_([(-15, 60), (15, 60), (20, 108), (21, 150), (30, 176), (36, 200), (36, 330), (28, 372), (-26, 372), (-32, 340), (-42, 300), (-42, 214), (-26, 140), (-19, 104)])
    prism(hull, 2, 20, 'steel_dark', roof='steel_dark', solid='steel_dark'); m2, sub2, xa, za = prism(deck_, 22, 4, 'wall_gray', roof='runway', solid='steel_dark'); zz, xx = np.nonzero(m2); X, Z = xx + xa, zz + za; ln = lambda k: V.__setitem__((Z[k], X[k], 25), ID['runway_w']); ye = lambda k: V.__setitem__((Z[k], X[k], 25), ID['asphalt_y'])
    ln((np.abs(X - (c - 9)) == 6) & (Z < 214) & (Z > 70)); t = (Z - 372) / -200.; ax = (c - 4) + (-24) * t      # angled landing strip
    ln((np.abs(np.abs(X - ax) - 11) < .6) & (Z > 200)); ln((np.abs(X - ax) < .6) & (Z > 200) & (Z // 6 % 2 == 0)); ye((X == c + 20) & (Z > 180) & (Z < 366))
    # hangar deck, y 9 to 18, with side bays; the deck lifts are the two openings on the east side
    HX0, HX1, HZ0, HZ1 = c - 14, c + 14, 150, 350; V[HZ0:HZ1, HX0:HX1, 9:18] = ID['indoor']; V[HZ0:HZ1, HX0:HX1, 8] = ID['steel_dark']; gz, gx = np.mgrid[HZ0:HZ1, HX0:HX1]; V[HZ0:HZ1, HX0:HX1, 18] = np.where((gx % 6 == 3) & (gz % 7 < 2), ID['ceil_light'], ID['steel_dark']); V[HZ0:HZ1, c, 8] = ID['asphalt_y']
    for z in range(HZ0 + 12, HZ1, 25): V[z, HX0:HX0 + 2, 9:18] = V[z, HX1 - 2:HX1, 9:18] = ID['steel_white']
    for z0_ in (186, 292): gate_(c + 13, c + 20, z0_, z0_ + 16, 9, 7); V_(c + 18, c + 34, z0_, z0_ + 16, 8, 9, 'steel_dark'); V[z0_, c + 19:c + 34, 9] = V[z0_ + 15, c + 19:c + 34, 9] = V[z0_:z0_ + 16, c + 33, 9] = ID['rail']
    # crew spaces forward of the hangar
    rooms_('航空母艦', c - 11, 112, c + 11, 150, 9, 5, [([('通道', 8, 0, 12, 36, 'steel_dark', 'pass'), ('戰情中心', 0, 0, 7, 12, 'floor_carpet', 'ops'), ('住艙', 13, 0, 20, 12, 'floor_wood', 'bunk'), ('官兵餐廳', 0, 13, 7, 25, 'floor_terrazzo', 'mess'), ('醫務室', 13, 13, 20, 25, 'floor_terrazzo', 'med'), ('武器庫', 0, 26, 7, 36, 'steel_dark', 'rifles'), ('飛行員待命室', 13, 26, 20, 36, 'floor_carpet', 'brief')], [(7, 5, 'z'), (12, 5, 'z'), (7, 18, 'z'), (12, 18, 'z'), (7, 30, 'z'), (12, 30, 'z')])], deck_=True); gate_(c - 2, c + 2, 147, 151, 9, 3)
    V_(c - 11, c + 11, 112, 150, 13, 14, 'steel_dark'); LM['rooms'].append(('航空母艦', '機庫甲板', 0, c, 250, 14, 100, 0, 9, 9, 1))
    # island
    ix, iz = c + 24, 232; prism(box(ix, iz, ix + 11, iz + 34), 26, 21, 'wall_gray', 'win_teal', typ=1, per=3, ww=2.4, fh=4, wy=(1.4, 2.8), roof='steel_dark', solid='steel_dark')
    lv = lambda n, k: ([(n, 0, 0, 9, 21, 'floor_terrazzo', k), ('梯廳', 0, 22, 9, 32, 'steel_dark', 'pass')], [(4, 21, 'x')]); rooms_('艦島', ix, iz, ix + 11, iz + 34, 26, 4, [lv('飛行甲板管制室', 'radar'), lv('艦長室', 'chief'), lv('雷達室', 'radar'), lv('航空指揮室', 'ops'), lv('艦橋', 'ops')], deck_=True); lift_('艦島', ix + 8.3, iz + 28.5, PI_, 26, 4, 5); entry(ix, iz + 28.5, -1, 0, 26)
    V_(ix + 3, ix + 8, iz + 10, iz + 15, 47, 53, 'wall_gray'); V_(ix + 5, ix + 6, iz + 12, iz + 13, 53, 66, 'steel_white'); V_(ix + 2, ix + 9, iz + 12, iz + 13, 58, 59, 'steel_white'); NB['props'] += [['radar', ix + 5.5, 66, iz + 12.5, 0], ['dome', ix + 5.5, 46, iz + 26, 0]]
    LM['lifts'].append(['機庫升降梯', c + 10.5, 246.5, PI_, 9, 17, -2]); V_(c + 10, c + 11, 246, 247, 18, 26, 'indoor'); V[245:249, c + 9:c + 13, 26] = 0
    for a, b in ((c + 9, 245), (c + 9, 248), (c + 12, 245), (c + 12, 248)): V[b, a, 26] = ID['rail']
    # floating landing stage at the stern quarter with a ladder into the hangar
    V_(c + 18, c + 24, 330, 350, 5, 7, 'boardwalk'); gate_(c + 13, c + 19, 338, 342, 9, 3); V_(c + 18, c + 19, 338, 342, 8, 9, 'steel_dark'); V_(c + 19, c + 20, 338, 342, 6, 8, 'stair')
    spot_('carrier', c + 4, 9, 330, '接駁艇：回到軍港', 4); spot_('air', c - 8, 26, 226, '飛行甲板：選一架飛機', 7); spot_('console', c - 6.5, 9, 119, '戰情中心：選擇打擊方式'); spot_('console', ix + 5, 42, iz + 7, '艦橋：選擇打擊方式', 3); spot_('arms', c - 6.5, 9, 144, '艦上武器庫', 3); spot_('food', c - 6.5, 9, 131, '艦上餐廳：吃一頓'); spot_('med', c + 6.5, 9, 131, '艦上醫務室：治療')
    for z in range(66, 370, 8):      # deck edge nets
        for s in (1,): pass
    V[371, c - 24:c + 26, 26] = ID['rail']; LM['points']['carrier'] = [c, 226, 26]; named['虛構航空母艦'] = [(c, 240, 8, 20, hull)]
def paints():
    """painted lines as exact strips: x0, z0, x1, z1, width in cm, 0 white 1 yellow, height"""
    P_ = NB['paint'] = []; ln = lambda a, b, c, d, w=30, k=0, y=8: P_.append([round(float(q), 2) for q in (a, b, c, d)] + [w, k, y])
    def dash_(a, b, c, d, on, off, w=30, k=0, y=8):
        L = math.hypot(c - a, d - b); s = 0
        while s < L: e = min(L, s + on); ln(a + (c - a) * s / L, b + (d - b) * s / L, a + (c - a) * e / L, b + (d - b) * e / L, w, k, y); s += on + off
    dash_(600, 34, 1270, 34, 12, 12, 60); ln(574, 21.5, 1292, 21.5, 40); ln(574, 46.5, 1292, 46.5, 40); dash_(590, 60, 1290, 60, 6, 3, 25, 1)      # flying platform
    for x in (576, 1280):
        for i in range(8): ln(x, 24 + i * 2.9, x + 10, 24 + i * 2.9, 120)
    for cx in (1412, 1440, 1468):
        q = [(cx + 11.8 * math.cos(t * PI_ / 16), 34 + 11.8 * math.sin(t * PI_ / 16)) for t in range(33)]
        for a, b in zip(q[:-1], q[1:]): ln(*a, *b, 60)
        ln(cx - 3, 29, cx - 3, 39, 110); ln(cx + 3, 29, cx + 3, 39, 110); ln(cx - 3, 34, cx + 3, 34, 110)
    dash_(1306, 60, 1498, 60, 5, 7, 25, 1); c = 1695; ln(c - 14.5, 74, c - 14.5, 214, 50, 0, 26); ln(c - 2.5, 74, c - 2.5, 214, 50, 0, 26); dash_(c - 8.5, 74, c - 8.5, 214, 6, 6, 40, 0, 26)
    ax = lambda z: (c - 4) - 24 * (372 - z) / 200.
    for o in (-11, 11): ln(ax(206 if o < 0 else 200) + o, 206 if o < 0 else 200, ax(368) + o, 368, 80, 0, 26)
    dash_(ax(202), 202, ax(369), 369, 6, 6, 60, 0, 26); ln(c + 20.5, 180, c + 20.5, 330, 25, 1, 26)
    for z in (312, 320, 328, 336): ln(ax(z) - 10, z, ax(z) + 10, z, 12, 1, 26)      # arresting wires
    for z in range(150, 214, 16): ln(c + 24, z + 34, c + 33, z + 28, 20, 0, 26)
def navybase():
    n0 = len(FAC); yard(); headquarters(); quarters(); armoury(); magazines(); quays(); pens(); launch(); main_gate(); paints(); LM['points']['navy'] = [1349, 60, 8]; say('naval base: facades', len(FAC) - n0, 'rooms', len(LM['rooms']), 'furniture', len(LM['furn']), 'spots', len(NB['spots']))
