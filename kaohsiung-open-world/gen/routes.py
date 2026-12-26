"""Courses of everything that moves on the water, and the light rail. Run after every zone has been built.
Paths are looked for on an 8 m water mask of the whole port with the moored ships left out, along the middle of the open water,
then rounded off and checked against the hull. routes.json: global metres."""
import os, json, math, heapq, numpy as np
from scipy import ndimage as nd
from zones import *
G_ = os.environ['KH_GEO']; OUT = os.environ['KH_OUT']; Q = 4; X0, Z0, X1, Z1 = 0, 480, 9408, 13600; NX, NZ = (X1 - X0) // Q, (Z1 - Z0) // Q
far = json.load(open(f'{OUT}/far.json')); import gzip, base64
raw = np.frombuffer(gzip.decompress(base64.b64decode(far[1])), 'u1'); h = far[0]; gr = raw[:h['nx'] * h['nz']].reshape(h['nz'], h['nx'])
iz = ((Z0 + (np.arange(NZ) + .5) * Q - h['z0']) // h['q']).astype(int); ix = ((X0 + (np.arange(NX) + .5) * Q - h['x0']) // h['q']).astype(int); wet = gr[np.minimum(iz, h['nz'] - 1)[:, None], np.minimum(ix, h['nx'] - 1)[None]] == 0
SH = []
for z, (n, x0, z0, W, D) in ZONES.items():
    A = np.load(f'{G_}/{z}/s4a.npz'); w = A['water'] | (A['tun'] & A['over']);      # the road tunnel lies under the fairway
    a = w.reshape(D // Q, Q, W // Q, Q).mean((1, 3)) > .97; i, j = (z0 - Z0) // Q, (x0 - X0) // Q; wet[i:i + D // Q, j:j + W // Q] = a if z != 'z7' else a & wet[i:i + D // Q, j:j + W // Q]
    e = json.load(open(f'{OUT}/{z}-extra.json'))[0]['port']; off = json.load(open(f'{OUT}/{z}-world.json'))[0]['off']
    for s in e['ships']: SH.append((s['x'] + x0, s['z'] + z0, s['a'], s['L'], s['B']))
    for x, zz, a_, L in e['boats']: SH.append((x + x0, zz + z0, a_, L, 6))
# steps between zones: a strip two cells wide along every border counts as water only where both sides are
free = wet.copy(); gx = X0 + (np.arange(NX) + .5) * Q; gz = Z0 + (np.arange(NZ) + .5) * Q
for x, z, a, L, B in SH:
    i0, i1, j0, j1 = [int(v) for v in ((z - L - Z0) // Q, (z + L - Z0) // Q, (x - L - X0) // Q, (x + L - X0) // Q)]; i0, j0 = max(0, i0), max(0, j0); xx, zz = np.meshgrid(gx[j0:j1], gz[i0:i1]); dx, dz = xx - x, zz - z; u = dx * math.sin(a) - dz * math.cos(a); v = dx * math.cos(a) + dz * math.sin(a); free[i0:i1, j0:j1] &= ~((abs(u) < L / 2 + 6) & (abs(v) < B / 2 + 5))
clr = nd.distance_transform_edt(np.pad(free, 1, constant_values=True))[1:-1, 1:-1] * Q
CL = {4: clr, 8: clr[1::2, 1::2]}
def snap(p, need):
    i, j = int((p[1] - Z0) / 4), int((p[0] - X0) / 4)
    if clr[i, j] >= need: return p
    r = 60; a = clr[max(0, i - r):i + r, max(0, j - r):j + r]; y, x = np.nonzero(a >= need + 2); k = np.argmin((y - min(i, r)) ** 2 + (x - min(j, r)) ** 2); return (X0 + (max(0, j - r) + x[k] + .5) * 4, Z0 + (max(0, i - r) + y[k] + .5) * 4)
def path(P, need, want, Q=8):
    """through the points P (global), at least `need` metres from anything, preferring `want`"""
    out = []; clr = CL[Q]; NZ, NX = clr.shape; P = [snap(p, need) for p in P]
    for a, b in zip(P, P[1:]):
        c = lambda p: (int((p[1] - Z0) / Q), int((p[0] - X0) / Q)); s, t = c(a), c(b); D_ = {s: 0.}; prev = {}; pq = [(0., s)]; done = set()
        while pq:
            f, n = heapq.heappop(pq)
            if n in done: continue
            done.add(n)
            if n == t: break
            for di in (-2, -1, 0, 1, 2):
                for dj in (-2, -1, 0, 1, 2):
                    if not (di or dj) or (abs(di) == 2 and abs(dj) in (0, 2)) or (abs(dj) == 2 and di == 0): continue
                    m = (n[0] + di, n[1] + dj)
                    if not (0 <= m[0] < NZ and 0 <= m[1] < NX): continue
                    q = clr[m]; near = min(math.dist(m, s), math.dist(m, t)) * Q
                    if q < min(need, 4 + near * .5): continue
                    d = D_[n] + math.hypot(di, dj) * (1 + 6 * max(0, 1 - q / want) ** 2)
                    if d < D_.get(m, 1e18): D_[m] = d; prev[m] = n; heapq.heappush(pq, (d + math.dist(m, t), m))
        if t not in prev: raise SystemExit(f'no way from {a} to {b}')
        r = [t]
        while r[-1] != s: r.append(prev[r[-1]])
        r = [(X0 + (j + .5) * Q, Z0 + (i + .5) * Q) for i, j in r[::-1]]; r[0], r[-1] = a, b; out += r if not out else r[1:]
    return np.array(out)
def even(p, step):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(2, int(s[-1] / step)); t = np.linspace(0, s[-1], n + 1); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def smooth(p, w, closed=False, step=8):
    p = even(p, step); k = max(1, int(w / step)); mode = 'wrap' if closed else 'nearest'; q = p[:-1] if closed else p
    if not closed: # keep the ends where they are
        a, b = q[0] * 2 - q[1:k * 3][::-1], q[-1] * 2 - q[-k * 3:-1][::-1]; r = np.r_[a, q, b]; r = nd.gaussian_filter1d(r, k, axis=0); q = r[len(a):len(a) + len(q)]
    else: q = nd.gaussian_filter1d(q, k, axis=0, mode='wrap')
    return q
def side(p, o):
    """the same course moved o metres to starboard"""
    d = np.gradient(p, axis=0); d = nd.gaussian_filter1d(d, 3, axis=0, mode='nearest'); d /= np.hypot(*d.T)[:, None]; return p + np.c_[-d[:, 1], d[:, 0]] * o
def there_and_back(p, o, w):
    a = side(p, o); b = side(p[::-1], o); return smooth(np.r_[a, b, a[:1]], w, True)
def check(n, p, L, B, closed=True):
    m = len(p); bad = 0; worst = 1e9; st = np.hypot(*(p[1] - p[0])); k = max(1, int(L * .3 / st))
    for i in range(m):
        a, b = (p[(i - k) % m], p[(i + k) % m]) if closed else (p[max(0, i - k)], p[min(m - 1, i + k)]); d = b - a; d = d / (np.hypot(*d) or 1); c = (a + b) / 2; w = 1e9
        for u in np.arange(-L / 2, L / 2 + 1, 6): q = c + d * u; w = min(w, clr[min(NZ - 1, max(0, int((q[1] - Z0) / Q))), min(NX - 1, max(0, int((q[0] - X0) / Q)))])
        bad += w < B / 2; (w < B / 2 and bad < 4 and print('  ', n, 'at', c.round()));  worst = min(worst, w)
    print(f'{n:14s} points {m:5d} length {int(np.hypot(*np.diff(p, axis=0).T).sum()):6d} m  hull {L}x{B}  closest {worst:5.1f}  touching {bad}'); return bad
gl = lambda z, x, y: (x + ZONES[z][1], y + ZONES[z][2]); R = {}
def put(n, p, L, B, closed, **k): b = check(n, p, L, B, closed); q = even(np.r_[p, p[:1]] if closed else p, k.pop('step', 20)); q = q[:-1] if closed else q; R[n] = dict(p=[round(float(v), 1) for v in q.ravel()], c=int(closed), **k); return b
W1 = (300, 1980)
def j_grand():
    a = path([(150, 2300), W1, gl('z7', 600, 1780), gl('z1', 700, 1040), gl('z1', 1500, 1330), gl('z2', 1420, 700), gl('z3', 1750, 1450), gl('z4', 2100, 700), gl('z4', 1000, 850), gl('z6', 900, 700), (3000, 9050)], 38, 150); b = path([(3000, 9050), (1700, 7600), (900, 5200), (150, 2300)], 100, 500)
    return put('grand', smooth(np.r_[a, b[1:]], 60, True), 118, 19, True)
def j_big(): return put('big', there_and_back(smooth(path([(2300, 9050), gl('z6', 900, 700), gl('z4', 900, 850), gl('z4', 2050, 760), gl('z3', 2650, 2560)], 60, 200), 90), 38, 60), 230, 34, True)
def j_fish(): return put('fish', there_and_back(smooth(path([gl('z3', 2250, 1400), gl('z3', 2050, 1700), gl('z4', 1900, 760), gl('z4', 900, 850), gl('z6', 700, 700), (2900, 9000)], 12, 90), 40), 8, 30), 34, 8, True)
def j_fish1(): return put('fish1', there_and_back(smooth(path([gl('z2', 1750, 1500), gl('z2', 1850, 1200), gl('z1', 2100, 1500), gl('z1', 700, 1040), gl('z7', 500, 1790), (100, 2150)], 14, 90), 40), 9, 30), 26, 7, True)
def j_tour(): return put('tour', smooth(path([gl('z1', 2960, 1030), gl('z1', 2840, 960), gl('z1', 2900, 1330), gl('z1', 1400, 1010), gl('z1', 760, 1060), gl('z1', 1100, 1300), gl('z2', 1050, 330), gl('z2', 1500, 1000), gl('z1', 2350, 1560), gl('z1', 3300, 2020), gl('z1', 2960, 1420), gl('z1', 2960, 1030)], 16, 70), 26, True), 44, 11, True)
def j_tug(): return put('tug', there_and_back(smooth(path([gl('z4', 2600, 900), gl('z4', 1900, 760), gl('z3', 1500, 1300), gl('z2', 1450, 800)], 26, 80), 40), 14, 30), 28, 9, True)
def ferry(n, P, need, L, B, want=60, q=4, w=20): return lambda: put(n, smooth(path(P, need, want, q), w, False, 4), L, B, False, step=10)
JOBS = [j_grand, j_big, j_fish, j_fish1, j_tour, j_tug, ferry('f_gushan', [gl('z1', 762, 768), gl('z1', 757, 1366)], 12, 30, 10), ferry('f_kw2', [gl('z1', 1470, 890), gl('z1', 1150, 1050), gl('z1', 822, 1306)], 12, 26, 8), ferry('f_qianzhen', [gl('z2', 3500, 1948), gl('z3', 1500, 760), gl('z3', 946, 975)], 12, 30, 9, 60, 8), ferry('f_hongmao', [gl('z1', 3490, 1985), gl('z1', 3000, 2150), gl('z4', 1912, 880)], 14, 28, 8, 80, 8), ferry('love', [gl('z1', 2816, 226), gl('z1', 2850, 800)], 8, 14, 4, 30)]
def run(k):
    try: b = JOBS[k](); return R, b
    except SystemExit as e: print(k, e); return {}, 1
import multiprocessing as mp, sys
bad = 0
with mp.get_context('fork').Pool(4) as pool:
    for r_, b in pool.imap(run, range(len(JOBS)), 1): R.update(r_); bad += b
# the light rail: both tracks joined to one ring, with the stops along it
T = {z: [np.array(t).reshape(-1, 2) + ZONES[z][1:3] for t in json.load(open(f'{OUT}/{z}-extra.json'))[0]['port']['tram']] for z in ('z1', 'z2')}; ALL = T['z1'] + T['z2']
one, two = (np.concatenate([ALL[k] for k in o]) for o in ((0, 2, 5, 6, 8, 10), (11, 9, 7, 4, 3, 1)))      # in the order the line runs
ring = smooth(np.r_[one, two, one[:1]], 7, True, 3); st_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[ring, ring[:1]], axis=0).T))]; STOP = [('壽山公園', 'z1', 1640, 60), ('哈瑪星', 'z1', 1375, 548), ('駁二蓬萊', 'z1', 1798, 674), ('駁二大義', 'z1', 2236, 892), ('真愛碼頭', 'z1', 2774, 802), ('光榮碼頭', 'z1', 3155, 1093), ('旅運中心', 'z1', 3175, 1652), ('高雄展覽館', 'z1', 3655, 1822), ('軟體園區', 'z1', 3942, 2311), ('經貿園區', 'z2', 3170, 425), ('夢時代', 'z2', 3403, 1078)]; st = []
for n, z, x, y in STOP:
    p = np.array(gl(z, x, y)); d = np.hypot(*(ring - p).T); half = st_[len(ring)] / 2; k1 = np.argmin(np.where(st_[:-1] < half, d, 1e9)); k2 = np.argmin(np.where(st_[:-1] >= half, d, 1e9))
    for k in (k1, k2): st.append([round(float(st_[k]), 1), n, round(float(d[k]), 1)])
