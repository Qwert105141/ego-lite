"""Every station of both districts as one connected piece: tracks, platforms, concourse, stairs, exits that end on a free spot of the pavement; plus the underpasses.
Elevated metro stations hang above the street, underground ones lie in a box below it, the railway stations stand at street level. Writes stations.pkl."""
from common import *
import math, collections, heapq
say = lambda *a: print(*a, flush=True)
K = pickle.load(open(f'{GEO}/net0.pkl', 'rb')); S, Q, h = K['S'], K['Q'], K['h'].copy(); PX = Q['PX']; DK = pickle.load(open(f'{GEO}/decks.pkl', 'rb')); E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb'))
roadM = ras(E0['road']); BT = shapely.STRtree(E0['build']); inf = load('infrastructure'); bl = [r for r in load('building')]; plats = [r for r in inf if r['class'] == 'platform' and r['g'].area > 0]
WT = ras([p for r in load('water') for p in polys(r['g'].buffer(0))])
G_, WALL, PIER, VOID, CUT, SIGN, STOP, HOLE, OUT_, ROOF = [], [], [], [], [], [], [], [], [], []
# ---- rails below the ground: down to the level of the underground stations
BED, PLAT, CONC, CEIL = -11.6, -10.5, -5.0, -.9
dist = np.full(len(PX), 1e9); bel = Q['lvE'] < 0; sur = np.zeros(len(PX), bool); sur[Q['EA'][~bel]] = 1; sur[Q['EB'][~bel]] = 1; isb = np.zeros(len(PX), bool); isb[Q['EA'][bel]] = 1; isb[Q['EB'][bel]] = 1; hq = [(0., int(i)) for i in np.nonzero(sur & isb)[0]]; dist[[i for _, i in hq]] = 0; heapq.heapify(hq)
while hq:
    v, i = heapq.heappop(hq)
    if v > dist[i]: continue
    for j, e in Q['adj'][i]:
        if bel[e] and v + Q['EL'][e] < dist[j]: dist[j] = v + Q['EL'][e]; heapq.heappush(hq, (dist[j], j))
TRK = []      # every track as a line with heights
for i, ch in Q['chains']:
    s = S[i]
    if not s['rail']: continue
    ch = [k for k in ch if -60 < PX[k][0] < W + 60 and -60 < PX[k][1] < D + 60]
    if len(ch) < 2: continue
    d = np.where(isb[ch] & ~sur[ch], dist[ch], 0); y = np.where(isb[ch] & ~sur[ch], np.minimum(h[ch], 99) * (h[ch] > .05) - np.minimum(-BED, .032 * np.maximum(0, d - 0)) * (h[ch] <= .05), h[ch])
    # the slope below ground starts where the line has come down to street level
    if (isb[ch]).any():
        y = h[ch].copy(); L = np.r_[0, np.cumsum(np.hypot(*np.diff(PX[ch], axis=0).T))]; b = isb[ch] & (h[ch] < .06); k = np.nonzero(b)[0]
        if len(k):
            e0, e1 = (L[k[0]], L[k[-1]]); op0, op1 = k[0] > 0, k[-1] < len(ch) - 1; a = np.where(op0, L - e0, 1e9); c = np.where(op1, e1 - L, 1e9); y = np.where(b, -np.minimum(-BED, .034 * np.maximum(0, np.minimum(a, c))), y)
    TRK.append(dict(n=s['name'], c=s['c'], P=PX[ch], y=y, i=i))
say('tracks', len(TRK), 'deepest', min(float(t['y'].min()) for t in TRK))
def track_y(x, z, cls):
    b = min(((np.hypot(*(t['P'] - (x, z)).T).min(), k) for k, t in enumerate(TRK) if t['c'] == cls)); t = TRK[b[1]]; return float(t['y'][np.hypot(*(t['P'] - (x, z)).T).argmin()])
# ---- drawing helpers
class Fr:
    """frame of a station: u along the tracks, v across"""
    def __init__(s, c, a): s.c = np.array(c, float); s.u = np.array([math.cos(a), math.sin(a)]); s.v = np.array([-s.u[1], s.u[0]]); s.a = a
    def p(s, u, v): return s.c + s.u * u + s.v * v
    def box(s, u0, u1, v0, v1): return Polygon([s.p(u0, v0), s.p(u1, v0), s.p(u1, v1), s.p(u0, v1)])
    def inv(s, P): P = np.asarray(P, float) - s.c; return P @ s.u, P @ s.v
