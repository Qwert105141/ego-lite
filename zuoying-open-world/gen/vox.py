"""Ground, houses, landmarks, trees and lamps of one sheet as voxel runs, with the exact outlines the realistic view needs.
`vox.py I J` does one block of the map, `vox.py L` the old town and the lake in one piece (its hand-made places are written in the frame of the first map). `vox.py plan` chooses the houses that get shops inside."""
import sys, time
from common import *
import common as _c, play as _p0
from shapely import STRtree
import math, collections, heapq
from scipy import ndimage as nd
say = lambda *a: print(*a, flush=True); T0_ = time.time(); MODE = sys.argv[1]; PAD = 96; GW, GD = _c.W, _c.D
LOWN = (2688, 7344, 5872, 9488)      # the part drawn by the sheet of the lake
if MODE == 'L': X0, Z0, W, D, OWN, TAG = OX, OZ, 5824 + 96, 2304, LOWN, 'L'
elif MODE == 'plan': X0 = Z0 = 0; OWN = (0, 0, W, D)
else:
    I_, J_ = int(sys.argv[1]), int(sys.argv[2]); OWN = (I_ * 1536, J_ * 1536, min(GW, I_ * 1536 + 1536), min(GD, J_ * 1536 + 1536)); X0, Z0 = max(0, OWN[0] - PAD), max(0, OWN[1] - PAD); W, D = min(GW, OWN[2] + PAD) - X0, min(GD, OWN[3] + PAD) - Z0; TAG = f'{I_}_{J_}'
FR = box(X0, Z0, X0 + W, Z0 + D); mvl = lambda q: aff.translate(q, -X0, -Z0); ras0 = _c.ras
def ras(geoms, touched=False, w=None, d=None, x0=0, z0=0): return ras0(geoms, touched, w or W, d or D, x0, z0)
_ld = {}
def load(n):      # the public map, in the frame of this sheet
    if n not in _ld: _ld[n] = [{**r, 'g': mvl(r['g'])} for r in _c.load(n) if r['g'].intersects(FR)]
    return _ld[n]
def RN(x, z, k=0): return np.random.default_rng([int(x * 4) & 0xfffff, int(z * 4) & 0xfffff, k])
def hsh(i, j, k):      # the same throw of the dice for the same place, on whatever sheet
    h = (np.asarray(i).astype('u8') * np.uint64(0x9E3779B97F4A7C15)) ^ (np.asarray(j).astype('u8') * np.uint64(0xC2B2AE3D27D4EB4F)) ^ np.uint64(k * 0x165667B19E3779F9 & (1 << 64) - 1); h ^= h >> np.uint64(29); h *= np.uint64(0xBF58476D1CE4E5B9); h ^= h >> np.uint64(32); h *= np.uint64(0x94D049BB133111EB); h ^= h >> np.uint64(31); return (h >> np.uint64(11)).astype('f8') / (1 << 53)
B_ALL = pickle.load(open(f'{GEO}/town.pkl', 'rb'))
if MODE == 'plan':      # shops of the old map keep their place, new ones stand near the stations and schools of Nanzih
    _t = open('cityrooms.py').read(); _e = dict(OX=OX, OZ=OZ); exec(_t[_t.index('CITY = ['):_t.index('THEME = {}')], _e); cand = [(i, b) for i, b in enumerate(B_ALL) if not b['n'] and b['k'] in ('town', 'lot') and 200 < b['a'] < 2600]; TR = STRtree([b['p'] for _, b in cand]); out = {}
    for ci, c in enumerate(_e['CITY']):
        q = Point(c[0] + OX, c[1] + OZ); far = ci >= _e['NOLD']; best = None
        for k in TR.query(q.buffer(170 if far else 32)):
            i, b = cand[k]; d = b['p'].distance(q)
            if i in out or b['a'] < (380 if far else 200) or b['p'].buffer(-6.5).is_empty or far and b['f'] > 9: continue
            s = d + (0 if 420 < b['a'] < 1500 else 40) * far
            if best is None or s < best[0]: best = (s, i, b)
        if best and best[0] < (210 if far else 32): out[best[1]] = ci; say(c[2], 'house', best[1], round(best[2]['a']), 'm2', round(best[0], 1), 'm away', [round(v) for v in best[2]['p'].centroid.coords[0]])
        else: say('NO PLACE for', c[2])
    pickle.dump(out, open(f'{GEO}/theme.pkl', 'wb')); sys.exit()
NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}; FURN = json.load(open('furn.json')); FI = {n: i for i, n in enumerate(FURN)}
G_ = {k: np.load(f'{GEO}/G_{k}.npy', mmap_mode='r')[Z0:Z0 + D, X0:X0 + W] for k in ('g', 'S', 'fl')}; g, S, fl = [np.array(G_[k]) for k in ('g', 'S', 'fl')]; ST_ = pickle.load(open(f'{GEO}/streets.pkl', 'rb')); STA = pickle.load(open(f'{GEO}/stations.pkl', 'rb')); DEK = pickle.load(open(f'{GEO}/decks.pkl', 'rb')); GPO = pickle.load(open(f'{GEO}/G_poly.pkl', 'rb'))
ISL = [mvl(p) for p in ST_['isles'] if p.intersects(FR)]; islM = ras(ISL); road = (fl & 1 > 0) & ~islM; foot, water, veg, closed = fl & 2 > 0, fl & 4 > 0, fl & 8 > 0, fl & 128 > 0; under, lowd, cutM = fl & 16 > 0, fl & 32 > 0, fl & 64 > 0; S[islM] = ID['grass']
LAKE, ISLE, CAUSE = [mvl(p) for p in (_p0.LAKE, _p0.ISLE, _p0.CAUSE)]; Z_ = lambda t=bool: np.zeros((D, W), t); deck, tunM, troof, rbM, emb, bw = [Z_() for _ in range(6)]; plat = ras(ISLE) if MODE == 'L' else Z_(); hill = g
lu, inf = load('land_use'), load('infrastructure'); plc = []; A = {}; roadU_ = unary_union([mvl(p) for p in GPO['roadU'] if p.intersects(FR)]); sea = main = Polygon(); K = dict(roadU=roadU_, sea=sea)
TH = {}; themes = pickle.load(open(f'{GEO}/theme.pkl', 'rb')) if os.path.exists(f'{GEO}/theme.pkl') else {}; B = []
for i, b in enumerate(B_ALL):
    if b['p'].intersects(FR): B.append({**b, 'p': mvl(b['p']), 'gi': i, 'est': 0, 'fr': b.get('fr'), 'row': b.get('row', 9)})
del B_ALL
V = np.zeros((D, W, H), 'u1'); EID = Z_('i4'); FAC = []; FINE = []; PAR = set(); BID = Z_('i4'); WB = nd.binary_dilation(cutM) | plat; out = []; rng = np.random.default_rng(9)
NOTREE = road | foot | water | plat | under | cutM | nd.binary_dilation(lowd, iterations=2) | ras([mvl(p) for p in [v[0] for v in STA['CUT']] + [r[0] for r in STA['ROOF']] + STA['OUT'] if p.intersects(FR)]); say('sheet', TAG, W, D, 'houses', len(B), round(time.time() - T0_, 1))

# ================================================================ buildings
def flat(m, sub, base): a = g[sub]; a[m] = base
def cellmask(p, pad=1):
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - pad)), int(max(1, math.floor(z0) - pad)); x1, z1 = int(min(W - 1, math.ceil(x1) + pad)), int(min(D - 1, math.ceil(z1) + pad)); 
    if x1 <= x0 or z1 <= z0: return np.zeros((1, 1), bool), np.s_[1:2, 1:2], 1, 1
    m = ras(p, w=x1 - x0, d=z1 - z0, x0=x0, z0=z0); return m, np.s_[z0:z1, x0:x1], x0, z0
def edges(p):
    o = []
    for ring in [p.exterior, *p.interiors]:
        c = np.array(ring.coords)
        if (ring.is_ccw): c = c[::-1]                      # outward normal = (dz, -dx) once projected x right, z down
        if ring is not p.exterior: c = c[::-1]
        for a, b in zip(c[:-1], c[1:]):
            if np.hypot(*(b - a)) > .5: o.append((a, b))
    return o
nb = 0; STREET = roadU_.buffer(4.5); shapely.prepare(STREET)
def street(a, b):   # does this wall look at a street?
    d = b - a; m = (a + b) / 2 + np.array([d[1], -d[0]]) / np.hypot(*d) * 2; m2 = (a + b) / 2 + np.array([-d[1], d[0]]) / np.hypot(*d) * 2; return bool(shapely.contains_xy(STREET, *m) or shapely.contains_xy(STREET, *m2))
def building(p, h, wall, win, base=None, roof='roof_gray', typ=1, bw_=None, per=3.19, ww=2.09, fh=3., wy=(.9, 2.34), bh=0., skip=.56, kind=1, blank=None, hollow=0, parapet=1, topcol=None, fronts=None, solid='concrete', rim4=0):
    """one prism; returns its base level (metres above the plain)"""
    global nb
    m, sub, x0, z0 = cellmask(p); m &= ~water[sub]
    if m.sum() < 6: return None
    base = int(round(np.percentile(g[sub][m], 35))) if base is None else base; base = max(0, base); y0 = 8 + base; h = int(min(h, H - 2 - y0)); nb += 1; BID[sub][m] = nb; WB[sub] |= m; flat(m, sub, base); NOTREE[sub] |= nd.binary_dilation(m, iterations=2)
    E_ = edges(p); f0 = len(FAC); wi, wn, bi = ID[wall], ID[win], ID[bw_ or wall]
    for i, (a, b) in enumerate(E_):
        L = np.hypot(*(b - a)); ok = typ and L > 2.4 and (fronts is None or any(abs(np.dot((b - a) / L, [f[1], -f[0]])) > .9 for f in fronts) or street(a, b))
        FAC.append([a[0], a[1], b[0], b[1], y0, h, typ if ok else 0, wi, wn, bi, per, ww, fh, wy[0], wy[1], bh, skip, kind])
    rim = m & ~nd.binary_erosion(m, structure=np.ones((3, 3)) if parapet and not rim4 else None)   # 8 neighbours: inner and outer steps share no corner, so both can be pulled straight
    if parapet and not rim4 and p.area > 24: PAR.add(nb)
    inner = m & ~rim; zi, xi = np.nonzero(inner); top = y0 + h - 1 - (1 if parapet and h > 4 else 0)
    if not hollow: V[zi + z0, xi + x0, y0:top + 1] = ID[solid]
    V[zi + z0, xi + x0, top] = ID[roof]; zr, xr = np.nonzero(rim)
    if len(zr) and E_:
        P = np.c_[xr + x0 + .5, zr + z0 + .5]; a_ = np.array([e[0] for e in E_]); d_ = np.array([e[1] for e in E_]) - a_; L2 = (d_ ** 2).sum(1); t = np.clip(((P[:, None] - a_) * d_).sum(2) / L2, 0, 1); w_ = np.hypot(*np.moveaxis(P[:, None] - a_ - t[..., None] * d_, 2, 0)).argmin(1); EID[zr + z0, xr + x0] = f0 + w_ + 1; c = np.full(h, wi, 'u1')
        if bh: c[:int(round(bh))] = bi
        if not parapet: c[-1] = ID[roof]      # flat roof sheets reach over the wall
        V[zr + z0, xr + x0, y0:y0 + h] = c
    out.append((p, nb)); return base
