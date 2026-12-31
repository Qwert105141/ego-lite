"""Small signed-distance toolkit: shapes -> marching cubes -> decimation -> packed mesh parts."""
import numpy as np, fast_simplification as fs
from skimage.measure import marching_cubes
A = lambda *v: np.array(v, float)
def ln(p): return np.sqrt((p*p).sum(-1))
def cap(p, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1; a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; t = np.clip(((p-a)@d)/max(d@d, 1e-9), 0, 1); return ln(p-a-t[..., None]*d)-(r0+(r1-r0)*t)
def ell(p, c, r, R=None):
    q = p-np.asarray(c, float); q = q@R if R is not None else q; r = np.asarray(r, float); k0, k1 = ln(q/r), ln(q/(r*r)); return k0*(k0-1)/np.maximum(k1, 1e-9)
def rbox(p, c, h, r=0, R=None):
    q = p-np.asarray(c, float); q = q@R if R is not None else q; q = np.abs(q)-(np.asarray(h, float)-r); return ln(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def cyl(p, c, ax, r, h):
    q = p-np.asarray(c, float); o = [i for i in range(3) if i != ax]; d = np.sqrt(q[..., o[0]]**2+q[..., o[1]]**2)-r; e = np.abs(q[..., ax])-h; return np.minimum(np.maximum(d, e), 0)+np.sqrt(np.maximum(d, 0)**2+np.maximum(e, 0)**2)
def smin(k, *ds):
    r = ds[0]
    for d in ds[1:]: h = np.maximum(k-np.abs(r-d), 0)/k; r = np.minimum(r, d)-h*h*k*.25
    return r
def smax(k, *ds): return -smin(k, *[-d for d in ds])
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[ax])
def poly2(u, v, pts):
    pts = np.asarray(pts, float); d = np.full(u.shape, 1e9); s = np.ones(u.shape); n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[i-1]; e = b-a; wx, wy = u-a[0], v-a[1]; t = np.clip((wx*e[0]+wy*e[1])/(e@e), 0, 1); d = np.minimum(d, (wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0]*wy > e[1]*wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s*np.sqrt(d)
def mesh(f, lo, hi, vox, tris=None, slot='', col=None):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi-lo)/vox).astype(int)+1; ax = [lo[i]+np.arange(n[i])*vox for i in range(3)]; V = np.empty(n, np.float32)
    for i in range(0, n[0], 24):
        g = np.stack(np.meshgrid(ax[0][i:i+24], ax[1], ax[2], indexing='ij'), -1); V[i:i+24] = f(g)
    if V.min() > 0: raise ValueError('empty '+slot)
    V[0], V[-1], V[:, 0], V[:, -1], V[:, :, 0], V[:, :, -1] = [np.maximum(q, vox*.5) for q in (V[0], V[-1], V[:, 0], V[:, -1], V[:, :, 0], V[:, :, -1])]
    v, t, _, _ = marching_cubes(V, 0, spacing=(vox,)*3); v = v+lo; t = t[:, ::-1]
    if tris and len(t) > tris: v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), target_reduction=1-tris/len(t), agg=4)
    e = vox*.6; N = np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)], -1); N /= np.maximum(ln(N), 1e-9)[:, None]
    fn = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]])
    if ((fn*N[t[:, 0]]).sum(-1)).mean() < 0: t = t[:, ::-1]
    return dict(slot=slot, v=v.astype(np.float32), n=N.astype(np.float32), t=t.astype(np.uint32), c=np.clip(col(v, N), 0, 1) if col else np.ones((len(v), 3)))
def ribbon(f, pts, slot, w=.009, off=.003, ax=0, sgn=1, start=1.2, col=(.05, .05, .05)):
    """thin strip laid on the surface of f, projected along one axis"""
    P = np.array(pts, float); o = [i for i in range(3) if i != ax]; Q = np.zeros((len(P), 3)); Q[:, o[0]], Q[:, o[1]] = P[:, 0], P[:, 1]; Q[:, ax] = sgn*start
    for _ in range(80): Q[:, ax] -= sgn*np.clip(f(Q), -.05, .05)*.8
    e = 2e-3; N = np.stack([f(Q+np.eye(3)[i]*e)-f(Q-np.eye(3)[i]*e) for i in range(3)], -1); N /= np.maximum(ln(N), 1e-9)[:, None]
    T = np.gradient(Q, axis=0); T /= np.maximum(ln(T), 1e-9)[:, None]; S = np.cross(N, T); a, b = Q+N*off+S*w/2, Q+N*off-S*w/2; m = len(Q); v = np.r_[a, b]; t = []
    for i in range(m-1): t += [[i, i+m, i+1], [i+1, i+m, i+m+1]]
    t = np.array(t, np.uint32); fn = np.cross(v[t[0, 1]]-v[t[0, 0]], v[t[0, 2]]-v[t[0, 0]]); t = t if fn@N[0] > 0 else t[:, ::-1]
    return dict(slot=slot, v=v.astype(np.float32), n=np.r_[N, N].astype(np.float32), t=t, c=np.tile(np.array(col), (2*m, 1)))
def mirror(p):
    v, n = p['v'].copy(), p['n'].copy(); v[:, 0] *= -1; n[:, 0] *= -1; return dict(slot=p['slot'], v=v, n=n, t=p['t'][:, ::-1], c=p['c'])
def ico(c, r, slot, col, sub=2):
    import math; g = (1+5**.5)/2; v = [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]]
    t = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
    v = [np.array(q)/np.linalg.norm(q) for q in v]
    for _ in range(sub):
        m = {}; nt = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in m: q = v[a]+v[b]; v.append(q/np.linalg.norm(q)); m[k] = len(v)-1
            return m[k]
        for a, b, c_ in t: x, y, z = mid(a, b), mid(b, c_), mid(c_, a); nt += [[a, x, z], [b, y, x], [c_, z, y], [x, y, z]]
        t = nt
    n = np.array(v, np.float32); return dict(slot=slot, v=(n*np.asarray(r)+np.asarray(c)).astype(np.float32), n=n, t=np.array(t, np.uint32), c=col(n) if callable(col) else np.tile(np.array(col, float), (len(n), 1)))