def surf(k, p, h0, f=None, th=.5, low=False):
    """a floor; f gives its height where it slopes"""
    for q in polys(p):
        if q.area < .4: continue
        t = shapely.constrained_delaunay_triangles(shapely.segmentize(q, 9.)); C = np.array([np.array(r.exterior.coords)[:3] for r in polys(t)])
        if not len(C): continue
        V, inv = np.unique(C.reshape(-1, 2).round(3), axis=0, return_inverse=True); G_.append(dict(k=k, p=q, V=V, h=np.full(len(V), float(h0)) if f is None else np.array([f(*v) for v in V]), t=inv.reshape(-1, 3), low=np.full(len(C), low), th=th))
def wall(a, b, ya, yb, st, bot=None, n=None):
    """st: 2 railing, 3 glass wall, 4 platform doors, 5 inner wall of a hall below ground"""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a))
    if L < .1: return
    nx, nz = (b - a)[1] / L, -(b - a)[0] / L; WALL.append((a[0], a[1], b[0], b[1], ya, yb, st, 1 if bot is not None else 0, bot if bot is not None else 0, 3, nx, nz))
def around(p, y, st, gaps=(), bot=None):
    g = unary_union([q.buffer(.35) for q in gaps]) if gaps else Polygon()
    for q in polys(p):
        for ring in (q.exterior, *q.interiors):
            for l in lines(LineString(ring.coords).difference(g)):
                c = np.array(l.coords)
                for a, b in zip(c[:-1], c[1:]): wall(a, b, y, y, st, bot)
def stair(fr, u0, u1, v0, v1, y0, y1, kind='stair'):
    """from height y0 at u0 to y1 at u1, railings on both sides"""
    p = fr.box(min(u0, u1), max(u0, u1), v0, v1); f = lambda x, z: y0 + (y1 - y0) * float(np.clip((fr.inv((x, z))[0] - u0) / (u1 - u0), 0, 1)); surf(kind, p, 0, f, .35)
    for v in (v0, v1): wall(fr.p(u0, v), fr.p(u1, v), y0, y1, 2)
    return p
def blocked(p, m=.6, allow=None):
    q = p.buffer(m); x0, z0, x1, z1 = [int(t) for t in q.bounds]
    if x0 < 4 or z0 < 4 or x1 > W - 4 or z1 > D - 4: return True
    k = ras(q, w=x1 - x0 + 2, d=z1 - z0 + 2, x0=x0, z0=z0); r = roadM[z0:z1 + 2, x0:x1 + 2] | WT[z0:z1 + 2, x0:x1 + 2]
    if (k & r).sum() > .03 * k.sum(): return True
    return any(allow is None or E0['build'][i].intersection(allow).area < .3 * E0['build'][i].area for i in BT.query(q, predicate='intersects')) or any(q.intersects(o) for o in OUT_) or any(g['p'].intersects(q) and g['h'].mean() < 3 for g in DK['G'])
def sign(n, fr, u, v, y, turn=0, big=1): x, z = fr.p(u, v); SIGN.append((n, float(x), float(z), float(y), fr.a + turn, big))
def outline(c, r=60):
    o = [Polygon(q.exterior) for b in bl for q in polys(b['g'].buffer(0)) if b['g'].distance(Point(c)) < 12 and b['g'].area > 500]; return unary_union(o) if o else None
