import os
"""Turns ground, roads, buildings and harbour objects into voxel runs plus the exact data of the realistic view."""
from common import *
from shapely import STRtree
import json, math, pickle, collections, sys
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(99); say = lambda *a: print(*a, flush=True)
NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}; FURN = json.load(open('furn.json'))
A = np.load(f'{GEO}/s4a.npz'); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); B = pickle.load(open(f'{GEO}/s5.pkl', 'rb')); s1 = np.load(f'{GEO}/s1.npz'); veg = s1['veg']; P1 = np.asarray(Image.open(f'{GEO}/P1.png').convert('RGB'))
g, road, foot, deck, tunM, troof, rbM, water, emb, bw, plat, hill = [A[k].copy() for k in ('g', 'road', 'foot', 'deck', 'tun', 'troof', 'rb', 'water', 'embank', 'bw', 'plat', 'hill')]
lu = load('land_use'); inf = load('infrastructure'); seg = load('segment'); plc = load('place')
sea = K['sea']; main = max(polys(sea), key=lambda p: p.area); roadU_ = K['roadU']
V = np.zeros((D, W, H), 'u1')                      # everything above the ground
EID = np.zeros((D, W), 'i4'); FAC = []; FINE = []; PAR = set(); BID = np.zeros((D, W), 'i4'); WB = np.zeros((D, W), bool); out = []   # outlines used to straighten walls
NOTREE = road | foot | deck | water | plat | tunM | rbM | bw
S = np.full((D, W), ID['concrete'], 'u1'); lum = P1.mean(-1); lum5 = nd.uniform_filter(lum, 5)

# ================================================================ ground surface
ptype = lambda *c: unary_union([r['g'].buffer(0) for r in lu if r['class'] in c and r['g'].area > 0])
ind = ras(ptype('industrial', 'brownfield', 'construction')) | ras([r['g'].buffer(0) for r in inf if r['class'] == 'pier' and r['g'].area > 0])
lt = nd.uniform_filter(lum, 21) > 150
for _ in range(2): lb_, n_ = nd.label(lt); lt = ~(lt & (np.bincount(lb_.ravel()) >= 400)[lb_])      # shadows and wet spots are no change of paving
S[ind] = np.where(lt[ind], ID['apron'], ID['asphalt'])
S[ras([r['g'] for r in inf if r['class'] in ('parking', 'motorcycle_parking', 'bus_station') and r['g'].area > 0])] = ID['asphalt']
E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); S[ras(E0['parking'])] = ID['asphalt']; S[ras(E0['school'])] = ID['tilepave']; S[ras(E0['sport'])] = ID['court_green']
S[ras(ptype('plaza', 'pedestrian', 'marina'))] = ID['tilepave']
vf = nd.uniform_filter(veg.astype('f4'), 9); S[veg] = ID['grass']; forest = veg & (vf > .72); S[forest] = ID['forest']
slope = np.hypot(*np.gradient(nd.gaussian_filter(g, 1.5))); S[(slope > .9) & ~veg & ~road] = ID['drygrass']
S[ras(ptype('grass'))] = ID['grass']
dw = nd.distance_transform_edt(~water)
S[bw] = ID['quay']; S[plat] = ID['apron']
S[ras([r.buffer(1.7) for r in surface_rail()]) & ~road] = ID['ballast']
town_ = nd.uniform_filter(ras([b['p'] for b in B if b['k'] != 'port']).astype('f4'), 41) > .12; walk = (nd.distance_transform_edt(~ras([s['g'].buffer(s['w'] / 2 + .6) for s in K['S'] if not s['foot'] and s['w'] > 5.5]) & ~road) < 3.6) & town_ & ~veg & ~ras(E0['parking'])   # pavement along streets
S[walk] = ID['paver']; S[foot] = ID['paver']; S[road] = ID['asphalt']; S[water] = ID['mud']
S[ras([q for q, r in K['foot'] if r['c'] in ('path',)]) & ~road & ~water] = ID['dirt']
west = np.zeros((D, W), bool); west[:, :2700] = 1; quay = (dw < 1.5) & ~water & west; S[quay & ~road] = ID['quay']; g[quay & (g < 3)] = 0
say('ground ok')