print('stops', sorted(st)); R['tram'] = dict(p=[round(float(v), 1) for v in ring[::2].ravel()], c=1, st=[q[:2] for q in sorted(st)])
# who sails where: everything repeats after TT seconds, so the phases can be chosen once such that no two hulls ever meet
TT = 5312; CB = [[u, 1, 3 + i % 3] for i, u in enumerate((-42, -27, -13, 1))]
SHIPS = [dict(n='進出港貨櫃輪', k='cont', r='big', T=TT / 2, L=230, B=34, d=13, c='#27506b', bays=[[u, 12, 3 + i % 3] for i, u in enumerate((-92, -78, -64, -36, -22, -8, 6, 20, 34, 72, 86))]),
  dict(n='貨櫃船', k='cont', r='grand', T=TT, L=118, B=19, d=11, c='#8a3a34', bays=[[u, 6, 2 + i % 3] for i, u in enumerate((-44, -30, -8, 6, 34))]), dict(n='散裝船', k='bulk', r='grand', T=TT, L=112, B=18, d=11, c='#6f7c84'), dict(n='油輪', k='tank', r='grand', T=TT, L=110, B=18, d=10, c='#2f6b4c'), dict(n='澎湖輪', k='ferry', r='grand', T=TT, L=116, B=19, d=11, c='#f0f2f2'),
  dict(n='拖船', k='tug', r='tug', T=TT / 2, L=28, B=9, d=8, c='#1d5a78'), dict(n='拖船', k='tug', r='tug', T=TT / 2, L=28, B=9, d=8, c='#1d5a78'), dict(n='漁船', k='work', r='fish', T=TT / 2, L=34, B=8, d=7.8, c='#dfe3e4'), dict(n='漁船', k='work', r='fish', T=TT / 2, L=30, B=7.4, d=7.6, c='#dfe3e4'), dict(n='漁船', k='work', r='fish1', T=TT / 2, L=26, B=7, d=7.6, c='#dfe3e4'), dict(n='漁船', k='work', r='fish1', T=TT / 2, L=24, B=6.6, d=7.5, c='#dfe3e4'),
  dict(n='港區觀光船', k='kfer', r='tour', T=TT / 3, L=40, B=10, d=8.2, c='#d9685a', ride='tour'), dict(n='港區觀光船', k='kfer', r='tour', T=TT / 3, L=40, B=10, d=8.2, c='#2f9a78', ride='tour'),
  dict(n='鼓山—旗津渡輪', k='kfer', r='f_gushan', T=TT / 16, dw=42, L=30, B=10, d=8.2, c='#1f7fae', lat=13, ride='f_gushan'), dict(n='鼓山—旗津渡輪', k='kfer', r='f_gushan', T=TT / 16, dw=42, L=30, B=10, d=8.2, c='#2f9a78', lat=13, ride='f_gushan'), dict(n='棧貳庫—旗津渡輪', k='kfer', r='f_kw2', T=TT / 10, dw=90, L=26, B=8, d=7.9, c='#e2a52b', lat=6, ride='f_kw2'),
  dict(n='前鎮—中洲渡輪', k='kfer', r='f_qianzhen', T=TT / 6, dw=80, L=30, B=9, d=8.2, c='#1f7fae', ride='f_qianzhen'), dict(n='新光碼頭—紅毛港文化渡輪', k='kfer', r='f_hongmao', T=TT / 2, dw=120, L=28, B=8, d=8, c='#8a5fb0', ride='f_hongmao'), dict(n='愛之船', k='solar', r='love', T=TT / 10, dw=45, L=14, B=4, d=7, c='#ffffff', lat=5, ride='love'), dict(n='愛之船', k='solar', r='love', T=TT / 10, dw=45, L=14, B=4, d=7, c='#ffffff', lat=5, ride='love')]