def mrt_up(name, code, c, a, isl, sides, LP):
    """elevated station: isl = half width of an island platform or None; sides = [(v0, v1)] of side platforms"""
    fr = Fr(c, a); ty = max(track_y(*c, 'subway'), 9); ol = outline(c); wid = 15.; L2 = LP / 2; R = isl and [(-isl, isl)] or sides; py = ty + 1.05; cy = ty - 5.; cl = 30.; wid = max(13., max(abs(v) for r in R for v in r) + 1.5); hol = []; cc = fr.box(-cl, cl, -wid, wid)
    for v0, v1 in R:
        w = min(2.6, (v1 - v0) * .45); m = (v0 + v1) / 2 if isl else (v1 - w / 2 - .7 if v0 > 0 else v0 + w / 2 + .7); p = fr.box(-L2, L2, v0, v1); hh = [fr.box(7, 19, m - w / 2, m + w / 2), fr.box(-19, -7, m - w / 2, m + w / 2)]; surf('plat', p.difference(unary_union(hh)), py, th=1.)
        stair(fr, 7, 19, m - w / 2, m + w / 2, cy, py); stair(fr, -7, -19, m - w / 2, m + w / 2, cy, py)
        for q, u in ((hh[0], 7), (hh[1], -7)): around(q, py, 2, [LineString([fr.p(u * 19 / 7, m - w), fr.p(u * 19 / 7, m + w)]).buffer(.3)])
        for v in (v0, v1):
            edge = isl or abs(v) == min(abs(v0), abs(v1)); wall(fr.p(-L2, v), fr.p(L2, v), py, py, 4 if edge else 2); STOP.append((name, code, 'mrt', *map(float, fr.p(0, v + (1.7 if v > 0 else -1.7) * (1 if isl else -1))), py, a)) if edge else None
        for u in (-L2, L2): wall(fr.p(u, v0), fr.p(u, v1), py, py, 2)
        for u in np.arange(-L2 + 8, L2 - 4, 12.): PIER.append((*fr.p(u, m if isl else m), a, py + 4.5, py, .5, 0, 5, 0))
    rf = ol.buffer(.01) if ol is not None and ol.area > 2000 else fr.box(-L2 - 2, L2 + 2, -wid, wid); rf = max(polys(rf.intersection(fr.box(-L2 - 6, L2 + 6, -wid - 9, wid + 9)).buffer(-2.5).buffer(2.5)), key=lambda p: p.area); ROOF.append((rf, py + 4.5, a, name))
    gp = []
    for side in (-1, 1):      # exits: the walk reaches out until a stair finds free pavement
        for end in (-1, 1):
            best = None
            for out in np.arange(1.2, 24, .8):
                for u0, dr in ((end * (cl - 2.2), end), (end * (cl - 14), end), (end * (cl - 2.2), -end), (end * 12, end)):
                    v = side * (wid + out); q = fr.box(min(u0, u0 + dr * 15.5), max(u0, u0 + dr * 15.5), v - 1.3, v + 1.3)
                    if not blocked(q, .4, ol): best = (out, u0, dr, v); break
                if best: break
            if not best: say('  no place for an exit', name, side, end); continue
            out, u0, dr, v = best; y1 = float(0); u1 = u0 + dr * 1.3
            if out > 1.4: b = fr.box(u0 - 1.4, u0 + 1.4, *sorted((side * wid, v + side * 1.3))); surf('conc', b, cy); [wall(fr.p(u0 + t, side * wid), fr.p(u0 + t, v - side * 1.3), cy, cy, 2) for t in (-1.4, 1.4)]
            b = fr.box(u0 - 1.4, u0 + 1.4, v - 1.3, v + 1.3); surf('conc', b, cy) if out <= 1.4 else None; wall(fr.p(u0 - 1.4, v + side * 1.3), fr.p(u0 + 1.4, v + side * 1.3), cy, cy, 2); wall(fr.p(u0 - dr * 1.4, v - 1.3), fr.p(u0 - dr * 1.4, v + 1.3), cy, cy, 2)
            OUT_.append(stair(fr, u0 + dr * 1.4, u0 + dr * 13.4, v - 1.3, v + 1.3, cy, 0)); gp.append(fr.box(u0 - 1.4, u0 + 1.4, *sorted((side * (wid - .5), side * (wid + .5))))); sign(f'{name}站 {len(gp)}號出口', fr, u0 + dr * 13.6, v, 2.6, math.pi / 2, 0)
    surf('conc', cc, cy); around(cc, cy, 3, gp)
    for u in (-cl + 1.2, cl - 1.2):
        for v in (-wid + 1, wid - 1):
            for dv in (0, 1.6, 3.2, 4.8):      # columns of the concourse step aside from the lanes
                q = fr.p(u, v - math.copysign(dv, v))
                if not roadM[int(q[1]), int(q[0])]: PIER.append((*q, a, cy, 0, 1, 0, 6, 0)); break
    for u in (-L2, 0, L2): sign(f'{name}站', fr, u, 0, py + 3.3, 0, 1)
    say(name, 'elevated, exits', len(gp), 'track', round(ty, 1), 'concourse', cy)
