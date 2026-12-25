"""Building heights from shadow length on the orthophoto, checked against buildings whose floor count is mapped."""
from common import *
from scipy import ndimage as nd
z = np.load(f'{GEO}/s1.npz'); lum = nd.gaussian_filter(z['lum'], .8); water = z['water']
B = [r for r in load('building')]
def run(g, dx, dz, thr=88, mx=170):
    c = np.array(g.exterior.coords); o = []
    for (ax, az), (bx, bz) in zip(c[:-1], c[1:]):
        L = np.hypot(bx - ax, bz - az)
        for t in np.arange(.5, L, 1.5):
            x, y = ax + (bx - ax) * t / L, az + (bz - az) * t / L
            if g.contains(Point(x + dx * 1.5, y + dz * 1.5)): continue
            k = 1.0; miss = 0; last = 0
            while k < mx:
                X, Z = int(x + dx * k), int(y + dz * k)
                if not (0 <= X < W and 0 <= Z < D) or water[Z, X]: break
                if lum[Z, X] < thr: last = k; miss = 0
                else:
                    miss += 1
                    if miss > 3: break
                k += 1
            o.append(last)
    return np.percentile(o, 70) if o else 0
if __name__ == '__main__':
    import sys
    K = [(r, p) for r in B if r['num_floors'] for p in polys(r['g'])[:1]]
    best = []
    for a in range(150, 215, 6):
        dx, dz = np.cos(np.radians(a)), np.sin(np.radians(a)); s = np.array([run(p, dx, dz) for r, p in K]); f = np.array([r['num_floors'] for r, p in K]); m = s > 2
        best.append((round(np.corrcoef(s[m], f[m])[0, 1], 2), a, round(float(np.median(s[m] / (f[m] * 3.3))), 2), int(m.sum())))
    print(best)
    for r, p in K: c = p.centroid; print(r['name'], int(c.x), int(c.y), r['num_floors'], round(run(p, -1, 0.05), 1))
    for r in B:
        if r['name']: c = r['g'].centroid; print(r['name'], int(c.x), int(c.y), int(r['g'].area), r['class'], r['height'] or '')