def ease(u): e = .1; v = 1 / (1 - e); return np.where(u < e, v * u * u / (2 * e), np.where(u > 1 - e, 1 - v * (1 - u) ** 2 / (2 * e), v * (u - e / 2)))
def track(m, ph, t):
    r = R[m['r']]; p = np.array(r['p']).reshape(-1, 2); p = np.r_[p, p[:1]] if r['c'] else p; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = (t / m['T'] + ph) % 1; at = lambda q: np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]
    if r['c']: q = u * s[-1]; h = m['L'] * .3; a, b = at((q - h) % s[-1]), at((q + h) % s[-1])
    else: w = m['dw'] / m['T']; g = .5 - w; f = np.where(u < w, 0, np.where(u < .5, ease((u - w) / g), np.where(u < .5 + w, 1, 1 - ease((u - .5 - w) / g)))); q = f * s[-1]; h = m['L'] * .3; a, b = at(np.clip(q - h, 0, s[-1])), at(np.clip(q + h, 0, s[-1]))
    d = b - a; d /= np.hypot(*d.T)[:, None] + 1e-9; c = (a + b) / 2
    if not r['c']: o = m.get('lat', 0) * np.sin(np.pi * f) * np.where(u < .5, 1, -1); c = c + np.c_[-d[:, 1] * o, d[:, 0] * o]      # ferries keep to starboard and pass one another
    return c, d