TW = [('town_white', .3), ('town_beige', .22), ('town_gray', .16), ('town_brown', .1), ('town_pink', .1), ('town_green', .07), ('brick_red', .05)]; TWn = [t[0] for t in TW]; TWp = np.array([t[1] for t in TW]); TWp /= TWp.sum()
BIGW = [('cream', 'win_dark'), ('white', 'win_blue'), ('stonebeige', 'win_dark'), ('wall_gray', 'win_dark'), ('wall_tile', 'win_teal'), ('brick_pink', 'win_dark'), ('tan', 'win_dark')]
def shed_on(p, base, h, col):
    q = p.buffer(-2.7)
    if q.is_empty or q.area < 9: return
    q = max(polys(q), key=lambda t: t.area); mr = q.minimum_rotated_rectangle; c = np.array(mr.exterior.coords)[:4]
    if np.hypot(*(c[1] - c[0])) < np.hypot(*(c[2] - c[1])): c = np.roll(c, -1, 0)
    t = rng.uniform(.4, .8); r = Polygon([c[0], c[0] + (c[1] - c[0]) * t, c[3] + (c[2] - c[3]) * t, c[3]]).intersection(q)
    if r.is_empty or r.geom_type != 'Polygon': return
    m, sub, x0, z0 = cellmask(r); z, x = np.nonzero(m); y = 8 + base + h - 1; FINE.append((r, m, x0, z0)); V[z + z0, x + x0, y:y + 2] = ID['town_gray']; V[z + z0, x + x0, y + 2] = ID[col]
def tank_on(p, base, h):
    c = p.representative_point(); x, z = int(c.x + rng.integers(-2, 3)), int(c.y + rng.integers(-2, 3))
    if 0 < x < W and 0 < z < D and BID[z, x] == nb: V[z, x, 8 + base + h - 2:8 + base + h + 1] = ID['chrome']
SPEC = {}; named = {}
def note(b, base, h): named.setdefault(b['n'], []).append((b['p'].centroid.x, b['p'].centroid.y, 8 + base, h, b['p']))
exec(open('landmarks.py').read()); exec(open('places.py').read())
if MODE != 'L': OURS = []
TB_ = STRtree([b['p'] for b in B]) if B else None; LONE = {id(b) for b in B if b['a'] < 45 and len(TB_.query(b['p'].buffer(2.5), predicate='intersects')) < 2}      # kiosks and sheds standing alone are one storey
for b in sorted(B, key=lambda b: b['k'] == 'lot'):
    p, f, k = b['p'], b['f'] if id(b) not in LONE else 1, b['k']; c_ = p.centroid; rng = RN(c_.x + X0, c_.y + Z0, 77)
    if b['gi'] in themes: themed(b, CITY[themes[b['gi']]]); continue
    if k not in ('temple',) and any(t.contains(c_) for t in OURS): continue
    if b['n'] in SPEC: r = SPEC[b['n']](b); (r and r[0] is not None and note(b, *r)); continue
    if k in ('town', 'lot'):
        col = str(rng.choice(TWn, p=TWp)); big = b['a'] > 330 or f > 7; h = 3 * f + 1
        if f == 1: h = 4
        if big and k == 'town':
            w_, n_ = BIGW[int(rng.integers(len(BIGW)))]; base = building(p, h + 1, w_, n_, base=b['base'], roof=b['roof'], per=4., ww=2.4, fh=3., wy=(.8, 2.4), bh=4 if f > 3 else 0, bw_='granite' if f > 3 else None, skip=1.5, kind=1); h += 1
        else: base = building(p, h, col, 'town_win', base=b['base'], roof=b['roof'], fronts=[b['fr']] if k == 'lot' and b['row'] < 3 and b['fr'] is not None else None, kind=1 if f > 1 else 0)
        if base is None: continue
        if f > 2 and b['a'] > 40:
            if rng.random() < .5: shed_on(p, base, h, str(rng.choice(['roof_tin', 'roof_tin', 'roof_green', 'roof_red', 'roof_blue'])))
            if rng.random() < .6: tank_on(p, base, h)
        if big and f > 9: shed_on(p, base, h, 'roof_gray')
    elif k == 'port':
        if b['a'] > 2500 and f > 3: h = 5 * f + 2; base = building(p, h, 'white', 'win_blue', base=b['base'], roof='roof_white', per=6, ww=4.4, fh=5, wy=(1.2, 3.4), bh=5, bw_='wall_gray', skip=2); rooftop_plant(p, base, h)      # fabs and workshops of the export zone
        else: h = 10 if b['a'] > 260 else 4; base = building(p, h, 'louver_gray' if h > 5 else 'town_white', 'win_dark', base=b['base'], roof=b['roof'], typ=0 if h > 5 else 1, parapet=0)
    elif k == 'school': h = int(round(3.6 * f)) + 1; base = building(p, h, 'cream', 'win_dark', base=b['base'], roof=b['roof'], per=3.6, ww=2.8, fh=4 if f < 3 else 3, wy=(.9, 2.6), skip=.8)
    elif k == 'temple': h = 7; base = temple(p, b)
    elif k == 'church': h = 9; base = building(p, h, 'white', 'win_curtain', base=b['base'], roof='roof_red', per=4, ww=1.4, fh=4, wy=(1, 3.4))
    else: h = 4; base = building(p, h, 'steel_white', 'win_dark', base=b['base'], roof=b['roof'], typ=0, parapet=0)
    if base is not None and b['n']: note(b, base, h)
