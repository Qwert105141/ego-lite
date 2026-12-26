# executed inside s6_voxel.py: carved fronts of temples and of 鼓波洋樓, modelled after photographs, on the wall that looks at a street
def front_wall(p):
    """the longest wall facing a street: middle, outward normal, length (the same choice as the name board in names_marks.py)"""
    best = None
    for q in polys(p):
        q = q.exterior; C = np.array(q.coords); C = C[::-1] if q.is_ccw else C
        for a, d in zip(C[:-1], C[1:] - C[:-1]):
            l = np.hypot(*d)
            if l < 3: continue
            n = np.array([-d[1], d[0]]) / l; m = a + d / 2; sc = min(l, 40)
            for k in range(3, 16, 2):
                x, z = m + n * k
                if 0 < x < W and 0 < z < D and road[int(z), int(x)]: sc += 60 - k; break
            x, z = m + n * 3
            if 0 < x < W and 0 < z < D and BID[int(z), int(x)]: sc -= 80
            if best is None or sc > best[0]: best = (sc, m, n, l)
    return best
def carved_fronts():
    c = collections.Counter()
    for b in B:
        if b['k'] not in ('temple', 'gubo') or b['n'] and '爐' in b['n']: continue
        q = b['p'].representative_point()
        if not BID[int(q.y), int(q.x)]: continue
        w = front_wall(b['p'])
        if not w or w[3] < 7: c['wall too short'] += 1; continue
        _, m, n, l = w; t = np.array([-n[1], n[0]]); wd = 10.6 if l >= 11.6 else 6.6; o = m + n * 1.5
        if b['k'] == 'gubo': wd = 14.4 if l >= 14.4 else 9.6
        if not (2 < o[0] < W - 2 and 2 < o[1] < D - 2): continue
        y0 = int(round(g[int(o[1]), int(o[0])]))
        def clear(depth):
            for u in np.arange(-wd / 2, wd / 2 + .1, .9):
                for v in np.arange(1.0, depth, .8):
                    x, z = m + t * u + n * v; x, z = int(x), int(z)
                    if not (0 < x < W and 0 < z < D) or road[z, x] or water[z, x] or BID[z, x] or V[z, x, 9 + y0] or abs(int(round(g[z, x])) - y0) > 0: return False
            return True
        kind = 0 if clear(3.1) else 1 if clear(1.9) else 2
        name = 'gubo' + ('L' if wd > 12 else 'S') if b['k'] == 'gubo' else 'tfront' + ('L' if wd > 8 else 'S') + str(kind)
        LM['models'].append([name, round(float(m[0]), 2), 8 + y0, round(float(m[1]), 2), round(math.atan2(n[0], -n[1]), 4), 1.]); c[name] += 1
        if b['n']: LM.setdefault('porch', {})[b['n']] = kind
        if b['k'] == 'temple' and kind < 2:
            for u, v, h in [(s * k, 1.0, 5) for s in (-1, 1) for k in ((1.95, wd / 2 - .25) if wd > 8 else (wd / 2 - .25,))] + ([(s * 2.9, 2.4, 2) for s in (-1, 1)] if kind == 0 else []):
                x, z = m + t * u + n * v; x, z = int(x), int(z); w_ = V[z, x, 8 + y0:8 + y0 + h]; w_[w_ == 0] = ID['ghost']; V[z, x, 8 + y0:8 + y0 + h] = w_
        for u in np.arange(-wd / 2 - .5, wd / 2 + .6, .5):
            for v in np.arange(.5, 4.6, .5): x, z = m + t * u + n * v; NOTREE[min(D - 1, max(0, int(z))), min(W - 1, max(0, int(x)))] = 1
    say('carved fronts', dict(c))
carved_fronts()