# ================================================================ buildings
def flat(m, sub, base):
    a = g[sub]; a[m & ~troof[sub]] = base; a = hill[sub]; a[m] = base      # a house may stand on the hill over a tunnel
def cellmask(p, pad=1):
    x0, z0, x1, z1 = p.bounds; x0, z0 = int(max(1, math.floor(x0) - pad)), int(max(1, math.floor(z0) - pad)); x1, z1 = int(min(W - 1, math.ceil(x1) + pad)), int(min(D - 1, math.ceil(z1) + pad)); m = ras(p, w=x1 - x0, d=z1 - z0, x0=x0, z0=z0); return m, np.s_[z0:z1, x0:x1], x0, z0
def edges(p):
    o = []
    for ring in [p.exterior, *p.interiors]:
        c = np.array(ring.coords)
        if (ring.is_ccw): c = c[::-1]                      # outward normal = (dz, -dx) once projected x right, z down
        if ring is not p.exterior: c = c[::-1]
        for a, b in zip(c[:-1], c[1:]):
            if np.hypot(*(b - a)) > .5: o.append((a, b))
    return o
nb = 0; STREET = K['roadU'].buffer(4.5); shapely.prepare(STREET)
def street(a, b):   # does this wall look at a street?
    d = b - a; m = (a + b) / 2 + np.array([d[1], -d[0]]) / np.hypot(*d) * 2; m2 = (a + b) / 2 + np.array([-d[1], d[0]]) / np.hypot(*d) * 2; return bool(shapely.contains_xy(STREET, *m) or shapely.contains_xy(STREET, *m2)) 
def building(p, h, wall, win, base=None, roof='roof_gray', typ=1, bw_=None, per=3.19, ww=2.09, fh=3., wy=(.9, 2.34), bh=0., skip=.56, kind=1, blank=None, hollow=0, parapet=1, topcol=None, fronts=None, solid='concrete', rim4=0):
    """one prism; returns its base level (metres above the quay)"""
    global nb
    m, sub, x0, z0 = cellmask(p); m &= ~water[sub]
    if m.sum() < 6: return None
    gg = np.where(troof, hill, g)[sub][m] if troof[sub].any() else g[sub][m]; base = int(round(np.percentile(gg, 35))) if base is None else base; base = max(0, base); y0 = 8 + base; h = int(min(h, H - 2 - y0)); nb += 1; BID[sub][m] = nb; WB[sub] |= m; flat(m, sub, base); NOTREE[sub] |= nd.binary_dilation(m, iterations=2)
    E_ = edges(p); f0 = len(FAC); wi, wn, bi = ID[wall], ID[win], ID[bw_ or wall]
    for i, (a, b) in enumerate(E_):
        L = np.hypot(*(b - a)); mid = (a + b) / 2; ok = typ and (fronts is None or any(abs(np.dot((b - a) / L, [f[1], -f[0]])) > .9 for f in fronts) or street(a, b)) and L > 2.4
        FAC.append([a[0], a[1], b[0], b[1], y0, h, typ if ok else 0, wi, wn, bi, per, ww, fh, wy[0], wy[1], bh, skip, kind])
    rim = m & ~nd.binary_erosion(m, structure=np.ones((3, 3)) if parapet and not rim4 else None)   # 8 neighbours: inner and outer steps share no corner, so both can be pulled straight
    if parapet and not rim4 and p.area > 24: PAR.add(nb)
    zz, xx = np.nonzero(m); inner = m & ~rim; ri = ID[roof]
    zi, xi = np.nonzero(inner); top = y0 + h - 1 - (1 if parapet and h > 4 else 0)
    if hollow:
        pass
    else: V[zi + z0, xi + x0, y0:top + 1] = ID[solid]
    V[zi + z0, xi + x0, top] = ri
    zr, xr = np.nonzero(rim)
    if len(zr):
        P = np.c_[xr + x0 + .5, zr + z0 + .5]; best = np.full(len(P), 1e9); w_ = np.zeros(len(P), int); u_ = np.zeros(len(P))
        for i, (a, b) in enumerate(E_):
            d = b - a; L2 = d @ d; t = np.clip(((P - a) @ d) / L2, 0, 1); q = np.hypot(*(P - a - t[:, None] * d).T); k = q < best - 1e-6; best[k] = q[k]; w_[k] = i; u_[k] = (t * math.sqrt(L2))[k]
        EID[zr + z0, xr + x0] = f0 + w_ + 1; pass  # window rows are painted by the page from the facade table
        for j in range(len(zr)):
            F = FAC[f0 + w_[j]]; c = np.full(h, wi, 'u1')
            if bh: c[:int(round(bh))] = bi
            if not parapet: c[-1] = ri      # flat roof sheets reach over the wall
            V[zr[j] + z0, xr[j] + x0, y0:y0 + h] = c
    out.append((p, nb)); return base
