"""The land and sea all around the port: 80 x 80 km. Heights and depths from the public terrain tiles, land cover from ESA WorldCover 2021,
colours from Sentinel-2. Writes work arrays; outer_make.py turns them into the files of the page."""
import sys, os, json, io, numpy as np, urllib.request, rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.windows import from_bounds
from rasterio.warp import transform as wtf
from PIL import Image
O = 'work/outer'; MLON, MLAT, LON0, LAT0, SX, SZ = 102790., 110750., 120.25, 22.64, 2048, 1024
X0, Z0, SZ_ = -46080, -30720, 81920                         # world metres of the corner, side
lon = lambda x: LON0 + (x - SX) / MLON; lat = lambda z: LAT0 - (z - SZ) / MLAT
def terrain(n=2048):
    Z = 12; N = 2 ** Z; fx = lambda lo: (lo + 180) / 360 * N; fy = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * N
    a0, a1, b0, b1 = int(fx(lon(X0))), int(fx(lon(X0 + SZ_))), int(fy(lat(Z0))), int(fy(lat(Z0 + SZ_)))
    def get(t):
        p = f'{O}/raw/t{Z}-{t[0]}-{t[1]}.png'
        if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{Z}/{t[0]}/{t[1]}.png', timeout=40).read())
        q = np.asarray(Image.open(p).convert('RGB')).astype('f4'); return t, q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
    M = np.zeros(((b1 - b0 + 1) * 256, (a1 - a0 + 1) * 256), 'f4')
    with ThreadPoolExecutor(12) as ex:
        for (a, b), q in ex.map(get, [(a, b) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)]): M[(b - b0) * 256:(b - b0 + 1) * 256, (a - a0) * 256:(a - a0 + 1) * 256] = q
    c = (np.arange(n) + .5) * SZ_ / n; px = (fx(lon(X0 + c)) - a0) * 256 - .5; py = (fy(lat(Z0 + c)) - b0) * 256 - .5
    from scipy.ndimage import map_coordinates
    yy, xx = np.meshgrid(py, px, indexing='ij'); h = map_coordinates(M, [yy, xx], order=1, mode='nearest'); np.save(f'{O}/h.npy', h.astype('f4')); print('terrain', h.min(), h.max())
def depth(n=512):
    Z = 10; N = 2 ** Z; fx = lambda lo: (lo + 180) / 360 * N; fy = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * N
    a0, a1, b0, b1 = int(fx(lon(X0))), int(fx(lon(X0 + SZ_))), int(fy(lat(Z0))), int(fy(lat(Z0 + SZ_))); M = np.zeros(((b1 - b0 + 1) * 256, (a1 - a0 + 1) * 256), 'f4')
    for a in range(a0, a1 + 1):
        for b in range(b0, b1 + 1): q = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{Z}/{a}/{b}.png', timeout=40).read())).convert('RGB')).astype('f4'); M[(b - b0) * 256:(b - b0 + 1) * 256, (a - a0) * 256:(a - a0 + 1) * 256] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
    from scipy.ndimage import map_coordinates, gaussian_filter
    c = (np.arange(n) + .5) * SZ_ / n; yy, xx = np.meshgrid((fy(lat(Z0 + c)) - b0) * 256 - .5, (fx(lon(X0 + c)) - a0) * 256 - .5, indexing='ij'); h = gaussian_filter(map_coordinates(M, [yy, xx], order=1, mode='nearest'), 3); np.save(f'{O}/d.npy', h); print('depth', h.min(), h.max())
def cover(n=8192):
    d = rasterio.open('/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N21E120_Map.tif')
    lo0, lo1, la1, la0 = 120., lon(X0 + SZ_), lat(Z0), lat(Z0 + SZ_); w = from_bounds(lo0, la0, lo1, la1, d.transform); k = (lo1 - lo0) / (lon(X0 + SZ_) - lon(X0)); wd = round(n * k)
    a = d.read(1, window=w, out_shape=(n, wd)); r = np.zeros((n, n), 'u1'); r[:, n - wd:] = a; np.save(f'{O}/cover.npy', r); print('cover', dict(zip(*[v.tolist() for v in np.unique(r, return_counts=True)])))
def sent(n=4096):
    bb = [lon(X0 + 30000), lat(Z0 + SZ_), lon(X0 + SZ_), lat(Z0)]
    q = {"collections": ["sentinel-2-l2a"], "bbox": bb, "datetime": "2025-10-01T00:00:00Z/2026-12-28T00:00:00Z", "query": {"eo:cloud_cover": {"lt": 12}}, "limit": 100, "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]}
    r = json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search', data=json.dumps(q).encode(), headers={'Content-Type': 'application/json'}), timeout=60))['features']; print(len(r)); T = {}
    for f in r: T.setdefault(f['id'].split('_')[1], []).append(f)
    for t in T: print(t, [(f['id'], round(f['properties']['eo:cloud_cover'], 1)) for f in T[t][:4]])
    c = X0 + (np.arange(n) + .5) * SZ_ / n; cz = Z0 + (np.arange(n) + .5) * SZ_ / n
    def one(f):
        d = rasterio.open('/vsicurl/' + f['assets']['visual']['href']); xs, ys = np.meshgrid(c[0] + np.arange(0, n + 64, 64) * SZ_ / n, cz[0] + np.arange(0, n + 64, 64) * SZ_ / n); ux, uy = wtf('EPSG:4326', d.crs, lon(xs).ravel(), lat(ys).ravel()); ux, uy = np.array(ux), np.array(uy)
        k = 2; a = d.read(out_shape=(3, d.height // k, d.width // k)).transpose(1, 2, 0); i = (ux - d.transform.c) / 10 / k; j = (d.transform.f - uy) / 10 / k      # a level ground: the mapping is smooth, interpolate it
        from scipy.ndimage import zoom, map_coordinates
        g = lambda v: map_coordinates(v.reshape(xs.shape), np.meshgrid((np.arange(n)) / 64., (np.arange(n)) / 64., indexing='ij'), order=1, mode='nearest'); I, J = g(i), g(j)
        # beyond the last node the grid is carried on
        ok = (I >= 0) & (J >= 0) & (I < a.shape[1] - 1) & (J < a.shape[0] - 1); o = np.zeros((n, n, 3), 'u1'); ii, jj = np.clip(I, 0, a.shape[1] - 1).astype(int), np.clip(J, 0, a.shape[0] - 1).astype(int); o[ok] = a[jj[ok], ii[ok]]; return f['id'], o
    for t in T:
        for k, f in enumerate(T[t][:3]):
            if '20251230' not in f['id']: continue
            p = f'{O}/s2-{t}-{k}.npy'
            if os.path.exists(p): continue
            i, o = one(f); np.save(p, o); print(i, (o.sum(2) > 0).mean())
{'terrain': terrain, 'depth': depth, 'cover': cover, 'sent': sent}[sys.argv[1]]()