def box_down(name, code, c, a, tv, LP, isl, w2, kind):
    """underground station: tv = offsets of the tracks, isl = island platform half width or None (then side platforms)"""
    fr = Fr(c, a); L2 = LP / 2; cl = 34.; R = [(-isl, isl)] if isl else [(tv[0] - 1.75 - 5.5, tv[0] - 1.75), (tv[1] + 1.75, tv[1] + 1.75 + 5.5)]; w2 = max(w2, max(abs(v) for r in R for v in r) + (4.2 if isl else .4)); bx = fr.box(-L2 - 3, L2 + 3, -w2, w2); cc = fr.box(-cl, cl, -w2, w2); HO = []
    for v0, v1 in R:
        m = (v0 + v1) / 2; w = 2.4; surf('plat', fr.box(-L2, L2, v0, v1), PLAT, th=1.1, low=True)
        for sg in (-1, 1): HO.append(fr.box(min(sg * 9, sg * 20), max(sg * 9, sg * 20), m - w / 2, m + w / 2)); stair(fr, sg * 9, sg * 20, m - w / 2, m + w / 2, CONC, PLAT); around(HO[-1], CONC, 2, [LineString([fr.p(sg * 9, m - 2), fr.p(sg * 9, m + 2)]).buffer(.3)])
        for v in (v0, v1):
            if isl or abs(v) == min(abs(v0), abs(v1)): wall(fr.p(-L2, v), fr.p(L2, v), PLAT, PLAT, 4); STOP.append((name, code, kind, *map(float, fr.p(0, v + (1.7 if v > 0 else -1.7) * (1 if isl else -1))), PLAT, a))
    VOID.append((bx, BED, CONC - .5, cc)); VOID.append((cc, BED, CEIL, None)); surf('conc', cc.difference(unary_union(HO)), CONC, th=.5); gp = []
    for side in (-1, 1):
        for end in (-1, 1):
            best = None
            for out in np.arange(1.5, 30, 1.):
                for u0, dr in ((end * (cl - 2), end), (end * (cl - 2), -end), (end * 14, end)):
                    v = side * (w2 + out + 1.3); q = fr.box(min(u0, u0 + dr * 14), max(u0, u0 + dr * 14), v - 1.5, v + 1.5)
                    if not blocked(q, .3): best = (out, u0, dr, v); break
                if best: break
            if not best: say('  no place for an exit', name, side, end); continue
            out, u0, dr, v = best; ps = fr.box(u0 - 1.6, u0 + 1.6, *sorted((side * (w2 - .05), v + side * 1.5))); VOID.append((ps, CONC, CEIL - .8, None)); gp.append(ps); u1 = u0 + dr * 1.6; st = fr.box(min(u1, u1 + dr * 11), max(u1, u1 + dr * 11), v - 1.5, v + 1.5); CUT.append((st, tuple(fr.p(u1, v)), tuple(fr.p(u1 + dr * 11, v)), CONC, 0., 'stair')); OUT_.append(st)
            for t in (-1.5, 1.5): wall(fr.p(u1, v + t), fr.p(u1 + dr * 11, v + t), 0, 0, 2)
            wall(fr.p(u1, v - 1.5), fr.p(u1, v + 1.5), 0, 0, 2); ROOF.append((fr.box(min(u1 - dr, u1 + dr * 11.5), max(u1 - dr, u1 + dr * 11.5), v - 2, v + 2), 3.2, a, '')); sign(f'{name}站 {len(gp)}號出口', fr, u1 + dr * 11.6, v, 2.7, math.pi / 2, 0)
    for u in (-L2 + 12, 0, L2 - 12): sign(f'{name}站', fr, u, R[0][0] if not isl else 0, PLAT + 3, 0, 1)
    say(name, 'underground, exits', len(gp), 'box', round(2 * L2 + 6), 'x', round(2 * w2)); return fr
ang = lambda g: (lambda c: math.atan2(*((c[1] - c[0]) if np.hypot(*(c[1] - c[0])) > np.hypot(*(c[2] - c[1])) else (c[2] - c[1]))[::-1]))(np.array(g.minimum_rotated_rectangle.exterior.coords))
def near_plat(c, r=30): return sorted([p['g'] for p in plats if p['g'].distance(Point(c)) < r], key=lambda g: -g.area)
def tv_(fr, cls, u=0, r=20):      # offsets of the tracks at a cross-section
    l = LineString([fr.p(u, -r), fr.p(u, r)]); o = []
    for t in TRK:
        if t['c'] == cls:
            x = l.intersection(LineString(t['P']))
            o += [float(fr.inv(np.array(p.coords[0]))[1]) for p in ([x] if x.geom_type == 'Point' else getattr(x, 'geoms', []))] if not x.is_empty else []
    return sorted(o)
