# executed inside vox.py after landmarks.py: places of the wider map, and what each sheet builds besides its houses
def rooftop_plant(p, base, h):      # ducts, cooling towers and a pipe bridge on the roof of a factory hall
    if base is None: return
    q = p.buffer(-7)
    if q.is_empty: return
    for r in polys(q):
        x0, z0, x1, z1 = [int(v) for v in r.bounds]; y = 8 + base + h - 1
        for z in range(z0 + 6, z1 - 10, 26):
            for x in range(x0 + 6, x1 - 16, 30):
                if r.contains(box(x, z, x + 13, z + 8)): k = int(hsh(x + X0, z + Z0, 9) * 4); V[z:z + 8, x:x + 13, y:y + 3 + k] = ID[('steel_white', 'louver_gray', 'wall_gray', 'steel_dark')[k]]
def stadium(b):
    """the national stadium: a bowl of seats that opens to the south and a solar roof that runs out into a long tail"""
    p = b['p']; m, sub, x0, z0 = cellmask(p); m &= ~water[sub]; z, x = np.nonzero(m); X, Z = x + x0, z + z0; c = np.array((4343. - X0, 6018. - Z0)); R_ = np.c_[X + .5, Z + .5] - c; fld = np.hypot(R_[:, 0] / 46., R_[:, 1] / 74.); rim_ = np.hypot(R_[:, 0] / 102., R_[:, 1] / 138.); tail = (R_[:, 1] > 92) & (R_[:, 0] > 62); along = np.clip(np.hypot(R_[:, 0] - 92, R_[:, 1] - 92) / 190., 0, 1)
    d = np.maximum(0, (fld - 1) * 52); seat = np.round(np.clip(1 + d * .5, 1, 19)).astype(int); deep = nd.distance_transform_edt(m)[z, x]; west = np.clip(-R_[:, 0] / 110 * .5 + .5, 0, 1); top = np.where(tail, 20 - 15 * along, 24 + 9 * west + 3.2 * np.sin(np.clip(deep / 22, 0, 1) * math.pi / 2) - 2 * (deep < 3)); top = np.round(top).astype(int); g[sub][m] = 0; BID[sub][m] = nb + 1; S[sub][m] = ID['paver']; col = np.array([ID['seat_org'], ID['seat_red'], ID['seat_gray'], ID['seat_org']])[((np.arctan2(R_[:, 1], R_[:, 0]) * 9).astype(int)) % 4]; aisle = (np.round(np.arctan2(R_[:, 1], R_[:, 0]) * 62).astype(int) % 9) == 0; back = deep < 2
    for a, c_, s_, t, tl, k, ai, bk, d_ in zip(X, Z, seat, top, tail, col, aisle, back, d):
        V[c_, a, 8 + t] = ID['roof_pv']; V[c_, a, 7 + t] = ID['steel_white'] if (a + c_) % 6 == 0 or bk else 0
        if tl:
            if bk and (a + c_) % 9 == 0: V[c_, a, 8:8 + t] = ID['steel_white']
            continue
        if bk:
            if (a * 2 + c_) % 7 < 2: V[c_, a, 8:8 + t] = ID['steel_white']
            continue
        if d_ < 1.2: V[c_, a, 8:10] = ID['concrete']; continue
        V[c_, a, 8:8 + s_] = ID['concrete']; V[c_, a, 7 + s_] = ID['stair'] if ai else k
    for s, e in ((-1, 0), (0, -1), (-.7, -.7), (.9, -.4)):      # ways in under the stands
        for t in np.arange(40, 125, .5):
            for w_ in np.arange(-2.5, 2.6, .5):
                q = c + np.array((s, e)) * t + np.array((-e, s)) * w_; a, c_ = int(q[0]), int(q[1])
                if 0 < a < W and 0 < c_ < D and BID[c_, a] == nb + 1 and V[c_, a, 11]: V[c_, a, 8:12] = 0
                elif 0 < a < W and 0 < c_ < D and BID[c_, a] == nb + 1: V[c_, a, 8:12] = np.where(V[c_, a, 8:12] == ID['steel_white'], V[c_, a, 8:12], 0)
    globals()['nb'] = nb + 1; WB[sub] |= m; NOTREE[sub] |= nd.binary_dilation(m, iterations=3); FINE.append((p, m, x0, z0)); return 0, 36
SPEC['高雄國家體育場'] = stadium
def walls_out():      # the walls of the old town beyond the sheet of the lake
    for r in inf:
        if r['class'] != 'city_wall': continue
        for p in (polys(r['g']) if r['g'].area else [r['g'].buffer(2.3, cap_style='flat')]):
            for q in polys(p.difference(roadU_).simplify(.3)):
                if q.area > 14: building(q, 6, 'rock', 'win_dark', roof='concrete', typ=0)
def extra_structures():
    if MODE == 'L':
        pond_decks(); pond_landmarks(); confucius(); old_city(); parks()
        if os.path.exists('lakebase.py'): exec(open('lakebase.py').read(), globals()); lakebase()
        e = LAKE.buffer(3.2).exterior      # along the lakeside walk
        for t in np.arange(0, e.length, 27): p = e.interpolate(t); lamp(p.x, p.y, 5)
        for u, v in ((-14, 10), (14, 10), (-14, -42), (14, -42), (-14, 30), (14, 30)): lamp(*court(u, v), 4)
    else: walls_out()