say('buildings', nb, 'facades', len(FAC), round(time.time() - T0_, 1)); rng = np.random.default_rng(99)

# ================================================================ courts, streets, lamps
CT = []; QUAD = []
for t, n, x, z, a, L, Wd, col in pickle.load(open(f'{GEO}/courts.pkl', 'rb')):
    x, z = x - X0, z - Z0
    if not (20 < x < W - 20 and 20 < z < D - 20): continue
    q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [L / 2 + 1.6, Wd / 2 + 1.2]; c, s = math.cos(a), math.sin(a); P = np.c_[x + q[:, 0] * c - q[:, 1] * s, z + q[:, 0] * s + q[:, 1] * c]; m = ras(Polygon(P))
    if BID[m].any() or water[m].any() or (road[m].mean() > .02) or not m.any(): continue
    y = int(round(np.median(g[m]))); mm = nd.binary_dilation(m, iterations=1); g[mm] = y; S[m] = ID[col]; NOTREE[nd.binary_dilation(m, iterations=2)] = 1; V[mm, 8:20] = 0; CT.append(dict(t=t, n=n, x=x, z=z, a=round(a, 4), L=L, W=Wd, y=8 + y, i=0)); QUAD.append((col, P))
extra_structures()
for t, x, z, y, a, n in ST_['things'] + [(0, m[1], m[2], 0, 0, '') for m in ST_['mast'] if not m[8]]:
    x, z = int(x - X0), int(z - Z0)
    if 2 < x < W - 3 and 2 < z < D - 3: NOTREE[z - 1:z + 2, x - 1:x + 2] = 1
def street_lamps():
    for p in ST_['PC']:
        if p['up'] or p['tn'] or p['mi'] or p['s'] in ('alley', 'parking_aisle', 'driveway') or p['g'].length < 14 or not p['g'].intersects(FR): continue
        big = p['c'] in ('primary', 'secondary', 'tertiary', 'trunk', 'motorway'); st = 32 if big else 42; q = p['g']; c0 = q.coords[0]; h0 = float(hsh(int(c0[0] * 4), int(c0[1] * 4), 3)); n = max(1, int(round(q.length / st)))
        for i in range(n):
            t = q.length * (i + .5) / n; a, b = q.interpolate(t - .5), q.interpolate(t + .5); d = np.array([b.x - a.x, b.y - a.y]); d /= max(1e-6, np.hypot(*d))
            for sg in ((1,) if p['ow'] else (1, -1) if big and p['w'] > 15 else ((1, -1)[(i + int(h0 * 2)) % 2],)):
                for o in np.arange(p['w'] / 2 + .6, p['w'] / 2 + 5, .5):
                    x, z = a.x - d[1] * o * sg - X0, a.y + d[0] * o * sg - Z0; xi, zi = int(x), int(z)
                    if not (4 < xi < W - 4 and 4 < zi < D - 4) or road[zi, xi]: continue
                    if not (water[zi, xi] or V[zi, xi, 8:20].any() or under[zi, xi] or cutM[zi, xi] or BID[zi, xi]): lampat(xi, zi, 8 if big else 6, math.atan2(d[0] * -sg, d[1] * sg))
                    break
def lampat(x, z, h, a):
    y = int(round(g[z, x])) + 8; V[z, x, y:y + h - 1] = ID['post']; V[z, x, y + h - 1] = ID['lamp']; LM['lamps'].append([x, y + h - 1, z, round(a, 2)]); NOTREE[z - 1:z + 2, x - 1:x + 2] = 1
street_lamps(); say('lamps', len(LM['lamps']), 'courts', len(CT), round(time.time() - T0_, 1))

