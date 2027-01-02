"""The view into the distance, kept for the whole city and its surroundings in one file: height of the ground and what covers it on a 16 m grid, and the houses as merged outlines.

Inside the blocks it repeats what the generator made, so near and far agree; beyond the city limits it is terrain and mapped outlines only. -> web/outer.json"""
import base64, collections, gzip, json, sys
from scipy import ndimage as nd
from src import *
import c5_region as R
sys.path.insert(0, R.GEN); import pack
WEB = os.path.join(os.path.dirname(R.GEN), 'web'); C, X0, X1, Z0, Z1 = 16, -12000, 8192, -6976, 12800; n, m = (X1 - X0) // C + 1, (Z1 - Z0) // C + 1; xs, zs = X0 + np.arange(n) * C, Z0 + np.arange(m) * C; xx, zz = np.meshgrid(xs, zs); ID = R.ID
OLD = f'{CD}/arr/outer_old.json'      # the earlier grid of the coast: still the source for the sea side beyond the city and for the islet
if not os.path.exists(OLD): open(OLD, 'w').write(open(f'{WEB}/outer.json').read())
om, ob = json.load(open(OLD)); raw = np.frombuffer(gzip.decompress(base64.b64decode(ob)), 'u1'); nb = om['nb'] * 12; og = raw[nb:nb + om['n'] * om['m']].reshape(om['m'], om['n']).astype('f4'); isl = raw[nb + om['n'] * om['m']:]
bil = lambda A, x0, z0, c, o=1: nd.map_coordinates(A, ((zz - z0) / c, (xx - x0) / c), order=o, mode='nearest')
G4 = np.load(f'{CD}/arr/ground4.npy'); H = bil(nd.uniform_filter(G4, 4), -11264 + 2, -4608 + 2, 4) + 5.7; d32 = nd.median_filter(np.load(f'{CD}/dem32.npy'), 5); DX, DZ = json.load(open(f'{CD}/arr/dem32.json')) if os.path.exists(f'{CD}/arr/dem32.json') else (None, None)
inold = (xx >= om['x']) & (xx <= om['x'] + (om['n'] - 1) * 32) & (zz >= om['z']) & (zz <= om['z'] + (om['m'] - 1) * 32); hold = bil(og, om['x'], om['z'], 32); lold = bil((og > 0).astype('f4'), om['x'], om['z'], 32) > .5
in4 = (xx > -11264) & (xx < 7680) & (zz > -4608) & (zz < 12288)
if DX is not None: H = np.where(in4, H, np.maximum(bil(d32, DX, DZ, 32), .6) + 5.7)
H = np.where(~in4 & inold & lold, hold + 8, H)
W = pickle.load(open(f'{CD}/arr/water.pkl', 'rb')); T, CITY = bound(); rs = lambda g: rasterize([(q, 1) for q in g], out_shape=(m, n), transform=(C, 0, X0 - C / 2, 0, C, Z0 - C / 2), dtype='u1') > 0 if g else np.zeros((m, n), bool)
land = H > 6.4; land &= ~rs(W['sea']); near = rs([CITY.buffer(300)]); land = np.where(inold & ~near, lold, land); land &= (zz > -6900) | (xx < -2500)
K = np.full((m, n), ID['forest'], 'u1'); K[rs(W['inland'])] = ID['water']; lu = load('land_use'); K[rs([q for r in lu if r['class'] in ('residential', 'industrial', 'commercial') for q in polys(r['g'])])] = ID['grass']
IX = pickle.load(open(f'{CD}/arr/index.pkl', 'rb')); roofs = {}
for (i, j), v in IX.items():
    f = v['far']; bx, bz = i * R.B, j * R.B; i0, j0 = (bx - X0) // C, (bz - Z0) // C; a = np.pad(f['g'].astype('f4'), ((0, 1), (0, 1)), 'edge'); q = np.s_[j0:j0 + 64, i0:i0 + 64]; gy = a[:128:2, :128:2] + 1; c = f['c']; roof = f['t'] - np.repeat(np.repeat(f['g'], 2, 0), 2, 1) > 2
    L = gy > 2.5; H[q] = np.where(L, gy, 0); land[q] = L; cc = np.where(roof, ID['concrete'], c).reshape(64, 4, 64, 4).swapaxes(1, 2).reshape(64, 64, 16); K[q] = np.sort(cc, -1)[:, :, 8]; roofs[i, j] = f['t']
