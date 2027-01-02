"""Files of the page for the land and sea around the port: outer.json (heights, depths, land mask, town density), outer.jpg (land from the air, 32 m a pixel), chart.jpg (sea chart)."""
import sys, os, json, gzip, base64, numpy as np
from scipy import ndimage as nd
from PIL import Image
S = 'work'; O = f'{S}/outer'; OUT = f'{S}/kh/out'
X0, Z0, SQ = -46080, -30720, 81920; L = (-14336, -30720, 35840, 51200)           # the whole square, and the part of it with land
h = np.load(f'{O}/h.npy'); h[h < -50] = 0; d = np.load(f'{O}/d.npy'); cov = np.load(f'{O}/cover.npy')        # 40 m, 160 m, 10 m
land10 = (cov > 0) & (cov != 80); WX, WZ = L[2] - L[0], L[3] - L[1]; sl10 = (slice((L[1] - Z0) // 10, (L[3] - Z0) // 10), slice((L[0] - X0) // 10, (L[2] - X0) // 10))
def rs(a, w, hh, m=Image.BOX): return np.asarray(Image.fromarray(a).resize((w, hh), m))
# specks of sea (ponds, paddies under water) belong to the land, unless they are wide or touch the sea; small stray land in the open sea goes
lab, n = nd.label(~land10[sl10]); sz = np.bincount(lab.ravel()); big = np.argsort(sz[1:])[::-1][:3] + 1; sea_id = max(big, key=lambda i: sz[i]); wat = (lab == sea_id) | ((sz[lab] > 9000) & (lab > 0))
lab, n = nd.label(~wat); sz = np.bincount(lab.ravel()); wat |= (sz[lab] < 900) & (lab > 0)
land = ~wat; NX, NZ = WX // 64, WZ // 64
m16 = rs((land * 255).astype('u1'), WX // 16, WZ // 16); print('mask', m16.shape, (m16 > 127).mean())
# heights, 64 m a node, in quarter metres above the sea
hL = rs(h[(L[1] - Z0) // 40:(L[3] - Z0) // 40, (L[0] - X0) // 40:(L[2] - X0) // 40].astype('f4'), NX, NZ, Image.BILINEAR); lf = rs((land * 255).astype('u1'), NX, NZ) / 255.
dep = rs(d[(L[1] - Z0) // 160:(L[3] - Z0) // 160, (L[0] - X0) // 160:(L[2] - X0) // 160].astype('f4'), NX, NZ, Image.BILINEAR); off = nd.distance_transform_edt(lf < .3) * 64.
y = np.where(lf >= .3, np.maximum(hL, 2.2), 0); y = np.where(nd.binary_dilation(lf >= .3, iterations=2) & (lf < .3), 1.6, y)          # the land goes on under the water line for two nodes: the mask draws the coast
# at the seam to the port the land meets the height of the streets there
meta = json.load(open(f'{OUT}/base.json')); raw = gzip.decompress(base64.b64decode(''.join(meta[1:]))); meta = meta[0]; o = 0; cut = {}
for k, n_ in meta['cut']: cut[k] = np.frombuffer(raw[o:o + n_], 'u1'); o += (n_ + 3) & ~3
cg, cs = cut['cg'].reshape(1024, 1024).astype(float), cut['cs'].reshape(1024, 1024); B = meta['box']; x = L[0] + (np.arange(NX) + .5) * 64; z = L[1] + (np.arange(NZ) + .5) * 64; XX, ZZ = np.meshgrid(x, z)
cx, cz = np.clip(XX, B[0] + 8, B[2] - 8), np.clip(ZZ, B[1] + 8, B[3] - 8); dist = np.hypot(XX - cx, ZZ - cz); ci = (cz // 16).astype(int), (cx // 16).astype(int); e = cg[ci] + .72 - 5.84; ok = (cs[ci] > 0) & (dist < 900); t = np.clip(dist / 900, 0, 1); t = t * t * (3 - 2 * t); y = np.where(ok & (lf >= .3), e * (1 - t) + y * t, y)
Y = np.round(y * 4).astype(int); D_ = np.where(lf < .3, np.clip(np.maximum(-dep, 3) * np.clip(off / 900, .12, 1) + np.minimum(off / 160, 8), 1, 2600), 0)
# one signed number: above 0 land in quarter metres, below it depth in whole metres
H = np.where(y > 0, Y, -np.round(D_)).astype('i2'); df = np.diff(np.diff(H.astype('i4'), axis=0, prepend=0), axis=1, prepend=0); zg = ((df << 1) ^ (df >> 31)).astype('u2')
c = cov[sl10]; town = rs(((c == 50) * 255).astype('u1'), NX, NZ); wood = rs((((c == 10) | (c == 95)) * 255).astype('u1'), NX, NZ); den = (town >> 4 << 4 | wood >> 4).astype('u1')
ds = -rs(d.astype('f4'), 128, 128); ds = np.clip(ds, 0, 2550); deep = (np.sqrt(ds / 2550) * 255).astype('u1')
parts = [('h', zg.tobytes()), ('m', np.packbits(m16 > 127, axis=1).tobytes()), ('den', den.tobytes()), ('deep', deep.tobytes())]; buf = b''; cutl = []
for k, b in parts: buf += b + b'\0' * (-len(b) % 4); cutl.append([k, len(b)])
g = base64.b64encode(gzip.compress(buf, 9, mtime=0)).decode(); json.dump([dict(box=L, sq=[X0, Z0, SQ], nx=NX, nz=NZ, cut=cutl)] + [g[i:i + 120000] for i in range(0, len(g), 120000)], open(f'{OUT}/outer.json', 'w'), separators=(',', ':'))
# ---- colours
def s2():
    T = [np.load(f'{O}/s2-{t}-{k}.npy', mmap_mode='r') for t, k in (('50QRL', 0), ('50QRK', 1), ('51QTF', 0), ('51QTE', 2)) if os.path.exists(f'{O}/s2-{t}-{k}.npy')]; a = np.zeros((4096, 4096, 3), 'u1')
    for q in T: q = np.asarray(q); e = (a.sum(2) == 0) & (q.sum(2) > 0); a[e] = q[e]
    return a
a = s2()[(L[1] - Z0) // 20:(L[3] - Z0) // 20, (L[0] - X0) // 20:(L[2] - X0) // 20]; w, hh = WX // 32, WZ // 32; a = rs(a, w, hh, Image.LANCZOS).astype('f4'); lm = rs((land * 255).astype('u1'), w, hh) > 150; has = lm & (a.sum(2) > 0); print('colours', has.sum() / lm.sum())
gj = Image.open(f'{OUT}/ground.jpg').convert('RGB'); bw, bh = (B[2] - B[0]) // 32, (B[3] - B[1]) // 32; gi = np.asarray(gj.resize((bw, bh), Image.BOX)).astype('f4'); s_ = (slice((B[1] - L[1]) // 32, (B[3] - L[1]) // 32), slice((B[0] - L[0]) // 32, (B[2] - L[0]) // 32)); q = has[s_]
for i in range(3): u, v = a[s_][..., i][q], gi[..., i][q]; k = v.std() / u.std(); k = np.clip(k, .7, 1.25); a[..., i] = (a[..., i] - u.mean()) * k + v.mean(); print(i, u.mean(), v.mean(), k)
a = np.clip(a, 8, 250); idx = nd.distance_transform_edt(~has, return_distances=False, return_indices=True); f = a[idx[0], idx[1]]; bl = np.broadcast_to(a[has].mean(0), a.shape); near = nd.distance_transform_edt(~has)[..., None]; f = np.where(near < 2, f, bl); Image.fromarray(np.clip(f, 0, 255).astype('u1')).save(f'{OUT}/outer.jpg', quality=78, optimize=True)
# ---- the sea chart: 1280 px for the whole square
n = 1280; dd = -rs(d.astype('f4'), n, n, Image.BICUBIC); lc = rs((((cov > 0) & (cov != 80)) * 255).astype('u1'), n, n) / 255.; r0 = (slice(round((L[1] - Z0) / SQ * n), round((L[3] - Z0) / SQ * n)), slice(round((L[0] - X0) / SQ * n), round((L[2] - X0) / SQ * n))); lc[r0] = rs((land * 255).astype('u1'), r0[1].stop - r0[1].start, r0[0].stop - r0[0].start) / 255.
t = np.clip(np.sqrt(np.clip(dd, 0, 1500) / 1500), 0, 1)[..., None]; im = np.array([158, 205, 214.]) * (1 - t) + np.array([12, 44, 78.]) * t
for v in (20, 50, 100, 200, 500, 1000): e = np.abs(dd - v) / (np.hypot(*np.gradient(dd)) + .4); im = im * (1 - .22 * np.clip(1.3 - e, 0, 1)[..., None])
hh_ = rs(h.astype('f4'), n, n, Image.BILINEAR); sh = np.clip(1 + (np.roll(hh_, 1, 1) - hh_) * .02, .75, 1.25)[..., None]; lnd = np.array([214, 203, 172.]) * sh; bu = rs(((cov == 50) * 255).astype('u1'), n, n)[..., None] / 255.; tr = rs(((cov == 10) * 255).astype('u1'), n, n)[..., None] / 255.; lnd = lnd * (1 - .55 * bu) + np.array([176, 142, 118.]) * .55 * bu; lnd = lnd * (1 - .5 * tr) + np.array([140, 158, 112.]) * .5 * tr
im = im * (1 - lc[..., None]) + lnd * lc[..., None]; Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(f'{OUT}/chart.jpg', quality=82, optimize=True)
for f_ in ('outer.json', 'outer.jpg', 'chart.jpg'): print(f_, os.path.getsize(f'{OUT}/{f_}'))