for nm, code, c in (('都會公園', 'R21', (7070, 3100)), ('後勁', 'R20', (6598, 3900)), ('楠梓科技園區', 'R19', (5660, 4298)), ('油廠國小', 'R18', (5154, 5390)), ('世運', 'R17', (5174, 6166))):
    P = near_plat(c); a = ang(P[0]); c = np.mean([p.centroid.coords[0] for p in P], 0); fr = Fr(c, a); t = tv_(fr, 'subway'); c = fr.p(0, (t[0] + t[-1]) / 2); gap = t[-1] - t[0]; say(nm, 'tracks', np.round(t, 1), 'platforms', len(P))
    if gap > 9: mrt_up(nm, code, c, a, gap / 2 - 1.7, None, 124)
    else: mrt_up(nm, code, c, a, None, [(-gap / 2 - 1.7 - 5.6, -gap / 2 - 1.7), (gap / 2 + 1.7, gap / 2 + 1.7 + 5.6)], 124)
for nm, code, c in (('左營', 'R16', (5828, 7678)), ('生態園區', 'R15', (5603, 8934)), ('巨蛋', 'R14', (5254, 10165)), ('凹子底', 'R13', (5234, 11044))):
    P = near_plat(c, 6); a = ang(P[0]) if P else math.pi / 2; c = P[0].centroid.coords[0] if P else c; fr = Fr(c, a); t = tv_(fr, 'subway'); say(nm, 'tracks', np.round(t, 1)); c = fr.p(0, (t[0] + t[-1]) / 2); box_down(nm, code, c, a, None, 118, (t[-1] - t[0]) / 2 - 1.75, 0, 'mrt')
# the old station of Zuoying, below ground between two tracks
fr = Fr((4300, 9254), math.radians(-48)); L_ = [t for t in TRK if t['n'] == '縱貫線' and np.hypot(*(t['P'] - (4300, 9254)).T).min() < 40]; q = min(L_, key=lambda t: np.hypot(*(t['P'] - (4300, 9254)).T).min()); k = np.hypot(*(q['P'] - (4300, 9254)).T).argmin(); d = q['P'][min(k + 6, len(q['P']) - 1)] - q['P'][max(0, k - 6)]; a = math.atan2(d[1], d[0]); fr = Fr((4300, 9254), a); t = tv_(fr, 'standard_gauge', r=40); say('左營（舊城）', 'tracks', np.round(t, 1)); c = fr.p(0, (t[0] + t[-1]) / 2); box_down('左營（舊城）', 'TRA', c, a, [t[0] - (t[0] + t[-1]) / 2, t[-1] - (t[0] + t[-1]) / 2], 150, None, 0, 'tra')
# ---- stations at street level
def open_plat(name, code, kind, p, py, roof=True, holes=()):
    p = Polygon(p.exterior).simplify(.3); a = ang(p); fr = Fr(p.centroid.coords[0], a); surf('plat', p.difference(unary_union([h_ for h_ in holes])) if holes else p, py, th=py, low=True); c = np.array(p.minimum_rotated_rectangle.exterior.coords); w = min(np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))); L = max(np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1])))
    if roof: ROOF.append((fr.box(-L / 2 + 6, L / 2 - 6, -w / 2 - .3, w / 2 + .3), py + 4.4, a, ''))
    for u in np.arange(-L / 2 + 10, L / 2 - 8, 11.): PIER.append((*fr.p(u, 0), a, py + 4.4, py, .5, 0, 5, 0)) if roof and not any(h_.buffer(.6).contains(Point(fr.p(u, 0))) for h_ in holes) else None
    for u in (-L / 4, L / 4): sign(f'{name}站', fr, u, 0, py + 3.2, 0, 1)
    for sg in (-1, 1): wall(fr.p(sg * L / 2, -w / 2), fr.p(sg * L / 2, w / 2), py, py, 2); STOP.append((name, code, kind, *map(float, fr.p(0, sg * (w / 2 + 1.7))), py, a))
    return fr, L, w
