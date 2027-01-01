"""Downloads the public map data for the window: NLSC e-map sheets and orthophoto (WMTS), open terrain tiles and Overture Maps layers. Writes to $KL_GEO."""
import io, math, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from common import GEO, W, D, LA1, LO0, MX, MZ
os.makedirs(GEO, exist_ok=True); what = sys.argv[1:] or ['emap', 'photo', 'dem', 'ov']
def get(u):
    for i in range(4):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', 'map-fetch/1.0', u], capture_output=True).stdout
        if len(r) > 90: return r
        time.sleep(1 + i)
def sheet(url, z, q, out, smooth=False, x0=0, z0=0, w=W, d=D):
    """mosaic of web-mercator tiles resampled to q cells per metre of the window"""
    n = 2 ** z * 256; lon = LO0 + (x0 + (np.arange(w * q) + .5) / q) / MX; lat = LA1 - (z0 + (np.arange(d * q) + .5) / q) / MZ
    X = (lon + 180) / 360 * n; Y = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n; tx = range(int(X[0]) >> 8, (int(X[-1]) >> 8) + 1); ty = range(int(Y[0]) >> 8, (int(Y[-1]) >> 8) + 1); M = np.full((len(ty) * 256, len(tx) * 256, 3), 255, 'u1'); bad = []
    def one(t):
        b = get(url.format(z=z, x=t[0], y=t[1]))
        try: M[(t[1] - ty[0]) * 256:(t[1] - ty[0] + 1) * 256, (t[0] - tx[0]) * 256:(t[0] - tx[0] + 1) * 256] = np.asarray(Image.open(io.BytesIO(b)).convert('RGB'))
        except Exception: bad.append(t)
    with ThreadPoolExecutor(12) as p: list(p.map(one, [(a, b) for b in ty for a in tx]))
    a, b = X - tx[0] * 256, Y - ty[0] * 256
    if smooth:      # mean over the footprint of a cell
        im = Image.fromarray(M).transform((w * q, d * q), Image.AFFINE, ((a[-1] - a[0]) / (w * q - 1), 0, a[0], 0, (b[-1] - b[0]) / (d * q - 1), b[0]), Image.BILINEAR) if smooth == 1 else Image.fromarray(M).resize((w * q, d * q), Image.BOX, box=(a[0] - .5 * (a[1] - a[0]), b[0] - .5 * (b[1] - b[0]), a[-1] + .5 * (a[1] - a[0]), b[-1] + .5 * (b[1] - b[0])))
    else: im = Image.fromarray(M[np.ix_(b.astype(int).clip(0, M.shape[0] - 1), a.astype(int).clip(0, M.shape[1] - 1))])
    im.save(f'{GEO}/{out}'); print(out, im.size, 'tiles', len(tx) * len(ty), 'missing', len(bad), flush=True)
N = 'https://wmts.nlsc.gov.tw/wmts/%s/default/GoogleMapsCompatible/{z}/{y}/{x}'
if 'emap' in what: sheet(N % 'EMAPX99', 19, 4, 'EMAPX99.png')
if 'emap2' in what or 'emap' in what: sheet(N % 'EMAP16', 19, 4, 'EMAP16.png')
if 'photo' in what: sheet(N % 'PHOTO2025', 18, 1, 'PHOTO2025_1.png', 2)
if 'dem' in what:
    z = 14; n = 2 ** z * 256; P = 200; lon = LO0 + (np.arange(-P, W + P) + .5) / MX; lat = LA1 - (np.arange(-P, D + P) + .5) / MZ; X = (lon + 180) / 360 * n; Y = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n
    tx = range(int(X[0]) // 256, int(X[-1]) // 256 + 1); ty = range(int(Y[0]) // 256, int(Y[-1]) // 256 + 1); M = np.zeros((len(ty) * 256, len(tx) * 256))
    def one(t): a = np.asarray(Image.open(io.BytesIO(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png'))).convert('RGB')).astype(float); M[(t[1] - ty[0]) * 256:(t[1] - ty[0] + 1) * 256, (t[0] - tx[0]) * 256:(t[0] - tx[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    with ThreadPoolExecutor(8) as p: list(p.map(one, [(a, b) for a in tx for b in ty]))
    from scipy.ndimage import map_coordinates
    q = map_coordinates(M, np.meshgrid(Y - ty[0] * 256 - .5, X - tx[0] * 256 - .5, indexing='ij'), order=1); np.save(f'{GEO}/dem.npy', q[P:-P, P:-P].astype('f4')); print('dem', q.min(), q.max())
if 'outer' in what:      # heights round the window, 20 m apart, from the same open tiles
    from scipy.ndimage import map_coordinates
    z = 12; n = 2 ** z * 256; xs, zs = np.arange(-7000, 13001, 20), np.arange(-7000, 9201, 20); X = (LO0 + xs / MX + 180) / 360 * n; Y = (1 - np.arcsinh(np.tan(np.radians(LA1 - zs / MZ))) / math.pi) / 2 * n; tx = range(int(X[0]) // 256, int(X[-1]) // 256 + 1); ty = range(int(Y[0]) // 256, int(Y[-1]) // 256 + 1); M = np.zeros((len(ty) * 256, len(tx) * 256))
    def one(t): a = np.asarray(Image.open(io.BytesIO(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png'))).convert('RGB')).astype(float); M[(t[1] - ty[0]) * 256:(t[1] - ty[0] + 1) * 256, (t[0] - tx[0]) * 256:(t[0] - tx[0] + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    with ThreadPoolExecutor(8) as p: list(p.map(one, [(a, b) for a in tx for b in ty]))
    os.makedirs(f'{GEO}/outer', exist_ok=True); q = map_coordinates(M, np.meshgrid(Y - ty[0] * 256 - .5, X - tx[0] * 256 - .5, indexing='ij'), order=1); np.save(f'{GEO}/outer/outer.npy', q.astype('f4')); print('outer heights', q.shape, q.max())
if 'ov' in what or any(w.startswith('ov:') for w in what):
    import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq; from urllib.parse import urlparse
    os.environ.setdefault('AWS_EC2_METADATA_DISABLED', 'true'); px = os.environ.get('HTTPS_PROXY'); kw = {}
    if px: u = urlparse(px); kw['proxy_options'] = dict(scheme=u.scheme, host=u.hostname, port=u.port, **({'username': u.username, 'password': u.password} if u.username else {}))
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', **kw); R = 'overturemaps-us-west-2/release/2026-12-16.0'; T = dict(building=('buildings', 'building'), segment=('transportation', 'segment'), water=('base', 'water'), land_use=('base', 'land_use'), infrastructure=('base', 'infrastructure'), land=('base', 'land'), place=('places', 'place'))
    pad = .075 if 'ov:outer' in what else .003; b = lambda *k: ds.field(*k); f = (b('bbox', 'xmin') < LO0 + W / MX + pad) & (b('bbox', 'xmax') > LO0 - pad) & (b('bbox', 'ymin') < LA1 + pad) & (b('bbox', 'ymax') > LA1 - D / MZ - pad); sub = 'outer/' if 'ov:outer' in what else ''; os.makedirs(f'{GEO}/{sub}', exist_ok=True)
    def one(n): th, ty = T[n]; tb = ds.dataset(f'{R}/theme={th}/type={ty}/', filesystem=s3, format='parquet').to_table(filter=f); pq.write_table(tb, f'{GEO}/{sub}{n}.parquet'); print(sub, n, tb.num_rows, flush=True)
    with ThreadPoolExecutor(3) as p: list(p.map(one, ['water', 'building'] if sub else list(T)))
