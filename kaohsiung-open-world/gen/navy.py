# executed inside landmarks.py for zone z8: the invented naval base. Nothing here follows a real installation.
import navy_plan as NP
PI_ = math.pi
def lay(p, n): m = ras(p) & ~water & ~road & ~cut & ~tun & (BID == 0); S[m] = ID[n]
def axes_(p):
    """the same axes that hall() uses: origin, along, across, length, width"""
    mr = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    if np.hypot(*(mr[1] - mr[0])) < np.hypot(*(mr[2] - mr[1])): mr = np.roll(mr, -1, 0)
    u = mr[1] - mr[0]; L = float(np.hypot(*u)); u = u / L; v = mr[3] - mr[0]; Wd = float(np.hypot(*v)); return mr[0], u, v / Wd, L, Wd
# furniture of one room behind a corridor: (kind, wall, along, off). wall: o outer, l/r side, i corridor side, c free standing
RM = {
 'bunk': (('bunk', 'l', 2.2, .75), ('bunk', 'l', 4.6, .75), ('bunk', 'r', 2.2, .75), ('bunk', 'r', 4.6, .75), ('uniform', 'o', -1.0, .45), ('uniform', 'o', 1.0, .45), ('fan', 'c', 0, 3.2)),
 'suite': (('dbed', 'o', -.6, 1.3), ('wardrobe', 'l', 1.4, .5), ('desk', 'r', 2.4, .6), ('sofa', 'r', 4.8, .6), ('picture', 'l', 3.8, .1), ('aircon', 'o', 2.2, .15)),
 'office': (('pcdesk', 'o', -1.8, .9), ('pcdesk', 'o', 1.6, .9), ('cabinet', 'l', 2, .4), ('plant', 'r', 1, .6), ('shelf', 'r', 3.4, .4), ('clock', 'l', 4.4, .1)),
 'meet': (('meet', 'c', 0, 3.4), ('bigscreen', 'l', 3.4, .15), ('plant', 'r', 1, .6), ('water', 'r', 5, .4), ('flags', 'o', 2.6, .6)),
 'chief': (('desk', 'o', 0, 1.6), ('flags', 'o', -2.2, .5), ('bookwall', 'l', 3, .4), ('sofa', 'r', 2.4, .7), ('coffee', 'c', 1.8, 2.4), ('trophy', 'r', 5, .4), ('picture', 'l', 5.4, .1), ('rug', 'c', 0, 2.6)),
 'radio': (('radarc', 'o', -2, .8), ('radarc', 'o', 0, .8), ('radarc', 'o', 2, .8), ('server', 'l', 2, .6), ('server', 'l', 3, .6), ('tvwall', 'r', 3, .1), ('stool', 'c', 0, 3.6)),
 'server': (('server', 'l', 1.6, .6), ('server', 'l', 2.4, .6), ('server', 'l', 3.2, .6), ('server', 'l', 4.0, .6), ('server', 'r', 1.6, .6), ('server', 'r', 2.4, .6), ('server', 'r', 3.2, .6), ('server', 'r', 4.0, .6), ('panel', 'o', 0, .5), ('airconL', 'o', 0, .15)),
 'lab': (('fume', 'o', -1.6, .6), ('instr', 'o', 1.6, .6), ('ebench', 'c', 0, 3.2), ('cabinet', 'l', 3, .4), ('sink', 'r', 2.4, .5)),
 'elab': (('ebench', 'l', 2.4, .6), ('ebench', 'l', 4.8, .6), ('drone', 'c', .6, 3.4), ('workb', 'o', 1, .6), ('toolcart', 'r', 2, .5), ('tvwall', 'r', 4, .1)),
 'ward': (('medbed', 'o', -2.2, 1.2), ('medbed', 'o', 0, 1.2), ('medbed', 'o', 2.2, 1.2), ('sink', 'l', 1.4, .5), ('cabinet', 'r', 1.6, .4), ('airconL', 'l', 4, .15)),
 'surgery': (('medbed', 'c', 0, 3.4), ('surglamp', 'c', 0, 3.4), ('instr', 'l', 3.4, .6), ('sink', 'l', 1.2, .5), ('cabinet', 'o', 1.4, .4), ('tvwall', 'r', 3.4, .1)),
 'clinic': (('desk', 'o', -1.2, .9), ('medbed', 'r', 3.4, .7), ('cabinet', 'l', 3, .4), ('sink', 'l', 1.2, .5), ('poster', 'r', 1, .1)),
 'pharm': (('shelf', 'l', 2, .4), ('shelf', 'l', 4, .4), ('shelf', 'r', 2, .4), ('shelf', 'r', 4, .4), ('counter', 'c', 0, 2.2), ('fridge', 'o', 1.8, .5)),
 'class': (('board', 'l', 3.2, .1), ('podium', 'l', 3.2, 1.5), ('table', 'c', -.4, 2), ('table', 'c', -.4, 4), ('table', 'c', 1.8, 2), ('table', 'c', 1.8, 4), ('screen', 'l', 3.2, .1)),
 'cell': (('bars', 'i', 0, 1.2), ('cellbed', 'l', 4, .6), ('toilet', 'r', 5, .9)),
 'guard': (('pcdesk', 'o', -1.4, .9), ('tvwall', 'o', 1.4, .1), ('riflerack', 'l', 2.4, .3), ('uniform', 'r', 2, .45), ('uniform', 'r', 3.2, .45), ('helmetr', 'r', 5, .4)),
 'wc': (('toilet', 'o', -2.2, .9), ('toilet', 'o', -1.2, .9), ('toilet', 'o', -.2, .9), ('urinal', 'r', 2, .3), ('urinal', 'r', 3, .3), ('sink', 'l', 2, .5), ('mirror', 'l', 2, .1)),
 'bath': (('shower', 'o', -2.2, .7), ('shower', 'o', -1.2, .7), ('shower', 'o', -.2, .7), ('shower', 'o', .8, .7), ('shower', 'o', 1.8, .7), ('lbench', 'c', 0, 2.6), ('sink', 'l', 1.6, .5), ('mirror', 'l', 1.6, .1)),
 'laundry': (('washer', 'o', -2, .5), ('washer', 'o', -1.2, .5), ('washer', 'o', -.4, .5), ('washer', 'o', .4, .5), ('washer', 'o', 1.2, .5), ('basket', 'c', 0, 3), ('shelf', 'l', 3, .4)),
 'lounge': (('sofa', 'l', 3, .7), ('coffee', 'c', -.6, 3), ('tvwall', 'r', 3, .1), ('vending', 'o', -1.8, .6), ('drinks', 'o', 1, .6), ('plant', 'r', 5.2, .6)),
 'store': (('ammobox', 'l', 1.6, .7), ('ammobox', 'l', 3.4, .7), ('crate', 'o', -1, .8), ('shelf', 'r', 2, .4), ('shelf', 'r', 4, .4), ('box', 'o', 1.6, .7)),
 'files': (('cabinet', 'l', 1.8, .4), ('cabinet', 'l', 3.8, .4), ('cabinet', 'r', 1.8, .4), ('cabinet', 'r', 3.8, .4), ('safe', 'o', 0, .7), ('copier', 'o', 2.2, .5)),
 'vault': (('goldbar', 'l', 2, .8), ('goldbar', 'l', 4, .8), ('goldbar', 'r', 2, .8), ('cashp', 'r', 4, .8), ('safe', 'o', -1.4, .7), ('safe', 'o', 1.4, .7), ('cashp', 'c', 0, 3)),
 'evid': (('shelf', 'l', 2, .4), ('shelf', 'l', 4, .4), ('cashp', 'r', 2, .8), ('ammobox', 'r', 4, .7), ('riflerack', 'o', -1.4, .3), ('safe', 'o', 1.4, .7)),
 'simu': (('simu', 'c', 0, 3.4), ('pcdesk', 'i', -1.8, .9), ('tvwall', 'l', 3, .1)),
 'game': (('pooltbl', 'c', -.6, 3.2), ('arcade', 'r', 1.6, .6), ('arcade', 'r', 2.8, .6), ('arcade', 'r', 4, .6), ('sofa', 'l', 3, .6), ('neon', 'o', 0, .1)),
 'launch': (('launchc', 'o', -1.6, 1.0), ('launchc', 'o', 1.6, 1.0), ('server', 'l', 1.6, .6), ('server', 'l', 2.6, .6), ('safe', 'r', 1.6, .7), ('tvwall', 'r', 3.8, .1)),
}
FLOORS = dict(chief='floor_carpet', meet='floor_carpet', launch='floor_carpet', radio='floor_carpet', suite='floor_wood', lounge='floor_wood', game='floor_wood', simu='floor_carpet', bunk='floor_wood', vault='granite_dk', evid='concrete', store='concrete', cell='concrete')
WIDE = {'bigscreen', 'stage', 'shipblk', 'carlift', 'genset', 'torpedo', 'missilec', 'gondola', 'foodbar', 'kitchen', 'bleacher', 'tvwallL', 'screenL', 'pictureL', 'gunwall', 'reception', 'counter', 'warmap'}
def fit_out(p, y0, fh, k, spec, bi, liftat=None):
    """one floor: an open plan (tuple of furniture runs) or rooms along a corridor (dict)"""
    o, u, v, L, Wd = axes_(p); m, sub, x0, z0 = cellmask(p); inn = m & nd.binary_erosion(m); zi, xi = np.nonzero(inn); X, Z = xi + x0, zi + z0; ang = math.atan2(u[1], u[0]); y = y0 + k * fh; deep = p.buffer(-1.2); put = lambda kind, t, a: deep.contains(Point(t)) and V[int(t[1]), int(t[0]), y] == ID['indoor'] and LM['furn'].append((kind, y, t[0], t[1], a))
    def finish(Z_, X_, n):   # floor covering of a room, on whatever storey it is
        if k: q_ = V[Z_, X_, y - 1] == ID['floor_terrazzo']; V[Z_[q_], X_[q_], y - 1] = ID[n]
        else: S[Z_, X_] = ID[n]
    if isinstance(spec, tuple):
        kinds = {q_[0] for q_ in spec}; fl = 'floor_carpet' if 'radarc' in kinds else 'floor_gym' if 'treadmill' in kinds else 'floor_wood' if 'cseat' in kinds else 'marble' if 'cashier' in kinds and 'safe' in kinds else None
        if fl: finish(Z, X, fl)
        for kind, s0, s1, st, off, da in spec:
            for a in np.arange(s0 * L, s1 * L + .01, st * (.74 if st > 3.4 and kind not in WIDE else 1)):
                t = o + u * a + v * Wd * off
                if liftat is None or np.hypot(*(t - liftat)) > 3.2: put(kind, t, ang + da)
        return
    st, hc, mid = spec['step'], 1.5, Wd / 2; A_, Q_ = (X + .5 - o[0]) * u[0] + (Z + .5 - o[1]) * u[1], (X + .5 - o[0]) * v[0] + (Z + .5 - o[1]) * v[1]; q = Q_ - mid; n = max(1, int((L - 2) // st)); st = (L - 2) / n; ks = np.clip(((A_ - 1) // st).astype(int), 0, n - 1); side = np.where(q > 0, 1, 0)
    lk = None if liftat is None else int(np.clip(((liftat - o) @ u - 1) // st, 0, n - 1)); lob = (ks == lk) & (side == 1) if lk is not None else np.zeros(len(X), bool); lob |= ks == n // 2 if spec.get('lobby') else False
    for h in range(fh - 1): V[Z, X, y + h] = ID['indoor']
    wall = (np.abs(q) >= hc) & (np.abs(q) < hc + 1) & ~lob; cr = (np.abs(q) >= hc) & (np.floor(A_ - 1 - ks * st) == 0) & (ks > 0); w_ = wall | cr
    for h in range(fh - 1): V[Z[w_], X[w_], y + h] = ID['wall_in']
    names = spec['rooms']; i = 0; LM['rooms'].append((bi, '走廊', 0, *(o + u * L / 2 + v * mid).tolist(), L / 2, hc, ang, y, fh, k + 1))
    for e in range(n):
        for s_ in (0, 1):
            sg = 1 if s_ else -1; a0, a1 = 1 + e * st + 1, 1 + (e + 1) * st; ac = (a0 + a1) / 2; c0 = o + u * ac + v * (mid + sg * hc); dp = Wd / 2 - hc - 1
            if (lk == e and s_) or (spec.get('lobby') and e == n // 2): 
                if s_ or spec.get('lobby'): LM['rooms'].append((bi, '梯廳', 0, *(c0 + v * sg * dp / 2).tolist(), (a1 - a0) / 2, dp / 2, ang, y, fh, k + 1))
                continue
            nm, kind = names[i % len(names)]; i += 1; LM['rooms'].append((bi, nm, (k + 1) * 100 + i, *(c0 + v * sg * dp / 2).tolist(), (a1 - a0) / 2, dp / 2, ang, y, fh, k + 1)); w0 = v * sg
            # the opening goes through the cells the wall really fills, and the leaf hangs in the middle of them
            hx = abs(u[0]) > .5; op = wall & (side == s_) & (np.abs((X + .5 - round(c0[0])) if hx else (Z + .5 - round(c0[1]))) < 1); V[Z[op], X[op], y:y + 2] = ID['indoor']; wq = float(np.abs(q[op]).mean()) - hc if op.any() else .5
            t = c0 + w0 * wq; LM['doors'].append((round(t[0]), t[1], y, math.atan2(-w0[1], -w0[0]), 1, 2.) if abs(u[0]) > .5 else (t[0], round(t[1]), y, math.atan2(-w0[1], -w0[0]), 1, 2.))
            LM['furn'].append(('plate', y, *(c0 + u * 1.5 + w0 * (wq - .52)).tolist(), math.atan2(-w0[1], -w0[0])))
            hw = (a1 - a0) / 2 - .1; r0 = c0 + w0 * 1.0; dr = dp - .1; to = math.atan2(-w0[1], -w0[0])
            if kind in FLOORS: q2 = (ks == e) & (side == s_) & ~wall & (A_ > a0) & (A_ < a1); finish(Z[q2], X[q2], FLOORS[kind])
            for kd, wl, al, off in RM[kind]:
                if wl in 'lr':
                    if al > dr - .4: continue
                    sg2 = -1 if wl == 'l' else 1; put(kd, r0 + w0 * al + u * sg2 * (hw - off), math.atan2(-u[1] * sg2, -u[0] * sg2))
                elif abs(al) < hw - .2: put(kd, r0 + w0 * (dr - off) + u * al, to) if wl == 'o' else put(kd, r0 + w0 * off + u * al, to + (PI_ if wl == 'i' else 0))
def hall8(name, bx, floors, fh, wall, win, specs, titles, roof='roof_gray', roofk=None, rise=.16, bw_='granite', equip=1, **k):
    p = box(*bx); r = hall(dict(p=p, roof=roof), floors, fh, wall, win, name, titles, roof=roof, bw_=bw_, base=0, **k)
    lf = LM['lifts'][-1] if floors > 1 and LM['lifts'] and LM['lifts'][-1][0] == name else None; at = np.array(lf[1:3]) if lf else None
    for i in range(floors): fit_out(p, 8, fh, i, specs[min(i, len(specs) - 1)], name, at)
    h = floors * fh + 2
    if roofk: o, u, v, L, Wd = axes_(p); gable(p, 8 + h, Wd * rise, roof, roofk)
    elif equip: rooftop(p, 8 + h - 2)
    note(dict(n=name, p=p), 0, h); return 8 + h
def rooftop(p, y, seed=0):
    """what stands on a flat roof: stair hut, air handlers, tanks, a mast"""
    o, u, v, L, Wd = axes_(p); a = math.atan2(u[0], -u[1]); r = np.random.default_rng(int(o[0] * 7 + o[1]) + seed)
    for i, t in enumerate(np.arange(8, L - 6, 13)):
        q = o + u * t + v * Wd * (.3 if i % 2 else .7); k = ['ahu', 'ahu', 'rtank', 'skylt'][int(r.integers(0, 4))]; model(k, *q, y, a, 1.0, (1.6, 2))
    q = o + u * (L - 5) + v * Wd * .5; model('mast', *q, y, a, 1.0)
def gangway(x, z, dk, sx, ln=2):
    """steps on the pier up to a ship's deck: sx = +1 when the ship lies east of the edge x"""
    n = dk - 8
    for i in range(n): V[z + i * ln:z + (i + 1) * ln, (x - 2 if sx > 0 else x):(x if sx > 0 else x + 2), 8:9 + i] = ID['steel_dark']
    e = z + n * ln; a, b = (x - 2, x + 4) if sx > 0 else (x - 4, x + 2); V[e:e + 2, a:b, dk - 1] = ID['steel_dark']; V[e - 1:e + 3, (x - 2 if sx > 0 else x):(x if sx > 0 else x + 2), 8:dk - 1] = ID['steel_dark']; V[e:e + 2, a:b, dk:dk + 3] = 0; NOTREE[z - 1:e + 3, a:b] = 1
def pens():
    p = box(394, 922, 530, 1045); m = ras(p); top = 8 + 15; slot = m & water; wl = m & ~water; z, x = np.nonzero(m); V[z, x, top:top + 4] = ID['concrete']; V[z, x, top + 3] = ID['granite_dk']
    rows, cols = np.arange(D)[:, None], np.arange(W)[None]; edge = wl & ((cols < 396) | (rows < 924) | (rows >= 1043) | (((rows >= 954) & (rows < 971) | (rows >= 996) & (rows < 1013)) & (cols % 24 < 2) & (cols > 400))); z, x = np.nonzero(edge); V[z, x, 8:top] = ID['concrete']; z, x = np.nonzero(m & ~edge); V[z, x, 8:top] = ID['indoor']; S[wl] = ID['floor_terrazzo']; BID[m & wl] = 9999; NOTREE[m] = 1
    for z0 in range(926, 1043, 9):
        for x0 in range(400, 528, 9): V[z0:z0 + 1, x0:x0 + 3, top - 1] = ID['ceil_light']
    for zz in (940, 982, 1024): V[zz:zz + 6, 394:396, 8:13] = ID['indoor']; V[zz:zz + 6, 393, 8:13] = 0
    LM['rooms'].append(('潛艦洞庫', '潛艦泊位', 0, 462., 983., 67., 60., 0., 8, 15, 1)); LM['halls'].append(('潛艦洞庫', 462., 983., 8, 3)); note(dict(n='潛艦洞庫', p=p), 0, 19)
    for zz in (962.5, 1004.5):
        for x0 in range(404, 526, 16): LM['furn'].append((('torpedo', 'missilec', 'toolcart', 'crate', 'torpedo', 'workb', 'ammobox', 'barrel')[x0 // 16 % 8], 8, x0 + 8., zz, 0.))
    for x0 in range(406, 526, 20): LM['furn'].append(('panel', 8, float(x0), 925.2, PI_ / 2)); LM['furn'].append(('uniform', 8, float(x0) + 8, 1041.6, -PI_ / 2))
def bunker():
    """underground launch control: one floor below the ground, down the ramp"""
    x0, z0, x1, z1 = [int(v) for v in NP.BUNKER.bounds]; y = 2; ci = ID['ceil_light']; wi = ID['wall_in']; V[z0:z1, x0:x1, y:7] = ID['indoor']; V[z0:z1, x0:x1, 6] = ID['concrete']; V[z0 + 2:z1 - 2:5, x0 + 3:x1 - 3, 6] = np.where(np.arange(x0 + 3, x1 - 3) % 8 < 3, ci, ID['concrete'])[None]
    for a, b, c, d in ((x0, x1, z0, z0 + 1), (x0, x1, z1 - 1, z1), (x0, x0 + 1, z0, z1), (x1 - 1, x1, z0, z1)): V[c:d, a:b, y:7] = ID['concrete']
    V[1317:1323, x1 - 8:x1 + 9, y:6] = ID['indoor']; V[1317:1323, x1 - 2:x1 + 9, 6] = ID['concrete']
    V[1316:1317, x1 - 16:x1 - 1, y:6] = V[1323:1324, x1 - 16:x1 - 1, y:6] = wi; V[z0 + 1:1316, x1 - 16, y:6] = V[1324:z1 - 1, x1 - 16, y:6] = wi; V[1319:1321, x1 - 17:x1 - 15, y:6] = ID['indoor']; V[1316, x1 - 9:x1 - 7, y:y + 3] = V[1323, x1 - 9:x1 - 7, y:y + 3] = ID['indoor']
    put = lambda k, x, z, a: LM['furn'].append((k, y, float(x), float(z), a)); bi = '地下發射管制所'
    for x, z in ((178, 1308), (178, 1314), (178, 1326), (178, 1332)): put('launchc', x, z, PI_)
    for z in (1304, 1311, 1328, 1335): put('bigscreen', 167.3, z, 0.)
    for z in (1307, 1317, 1323, 1333): put('radarc', 188, z, PI_)
    put('warmap', 192, 1320, 0.); put('safe', 210, 1301.6, PI_ / 2); put('safe', 204, 1301.6, PI_ / 2)
    for x in (200, 204, 208): put('bunk', x, 1338, -PI_ / 2)
    put('uniform', 212.4, 1330, PI_); put('uniform', 212.4, 1332, PI_); put('ammobox', 200, 1312, PI_ / 2); put('riflerack', 212.6, 1310, PI_); put('shelf', 212.4, 1306, PI_); put('kitchen', 200, 1325, PI_ / 2); put('server', 170, 1338, -PI_ / 2); put('server', 172, 1338, -PI_ / 2); put('server', 174, 1338, -PI_ / 2); put('hydrant', 197.4, 1318, 0.); put('exit', 213, 1320, PI_)
    for nm, x, z, a, b in (('核彈發射管制室', 182., 1320., 16., 20.), ('發射鑰匙保險庫', 206., 1308., 8., 8.), ('值班寢室', 206., 1332., 8., 8.), ('防爆通道', 209., 1320., 13., 3.)): LM['rooms'].append((bi, nm, 0, x, z, a, b, 0., y, 5, 1))
    LM['points']['console'] = [[178, 2, 1320, 'nuke'], [350, 12, 1311, 'space']]; LM['halls'].append((bi, 190., 1320., 2, 1)); WB[z0 - 1:z1 + 1, x0 - 1:x1 + 1] = 1
    building(box(258, 1330, 268, 1340), 5, 'concrete', 'win_dark', roof='roof_gray', typ=0, base=0)
ZB = dict(C=(158, 325, 412, 591), A=(429, 325, 692, 591), D=(709, 325, 972, 591), E=(989, 325, 1212, 591), D2=(1229, 325, 1451, 591), F=(158, 609, 412, 857), F2=(429, 609, 692, 857), H2=(709, 609, 972, 857), G=(989, 609, 1212, 857), H3=(1229, 609, 1451, 857))
def board(x, z, t, c, a=0.):
    """a board on two posts that names a zone; it reads from both sides. a = the way it looks, 0 is south"""
    w = 1.25 * len(t) + .6; nx, nz = math.sin(a), math.cos(a); model('board8', x, z, 8, PI_ - a, 1.); V[int(z), int(x), 8:10] = np.where(V[int(z), int(x), 8:10] == 0, ID['ghost'], V[int(z), int(x), 8:10])
    for sg in (1, -1): LM['signs'].append(dict(t=t, p=[round(x + nx * sg * .22, 2), 12.0, round(z + nz * sg * .22, 2)], a=round(math.degrees(math.atan2(nx * sg, nz * sg)), 1), w=8.6, h=1.5, c='#ffffff', b=c, v=0))
def gbox(x0, z0, x1, z1, h, y=8): fill(box(x0, z0, x1, z1), y, y + h, 'ghost')
def navy():
    G_ = '鐵錨平台'; ground = ~water & ~road & ~cut & ~tun & ~plat & ~bw; S[ground] = ID['apron']; NOTREE[ground] = 1      # steel and concrete decks: nothing grows here but what stands in tubs
    for p, n in ((box(884, 140, 1500, 278), 'apron'), (box(430, 326, 692, 594), 'paver'), (box(1466, 278, 1500, 900), 'quay'), (box(100, 872, 1500, 900), 'quay'), (box(100, 276, 1500, 292), 'concrete'), (box(100, 895, 522, 1082), 'quay'), (unary_union(NP.PIERS), 'quay'), (NP.CAUSE, 'quay'), (box(174, 684, 410, 852), 'asphalt'), (box(174, 624, 410, 684), 'apron'), (box(425, 676, 540, 850), 'apron'), (box(712, 612, 970, 850), 'concrete'), (box(1240, 612, 1450, 860), 'apron'), (box(990, 612, 1210, 852), 'concrete'), (box(448, 404, 672, 548), 'tilepave'), (box(724, 420, 966, 580), 'concrete'), (box(170, 330, 262, 480), 'concrete'), (box(990, 330, 1210, 582), 'paver'), (box(284, 340, 412, 520), 'concrete'), (box(1250, 520, 1336, 590), 'concrete'),
        (box(470, 1290, 650, 1492), 'apron'), (box(440, 1550, 690, 1740), 'concrete'), (box(176, 1520, 300, 1660), 'apron'), (box(150, 1286, 420, 1350), 'concrete'), (LineString([(262, 1590), (400, 1590), (400, 1440), (500, 1440)]).buffer(9, join_style='round'), 'ballast'), (box(640, 1286, 730, 1340), 'concrete')): lay(p, n)
    walk = unary_union([q_['g'].buffer(q_['w'] / 2 + 2.6, cap_style='flat') for q_ in K['S'] if not any(q_['lv'])]); lay(walk, 'paver')
    for a, b, c_, d in ((553, 320, 567, 350), (556, 374, 564, 404), (798, 320, 812, 340), (926, 320, 934, 340), (1036, 320, 1044, 340), (1148, 320, 1156, 336), (1084, 330, 1100, 590), (1148, 372, 1156, 398), (556, 548, 564, 600), (1286, 551, 1294, 600), (206, 516, 214, 600), (484, 600, 492, 636), (630, 600, 638, 632), (630, 652, 638, 690), (560, 676, 566, 850), (540, 640, 590, 648), (326, 320, 332, 520), (368, 320, 374, 350), (410, 1275, 416, 1500), (346, 1322, 352, 1500), (262, 1586, 300, 1594)): lay(box(a, b, c_, d), 'paver')
    for (x0_, z0_, x1_, z1_), col in zip(ZB.values(), ('track_red', 'court_blue', 'court_green', 'track_blue', 'court_green', 'asphalt', 'asphalt', 'asphalt', 'road_red', 'asphalt')): r_ = box(x0_, z0_, x1_, z1_); lay(r_.difference(r_.buffer(-1.6)), col)
    lay(box(748, 1350, 776, 1540), 'asphalt'); lay(box(1690, 700, 1850, 860), 'apron'); lay(box(1700, 1440, 1820, 1560), 'steel_dark'); lay(box(108, 900, 360, 1074), 'concrete'); lay(box(120, 1350, 420, 1760).difference(box(176, 1520, 300, 1660)), 'concrete')
    V[140:280, 884:887, 8] = 0; S[148:176, 874:1484] = ID['runway']; S[161:163, 880:1470] = np.where((np.arange(880, 1470) // 12) % 2 == 0, ID['runway_w'], ID['runway'])[None]; S[184:192, 870:1486] = ID['asphalt']
    for x_ in range(1452, 1478, 4): S[150:174, x_:x_ + 2] = ID['runway_w']
    q_ = (dw < 2.5) & ground; S[q_] = ID['quay']; S[ras(NP.DOCK)] = ID['concrete']; WB[ras(NP.DOCK.buffer(2))] = 1; NOTREE[ras(NP.DOCK.buffer(3))] = 1
    # ---- headquarters and the buildings around the parade ground
    LOB = (('reception', .47, .47, 9, .75, -PI_ / 2), ('seat', .15, .35, 5, .3, 0), ('seat', .6, .85, 5, .3, 0), ('trophy', .1, .9, 14, .1, PI_ / 2), ('flags', .4, .6, 12, .9, -PI_ / 2), ('plant', .05, .95, 11, .92, 0), ('pictureL', .15, .85, 16, .06, PI_ / 2), ('gate', .5, .5, 9, .25, PI_ / 2), ('warmap', .3, .3, 9, .55, 0), ('warmap', .7, .7, 9, .55, 0), ('sofa', .1, .2, 5, .68, PI_ / 2), ('coffee', .1, .2, 5, .58, 0), ('sofa', .8, .9, 5, .68, PI_ / 2), ('coffee', .8, .9, 5, .58, 0), ('trophy', .1, .9, 14, .94, -PI_ / 2), ('info', .42, .42, 9, .4, 0), ('info', .58, .58, 9, .4, 0), ('clock', .5, .5, 9, .97, -PI_ / 2))
    OPS = (('bigscreen', .08, .92, 7, .07, PI_ / 2), ('radarc', .08, .92, 3.2, .3, -PI_ / 2), ('radarc', .08, .92, 3.2, .47, -PI_ / 2), ('warmap', .2, .8, 24, .68, 0), ('stool', .1, .9, 6, .82, 0), ('server', .05, .95, 5, .93, -PI_ / 2), ('flags', .05, .95, 100, .5, 0))
    corr = lambda *r, step=9., **k: dict(step=step, rooms=r, **k)
    hall8('基地司令部', (500, 350, 620, 374), 5, 4, 'white', 'win_blue', [LOB, corr(('參謀辦公室', 'office'), ('會議室', 'meet'), ('檔案室', 'files'), ('參謀辦公室', 'office'), ('茶水間', 'lounge'), ('洗手間', 'wc')), OPS, corr(('通信室', 'radio'), ('情報室', 'office'), ('密碼室', 'files'), ('資訊機房', 'server'), ('簡報室', 'class'), ('洗手間', 'wc')), corr(('司令辦公室', 'chief'), ('副司令辦公室', 'chief'), ('參謀長室', 'chief'), ('作戰會議室', 'meet'), ('貴賓接待室', 'lounge'), ('侍從官室', 'office'), step=11.)], ['大廳', '參謀樓層', '聯合作戰中心', '通信情報樓層', '司令樓層'], bw_='granite')
    hall8('資訊與情報大樓', (440, 636, 540, 656), 3, 4, 'steel_dark', 'win_teal', [corr(('訊號分析室', 'radio'), ('資訊機房', 'server'), ('網路作戰室', 'radio'), ('辦公室', 'office')), corr(('資訊機房', 'server')), corr(('影像判讀室', 'radio'), ('密碼室', 'files'), ('會議室', 'meet'), ('洗手間', 'wc'))], ['1 樓', '主機房', '分析樓層'])
    AR = (('gunwall', .04, .96, 4.2, .045, PI_ / 2), ('riflerack', .06, .94, 3.2, .16, PI_ / 2), ('mgtable', .08, .92, 6, .30, 0), ('ammobox', .06, .94, 5, .42, 0), ('mortar', .1, .9, 9, .55, 0), ('riflerack', .06, .94, 3.2, .84, -PI_ / 2), ('gunwall', .04, .96, 4.2, .955, -PI_ / 2), ('armsterm', .5, .5, 9, .5, 0), ('drone', .2, .8, 26, .68, 0), ('helmetr', .1, .9, 11, .74, 0), ('workb', .08, .92, 9, .22, PI_ / 2), ('mgtable', .1, .9, 7, .63, 0), ('ammobox', .07, .93, 5, .79, 0), ('missilec', .14, .86, 26, .48, 0))
    NA = (('torpedo', .08, .92, 8, .10, 0), ('torpedo', .08, .92, 8, .22, 0), ('missilec', .08, .92, 7, .40, 0), ('mine', .1, .9, 5, .54, 0), ('armsterm', .5, .5, 9, .62, 0), ('missilec', .08, .92, 7, .74, 0), ('depthc', .06, .94, 4, .88, 0), ('riflerack', .06, .94, 6, .955, -PI_ / 2), ('periscope', .3, .7, 30, .62, 0), ('mine', .08, .92, 5, .31, 0), ('workb', .08, .92, 9, .03, PI_ / 2), ('ammobox', .06, .94, 6, .82, 0), ('uniform', .1, .9, 9, .955, -PI_ / 2))
    AF = (('bombcart', .08, .92, 6, .12, 0), ('missilec', .08, .92, 7, .28, 0), ('bombcart', .08, .92, 6, .42, 0), ('armsterm', .5, .5, 9, .5, 0), ('engine', .1, .9, 13, .60, 0), ('missilec', .08, .92, 7, .74, 0), ('ejseat', .08, .92, 9, .86, -PI_ / 2), ('uniform', .06, .94, 3, .95, -PI_ / 2), ('drone', .25, .75, 30, .5, 0), ('toolcart', .1, .9, 9, .35, 0), ('ammobox', .06, .94, 6, .67, 0), ('workb', .08, .92, 9, .03, PI_ / 2), ('crate', .1, .9, 11, .2, 0))
    hall8('三軍軍械庫', (730, 340, 880, 388), 3, 7, 'concrete', 'win_dark', [AR, NA, AF], ['陸軍武器庫', '海軍武器庫', '空軍武器庫'], wy=(4.5, 6), ww=2, per=6, bw_='granite_dk')
    hall8('模擬訓練館', (896, 340, 966, 366), 2, 5, 'steel_white', 'win_teal', [corr(('戰車模擬艙', 'simu'), ('飛行模擬艙', 'simu'), ('潛艦模擬艙', 'simu'), ('艦橋模擬艙', 'simu')), corr(('教室', 'class'), ('簡報室', 'class'), ('教官室', 'office'))], ['模擬艙', '教室'])
    # ---- quarters
    for i, z in enumerate((338, 372, 406)):
        hall8(f'營舍 {"ABC"[i]}', (1000, z, 1080, z + 17), 4, 3, 'cream', 'win_dark', [corr(('寢室', 'bunk'), ('寢室', 'bunk'), ('寢室', 'bunk'), ('浴室', 'bath'), ('寢室', 'bunk'), ('寢室', 'bunk'), ('洗手間', 'wc'), ('寢室', 'bunk'), ('洗衣房', 'laundry'), ('交誼廳', 'lounge'), step=7.6)], ['寢室樓層'], roof='roof_gray', bw_=None)
    hall8('官兵餐廳', (1104, 336, 1200, 372), 1, 6, 'stonebeige', 'win_blue', [(('table', .1, .9, 4.4, .25, 0), ('table', .1, .9, 4.4, .42, 0), ('table', .1, .9, 4.4, .58, 0), ('foodbar', .15, .85, 4, .76, -PI_ / 2), ('kitchen', .1, .9, 4, .94, -PI_ / 2), ('fridge', .08, .92, 9, .86, PI_ / 2), ('tvwallL', .2, .8, 18, .05, PI_ / 2), ('drinks', .03, .03, 9, .3, 0))], ['用餐區'])
    hall8('基地醫務所', (1104, 398, 1200, 416), 3, 4, 'white', 'win_blue', [corr(('診間', 'clinic'), ('診間', 'clinic'), ('藥局', 'pharm'), ('候診區', 'lounge'), ('檢驗室', 'lab'), ('洗手間', 'wc')), corr(('病房', 'ward')), corr(('手術室', 'surgery'), ('恢復室', 'ward'), ('器材室', 'store'), ('醫官室', 'office'))], ['門診', '病房', '手術樓層'])
    hall8('福利社', (1104, 440, 1164, 464), 1, 5, 'wall_sand', 'win_blue', [(('gondola', .15, .8, 5.5, .28, PI_ / 2), ('gondola', .15, .8, 5.5, .62, PI_ / 2), ('drinks', .06, .94, 3, .93, -PI_ / 2), ('cashier', .88, .88, 3, .4, PI_), ('vending', .06, .5, 4, .06, PI_ / 2), ('arcade', .6, .8, 2.2, .07, PI_ / 2))], ['賣場'])
    hall8('官兵活動中心', (1000, 440, 1080, 474), 2, 6, 'brick_pink', 'win_dark', [(('stage', .05, .05, 9, .5, 0), ('screenL', .015, .015, 9, .5, 0), ('cseat', .16, .9, 1.5, .2, PI_), ('cseat', .16, .9, 1.5, .42, PI_), ('cseat', .16, .9, 1.5, .58, PI_), ('cseat', .16, .9, 1.5, .8, PI_)), corr(('撞球室', 'game'), ('電玩室', 'game'), ('閱覽室', 'class'), ('KTV 包廂', 'lounge'), step=12.)], ['電影院', '休閒樓層'])
    hall8('體育館', (1000, 496, 1080, 536), 1, 10, 'steel_blue', 'win_dark', [(('weights', .08, .45, 4, .15, 0), ('treadmill', .5, .92, 3, .12, PI_ / 2), ('spinbike', .5, .92, 2.4, .26, PI_ / 2), ('mirror', .08, .45, 2, .035, PI_ / 2), ('bleacher', .1, .9, 5, .93, -PI_ / 2), ('ring', .25, .25, 9, .56, 0), ('mattress', .5, .9, 3, .5, 0), ('mattress', .5, .9, 3, .66, 0))], ['重訓區與拳擊場'], roof='roof_metal', roofk='v', rise=.12)
    hall8('軍官宿舍', (1104, 488, 1200, 505), 4, 3, 'white', 'win_curtain', [corr(('軍官套房', 'suite'), ('軍官套房', 'suite'), ('軍官套房', 'suite'), ('交誼廳', 'lounge'), step=8.4)], ['套房樓層'], bw_=None)
    hall8('憲兵隊看守所', (1252, 532, 1328, 551), 2, 4, 'wall_gray', 'win_dark', [corr(('牢房', 'cell'), ('牢房', 'cell'), ('牢房', 'cell'), ('警衛室', 'guard'), ('偵訊室', 'office'), step=6.4), corr(('值星辦公室', 'guard'), ('證物庫', 'evid'), ('械彈室', 'store'), ('辦公室', 'office'))], ['拘留區', '勤務樓層'])
    # ---- workshops, stores, treasury, laboratory, power
    hall8('車輛保養廠', (178, 632, 298, 672), 1, 8, 'steel_green', 'win_dark', [(('carlift', .1, .9, 14, .32, PI_ / 2), ('toolcart', .06, .94, 7, .52, 0), ('workb', .06, .94, 5, .93, -PI_ / 2), ('engine', .1, .9, 17, .68, 0), ('tyres', .05, .95, 9, .8, 0), ('shelf', .1, .9, 8, .05, PI_ / 2), ('barrel', .15, .85, 21, .6, 0))], ['保養工場'], roof='roof_green', roofk='g', bw_=None, wy=(4, 6.4))
    WHS = (('shelf', .06, .94, 3, .12, PI_ / 2), ('crate', .08, .92, 4, .32, 0), ('ammobox', .08, .92, 4, .5, 0), ('box', .08, .92, 3.4, .68, 0), ('shelf', .06, .94, 3, .9, -PI_ / 2), ('forklift', .5, .5, 9, .42, 0))
    for i, z in enumerate((684, 734, 784)): hall8(f'後勤倉庫 {i + 1}', (446, z, 530, z + 32), 1, 8, ('louver_gray', 'steel_white', 'steel_blue')[i], 'win_dark', [WHS], ['倉儲區'], roof=('roof_blue', 'roof_metal', 'roof_red')[i], roofk='g', bw_=None, wy=(5, 6.6), doors_every=40)
    hall8('國防研究所', (590, 632, 680, 652), 4, 4, 'steel_white', 'win_blue', [corr(('材料實驗室', 'lab'), ('電子實驗室', 'elab'), ('辦公室', 'office'), ('洗手間', 'wc')), corr(('無人機實驗室', 'elab'), ('推進實驗室', 'lab'), ('資訊機房', 'server')), corr(('雷達實驗室', 'radio'), ('雷射實驗室', 'elab'), ('化學實驗室', 'lab')), corr(('會議室', 'meet'), ('所長室', 'chief'), ('樣品庫', 'store'))], ['材料與電子', '無人機與推進', '雷達與雷射', '行政樓層'])
    hall8('基地金庫', (596, 690, 670, 712), 2, 5, 'granite', 'win_dark', [(('cashier', .2, .8, 2.6, .68, PI_ / 2), ('seat', .2, .8, 6, .25, 0), ('gate', .5, .5, 9, .12, PI_ / 2), ('safe', .1, .9, 6, .93, -PI_ / 2), ('plant', .06, .94, 16, .1, 0)), corr(('金庫', 'vault'), ('金庫', 'vault'), ('警衛室', 'guard'), ('點鈔室', 'files'), step=8.)], ['出納大廳', '金庫樓層'], bw_='granite_dk')
    hall8('造船工場', (722, 632, 850, 684), 1, 15, 'steel_white', 'win_dark', [(('shipblk', .16, .8, 26, .48, 0), ('workb', .05, .95, 6, .06, PI_ / 2), ('weldr', .1, .9, 11, .25, 0), ('toolcart', .1, .9, 13, .72, 0), ('steelp', .06, .94, 7, .92, 0), ('barrel', .2, .8, 19, .82, 0))], ['船段組裝區'], roof='roof_blue', roofk='g', bw_=None, wy=(9, 13), doors_every=60)
    hall8('魚雷與飛彈工場', (870, 632, 966, 664), 2, 6, 'wall_gray', 'win_dark', [(('torpedo', .08, .92, 8, .18, 0), ('torpedo', .08, .92, 8, .34, 0), ('workb', .06, .94, 5, .93, -PI_ / 2), ('missilec', .08, .92, 7, .56, 0), ('toolcart', .1, .9, 9, .74, 0)), (('missilec', .08, .92, 7, .2, 0), ('missilec', .08, .92, 7, .4, 0), ('ebench', .06, .94, 4, .93, -PI_ / 2), ('bombcart', .08, .92, 6, .62, 0), ('instr', .1, .9, 8, .8, 0))], ['魚雷工場', '飛彈工場'], bw_=None)
    hall8('基地發電廠', (996, 632, 1060, 662), 1, 10, 'steel_white', 'win_dark', [(('genset', .14, .86, 9, .32, PI_ / 2), ('genset', .14, .86, 9, .66, PI_ / 2), ('panel', .08, .92, 3, .94, -PI_ / 2), ('trafo', .1, .9, 14, .5, 0))], ['機組廳'], roof='roof_metal', roofk='v', rise=.12, bw_=None, wy=(6, 8.4))
    for x in (1008, 1022, 1036): building(cyl(x, 674, 2.4, 14), 38, 'white', 'win_dark', roof='steel_dark', typ=0, parapet=0, base=0)
    hall8('基地消防隊', (1084, 632, 1130, 652), 2, 5, 'steel_red', 'win_dark', [(('uniform', .1, .9, 3, .93, -PI_ / 2), ('hydrant', .1, .9, 8, .06, PI_ / 2), ('shelf', .1, .9, 6, .8, -PI_ / 2)), corr(('備勤室', 'bunk'), ('值班台', 'radio'), ('交誼廳', 'lounge'), ('浴室', 'bath'), step=8.)], ['車庫', '備勤樓層'])
    hall8('船塢工務所', (1250, 632, 1330, 650), 3, 4, 'cream', 'win_dark', [corr(('工具室', 'store'), ('休息室', 'lounge'), ('更衣室', 'bath'), ('辦公室', 'office')), corr(('設計室', 'office'), ('會議室', 'meet'), ('檔案室', 'files'))], ['1 樓', '設計樓層'])
    hall8('防空指揮所', (178, 498, 248, 516), 2, 4, 'concrete', 'win_dark', [OPS[:-1], corr(('雷達室', 'radio'), ('值班寢室', 'bunk'), ('機房', 'server'), ('辦公室', 'office'))], ['防空管制室', '勤務樓層'], bw_=None)
    IG = (('missilec', .12, .88, 7, .3, 0), ('ammobox', .1, .9, 3, .62, 0), ('bombcart', .15, .85, 6, .8, 0))
    for i in range(6):
        x, z = 290 + i % 3 * 42, 350 + i // 3 * 80; hall8(f'彈藥庫 {i + 1}', (x, z, x + 28, z + 16), 1, 5, 'concrete', 'win_dark', [IG], ['彈藥儲存間'], roof='roof_green', roofk='v', rise=.4, bw_=None, typ=0); lay(box(x - 6, z - 7, x + 34, z + 24), 'asphalt')
    # ---- launch site
    hall8('發射管制中心', (300, 1300, 400, 1322), 3, 5, 'white', 'win_teal', [LOB + (('drone', .2, .8, 20, .42, 0),), (('bigscreen', .08, .92, 7, .06, PI_ / 2), ('launchc', .08, .92, 4.4, .3, -PI_ / 2), ('launchc', .08, .92, 4.4, .5, -PI_ / 2), ('radarc', .08, .92, 3.4, .68, -PI_ / 2), ('server', .05, .95, 4, .93, -PI_ / 2)), corr(('會議室', 'meet'), ('貴賓觀景室', 'lounge'), ('氣象室', 'radio'), ('辦公室', 'office'))], ['展示大廳', '火箭發射管制室', '觀景樓層'])
    hall8('火箭組裝廠', (196, 1560, 256, 1616), 1, 60, 'steel_white', 'win_blue', [(('workb', .06, .94, 7, .05, PI_ / 2), ('toolcart', .1, .9, 8, .2, 0), ('crate', .1, .9, 9, .85, 0), ('rstage', .2, .85, 22, .24, 0), ('rstage', .2, .85, 22, .78, 0), ('panel', .08, .92, 9, .95, -PI_ / 2), ('forklift', .8, .8, 9, .7, 0))], ['火箭組裝間'], roof='roof_white', bw_=None, wy=(12, 54), per=12, ww=3)
    # a rocket standing in its work platforms, and stages lying on trolleys
    cx, cz = 226, 1588; fill(cyl(cx, cz, 5, 20), 8, 10, 'steel_dark'); fill(cyl(cx, cz, 2.9, 24), 10, 40, 'steel_white'); fill(cyl(cx, cz, 2.9, 24), 40, 42, 'steel_red'); fill(cyl(cx, cz, 2.4, 24), 42, 50, 'steel_white'); fill(cyl(cx, cz, 1.6, 24), 50, 54, 'steel_white'); fill(cyl(cx, cz, .9, 12), 54, 57, 'steel_red')
    for y_ in (18, 28, 38, 48): fill(box(cx - 9, cz - 9, cx + 9, cz + 9).difference(cyl(cx, cz, 4.2, 24)), y_, y_ + 1, 'steel_dark'); fill(box(cx - 9, cz - 9, cx + 9, cz + 9).difference(box(cx - 8, cz - 8, cx + 8, cz + 8)), y_ + 1, y_ + 2, 'rail')
    for sx in (-9, 8):
        for sz in (-9, 8): fill(box(cx + sx, cz + sz, cx + sx + 1, cz + sz + 1), 8, 49, 'steel_red')
    pens(); bunker()
    # ---- the harbour tower, the gate and small posts
    building(box(1436, 846, 1448, 858), 34, 'white', 'win_teal', roof='roof_white', typ=2, per=3, ww=2.8, fh=4, wy=(.5, 3.6), base=0); model('radarrot', 1442, 852, 42, 0, .8)
    for x, z in ((1472, 748), (1472, 786), (238, 1086), (238, 1236), (138, 292), (1474, 292)): building(box(x, z, x + 5, z + 5), 4, 'white', 'win_blue', roof='roof_red', typ=2, per=2.4, ww=1.8, fh=3, wy=(1, 2.4), base=0)
    model('gatearch', 1482, 770.5, 8, 1.10, 1.0); model('gatearch', 271, 1090, 8, 0, .8)
    for z in list(range(760, 764)) + list(range(782, 786)): V[z, 1484, 8:10] = ID['steel_red']
    # ---- radar hill, missile battery, parade ground, monument
    for x, z, s in ((190, 352, 1.), (226, 346, .8), (196, 386, .7)): model('radome', x, z, 8, 0, s, (7 * s, int(14 * s)))
    model('radarrot', 240, 380, 8, 0, 1.6, (3, 12)); model('radarrot', 236, 440, 8, 2, 1.2, (2, 9)); model('lattice', 180, 420, 8, 0, 1., (3, 44)); model('lattice', 1190, 570, 8, 0, .8, (3, 34)); model('wtower', 1196, 590, 8, 0, 1., (4, 26)); model('wtower', 440, 580, 8, 0, 1., (4, 26))
    for i in range(7): model('flagp', 512 + i * 16, 408, 8, 0, 1.)
    model('anchor', 560, 562, 8, 0, 1., (5, 6)); building(box(540, 398, 580, 404), 2, 'marble', 'win_dark', roof='roof_white', typ=0, parapet=0, base=0); S[ras(cyl(560, 562, 14)) & (BID == 0)] = ID['marble']
    for x in range(460, 672, 21): x - 560 and [model('planter8', x, z, 8, PI_ / 2, 1., (1, 2)) for z in (398, 556)]
    # ---- running track with a pitch in the middle, assault course, shooting range
    c = Point(1344, 425); ring = LineString([(1344, 425 - 42), (1344, 425 + 42)]); S[ras(ring.buffer(46)) & ground] = ID['track_red']; S[ras(ring.buffer(36)) & ground] = ID['turf_a']; NOTREE[ras(ring.buffer(48))] = 1
    fill(box(724, 420, 726, 582), 8, 12, 'concrete'); fill(box(964, 420, 966, 582), 8, 12, 'concrete'); fill(box(726, 578, 966, 582), 8, 14, 'concrete'); lay(box(726, 556, 964, 578), 'ballast'); [lay(box(731 + i * 18, 434, 740 + i * 18, 556), 'asphalt') for i in range(13) if 740 + i * 18 < 964]; [fill(box(726, z, 964, z + 1), 13, 15, 'plank') for z in (466, 508)]; [fill(box(x, z, x + 1, z + 1), 8, 15, 'post') for z in (466, 508) for x in range(726, 966, 34)]
    for i in range(12): model('target', 740 + i * 18, 572 - (i % 4) * 34, 8, 0, 1.); 
    for i in range(12): fill(box(732 + i * 18, 424, 733 + i * 18, 432), 8, 10, 'plank'); 
    fill(box(730, 422, 960, 433), 12, 13, 'roof_green')
    for i in range(13): V[422, 730 + i * 18, 8:12] = V[432, 730 + i * 18, 8:12] = ID['post']
    LM['points']['range'] = [845, 428, 0, 1]
    # ---- fuel farm, containers, cranes, dry dock
    for i in range(6): x, z = 1022 + i % 3 * 62, 730 + i // 3 * 72; building(cyl(x, z, 17, 30), 13, 'steel_white', 'win_dark', roof='roof_white', typ=0, parapet=0, base=0); fill(box(x - 27, z - 27, x + 27, z + 27).difference(box(x - 26, z - 26, x + 26, z + 26)), 8, 10, 'concrete'); note(dict(n='', p=cyl(x, z, 17)), 0, 13)
    for x, z in ((876, 700), (876, 730), (876, 760), (906, 700), (906, 730)): fill(box(x, z, x + 24, z + 5), 8, 13, 'container')
    x0, z0, x1, z1 = [int(v) for v in NP.DOCK.bounds]; V[z1 - 3:z1, x0:x1, 3:8] = ID['steel_green']; V[z1 - 3:z1, x0:x1, 8] = ID['rail']
    for i in range(5):       # steps down the side of the dock
        V[z0 + 6 + i * 3:z0 + 9 + i * 3, x1 - 3:x1, 3:8 - i] = ID['concrete']
    for z in range(z0 + 26, z1 - 20, 9): V[z:z + 2, 1378:1386, 3:4] = ID['wood']
    c_ = np.array([1382., 806.]); ghostbox(c_, np.array([0., 1.]), 132, 15, 4, 14); ghostbox(c_ - np.array([0., 4.]), np.array([0., 1.]), 60, 12, 14, 22); model('s:ffg', 1382, 806, 9.6, 0, 1.)
    for s_ in (-1, 1): V[z0:z1 - 3:14, (x0 - 2 if s_ < 0 else x1 + 1), 8:11] = ID['post']
    model('gantry60', 1382, 780, 8, 0, 1.); [ghostbox(np.array([1382. + s_ * 26, 780.]), np.array([0., 1.]), 14, 3, 8, 34) for s_ in (-1, 1)]
    for x, z in ((760, 884), (985, 884), (1160, 884), (713, 1100), (913, 1100), (1113, 1100)): model('jib', x, z, 8, PI_, 1., (3, 18))
    # ---- helicopters and hangars at the east end of the runway
    for x in (1200, 1262, 1324, 1386): hangar(x, 214); note(dict(n='', p=box(x, 214, x + 44, 248)), 0, 13)
    LM['points']['heli'] = [[930 + i * 52, 240] for i in range(5)]
    # ---- space pad, spheres, lightning masts, silo field
    px, pz = NP.PAD; model('pad', px, pz, 8, 0, 1.); model('rocketL', px, pz, 12, 0, 1.); model('gantryL', px - 13, pz, 8, 0, 1.); fill(cyl(px, pz, 9, 24), 8, 12, 'ghost'); fill(box(px - 20, pz - 6, px - 9, pz + 6), 8, 70, 'ghost')
    for sx in (-1, 1):
        for sz in (-1, 1): model('lmast', px + sx * 46, pz + sz * 46, 8, 0, 1., (2, 80))
    for i in range(3): model('sphere', 646 + i * 21, 1306, 8, 0, 8., (7, 15))
    model('wtower', 660, 1450, 8, 0, 1.5, (5, 40)); model('radome', 340, 1420, 8, 0, .8, (6, 11)); model('radarrot', 380, 1400, 8, 1, 1.4, (2, 9))
    LM['points']['pad'] = [px, pz]; LM['points']['silos'] = [[x, z] for x, z in NP.SILOS]
    for x, z in NP.SILOS: m = ras(Point(x, z).buffer(4.4)); zz, xx = np.nonzero(m & cut); V[zz, xx, 7] = ID['ghost']; fill(cyl(x, z, 6.4, 24).difference(cyl(x, z, 5.0, 24)), 8, 9, 'concrete'); model('silo', x, z, 8, 0, 1.); [model('bollard4', x + a, z + b, 8, 0, 1.) for a, b in ((-9, 0), (9, 0), (0, -9), (0, 9))]
    fence(box(446, 1556, 684, 1734), [(565, 1734), (446, 1640)]); fence(box(286, 336, 416, 466), [(350, 336)])
    # ---- aircraft carrier: a deck to walk and take off from
    c = np.array([1540., 452.]); u = np.array([0., -1.]); ghostbox(c, u, 296, 36, 3, 18); m, sub, a_, b_ = cellmask(Polygon([(1505, 306), (1575, 306), (1575, 560), (1565, 602), (1515, 602), (1505, 580)])); t = V[sub][..., 17:20]; t[m] = ID['ghost']; V[sub][..., 17:20] = t; ghostbox(np.array([1569., 440.]), u, 34, 9, 20, 40); NOTREE[sub] |= m
    LM['ships'].append(dict(n='鐵錨號航空母艦', k='cv', x=1540, z=452, a=0, L=300, B=70, d=20, c='#8d979c')); LM['points']['deck'] = [1532, 560, 20, 0]
    up_ = lambda x: 20 if x >= 1500 else 14; [V.__setitem__((slice(446, 456), x, up_(x) - 1), ID['steel_dark']) for x in range(1492, 1506)]; [V.__setitem__((z, x, slice(8, 13)), ID['steel_dark']) for z in (446, 455) for x in (1492, 1499)]; [V.__setitem__((z, x, up_(x)), ID['rail']) for z in (446, 455) for x in range(1492, 1504)]; V[446:456, 1492, 14] = ID['rail']; LM['lifts'].append(['航空母艦', 1496.5, 451., 0., 8, 6, 2]); LM['furn'] += [('lift', 8, 1495.6, 451., 0.), ('lift', 14, 1494., 451., 0.)]      # the ship does not go up with the deck beside it
    LM['rooms'].append(('航空母艦', '飛行甲板', 0, 1540., 452., 38., 150., 0., 20, 9, 2)); LM['rooms'].append(('航空母艦', '碼頭', 0, 1496., 451., 4., 4., 0., 8, 9, 1))
    # ---- ways up to the decks of the moored ships
    for x, z, dk, sx in ((700, 1000, 12, -1), (726, 1000, 11, 1), (900, 1000, 11, -1), (1100, 1000, 13, -1), (1126, 1000, 13, 1)): gangway(x, z, dk, sx)
    # ---- vehicles on show, all real models of the page
    def row(k, x, z, n, dx, dz, a=0., r=(1.7, 2)):
        for i in range(n): model(k if isinstance(k, str) else k[i % len(k)], x + dx * i, z + dz * i, 8, a, 1., r)
    row(('v:M1A2T 戰車', 'v:M1A2T 戰車', 'v:M60A3 TTS', 'v:M60A3 TTS', 'v:CM-11 勇虎'), 190, 700, 14, 15, 0, 0.); row(('v:CM-34 雲豹', 'v:CM-33 雲豹', 'v:CM-32 雲豹 指揮車'), 190, 730, 14, 15, 0, 0.); row(('v:M109A7 自走砲', 'v:M110A2 自走砲', 'v:M109A2 自走砲'), 190, 760, 14, 15, 0, 0.); row(('v:雷霆 2000 多管火箭', 'v:海馬士 M142（國軍）', 'v:M1083 中型卡車'), 190, 792, 14, 15, 0, 0.); row(('v:悍馬車（國軍）', 'v:悍馬車（國軍）', 'v:復仇者防空車（國軍）'), 190, 826, 14, 15, 0, 0.)
    row(('v:天弓三型發射車', 'v:愛國者三型發射車'), 184, 462, 4, 20, 0, 0.); row(('v:雄風二型發射車', 'v:雄風三型發射車'), 120, 330, 5, 0, 26, PI_ / 2)
    row(('a:UH-60M 黑鷹', 'a:AH-64E 阿帕契', 'a:CH-47SD 契努克', 'a:S-70C 反潛直升機', 'a:AH-1W 超級眼鏡蛇'), 930, 240, 5, 52, 0, PI_, (3, 4)); row(('a:F-16V 毒蛇', 'a:IDF 經國號', 'a:幻象 2000-5', 'a:T-5 勇鷹'), 1222, 231, 4, 62, 0, 0., (3, 3))
    row(('a:F-35B 閃電 II', 'a:F/A-18E 超級大黃蜂', 'a:F-35B 閃電 II', 'a:S-70C 反潛直升機'), 1520, 420, 1, 0, 0); [LM['models'].append([k, x, 20, z, a, 1.]) for k, x, z, a in (('a:F-35B 閃電 II', 1566, 500, -.9), ('a:F-35B 閃電 II', 1566, 522, -.9), ('a:F/A-18E 超級大黃蜂', 1564, 478, -.9), ('a:F/A-18E 超級大黃蜂', 1566, 398, -.9), ('a:E-2K 鷹眼', 1562, 372, -.9), ('a:S-70C 反潛直升機', 1516, 586, 0))]; [ghostbox(np.array([x, z]), np.array([0., 1.]), 9, 5, 20, 23) for x, z in ((1566., 500.), (1566., 522.), (1564., 478.), (1566., 398.), (1562., 372.), (1516., 586.))]
    # ---- trees along the avenues and between the quarters
    def plant(x, z, r=3): 
        m = np.s_[int(z) - r:int(z) + r + 1, int(x) - r:int(x) + r + 1]
        if (road[m] | water[m] | (BID[m] > 0) | cut[m]).any() or V[m][..., 8:].any(): return
        TREE[m] = 1; S[m] = ID['grass']
    for x in (996, 1206): [plant(x, z) for z in range(332, 580, 15)]
    for x in range(1010, 1200, 20): plant(x, 588)
    outfit(row)
def outfit(row):
    """what makes a working platform out of the decks: one set of things for every zone"""
    ang = lambda nx, nz: math.atan2(nx, -nz)
    for (k, t, c), (x, z, a) in zip((('A', 'A 指揮情報區', '#1f5f9a'), ('B', 'B 航空作業區', '#b8860b'), ('C', 'C 防空彈藥區', '#a8322a'), ('D', 'D 軍械射擊區', '#2f7d4f'), ('D2', 'D 訓練警備區', '#2f7d4f'), ('E', 'E 生活醫療區', '#2f6fa8'), ('F', 'F 陸戰車輛區', '#5b5f3a'), ('F2', 'F 後勤研製區', '#5b5f3a'), ('H2', 'H 造艦工場區', '#3c4f63'), ('G', 'G 動力油料區', '#8a3f1f'), ('H3', 'H 乾塢維修區', '#3c4f63'), ('H', 'H 港勤碼頭區', '#3c4f63'), ('I', 'I 飛彈發射區', '#7a2f5c'), ('J', 'J 海巡前進站', '#1f6f8a'), ('K', 'K 能源採收平台', '#a85a1f'), ('W', 'H 水雷魚雷整備場', '#3c4f63')),
        ((445, 590, 0.), (905, 272, PI_), (400, 590, 0.), (722, 590, 0.), (1244, 590, 0.), (1112, 590, 0.), (190, 612, PI_), (560, 612, PI_), (860, 612, PI_), (1074, 612, PI_), (1244, 612, PI_), (812, 878, PI_), (300, 1262, PI_), (1712, 764, -PI_ / 2), (1762, 1552, 0.), (292, 905, PI_))): board(x, z, t, c, a)
    # ---- C: gun pits, shelters with munitions on trolleys, crates
    for x, z in ((280, 560), (330, 560), (380, 560), (124, 420), (124, 520)): model('aagun8', x, z, 8, ang(-1, 0) if x < 200 else ang(0, 1), 1., (4, 3))
    for x in (286, 322, 358): model('shelter8', x, 490, 8, 0, 1.); gbox(x - 5, 487, x + 5, 493, 2)
    for x, z in ((392, 480), (400, 480), (392, 490), (400, 500), (276, 480), (276, 492)): model('crate8', x, z, 8, 0, 1., (2, 3))
    # ---- A: dishes behind headquarters, seats for the parade, benches
    for x, z, a_ in ((648, 346, .5), (668, 352, .9), (652, 372, .2), (462, 346, -.6), (462, 372, -.3)): model('dish8', x, z, 8, a_, 1., (3, 6))
    for x in (478, 508, 612, 642): model('stand8', x, 402, 8, PI_, .8); gbox(x - 9, 399, x + 9, 405, 2)
    for z in range(420, 545, 24): model('bench8', 442, z, 8, PI_ / 2, 1.); model('bench8', 680, z, 8, -PI_ / 2, 1.)
    row(('v:M1A2T 戰車', 'v:CM-11 勇虎'), 462, 572, 2, 26, 0, PI_); row(('v:M109A7 自走砲', 'v:海馬士 M142（國軍）'), 622, 572, 2, 26, 0, PI_)
    # ---- D2: assault course on the west side, a roofless house for close combat on the east side, stands and floodlights
    model('climb8', 1262, 346, 8, 0, 1.); gbox(1257, 341, 1267, 351, 9); [model('rope8', 1262, z, 8, 0, 1.) for z in (366, 378)]; model('beam8', 1262, 394, 8, 0, 1.)
    for i, z in enumerate((410, 420, 430)): fill(box(1246, z, 1278, z + 1), 8, 9 + i % 2, 'plank')
    model('tyre8', 1262, 446, 8, 0, 1.); [fill(box(x, 458, x + 1, 480), 8, 9, 'plank') for x in (1250, 1256, 1262, 1268, 1274)]; model('climb8', 1262, 498, 8, PI_, 1.); gbox(1257, 493, 1267, 503, 9)
    kx, kz = 1400, 352; fill(box(kx, kz, kx + 48, kz + 128), 8, 11, 'wall_sand'); fill(box(kx + 1, kz + 1, kx + 47, kz + 127), 8, 11, 'indoor'); S[kz:kz + 128, kx:kx + 48] = ID['floor_terrazzo']; NOTREE[kz:kz + 128, kx:kx + 48] = 1
    for i in range(1, 8): z = kz + i * 16; V[z, kx + 1:kx + 47, 8:11] = ID['plank']; [V.__setitem__((z, slice(kx + o, kx + o + 2), slice(8, 11)), ID['indoor']) for o in ((7, 30) if i % 2 else (17, 40))]
    for i in range(8):
        for o in ((16, 32) if i % 2 else (22,)): V[kz + i * 16 + 1:kz + i * 16 + 16, kx + o, 8:11] = ID['plank']; q = kz + i * 16 + (4 if i % 3 else 10); V[q:q + 2, kx + o, 8:11] = ID['indoor']
    V[kz + 127, kx + 22:kx + 25, 8:11] = V[kz, kx + 22:kx + 25, 8:11] = ID['indoor']
    for i, (x, z) in enumerate(((1406, 358), (1440, 374), (1412, 392), (1436, 408), (1408, 424), (1428, 440), (1442, 456), (1410, 472))): LM['furn'].append((('crate', 'barrel', 'ammobox', 'box')[i % 4], 8, float(x), float(z), i * .7))
    for z in (388, 462): model('stand8', 1290, z, 8, ang(1, 0), .9); gbox(1288, z - 10, 1292, z + 10, 2)
    for x, z in ((1292, 340), (1396, 340), (1292, 512), (1396, 512), (450, 410), (670, 410), (450, 544), (670, 544), (900, 192), (1060, 192), (1220, 192), (1380, 192), (190, 690), (400, 690), (190, 850), (400, 850), (730, 700), (960, 850), (1246, 700), (1440, 700), (470, 1290), (650, 1290), (470, 1500), (650, 1500), (1700, 710), (1840, 710), (1700, 850), (1840, 850), (1710, 1450), (1810, 1450), (140, 910), (340, 910), (340, 1070), (140, 1070), (730, 872), (1060, 872)): model('flood8', x, z, 8, 0, 1., (1, 12))
    # ---- E: courts, seats
    for x, z in ((1152, 540),): lay(box(x - 15, z - 9, x + 15, z + 9), 'court_green'); model('hoop8', x - 14.4, z, 8, ang(1, 0), 1., (1, 3)); model('hoop8', x + 14.4, z, 8, ang(-1, 0), 1., (1, 3))
    for z in range(350, 580, 26): model('planter8', 1092, z, 8, 0, 1., (1, 2)); model('bench8', 1089, z + 12, 8, -PI_ / 2, 1.); model('bench8', 1095, z + 12, 8, PI_ / 2, 1.)
    # ---- F: filling station, washing ramp, shelters over the heavy vehicles; stores, drone field, aerial range, solar field
    model('fuelst8', 346, 652, 8, 0, 1.); gbox(340, 650, 352, 654, 2); model('shelter8', 388, 636, 8, 0, 1.2); model('crate8', 400, 660, 8, 0, 1., (2, 3)); model('crate8', 392, 660, 8, .2, 1., (2, 3))
    for x in range(190, 400, 42): model('shelter8', x + 8, 706, 8, 0, 1.6)
    for x, z in ((600, 740), (634, 740), (668, 740)): model('dpad8', x, z, 8, 0, 1.)
    for x, z, a_ in ((604, 776, .4), (634, 780, -.3), (664, 776, .8)): model('dish8', x, z, 8, a_, 1.3, (4, 8))
    for z in range(804, 850, 9): [model('solar8', x, z, 8, 0, 1.) for x in range(594, 680, 15)]
    gbox(588, 800, 676, 801, 2)
    for x, z in ((552, 690), (560, 690), (552, 702), (560, 714), (552, 740), (552, 752), (562, 790), (552, 800)): model('crate8', x, z, 8, 0, 1., (2, 3))
    # ---- H2: blocks of a hull on trestles, plates and pipes, a second big gantry
    for x, z, a_ in ((744, 720, 0), (780, 720, 0), (816, 720, 0), (744, 790, 0), (780, 790, 0)): model('hull8', x, z, 8, a_, 1.); gbox(x - 11, z - 8, x + 11, z + 8, 9)
    model('gantry60', 780, 756, 8, 0, 1.); [ghostbox(np.array([780. + s_ * 26, 756.]), np.array([0., 1.]), 14, 3, 8, 34) for s_ in (-1, 1)]
    for x, z in ((846, 720), (846, 736), (846, 752), (846, 780), (846, 796)): model('plate8', x, z, 8, 0, 1.); gbox(x - 6, z - 3, x + 6, z + 3, 1)
    for x, z in ((890, 800), (920, 800), (950, 800), (890, 826), (920, 826)): model('pipe8', x, z, 8, 0, 1.); gbox(x - 7, z - 4, x + 7, z + 4, 2)
    # ---- G: pipe bridges between the tanks, pumps
    for x in (1053, 1115): model('prack8', x, 766, 8, PI_ / 2, 1.); gbox(x - 2, 732, x + 2, 734, 4); gbox(x - 2, 798, x + 2, 800, 4)
    for x in (1010, 1040, 1160, 1190): model('pump8', x, 690, 8, 0, 1., (2, 2))
    # ---- H3: propellers, anchors with their chains, scaffolds beside the dock
    for x, z in ((1256, 680), (1256, 700), (1276, 690)): model('prop8', x, z, 8, 0, 1., (3, 4))
    for x, z in ((1256, 730), (1276, 730)): model('chain8', x, z, 8, 0, 1., (3, 1))
    model('hull8', 1300, 780, 8, 0, 1.); gbox(1289, 772, 1311, 788, 9); model('hull8', 1262, 780, 8, 0, 1.); gbox(1251, 772, 1273, 788, 9); [model('plate8', x, 820, 8, 0, 1.) for x in (1256, 1276, 1296, 1316)]; gbox(1250, 817, 1322, 823, 1)
    model('crane8', 1346, 700, 8, 1.2, 1., (3, 20)); model('crane8', 1440, 740, 8, -1.4, 1., (3, 20))
    # ---- W: mines on cradles, torpedo racks, depth charges, crates; a crane over the low yard
    for z in range(924, 1066, 20): model('mine8', 140, z, 8, 0, 1.); gbox(133, z - 2, 147, z + 2, 2); model('torp8', 176, z, 8, 0, 1.); gbox(171, z - 2, 181, z + 2, 2)
    for z in (930, 950, 1010, 1030, 1050): model('crate8', 220, z, 8, 0, 1., (2, 3)); model('crate8', 232, z + 4, 8, .1, 1., (2, 3))
    for z in (934, 1030): model('shelter8', 262, z, 8, 0, 1.4)
    model('crane8', 340, 950, 8, ang(1, .3), 1., (3, 20)); model('crane8', 340, 1020, 8, ang(1, -.3), 1., (3, 20))
    # ---- quays: goods, cranes of the offshore kind
    for x in range(240, 690, 56): model('crate8', x, 884, 8, 0, 1., (2, 3)); model('pallet8', x + 9, 886, 8, .2, 1.)
    for x, z in ((860, 886), (1060, 886)): model('crane8', x, z, 8, ang(.2, 1), 1., (3, 20))
    for x in range(560, 1340, 90): model('buoy8', x + 20, 893, 8, 0, 1., (2, 3))
    # ---- I: a shore battery of anti-ship missiles in the east, tanks for the rockets, a wall against the blast
    for i in range(5): z = 1366 + i * 38; model('asm8', 763, z, 8, ang(1, 0), 1., (5, 5)); fill(box(752, z + 17, 774, z + 19), 8, 11, 'concrete')
    for x, z in ((660, 1380), (672, 1380), (684, 1380), (660, 1396), (672, 1396), (684, 1396)): model('tankv8', x, z, 8, 0, 1., (4, 16))
    for x, z in ((320, 1380), (344, 1380), (320, 1460), (344, 1460), (230, 1400), (254, 1400)): model('stack8', x, z, 8, 0, 1.); gbox(x - 6, z - 3, x + 6, z + 3, 5)
    for x in range(330, 420, 15): [model('solar8', x, z, 8, 0, 1.) for z in (1680, 1690, 1700)]
    for x, z in ((170, 1390), (170, 1430), (170, 1470)): model('shelter8', x, z, 8, 0, 1.3)
    row(('v:雷霆 2000 多管火箭', 'v:海馬士 M142（國軍）'), 330, 1560, 4, 22, 0, PI_)
    # ---- J: the coast guard station
    hall8('海巡前進站', (1712, 716, 1772, 734), 3, 4, 'white', 'win_blue', [(('reception', .47, .47, 9, .75, -PI_ / 2), ('seat', .15, .35, 5, .3, 0), ('seat', .6, .85, 5, .3, 0), ('flags', .4, .6, 12, .9, -PI_ / 2), ('warmap', .7, .7, 9, .55, 0), ('uniform', .08, .3, 3, .93, -PI_ / 2), ('tvwallL', .2, .8, 18, .06, PI_ / 2)), dict(step=9., rooms=(('勤務指揮中心', 'radio'), ('登檢裝備室', 'store'), ('偵訊室', 'office'), ('海圖室', 'meet'), ('證物庫', 'evid'), ('洗手間', 'wc'))), dict(step=9., rooms=(('待命寢室', 'bunk'), ('站長室', 'chief'), ('交誼廳', 'lounge'), ('浴室', 'bath')))], ['受理大廳', '勤務指揮樓層', '待命樓層'])
    hall8('海巡艇庫', (1790, 716, 1834, 744), 1, 9, 'steel_white', 'win_dark', [(('workb', .06, .94, 5, .93, -PI_ / 2), ('toolcart', .1, .9, 9, .2, 0), ('engine', .2, .8, 15, .5, 0), ('shelf', .1, .9, 6, .05, PI_ / 2))], ['艇庫'], roof='roof_blue', roofk='g', bw_=None, wy=(4, 6.4))
    model('helo8', 1736, 820, 8, 0, 1.); model('radarrot', 1786, 712, 8, 0, 1.4, (2, 9)); model('lattice', 1842, 720, 8, 0, .8, (3, 34)); model('davit8', 1838, 800, 8, ang(1, 0), 1., (3, 5)); model('davit8', 1838, 826, 8, ang(1, 0), 1., (3, 5)); model('crane8', 1800, 846, 8, ang(0, 1), 1., (3, 20)); [model('crate8', x, 760, 8, 0, 1., (2, 3)) for x in (1806, 1816, 1826)]; model('a:S-70C 反潛直升機', 1736, 820, 8, PI_ / 2, 1., (3, 4))
    # ---- K: the gas platform
    hall8('能源平台控制樓', (1706, 1446, 1744, 1464), 3, 4, 'steel_white', 'win_teal', [(('panel', .08, .92, 3, .94, -PI_ / 2), ('radarc', .1, .9, 3.2, .4, -PI_ / 2), ('uniform', .1, .9, 4, .08, PI_ / 2)), dict(step=8., rooms=(('工作人員寢室', 'bunk'), ('餐廳', 'lounge'), ('浴室', 'bath'), ('洗衣房', 'laundry'))), dict(step=8., rooms=(('中央控制室', 'radio'), ('會議室', 'meet'), ('辦公室', 'office')))], ['設備層', '生活層', '控制層'])
    model('derrick8', 1784, 1500, 8, 0, 1.); gbox(1776, 1492, 1792, 1508, 14); model('flare8', 1812, 1448, 8, ang(1, -1), 1., (2, 20))
    for x, z in ((1726, 1492), (1726, 1524), (1754, 1524)): model('proc8', x, z, 8, 0, 1.); gbox(x - 9, z - 6, x + 9, z + 6, 11)
    for x in (1758, 1770): model('tankv8', x, 1478, 8, 0, 1., (4, 16))
    model('crane8', 1796, 1548, 8, ang(-.3, 1), 1., (3, 20)); model('helo8', 1790, 1470, 8, 0, .8)
    # ---- L: the four towers of the outer air defence
    for p in NP.TOWERS: x0, z0 = int(p.bounds[0]), int(p.bounds[1]); building(box(x0 + 9, z0 + 9, x0 + 23, z0 + 23), 9, 'concrete', 'win_dark', roof='steel_dark', typ=2, per=3.4, ww=1.8, fh=4, wy=(1.6, 2.6), base=0); model('ciws8', x0 + 16, z0 + 16, 8 + 8, 0, 1.); model('mast', x0 + 21, z0 + 11, 8 + 8, 0, .8); model('aagun8', x0 + 5, z0 + 26, 8, ang(-1, 0), .8, (3, 3)); model('crate8', x0 + 27, z0 + 5, 8, 0, 1., (2, 3))
    # ---- rails on every high edge, and the steel under it: a frame of piles and braces each sixteen metres
    L_ = NP.lift(W, D); hi = ~water & ~plat & (L_ > 5.9); edge = hi & nd.binary_dilation(water); gap = lambda x, z: any(a <= x <= b and c <= z <= d for a, b, c, d in ((1488, 1502, 444, 457), (1486, 1504, 764, 796), *((p.bounds[0], p.bounds[2], 894, 902) for p in NP.PIERS), (1742, 1768, 850, 864), (1750, 1770, 1552, 1564), (530, 540, 900, 1060), (700, 1330, 896, 902)))
    for z, x in zip(*np.nonzero(edge)):
        if not gap(x, z) and not road[z, x] and V[z, x, 8] == 0: V[z, x, 8] = ID['rail']
    n = 0
    for p in polys(NP.LAND_.union(box(140, 140, 886, 278))):
        C_ = np.array(p.exterior.coords); C_ = C_[::-1] if p.exterior.is_ccw else C_
        for a, b in zip(C_[:-1], C_[1:]):
            d = b - a; l = float(np.hypot(*d))
            if l < 9: continue
            d = d / l; nx, nz = -d[1], d[0]; k = max(1, round(l / 16))
            for i in range(k):
                q = a + d * l * (i + .5) / k; zi, xi = int(q[1] - nz * 2), int(q[0] - nx * 2)
                if L_[min(D - 1, max(0, zi)), min(W - 1, max(0, xi))] < 5.9: continue
                LM['models'].append(['pfedge', round(float(q[0]), 2), 14., round(float(q[1]), 2), round(math.atan2(nx, -nz), 4), 1.]); n += 1
    say('edge frames', n)
def fence(p, gaps=()):
    r = p.exterior
    for s in np.arange(0, r.length, .5):
        q = r.interpolate(s); x, z = int(q.x), int(q.y)
        if any(math.hypot(q.x - a, q.y - b) < 7 for a, b in gaps) or road[z, x] or BID[z, x]: continue
        V[z, x, 8] = ID['rail']; NOTREE[z, x] = 1