nz = near_plat((7412, 3359), 8)[0]; fr = Fr(nz.centroid.coords[0], ang(nz) + math.pi); tv = tv_(fr, 'standard_gauge', r=70); say('楠梓 tracks', np.round(tv, 1)); gaps = [(a + 1.8, b - 1.8) for a, b in zip(tv[:-1], tv[1:]) if b - a > 7.5 and a > -60]; say('room between tracks', np.round(gaps, 1))
def over_tracks(name, fr, u0, Ps, y, w, ends):
    """bridge across all tracks with a stair down to every platform and one at either end"""
    vs = [v for v0, v1, _ in Ps for v in (v0, v1)] + list(ends); b = fr.box(u0 - w / 2, u0 + w / 2, min(vs), max(vs)); surf('conc', b, y); gp = []; hs_ = {}
    for v0, v1, py in Ps:
        m = (v0 + v1) / 2; sw = min(2.4, (v1 - v0) * .5); r = (y - py) / .52; gp.append(fr.box(u0 + w / 2 - .4, u0 + w / 2 + .4, m - sw / 2, m + sw / 2)); stair(fr, u0 + w / 2, u0 + w / 2 + r, m - sw / 2, m + sw / 2, y, py)
    for v in ends: r = y / .52; sg = -1 if v == min(vs) else 1; gp.append(fr.box(u0 - w / 2 - .4, u0 - w / 2 + .4, *sorted((v, v - sg * 2.4)))); stair(fr, u0 - w / 2, u0 - w / 2 - r, *sorted((v, v - sg * 2.4)), y, 0); sign(f'{name}站', fr, u0 - w / 2 - r - .3, v - sg * 1.2, 2.8, math.pi / 2, 0)
    around(b, y, 2, gp); ROOF.append((b.buffer(.6, join_style='mitre'), y + 3.4, fr.a + math.pi / 2, ''))
    for v0, v1, py in Ps: PIER.append((*fr.p(u0, (v0 + v1) / 2), fr.a, y, py, 1, 0, 6, 0))
Ps = []; f2, L, w = open_plat('楠梓', 'TRA', 'tra', nz, 1.0); v_ = fr.inv(np.array(nz.exterior.coords))[1]; Ps.append((float(np.median(v_[v_ < 0])) if (v_ < 0).any() else -4, float(np.median(v_[v_ > 0])), 1.0))
for g0, g1 in gaps[-2:]:
    if g1 - g0 > 4 and g1 < Ps[0][0] + 1: open_plat('楠梓', 'TRA', 'tra', fr.box(-100, 100, g0, min(g1, g0 + 8)), 1.0); Ps.append((g0, min(g1, g0 + 8), 1.0))
over_tracks('楠梓', fr, -34, Ps, 6.6, 5, (min(tv) - 6.5,))
# Xinzuoying and the high-speed rail terminus: six platforms, one hall above them
big = [p for p in plats if p['g'].distance(Point(5700, 7770)) < 60 and p['g'].minimum_rotated_rectangle.length > 400 and p['g'].area > 800]; A_ = ang(big[0]['g']); fr = Fr((5692, 7772), A_); rows = []
for p in big:
    u, v = fr.inv(np.array(p['g'].minimum_rotated_rectangle.exterior.coords)); hsr = (v.max() + v.min()) / 2 > 0; rows.append(((v.min() + v.max()) / 2, v.min(), v.max(), u.min(), u.max(), p['name'], p['g']))
