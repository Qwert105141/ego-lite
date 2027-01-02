"""Second half of a block: paint, kerbs, distances to edges, straight walls, columns to runs; merges the seam with the harbour map."""
import time
from scipy import ndimage as nd
from src import *
from reuse import take
def finish(out, K, L, LM, a, edges, ST, rng, t0):
    from c5_region import ID, M, NAMES, FURN, B
    g, S, V, H, DF, sea, river, top, home, road, rail, foot, tun, dk, wet, D1, D2 = (a[k] for k in ('g', 'S', 'V', 'H', 'DF', 'sea', 'river', 'top', 'home', 'road', 'rail', 'foot', 'tun', 'dk', 'wet', 'D1', 'D2')); w = g.shape[0]; X0, Z0, YB = out['x0'], out['z0'], out['YB']; e, loc, md, cf, cr, cw, PA, PB, hA, hB = edges; N = ST['N']; BID, EID, WB = K['BID'], K['EID'], K['WB']; win = box(1, 1, w - 1, w - 1)
    E = 8 + g; HG = np.round(E).astype(int) - 1; HF = np.clip(np.round((E - np.round(E)) * 16), -8, 7).astype(int); HG[sea] = 1; HF[sea] = 0
    if river.any(): HG = np.where(river, np.maximum(top - 2, 1), HG); HF[river] = 0
    wall = WB | nd.binary_dilation(wet, iterations=2) & ~wet & (a['quay'] | road)
    # ---------------------------------------------------------------- paint
    LN = [list(q) for q in LM['lines']]; CB = []; ln_ = lambda p, q, d, c: LN.append([p[0], p[1], q[0], q[1], d, c]); okp = lambda x, z: 1 < x < w - 1 and 1 < z < w - 1
    def deck_code(x, z, h):
        x, z = int(min(w - 1, max(0, x))), int(min(w - 1, max(0, z))); return 8 if np.isfinite(D2[z, x]) and abs(D2[z, x] - h) < 1.5 else 4
    def solid(g_, d, c, code):
        P = np.array(g_.simplify(.1).coords)
        for p, q in zip(P[:-1], P[1:]): okp(*p) and okp(*q) and ln_(p, q, d, c + code)
    def dash(g_, on, off, d, c, code):
        t = 1.
        while t < g_.length - 1: p, q = g_.interpolate(t), g_.interpolate(min(t + on, g_.length)); okp(p.x, p.y) and okp(q.x, q.y) and ln_((p.x, p.y), (q.x, q.y), d, c + code); t += on + off
    RU = unary_union(L['road']); RIN = RU.buffer(-.25); sg = N['sg'][e]; wide = ~cf & ~cr & (cw > 5.5); J = np.r_[PA[wide], PB[wide]]; inter = Polygon(); nid = np.r_[N['A'][e[wide]], N['B'][e[wide]]]
    if len(nid): u, k, c = np.unique(nid, return_index=True, return_counts=True); k = k[c > 2]; cwid = np.r_[cw[wide], cw[wide]][k]; inter = unary_union(list(shapely.buffer(shapely.points(J[k]), cwid / 2 + 4))) if len(k) else inter
    xw = [shapely.transform(ST['SG'][k], lambda c: c - [X0, Z0]) for k in ST['SGT'].query(box(X0, Z0, X0 + w, Z0 + w)) if N['segs'][k]['s'] == 'crosswalk']; xz = unary_union([q.buffer(2.6) for q in xw]) if xw else Polygon()
    for s in np.unique(sg).tolist():
        r = N['segs'][s]
        if r['foot'] or r['s'] in ('parking_aisle', 'driveway') or not r['rail'] and r['w'] < 5.5: continue
        for deck in (0, 1):
            k = (sg == s) & ((md == 2) == bool(deck))
            if not k.any(): continue
            for q in lines(shapely.line_merge(shapely.multilinestrings(list(loc[k])))):
                code = deck_code(*q.interpolate(.5, normalized=True).coords[0], float(np.median((hA[k] + hB[k]) / 2))) if deck else 0
                if r['rail']:
                    for o in (-.55, .55):
                        for u in lines(q.offset_curve(o)): solid(u, 8, 2, code)
                    continue
                for q in lines(q.difference(inter).difference(xz)):
                    if q.length < 5: continue
                    hw = r['w'] / 2; off_ = lambda o: [u for l in lines(q.offset_curve(o)) for u in (lines(l.intersection(RIN)) if not deck else [l])] if abs(o) > .01 else [q]
                    if r['ow']:
                        n = max(1, int(round((r['w'] - .6) / 3.4)))
                        for t in range(1, n):
                            for u in off_(-hw + .3 + (r['w'] - .6) * t / n): dash(u, 4, 6, 11, 0, code)
                    elif r['w'] > 6.4:
                        n = max(1, int(round((hw - .5) / 3.4)))
                        if r['c'] in ('primary', 'secondary') or n > 1:
                            for o in (-.18, .18):
                                for u in off_(o): solid(u, 11, 1, code)
                            for t in range(1, n):
                                for o in (-1, 1):
                                    for u in off_(o * (hw - .3) * t / n): dash(u, 4, 6, 11, 0, code)
                        elif r['c'] == 'tertiary': solid(q, 12, 1, code)
                        else: dash(q, 4, 4, 11, 1, code)
                    if r['w'] > 7 or deck and r['w'] > 5.5:
                        for o in (-hw + .45, hw - .45):
                            for u in off_(o): u.length > 3 and solid(u, 12, 0, code)
    EMB = shapely.transform(unary_union([]), lambda c: c); band = RU.buffer(-.3)
    for q in xw:
        for q in lines(q.intersection(band)):
            t = .5
            while t < q.length - .3:
                p, r = q.interpolate(t), q.interpolate(min(q.length, t + .5)); d = np.array([r.x - p.x, r.y - p.y]); l = np.hypot(*d)
                if l > .1 and okp(p.x, p.y): n = np.array([-d[1], d[0]]) / l * 1.5; ln_((p.x - n[0], p.y - n[1]), (p.x + n[0], p.y + n[1]), 42, 0)
                t += .95
    for c in LM['courts']:
        ca, sa = math.cos(c['a']), math.sin(c['a']); P_ = [(c['x'] + u * ca - v * sa, c['z'] + u * sa + v * ca) for u, v in ((-c['L'] / 2, -c['W'] / 2), (c['L'] / 2, -c['W'] / 2), (c['L'] / 2, c['W'] / 2), (-c['L'] / 2, c['W'] / 2))]
        for k in range(4): ln_(P_[k], P_[(k + 1) % 4], 6, 0)
        ln_(((P_[0][0] + P_[1][0]) / 2, (P_[0][1] + P_[1][1]) / 2), ((P_[2][0] + P_[3][0]) / 2, (P_[2][1] + P_[3][1]) / 2), 6, 0)
    for x0, z0, x1, z1, d, c in LN:      # block style wears its paint in the cells
        if d < 9 or d > 60 or c > 1: continue
        n = int(max(1, np.hypot(x1 - x0, z1 - z0) / .6)); t = np.linspace(0, 1, n + 1); x, z = (x0 + (x1 - x0) * t).astype(int), (z0 + (z1 - z0) * t).astype(int); k = S[z, x] == ID['asphalt']; S[z[k], x[k]] = ID['asphalt_w' if c == 0 else 'asphalt_y']
    # ---------------------------------------------------------------- street lamps, single trees, pylons
    free = lambda x, z: 3 < x < w - 4 and 3 < z < w - 4 and not (wet[z, x] or road[z, x] or rail[z, x] or BID[z, x] or tun[z, x] or V[z, x, max(0, HG[z, x] + 1):].any())
    for s in np.unique(sg[wide & (md != 4)]).tolist() if wide.any() else []:
        r = N['segs'][s]
        if r['s'] in ('parking_aisle', 'driveway') or r['c'] in ('service', 'unknown', 'track'): continue
        st = 46 if r['c'] in ('primary', 'secondary', 'tertiary', 'trunk', 'motorway') else 74
        for deck in (0, 1):
            k = (sg == s) & ((md == 2) == bool(deck)) & (md != 4)
            if not k.any(): continue
            for q in lines(shapely.line_merge(shapely.multilinestrings(list(loc[k])))):
                for t in np.arange(10, q.length, st):
                    a_, b_ = q.interpolate(t), q.interpolate(t + 1); d = np.array([b_.x - a_.x, b_.y - a_.y]); l = np.hypot(*d)
                    if l < .2: continue
                    d /= l
                    for o_ in ((r['w'] / 2 + 1.2, r['w'] / 2 + 2.2) if not deck else (r['w'] / 2 - .1,)):
                        x, z = int(a_.x - d[1] * o_), int(a_.y + d[0] * o_)
                        if deck:
                            if 3 < x < w - 4 and 3 < z < w - 4 and dk[z, x]: LM['lamps'].append([x, int(round(8 + D1[z, x] - YB)) + 5, z, int(round(8 + D1[z, x] - YB)), int(round(math.degrees(math.atan2(-d[0], d[1]))))]); break
                        elif free(x, z) and not dk[z, x]: y = HG[z, x] + 1; V[z, x, y:y + 5] = ID['post']; V[z, x, y + 5] = ID['lamp']; LM['lamps'].append([x, int(y) + 5, z]); break
    TR = []; one, n1 = nd.label(a['veg'] & ~np.isin(S, (ID['forest'], ID['bush'])) & ~K['NOTREE'])
    if n1:
        ar = np.bincount(one.ravel()); cm = nd.center_of_mass(one > 0, one, np.arange(1, n1 + 1))
        for q, (z, x) in enumerate(cm, 1):
            if 9 <= ar[q] <= 110 and free(int(x), int(z)): R = min(4.2, math.sqrt(ar[q] / math.pi) * 1.05); TR.append((x + .5, z + .5, min(255, int(R * 30)), int(2 + (q * 7) % 3), min(255, int(R * .85 * 20)), (q * 5) % 4 if R > 1.8 else 4))
    LM['trees'] = TR
    w_ = g.shape[0]
    for x, y, z, an, l, dy in ST['PWL']:
        if 0 <= x - X0 < w_ and 0 <= z - Z0 < w_: LM['props'].append(('span', x - X0, y - out['YB'], z - Z0, an, l, dy))
    for x, z in LM.get('pyl', []):
        PL = [l for l in ST['PW'] if l.distance(Point(x + X0, z + Z0)) < 8]; an = 0.
        if PL: t = PL[0].project(Point(x + X0, z + Z0)); p, q = PL[0].interpolate(max(0, t - 20)), PL[0].interpolate(t + 20); an = math.atan2(q.y - p.y, q.x - p.x)
        LM['props'].append(('pylon', x, 8 + float(g[int(z), int(x)]), z, an))
    # ---------------------------------------------------------------- kerbs
    k = wide & np.isin(md, (0, 1)) & np.array([N['segs'][s]['s'] != 'parking_aisle' for s in sg], bool) if len(e) else np.zeros(0, bool)
    if k.any():
        keep = unary_union(list(shapely.buffer(loc[k], cw[k] / 2 + 5, cap_style='flat'))).difference(xz).intersection(win); rd = road
        for p in L['road']:
            for ring in [p.exterior, *p.interiors]:
                for q in lines(LineString(ring.coords).simplify(.12).intersection(keep)):
                    if q.length < 1.5: continue
                    c = np.array(q.coords)
                    for p0, p1 in zip(c[:-1], c[1:]):
                        l = np.hypot(*(p1 - p0))
                        if l < .05: continue
                        n_ = max(1, int(l // 3)); t = p0 + (p1 - p0) * (np.arange(n_ + 1) / n_)[:, None]; m = (t[:-1] + t[1:]) / 2; nn = np.array([p1[1] - p0[1], p0[0] - p1[0]]) / l; sd_ = [rd[np.clip(q_[:, 1], 0, w - 1).astype(int), np.clip(q_[:, 0], 0, w - 1).astype(int)] for q_ in (m - nn * 1.3, m + nn * 1.3)]; solo = ~(sd_[0] & sd_[1]) & ~dk[np.clip(m[:, 1], 0, w - 1).astype(int), np.clip(m[:, 0], 0, w - 1).astype(int)]; z = 0
                        while z < n_:
                            y = z
                            while y < n_ and solo[y]: y += 1
                            if y > z: CB.append((*t[z], *t[y]))
                            z = y + 1
    # ---------------------------------------------------------------- distance to the road edge and to the edge of hard ground, half-metre accuracy
    ex = road & ~tun & ~dk & ~K['ras'](RU.buffer(.3)); ex = nd.binary_opening(ex, structure=np.ones((3, 3))); from rasterio import features as rf; from shapely.geometry import shape
    EX = [shape(q).buffer(.9).simplify(.7).buffer(-.9) for q, v in rf.shapes(ex.astype('u1'), mask=ex) if v] if ex.any() else []; RR = ras([*L['road'], *polys(unary_union(EX))] if EX else L['road'], w=w, d=w, k=3); dr = (nd.distance_transform_edt(RR) - nd.distance_transform_edt(~RR))[1::3, 1::3] / 3 if RR.any() else np.full((w, w), -9.)
    hard = np.isin(S, [ID[n] for n in ('grass', 'drygrass', 'dirt', 'forest', 'rock', 'mud', 'bush', 'infield', 'rock_dark')])
    if wet.any() and not wet.all(): ix = nd.distance_transform_edt(wet, return_distances=False, return_indices=True); hard = hard[ix[0], ix[1]]
    G_ = nd.distance_transform_edt(~hard) - nd.distance_transform_edt(hard) if hard.any() and not hard.all() else np.where(hard, -9., 9.); G_ -= np.sign(G_) * .5; sdf = np.stack([np.clip(np.round(128 + dr / 5.3125 * 255), 0, 255), np.clip(np.round(128 + nd.gaussian_filter(G_, .7) / 5.3125 * 255), 0, 255)], -1).astype('u1')
    # ---------------------------------------------------------------- corners pulled onto the exact outlines
    K['DX'] = np.zeros((w + 1, w + 1, 2), 'f4'); K['DB'] = np.full((w + 1, w + 1), 9., 'f4'); take('s7_export.py', ['straighten'], K); st = K['straighten']
    for p, n in K['out']:
        x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - 1)), int(max(1, math.floor(z0) - 1)); x1, z1 = int(min(w - 1, math.ceil(x1) + 1)), int(min(w - 1, math.ceil(z1) + 1))
        if x1 - x0 < 2 or z1 - z0 < 2: continue
        m = BID[z0:z1, x0:x1] == n; st(p, m, None, x0, z0)
        if n in K['PAR']:
            q = p.buffer(-1.25, join_style='mitre')
            if not q.is_empty: st(q, nd.binary_erosion(m, structure=np.ones((3, 3))), None, x0, z0, 1.2)
    for p, m, x0, z0 in K['FINE']: st(p, m, None, x0, z0, .9)
    if dk.any():      # edges of the bridges along the lanes that carry them
        bd = md == 2; DU = unary_union(list(shapely.buffer(loc[bd], (cw[bd] + np.where(cf[bd], .6, 1)) / 2, quad_segs=3))).buffer(.6).buffer(-.6)
        for p in polys(DU): x0, z0, x1, z1 = p.bounds; x0, z0, x1, z1 = int(max(1, x0 - 2)), int(max(1, z0 - 2)), int(min(w - 1, x1 + 2)), int(min(w - 1, z1 + 2)); x1 > x0 + 2 and z1 > z0 + 2 and st(p, dk[z0:z1, x0:x1], None, x0, z0)
    for k, m in (('sea', sea), ('inland', river)):
        for p in L[k]: x0, z0, x1, z1 = p.bounds; x0, z0, x1, z1 = int(max(1, x0 - 2)), int(max(1, z0 - 2)), int(min(w - 1, x1 + 2)), int(min(w - 1, z1 + 2)); x1 > x0 + 2 and z1 > z0 + 2 and st(p, m[z0:z1, x0:x1], None, x0, z0)
    disp = np.clip(np.round(K['DX'] * 64), -127, 127).astype('i1')
    if wet.any() and not wet.all(): d, ix = nd.distance_transform_edt(wet, return_indices=True); ring = wet & (d < 2.3); S[ring] = S[ix[0][ring], ix[1][ring]]
    # ---------------------------------------------------------------- columns to runs
    z, x = np.nonzero(V.any(2)); v = V[z, x]; v[np.arange(H)[None] <= HG[z, x][:, None]] = 0; d = np.diff(np.pad(v, ((0, 0), (1, 1))).astype('i2'), axis=1) != 0; r, y = np.nonzero(d); same = np.zeros(len(r), bool); same[:-1] = r[1:] == r[:-1]; k = np.nonzero(same)[0]; i_ = v[r[k], y[k]]; u = i_ > 0; k, i_ = k[u], i_[u]; runs = [x[r[k]], z[r[k]], y[k] + YB, y[k + 1] - y[k], i_.astype(int)]
    while (runs[3] > 250).any():      # a run is at most 255 long
        k = runs[3] > 250; more = [q[k].copy() for q in runs]; more[2] += 250; more[3] -= 250; runs[3][k] = 250; runs = [np.r_[p, q] for p, q in zip(runs, more)]
    k = np.lexsort((runs[0], runs[1])); runs = [q[k] for q in runs]
    # ---------------------------------------------------------------- lists, in metres of the whole map
    sh = np.array([X0, Z0]); F = np.array(K['FAC'], float).reshape(-1, 18); F[:, :4] += np.tile(sh, 2); F[:, 4] += YB; A_ = lambda r, n: np.array(r, float).reshape(-1, n); LN = A_(LN, 6); LN[:, :4] += np.tile(sh, 2); CB = A_(CB, 4) + np.tile(sh, 2); FI = {n: k for k, n in enumerate(FURN)}; tau = 2 * math.pi; ang = lambda a: int(round((a % tau) / tau * 256)) % 256
    TT = A_(LM['trees'], 6); TT[:, :2] += sh; o = dict(out, HG=HG + np.where(sea, 0, YB), HF=HF, S=S, EID=EID.astype('u4'), sdf=sdf, disp=disp, wall=wall, runs=runs, fac=F, line=LN, curb=CB, DF=DF, tree=TT, furn=[(FI[k], int(y) + YB, x + X0, z + Z0, ang(t)) for k, y, x, z, t in LM['furn'] if k in FI], quad=[(c, [(x + X0, z + Z0) for x, z in p]) for c, p in LM['quads']], door=[(x + X0, z + Z0, int(y) + YB, ang(t), k, int(h * 10)) for x, z, y, t, k, h in LM['doors']],
        room=[(b, n, num, x + X0, z + Z0, u, v_, ang(t), int(y) + YB, h, f) for b, n, num, x, z, u, v_, t, y, h, f in LM['rooms']], lamps=[[int(l[0]) + X0, int(l[1]) + YB, int(l[2]) + Z0, *([int(l[3]) + YB if l[3] >= 0 else -1, l[4]] if len(l) > 3 else [])] for l in LM['lamps']], signs=[dict(s, p=[round(s['p'][0] + X0, 2), round(s['p'][1] + YB, 2), round(s['p'][2] + Z0, 2)]) for s in LM['signs']],
        lifts=[[l[0], round(l[1] + X0, 2), round(l[2] + Z0, 2), l[3], int(l[4]) + YB, *map(int, l[5:])] for l in LM['lifts']], courts=[dict(c, x=round(c['x'] + X0, 2), z=round(c['z'] + Z0, 2), y=c['y'] + YB) for c in LM['courts']], marks=[dict(m, x=round(m['x'] + X0, 1), z=round(m['z'] + Z0, 1), y=round(m['y'] + YB, 1)) for m in LM['marks']], roofs=[[round(r[0] + X0, 2), round(r[1] + Z0, 2), *r[2:5], int(r[5]) + YB] for r in LM['roofs']], props=[[k, round(x + X0, 2), round(y + YB, 2), round(z + Z0, 2), round(t, 3), *r] for k, x, y, z, t, *r in LM['props']], home=home, bid=BID)
    o['t'] = time.time() - t0; return o
