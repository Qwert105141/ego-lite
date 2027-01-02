"""Ball courts: every pitch the map tags with a sport, divided into courts of their real size. Writes courts.pkl (type, name, middle, turn, length, width, paving)."""
from common import *
from play import *
import math, collections
SZ = dict(basketball=('bk', '籃球場', 28, 15, 3.2, 2.4), tennis=('tn', '網球場', 23.77, 10.97, 6, 4), volleyball=('vb', '排球場', 18, 9, 4, 3), badminton=('bd', '羽球場', 13.4, 6.1, 2.4, 1.6), soccer=('fb', '足球場', 100, 64, 8, 6), table_tennis=('tt', '桌球桌', 2.74, 1.525, 3, 3))
OLD = [('bk', f'大義國中籃球場 {i + 1}', x, z, math.radians(39), 28, 15, 'court_blue' if i % 2 else 'court_green') for i, (x, z) in enumerate(((3970.6, 1922.7), (3994, 1941.7), (4017.4, 1960.6)))] + [
 ('vb', '大義國中排球場', 4043.7, 1980.7, math.radians(37), 18, 9, 'court_blue'), ('bk', '海青工商籃球場', 3247, 2007, math.radians(90), 28, 15, 'court_green'), ('bk', '永清國小籃球場', 3431.4, 1981.8, math.radians(53.6), 26, 14, 'court_blue'),
 ('tn', '中正堂網球場', 2768.9, 1088, math.radians(-24), 23.77, 10.97, 'court_green'), ('bd', '左營大路羽球場', 3519, 1617.4, 0, 13.4, 6.1, 'court_green'), ('fb', '勝利路足球場', 4178.8, 1746.6, math.radians(-49.1), 88, 48, 'turf_a')]
CT = []; used = []
def add(t, n, x, z, a, L, Wd, col):
    c, s = math.cos(a), math.sin(a); p = Polygon([(x + u * c - v * s, z + u * s + v * c) for u, v in ((-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2))])
    if any(p.intersects(q) for q in used) or not PLAY.contains(p) or COAST.intersects(p): return
    used.append(p); CT.append((t, n, float(x), float(z), float(a), float(L), float(Wd), col))
sch = [(r['g'], r['name']) for r in load('land_use') if r['class'] in ('school', 'university', 'park') and r['name']]
for t, n, x, z, a, L, w_, c in OLD: add(t, n, x + OX, z + OZ, a, L, w_, c)
cnt = collections.Counter()
for r in sorted((r for r in load('land_use') if r['class'] == 'pitch'), key=lambda r: r['g'].centroid.coords[0]):
    tag = dict(r.get('source_tags') or []).get('sport') or ''; tag = tag.split(';')[0]
    if tag not in SZ or r['g'].area < 20: continue
    t, lab, L, w_, ml, mw = SZ[tag]; R_ = np.array(r['g'].minimum_rotated_rectangle.exterior.coords)[:4]; u, v = R_[1] - R_[0], R_[3] - R_[0]; a_, b_ = np.hypot(*u), np.hypot(*v); best = None
    for A, B, lu_, lv_ in ((u / a_, v / b_, a_, b_), (v / b_, u / a_, b_, a_)):
        n, m = max(1, int((lu_ + 2) // (L + ml * .6))), max(1, int((lv_ + 2) // (w_ + mw * .6))); k = min(1, (lu_ - .8) / L, (lv_ - .8) / w_)
        if best is None or n * m * k ** 3 > best[0]: best = (n * m * k ** 3, A, B, lu_, lv_, n, m, k)
    _, A, B, lu_, lv_, n, m, k = best
    if k < .55: continue
    at = next((nm for g, nm in sch if g.contains(r['g'].centroid)), ''); at = at.replace('高雄市', '').replace('立', '') if at else ''; nm = (at + lab) if at and len(at) < 12 else (r['name'] if r['name'] and 'X' not in r['name'] and '軍' not in r['name'] else lab); cnt[nm] += 1; i = 0
    for p in range(n):
        for q in range(m):
            c = R_[0] + (u / a_ if A is not None and np.allclose(A, u / a_) else v / b_) * lu_ * (p + .5) / n + B * lv_ * (q + .5) / m; i += 1
            if r['g'].contains(Point(c)): add(t, nm + (f' {i}' if n * m > 1 else ''), *c, math.atan2(A[1], A[0]), L * k, w_ * k, 'turf_a' if t == 'fb' else ('court_blue', 'court_green')[int(c[0] + c[1]) % 2])
pickle.dump(CT, open(f'{GEO}/courts.pkl', 'wb')); print('courts', len(CT), collections.Counter(c[0] for c in CT))