rows.sort(key=lambda r: r[0]); say('platforms', [(round(r[0], 1), round(r[1], 1), round(r[2], 1), round(r[3]), round(r[4]), r[5]) for r in rows]); tv = tv_(fr, 'standard_gauge', r=90); say('tracks', np.round(tv, 1))
HU, HV, HY = (-89, 63), (-75, 70), 7.2; hall = fr.box(*HU, *HV); HO = []; nT = 0
for k, (m, v0, v1, u0, u1, n, g) in enumerate(rows):
    kind = 'hsr' if m > -8 else 'tra'; nm, code, py = ('高鐵左營', 'HSR', 1.15) if kind == 'hsr' else ('新左營', 'TRA', 1.0); w = min(3.0, (v1 - v0) * .42); r = (HY - py) / .52; hs_ = [fr.box(*sorted((sg * 16, sg * (16 + r))), m - w / 2, m + w / 2) for sg in (-1, 1)]; HO += hs_; p = fr.box(u0, u1, v0, v1); surf('plat', p, py, th=py, low=True)
    for sg, q in zip((-1, 1), hs_): stair(fr, sg * 16, sg * (16 + r), m - w / 2, m + w / 2, HY, py); around(q, HY, 2, [LineString([fr.p(sg * 16, m - 2.5), fr.p(sg * 16, m + 2.5)]).buffer(.4)])
    for a, b in ((u0 + 4, HU[0] - 3), (HU[1] + 3, u1 - 4)):
        ROOF.append((fr.box(a, b, v0 - .3, v1 + .3), py + 5.1, A_, '')); [PIER.append((*fr.p(u, m), A_, py + 5.1, py, .6, 0, 5, 0)) for u in np.arange(a + 4, b - 2, 12.)]
    for u in (-80, -52, 50): PIER.append((*fr.p(u, m), A_, HY, py, 1, 0, 6, 0))
    for v, sg in ((v0, -1), (v1, 1)):
        t_ = [q for q in tv if 0 < (q - v) * sg < 4]
        if t_: nT += 1; STOP.append((nm, code, kind, *map(float, fr.p((u0 + u1) / 2, t_[0] if sg > 0 else t_[-1])), py, A_))
    for u in (-120, 0, 110): sign(f'{nm}站 {n}', fr, u, m, py + 3.4, 0, 1)
FV = {'tra': (-75, -60), 'hsr': (57, 70)}; lob = {k: fr.box(-60, 45, *v) for k, v in FV.items()}
for k, (v0, v1) in FV.items():      # street level: a lobby on either front, stairs up to the hall
    m = (v0 + v1) / 2; out = v0 if k == 'tra' else v1; surf('plat', lob[k], .12, th=.12, low=True); dr = [fr.box(u - 3, u + 3, out - .6, out + .6) for u in (-40, -8, 25)]
    for l in lines(LineString(lob[k].exterior.coords).difference(unary_union(dr))): c_ = np.array(l.coords); [wall(a, b, .12, .12, 7) for a, b in zip(c_[:-1], c_[1:])]
    for u0, u1 in ((-34, -20), (20, 6)): HO.append(fr.box(*sorted((u0, u1)), m - 3.2, m + 3.2)); stair(fr, u0, u1, m - 3, m + 3, .12, HY); around(HO[-1], HY, 2, [LineString([fr.p(u1, m - 4), fr.p(u1, m + 4)]).buffer(.4)])
    sign('高鐵左營站' if k == 'hsr' else '新左營車站', fr, -8, out + (1 if k == 'hsr' else -1) * .6, 9.6, 0 if k == 'tra' else math.pi, 3)
surf('conc', hall.difference(unary_union(HO)), HY, th=.7); around(hall, HY, 7); ROOF.append((fr.box(HU[0] - 4, HU[1] + 4, HV[0] - 4, HV[1] + 4), HY + 7.8, A_, '左營'))
for u in np.arange(HU[0] + 6, HU[1], 24.):
    for v in (-57.5, -26.8, -9, 11, 25.5, 45, 56.2):
        if min(abs(v - q) for q in tv) > 2.2: PIER.append((*fr.p(u, v), A_, HY + 7.8, 0, 1, 0, 6, 0))
say('grand station: platform edges with a track', nT)
# ---- light rail stops at street level
for p in plats:
    if p['g'].distance(Point(5500, 11200)) < 420 and p['g'].area < 260: open_plat('新上國小' if p['g'].centroid.x > 5500 else '愛河之心', 'C', 'lrt', p['g'], .35)
# ---- underpasses for cars and scooters
EA, EB, EL, lvE = Q['EA'], Q['EB'], Q['EL'], Q['lvE']; adj = Q['adj']; ROAD_CUT = []
def piece(a, b, ya, yb, w, kind='ramp'):
    q = LineString([a, b]).buffer(w / 2, cap_style='flat'); CUT.append((q, tuple(a), tuple(b), ya, yb, kind)); return q
