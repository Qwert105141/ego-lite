"""Road network: polygons, levels, graph, markings. Everything in window metres."""
from common import *
import heapq, math
WD = {'trunk': 8.5, 'motorway': 8, 'primary': 10, 'secondary': 9.5, 'tertiary': 9.5, 'residential': 6.6, 'cycleway': 2.4, 'living_street': 6, 'unclassified': 7, 'service': 4.6, 'unknown': 4, 'track': 3.6, 'footway': 2, 'pedestrian': 4, 'path': 1.6, 'steps': 2}
SUB = {'alley': 3.4, 'driveway': 3.6, 'parking_aisle': 5.4, 'sidewalk': 2, 'crosswalk': 3, 'link': 6}
FOOT = {'cycleway', 'footway', 'path', 'steps', 'pedestrian'}

DECKH = 7  # clear storey under a viaduct, metres
def oneway(r):
    for q in r['access_restrictions'] or []:
        w = q.get('when') or {}
        if q.get('access_type') == 'denied' and w.get('heading') and not w.get('using') and not w.get('mode') and not w.get('vehicle') and not w.get('during'): return 1 if w['heading'] == 'backward' else -1
    return 0
def level(r, t):
    for q in r['level_rules'] or []:
        b = q['between'] or [0, 1]
        if b[0] - 1e-6 <= t <= b[1] + 1e-6: return q['value'] or 0
    return 0
def seg_(i, name, c, w, pts, lv, ids=None):
    g = LineString(pts); L = g.length; acc = 0.; P = []
    for k, p in enumerate(pts):
        if k: acc += math.dist(pts[k - 1], p)
        P.append((acc / L, ids[k] if ids else None, (float(p[0]), float(p[1]))))
    return dict(r=dict(id=f'n{i}', **{'class': c}), id=f'n{i}', name=name, c=c, s=None, w=w, ow=0, pts=P, lv=list(lv), foot=c in FOOT, g=g, rb=False)
def base_roads():
    """the streets of the invented naval base in z8"""
    from navy_plan import NODES as N, STREETS
    o = []
    for i, (name, c, w, ids, lv) in enumerate(STREETS): o.append(seg_(i, name, c, w, [N[k] for k in ids], lv or [0] * (len(ids) - 1), [f'k{k}' for k in ids]))
    return o
def network():
    segs = []
    if ZID == 'z8': return base_roads()
    for r in load('segment'):
        if r['subtype'] != 'road' or r['g'].geom_type != 'LineString': continue
        if any(q['values'] and 'is_abandoned' in q['values'] for q in (r['road_flags'] or [])): continue
        g = r['g']; c, s = r['class'], r['subclass']; ow = oneway(r); w = SUB.get(s) or WD.get(c, 4)
        if s == 'link' and c in ('primary', 'motorway', 'trunk'): w = 6.5
        if c in ('primary', 'secondary', 'trunk') and not ow: w = 14
        if c in ('tertiary',) and ow: w = 7.5
        if c in ('residential', 'unclassified') and ow: w = 5.6
        # split at connectors, keep shape points
        L = g.length; cut = sorted({(max(0, min(1, q['at'])), q['connector_id']) for q in r['connectors']})
        P = [(shapely.line_locate_point(g, Point(p)) / L, None, p) for p in g.simplify(.35).coords]; P = [p for p in P if all(abs(p[0] - t) * L > .4 for t, _ in cut)]
        pts = sorted(P + [(t, i, (g.interpolate(t, normalized=True).x, g.interpolate(t, normalized=True).y)) for t, i in cut], key=lambda p: p[0])
        rb = False
        lv = [0 if rb else level(r, (a[0] + b[0]) / 2) for a, b in zip(pts[:-1], pts[1:])]
        segs.append(dict(r=r, id=r['id'], name=r['name'], c=c, s=s, w=w, ow=ow, pts=pts, lv=lv, foot=c in FOOT, g=g, rb=rb))
    if ZID == 'z6':       # the invented sea bridge from the naval base lands on the nearest real junction
        from navy_plan import BRIDGE
        a, b = BRIDGE; k, e = min(((p[1], p[2]) for q in segs if not q['foot'] for p in q['pts'] if p[1]), key=lambda t: math.dist(t[1], b)); d = (e[0] - a[0], e[1] - a[1]); m = [(a[0] + d[0] * t, a[1] + d[1] * t) for t in (0, .25, .5, .75)]
        segs.append(seg_('bridge', '鐵錨大橋', 'primary', 14, m + [e], [2] * 4, ['bw', None, None, None, k]))
    return segs
def crop(g): return g.intersection(box(-20, -20, W + 20, D + 20))
