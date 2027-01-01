"""Road network: polygons, levels, graph, markings. Everything in window metres."""
from common import *
import heapq
WD = {'trunk': 8.5, 'motorway': 8, 'primary': 9.5, 'secondary': 9, 'tertiary': 9.5, 'residential': 7, 'living_street': 6, 'unclassified': 7, 'service': 4.6, 'unknown': 4, 'track': 3.6, 'footway': 2, 'pedestrian': 4, 'path': 1.6, 'steps': 2}
WD['cycleway'] = 3; SUB = {'alley': 3.4, 'driveway': 3.6, 'parking_aisle': 5.4, 'sidewalk': 2, 'crosswalk': 3, 'link': 6}
FOOT = {'footway', 'path', 'steps', 'pedestrian', 'cycleway'}; GONE = {'大中地下道'}      # the underpass would need a floor below the water table of this world
RIVER_BRIDGE = set()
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
def network():
    segs = []
    for r in load('segment'):
        if r['subtype'] != 'road' or r['g'].geom_type != 'LineString' or r['name'] in GONE: continue
        if r['g'].intersects(MIL) and r['g'].intersection(MIL).length > min(40, .3 * r['g'].length): continue      # nothing inside the base is drawn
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
        rb = r['name'] in RIVER_BRIDGE or '拱橋' in (r['name'] or '')
        lv = [0 if rb else level(r, (a[0] + b[0]) / 2) for a, b in zip(pts[:-1], pts[1:])]
        segs.append(dict(r=r, id=r['id'], name=r['name'], c=c, s=s, w=w, ow=ow, pts=pts, lv=lv, foot=c in FOOT, g=g, rb=rb))
    ends = [(Point(p[2]).distance(Point(LINK[-1])), p[1], p[2]) for q in segs if q['name'] == '介壽路' for p in q['pts'] if p[1]]; d_, i_, e_ = min(ends); print('link joins Jieshou Road at', [round(v) for v in e_], round(d_), flush=True)
    c = [*LINK[:-1], e_]; g = LineString(c); L = g.length; pts = [(shapely.line_locate_point(g, Point(p)) / L, None, p) for p in c]; pts[0] = (0., 'island', c[0]); pts[-1] = (1., i_, c[-1])
    segs.append(dict(r=None, id='link', name='外海平台聯絡道', c='secondary', s=None, w=14, ow=0, pts=pts, lv=[0] * (len(pts) - 1), foot=False, g=g, rb=False))
    return segs
def crop(g): return g.intersection(box(-20, -20, W + 20, D + 20))
