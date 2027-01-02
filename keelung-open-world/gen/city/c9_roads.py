"""The road network of the whole city for the traffic, the routes, the name plates and the map -> web/roads.json.

Inside the harbour basin the graph made with it stays as it was; outside it comes from the traced centre lines, with the height of bridges, flyovers and tunnels; the two are joined where a road crosses the line."""
import collections, json, re
from src import *
from reuse import GEN
WEB = os.path.join(os.path.dirname(GEN), 'web'); N = pickle.load(open(f'{CD}/arr/net.pkl', 'rb')); S = N['segs']; X, h = N['nodes'], N['h']; W, D = 2176, 3456; h0 = json.load(open(f'{CD}/arr/harbour_base.json'))['roads']
CLS = {'motorway': 4, 'trunk': 0, 'primary': 0, 'secondary': 0, 'tertiary': 1}; inh = lambda p: 0 < p[0] < W and 0 < p[1] < D
# level of a piece: what its fine segments were built as
md = collections.defaultdict(int)
for p, m in zip(N['PC'], N['mode']): md[int(p)] = max(md[int(p)], int(m) if m in (2, 4) else 0)
E_ = []
for k, (a, b, l, lv, s) in enumerate(N['pieces']):
    q = S[s]
    if q['foot'] or q['rail'] or a == b or inh(X[a]) and inh(X[b]): continue
    c = 3 if q['s'] == 'parking_aisle' else CLS.get(q['c'], 2); w = round(float(q.get('w') or 5), 1); o = int(q['ow'] != 0)
    if q['s'] in ('link',) or c == 4 and w < 8: c = 4 if c == 4 else c
    E_.append([b, a, w, o, c, q['name'], md[k]] if q['ow'] and q['ow'] < 0 else [a, b, w, o, c, q['name'], md[k]])
# leave out the nodes in the middle of a straight run
at = collections.defaultdict(list)
for i, e in enumerate(E_): at[e[0]].append(i); at[e[1]].append(i)
dead = set(); same = lambda p, q: p[2:7] == q[2:7]; U = lambda a, b: (X[b] - X[a]) / (np.hypot(*(X[b] - X[a])) + 1e-9)
for n in list(at):
    L = [i for i in at[n] if i not in dead]
    if len(L) != 2 or inh(X[n]): continue
    p, q = E_[L[0]], E_[L[1]]
    if not same(p, q) or p[1] != n and q[1] != n: continue
    if p[1] != n: p, q, L = q, p, L[::-1]
    if q[0] != n:
        if q[3]: continue
        q = [q[1], q[0], *q[2:]]
    if p[0] == q[1] or np.dot(U(p[0], n), U(n, q[1])) < .9976 or np.hypot(*(X[q[1]] - X[p[0]])) > (40 if p[6] else 70): continue
    E_.append([p[0], q[1], *p[2:]]); dead |= set(L); j = len(E_) - 1; at[p[0]].append(j); at[q[1]].append(j)
E_ = [e for i, e in enumerate(E_) if i not in dead]
# together with the harbour
V = [list(p) for p in h0['n']]; Y = {}; ix = {}; T = shapely.STRtree([Point(p) for p in V]); deg = collections.Counter(i for e in h0['e'] for i in e[:2]); joined = 0
def node(i):
    global joined
    if i in ix: return ix[i]
    p = X[i]
    if -9 < p[0] < W + 9 and -9 < p[1] < D + 9:
        q = T.query(Point(p), 'dwithin', 14); q = [int(k) for k in q if deg[int(k)]]
        if q: k = min(q, key=lambda k: np.hypot(*(np.array(V[k]) - p))); ix[i] = k; joined += 1; return k
    ix[i] = len(V); V.append([round(float(p[0]), 1), round(float(p[1]), 1)]); return ix[i]
names = []; nid = {}
def nm(t):
    if not t or not re.search('[路街巷弄段橋道隧道]$', t) or len(t) > 14: return -1
    return nid.setdefault(t, len(names)) if t in nid else (names.append(t), nid.setdefault(t, len(names) - 1))[1]
old = json.load(open(f'{CD}/arr/streets_old.json')) if os.path.exists(f'{CD}/arr/streets_old.json') else json.load(open(f'{GEN}/harbour/streets.json')); json.dump(old, open(f'{CD}/arr/streets_old.json', 'w'), ensure_ascii=False)
for t in old['n']: names.append(t); nid[t] = len(names) - 1
e0 = [[a, b, round(w, 1), o, c, ok, -1] for a, b, w, o, c, ok in h0['e']]; e1 = []
for a, b, w, o, c, n, m in E_:
    i, j = node(a), node(b)
    if i == j: continue
    e1.append([i, j, w, o, c, 1, nm(n)])
    if m:
        for g, k in ((a, i), (b, j)): Y[k] = round(float(h[g]) - 2.3 + 8, 1)
EE = e0 + e1; v = np.round(np.array(V) * 2).astype(int); dv = np.diff(v, axis=0, prepend=[[0, 0]]).ravel().tolist(); e = np.array([[a, b - a, round(w * 2), o | c << 1 | ok << 4, n] for a, b, w, o, c, ok, n in EE]); e[:, 0] = np.diff(e[:, 0], prepend=0)
json.dump(dict(src=old['src'], names=names, n=dv, e=e.ravel().tolist(), y=[x for k in sorted(Y) for x in (k, Y[k])], s=old['s']), open(f'{WEB}/roads.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(V), 'nodes', len(EE), 'edges', joined, 'joined', len(names), 'names', len(Y), 'heights', os.path.getsize(f'{WEB}/roads.json') >> 10, 'KB', collections.Counter(x[4] for x in e1))
