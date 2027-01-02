"""The whole port at 32 m a cell, for the backdrop behind the loaded zone and for the port map. Run after every zone has been built.
far.json: header + gz(planes ground u8 [0 = water], building height u8, building share u8, colour rgb565 lo, hi). map.jpg: the top views of all zones on the photo."""
import os, json, gzip, base64, pickle, numpy as np, pyarrow.parquet as pq, shapely
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as nd
from zones import *
Image.MAX_IMAGE_PIXELS = None; G_ = os.environ['KH_GEO']; OUT = os.environ['KH_OUT']; Q = 32; X0, Z0, NX, NZ = -2048, -224, 436, 440
# photo of the region, 120.25-120.366 E, 22.642-22.515 N
ov = Image.open(f'{G_}/ov26.png').convert('RGB'); ow, oh = ov.size; sx, sz = ow / (.116 * MLON), oh / (.127 * MLAT); z_of = lambda gz: (gz + .002 * MLAT) * sz
A = np.asarray(ov).astype('f4'); gx = X0 + (np.arange(NX) + .5) * Q; gz = Z0 + (np.arange(NZ) + .5) * Q
B = np.stack([nd.gaussian_filter(A[..., k], 1.2) for k in range(3)], -1); yy = np.clip(z_of(gz), 0, oh - 1); xx = np.clip(gx * sx, 0, ow - 1); C = np.stack([nd.map_coordinates(B[..., k], np.meshgrid(yy, xx, indexing='ij'), order=1, mode='nearest') for k in range(3)], -1)
# the shore outside the zones, traced on the photo (its pixels are about 10 m)
from PIL import ImageDraw
SEA = [(-900, -9), (36, -9), (38, 0), (45, 15), (56, 27), (60, 40), (61, 54), (66, 64), (75, 70), (92, 88), (105, 101), (113, 110), (122, 120), (163, 170), (190, 185), (150, 172), (131, 200), (170, 262), (240, 355), (340, 480), (430, 575), (510, 690), (560, 790), (590, 830), (640, 870), (690, 862), (793, 835), (793, 852), (846, 916), (880, 960), (850, 1010), (832, 1020), (760, 1200), (838, 1150), (893, 1148), (893, 1165), (866, 1198), (866, 1218), (960, 1330), (1100, 1430), (-900, 1430)]
LAND = [[(372, 974), (398, 967), (452, 1034), (480, 1009), (520, 1052), (560, 1100), (600, 1070), (690, 1200), (620, 1218), (560, 1218), (440, 1032), (398, 975), (372, 980)]]
WET = [[(366, -4), (376, 25), (405, 95), (412, 140), (418, 180)], [(608, 488), (690, 412)], [(690, 412), (784, 524), (836, 496)], [(925, 975), (975, 975), (1010, 1040), (1100, 1100)]]
def shore(sc, w, h, ox, oy):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); q = lambda P: [((x - ox) * sc, (y - oy) * sc) for x, y in P]; d.polygon(q(SEA), fill=255)
    for p in LAND: d.polygon(q(p), fill=0)
    for p in WET: d.line(q(p), fill=255, width=max(1, round(6 * sc)))
    return np.asarray(im) > 127
sea = nd.zoom(shore(1, NX * 4, NZ * 4, 0, 0).astype('u1'), 1, order=0) > 0
m_ = shore(4 / (Q * sx), NX * 4, NZ * 4, X0 * sx, z_of(Z0)); sea = m_.reshape(NZ, 4, NX, 4).mean((1, 3)) > .5
known = np.zeros((NZ, NX), bool); gr = np.where(sea, 0, 8).astype('f4'); bh = np.zeros((NZ, NX), 'f4'); bf = np.zeros((NZ, NX), 'f4')
# relief outside the zones: the hills north of the first entrance
try:
    dem = np.load(f'{G_}/dem_far.npy'); dem = np.pad(dem, ((0, NZ - dem.shape[0]), (NX - dem.shape[1], 0)), mode='edge');      # the height model begins at x = 0, the open sea lies west of it lo_ = nd.gaussian_filter(nd.grey_opening(dem, 9), 1.2); hill = np.clip((lo_ - 13) / 12, 0, 1); gr = np.where(sea, 0, 8 + hill * np.maximum(0, nd.gaussian_filter(dem, .7) - 4)) # the surface model carries the roofs of the city: only real hills are kept