TW = [('town_white', .3), ('town_beige', .22), ('town_gray', .16), ('town_brown', .1), ('town_pink', .1), ('town_green', .07), ('brick_red', .05)]; TWn = [t[0] for t in TW]; TWp = np.array([t[1] for t in TW]); TWp /= TWp.sum()
BIGW = [('cream', 'win_dark'), ('white', 'win_blue'), ('stonebeige', 'win_dark'), ('wall_gray', 'win_dark'), ('wall_tile', 'win_teal'), ('brick_pink', 'win_dark'), ('tan', 'win_dark')]
def shed_on(p, base, h, col):
    q = p.buffer(-2.7)
    if q.is_empty or q.area < 9: return
    q = max(polys(q), key=lambda t: t.area); mr = q.minimum_rotated_rectangle; c = np.array(mr.exterior.coords)[:4]
    if np.hypot(*(c[1] - c[0])) < np.hypot(*(c[2] - c[1])): c = np.roll(c, -1, 0)
    t = rng.uniform(.4, .8); r = Polygon([c[0], c[0] + (c[1] - c[0]) * t, c[3] + (c[2] - c[3]) * t, c[3]]).intersection(q); 
    if r.is_empty: return
    m, sub, x0, z0 = cellmask(r); z, x = np.nonzero(m); y = 8 + base + h - 1; FINE.append((r, m, x0, z0)); V[z + z0, x + x0, y:y + 2] = ID['town_gray']; V[z + z0, x + x0, y + 2] = ID[col]
def tank_on(p, base, h):
    c = p.representative_point(); x, z = int(c.x + rng.integers(-2, 3)), int(c.y + rng.integers(-2, 3))
    if BID[z, x] == nb: V[z, x, 8 + base + h - 2:8 + base + h + 1] = ID['chrome']
SPEC = {}
def spec(*n):
    def d(f):
        for q in n: SPEC[q] = f
        return f
    return d
named = {}
def note(b, base, h): named.setdefault(b['n'], []).append((b['p'].centroid.x, b['p'].centroid.y, 8 + base, h, b['p']))
exec(open('landmarks.py').read())
TH = {id(B[i]): c for i, c in THEME.items()}
if os.path.exists(f'{GEO}/alley.pkl'):      # lanes the roof outlines cover: the houses give way
    AL = unary_union([l.buffer(1.45, cap_style='flat', join_style='mitre') for l in pickle.load(open(f'{GEO}/alley.pkl', 'rb'))]); shapely.prepare(AL); keep_ = []; n_ = 0
    for b in B:
        if id(b) in TH or b['n'] in SPEC or b['k'] not in ('town', 'lot', 'port', 'mil') or not AL.intersects(b['p']): keep_.append(b); continue
        q_ = [q for q in polys(b['p'].difference(AL)) if q.area > 16 and not q.buffer(-1.3).is_empty]; n_ += 1
        for q in q_: keep_.append({**b, 'p': q, 'a': q.area})
    B = keep_; m_ = ras(AL) & ~water & ~road; S[m_] = ID['asphalt']; NOTREE |= m_; say('houses cut for lanes', n_)
