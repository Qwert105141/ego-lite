"""Can a car get everywhere?  Two layers (ground and viaduct deck), cell by cell, 2 m wide, steps up to .7 m; run after s6."""
from common import *
import pickle, collections
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def check(K, A, Z, V, width=2):
    g, road, deck, tun, troof, water, BID = Z['g'], A['road'], A['deck'], A['tun'], A['troof'], A['water'], Z['BID']; N = W * D; E_ = K['elset']
    top = np.where(troof, A['hill'], g); br = water & (np.asarray(V[..., 7]) > 0)
    def free(y): o = np.zeros((D, W), bool); [np.logical_or(o, np.take_along_axis(V, np.clip(y + q, 0, H - 1)[..., None], 2)[..., 0] > 0, out=o) for q in (1, 2)]; return ~o
    lay = [((road & ~water) | br) & free(8 + np.round(g).astype(int)), deck & free(np.full((D, W), 15)), A['tover'] & free(8 + np.round(top).astype(int))]
    lev = [np.where(br, 0, g), np.full((D, W), 7., 'f4'), top]; k3 = np.ones((width, width), bool)
    wide = [nd.binary_opening(m, k3) for m in lay]; ei, ej = [], []; ids = np.arange(N).reshape(D, W)
    for i in range(3):
        for j in range(3):
            for a, b in ((np.s_[:, 1:], np.s_[:, :-1]), (np.s_[1:], np.s_[:-1])):
                ok = wide[i][a] & wide[j][b] & (np.abs(lev[i][a] - lev[j][b]) <= .7); ei.append(ids[a][ok] + i * N); ej.append(ids[b][ok] + j * N)
    ei, ej = np.concatenate(ei), np.concatenate(ej); lb = connected_components(coo_matrix((np.ones(len(ei), 'u1'), (ei, ej)), shape=(3 * N, 3 * N)), directed=False)[1].reshape(3, D, W); lb[~np.array(wide)] = -1
    c = collections.Counter(lb[lb >= 0].tolist()); main = c.most_common(1)[0][0]; tot = sum(c.values()); o = dict(reach_pct=round(100 * c[main] / tot, 2)); far = []
    for q, n in c.most_common(60)[1:]:
        if n < 120: break
        t_, z, x = np.nonzero(lb == q); why = 'leaves the map' if min(x.min(), z.min()) < 5 or x.max() > W - 6 or z.max() > D - 6 else 'apart'; best = 99, 0, 0      # nearest contact with the main network
        s = np.s_[max(0, z.min() - 4):z.max() + 5, max(0, x.min() - 4):x.max() + 5]; m_ = np.array([lb[i][s] == main for i in range(3)]); u_ = np.array([lb[i][s] == q for i in range(3)])
        for i in range(3):
            for j in range(3):
                if not m_[i].any() or not u_[j].any(): continue
                e_, ix = nd.distance_transform_edt(~m_[i], return_indices=True); zz, xx = np.nonzero(u_[j] & (e_ < 4.3))
                if len(zz):
                    dl = np.abs(lev[j][s][zz, xx] - lev[i][s][ix[0][zz, xx], ix[1][zz, xx]]) / np.maximum(1, e_[zz, xx]); k = dl.argmin()
                    if dl[k] < best[0]: best = float(dl[k]), int(xx[k] + s[1].start), int(zz[k] + s[0].start)
        far.append([n, int(x.mean()), int(z.mean()), why if best[0] > 90 else ('step', round(best[0], 1), *best[1:]) if best[0] > .7 else ('narrow or blocked', *best[1:])])
    o['cut_off_areas'] = far[:24]
    # each mapped street: are its two ends joined near by?
    bad = []; TP = {(p['a'], p['b'], p['l']) for p, _ in K['tun']}; tot_l = 0
    for k, p in enumerate(K['pieces']):
        if p['s']['foot'] or p['l'] < 4 or not (p['lv'] >= 0 or k in E_ or (p['a'], p['b'], p['l']) in TP): continue
        e = [K['nodes'][p['a']], K['nodes'][p['b']]]
        if not all(4 < q[0] < W - 5 and 4 < q[1] < D - 5 for q in e): continue
        x0, z0, x1, z1 = p['ln'].buffer(24).bounds; s = np.s_[:, max(0, int(z0)):int(z1) + 1, max(0, int(x0)):int(x1) + 1]; L = lb[s]; oz, ox = s[1].start, s[2].start; tot_l += p['l']; near = []
        for q in e:
            X, Y = int(q[0]) - ox, int(q[1]) - oz; r = 4; u = L[:, max(0, Y - r):Y + r + 1, max(0, X - r):X + r + 1]; near.append((max(0, Y - r), max(0, X - r), u))
        if min((v[2] >= 0).any() for v in near) == 0: bad.append(['no surface', round(p['l']), *map(int, np.mean(e, 0)), p['s']['name'] or p['s']['c'], bool(p['s']['off'])]); continue
        d_, h_, w_ = L.shape; n = d_ * h_ * w_; id_ = np.arange(h_ * w_).reshape(h_, w_); ii, jj = [], []; lv = [lev[t][s[1:]] for t in range(3)]
        for i in range(3):
            for j in range(3):
                if not (L[i] >= 0).any() or not (L[j] >= 0).any(): continue
                for a, b in ((np.s_[:, 1:], np.s_[:, :-1]), (np.s_[1:], np.s_[:-1])):
                    ok = (L[i][a] >= 0) & (L[j][b] >= 0) & (np.abs(lv[i][a] - lv[j][b]) <= .7); ii.append(id_[a][ok] + i * h_ * w_); jj.append(id_[b][ok] + j * h_ * w_)
        ii, jj = np.concatenate(ii), np.concatenate(jj); l2 = connected_components(coo_matrix((np.ones(len(ii), 'u1'), (ii, jj)), shape=(n, n)), directed=False)[1].reshape(d_, h_, w_); S_ = []
        for y_, x_, u in near: v = l2[:, y_:y_ + u.shape[1], x_:x_ + u.shape[2]][u >= 0]; S_.append(set(v.tolist()))
        if not S_[0] & S_[1]: bad.append(['severed', round(p['l']), *map(int, np.mean(e, 0)), p['s']['name'] or p['s']['c'], bool(p['s']['off'])])
    o['streets_m'] = round(tot_l); o['severed'] = [sum(b[1] for b in bad if b[0] == 'severed'), sorted([b[1:] for b in bad if b[0] == 'severed'], reverse=True)]; o['no_surface'] = [sum(b[1] for b in bad if b[0] != 'severed'), sorted([b[1:] for b in bad if b[0] != 'severed'], reverse=True)]
    return o
# lanes too tight for a car but open to a scooter come out of check(..., width=1)
if __name__ == '__main__':
    a = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')), np.load(f'{GEO}/s4a.npz'), np.load(f'{GEO}/s6v.npz'), np.load(f'{GEO}/s6V.npy'); r = check(*a); r1 = check(*a, width=1); print('scooter: severed', r1['severed'][0], 'm', r1['severed'][1][:30], 'reach', r1['reach_pct'])
    pickle.dump(r, open(f'{GEO}/drive.pkl', 'wb'))
    for k, v in r.items(): print(k, v if k not in ('severed', 'no_surface') else [v[0], len(v[1]), v[1][:60 if k == 'severed' else 14]])
