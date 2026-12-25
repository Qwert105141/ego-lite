"""Building heights from the length of the shadow on the orthophoto. The sun stood in the south-east: shadows fall towards 250 degrees (x right, z down),
about 1.9 m per storey, checked against the buildings whose floor count is mapped."""
from common import *
from scipy import ndimage as nd
z = np.load(f'{GEO}/s1.npz'); lum = nd.gaussian_filter(z['lum'], .8); water = z['water']; DIR = np.cos(np.radians(250)), np.sin(np.radians(250)); PER = 1.9
def run(g, taken=None, me=0, thr=88, mx=120):
    c = np.array(g.exterior.coords); o = []; dx, dz = DIR
    for (ax, az), (bx, bz) in zip(c[:-1], c[1:]):
        L = np.hypot(bx - ax, bz - az)
        if L < 1.5: continue
        nx, nz = (bz - az) / L, -(bx - ax) / L
        if not g.exterior.is_ccw: nx, nz = -nx, -nz
        if -(nx * dx + nz * dz) > -.25 and nx * dx + nz * dz < .25: continue        # wall must face the shadow side
        for t in np.arange(.8, L, 2.5):
            x, y = ax + (bx - ax) * t / L, az + (bz - az) * t / L; k = 1.0; miss = 0; last = 0; X, Z = int(x + dx * 2), int(y + dz * 2)
            if not (0 <= X < W and 0 <= Z < D) or taken is not None and taken[Z, X] not in (0, me): continue
            while k < mx:
                X, Z = int(x + dx * k), int(y + dz * k)
                if not (0 <= X < W and 0 <= Z < D) or water[Z, X]: break
                if lum[Z, X] < thr: last = k; miss = 0
                else:
                    miss += 1
                    if miss > 3: break
                k += 1
            o.append(last)
    return (float(np.percentile(o, 65)), len(o)) if o else (0., 0)