TB_ = STRtree([b['p'] for b in B]); LONE = {id(b) for b in B if b['a'] < 45 and len(TB_.query(b['p'].buffer(2.5), predicate='intersects')) < 2}      # kiosks and sheds standing alone are one storey
for b in sorted(B, key=lambda b: b['k'] == 'lot'):
    p, f, k = b['p'], b['f'] if id(b) not in LONE else 1, b['k']
    if id(b) in TH: themed(b, TH[id(b)]); continue
    if k not in ('temple',) and any(t.contains(p.centroid) for t in OURS): continue
    if b['n'] in SPEC: r = SPEC[b['n']](b); (r and note(b, *r)); continue
    if k == 'lot' and any(t.contains(p.centroid) for t in SKIP): continue
    if k in ('town', 'lot'):
        col = str(rng.choice(TWn, p=TWp)); big = b['a'] > 330 or f > 7; h = 3 * f + 1
        if f == 1: h = 4
        if big and k == 'town':
            w_, n_ = BIGW[int(rng.integers(len(BIGW)))]; base = building(p, h + 1, w_, n_, roof=b['roof'], per=4., ww=2.4, fh=3., wy=(.8, 2.4), bh=4 if f > 3 else 0, bw_='granite' if f > 3 else None, skip=1.5, kind=1); h += 1
        else: base = building(p, h, col, 'town_win', roof=b['roof'], fronts=[b['fr']] if k == 'lot' and b['row'] < 3 else None, kind=1 if f > 1 else 0)
        if base is None: continue
        if f > 2 and b['a'] > 40:
            if rng.random() < .5: shed_on(p, base, h, str(rng.choice(['roof_tin', 'roof_tin', 'roof_green', 'roof_red', 'roof_blue'])))
            if rng.random() < .6: tank_on(p, base, h)
        if big and f > 9: shed_on(p, base, h, 'roof_gray')
    elif k == 'port': h = 10 if b['a'] > 260 else 4; base = building(p, h, 'louver_gray' if h > 5 else 'town_white', 'win_dark', roof=b['roof'], typ=0 if h > 5 else 1, parapet=0)
    elif k == 'mil': h = 9 if b['a'] > 260 else 5; base = building(p, h, 'wall_gray', 'win_dark', roof='roof_gray', typ=0, parapet=0)
    elif k == 'school': h = 3.6 * f; h = int(round(h)) + 1; base = building(p, h, 'cream', 'win_dark', roof=b['roof'], per=3.6, ww=2.8, fh=3.6 if 0 else 4 if f < 3 else 3, wy=(.9, 2.6), skip=.8)
    elif k == 'temple': h = 7; base = temple(p, b)
    elif k == 'church': h = 9; base = building(p, h, 'white', 'win_curtain', roof='roof_red', per=4, ww=1.4, fh=4, wy=(1, 3.4))
    else: h = 4; base = building(p, h, 'steel_white', 'win_dark', roof=b['roof'], typ=0, parapet=0)
    if base is not None and b['n']: note(b, base, h)
say('buildings', nb, 'facades', len(FAC)); assert len(FAC) < 131000
extra_structures()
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
    LM['rooms'] = [r for r in LM['rooms'] if id(r) not in set(drop)]; say('rooms opened', cut, 'outside the walls', len(drop))
import heapq, collections
connect_rooms()
np.savez(f'{GEO}/s6v.npz', g=g.astype('f4'), S=S, EID=EID, BID=BID, WB=WB, NOTREE=NOTREE)
np.save(f'{GEO}/s6V.npy', V); pickle.dump(dict(FAC=FAC, out=out, named=named, LM=LM, fine=FINE, par=PAR), open(f'{GEO}/s6.pkl', 'wb')); say('saved')
