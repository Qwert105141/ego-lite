"""The running lines of the railway as routes with heights and stops, for the trains -> the key `r` of web/roads.json. Run after c9_roads.py."""
import heapq, json
from src import *
from reuse import GEN
WEB = os.path.join(os.path.dirname(GEN), 'web'); N = pickle.load(open(f'{CD}/arr/net.pkl', 'rb')); S = N['segs']; X, h = N['X'], N['h']
ok = N['rail'] & ~np.isin(N['sg'], [i for i, s in enumerate(S) if s['name'] and '捷運' in s['name']]); A, B, L = N['A'][ok], N['B'][ok], N['L'][ok]; md = N['mode'][ok]; adj = {}
for k, (a, b, l) in enumerate(zip(A.tolist(), B.tolist(), L.tolist())): adj.setdefault(a, []).append((b, l, k)); adj.setdefault(b, []).append((a, l, k))
ids = np.array(list(adj)); T = shapely.STRtree(shapely.points(X[ids]))
ends = {}      # dead ends that face each other across a gap of the map are joined
for a in [a for a in adj if len(adj[a]) == 1]: ends[a] = 1
E_ = np.array(list(ends)); TE = shapely.STRtree(shapely.points(X[E_]))
for a in E_.tolist():
    for j in TE.query(Point(X[a]), 'dwithin', 12).tolist():
        b = int(E_[j])
        if b != a and not any(q[0] == b for q in adj[a]): l = float(np.hypot(*(X[a] - X[b]))); adj[a].append((b, l, -1)); adj[b].append((a, l, -1))
def near(x, z, r=60): c = T.query(Point(x, z), 'dwithin', r); return sorted((ids[c]).tolist(), key=lambda a: np.hypot(*(X[a] - [x, z])))
def path(s, t, used):
    """shortest way that does not turn back on itself and keeps off the track already taken"""
    Q = [(0, 0, n, -1, None) for n in s]; done = {}; t = set(t); heapq.heapify(Q); c = 0
    while Q:
        d, _, n, p, pr = heapq.heappop(Q)
        if (n, p) in done: continue
        done[n, p] = pr
        if n in t:
            out = [n]; k = (n, p)
            while done[k] is not None: k = done[k]; out.append(k[0])
            return out[::-1]
        for b, l, k in adj[n]:
            if p >= 0:
                u, v = X[n] - X[p], X[b] - X[n]
                if np.dot(u, v) < .25 * np.hypot(*u) * np.hypot(*v): continue
            if (b, n) not in done: c += 1; heapq.heappush(Q, (d + l * (4 if b in used else 1), c, b, n, (n, p)))
    return None
if __name__ == '__main__':
    import collections
    st = {'基隆': (265, 2876), '三坑': (554, 4074), '八堵': (-765, 5594), '七堵': (-2291, 7304), '百福': (-4214, 8953), '暖暖': (416, 6290), '海科館': (6392, 2392), '八斗子': (6685, 2627)}
    for n, p in st.items(): print(n, len(near(*p)), len(near(*p, 150)))
    xy = X[ids]; print('rails span', xy.min(0), xy.max(0)); w = [a for a in ids.tolist() if len(adj[a]) == 1]; print('open ends', len(w), [tuple(np.round(X[a]).astype(int).tolist()) for a in w if X[a][0] < -5200 or X[a][0] > 2000 or X[a][1] < 3600 or X[a][1] > 9300][:40])
    HB = box(0, 0, 2176, 3456); R = [('縱貫線', (330, 2768), (-5773, 8410)), ('宜蘭線', (2227, 6206), (-5773, 8410)), ('深澳線', (6229, 3978), (6778, 2669))]; out = []; used = set()
    for name, p, q in R:
        for back in (0, 1) if name != '深澳線' else (0,):
            a, b = (q, p) if back else (p, q); W = path(near(*a, 60)[:60], near(*b, 60)[:60], used)
            if W is None: print(name, back, 'no way'); continue
            P = X[W]; k = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .05]; W = np.array(W)[k]; P = X[W]; H = h[W]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s[-1], int(s[-1] / 10) + 1); G = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]; hh = np.interp(u, s, H); w = np.hanning(9); hh = np.convolve(np.pad(hh, 4, 'edge'), w / w.sum(), 'valid')
            used |= set(W.tolist()); y = hh + 8; d = np.array([HB.distance(Point(t)) for t in G]); k = np.clip(1 - d / 60, 0, 1); y = y * (1 - k) + np.where(k > 0, 8.0, 0) * k      # inside the harbour map the tracks lie at the height of the quay
            if name == '縱貫線': c = float(LineString(G).project(Point(st['基隆']))); m = (u > c + 120) if not back else (u < c - 120); G, y = G[m], y[m]; s = s - 0      # the terminus: the line ends at its platforms
            LG = LineString(G); ps = []; G_ = LG
            for n, c in st.items():
                d = G_.distance(Point(c))
                if d < (190 if n == '基隆' else 90): ps.append([round(float(G_.project(Point(c))), 1), n])
            ps.sort(); print(name, back, round(LG.length), 'm', ps, 'grade', round(float(np.abs(np.diff(hh)).max() / 10), 3)); out.append(dict(n=name, k=back, d=10, p=np.round(np.c_[G, y] * 10).astype(int), s=ps, L=round(float(LG.length), 1), a=int(ps[0][0] < 130), b=int(ps[-1][0] > LG.length - 130), solo=int(name == '深澳線')))
    for r in out: r['p'] = np.diff(r['p'], axis=0, prepend=0).ravel().tolist(); r['d'] = r['L'] / (len(r['p']) // 3 - 1)
    J = json.load(open(f'{WEB}/roads.json')); J['r'] = out; json.dump(J, open(f'{WEB}/roads.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(f'{WEB}/roads.json') >> 10, 'KB')
