"""Bare-earth height of the whole window (4 m samples): the coastal plain is laid flat, the hills keep their height. Military land becomes a closed green belt."""
from common import *
from scipy import ndimage as nd
HILLS = [('wood', '半屏山自然風景區', 150, 30), ('wood', '壽山國家自然公園(大小龜山園區)', 45, 16)]
def military():
    o = []
    for r in load('land_use'):
        if r['subtype'] == 'military' and r['class'] not in ('military_hospital',) and r['name'] != '國防部南部地區法律服務中心' or (r['name'] or '') in ('海軍左營高爾夫球場', '海軍大操場'): o.append(r['g'].buffer(0))
    u = unary_union(o).buffer(8).buffer(-8); keep = [r['g'].buffer(0) for r in load('land_use') if r['class'] == 'military_hospital']
    return unary_union([Polygon(p.exterior) for p in polys(u) if p.area > 3000]).difference(unary_union(keep))
def heights():
    """callable: metres above the plain at points (n, 2)"""
    from scipy.ndimage import map_coordinates
    a = np.load(f'{GEO}/ground4.npy'); return lambda p: map_coordinates(a, [(p[:, 1] - 2) / 4, (p[:, 0] - 2) / 4], order=1, mode='nearest')
if __name__ == '__main__':
    dem = np.load(f'{GEO}/dem4.npy').astype('f4'); dem[(dem < -5) | (dem > 400)] = 0
    low = nd.zoom(dem, .4, order=1); low = nd.gaussian_filter(nd.grey_opening(low, size=(4, 4)), .9); e = nd.zoom(low, (dem.shape[0] / low.shape[0], dem.shape[1] / low.shape[1]), order=1); h, w = e.shape
    m = np.zeros((h, w), 'f4'); r4 = lambda g: ras(shapely.affinity.scale(g, .25, .25, origin=(0, 0)), w=w, d=h)
    for c, n, b, s in HILLS: m = np.maximum(m, nd.gaussian_filter(np.where(r4(unary_union([r['g'] for r in load('land') if r['class'] == c and r['name'] == n]).buffer(b)), 1, 0).astype('f4'), s / 4))
    park = unary_union([r['g'] for r in load('land_use') if r['name'] == '高雄都會公園']).convex_hull.buffer(-30); m = np.maximum(m, nd.gaussian_filter(r4(park).astype('f4'), 12)); m = np.maximum(m, nd.gaussian_filter(r4(box(-200, 9400, 3250, 12400)).astype('f4'), 14))
    g = np.interp(e, [0, 19, 26, 38, 60, 400], [0, 0, 6, 20, 43, 383]) * np.clip(m * 1.5 - .25, 0, 1); g = nd.gaussian_filter(g, 1.5); g[g < .15] = 0; np.save(f'{GEO}/ground4.npy', g.astype('f4'))
    M = military().intersection(AREA); pickle.dump(M, open(f'{GEO}/mil.pkl', 'wb')); print('hill cells', (g > 1).sum() * 16, 'top', g.max(), 'closed land', round(M.area))
