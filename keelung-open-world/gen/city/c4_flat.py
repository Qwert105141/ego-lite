"""The elevation model sees the roofs of very large buildings as ground. Takes those plateaus out of arr/ground4.npy: inside and close around each footprint the ground may not rise above the plane through the ground around it. Once, after c4_build.py."""
from src import *
from scipy import ndimage as nd
QUAY = 2.3
A = f'{CD}/arr/'; raw = A + 'ground4_raw.npy'
if not os.path.exists(raw): np.save(raw, np.load(A + 'ground4.npy'))
G = np.load(raw).astype('f4'); B = pickle.load(open(A + 'build.pkl', 'rb')); X0, Z0 = -11264, -4608; n = 0; out = G.copy(); NT = pickle.load(open(A + 'net.pkl', 'rb')); NT.setdefault('h_raw', NT['h'].copy()); NT['mode'] = NT.setdefault('mode_raw', NT['mode'].copy()).copy(); h = NT['h_raw'].copy(); PT = NT['X']; gr = np.zeros(len(h), bool); up = np.zeros(len(h), bool)
for e in (NT['A'], NT['B']): gr[e[NT['mode'] < 2]] = 1; up[e[NT['mode'] > 1]] = 1
gr &= ~up      # nodes that lie on the ground and carry no bridge or tunnel
for b in B:
    p = b['p']
    if p.area < 2500: continue
    q = p.buffer(60).bounds; i0, j0, i1, j1 = int((q[0] - X0) // 4), int((q[1] - Z0) // 4), int((q[2] - X0) // 4) + 1, int((q[3] - Z0) // 4) + 1
    if i0 < 0 or j0 < 0 or i1 > G.shape[1] or j1 > G.shape[0]: continue
    xx, zz = np.meshgrid(X0 + 4 * np.arange(i0, i1) + 2., Z0 + 4 * np.arange(j0, j1) + 2.); P = shapely.points(xx, zz); d = shapely.distance(P, p); g = G[j0:j1, i0:i1]; ring = (d > 14) & (d < 46); M = np.c_[xx[ring] - q[0], zz[ring] - q[1], np.ones(ring.sum())]; v = g[ring]; w = np.ones(len(v))
    for _ in range(8): c = np.linalg.lstsq(M * w[:, None], v * w, rcond=None)[0]; r = v - M @ c; w = np.where(r > .5, .25, 1.)      # leans on the lower ground, other roofs stand out of it too
    res = np.sort(np.abs(v - M @ c))[:int(len(v) * .7)]; flat = math.hypot(c[0], c[1]) < .07 and res.mean() < 1.0      # only where the land around is level: a school on a hill top stays on its hill
    if not flat and b['k'] not in ('depot', 'tank'): continue
    pl = c[0] * (xx - q[0]) + c[1] * (zz - q[1]) + c[2]; k = np.clip(1 - (d - 6) / 16, 0, 1); t = out[j0:j1, i0:i1]; new = np.maximum(np.minimum(t, pl + .3), t - (b['f'] or 3) * 3.5 - 4); dif = (t - new) * k
    if b['k'] == 'depot' and p.area > 9000: cx, cz = p.centroid.coords[0]; b['base'] = round(float(c[0] * (cx - q[0]) + c[1] * (cz - q[1]) + c[2] - QUAY), 2)
    if dif[d == 0].size and dif[d == 0].mean() > 1.5: n += 1; print(b['k'], b['n'], round(p.area), 'm2, lowered by', round(float(dif[d == 0].mean()), 1)) if n < 40 else None
    if dif[d == 0].size and dif[d == 0].mean() > 1.5: 
        out[j0:j1, i0:i1] = t - dif; k = np.nonzero(gr & (PT[:, 0] > q[0]) & (PT[:, 0] < q[2]) & (PT[:, 1] > q[1]) & (PT[:, 1] < q[3]))[0]      # tracks and roads that were lifted with the roof come down with it
        d = shapely.distance(shapely.points(PT[k]), p); m = np.clip(1 - (d - 8) / 30, 0, 1); z = c[0] * (PT[k, 0] - q[0]) + c[1] * (PT[k, 1] - q[1]) + c[2] - QUAY; h[k] -= np.maximum(h[k] - z - .2, 0) * m
# tracks marked one level up without being a bridge (a whole yard, for the roads that pass under it) lie on the ground, unless a road on the ground crosses below them
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
SG, A_, B_ = NT['segs'], NT['A'], NT['B']; fl = lambda f: np.array([bool(f(t)) for t in SG])[NT['sg']]; mrt = fl(lambda t: t['name'] and '捷運' in t['name']); brd = fl(lambda t: 'is_bridge' in (t.get('fl') or ())); rail = NT['rail'] & ~mrt; lv = NT['lv']; mode = NT['mode']
LN = shapely.linestrings(np.stack([PT[A_], PT[B_]], 1)); TR = shapely.STRtree(LN); hm = (h[A_] + h[B_]) / 2
lay = rail & (lv > 0) & ~brd; e = np.nonzero(lay)[0]; q = TR.query(LN[e], predicate='intersects'); a, b = e[q[0]], q[1]; k = ~NT['rail'][b] & ~NT['foot'][b] & (lv[b] == 0) & (hm[a] - hm[b] > 4.5); ov_ = a[k], b[k]
ups = np.zeros(len(h), bool); ups[A_[lay]] = 1; ups[B_[lay]] = 1; oth = rail & ~lay & (mode > 1); ups[A_[oth]] = 0; ups[B_[oth]] = 0; rn = np.unique(np.r_[A_[rail], B_[rail]]); at = lambda P: nd.map_coordinates(out, ((P[:, 1] - Z0) / 4 - .5, (P[:, 0] - X0) / 4 - .5), order=1, mode='nearest') - QUAY; gr_ = at(PT[rn]); nb = cKDTree(PT[rn]).query_ball_point(PT[ups], 50); h[ups] = [np.percentile(gr_[t], 60) for t in nb]; print('tracks laid on the ground', int(ups.sum()))
for i_, j_ in zip(*ov_):
    for n_ in (A_[i_], B_[i_]): h[n_] = max(h[n_], hm[j_] + 6.3) if ups[n_] else h[n_]
# a railway has no bumps: the height along the tracks is smoothed over about a hundred metres, less on bridges, whose clearance was worked out
k = rail; a, b, l = A_[k], B_[k], np.maximum(NT['L'][k], .3); ids, inv = np.unique(np.r_[a, b], return_inverse=True); m = len(ids); a, b = inv[:len(a)], inv[len(a):]
w0 = np.bincount(np.r_[a, b], np.r_[l, l] / 2, m) * .08; br = np.zeros(m, bool); md = np.where(lay, 1, mode)[k]; br[a[md > 1]] = 1; br[b[md > 1]] = 1; br |= np.isin(ids, np.r_[A_[ov_[0]], B_[ov_[0]]]); w0[br] *= 4
c_ = 800 / l; LP = coo_matrix((np.r_[c_, c_, -c_, -c_], (np.r_[a, b, a, b], np.r_[a, b, b, a])), (m, m)).tocsc(); hs = spsolve(LP + diags(w0), w0 * h[ids]); print('rails: moved by', np.percentile(np.abs(hs - h[ids]), [50, 90, 99]).round(1), 'steepest', np.percentile(np.abs(hs[a] - hs[b]) / l, [50, 95, 99.5]).round(3)); h[ids] = hs
# roads that dive under the tracks go low enough, and rise again at one in ten
hm = (h[A_] + h[B_]) / 2; e = np.nonzero(rail & (mode < 3))[0]; q = TR.query(shapely.buffer(LN[e], 2), predicate='intersects'); a, b = e[q[0]], q[1]; k = ~NT['rail'][b] & (lv[b] < 0) & (mode[b] >= 3); a, b = a[k], b[k]; import heapq
adj = {}; [(adj.setdefault(u, []).append((v, l)), adj.setdefault(v, []).append((u, l))) for u, v, l in zip(A_[~NT['rail']].tolist(), B_[~NT['rail']].tolist(), NT['L'][~NT['rail']].tolist())]; Q = []; low = {}
YD = unary_union(list(shapely.buffer(LN[rail & (mode < 3)], 6))).buffer(-4); yd = np.zeros(len(A_), bool); c_ = np.unique(b); yd[c_] = shapely.contains(YD, shapely.line_interpolate_point(LN[c_], .5, normalized=True)); print('pieces of road covered by a yard', int(yd.sum()))      # below many tracks side by side the road runs in a closed underpass
for i, j in zip(a.tolist(), b.tolist()):
    t = hm[i] - (7.1 if yd[j] else 5.2 if not NT['foot'][j] else 3.6)
    for n_ in (A_[j], B_[j]): heapq.heappush(Q, (float(t), int(n_)))
while Q:
    t, n_ = heapq.heappop(Q)
    if n_ in low or t > h[n_]: continue
    low[n_] = t; [heapq.heappush(Q, (t + .1 * l, v)) for v, l in adj.get(n_, ())]
for n_, t in low.items(): h[n_] = min(h[n_], t)
mode[yd] = 4
print('roads under tracks', len(set(NT['sg'][b].tolist())), 'nodes lowered', len(low))
# what each piece of track is built as now: a bridge where it clears the ground or an open cutting passes below
hm = (h[A_] + h[B_]) / 2; gm = at((PT[A_] + PT[B_]) / 2); mode[lay] = np.where(hm[lay] - gm[lay] > 3.2, 2, 1); cut = np.nonzero(~NT['rail'] & (mode == 3))[0]; TC = shapely.STRtree(shapely.buffer(LN[cut], NT['w'][cut] / 2 + 1.5)); e = np.nonzero(rail & (mode < 2))[0]; q = TC.query(shapely.buffer(LN[e], 2.2), predicate='intersects'); k = hm[e[q[0]]] - hm[cut[q[1]]] > 3.3; mode[e[q[0]][k]] = 2; print('tracks over open cuttings', len(set(e[q[0]][k].tolist())))
NT['h'] = h; pickle.dump(NT, open(A + 'net.pkl', 'wb')); print('nodes lowered', int((NT['h_raw'] - h > .3).sum()))
np.save(A + 'ground4.npy', out.astype(np.load(raw, mmap_mode='r').dtype)); print(n, 'plateaus')
pickle.dump(B, open(A + 'build.pkl', 'wb'))
