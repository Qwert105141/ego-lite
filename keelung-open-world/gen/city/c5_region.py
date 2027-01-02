"""One block of 1024 x 1024 m of the city as voxel columns and exact lists, in the format pack.py cuts into packs.

Everything is worked out on the block plus a margin of 112 m, so neighbouring blocks agree along their common edge. y = 8 + height above the quay."""
import collections, json, sys, time
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from src import *
from reuse import GEN, take
B, M = 1024, 112; w = B + 2 * M; QUAY = 2.3
NAMES = json.load(open(f'{GEN}/names.json')); ID = {n: i for i, n in enumerate(NAMES)}; FURN = json.load(open(f'{GEN}/furn.json')); E3 = np.ones((3, 3))
S_ = {}      # everything that is loaded once per process
def setup():
    a = f'{CD}/arr/'; N = pickle.load(open(a + 'net.pkl', 'rb')); R = pickle.load(open(a + 'road.pkl', 'rb')); T = pickle.load(open(a + 'trace.pkl', 'rb')); W = pickle.load(open(a + 'water.pkl', 'rb')); BL = pickle.load(open(a + 'build.pkl', 'rb')); mrt = np.isin(N['sg'], [i for i, t in enumerate(N['segs']) if t['name'] and '捷運' in t['name']]); MR = unary_union(list(shapely.buffer(shapely.linestrings(np.stack([N['X'][N['A'][mrt]], N['X'][N['B'][mrt]]], 1)), 2.6))) if mrt.any() else None; n_ = len(mrt); N.update({k: v[~mrt] for k, v in list(N.items()) if isinstance(v, np.ndarray) and len(v) == n_}); lu, inf = load('land_use'), load('infrastructure')
    s4 = np.load(os.environ['KL_GEO'] + '/s4a.npz'); layer = lambda v: (np.array(list(v)), shapely.STRtree(list(v))); g = lambda L, f: [q for r in L if r['g'].area > 0 and f(r) for q in polys(r['g'].buffer(0))]
    S_.update(N=N, EL=shapely.linestrings(np.stack([N['X'][N['A']], N['X'][N['B']]], 1)), B=BL, lv=W['lv'], G4=np.load(a + 'ground4.npy').astype('f4'), hm=np.where(s4['troof'], s4['hill'], np.where(s4['water'], np.nan, s4['g'])), tiles={(int(t[0]), int(t[1])) for t in pickle.load(open(f'{CD}/tiles.pkl', 'rb'))}, inf=inf, lu=lu)
    S_['park'] = parked(N)
    S_['PW'] = [r['g'] for r in inf if r['class'] in ('power_line', 'minor_line') and r['g'].geom_type == 'LineString']; S_['PWL'] = spans(inf, S_['G4']); S_['SG'] = [s['g'] for s in N['segs']]; S_['SGT'] = shapely.STRtree(S_['SG']); S_['ET'] = shapely.STRtree(S_['EL']); S_['BT'] = shapely.STRtree([b['p'] for b in BL]); ln = lambda f, k: [r['g'].buffer(k) for r in inf if f(r) and r['g'].geom_type == 'LineString']
    S_['L'] = {k: layer(v) for k, v in dict(road=R['road'], rail=R['rail'], foot=R['foot'], sea=W['sea'], inland=W['inland'], parking=T['parking'] + g(inf, lambda r: r['class'] in ('parking', 'motorcycle_parking', 'bus_station')), school=T['school'] + g(lu, lambda r: r['class'] in ('school', 'university', 'college')), sport=T['sport'], green=T['green'] + g(lu, lambda r: r['class'] in ('park', 'grass', 'garden', 'recreation_ground', 'village_green', 'cemetery', 'grave_yard')),
        ind=g(lu, lambda r: r['class'] in ('industrial', 'brownfield', 'construction', 'railway')), plaza=g(lu, lambda r: r['class'] in ('plaza', 'pedestrian', 'marina')), pier=g(inf, lambda r: r['class'] in ('pier', 'quay')) + ln(lambda r: r['class'] in ('pier', 'quay'), 2), mole=g(inf, lambda r: r['class'] in ('breakwater', 'groyne')) + ln(lambda r: r['class'] in ('breakwater', 'groyne'), 4), pitch=g(lu, lambda r: r['class'] in ('pitch', 'track')), deck=T['bridge']).items()}
