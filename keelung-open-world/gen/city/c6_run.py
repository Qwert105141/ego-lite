"""All blocks of the city -> web/city/p_<i>_<j>.json, and arr/index.pkl with what the map and the overview need. Arguments: blocks as i,j; without any, the whole city"""
import collections, ctypes, gc, glob, json, sys, time, traceback
from multiprocessing import Pool
from src import *
import c5_region as R
sys.path.insert(0, R.GEN); import pack
WEB = os.environ.get('WEB_OUT') or os.path.join(os.path.dirname(R.GEN), 'web'); B = R.B; PP = pack.P
def blocks():
    """1024 m squares that hold land of the city"""
    T, C = bound(); C = unary_union([C.buffer(30), box(0, 0, 2176, 3456)]); x0, z0, x1, z1 = C.bounds; return [(i, j) for j in range(int(z0 // B), int(z1 // B) + 1) for i in range(int(x0 // B), int(x1 // B) + 1) if box(i * B, j * B, i * B + B, j * B + B).intersects(C)]
def work(ij):
    try:
        i, j = ij; o = R.region(i, j); T, C = S_C; out = []; names = {}
        nm = lambda t: names.setdefault(t, len(names)); inb = lambda x, z, a, b: a * PP <= x < a * PP + PP and b * PP <= z < b * PP + PP; home = o['home']
        for b in (2 * j, 2 * j + 1):
            for a in (2 * i, 2 * i + 1):
                X, Z = a * PP, b * PP; bx = box(X, Z, X + PP, Z + PP)
                if not C.buffer(30).intersects(bx) or 0 <= X < 2176 and 0 <= Z < 3456: continue      # packs of the harbour are merged in c7
                q = np.s_[Z - o['z0']:Z - o['z0'] + PP, X - o['x0']:X - o['x0'] + PP]
                if (o['HG'][q] <= 1).all() and not len(o['runs'][0]): continue
                names.clear(); s = dict(o); s['room'] = [(nm(r[0]), nm(r[1]), *r[2:]) for r in o['room'] if inb(r[3], r[4], a, b)]; L = [[nm(l[0]), *l[1:]] for l in o['lifts'] if inb(l[1], l[2], a, b)]; m = dict(wood=1)
                if names: m['rt'] = list(names)
                if L: m['lifts'] = L
                for k, x, z in (('roofs', 0, 1), ('props', 1, 3)):
                    v = [r for r in o[k] if inb(r[x], r[z], a, b)]
                    if v: m[k] = v
                s['more'] = {(a, b): m}; me, raw = pack.cut(s, a, b); n = pack.write(f'{WEB}/city/p_{a}_{b}.json', me, raw); out.append((a, b, n, len(raw)))
        in_ = lambda x, z: i * B <= x < i * B + B and j * B <= z < j * B + B
        return ij, o['t'], out, dict(marks=[m for m in o['marks'] if in_(m['x'], m['z'])], courts=[c for c in o['courts'] if in_(c['x'], c['z'])], far=far(o)), None
    except Exception: return ij, 0, [], {}, traceback.format_exc()
    finally: o = s = None; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
def far(o):
    """for the view into the distance: height of ground or roof and the top block on a 8 m grid, and roof heights on 4 m"""
    M = R.M; q = np.s_[M:M + B, M:M + B]; top = o['HG'].copy(); col = o['S'].copy(); rx, rz, ry, rn, rid = o['runs']; x, z = rx, rz; t = ry + rn - 1; ok = ~np.isin(rid, [R.ID[n] for n in ('indoor', 'rail', 'lamp', 'post', 'ghost')]); k = np.lexsort((t[ok], z[ok] * R.w + x[ok])); zz, xx, tt, ii = z[ok][k], x[ok][k], t[ok][k], rid[ok][k]; top[zz, xx] = np.maximum(top[zz, xx], tt); col[zz, xx] = ii
    f = lambda a, n: a[q].reshape(B // n, n, B // n, n).swapaxes(1, 2).reshape(B // n, B // n, n * n); return dict(g=np.median(f(o['HG'], 8), -1).astype('i2'), t=np.percentile(f(top, 4), 70, axis=-1).astype('i2'), c=f(col, 4)[:, :, 5].astype('u1'), b=(f(o['bid'], 4) > 0).mean(-1) > .5)
S_C = None
def init():
    global S_C
    R.setup(); S_C = bound(); S_C = (S_C[0], S_C[1])
if __name__ == '__main__':
    L = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] or blocks(); t0 = time.time(); os.makedirs(f'{WEB}/city', exist_ok=True); IX = f'{CD}/arr/index.pkl'; idx = pickle.load(open(IX, 'rb')) if os.path.exists(IX) else {}; tot = 0; bad = []
    with Pool(int(os.environ.get('NP', 4)), init, maxtasksperchild=8) as p:
        for n, (ij, t, out, m, err) in enumerate(p.imap_unordered(work, L)):
            if err: bad.append(ij); print('FAILED', ij, err[-900:], flush=True); continue
            idx[ij] = dict(m, packs=out); tot += sum(o[2] for o in out); print(ij, round(t, 1), [(a, b, k >> 10) for a, b, k, _ in out], flush=True) if len(L) < 9 or n % 10 == 0 else None
            if n % 20 == 19: pickle.dump(idx, open(IX, 'wb'))
    pickle.dump(idx, open(IX, 'wb')); print(len(L), 'blocks', round(time.time() - t0), 's', tot >> 20, 'MB, failed', bad)