# the harbour basin as it was exported
s, _, _ = pack.read_harbour(WEB) if os.path.exists(f'{WEB}/world.json') else (None, 0, 0); hT = s['HG'].astype('i4').copy(); rx, rz, ry, rn, rid = s['runs']; ok = ~np.isin(rid, [ID[k] for k in ('indoor', 'rail', 'lamp', 'post', 'ghost', 'water')]); np.maximum.at(hT, (rz[ok], rx[ok]), (ry + rn - 1)[ok]); i0, j0 = (0 - X0) // C, (0 - Z0) // C; q = np.s_[j0:j0 + 216, i0:i0 + 136]; hg = nd.uniform_filter(s['HG'].astype('f4'), 9)[::C, ::C]; H[q] = np.where(s['HG'][::C, ::C] > 2, hg + 1, 0); land[q] = s['HG'][::C, ::C] > 2; K[q] = s['S'][::C, ::C]
H = np.where(land, np.maximum(H, 5.8), 0); print('top', H.max(), 'land', round(land.mean(), 3))
# ---------------------------------------------------------------- houses: lots of one row and one height become one outline
BL = pickle.load(open(f'{CD}/arr/build.pkl', 'rb')); PH = []; done = []
for b in BL:
    x, z = b['p'].representative_point().coords[0]; k = (int(x // R.B), int(z // R.B)); t = roofs.get(k)
    if b['k'] == 'depot' and b['a'] > 9000: continue
    if 0 <= x < 2176 and 0 <= z < 3456: x0, z0, x1, z1 = b['p'].bounds; y = hT[int(z), int(x)] + 1
    elif t is None: continue
    else: y = int(t[int((z - k[1] * R.B) // 4), int((x - k[0] * R.B) // 4)]) + 1
    PH.append((b['p'], float(y)))
city = CITY.buffer(20)
for r in load('building'):
    if r['g'].area < 50: continue
    c = r['g'].centroid
    if not (X0 + 40 < c.x < X1 - 40 and Z0 + 40 < c.y < Z1 - 40) or city.contains(c) or CITY.distance(c) > 2600 or 0 < c.x < 2176 and 0 < c.y < 3456: continue
    h = r.get('height') or (r.get('num_floors') or 0) * 3.2 or 8 + min(14, r['g'].area / 70); j, i = int(round((c.y - Z0) / C)), int(round((c.x - X0) / C))
    if H[j, i] > 0: PH += [(q, float(H[j, i] + h)) for q in polys(r['g'])]
P_ = [p for p, _ in PH]; Y = np.array([y for _, y in PH]); t = shapely.STRtree(P_); a, b = t.query(P_, 'dwithin', .5); k = (a < b) & (np.abs(Y[a] - Y[b]) <= 1.6) & (shapely.area(np.array(P_))[a] < 700) & (shapely.area(np.array(P_))[b] < 700); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
N, lab = connected_components(coo_matrix((np.ones(k.sum()), (a[k], b[k])), (len(P_), len(P_))), False); G = collections.defaultdict(list); [G[l].append(i) for i, l in enumerate(lab.tolist())]; out = []; nv = 0
for g in G.values():
    y = float(np.median(Y[g])); u = unary_union([P_[i].buffer(.35, join_style='mitre') for i in g]).buffer(-.3, join_style='mitre') if len(g) > 1 else P_[g[0]]
    for q in polys(u):
        q = Polygon(q.exterior).simplify(1.1)
        if q.area < 28 or q.geom_type != 'Polygon': continue
        c = np.round(np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1] * 2).astype(int); c = c[np.any(c != np.roll(c, 1, 0), 1)]
        if len(c) < 3 or len(c) > 250: continue
        j, i = int(np.clip((q.centroid.y - Z0) // C, 0, m - 1)), int(np.clip((q.centroid.x - X0) // C, 0, n - 1)); lo = H[max(0, j - 1):j + 2, max(0, i - 1):i + 2]; lo = lo[lo > 0]; out.append((int(q.centroid.x // 512), int(q.centroid.y // 512), c, (lo.min() if len(lo) else 8) - 1, y)); nv += len(c)
out.sort(key=lambda o: (o[1], o[0])); print('outlines', len(PH), '->', len(out), 'corners', nv)
hd = np.array([[o[0] + 128, o[1] + 128, len(o[2]), 0] for o in out], 'u1'); yy = np.array([[round(o[3]), round(o[4])] for o in out]).astype('<u2'); pt = np.concatenate([o[2] - [o[0] * 1024, o[1] * 1024] for o in out]).astype('<i2')      # half metres from the corner of the pack
pl = lambda v: v.view('u1').reshape(len(v), -1, 2).transpose(2, 1, 0).tobytes(); h = np.round(H * 4).astype('i4'); d2 = np.diff(np.diff(h, axis=1, prepend=0), axis=0, prepend=0); zg = ((d2 << 1) ^ (d2 >> 31)).astype('u4').astype('<u2')
raw = (zg & 255).astype('u1').tobytes() + (zg >> 8).astype('u1').tobytes() + K.astype('u1').tobytes() + isl.tobytes() + hd.T.tobytes() + pl(yy) + pl(pt); o = dict(c=C, x=X0, z=Z0, n=n, m=m, islet=om['islet'], nb=len(out), nv=len(pt)); s = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode(); json.dump([o, s], open(f'{WEB}/outer.json', 'w'), separators=(',', ':')); print('file', len(s) >> 10, 'KB')
