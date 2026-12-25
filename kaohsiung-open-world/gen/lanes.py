# ================================================================ buildings against lanes
# The national map traces roofs, OpenStreetMap traces lanes; where both claim the same strip one of them has to give.
# eaves over an alley       -> the house is trimmed to the edge of the lane
# a lane drawn inside a hall -> the hall stays, the lane is closed to traffic (OFFE)
# an underground arcade under a wide road (no floors, unnamed) -> not a building at all
from shapely.strtree import STRtree as _T
OFFE = set(); _own = lambda b: b['n'] in SPEC or any(t.contains(b['p'].centroid) for t in SKIP); _tr = _T([b['p'] for b in B]); _in = collections.defaultdict(float); _hit = []; _wide = collections.defaultdict(float); _all = collections.defaultdict(float)
for k, p in enumerate(K['pieces']):
    s = p['s']
    if s['foot'] or p['lv'] != 0 or k in K['elset'] or k in K['cov'] or s['s'] == 'parking_aisle': continue
    for i in _tr.query(p['ln'].buffer(s['w'] / 2 + .4)):
        L_ = p['ln'].intersection(B[i]['p']).length; _hit.append((k, int(i), L_, s['w'], p['l'])); _in[i] += L_ if s['w'] < 7 else 0; _wide[i] += L_ * s['w'] if s['w'] >= 7 else 0; _all[i] += L_ * s['w']
_cut = collections.defaultdict(list)
_arc = {i for i in _all if B[i]['src'] == 'osm' and B[i]['est'] and not B[i]['n'] and B[i]['a'] > 1000 and _all[i] > .25 * B[i]['a']}
for k, i, L_, w_, l_ in _hit:
    b = B[i]
    if i in _arc: continue
    if _own(b) or (b['n'] or b['f'] >= 8) and L_ > 2 and w_ < 9:
        if L_ > 2: OFFE.add(k)
    elif w_ < 9 and b['a'] > 250 and _in[i] > 10 and L_ > .35 * l_ or w_ < 9 and _wide[i] and b['a'] > 1500 and L_ > .35 * l_: OFFE.add(k)
for k, i, L_, w_, l_ in _hit:
    if k not in OFFE and i not in _arc and not _own(B[i]): _cut[i].append(k)
_B, _n = [], [0, 0, 0]
for i, b in enumerate(B):
    if i in _arc: _n[0] += 1; continue
    if i not in _cut: _B.append(b); continue
    q = b['p'].difference(unary_union([K['pieces'][k]['ln'].buffer(K['pieces'][k]['s']['w'] / 2 + .4) for k in _cut[i]])).buffer(-.7, join_style='mitre').buffer(.7, join_style='mitre'); r = [t for t in polys(q) if t.area >= 11]
    if not r: _n[1] += 1; continue
    _n[2] += 1; _B += [{**b, 'p': t.simplify(.3), 'a': t.area} for t in r]
say('lanes: arcades dropped', _n[0], 'swallowed', _n[1], 'trimmed', _n[2], 'lanes closed', len(OFFE)); B = _B