t_ = np.arange(0, TT, 4.); PH = np.array([(i * .377) % 1 for i in range(len(SHIPS))]); hullp = lambda m, ph: (lambda c, d, o: c[:, None] + d[:, None] * o[None, :, None])(*track(m, ph, t_), np.linspace(-m['L'] / 2, m['L'] / 2, int(m['L'] / 12) + 2)); H_ = [hullp(m, p).astype('f4') for m, p in zip(SHIPS, PH)]
def clash(i, hp):
    n = 0
    for j, q in enumerate(H_):
        if j == i: continue
        need = (SHIPS[i]['B'] + SHIPS[j]['B']) / 2 + min(9, SHIPS[i]['B'], SHIPS[j]['B']); far_ = np.hypot(*(hp.mean(1) - q.mean(1)).T) < (SHIPS[i]['L'] + SHIPS[j]['L']) / 2 + need
        if far_.any(): d = hp[far_][:, :, None] - q[far_][:, None]; n += int((np.hypot(d[..., 0], d[..., 1]).min((1, 2)) < need).sum())
    return n
for it in range(4):
    c = [clash(i, H_[i]) for i in range(len(SHIPS))]; print('meeting seconds x4 before pass', it, sum(c) // 2)
    if not sum(c): break
    for i in np.argsort(c)[::-1]:
        if not clash(i, H_[i]): continue
        best = min(((clash(i, (h_ := hullp(SHIPS[i], ph).astype('f4'))), ph) for ph in np.arange(0, 1, 1 / 48)), key=lambda q: q[0]); PH[i] = best[1]; H_[i] = hullp(SHIPS[i], best[1]).astype('f4')
print({SHIPS[i]['n'] + str(i): clash(i, H_[i]) for i in range(len(SHIPS)) if clash(i, H_[i])}); R['ships'] = [dict(m, ph=round(float(p), 4), T=round(m['T'], 3)) for m, p in zip(SHIPS, PH)]
json.dump(R, open(f'{OUT}/routes.json', 'w'), separators=(',', ':')); print('bad', bad, os.path.getsize(f'{OUT}/routes.json'))
from PIL import Image, ImageDraw
im = Image.fromarray(np.where(free[..., None], [40, 70, 95], [150, 150, 150]).astype('u1')); d = ImageDraw.Draw(im)
for i, (n, r) in enumerate((n, r) for n, r in R.items() if n != 'ships'): q = [((x - X0) / Q, (z - Z0) / Q) for x, z in zip(r['p'][::2], r['p'][1::2])]; d.line(q + q[:1] * r['c'], fill=[(255, 220, 60), (255, 90, 70), (120, 255, 120), (255, 160, 255), (120, 220, 255)][i % 5], width=3)
im.resize((NX // 3, NZ // 3)).save(f'{G_}/routes.png')