def connect_rooms():
    """every furnished room can be walked to from the lift: footprints are not rectangles, so a planned room may fall outside or behind a wall"""
    IN = ID['indoor']; R = collections.defaultdict(list); lift = collections.defaultdict(list); drop = []; cut = 0
    for r in LM['rooms']: R[(r[0], r[8])].append(r)
    for l in LM['lifts']: lift[l[0]].append((int(l[1]), int(l[2])))
    for (nm, y), rs in R.items():
        if not lift[nm]: continue
        y = int(y); x0 = max(0, int(min(r[3] for r in rs)) - 60); x1 = int(max(r[3] for r in rs)) + 60; z0 = max(0, int(min(r[4] for r in rs)) - 60); z1 = int(max(r[4] for r in rs)) + 60
        L_ = [(a - x0, b - z0) for a, b in lift[nm] if x0 + 3 < a < x1 - 3 and z0 + 3 < b < z1 - 3]
        if not L_: continue
        for r in rs:
            fr = (V[z0:z1, x0:x1, y:y + 2] == IN).all(2); lb, _n = nd.label(fr); main = set()
            for a, b in L_: main |= set(np.unique(lb[b - 3:b + 4, a - 3:a + 4])) - {0}
            cx, cz = int(r[3]) - x0, int(r[4]) - z0; q = [k for k in np.unique(lb[max(0, cz - 2):cz + 3, max(0, cx - 2):cx + 3]) if k]
            if not q: drop.append(id(r)); continue                                   # the middle of the room is outside the house
            if set(q) & main: continue
            me = np.isin(lb, q); ok = np.isin(lb, list(main)); mine = BID[z0:z1, x0:x1] == np.bincount(BID[z0:z1, x0:x1][me | ok]).argmax(); inner = nd.binary_erosion(mine, iterations=2) | fr     # never open the outer wall
            d = np.full(fr.shape, 1e9); d[me] = 0; Q = [(0., *map(int, p)) for p in zip(*np.nonzero(me))]; heapq.heapify(Q); par = {}; end = None
            while Q:
                c, b, a = heapq.heappop(Q)
                if c > d[b, a]: continue
                if ok[b, a]: end = (b, a); break
                for db, da in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    e, f = b + db, a + da
                    if not (1 <= e < fr.shape[0] - 1 and 1 <= f < fr.shape[1] - 1) or not inner[e, f]: continue
                    k = c + (.2 if fr[e, f] else 3)
                    if k < d[e, f]: d[e, f] = k; par[(e, f)] = (b, a); heapq.heappush(Q, (k, e, f))
            if end is None: drop.append(id(r)); continue
            while end in par:
                b, a = end
                for db in (0, 1):
                    for da in (0, 1):
                        if inner[b + db, a + da] and not fr[b + db, a + da]: V[z0 + b + db, x0 + a + da, y:y + 3] = IN
                end = par[end]
            cut += 1
    LM['rooms'] = [r for r in LM['rooms'] if id(r) not in set(drop)]; say('rooms', len(LM['rooms']), 'opened', cut, 'outside the walls', len(drop))
connect_rooms()

# ================================================================ trees
occ = NOTREE | water | road | islM | (V[:, :, 8:].any(2)); near = nd.distance_transform_edt(~occ); vf = nd.uniform_filter(veg.astype('f4'), 7); TR = []; cover = Z_()
def tree(x, z, r, h, c, k): TR.append((x, z, r, h, c, k))
noise = lambda x, z: .5 + .25 * np.sin(x * .013 + np.sin(z * .009) * 2) + .25 * np.sin(z * .017 + np.sin(x * .011) * 2)
for sp, cond, rr in ((8.8, vf > .7, (4.1, 5.0)), (6.6, (vf > .38) & (vf <= .7), (2.3, 3.1))):
    dz = sp * .87; J = np.arange(int(Z0 / dz), int((Z0 + D) / dz) + 1); I = np.arange(int(X0 / sp), int((X0 + W) / sp) + 1); I, J = [a.ravel() for a in np.meshgrid(I, J)]; k0 = int(sp * 10); a = I * sp + (J % 2) * sp / 2 + (hsh(I, J, k0) - .5) * sp * .56 - X0; b = J * dz + (hsh(I, J, k0 + 1) - .5) * sp * .56 - Z0; ok = (a > 4) & (a < W - 5) & (b > 4) & (b < D - 5); I, J, a, b = I[ok], J[ok], a[ok], b[ok]; zi, xi = b.astype(int), a.astype(int); far = closed[zi, xi]; ok = cond[zi, xi] & (near[zi, xi] >= (2.2 if sp > 8 else 1.6)) & (~far | (hsh(I, J, 5) < .55)); I, J, a, b, zi, xi = [q[ok] for q in (I, J, a, b, zi, xi)]; n_ = noise(a + X0, b + Z0); u = hsh(I, J, k0 + 2); k = np.where(u < .55 - .3 * n_, 0, np.where(u < .85 - .3 * n_, 1, 2)); r = np.minimum(rr[0] + (rr[1] - rr[0]) * hsh(I, J, k0 + 3), near[zi, xi] + 1.6); h = 2 + np.floor(hsh(I, J, k0 + 4) * 3) if sp > 8 else np.full(len(a), 2.); c = r * (.75 + .2 * hsh(I, J, k0 + 5)); TR += list(zip(a, b, r, h, c, k))
