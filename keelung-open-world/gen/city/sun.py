"""Direction and length of the shadows on the 2025 photo, per 1024 m square (the photo is a mosaic of flights) -> arr/sun.pkl {(i, j): (dx, dz, metres of shadow per floor)}

Direction: where the strips beside big buildings are darkest. Length: from schools (3.6 m a floor, 4 floors as a rule) and buildings whose floors are mapped."""
import collections
from multiprocessing import Pool
from scipy import ndimage as nd
from src import *
B_ = 1024
def shade(lum, blk, q, dx, dz, mx=70):
    """metres of unbroken shade from the wall outwards, 70th percentile along the wall"""
    c = np.array(q.exterior.coords); a, d = c[:-1], np.diff(c, axis=0); L = np.hypot(*d.T); n = np.maximum(1, (L / 2).astype(int)); s = np.concatenate([np.linspace(.1, .9, k) for k in n]); i = np.repeat(np.arange(len(n)), n); p = a[i] + d[i] * s[:, None]; u = d[i] / np.maximum(L[i], 1e-6)[:, None]
    sg = 1 if q.exterior.is_ccw else -1; out = (u[:, 1] * dx - u[:, 0] * dz) * sg > .35; p = p[out]      # only walls that turn their back to the sun
    if len(p) < 3: return None
    k = np.arange(1.5, mx, 1.); X = (p[:, :1] + dx * k).astype(int); Z = (p[:, 1:] + dz * k).astype(int); ok = (X >= 0) & (Z >= 0) & (X < lum.shape[1]) & (Z < lum.shape[0]); v = np.where(ok, lum[np.clip(Z, 0, lum.shape[0] - 1), np.clip(X, 0, lum.shape[1] - 1)], 999); b = np.where(ok, blk[np.clip(Z, 0, lum.shape[0] - 1), np.clip(X, 0, lum.shape[1] - 1)], 0)
    dark = v < np.minimum(88, .62 * np.median(lum[blk > 0]) if (blk > 0).any() else 88); r = np.where(dark.all(1), mx, np.argmin(nd.maximum_filter1d(dark, 3, axis=1), axis=1)); return float(np.percentile(r, 70))
def photo(i, j, M=60): x0, z0 = i * B_ - M, j * B_ - M; return x0, z0, nd.gaussian_filter(tiles('PHOTO2025', 18, x0, z0, B_ + 2 * M, B_ + 2 * M).astype('f4').mean(-1), .8)
DIRS = {'w': 180, 'n': 280}      # two kinds of flight: in the morning (shade to the west) and about noon (to the north)
def one(a):
    (i, j), L = a; x0, z0, lum = photo(i, j); w = lum.shape[0]; loc = [(shapely.transform(p, lambda c: c - [x0, z0]), k, f) for p, k, f in L]; blk = ras([p for p, *_ in loc], w=w, d=w).astype('u1'); o = {}
    for n, t in DIRS.items():
        dx, dz = math.cos(math.radians(t)), math.sin(math.radians(t)); r = []; v = []
        for p, k, f in loc:
            s = shade(lum, blk, p, dx, dz)
            if s is None: continue
            v.append(min(s, 30)); f = f or (4 if k == 'school' and p.area > 350 else 0)
            if f >= 3 and s > 2: r.append(s / f)
        o[n] = (sum(v), len(v), r)
    return (i, j), o
if __name__ == '__main__':
    B = pickle.load(open(f'{CD}/arr/build.pkl', 'rb')); G = collections.defaultdict(list)
    for b in B:
        if b['a'] > 150 and (b['a'] > 250 or b['k'] in ('school', 'uni') or not b['est']): c = b['p'].centroid; G[int(c.x // B_), int(c.y // B_)].append((b['p'], b['k'], None if b['est'] else b['f']))
    with Pool(4) as p: R = dict(p.map(one, list(G.items()), chunksize=2))
    kind = {}
    for (i, j) in R:      # neighbours were flown together
        m = {n: sum(R[q][n][0] * w for q, w in (((i + a, j + b), 2 if a == b == 0 else 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in R) / max(1, sum(R[q][n][1] * w for q, w in (((i + a, j + b), 2 if a == b == 0 else 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in R)) for n in DIRS}; kind[i, j] = max(m, key=m.get)
    md = {n: float(np.median([x for q in R if kind[q] == n for x in R[q][n][2]])) for n in DIRS}; print('metres of shade per floor', md, collections.Counter(kind.values()))
    for j in range(-3, 12): print(''.join(kind.get((i, j), '.') for i in range(-11, 9)))
    pickle.dump({q: (math.cos(math.radians(DIRS[n])), math.sin(math.radians(DIRS[n])), md[n]) for q, n in kind.items()}, open(f'{CD}/arr/sun.pkl', 'wb'))
