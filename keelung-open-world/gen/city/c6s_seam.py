"""The packs the harbour map ends in (x 2176, z 3456): harbour on one side, city on the other, joined cell by cell. Run after c6_run.py."""
import json, sys, time
import c6_run as C6
from src import *
import c5_region as R
import pack
P = pack.P; WEB = C6.WEB; W, D = 2176, 3456
SEAM = [(4, j) for j in range(7)] + [(i, 6) for i in range(4)]
def harbour():
    s, m, m2 = pack.read_harbour(os.environ.get('HARBOUR', f'{R.GEN}/harbour')); assert R.NAMES[:len(m['names'])] == m['names'] and R.FURN[:len(m2['furn'])] == m2['furn']
    s['mud'] = m['names'].index('mud'); pack.plaza(s, m['names']); return pack.pad(s, 2560, 3584), m2
def join(h, rt, o, a, b):
    """pack (a, b) of both sources as one source with its corner at the pack's own"""
    X, Z = a * P, b * P; kx, kz = min(P, W - X), min(P, D - Z); hq = np.s_[Z:Z + P, X:X + P]; cq = np.s_[Z - o['z0']:Z - o['z0'] + P, X - o['x0']:X - o['x0'] + P]; H = np.zeros((P, P), bool); H[:kz, :kx] = 1; s = dict(x0=X, z0=Z)
    for k in ('HG', 'HF', 'S', 'wall'): s[k] = np.where(H, h[k][hq], o[k][cq])
    s['sdf'] = np.where(H[..., None], h['sdf'][hq], o['sdf'][cq]); n = len(h['fac']); ec = o['EID'][cq].astype('i8'); s['EID'] = np.where(H, h['EID'][hq].astype('i8'), np.where(ec > 0, ec + n, 0)); s['fac'] = np.concatenate([h['fac'], o['fac']])
    V = np.zeros((P, P), bool); V[:kz + 1, :kx + 1] = 1; s['disp'] = np.where(V[..., None], h['disp'][hq], o['disp'][cq])      # the corners on the line belong to the harbour
    if o['DF'].any(): t = o['DF'][(slice(None), *cq)].copy(); t[:, H] = 0; s['DF'] = t
    r = h['runs']; k = (r[0] >= X) & (r[0] < X + kx) & (r[1] >= Z) & (r[1] < Z + kz); A = [q[k] - c for q, c in zip(r, (X, Z, 0, 0, 0))]; r = o['runs']; x, z = r[0] + o['x0'] - X, r[1] + o['z0'] - Z; k = (x >= 0) & (x < P) & (z >= 0) & (z < P); k[k] = ~H[z[k], x[k]]; A = [np.concatenate([p, q]) for p, q in zip(A, [x[k], z[k], r[2][k], r[3][k], r[4][k]])]; k = np.lexsort((A[0], A[1])); s['runs'] = [q[k] for q in A]
    ih = lambda x, z: (x < W) & (z < D)
    for k, mid in (('line', lambda L: (L[:, :2] + L[:, 2:4]) / 2), ('curb', lambda L: (L[:, :2] + L[:, 2:4]) / 2), ('tree', lambda L: L[:, :2])):
        p, q = h[k], o[k]; mp, mq = (mid(p) if len(p) else np.zeros((0, 2))), (mid(q) if len(q) else np.zeros((0, 2))); s[k] = np.concatenate([p[ih(*mp.T)], q[~ih(*mq.T)]]) if len(p) and len(q) else p if len(p) else q
    sel = lambda k, f: [r for r in h[k] if ih(*f(r))] + [r for r in o[k] if not ih(*f(r))]
    s['furn'] = sel('furn', lambda r: r[2:4]); s['quad'] = sel('quad', lambda r: np.mean(r[1], 0)); s['door'] = sel('door', lambda r: r[:2]); s['lamps'] = sel('lamps', lambda r: (r[0], r[2])); s['signs'] = sel('signs', lambda r: (r['p'][0], r['p'][2]))
    names = {}; nm = lambda t: names.setdefault(t, len(names)); inb = lambda x, z: X <= x < X + P and Z <= z < Z + P
    s['room'] = [(nm(rt['rt'][r[0]]), nm(rt['rt'][r[1]]), *r[2:]) for r in h['room'] if inb(r[3], r[4]) and ih(r[3], r[4])] + [(nm(r[0]), nm(r[1]), *r[2:]) for r in o['room'] if inb(r[3], r[4]) and not ih(r[3], r[4])]
    L = [[nm(rt['rt'][l[0]]), *l[1:]] for l in rt['lifts'] if inb(l[1], l[2]) and ih(l[1], l[2])] + [[nm(l[0]), *l[1:]] for l in o['lifts'] if inb(l[1], l[2]) and not ih(l[1], l[2])]; m = dict(wood=1)
    if names: m['rt'] = list(names)
    if L: m['lifts'] = L
    for k, x, z in (('roofs', 0, 1), ('props', 1, 3)):
        v = [r for r in o[k] if inb(r[x], r[z]) and not ih(r[x], r[z])]
        if v: m[k] = v
    s['more'] = {(a, b): m}; return s
if __name__ == '__main__':
    t0 = time.time(); C6.init(); h, m2 = harbour(); todo = {}
    for a, b in SEAM: todo.setdefault((a // 2, b // 2), []).append((a, b))
    for (i, j), L in todo.items():
        o = R.region(i, j)
        for a, b in L:
            s = join(h, m2, o, a, b); me, raw = pack.cut(s, a, b); n = pack.write(f'{WEB}/city/p_{a}_{b}.json', me, raw); print((a, b), n >> 10, 'KB', round(time.time() - t0), 's', flush=True)