def parked(N):
    """trains standing in the yard of 七堵: on its sidings, clear of the lines in use"""
    import json, math
    try: R = json.load(open(os.path.join(os.path.dirname(GEN), 'web', 'roads.json'))).get('r') or []
    except OSError: R = []
    LN = [LineString(np.cumsum(np.array(r['p']).reshape(-1, 3), 0)[:, :2] / 10) for r in R]; Y = box(-2250, 6450, -1400, 7330); H = (N['X'], N['h']); T = shapely.STRtree(shapely.points(N['X'])); out = []; rng = np.random.default_rng(7); got = []
    for s, r in enumerate(N['segs']):
        if not r['rail'] or not r['g'].intersects(Y) or r['name'] and '捷運' in r['name']: continue
        k = (N['sg'] == s)
        if not k.any() or (N['mode'][k] > 1).any(): continue
        for l in lines(shapely.line_merge(shapely.multilinestrings(list(shapely.linestrings(np.stack([N['X'][N['A'][k]], N['X'][N['B'][k]]], 1)))))):
            if l.length < 70 or rng.random() < .25: continue
            n = min(int((l.length - 24) // 20.4), int(rng.integers(3, 9))); a = 12 + rng.random() * max(0, l.length - 24 - n * 20.4); ty = int(rng.integers(0, 3)); q = []
            for c in range(n):
                p0, p1 = (np.array(l.interpolate(a + 20.4 * c + o).coords[0]) for o in (3.2, 17.2)); m = (p0 + p1) / 2; b = [m - (p1 - p0) * .7, m, m + (p1 - p0) * .7]
                if any(L.distance(Point(t)) < 3.5 for L in LN for t in b) or any(np.hypot(*(t - o[:2])) < 3.3 for t in b for o in got): break
                h = float(N['h'][T.nearest(Point(m))]); q.append((m, h, math.atan2(*(p1 - p0)[::-1])))
            if len(q) < 2: continue
            for c, (m, h, t) in enumerate(q): got += [m, m + 7 * np.array([math.cos(t), math.sin(t)]), m - 7 * np.array([math.cos(t), math.sin(t)])]; e = 1 if c in (0, len(q) - 1) else 2 if c % 3 == 1 else 0; out.append((float(m[0]), float(m[1]), h + 8, t + (math.pi if c == 0 else 0), ty, e))
    return out
def spans(inf, G4):
    """every stretch of a high voltage line between two towers: middle, height of the feet, direction, length, rise"""
    at = lambda p: float(nd.map_coordinates(G4, [[(p[1] + 4608) / 4 - .5], [(p[0] + 11264) / 4 - .5]], order=1, mode='nearest')[0]) - QUAY + 8; out = []
    for r in inf:
        if r['class'] != 'power_line' or r['g'].geom_type != 'LineString': continue
        c = np.array(r['g'].coords)[:, :2]
        for a, b in zip(c[:-1], c[1:]):
            l = float(np.hypot(*(b - a)))
            if 30 < l < 900: ya, yb = at(a), at(b); m = (a + b) / 2; out.append((float(m[0]), (ya + yb) / 2, float(m[1]), float(np.arctan2(*(b - a)[::-1])), round(l, 1), round(yb - ya, 1)))
    return out
def take_(k, X):
    """polygons of one layer, cut to the block and moved to its corner"""
    v, t = S_['L'][k]; x0, z0, x1, z1 = X.bounds; o = [q for p in shapely.clip_by_rect(v[t.query(X)], x0, z0, x1, z1) for q in polys(shapely.make_valid(p))] if len(v) else []; return [shapely.transform(p, lambda c: c - [x0, z0]) for p in o]
def line_heights(A, E_, hA, hB, step=1.5):
    n = np.maximum(1, np.ceil(np.hypot(*(E_ - A).T) / step).astype(int)); i = np.repeat(np.arange(len(n)), n + 1); t = np.concatenate([np.linspace(0, 1, k + 1) for k in n]) if len(n) else np.zeros(0); return A[i] + (E_[i] - A[i]) * t[:, None], hA[i] + (hB[i] - hA[i]) * t, i
def near_h(m, P, h, far):
    """height of the nearest centre lines at the cells of m; cells too far from any keep what far says"""
    o = far.copy(); z, x = np.nonzero(m)
    if not len(z) or not len(P): return o
    k = min(6, len(P)); d, i = cKDTree(P).query(np.c_[x + .5, z + .5], k=k); d, i = d.reshape(len(z), k), i.reshape(len(z), k); q = 1 / (d - d[:, :1] + .8) ** 2 * (d < d[:, :1] + 4); v = (h[i] * q).sum(1) / q.sum(1); f = np.clip((d[:, 0] - 14) / 12, 0, 1); o[z, x] = v * (1 - f) + far[z, x] * f; return o
def smooth_in(a, m, s): q = nd.gaussian_filter(m.astype('f4'), s); return np.where(m, nd.gaussian_filter(np.where(m, a, 0), s) / np.maximum(q, 1e-4), a)
def region(i, j, only=None):
    """-> the source dict of pack.cut for block (i, j), with lists for the map and the road graph"""
    t0 = time.time(); rng = np.random.default_rng((i + 64) * 4096 + j + 64); X0, Z0 = i * B - M, j * B - M; X = box(X0, Z0, X0 + w, Z0 + w); rs = lambda g, **k: ras(g, w=w, d=w, **k); L = {k: take_(k, X) for k in S_['L']}; N = S_['N']; xx, zz = np.meshgrid(np.arange(w) + X0 + .5, np.arange(w) + Z0 + .5)
    f4 = lambda A, o=1: nd.map_coordinates(A, ((zz + 4608) / 4 - .5, (xx + 11264) / 4 - .5), order=o, mode='nearest', prefilter=False); g = f4(nd.spline_filter(S_['G4'][max(0, (Z0 + 4608) // 4 - 40):(Z0 + w + 4608) // 4 + 40, max(0, (X0 + 11264) // 4 - 40):(X0 + w + 11264) // 4 + 40], 2).astype('f4')) if 0 else f4(S_['G4']); g = nd.gaussian_filter(g, 1.5) - QUAY
    # ---------------------------------------------------------------- water, and the seam with the harbour map
    dry = np.array([[(a, b) in S_['tiles'] for a in range(X0 // 256 - 1, (X0 + w) // 256 + 2)] for b in range(Z0 // 256 - 1, (Z0 + w) // 256 + 2)]); known = dry[(zz // 256).astype(int) - (Z0 // 256 - 1), (xx // 256).astype(int) - (X0 // 256 - 1)]; sea = rs(L['sea']) | ~known & (g < 1.2 - QUAY) & (zz < 3600); river = rs(L['inland']) & ~sea; bm = rs([shapely.transform(S_['B'][k]['p'], lambda c: c - [X0, Z0]) for k in S_['BT'].query(X)]); sea &= ~bm; river &= ~bm      # a house stands on land, also over a covered stream
    hx0, hz0, hx1, hz1 = max(0, -X0), max(0, -Z0), min(w, 2176 - X0), min(w, 3456 - Z0); seam = hx1 > 0 and hz1 > 0 and hx0 < hx1 and hz0 < hz1; home = np.zeros((w, w), bool)
    if seam:
        home[hz0:hz1, hx0:hx1] = 1; hh = S_['hm'][hz0 + Z0:hz1 + Z0, hx0 + X0:hx1 + X0]; off = np.full((w, w), np.nan, 'f4'); off[hz0:hz1, hx0:hx1] = hh - g[hz0:hz1, hx0:hx1]; rim = home & ~nd.binary_erosion(home, iterations=3, border_value=1) & np.isfinite(off)
        if rim.any(): d, ix = nd.distance_transform_edt(~rim, return_indices=True); v = nd.gaussian_filter(np.where(rim, off, 0), 3) / np.maximum(nd.gaussian_filter(rim.astype('f4'), 3), 1e-3); k = np.clip(1 - d / 90, 0, 1); g += np.where(home, 0, v[ix[0], ix[1]] * k * k * (3 - 2 * k)); g[hz0:hz1, hx0:hx1] = np.where(np.isfinite(hh), hh, g[hz0:hz1, hx0:hx1])
    wet = sea | river; lvl = np.zeros((w, w), 'f4')
    if river.any(): a = f4(S_['lv'], 0); ok = a != 0; ix = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True) if ok.any() else None; lvl = a[ix[0], ix[1]] if ok.any() else np.where(river, g + QUAY, 0); lvl = np.where(river, lvl, 0); top = np.round(lvl + 5.05).astype(int)      # top: level of the water in blocks
    ds = nd.distance_transform_edt(~sea) if sea.any() else np.full((w, w), 999.)
    g = np.maximum(g, -1.9 + np.minimum(1.2, ds * .12))
    if river.any(): dr, ix = nd.distance_transform_edt(~river, return_indices=True); g = np.where((dr < 9) & ~river, np.maximum(g, top[ix[0], ix[1]] - 7.25 + np.minimum(dr, 5) * .12), g)
    # ---------------------------------------------------------------- photo: plants and light ground
    im = tiles('PHOTO2025', 18, X0, Z0, w, w, bg=(255, 0, 255)).astype('f4'); gap = nd.binary_dilation((im[..., 0] > 190) & (im[..., 1] < 70) & (im[..., 2] > 190), iterations=3)      # no photo beyond the city limits: woodland from a patch that has one
    if gap.any(): PT = tiles('PHOTO2025', 18, -2399, 1453, 384, 384).astype('f4'); PT = np.concatenate([PT, PT[::-1]], 0); PT = np.concatenate([PT, PT[:, ::-1]], 1); q = PT[(np.arange(w) + Z0) % 768][:, (np.arange(w) + X0) % 768]; im[gap] = q[gap]
    blur = lambda a, s=1.2: nd.gaussian_filter(a, s); r1, g1, b1 = (blur(im[..., k]) for k in range(3)); lum = blur(im.mean(-1)); veg = ((g1 - r1 > 4) & (g1 - b1 > -9) & (2 * g1 - r1 - b1 > .5) & (lum < 142) | (lum < 92) & (g1 - r1 > 8) & (g1 - b1 > -17)) & ~wet; veg = nd.binary_closing(nd.binary_opening(veg), iterations=2); veg &= nd.uniform_filter(veg.astype('f4'), 5) > .5
    # ---------------------------------------------------------------- roads, paths, rails on the ground; decks; tunnels
    e = S_['ET'].query(X.buffer(30)); md = N['mode'][e]; cf, cr, cw = N['foot'][e], N['rail'][e], N['w'][e]; PA, PB = N['X'][N['A'][e]] - [X0, Z0], N['X'][N['B'][e]] - [X0, Z0]; hA, hB = N['h'][N['A'][e]], N['h'][N['B'][e]]; loc = shapely.linestrings(np.stack([PA, PB], 1)) if len(e) else np.zeros(0, object)
    road = rs(L['road']) & ~sea; rail = rs(L['rail']) & ~road & ~wet; foot = rs(L['foot']) & ~road & ~rail & ~wet; gl = np.isin(md, (0, 1, 3)); tunnel = md == 4
    def prof(m, sel): P, h, _ = line_heights(PA[sel], PB[sel], hA[sel], hB[sel]); return near_h(m, P, h, g)
    hr = np.where(road, smooth_in(prof(road, gl & ~cf & ~cr), road, 1.6), 0) + np.where(rail, smooth_in(prof(rail, gl & cr), rail, 1.6), 0) + np.where(foot, smooth_in(prof(foot, gl & cf), foot, 1.), 0); fix = road | rail | foot
    if river.any(): fix &= ~river; road &= ~river
    # decks: every sample of a bridge lane covers the cells across its width; up to two storeys
    bd = np.nonzero(md == 2)[0]; D1, D2 = np.full((w, w), np.nan, 'f4'), np.full((w, w), np.nan, 'f4'); DK = np.zeros((w, w), 'u1'); cell = []
    for q in bd.tolist():
        a, b = PA[q], PB[q]; d = b - a; l = np.hypot(*d); hw = (cw[q] + (1 if not cf[q] else .6)) / 2; u = d / max(l, 1e-6); x0, z0 = np.floor(np.minimum(a, b) - hw - 1).astype(int); x1, z1 = np.ceil(np.maximum(a, b) + hw + 1).astype(int); x0, z0, x1, z1 = max(0, x0), max(0, z0), min(w, x1), min(w, z1)
        if x0 >= x1 or z0 >= z1: continue
        xc, zc = np.meshgrid(np.arange(x0, x1) + .5 - a[0], np.arange(z0, z1) + .5 - a[1]); s = xc * u[0] + zc * u[1]; t = np.abs(-xc * u[1] + zc * u[0]); m = (t <= hw) & (s >= -1.2) & (s <= l + 1.2); zi, xi = np.nonzero(m); s = np.clip(s[m] / max(l, .1), 0, 1); cell.append(np.c_[(zi + z0) * w + xi + x0, hA[q] + (hB[q] - hA[q]) * s, 1 / (t[m] + .5), np.full(len(zi), 1 if cf[q] else 2 if cr[q] else 3)])
    if cell:
        c = np.concatenate(cell); k = c[:, 0].astype(int); h = c[:, 1]; mx = np.full(w * w, -1e9); np.maximum.at(mx, k, h); up = h > mx[k] - 3; fl = lambda s: (np.bincount(k[s], h[s] * c[s, 2], w * w) / np.maximum(np.bincount(k[s], c[s, 2], w * w), 1e-9), np.bincount(k[s], minlength=w * w) > 0)
        v, ok = fl(up); D1 = np.where(ok, v, np.nan).reshape(w, w); kd = np.zeros(w * w); np.maximum.at(kd, k[up], c[up, 3]); DK = kd.reshape(w, w).astype('u1'); mx2 = np.full(w * w, -1e9); np.maximum.at(mx2, k[~up], h[~up]); lo = ~up & (h > mx2[k] - 3) & (h < mx[k] - 4.5); v, ok = fl(lo); D2 = np.where(ok, v, np.nan).reshape(w, w)
        sm = lambda a: np.where(np.isfinite(a), nd.gaussian_filter(np.where(np.isfinite(a), a, 0), 1.3) / np.maximum(nd.gaussian_filter(np.isfinite(a).astype('f4'), 1.3), 1e-3), np.nan); D1 = np.where(np.isfinite(D1) & (np.abs(sm(D1) - D1) < .5), sm(D1), D1)
        cl = nd.binary_closing(np.pad(DK == 2, 4), structure=E3, iterations=3)[4:-4, 4:-4] & ~np.isfinite(D1)      # bridges of neighbouring tracks are one bridge
        if cl.any(): ix = nd.distance_transform_edt(DK != 2, return_distances=False, return_indices=True); D1 = np.where(cl, D1[ix[0], ix[1]], D1); DK[cl] = 2
    dk = np.isfinite(D1) & ~home
    # the ground follows the roads and eases back to the hill beside them; cuttings keep steep walls
    cutm = rs(list(shapely.buffer(loc[md >= 3], (cw[md >= 3] + 1) / 2))) if (md >= 3).any() else np.zeros((w, w), bool); nat = g.copy()
    if fix.any():
        d, ix = nd.distance_transform_edt(~fix, return_indices=True); dh = (hr - g)[ix[0], ix[1]]; dh = np.where(fix, dh, nd.gaussian_filter(np.where(fix, 0, dh), 2.5) / np.maximum(nd.gaussian_filter((~fix).astype('f4'), 2.5), 1e-3)); reach = 2.5 + 1.25 * np.abs(dh); reach = np.where(cutm[ix[0], ix[1]] & (dh < -1.2), 1.2, reach); k = np.clip(1 - (d - .7) / reach, 0, 1); k = k * k * (3 - 2 * k); g = np.where(wet & ~fix, g, np.where(fix, hr, g + dh * k))
    hill = g.copy(); overroad = None; tun = np.zeros((w, w), bool); troof = tun.copy()
    if tunnel.any():
        tun = rs(list(shapely.buffer(loc[tunnel], (cw[tunnel] + 1.2) / 2, cap_style='flat')) + list(shapely.buffer(loc[tunnel], 1.5))) & ~wet & ~home; ht = prof(tun, tunnel); over = tun & fix & (hr - ht > 5.5); troof = tun & (~fix & (g - ht > 6.6) | over); hill = g.copy(); overroad = np.where(over, np.where(road, ID['asphalt'], np.where(rail, ID['ballast'], ID['paver'])), 0); road &= ~over; rail &= ~over; foot &= ~over; fix &= ~over; g = np.where(tun, ht, g); road |= tun & ~troof & ~fix
    # a deck that hardly clears the ground is a bank; one that does leaves the ground below it low enough
    if dk.any():
        low = dk & ~wet & (D1 - g < 2.3) & ~fix; g = np.where(low & (D1 - g > -6), D1, g); road |= low & (DK == 3); rail |= low & (DK == 2); foot |= low & (DK == 1); dk &= ~low; D2[~dk] = np.nan; lowest = np.where(np.isfinite(D2), D2, D1); g = np.where(dk & ~fix, np.minimum(g, lowest - 2.6), g); two = np.isfinite(D2) & (D2 - g > 2.3)
        D2[~two] = np.nan
    plat = rs(L['pier']) & ~sea; mole = rs(L['mole']) & ~sea; quay = np.zeros((w, w), bool)
    if sea.any(): made = nd.binary_dilation(road | rs(L['parking']) | rs(L['ind']) | plat, iterations=14); quay = ~wet & (ds < 14) & made & ~veg & (g < 2.2) | plat; g = np.where(quay & ~fix, np.maximum(g, 0) * np.clip((ds - 3) / 11, 0, 1), g); g = np.where(mole & ~fix, np.maximum(g, .4), g)
    YB = 0 if (sea | home).any() else max(0, int(np.floor(min(g.min(), (top[river].min() - 11) if river.any() else 1e9))) - 2); top = top - YB if river.any() else None; H = int(min(900, max(np.nanmax(np.where(troof, hill, g)), np.nanmax(D1) if dk.any() else 0) - YB + 110)); g -= YB; hill -= YB
    # ---------------------------------------------------------------- the same building functions as in the harbour work on these arrays
    V = np.zeros((w, w, H), 'u1'); K0 = dict(np=np, math=math, nd=nd, shapely=shapely, Polygon=Polygon, Point=Point, LineString=LineString, box=box, unary_union=unary_union, polys=polys, lines=lines, rng=rng, ID=ID, V=V, W=w, D=w, H=H, g=g, hill=hill, troof=troof, water=wet, road=road, deck=dk, foot=foot, BID=np.zeros((w, w), 'i4'), EID=np.zeros((w, w), 'i4'), WB=np.zeros((w, w), bool), NOTREE=road | foot | rail | wet | tun | dk, rail_=rail.copy(), FAC=[], FINE=[], PAR=set(), out=[], nb=0, named={}, say=lambda *a: None, S=None)
    K0['ras'] = lambda geoms, touched=False, w=w, d=w, x0=0, z0=0: ras(geoms, touched, w, d, x0, z0) if w > 0 and d > 0 else np.zeros((max(0, d), max(0, w)), bool); K0['LM'] = LM = {k: [] for k in ('halls', 'lifts', 'furn', 'doors', 'rooms', 'lamps', 'signs', 'roofs', 'lines', 'quads', 'courts', 'marks', 'own', 'props', 'fence')}; K0['NB'] = dict(spots=[], props=[])
    K0['STREET'] = unary_union(L['road']).buffer(4.5); shapely.prepare(K0['STREET']); take('s6_voxel.py', ['flat', 'cellmask', 'edges', 'street', 'building', 'TW', 'TWn', 'TWp', 'BIGW', 'shed_on', 'tank_on'], K0); take('landmarks.py', ['cyl', 'V_', 'fill', 'temple', 'hall', 'SEATS', 'tower'], K0); take('navybase.py', ['_E3', 'PI_', 'FIT', 'spot_', 'prism', 'furnish'], K0); take('cityrooms.py', ['FIT', 'ZONES', 'ATT', 'OFF', 'SHOPF', 'row_', 'F_T', 'themed'], K0); BID, WB, NOT = K0['BID'], K0['WB'], K0['NOTREE']
    # ---------------------------------------------------------------- what the ground is made of
    S = np.full((w, w), ID['concrete'], 'u1'); K0['S'] = S; par, sch, spo, grn, ind = (rs(L[k]) for k in ('parking', 'school', 'sport', 'green', 'ind')); lt = nd.uniform_filter(lum, 21) > 150; S[ind] = np.where(lt[ind], ID['apron'], ID['asphalt']); S[sch] = ID['tilepave']; S[par] = ID['asphalt']; S[rs(L['plaza'])] = ID['tilepave']; S[grn & ~veg] = ID['tilepave']; S[spo] = ID['court_green']
    vf = nd.uniform_filter(veg.astype('f4'), 9); rough = np.sqrt(np.maximum(nd.uniform_filter(lum * lum, 15) - nd.uniform_filter(lum, 15) ** 2, 0)); lawn = veg & ((rough < 2.3) | (rough < 4.2) & (lum > 114) & (g1 - b1 > 3)) & (lum > 103); lawn = nd.uniform_filter(lawn.astype('f4'), 9) > .5      # mown grass is light and even; crowns are dark and uneven
    if sea.any(): low = (ds < 13) & (g < 4.5) & ~home; veg &= ~(low & (ds < 7) & ~lawn & ~fix); shore = low      # nothing tall grows within reach of the waves
    else: shore = np.zeros((w, w), bool)
    S[veg] = ID['grass']; S[veg & ~lawn & (vf > .45)] = ID['bush']; S[veg & ~lawn & (vf > .72)] = ID['forest']; slope = np.hypot(*np.gradient(nd.gaussian_filter(g, 1.5))); S[(slope > .9) & ~veg & ~road] = ID['drygrass']
    bare = ~veg & ~fix & (nd.distance_transform_edt(~fix) > 25) & ~par & ~sch & ~ind & ~spo & ~nd.binary_dilation(rs([shapely.transform(S_['B'][k]['p'], lambda c: c - [X0, Z0]) for k in S_['BT'].query(X)]), iterations=12); S[bare] = ID['dirt']
    coast = (ds < 30) & ~wet & ~veg & ~quay & ~fix & ~nd.binary_dilation(made, iterations=1) if sea.any() else np.zeros((w, w), bool); sand = nd.binary_opening(coast & (r1 - b1 > 14) & (lum > 125) & (rough < 7), iterations=4); S[coast] = ID['rock']; S[sand] = ID['sand']; S[mole] = ID['rock_dark']; S[plat] = ID['apron']; S[rail] = ID['ballast']
    bld = [(S_['B'][k], shapely.transform(S_['B'][k]['p'], lambda c: c - [X0, Z0])) for k in S_['BT'].query(X)]; town = nd.uniform_filter(rs([p for b, p in bld if b['k'] != 'port']).astype('f4'), 41) > .1; wide = gl & ~cf & ~cr & (cw > 5.5); walk = ~road & town & ~veg & ~par & rs(list(shapely.buffer(loc[wide], cw[wide] / 2 + 4.2))) if wide.any() else np.zeros((w, w), bool); S[walk & ~wet] = ID['paver']
    pth = np.array([S_['N']['segs'][k]['c'] in ('path', 'track') for k in N['sg'][e]], bool); S[foot] = ID['paver']; S[foot & rs(list(shapely.buffer(loc[pth & cf], 1.2))) if (pth & cf).any() else np.zeros((w, w), bool)] = ID['dirt']; S[road | tun] = ID['asphalt']; rt = tun & rs(list(shapely.buffer(loc[tunnel & cr], 2.6))) if (tunnel & cr).any() else tun & False; S[rt] = ID['ballast']; S[quay & (ds < 1.5) & ~road] = ID['quay']; S[wet] = ID['mud']
    # ---------------------------------------------------------------- buildings
    K0['NOTREE'] |= shore
    import public; PUB = public.Maker(K0, L, LM, X0, Z0, YB, (e, loc, md, cf, cr, cw))
    bld = [t for t in bld if t[1].bounds[2] > 4 and t[1].bounds[3] > 4 and t[1].bounds[0] < w - 4 and t[1].bounds[1] < w - 4]
    for b, p in sorted(bld, key=lambda t: t[0]['k'] == 'lot'):
        if home[int(np.clip(p.centroid.y, 0, w - 1)), int(np.clip(p.centroid.x, 0, w - 1))] and not (p.bounds[0] < hx0 or p.bounds[2] > hx1 or p.bounds[1] < hz0 or p.bounds[3] > hz1): continue
        K0['rng'] = rng = np.random.default_rng([int(b['p'].centroid.x * 4) + 2 ** 20, int(b['p'].centroid.y * 4) + 2 ** 20]); PUB.make(dict(b, p=p, fr=None if b.get('fr') is None else np.array(b['fr']), base=b['base'] - YB if 'base' in b else None))
    for x_, z_, y_, t_, ty, e_ in S_['park']:
        if 0 <= x_ - X0 < w and 0 <= z_ - Z0 < w: LM['props'].append(('emu', x_ - X0, y_ - YB, z_ - Z0, t_, ty, e_))
    PUB.grounds(); rail = K0['rail_']; rng = np.random.default_rng((i + 64) * 4096 + j + 65)
    # ---------------------------------------------------------------- decks with parapets and piers, tunnels under the hill
    DF = np.zeros((2, w, w), 'i1'); yt = lambda h: np.round(8 + h - YB).astype(int) - 1; frac = lambda h: np.clip(np.round((8 + h - YB - yt(h) - 1) * 254), -127, 127).astype('i1'); nd8 = lambda m: nd.binary_erosion(m, structure=E3, border_value=1)
    for lay, (h_, m) in enumerate(((D2, np.isfinite(D2) & dk), (D1, dk))):
        z, x = np.nonzero(m)
        if not len(z): continue
        y = yt(h_[z, x]); kd = DK[z, x] if lay else np.full(len(z), 3); thick = np.where(kd == 1, 1, 2)
        for a in range(5): k = y + 1 + a < H; V[z[k], x[k], y[k] + 1 + a] = 0
        V[z, x, y] = np.where(kd == 3, ID['deck_road'], ID['deck_base']); k = thick > 1; V[z[k], x[k], y[k] - 1] = ID['deck_base']; BID[m] = np.where(BID[m] > 0, BID[m], 0); NOT[nd.binary_dilation(m, iterations=3)] = 1; EID_ = K0['EID']
        join = nd.binary_dilation(m, structure=E3) & fix & (np.abs(g - np.where(np.isfinite(h_), h_, nd.maximum_filter(np.where(np.isfinite(h_), h_, -99), 3)) + YB) < 1.6); rim = m & ~nd8(m | join); z2, x2 = np.nonzero(rim); y2 = yt(h_[z2, x2]) + 1; V[z2, x2, y2] = np.where((DK[z2, x2] if lay else 3) < 3, ID['rail'], ID['deck_wall'])
        DF[1 if not lay else 0][z, x] = frac(h_[z, x])
        if lay: k = ~np.isfinite(D2[z, x]); DF[1][z[k], x[k]] = frac(h_[z[k], x[k]])
    acc = 0
    for q in bd[np.argsort(N['PC'][e[bd]] * 100000 + np.arange(len(bd)))].tolist() if len(bd) else []:      # a pier about every 28 m, never in a lane below
        l = np.hypot(*(PB[q] - PA[q])); acc += l
        if acc < (28 if not cf[q] else 16): continue
        c = (PA[q] + PB[q]) / 2; x, z = int(c[0]), int(c[1])
        if not (4 < x < w - 5 and 4 < z < w - 5) or not dk[z, x] or home[z, x]: continue
        if (road | rail)[z - 1:z + 2, x - 1:x + 2].any() or BID[z, x]: continue
        acc = 0; yd = yt((hA[q] + hB[q]) / 2) - 1; r_ = 0 if cf[q] else 1; gz = np.s_[z - r_:z + r_ + 1, x - r_:x + r_ + 1]; y0 = int(round(8 + g[gz].min())) if not wet[z, x] else (2 if sea[z, x] else top[z, x] - 2); sl = V[gz][..., y0:yd]; sl[sl == 0] = ID['deck_base']
    if troof.any():
        fl = np.round(g).astype(int); z, x = np.nonzero(troof); ht_ = hill[z, x]; face = nd.binary_dilation(tun & ~troof, iterations=10)[z, x]; t = np.round(ht_).astype(int) + 7; f = fl[z, x] + 14
        for a, b, y0, y1, k in zip(z.tolist(), x.tolist(), f.tolist(), t.tolist(), face.tolist()):
            c = V[a, b]; y1 = max(y1, y0)
            if BID[a, b]: s = c[y0:y1 + 1]; s[s == 0] = ID['stone']
            else: c[y0:y1] = ID['concrete' if k and y1 - y0 < 14 else 'stone']; c[y0] = ID['concrete']; c[y1] = ID['concrete' if k else 'forest' if y1 > y0 + 1 else 'grass'] if not overroad[a, b] else overroad[a, b]
            c[y0 - 6:y0] = 0
        k = BID[z, x] == 0; DF[0][z[k], x[k]] = np.clip(np.round((ht_[k] + 7 - np.maximum(t, f)[k]) * 254), -127, 127); WB[nd.binary_dilation(tun, iterations=2)] = 1
        q = np.nonzero(tunnel)[0]; acc = 0      # lights along the crown
        for k in q.tolist():
            acc += np.hypot(*(PB[k] - PA[k])); c = (PA[k] + PB[k]) / 2; x, z = int(c[0]), int(c[1])
            if acc < 18 or not (2 < x < w - 2 and 2 < z < w - 2) or not troof[z, x] or cf[k]: continue
            acc = 0; y = fl[z, x] + 13; V[z, x, y] = ID['lamp']; LM['lamps'].append([x, y, z, -1, 0])
    if river.any():
        z, x = np.nonzero(river & ~home); y = top[z, x]
        for a in (0, 1): c = V[z, x, np.maximum(y - a, 1)]; V[z, x, np.maximum(y - a, 1)] = np.where(c == 0, ID['water'], c)
    out = dict(x0=X0, z0=Z0, YB=YB); import finish; return finish.finish(out, K0, L, LM, dict(g=g, S=S, V=V, H=H, DF=DF, sea=sea, river=river, top=top, home=home, road=road, rail=rail, foot=foot, tun=tun, troof=troof, dk=dk, veg=veg, quay=quay, par=par, wet=wet, D1=D1, D2=D2), (e, loc, md, cf, cr, cw, PA, PB, hA, hB), S_, rng, t0)
