"""Ground of one block: streets with their surveyed outline, footpaths, water, planting, paving and height. `ground.py I J` writes g_I_J.pkl, `ground.py join` puts the blocks together."""
from common import *
from play import *
import math, sys, collections, time
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely import STRtree
from rasterio.features import shapes as _sh
Image.MAX_IMAGE_PIXELS = None; PAD = 128; NAMES = json.load(open('names.json')); ID = {n: i for i, n in enumerate(NAMES)}; say = lambda *a: print(*a, flush=True)
vec = lambda m, x0, z0: [shapely.geometry.shape(q) for q, v in _sh(m.astype('u1'), mask=m, transform=(1, 0, x0, 0, 1, z0))]
def photo(x0, z0, w, d):
    o = np.full((d, w, 3), 140, 'u1')
    for i in range(max(0, x0 // BW), min(W // BW, (x0 + w - 1) // BW + 1)):
        for j in range(max(0, z0 // BD), min(D // BD, (z0 + d - 1) // BD + 1)):
            f = f'{GEO}/raw/PHOTO2025_{i}_{j}.png'
            if not os.path.exists(f): continue
            a = np.asarray(Image.open(f).convert('RGB')); k = a.shape[1] / (BW + 2 * BPAD)
            if abs(k - 1) > .01: a = np.asarray(Image.fromarray(a).resize((BW + 2 * BPAD, BD + 2 * BPAD), Image.BOX))
            a = a[BPAD:BPAD + BD, BPAD:BPAD + BW]; ax, az = i * BW, j * BD; u0, v0, u1, v1 = max(ax, x0), max(az, z0), min(ax + BW, x0 + w), min(az + BD, z0 + d); o[v0 - z0:v1 - z0, u0 - x0:u1 - x0] = a[v0 - az:v1 - az, u0 - ax:u1 - ax]
    return o
def smooth_in(a, m, s): w_ = nd.gaussian_filter(m.astype('f4'), s); return nd.gaussian_filter(np.where(m, a, 0).astype('f4'), s) / np.maximum(w_, 1e-4)
def block(I, J):
    t0 = time.time(); X0, Z0 = max(0, I * BK - PAD), max(0, J * BK - PAD); X1, Z1 = min(W, (I + 1) * BK + PAD), min(D, (J + 1) * BK + PAD); w, d = X1 - X0, Z1 - Z0; bx = box(X0, Z0, X1, Z1); big = bx.buffer(30)
    R = lambda g, t=False: ras(g, t, w, d, X0, Z0); cl = lambda L: [p.intersection(big) for p in L if p.intersects(big)]
    E0 = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); N0 = pickle.load(open(f'{GEO}/net0.pkl', 'rb')); S, Q, h, hs = N0['S'], N0['Q'], N0['h'], N0['hs']; DK = pickle.load(open(f'{GEO}/decks.pkl', 'rb')); ST = pickle.load(open(f'{GEO}/stations.pkl', 'rb')); up = DK['up']
    clipm = lambda g: unary_union(cl([p for p in polys(g) if p.intersects(big)])); OFF, BRG, WAT = clipm(E0['road']), clipm(E0['bridge']), clipm(E0['water']); BLD = unary_union([p for p in E0['build'] if p.intersects(big) and p.area > 14]); lu = [r for r in load('land_use') if r['g'].intersects(big)]; inf = [r for r in load('infrastructure') if r['g'].intersects(big)]; P1 = photo(X0, Z0, w, d)
    coast = COAST.intersection(big); closed = unary_union([coast, MIL.intersection(big)])
    # ---- lanes in this block: surface pieces, structures, footpaths
    PX, EA, EB, ES, lvE = Q['PX'], Q['EA'], Q['EB'], Q['ES'], Q['lvE']; hit = shapely.intersects(shapely.box(*np.minimum(PX[EA], PX[EB]).T, *np.maximum(PX[EA], PX[EB]).T), big); E_ = np.nonzero(hit & ~Q['rail'])[0]; by = collections.defaultdict(list)
    for e in E_: by[(ES[e], bool(up[e]), lvE[e] < 0)].append(LineString([PX[EA[e]], PX[EB[e]]]))
    car, foot_, over, wet_ = [], [], [], []
    for (i, u, b), L in by.items():
        if b: continue
        ln = shapely.line_merge(unary_union(L)) if len(L) > 1 else L[0]; (over if u else foot_ if S[i]['foot'] else car).append((ln, S[i]))
    deckU = unary_union([g['p'].intersection(big) for g in DK['G'] if g['p'].intersects(big)]); lowd = []
    for g in DK['G']:
        if g['p'].intersects(big) and g['low'].any(): lowd += [Polygon(g['V'][t]) for t, l in zip(g['t'], g['low']) if l]
    lowU = unary_union(lowd).buffer(.05) if lowd else Polygon()
    # ---- water: the traced sheets, carried on below every bridge; the lake keeps its full outline but for the base
    riv = unary_union([r['g'].buffer(0).intersection(big) for r in load('water') if r['g'].area > 0 and r['class'] not in ('ocean', 'swimming_pool', 'fountain', 'wastewater') and r['g'].intersects(big)]); pools = unary_union([r['g'] for r in load('water') if r['class'] in ('swimming_pool', 'basin') and r['g'].area > 0]).buffer(2)
    wat = [p for p in polys(WAT.buffer(.6).buffer(-.6)) if (p.area > 120 or not bx.buffer(-4).contains(p)) and p.intersection(pools).area < .4 * p.area]; wat = unary_union(wat); under = deckU.buffer(7); wat = unary_union([wat, riv.intersection(under), wat.buffer(16).buffer(-16).intersection(unary_union([l.buffer(s['w'] / 2 + 1) for l, s in over]) if over else Polygon())])
    hold = unary_union([l.buffer(s['w'] / 2 + 1.6, cap_style='flat') for l, s in car if l.intersects(wat)] + [Polygon()]); wat = wat.difference(hold).difference(coast).difference(lowU.difference(riv)).difference(ISLE).difference(CAUSE).buffer(.3).buffer(-.3); wat = unary_union([p for p in polys(wat) if p.area > 60 or not bx.buffer(-4).contains(p)])
    water = R(wat); say('clip', round(time.time() - t0, 1))
    # ---- street surface
    offW = nd.distance_transform_edt(R([OFF, BRG])); OFFw = OFF.difference(wat); shapely.prepare(OFFw)
    Vx = unary_union([c[0] for c in ST['CUT'] if c[5] == 'ramp' and c[0].intersects(big)] + [Polygon()]); road_poly = []
    for l, s in car:
        if s['s'] in ('sidewalk', 'crosswalk'): continue
        if not OFFw.covers(l): road_poly.append(l.difference(OFFw).buffer(min(s['w'], 5.6 if s['s'] == 'parking_aisle' else s['w']) / 2 + .2, quad_segs=3))
    road_poly += [CAUSE.intersection(big), *(unary_union([Polygon(p.exterior) for p in polys(Vx.buffer(.1))]),)]; BLDb = BLD.buffer(.35, join_style='mitre')
    extra = unary_union(road_poly).difference(OFFw).difference(BLDb); roadU = unary_union([OFFw, extra]); roadU = unary_union([roadU, roadU.buffer(9).buffer(-9).intersection(BRG.buffer(.6))]).buffer(.5, quad_segs=2).buffer(-.5, quad_segs=2).difference(wat.buffer(.3)).difference(BLD).difference(lowU).difference(closed.buffer(-30).difference(LAKE)); roadU = [p for p in polys(roadU.buffer(-.7).buffer(.7, quad_segs=2)) if p.area > 25]
    ax = STRtree([l for l, s in car]) if car else None; roadU = [p for p in roadU if p.area > 900 or (ax is not None and len(ax.query(p, predicate='intersects')) and p.area > 60) or not bx.buffer(-4).contains(p)]; roadU = unary_union([Polygon(p.exterior, [q for q in p.interiors if Polygon(q).area > 45 or Polygon(q).intersects(BLD)]) for p in roadU])
    road = R(roadU) & ~water; foot_poly = [(l.buffer(s['w'] / 2, quad_segs=2), s) for l, s in foot_]; foot = R([p for p, _ in foot_poly]) & ~water & ~road; say('streets', round(time.time() - t0, 1))
    # ---- height: flat plain, hills with their lanes laid into them
    g4 = np.load(f'{GEO}/ground4.npy'); zz = (np.arange(Z0, Z1) - 1.5) / 4; xx = (np.arange(X0, X1) - 1.5) / 4; a4 = g4[max(0, Z0 // 4 - 4):Z1 // 4 + 5, max(0, X0 // 4 - 4):X1 // 4 + 5]; g = nd.map_coordinates(a4, np.meshgrid(zz - max(0, Z0 // 4 - 4), xx - max(0, X0 // 4 - 4), indexing='ij'), order=1, mode='nearest').astype('f4'); dw = nd.distance_transform_edt(~water); g *= np.clip((dw - 3) / 24, 0, 1); e = E_[(lvE[E_] >= 0) & ~up[E_]]; g[R(ISLE) | R(CAUSE.buffer(2))] = 0
    if (g > .05).any() or (len(e) and max(hs[EA[e]].max(), hs[EB[e]].max()) > .05):
        tt = np.linspace(0, 1, 5)[None]; sx = (PX[EA[e], 0][:, None] * (1 - tt) + PX[EB[e], 0][:, None] * tt).ravel(); sz = (PX[EA[e], 1][:, None] * (1 - tt) + PX[EB[e], 1][:, None] * tt).ravel(); sh = (hs[EA[e]][:, None] * (1 - tt) + hs[EB[e]][:, None] * tt).ravel(); sf = np.repeat(Q['foot'][e], 5)
        def near_h(m, sel):
            o = np.zeros((d, w), 'f4'); z, x = np.nonzero(m)
            if not len(z) or not sel.any(): return o
            k = min(6, int(sel.sum())); d_, i_ = cKDTree(np.c_[sx[sel], sz[sel]]).query(np.c_[x + X0 + .5, z + Z0 + .5], k=k); d_, i_ = d_.reshape(len(z), -1), i_.reshape(len(z), -1); w_ = 1 / (d_ - d_[:, :1] + .8) ** 2 * (d_ < d_[:, :1] + 4); o[z, x] = (sh[sel][i_] * w_).sum(1) / w_.sum(1); return o
        rm = road | foot; prof = np.where(road, near_h(road, ~sf), near_h(foot & ~road, np.ones(len(sf), bool))); prof = np.where(road, smooth_in(prof, road, 1.6), smooth_in(prof, rm, 1.2)); dr, idx = nd.distance_transform_edt(~rm, return_indices=True); near = prof[idx[0], idx[1]]; k = np.clip((dr - .7) / nd.gaussian_filter(np.where(g < 9, 30., 9.), 6), 0, 1); k = k * k * (3 - 2 * k); g = np.where(water, 0, near * (1 - k) + g * k).astype('f4'); del dr, idx, near
    cut = nd.distance_transform_edt(~R(deckU)); g = np.where((cut < 12) & ~road & ~foot, np.minimum(g, 1. + np.maximum(0, cut - 1.5) * 1.6), g); g[water] = 0; say('height', round(time.time() - t0, 1), 'top', round(float(g.max()), 1))
    # ---- planting, from the photograph; closed land gets a wood of its own
    im = P1.astype('f4'); B_ = nd.gaussian_filter; g1, r1, b1 = [B_(im[..., i], 1.2) for i in (1, 0, 2)]; lum = im.mean(-1); cz = R(closed); veg = (g1 - r1 > 4) & (g1 - b1 > -9) & (2 * g1 - r1 - b1 > .5) & (B_(lum, 1.2) < 136) & ~water; veg = nd.binary_closing(nd.binary_opening(veg), iterations=2); veg &= nd.uniform_filter(veg.astype('f4'), 5) > .5
    X_, Z_ = np.meshgrid(np.arange(X0, X1), np.arange(Z0, Z1)); n_ = np.sin(X_ * .021 + np.sin(Z_ * .013) * 2.1) + np.sin(Z_ * .027 + np.sin(X_ * .017) * 1.7) + .5 * np.sin(X_ * .071 + Z_ * .053); veg = np.where(cz & ~road & ~water, n_ > -.5, veg); del X_, Z_
    # ---- kind of surface
    S8 = np.full((d, w), ID['concrete'], 'u1'); pt = lambda *c: [r['g'].buffer(0) for r in lu if r['class'] in c and r['g'].area > 0]; ind = R(pt('industrial', 'brownfield', 'construction', 'works')); lt = nd.uniform_filter(lum, 21) > 150
    for _ in range(2): lb, _n = nd.label(lt); lt = ~(lt & (np.bincount(lb.ravel()) >= 400)[lb])
    S8[ind] = np.where(lt[ind], ID['apron'], ID['asphalt']); S8[R([r['g'] for r in inf if r['class'] in ('parking', 'motorcycle_parking', 'bus_station') and r['g'].area > 0])] = ID['asphalt']; S8[R(clipm(E0['parking']))] = ID['asphalt']; S8[R(clipm(E0['school']))] = ID['tilepave']; S8[R(clipm(E0['sport']))] = ID['court_green']; S8[R(pt('plaza', 'pedestrian'))] = ID['tilepave']
    vf = nd.uniform_filter(veg.astype('f4'), 9); S8[veg] = ID['grass']; S8[veg & (vf > .72)] = ID['forest']; slope = np.hypot(*np.gradient(nd.gaussian_filter(g, 1.5))); S8[(slope > .9) & ~veg & ~road] = ID['drygrass']; S8[R(pt('grass', 'farmland', 'meadow', 'village_green', 'green', 'garden', 'golf_course', 'fairway', 'greenfield', 'flowerbed')) & ~(S8 == ID['forest'])] = ID['grass']; S8[R(pt('playground'))] = ID['track_red']
    for r in lu:      # running tracks and pitches in the colour the photograph shows
        if r['class'] not in ('pitch', 'track') or r['g'].area < 60: continue
        m = R(r['g'].buffer(0))
        if m.sum() < 30: continue
        c = np.median(im[m], 0); S8[m] = ID['track_red'] if r['class'] == 'track' or c[0] > c[1] + 14 else ID['court_blue'] if c[2] > c[0] + 14 else ID['turf_a'] if c[1] > c[0] + 4 and r['g'].area > 1500 else ID['court_green'] if c[1] > c[0] + 2 else S8[m]
    S8[cz & ~road] = np.where(veg, ID['forest'], ID['drygrass'])[cz & ~road]
    rl = [LineString(t['P']).intersection(big) for t in ST['TRK'] if LineString(t['P']).intersects(big) and t['c'] in ('standard_gauge', 'narrow_gauge', 'light_rail')]; flat = R([LineString([a, b]).buffer(1.7) for t in ST['TRK'] if t['c'] != 'subway' for a, b, y0, y1 in zip(t['P'][:-1], t['P'][1:], t['y'][:-1], t['y'][1:]) if max(abs(y0), abs(y1)) < .6 and box(*np.minimum(a, b), *np.maximum(a, b)).intersects(big)]); S8[flat & ~road] = ID['ballast']
    wide = R([l.buffer(s['w'] / 2 + .6) for l, s in car if s['w'] > 5.5]); town = nd.uniform_filter(R(BLD).astype('f4'), 41) > .12; walk = (nd.distance_transform_edt(~wide & ~road) < 3.6) & town & ~veg & ~R(clipm(E0['parking'])) & ~cz; S8[walk] = ID['paver']; S8[foot] = ID['paver']; S8[R([p for p, s in foot_poly if s['c'] == 'path']) & ~road & ~water] = ID['dirt']; S8[R(deckU) & ~road & ~veg & ~foot] = ID['concrete']
    isl = R(ISLE); S8[isl] = ID['apron']; S8[road] = ID['asphalt']; S8[water] = ID['mud']; S8[flat & road] = ID['asphalt']
    # ---- cuttings: ramps of underpasses, stairs of underground stations, railway
    cutM = np.zeros((d, w), bool)
    for p, a, b, ya, yb, k in sorted((c for c in ST['CUT'] if c[0].intersects(big)), key=lambda c: -min(c[3], c[4])):
        x0, z0, x1, z1 = p.bounds; x0, z0, x1, z1 = max(X0, int(x0) - 1), max(Z0, int(z0) - 1), min(X1, int(x1) + 2), min(Z1, int(z1) + 2)
        if x1 - x0 < 2 or z1 - z0 < 2: continue
        m = ras(p, w=x1 - x0, d=z1 - z0, x0=x0, z0=z0); z, x = np.nonzero(m); a, b = np.array(a), np.array(b); t = np.clip(((np.c_[x + x0 + .5, z + z0 + .5] - a) @ (b - a)) / max(.01, (b - a) @ (b - a)), 0, 1); y = ya + (yb - ya) * t; z += z0 - Z0; x += x0 - X0; g[z, x] = np.where(cutM[z, x], np.minimum(g[z, x], y), y); cutM[z, x] = 1; S8[z, x] = ID['asphalt' if k == 'ramp' else 'ballast' if k == 'rail' else 'tilepave']; road[z, x] = k == 'ramp'; foot[z, x] = 0; veg[z, x] = 0
    i0, j0 = I * BK - X0, J * BK - Z0; cw, cd = min(BK, W - I * BK), min(BK, D - J * BK); c = np.s_[j0:j0 + cd, i0:i0 + cw]; core = box(I * BK, J * BK, I * BK + cw, J * BK + cd)
    fl = road * 1 + foot * 2 + water * 4 + veg * 8 + (R(deckU) * 16).astype(int) + (R(lowU) * 32).astype(int) + cutM * 64 + cz * 128
    pickle.dump(dict(g=g[c].astype('f4'), S=S8[c], fl=fl[c].astype('u1'), roadU=roadU.intersection(core.buffer(20)), wat=wat.intersection(core.buffer(20)), lum=lum[c].astype('u1'), rgb=P1[c][::4, ::4]), open(f'{GEO}/blk/g_{I}_{J}.pkl', 'wb')); say('block', I, J, 'road', int(road[c].sum()), 'water', int(water[c].sum()), 'veg', int(veg[c].sum()), round(time.time() - t0, 1), 's')
def join():
    mm = np.lib.format.open_memmap; A = {k: mm(f'{GEO}/G_{k}.npy', 'w+', t, (D, W)) for k, t in (('g', 'f4'), ('S', 'u1'), ('fl', 'u1'))}; A['S'][:] = ID['forest']; A['fl'][:] = 128; rgb = np.full((D // 4, W // 4, 3), (70, 92, 62), 'u1'); RU, WA = [], []; g4 = np.load(f'{GEO}/ground4.npy')
    for j in range(D // 512 + 1): z0, z1 = j * 512, min(D, j * 512 + 512); A['g'][z0:z1] = np.repeat(np.repeat(g4[z0 // 4:-(-z1 // 4)], 4, 0), 4, 1)[:z1 - z0, :W]
    for I, J in CHN():
        r = pickle.load(open(f'{GEO}/blk/g_{I}_{J}.pkl', 'rb')); z, x = J * BK, I * BK; d, w = r['g'].shape; rgb[z // 4:(z + d) // 4, x // 4:(x + w) // 4] = r['rgb'][:d // 4, :w // 4]; b = box(x, z, x + w, z + d); RU += polys(r['roadU'].intersection(b.buffer(.02))); WA += polys(r['wat'].intersection(b.buffer(.02)))
        for k in A: A[k][z:z + d, x:x + w] = r[k]
    for a in A.values(): a.flush()
    say('joined', len(RU)); pickle.dump(dict(roadU=RU, wat=WA), open(f'{GEO}/G_poly.pkl', 'wb')); v = np.array(A['S'][::4, ::4]); f = np.array(A['fl'][::4, ::4]); gg = np.array(A['g'][::4, ::4]); pal = np.full((256, 3), 190, 'u1')
    for n, c in {'asphalt': (90, 92, 98), 'forest': (52, 88, 50), 'grass': (110, 150, 84), 'paver': (186, 170, 158), 'mud': (70, 130, 200), 'tilepave': (200, 190, 170), 'court_green': (80, 160, 90), 'track_red': (190, 80, 60), 'ballast': (120, 100, 90), 'apron': (170, 170, 176), 'drygrass': (150, 146, 100), 'court_blue': (70, 110, 190), 'turf_a': (70, 170, 70), 'dirt': (140, 118, 90)}.items(): pal[ID[n]] = c
    im = pal[v].astype('f4'); im[(f & 16) > 0] = im[(f & 16) > 0] * .3 + np.array((250, 170, 30)) * .7; im[(f & 64) > 0] = (230, 0, 200); im *= (1 + np.clip(np.gradient(gg)[1] + np.gradient(gg)[0], -3, 3) * .12)[..., None]; Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(f'{GEO}/G.png'); say('END')
if __name__ == '__main__': os.makedirs(f'{GEO}/blk', exist_ok=True); join() if sys.argv[1] == 'join' else block(int(sys.argv[1]), int(sys.argv[2]))