for (n, c_, kd), L in DK['CUTS'].items():
    if kd != 'road' or n in (None, '鼎金系統交流道', '左營端'): continue
    for c in L:
        P, d, w = c['P'], c['d'], c['w'] + 1.2; b = np.nonzero(c['below'])[0]
        if len(b) < 2: continue
        P, d = P[b], d[b]; deep = -5. if c['w'] > 4 and n == '大中地下道' else -3.9; X = []
        if d.max() > 110:
            y = np.maximum(deep, -.072 * d); f = y <= deep + .01; X = [(P[k], P[k + 1], float(y[k]), float(y[k + 1]), bool(f[k] and f[k + 1])) for k in range(len(P) - 1)]
        else:
            X = [(P[k], P[k + 1], deep, deep, True) for k in range(len(P) - 1)]; ok = True
            for end in (0, -1):
                nd = int(np.hypot(*(PX - P[end]).T).argmin()); dr = P[end] - P[1 if end == 0 else -2]; dr = dr / np.hypot(*dr); path = [nd]; l = 0; pe = None
                while l < 40:
                    cn = [(float((PX[j] - PX[nd]) @ dr / max(.1, np.hypot(*(PX[j] - PX[nd])))), j, e) for j, e in adj[nd] if lvE[e] == 0 and not Q['rail'][e] and not Q['foot'][e] and j not in path]
                    if not cn or max(cn)[0] < .6 or len(cn) > 1 and l > 0 and len(path) > 1 and l > 24: break
                    _, j, e = max(cn); dr = (PX[j] - PX[nd]) / max(.1, np.hypot(*(PX[j] - PX[nd]))); l += EL[e]; nd = j; path.append(j)
                if l < 21: ok = False; break
                s_ = 0
                for a, b_ in zip(path[:-1], path[1:]): q = np.hypot(*(PX[b_] - PX[a])); X.append((PX[a], PX[b_], deep * (1 - s_ / l), deep * (1 - (s_ + q) / l), False)); s_ += q
            if not ok: say('  no room for the ramps of', n, 'stays at street level'); continue
        for a, b_, ya, yb, lid in X:
            if lid: VOID.append((LineString([a, b_]).buffer(w / 2, cap_style='square'), deep, -.75, None))
            else: piece(a, b_, ya, yb, w)
        op = unary_union([q[0] for q in CUT if q[5] == 'ramp'][-sum(not x[4] for x in X):]).buffer(.05); cl = unary_union([LineString([a, b_]).buffer(w / 2 + .2, cap_style='flat') for a, b_, _, _, lid in X if lid]); ROAD_CUT.append(op)
        for l in lines(op.boundary.difference(unary_union([Point(P_).buffer(w / 2 + .4) for P_ in [x[1] for x in X if not x[4] and max(x[2], x[3]) > -.01] + [x[0] for x in X if not x[4] and max(x[2], x[3]) > -.01]]))):
            q = np.array(l.coords); [wall(a, b_, 0, 0, 2) for a, b_ in zip(q[:-1], q[1:])]
        say('underpass', n, 'covered', round(sum(np.hypot(*(x[1] - x[0])) for x in X if x[4])), 'm, ramps', round(sum(np.hypot(*(x[1] - x[0])) for x in X if not x[4])), 'm')
# railway cutting south of the grand station
for t in TRK:
    y = t['y']; P = t['P']
    for k in range(len(P) - 1):
        if y[k] > -.02 and y[k + 1] > -.02 or t['c'] != 'standard_gauge': continue
        if min(y[k], y[k + 1]) > -5.35: CUT.append((LineString([P[k], P[k + 1]]).buffer(3.2, cap_style='square'), tuple(P[k]), tuple(P[k + 1]), float(y[k]), float(y[k + 1]), 'rail'))
rc = unary_union([c[0] for c in CUT if c[5] == 'rail']).buffer(.6).buffer(-.55)
for l in lines(rc.boundary):
    q = np.array(l.simplify(.3).coords)
    for a, b_ in zip(q[:-1], q[1:]): wall(a, b_, 0, 0, 2)
say('surfaces', len(G_), 'walls', len(WALL), 'piers', len(PIER), 'voids', len(VOID), 'cuts', len(CUT), 'stops', len(STOP), 'signs', len(SIGN))
pickle.dump(dict(TRK=TRK, G=G_, WALL=WALL, PIER=PIER, VOID=VOID, CUT=CUT, SIGN=SIGN, STOP=STOP, ROOF=ROOF, OUT=OUT_, HALL=hall, LOB=lob), open(f'{GEO}/stations.pkl', 'wb')); say('END')