except FileNotFoundError: pass
# buildings of the city around, from the footprints
t = pq.read_table(f'{G_}/building.parquet', columns=['geometry', 'num_floors', 'height']); g = shapely.from_wkb(t['geometry'].to_pylist()); ar = shapely.area(g) * MLON * MLAT; c = shapely.centroid(g); cx, cz = (shapely.get_x(c) - LON0) * MLON, (LAT0 - shapely.get_y(c)) * MLAT; fl = np.array([f if f else 0 for f in t['num_floors'].to_pylist()], float); ht = np.array([h if h else 0 for h in t['height'].to_pylist()], float); h = np.where(ht > 0, ht, np.where(fl > 0, fl * 3.3 + 1, np.where(ar > 1500, 11, 12.5)))
i, j = ((cz - Z0) // Q).astype(int), ((cx - X0) // Q).astype(int); ok = (i >= 0) & (j >= 0) & (i < NZ) & (j < NX); np.add.at(bf, (i[ok], j[ok]), ar[ok]); np.add.at(bh, (i[ok], j[ok]), (ar * h)[ok]); bh = np.where(bf > 0, bh / np.maximum(bf, 1), 0); bf = np.minimum(bf / Q / Q, .8)
tall = dict(cranes=[], models=[], ships=[]); marks = []; mp = ov.resize((ow, oh)); S_ = 6; MX, MZ, MW, MD = -1960, 488, 12720, 13176; big = ov.transform((MW // S_, MD // S_), Image.AFFINE, (S_ * sx, 0, MX * sx, 0, S_ * sz, z_of(MZ)), Image.BILINEAR); a_ = np.asarray(big).astype('f4'); a_ = np.where(a_.sum(-1, keepdims=True) < 8, [104, 108, 100], a_ * .55 + a_.mean(-1, keepdims=True) * .2 + 26); a_[shore(1 / (S_ * sx), MW // S_, MD // S_, MX * sx, z_of(MZ))] = (62, 95, 112); big = Image.fromarray(a_.clip(0, 255).astype('u1'))
for z, (nm, x0, z0, W, D) in ZONES.items():
    T = np.load(f'{G_}/{z}/top_h.npy'); m = json.load(open(f'{OUT}/{z}-world.json'))[0]; e = json.load(open(f'{OUT}/{z}-extra.json'))[0]; im = Image.open(f'{G_}/{z}/top.png').convert('RGB'); a = np.asarray(im).astype('f4')
    if a.shape[:2] != T.shape: print('size', z, a.shape, T.shape)
    wat = (np.abs(a - np.array([62, 95, 112])).sum(-1) < 40) & (T < 7); OX, OZ = m['off']; T = T.copy(); pf = np.zeros(T.shape, bool); pf[12 + OZ:150 + OZ, 560 + OX:1306 + OX] = 1
    if z == 'z8': pf[:] = 0
    else: a = a.copy(); a[max(0, 4 + OZ):158 + OZ, max(0, 552 + OX):1314 + OX] = (62, 95, 112); im = Image.fromarray(a.astype('u1'))      # the flight deck belongs to the base alone
    n0, n1, w0, w1 = (z0 - Z0) // Q, (z0 + D - Z0) // Q, (x0 - X0) // Q, (x0 + W - X0) // Q
    for i in range((z0 - Z0) // Q, -(-(z0 + D - Z0) // Q)):
        for j in range((x0 - X0) // Q, -(-(x0 + W - X0) // Q)):
            a0, a1, b0, b1 = max(0, Z0 + i * Q - z0), min(D, Z0 + (i + 1) * Q - z0), max(0, X0 + j * Q - x0), min(W, X0 + (j + 1) * Q - x0)
            if a1 - a0 < 8 or b1 - b0 < 8: continue
            t_, w_, q = T[a0:a1, b0:b1], wat[a0:a1, b0:b1], a[a0:a1, b0:b1]; known[i, j] = 1; land = ~w_ & ~pf[a0:a1, b0:b1]
            if land.mean() < .35: gr[i, j] = 0; bf[i, j] = 0; continue
            v = t_[land]; lo = np.percentile(v, 12); hi = v > lo + 3; gr[i, j] = max(7, lo) + 1; bf[i, j] = hi.mean() * land.mean(); bh[i, j] = v[hi].mean() - lo if hi.any() else 0; C[i, j] = C[i, j] * .35 + q[land].mean(0) * .65
    L = json.load(open(f'{G_}/{z}/lm.json')); hq = lambda x, y: float(max(7, np.percentile(T[max(0, int(y) - 3):int(y) + 4, max(0, int(x) - 3):int(x) + 4], 20))) + 1
    tall['cranes'] += [[z, round(q[0] + x0, 1), round(q[1] + z0, 1), *q[2:]] for q in L['cranes']]; tall['models'] += [[z, q[0], round(q[1] + x0, 1), q[2], round(q[3] + z0, 1), *q[4:]] for q in L['models'] if q[0] in ('sky85', 'vtc', 'wheel', 'gaozi', 'sphere')]
    tall['ships'] += [[z, s['k'], round(s['x'] + x0, 1), round(s['z'] + z0, 1), s['a'], s['L'], s['B'], s['d'], s['c']] for s in e['port']['ships'] if s['L'] > 90 and s['k'] in ('cont', 'bulk', 'tank', 'roro')]; marks += [[z, k['n'], round(k['x'] + x0), round(k['z'] + z0), k['c']] for k in m['marks']]
    big.paste(im.resize((W // S_, D // S_), Image.BOX), ((x0 - MX) // S_, (z0 - MZ) // S_))
# between the windows the surveyed coast of the whole sea map decides what is land
q_ = json.load(open(f'{OUT}/outer.json')); hb = q_[0]; r_ = np.frombuffer(gzip.decompress(b''.join(base64.b64decode(v) for v in q_[1:])), 'u1'); p_ = 0
for k_, n_ in hb['cut']:
    if k_ == 'm': M_ = r_[p_:p_ + n_]
    p_ += (n_ + 3) & ~3
BX = hb['box']; w_ = (BX[2] - BX[0]) // 16; M_ = np.unpackbits(M_).reshape(-1, w_); i_, j_ = (Z0 + 1024 - BX[1]) // 16, (X0 + 2048 - BX[0]) // 16; M_ = M_[i_:i_ + NZ * 2, j_:j_ + NX * 2].reshape(NZ, 2, NX, 2).mean((1, 3)) > .5
print('coast put right', int((~known & M_ & (gr <= 0)).sum()), int((~known & ~M_ & (gr > 0)).sum())); gr = np.where(known, gr, np.where(M_, np.maximum(gr, 8), 0)); C = np.where((~known & M_ & sea)[..., None], [112, 118, 88], C)
ele = gr > 0; u_ = ~known & ele; g3 = gr > 30; print('mean colour outside', C[u_ & ~g3].mean(0), 'hills', C[u_ & g3].mean(0), 'known', C[known & ele].mean(0))
C2 = C * [1.42, 1.24, 1.04]; k_ = np.clip(bf * 1.5, 0, .75)[..., None]; C2 = np.where(g3[..., None], C * [1.05, 1.2, .8], C2 * (1 - k_) + np.array([150, 146, 137]) * k_); C = np.clip(np.where(known[..., None], C * 1.02, C2), 0, 255).astype('u2'); rgb = (C[..., 0] >> 3 << 11 | C[..., 1] >> 2 << 5 | C[..., 2] >> 3).astype('<u2')
raw = b''.join([np.clip(np.round(gr * (gr < 200) + (gr >= 200) * (200 + (gr - 200) / 4)), 0, 255).astype('u1').tobytes(), np.clip(np.round(bh), 0, 255).astype('u1').tobytes(), np.round(bf * 255).astype('u1').tobytes(), (rgb & 255).astype('u1').tobytes(), (rgb >> 8).astype('u1').tobytes()])
b = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode(); head = dict(x0=X0, z0=Z0, nx=NX, nz=NZ, q=Q, zones={z: [n, *r] for z, (n, *r) in ZONES.items()}, map=[MX, MZ, MW, MD], tall=tall, marks=marks)
json.dump([head, b], open(f'{OUT}/far.json', 'w'), ensure_ascii=False, separators=(',', ':')); ImageEnhance.Brightness(big).enhance(1.12).save(f'{OUT}/map.jpg', quality=80, optimize=True)
v = np.where(gr[..., None] > 0, C, [30, 60, 90]).astype('u1'); Image.fromarray(np.concatenate([v, np.repeat(np.clip(bh * 6, 0, 255).astype('u1')[..., None], 3, -1), np.repeat(np.clip(gr * 3, 0, 255).astype('u1')[..., None], 3, -1)], 1)).save(f'{G_}/far.png'); print('land', int(ele.sum()), 'built', int((bf > .1).sum()), 'marks', len(marks), 'cranes', len(tall['cranes']), os.path.getsize(f'{OUT}/far.json') / 1e6, os.path.getsize(f'{OUT}/map.jpg') / 1e6, big.size)