def row(line, step, seed, off, kinds, need=1.2, isle=False):      # trees along a street, a bank or on an island between lanes
    n = int(line.length // step)
    for i in range(n):
        q = line.interpolate((i + .5) * step); x, z = q.x - X0, q.y - Z0
        if not (5 < x < W - 6 and 5 < z < D - 6): continue
        u = [float(hsh(int(q.x * 2), int(q.y * 2), seed + j)) for j in range(4)]; x += (u[0] - .5) * off; z += (u[1] - .5) * off; xi, zi = int(x), int(z)
        if isle and (not islM[zi, xi] or NOTREE[zi, xi]) or not isle and near[zi, xi] < need: continue
        k = kinds[int(u[2] * len(kinds))]; tree(x, z, *((2.3, 6. + int(u[3] * 3), 1.5, 4) if k == 4 else (2.2 + u[3], 3., 1.8 + u[3] * .8, k)))
if MODE == 'L' or _p0.LAKE.buffer(20).intersects(FR): row(_p0.LAKE.buffer(6.5).exterior, 9.5, 21, 2., [0, 1, 2, 2, 4, 4])      # a loose row along the lakeside walk, palms here and there
for p in ST_['isles']:      # planted islands between the lanes
    if p.area < 40 or not p.intersects(FR): continue
    m = p.minimum_rotated_rectangle; c = np.array(m.exterior.coords)[:4]; q = p.buffer(-.55)
    if q.is_empty: continue
    nm_ = int(hsh(int(c[0][0]) // 900, int(c[0][1]) // 900, 31) * 3); z = np.array(p.exterior.coords); ix = [[2, 1], [4], [3, 2]][nm_]
    for r in polys(q):      # its middle line: halfway between the two long sides
        E_ = np.array(r.exterior.coords); j = np.hypot(*(E_ - E_[0]).T).argmax(); a, b = LineString(E_[:j + 1]), LineString(E_[j:][::-1]) if len(E_) - j > 1 else LineString(E_[:j + 1]); n = max(2, int(a.length / 4)); mid = LineString([((a.interpolate(t, True).x + b.interpolate(t, True).x) / 2, (a.interpolate(t, True).y + b.interpolate(t, True).y) / 2) for t in np.linspace(0, 1, n)])
        if mid.length > 9: row(mid, 8.5, 41, .3, ix, isle=True)
for p in ST_['PC']:      # rows along the avenues where the walk is wide enough
    if p['up'] or p['tn'] or p['mi'] or p['c'] not in ('primary', 'secondary', 'tertiary', 'trunk') or p['g'].length < 30 or not p['g'].intersects(FR): continue
    h0 = int(hsh(len(p['name'] or ''), ord((p['name'] or '路')[0]), 8) * 4); ix = [[2, 1], [0, 1], [3, 2], [4]][h0]
    for sg in (-1, 1):
        o = p['g'].offset_curve(sg * (p['w'] / 2 + 1.7))
        for l in lines(o): row(l, 8.2, 51 + sg, .4, ix, need=1.)
for x, z in LM.get('trees', []): tree(x, z, 1.5, 4, 1.3, 4)
seen = {}; T2 = []
for t in TR:      # no two trunks in one place
    c = (int(t[0] // 2.5), int(t[1] // 2.5))
    if any((c[0] + i, c[1] + j) in seen and math.hypot(seen[(c[0] + i, c[1] + j)][0] - t[0], seen[(c[0] + i, c[1] + j)][1] - t[1]) < 2.4 for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
    seen[c] = t; T2.append(t)
TR = T2; say('trees', len(TR), round(time.time() - T0_, 1))

# ================================================================ ground arrays, paint in the cells, edges
E = 8 + g; HG = np.maximum(2, (np.round(E) - 1)).astype(int); HF = np.clip(np.round((E - np.round(E)) * 254), -127, 127).astype('i1'); HG[water] = 1; HF[water] = 0; HG = HG.astype('u1'); wmask = WB | (nd.binary_dilation(water, iterations=2) & ~water & (g < 1.5) & (S != ID['rock']) & nd.binary_dilation(ras(K.get('QUAY', [])) if K.get('QUAY') else Z_(), iterations=3)) | (nd.binary_dilation(water, iterations=2) & ~water & (g < 1.5) & ~veg)
for x0, z0, x1, z1, w, c in ST_['LN']:    # block style wears its paint in the cells
    if w < 9 or w > 60 or c > 1 or not (X0 < x0 < X0 + W and Z0 < z0 < Z0 + D): continue
    n = int(max(1, np.hypot(x1 - x0, z1 - z0) / .6))
    for t in np.linspace(0, 1, n + 1):
        x, z = int(x0 + (x1 - x0) * t) - X0, int(z0 + (z1 - z0) * t) - Z0
        if 0 < x < W and 0 < z < D and S[z, x] == ID['asphalt']: S[z, x] = ID['asphalt_w' if c == 0 else 'asphalt_y']
from rasterio.features import rasterize as _rz
ISU = unary_union(ISL) if ISL else Polygon(); RDU = roadU_.difference(ISU)
def sd(m, geo):      # signed distance to the kerb, three samples to the metre
    o = np.zeros((D, W), 'f4'); ps = polys(geo); tr = STRtree(ps) if ps else None
    for z0 in range(0, D, 864):
        a, b = max(0, z0 - 8), min(D, z0 + 872); k = [(ps[i], 1) for i in tr.query(box(0, a, W, b))] if ps else []; q = _rz(k, out_shape=((b - a) * 3, W * 3), transform=(1 / 3, 0, 0, 0, 1 / 3, a), dtype='uint8') > 0 if k else np.zeros(((b - a) * 3, W * 3), bool); d = np.full(q.shape, -5.5, 'f4') if not q.any() else (nd.distance_transform_edt(q) - nd.distance_transform_edt(~q)) / 3; o[z0:min(D, z0 + 864)] = d[1::3, 1::3][z0 - a:z0 - a + min(864, D - z0)]
    return o
hard = np.isin(S, [ID[n] for n in ('grass', 'drygrass', 'dirt', 'forest', 'rock', 'mud')])
if water.any(): iw = nd.distance_transform_edt(water, return_distances=False, return_indices=True); hard = hard[iw[0], iw[1]]; del iw   # the edge of the water takes the kind of ground next to it
Gd = nd.distance_transform_edt(~hard).astype('f4') - nd.distance_transform_edt(hard).astype('f4'); Gd -= np.sign(Gd) * .5; sdf = np.stack([np.clip(np.round(128 + sd(road, RDU) / 5.3125 * 255), 0, 255), np.clip(np.round(128 + nd.gaussian_filter(Gd, .7) / 5.3125 * 255), 0, 255)], -1).astype('u1'); del Gd
# ---- kerb stones along every street edge, left out where a lane goes on behind it
CB = []; PCg = [p for p in ST_['PC'] if not p['up'] and not p['tn'] and p['g'].intersects(FR)]; wide = unary_union([mvl(p['g'].buffer(p['w'] / 2 + 5, cap_style='flat')) for p in PCg if not p['mi']]); nok = unary_union([mvl(p) for p in [ST_['zz'].intersection(FR)] + [q['p'] for q in DEK['G'] if q['low'].any() and q['p'].intersects(FR)]] + [mvl(c[0]).buffer(.4) for c in STA['CUT'] if c[0].intersects(FR)] + [mvl(p).buffer(1.2) for p in GPO['wat'] if p.intersects(FR)]); keepk = wide.difference(nok).intersection(box(1, 1, W - 1, D - 1)); shapely.prepare(keepk)
def solo(a, b): n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / (np.hypot(*n) + 1e-9); c = [(np.array(a) + b) / 2 + n * k for k in (-1.3, 1.3)]; return not all(0 <= x < W and 0 <= z < D and road[int(z), int(x)] for x, z in c)
def kerbs(p):
    for ring in [p.exterior, *p.interiors]:
        for q in lines(LineString(ring.coords).simplify(.12).intersection(keepk)):
            if q.length < 1.5: continue
            c = np.array(q.coords)
            for a, b in zip(c[:-1], c[1:]):
                n_ = max(1, int(np.hypot(*(b - a)) // 3)); t = [a + (b - a) * i / n_ for i in range(n_ + 1)]; k_ = [solo(t[i], t[i + 1]) for i in range(n_)]; i = 0
                while i < n_:
                    j = i
                    while j < n_ and k_[j]: j += 1
                    if j > i: CB.append((*t[i], *t[j]))
                    i = j + 1
for p in polys(roadU_): kerbs(p)
for p in ISL:      # islands have a kerb all round
    for ring in [p.exterior, *p.interiors]: c = np.array(ring.coords); CB += [(*a, *b) for a, b in zip(c[:-1], c[1:])]
say('kerbs', len(CB), round(time.time() - T0_, 1))
# ---- corners pulled onto the exact outlines
DX = np.zeros((D + 1, W + 1, 2), 'f4'); DB = np.full((D + 1, W + 1), 9., 'f4')
def straighten(p, mask, sub, x0, z0, lim=.95):
    m = np.pad(mask, 1); c = m[:-1, :-1].astype(int) + m[1:, :-1] + m[:-1, 1:] + m[1:, 1:]; cz, cx = np.nonzero((c > 0) & (c < 4))
    if not len(cz): return
    P = np.c_[cx + x0, cz + z0].astype(float); best = np.full(len(P), 1e9); Q = P.copy(); vs = []
    for ring in [r for q in polys(p) for r in (q.exterior, *q.interiors)]:
        C = np.array(ring.coords); vs.append(C[:-1])
        for a, b in zip(C[:-1], C[1:]):
            d = b - a; L2 = d @ d
            if L2 < 1e-6: continue
            lo, hi = np.minimum(a, b) - 2, np.maximum(a, b) + 2; k = np.nonzero((P[:, 0] > lo[0]) & (P[:, 1] > lo[1]) & (P[:, 0] < hi[0]) & (P[:, 1] < hi[1]))[0]
            if not len(k): continue
            t = np.clip(((P[k] - a) @ d) / L2, 0, 1); q = a + t[:, None] * d; r = np.hypot(*(P[k] - q).T); u = r < best[k]; best[k[u]] = r[u]; Q[k[u]] = q[u]
    if len(P) < 4000 and vs:
        for v in np.concatenate(vs):
            r = np.hypot(*(P - v).T); i = r.argmin()
            if r[i] < .9: Q[i] = v; best[i] = r[i] * .2
    for i in np.nonzero(best < lim)[0]:
        x, z = int(P[i, 0]), int(P[i, 1])
        if 0 < x < W and 0 < z < D and best[i] < DB[z, x]: DB[z, x] = best[i]; DX[z, x] = Q[i] - P[i]
for p, n in out:
    if n < 0: continue
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - 1)), int(max(1, math.floor(z0) - 1)); x1, z1 = int(min(W - 1, math.ceil(x1) + 1)), int(min(D - 1, math.ceil(z1) + 1))
    if x1 <= x0 or z1 <= z0: continue
    m_ = BID[z0:z1, x0:x1] == n; straighten(p, m_, None, x0, z0)
    if n in PAR:   # inner edge of the parapet
        q = p.buffer(-1.25, join_style='mitre')
        if not q.is_empty: straighten(q, nd.binary_erosion(m_, structure=np.ones((3, 3))), None, x0, z0, 1.2)
for p, m_, x0, z0 in FINE: straighten(p, m_, None, x0, z0, .9)
for c in STA['CUT']:      # edges of stairwells and underpasses
    if c[0].intersects(FR): p = mvl(c[0]); m_, sub, x0, z0 = cellmask(p); straighten(p, m_, None, x0, z0, .9)
for w_ in [mvl(p) for p in GPO['wat'] if p.intersects(FR)]:      # banks, a strip at a time so that long rivers stay cheap
    x0, z0, x1, z1 = w_.bounds
    for a in range(max(0, int(z0) - 1), min(D, int(z1) + 2), 128):
        for c in range(max(0, int(x0) - 1), min(W, int(x1) + 2), 128):
            q = w_.intersection(box(c - 3, a - 3, c + 131, a + 131))
            if not q.is_empty and water[a:a + 128, c:c + 128].any(): m_ = water[max(0, a - 1):a + 129, max(0, c - 1):c + 129]; straighten_edge = straighten(q, m_, None, max(0, c - 1), max(0, a - 1), .9)
disp = np.clip(np.round(DX * 64), -127, 127).astype('i1'); say('straightened corners', int((np.abs(disp).sum(-1) > 0).sum()), round(time.time() - T0_, 1))
if water.any(): dl_, il_ = nd.distance_transform_edt(water, return_indices=True); ring = water & (dl_ < 2.3); S[ring] = S[il_[0][ring], il_[1][ring]]; del dl_, il_   # straightened banks reach a little over the water cells
# ================================================================ runs of this sheet's own chunks
ox0, oz0, ox1, oz1 = OWN[0] - X0, OWN[1] - Z0, OWN[2] - X0, OWN[3] - Z0; yy = np.arange(H, dtype='i4'); CH = {}; lowI = (LOWN[0] - X0) // 16, (LOWN[1] - Z0) // 16, (LOWN[2] - X0) // 16, (LOWN[3] - Z0) // 16
for cz in range(oz0 // 16, oz1 // 16):
    v = V[cz * 16:cz * 16 + 16, ox0:ox1].copy(); hg = HG[cz * 16:cz * 16 + 16, ox0:ox1]; v[(yy[None, None] <= hg[..., None]) | (v == ID['water'])] = 0; d = np.diff(np.pad(v, ((0, 0), (0, 0), (1, 1))).astype('i2'), axis=2) != 0; z, x, y = np.nonzero(d); same = np.zeros(len(z), bool); same[:-1] = (z[1:] == z[:-1]) & (x[1:] == x[:-1]); k = np.nonzero(same)[0]; y0 = y[k]; n = y[k + 1] - y0; i_ = v[z[k], x[k], y0]; u = i_ > 0; z0, x0, y0, n, i_ = z[k][u], x[k][u], y0[u], n[u], i_[u]; c = x0 // 16; o = np.argsort(c * 256 + (z0 * 16 + x0 % 16), kind='stable'); R = np.c_[(z0 * 16 + x0 % 16)[o], y0[o], n[o], i_[o]].astype('u1'); cnt = np.bincount(c, minlength=(ox1 - ox0) // 16); p = np.r_[0, np.cumsum(cnt)]
    for q in range((ox1 - ox0) // 16):
        cx = ox0 // 16 + q
        if MODE != 'L' and lowI[0] <= cx < lowI[2] and lowI[1] <= cz < lowI[3]: continue
        CH[(cx + X0 // 16, cz + Z0 // 16)] = R[p[q]:p[q + 1]]
own = lambda x, z: (int(x + X0) // 16, int(z + Z0) // 16) in CH; sl = np.s_[oz0:oz1, ox0:ox1]; M_ = lambda L, ix, iz: [type(q)([v + X0 if j == ix else v + Z0 if j == iz else v for j, v in enumerate(q)]) for q in L if own(q[ix], q[iz])]
def sg_(L): return [{**s, 'p': [round(s['p'][0] + X0, 2), s['p'][1], round(s['p'][2] + Z0, 2)]} for s in L if own(s['p'][0], s['p'][2])]
NBo = {k: M_(NB[k], ix, iz) for k, ix, iz in (('spots', 1, 3), ('racks', 2, 4), ('silos', 0, 2), ('pads', 0, 2), ('props', 1, 3))}; NBo['paint'] = [[q[0] + X0, q[1] + Z0, q[2] + X0, q[3] + Z0, *q[4:]] for q in NB.get('paint', [])]
res = dict(own=OWN, CH=CH, HG=HG[sl], HF=HF[sl], S=S[sl], EID=EID[sl], disp=disp[oz0:oz1 + 1, ox0:ox1 + 1], wall=wmask[sl], sdf=sdf[sl], FAC=np.array(FAC, 'f4').reshape(-1, 18) + np.array([X0, Z0, X0, Z0] + [0] * 14, 'f4'), TR=[(t[0] + X0, t[1] + Z0, *t[2:]) for t in TR if own(t[0], t[1])], CB=[(a + X0, b + Z0, c + X0, d + Z0) for a, b, c, d in CB if own((a + c) / 2, (b + d) / 2)], CT=[{**c, 'x': c['x'] + X0, 'z': c['z'] + Z0} for c in CT if own(c['x'], c['z'])], QUAD=[(n, P + [X0, Z0]) for n, P in QUAD if own(*P.mean(0))], named={n: [(x + X0, z + Z0, y, h, aff.translate(p, X0, Z0)) for x, z, y, h, p in L if own(x, z)] for n, L in named.items()},
  lifts=M_(LM['lifts'], 1, 2), furn=M_(LM['furn'], 2, 3), doors=M_(LM['doors'], 0, 1), rooms=M_(LM['rooms'], 3, 4), lamps=M_(LM['lamps'], 0, 2), signs=sg_(LM['signs']), roofs=M_(LM['roofs'], 0, 1), rails=[[[x + X0, z + Z0] for x, z in r] for r in LM.get('rails', [])] if MODE == 'L' else [], points={k: [v[0] + X0, v[1] + Z0, *v[2:]] for k, v in LM['points'].items()}, base=NBo, own_names=LM['own'])
pickle.dump(res, open(f'{GEO}/blk/v_{TAG}.pkl', 'wb')); say('DONE', TAG, 'chunks', len(CH), 'runs', sum(len(r) for r in CH.values()), 'facades', len(FAC), 'trees', len(res['TR']), 'kerbs', len(res['CB']), round(time.time() - T0_, 1), 's')
