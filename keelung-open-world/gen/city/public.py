"""Buildings of one block by use. Public buildings get their own look, a name on the wall and rooms one can walk into; the plans inside are invented, outlines and places are mapped.

Grounds of schools, parks, stations and sports places follow at the end (grounds)."""
import re
from scipy import ndimage as nd
from src import *
from reuse import take
T_, C_, W_ = 'floor_terrazzo', 'floor_carpet', 'floor_wood'; PI = math.pi
def rooms_row(kind, lab, n, lo=0, hi=.64, side='s', first=1): return [(k / n, lo, (k + 1) / n, hi, kind, side, f'{lab}#{first + k}') for k in range(n)]
class Maker:
    def __init__(s, K, L, LM, X0, Z0, YB, ed):
        s.K, s.L, s.LM, s.X0, s.Z0, s.YB, s.ed = K, L, LM, X0, Z0, YB, ed; s.w = K['W']; F = K['FIT']; Z = K['ZONES']; s.G4 = None; s.used = []
        F.update(dict(firebay=[('wall', 'locker', 'n', 1.0), ('wall', 'toolcart', 's', 3.2), ('wall', 'clothes', 'e', 1.9), ('one', 'board', .5, .04, PI / 2)], gymh=[('wall', 'bleacher', 'ns', 4.2, 1.1), ('wall', 'lbench', 'ew', 3)], markt=[('grid', 'produce', 3.0, 3.4, 0), ('wall', 'fridge', 'n', 1.2), ('wall', 'counter', 's', 3.4), ('wall', 'bins', 'e', 7)], fishm=[('grid', 'fishtank', 3.2, 3.6, 0), ('wall', 'counter', 'n', 3.4), ('wall', 'steamer', 's', 3.2), ('wall', 'crate', 'e', 2)],
            lab=[('grid', 'workb', 3.6, 2.8, 0), ('wall', 'cabinet', 'n', 2.4), ('wall', 'fume', 'e', 2.2), ('wall', 'sink', 's', 2.4)], aqua=[('wall', 'fishtank', 'nsew', 3.2, .8), ('grid', 'fishtank', 6.4, 5.4, 0), ('wall', 'neon', 'ns', 9, .02)], turb=[('grid', 'engine', 7, 6, 0), ('wall', 'panel', 'ns', 3.4), ('wall', 'picture', 'ew', 4, .02), ('grid', 'pedestal', 9, 7, 0)], swim=[('wall', 'lbench', 'ns', 4), ('wall', 'locker', 'e', 1.0), ('wall', 'shower', 'w', 1.15, .55)],
            counterr=[('wall', 'teller', 'n', 2.5, .6), ('grid', 'waitrow', 3.4, 4.2, 0), ('wall', 'pcdesk', 's', 3, .8), ('wall', 'notice', 'e', 5, .02), ('one', 'plant', .06, .9, 0)], clinic=[('one', 'reception', .5, .2, PI / 2), ('grid', 'waitrow', 3.4, 4.2, 0), ('wall', 'medbed', 's', 2.8, 1.1)], altar=[('one', 'pedestal', .5, .2, PI / 2), ('wall', 'lantern', 'ew', 2.2), ('wall', 'gongs', 'n', 5), ('grid', 'bench', 3.6, 3.2, -PI / 2)], sortp=[('grid', 'counter', 3.4, 4.2, 0), ('wall', 'shelf', 'ns', 2.2), ('wall', 'bins', 'e', 3)],
            ctrl=[('wall', 'tvwall', 'n', 1.4, .02), ('grid', 'console', 2.6, 3.0, -PI / 2), ('wall', 'server', 'e', 1.0)], store2=[('grid', 'shelf', 2.2, 4.4, 0), ('wall', 'crate', 'n', 2)]))
        half = lambda a, la, b, lb: [(0, 0, .62, 1, a, None, la), (.64, 0, 1, .46, b, 'w', lb), (.64, .54, 1, 1, 'office', 'w', '辦公室')]
        Z.update(dict(govf=[(0, 0, .6, 1, 'counterr', None, ''), (.62, 0, 1, .46, 'meet', 'w', '會議室'), (.62, .54, 1, 1, 'office', 'w', '辦公室')], clinf=half('clinic', '', 'med', '診間'), fire1=[(0, 0, .74, 1, 'firebay', None, ''), (.76, 0, 1, .46, 'guard', 'w', '值班臺'), (.76, .54, 1, 1, 'locker', 'w', '裝備室')], fire2=[(0, 0, .48, 1, 'bunk', 'e', '寢室'), (.5, 0, .74, 1, 'gym', None, '體能訓練'), (.76, 0, 1, 1, 'mess', 'w', '餐廳')], post1=half('counterr', '', 'sortp', '郵件處理'),
            opd=[*rooms_row('med', '診間', 6, 0, .36), *rooms_row('med', '診間', 6, .64, 1, 'n', 7), (0, .38, 1, .62, 'waitl', None, '')], museum1=[(0, 0, .34, 1, 'atrium', None, ''), (.36, 0, 1, .48, 'turb', None, '動力展區'), (.36, .52, 1, 1, 'aqua', None, '海洋展區')], museum2=[*rooms_row('exh', '展廳', 4, 0, .42), *rooms_row('exh', '展廳', 4, .58, 1, 'n', 5), (0, .43, 1, .57, 'galc', None, '')], aquar=[(0, 0, .3, 1, 'atrium', None, ''), (.32, 0, 1, 1, 'aqua', None, '水族展示')], sport1=[(0, 0, .28, 1, 'front', None, ''), (.3, 0, 1, 1, 'swim', 'w', '泳池區')]))
        if 'sign' not in K: take('names_marks.py', ['sign'], K)
        K.setdefault('road', None); s.part = s.load_parts()
    def load_parts(s): return []
    # ------------------------------------------------------------ common helpers
    def base_of(s, p):
        """large outlines may be cut off by the block: their level comes from the coarse terrain, so both blocks agree"""
        x0, z0, x1, z1 = p.bounds
        if max(x1 - x0, z1 - z0) < 108: return None
        from c5_region import S_, QUAY
        G = S_['G4']; i0, j0 = int((x0 + s.X0 + 11264) // 4), int((z0 + s.Z0 + 4608) // 4); i1, j1 = int((x1 + s.X0 + 11264) // 4) + 1, int((z1 + s.Z0 + 4608) // 4) + 1; m = rasterize([(shapely.transform(p, lambda c: c + [s.X0, s.Z0]), 1)], out_shape=(j1 - j0, i1 - i0), transform=(4, 0, -11264 + i0 * 4, 0, 4, -4608 + j0 * 4), dtype='u1') > 0; v = G[j0:j1, i0:i1][m]
        return None if not len(v) else max(0, int(round(float(np.percentile(v, 35)) - QUAY - s.YB)))
    def rng(s): return s.K['rng']
    def solid(s, b, h, wall, win, sign=1, **k):
        base = s.K['building'](b['p'], h, wall, win, roof=k.pop('roof', b['roof']), base=s.base_of(b['p']), **k)
        if base is not None and sign and b['n']: s.sign(b, base, h)
        return base
    def sign(s, b, base, h, c=None, back=None):
        n = b['n']
        if not n or len(n) > 18: return
        s.K['sign'](b['p'], n, 8 + base + min(h - 1.6, 9 if h > 12 else h - 1.4), 1.6 if h > 12 else 1, c or ('#ffd98a' if n[-1] in '廟宮寺壇殿祠' else '#ffffff'), back or ('#7a2a22' if n[-1] in '廟宮寺壇殿祠' else '#24506e' if h < 30 else ''))
    def fits(s, p, a=170, d=9.5):
        if p.area < a: return False
        r = np.array(p.minimum_rotated_rectangle.exterior.coords)[:3]; l = sorted([np.hypot(*(r[1] - r[0])), np.hypot(*(r[2] - r[1]))]); return l[0] > d and p.area / (l[0] * l[1]) > .45 and not p.buffer(-3.2).is_empty
    def hall(s, b, wall, win, plan, c=None, back=None, **kw):
        """rooms on every floor; falls back to a solid building where the outline is too narrow"""
        fh = kw.get('fh', 4)
        if not s.fits(b['p']): return s.solid(b, len(plan) * fh + 1, wall, win, per=4, ww=2.6, fh=fh, wy=(1, 3), bw_=kw.get('bw_', 'granite'), bh=1)
        m, sub, *_ = s.K['cellmask'](b['p'])
        if (m & ~s.K['water'][sub]).sum() < 40: return None
        o = dict(per=4., ww=2.6, wy=(.9, 3.0), fh=4, doors_every=40, roof=b['roof'], typ=1, bw_='granite'); o.update(kw); o.setdefault('base', s.base_of(b['p'])); nm = b['n'] or b.get('t') or '公共建築'; r = s.K['themed']({**b, 'n': nm}, (0, 0, nm, wall, win, plan, [], o))
        if r and r[0] is not None: s.sign({**b, 'n': b['n'] or b.get('t')}, r[0], r[1], c, back)
        return r and r[0]
    def prop(s, k, x, z, a=0., y=None, *r): s.LM['props'].append((k, x, 8 + float(s.K['g'][int(np.clip(z, 0, s.w - 1)), int(np.clip(x, 0, s.w - 1))]) if y is None else y, z, a, *r))
    def frame(s, p):
        """corner, long axis, short axis and their lengths of the smallest rectangle around p"""
        r = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
        if np.hypot(*(r[1] - r[0])) < np.hypot(*(r[2] - r[1])): r = np.roll(r, -1, 0)
        u, v = r[1] - r[0], r[3] - r[0]; L, D = np.hypot(*u), np.hypot(*v); return r[0], u / L, v / D, L, D
    def mark(s, b, c, t, y=None): x, z = b['p'].centroid.coords[0]; s.LM['marks'].append(dict(n=b['n'], x=x, z=z, y=8 + float(s.K['g'][int(np.clip(z, 0, s.w - 1)), int(np.clip(x, 0, s.w - 1))]) + 2 if y is None else y, c=c, t=t))
    # ------------------------------------------------------------ one building
    def make(s, b):
        k, n, f, p, a = b['k'], b['n'] or '', b['f'], b['p'], b['a']
        if k == 'depot' and a > 9000: return s.trainshed(b)
        for key, fn in s.SPEC.items():
            if key == n or key.endswith('*') and n.startswith(key[:-1]): return fn(s, b)
        m = getattr(s, 'k_' + k, None); r = m(b) if m else s.k_shed(b)
        return r
    def k_lot(s, b):
        K = s.K; rng = K['rng']; p, f, k = b['p'], b['f'], b['k']; col = str(rng.choice(K['TWn'], p=K['TWp'])); big = b['a'] > 330 or f > 7; h = 3 * f + 1 if f > 1 else 4
        if big and k != 'lot':
            w_, n_ = K['BIGW'][int(rng.integers(len(K['BIGW'])))]; base = K['building'](p, h + 1, w_, n_, roof=b['roof'], base=s.base_of(p), per=4., ww=2.4, fh=3., wy=(.8, 2.4), bh=4 if f > 3 else 0, bw_='granite' if f > 3 else None, skip=1.5, kind=1); h += 1
        else: base = K['building'](p, h, col, 'town_win', roof=b['roof'], base=s.base_of(p), fronts=[b['fr']] if k == 'lot' and b.get('row', 3) < 3 and b['fr'] is not None else None, kind=1 if f > 1 else 0)
        if base is None: return None
        if f > 2 and b['a'] > 40:
            if rng.random() < .5: K['shed_on'](p, base, h, str(rng.choice(['roof_tin', 'roof_tin', 'roof_green', 'roof_red', 'roof_blue'])))
            if rng.random() < .6: s.tank(p, base, h)
        if big and f > 9: K['shed_on'](p, base, h, 'roof_gray')
        if b['n']: s.sign(b, base, h)
        return base
    k_town = k_lot
    def tank(s, p, base, h): c = p.representative_point(); 4 < c.x < s.w - 5 and 4 < c.y < s.w - 5 and s.K['tank_on'](p, base, h)
    def k_port(s, b):
        rng = s.rng(); a = b['a']; h = int(rng.choice([8, 9, 10, 11, 12])) if a > 900 else 8 if a > 260 else 5; base = s.solid(b, h, str(rng.choice(['louver_gray', 'louver_gray', 'steel_white', 'wall_gray', 'town_beige', 'steel_blue', 'roof_metal'])) if h > 5 else 'town_white', 'win_dark', typ=1 if h > 5 else 1, parapet=0, per=7., ww=4.6, fh=max(4, h - 4), wy=(h - 3.6 if h > 5 else 1, h - 2.2 if h > 5 else 2.6), skip=2)
        if base is not None and a > 500: s.vents(b['p'], 8 + base + h)
        return base
    def vents(s, p, y):
        o, u, v, L, D = s.frame(p); q = p.buffer(-2)
        for a in np.arange(8, L - 5, 15):
            t = o + u * a + v * D / 2
            if q.contains(Point(t)): s.prop('vent', t[0], t[1], math.atan2(u[1], u[0]), y)
    def k_shed(s, b): return s.solid(b, 4 if b['a'] > 60 else 3, 'steel_white', 'win_dark', typ=0, parapet=0)
    def k_mil(s, b): return s.solid(b, 9 if b['a'] > 260 else 5, 'wall_gray', 'win_dark', typ=0, parapet=0, roof='roof_gray')
    def k_tank(s, b):
        p = b['p']; r = math.sqrt(b['a'] / PI); h = int(np.clip(r * 1.3, 5, 15)); base = s.solid(b, h, 'steel_white', 'win_dark', typ=0, parapet=0, roof='roof_white'); c = p.centroid
        if base is not None: s.prop('tankrail', c.x, c.y, 0., 8 + base + h, round(r, 1))
        return base
    def k_temple(s, b):
        base = s.K['temple'](b['p'], b)
        if base is None: return None
        s.sign(b, base, 6)
        if b['a'] > 120:      # forecourt: incense burner and a pair of stone lions on the side that looks at the open
            o, u, v, L, D = s.frame(b['p']); c = np.array(b['p'].centroid.coords[0]); g = s.K['g']
            for d, half in ((v, D / 2), (-v, D / 2), (u, L / 2), (-u, L / 2)):
                t = c + d * (half + 4.5)
                if 3 < t[0] < s.w - 3 and 3 < t[1] < s.w - 3 and s.K['BID'][int(t[1]), int(t[0])] == 0 and abs(g[int(t[1]), int(t[0])] - base) < 1.2 and not s.K['road'][int(t[1]), int(t[0])]:
                    an = math.atan2(d[1], d[0]); s.prop('censer', t[0], t[1], an); n = np.array([-d[1], d[0]])
                    for q in (-1, 1): e = c + d * (half + 1.6) + n * q * 3.2; s.prop('lion', e[0], e[1], an)
                    break
        if b['n'] and b['a'] > 90: s.mark(b, '宗教', '廟宇。位置與範圍依實測圖，屋頂樣式為示意。')
        return base
    def k_church(s, b):
        base = s.solid(b, 9, 'white', 'win_curtain', roof='roof_red', per=4, ww=1.4, fh=4, wy=(1, 3.4))
        if base is not None: c = b['p'].representative_point(); s.prop('cross', c.x, c.y, 0., 8 + base + 9)
        return base
    def k_school(s, b, uni=0):
        n, a, f = b['n'] or '', b['a'], b['f']; f = min(f, 7)
        if re.search('活動中心|體育館|風雨|球場|禮堂', n): return s.gym(b)
        if '游泳' in n: return s.pool(b)
        key = b['p'].centroid; near = [q for q in s.used if q.distance(key) < 90]
        if a > 420 and len(near) < (2 if uni else 1) and s.fits(b['p'], 420, 10.5):
            s.used.append(key); o, u, v, L, D = s.frame(b['p']); m = max(2, int(L // 9.5)); z = f'cls{m}{uni}'; Z = s.K['ZONES']; lab = lambda q: ['lab', '實驗室'] if uni and q % 2 else ['class', '教室']
            if z not in Z: k_, t_ = lab(0); Z[z] = rooms_row(k_, t_, m, 0, .66 if D < 20 else .4) + ([] if D < 20 else rooms_row(k_, t_, m, .6, 1, 'n', 21)); k_, t_ = lab(1); Z[z + 'b'] = rooms_row(k_, t_, m, 0, .66 if D < 20 else .4) + ([] if D < 20 else rooms_row(k_, t_, m, .6, 1, 'n', 21))
            plan = [('門廳', T_, 'front')] + [(f'{i + 2} 樓走廊', T_, z + ('b' if i % 2 else '')) for i in range(f - 1)]
            if f > 3: plan[-1] = ('圖書室', W_, 'gal3')
            ow = s.owner(b['p'], '', 30); b = {**b, 'n': (ow + n if n and ow and n not in ow and len(ow + n) < 17 else n or ow) or '校舍'}; return s.hall(b, 'cream' if not uni else 'wall_tile', 'win_dark' if not uni else 'win_blue', plan, per=3.6, ww=2.8, wy=(1, 3), bw_='brick_pink')
        h = int(round(3.6 * f)) + 1; rng = s.rng(); return s.solid(b, h, str(rng.choice(['cream', 'town_beige', 'brick_pink', 'white'] if not uni else ['wall_tile', 'stonebeige', 'white', 'wall_gray'])), 'win_dark' if not uni else 'win_blue', per=3.6, ww=2.8, fh=4 if f < 3 else 3.6, wy=(.9, 2.8), skip=.8, bw_='granite', bh=1)
    def k_uni(s, b): return s.k_school(b, 1)
    def gym(s, b):
        """a sports hall one can play in"""
        if not s.fits(b['p'], 380, 15): return s.solid(b, 9, 'brick_pink', 'win_blue', per=5, ww=3.6, fh=8, wy=(4.6, 7))
        o, u, v, L, D = s.frame(b['p']); base = s.hall(b, 'brick_pink', 'win_blue', [('球場', 'floor_gym', 'gymh')], fh=10, roof='roof_metal', per=5, ww=3.8, wy=(5.4, 8.6), typ=2, doors_every=30)
        if base is None: return None
        c = np.array(b['p'].centroid.coords[0]); k = min(1., (L - 7) / 28, (D - 7) / 15)
        if k > .62: s.LM['courts'].append(dict(t='bk', n=(b['n'] or '體育館') + '籃球場', x=float(c[0]), z=float(c[1]), a=round(math.atan2(u[1], u[0]), 4), L=round(28 * k, 1), W=round(15 * k, 1), y=8 + base, i=1))
        return base
    def pool(s, b): return s.hall(b, 'white', 'win_teal', [('泳池', 'wall_tile', 'sport1')], fh=8, roof='roof_metal', per=5, ww=4.2, wy=(1, 6.4), typ=2)
    def k_gov(s, b):
        n, f = b['n'] or '', max(2, min(9, b['f']))
        if '郵局' in n: return s.hall(b, 'town_green', 'win_dark', [('營業大廳', T_, 'post1')] + [('辦公室', C_, 'office')] * (min(f, 4) - 1), back='#1f6b3a')
        if '衛生' in n or '檢驗' in n: return s.hall(b, 'white', 'win_teal', [('候診大廳', T_, 'clinf'), ('檢驗室', 'wall_tile', 'lab')] + [('辦公室', C_, 'office')] * (min(f, 4) - 2))
        if '活動中心' in n: return s.hall(b, 'town_beige', 'win_dark', [('大廳', T_, 'front'), ('禮堂', W_, 'playh')] + [('教室', T_, 'class')] * (min(f, 4) - 2), back='#2f6b4a')
        if '變電' in n or '機房' in n or '水' in n: return s.solid(b, 9, 'wall_gray', 'win_dark', typ=0)
        return s.hall(b, str(s.rng().choice(['tan', 'stonebeige', 'cream', 'wall_tile'])), 'win_dark', [('洽公大廳', T_, 'govf')] + [('辦公室', C_, 'office')] * (f - 2) + [('會議廳', W_, 'meetf')])
    def k_police(s, b): f = max(2, min(5, b['f'])); return s.hall(b, 'town_white', 'win_blue', [('報案大廳', T_, 'police'), ('拘留室', 'concrete', 'jailf')] + [('偵查隊辦公室', C_, 'office')] * (f - 2), back='#1d3f8a')
    def k_fire(s, b):
        f = max(2, min(5, b['f'])); base = s.hall(b, 'brick_red', 'win_dark', [('車庫', 'concrete', 'fire1'), ('待勤樓層', T_, 'fire2')] + [('辦公室', C_, 'office')] * (f - 2), fh=5, back='#b3261c')
        if base is not None: s.bays(b['p'], base)
        return base
    def bays(s, p, base):
        """wide openings for the engines on the wall that looks at the street"""
        K = s.K; best = None
        for a, b in K['edges'](p):
            d = b - a; l = np.hypot(*d)
            if l < 8: continue
            d = d / l; n = np.array([-d[1], d[0]]); t = (a + b) / 2 + n * 6
            if 0 < t[0] < s.w and 0 < t[1] < s.w: sc = l + (40 if K['street'](a, b) else 0) - (50 if K['BID'][int(t[1]), int(t[0])] else 0); best = (sc, a, d, n, l) if best is None or sc > best[0] else best
        if not best: return
        _, a, d, n, l = best; k = max(1, int((l - 2) // 5.2)); o = (l - k * 5.2) / 2
        for i in range(min(k, 5)):
            c = a + d * (o + 5.2 * i + 2.6)
            for q in np.arange(-1.9, 1.91, .4):
                for w in np.arange(-2.2, 1, .4):
                    x, z = (c + d * q + n * w).astype(int)
                    if 0 <= x < s.w and 0 <= z < s.w and K['BID'][z, x]: K['V'][z, x, 8 + base:12 + base] = K['ID']['indoor']
            e = c + n * 4.5; s.prop('bayline', e[0], e[1], math.atan2(d[1], d[0]))
    def k_hospital(s, b):
        f = max(3, min(12, b['f'])); base = s.hall(b, 'white', 'win_teal', [('急診與大廳', T_, 'emerg'), ('門診', T_, 'opd'), ('檢驗與手術', 'wall_tile', 'lab')] + [('病房', T_, 'ward')] * (f - 4) + [('行政', C_, 'office')], per=3.6, ww=2.8, wy=(.9, 2.9), typ=2, back='#1f6f8a')
        if base is not None and b['a'] > 1500: c = b['p'].representative_point(); s.prop('helipad', c.x, c.y, 0., 8 + base + f * 4 + 1)
        return base
    def k_library(s, b): f = max(2, min(5, b['f'])); return s.hall(b, 'stonebeige', 'win_teal', [('服務大廳', 'marble', 'ym1'), ('書庫', W_, 'gal3')] + [('閱覽區', W_, 'read')] * (f - 2), typ=2)
    def k_museum(s, b): return s.hall(b, 'stonebeige', 'win_dark', [('服務大廳', 'marble', 'gal1'), ('展廳', W_, 'museum2')], fh=5, per=5, ww=3.2, wy=(1, 4))
    def k_market(s, b): fish = '魚' in (b['n'] or '') or '漁' in (b['n'] or ''); f = max(1, min(4, b['f'])); return s.hall(b, 'town_beige' if not fish else 'steel_white', 'win_dark', [('魚市攤位' if fish else '市場攤位', 'concrete', 'fishm' if fish else 'markt')] + ([('美食街', T_, 'foodct')] if f > 1 else []) + [('辦公室', C_, 'office')] * (f - 2), fh=5, per=5, ww=3.8, wy=(.8, 3.8), doors_every=20, back='#8a3a1e')
    def k_sport(s, b): return s.gym(b) if b['f'] < 4 else s.center(b)
    def center(s, b): return s.hall(b, 'steel_white', 'win_blue', [('泳池', 'wall_tile', 'sport1'), ('體適能中心', 'floor_gym', 'gym'), ('綜合球場', 'floor_gym', 'gymh'), ('韻律教室', W_, 'rehe'), ('桌球與羽球', 'floor_gym', 'gymh'), ('射箭與攀岩', 'floor_gym', 'locker'), ('行政', C_, 'office')][:max(3, min(7, b['f']))], fh=5, per=5, ww=4.4, wy=(.6, 4.2), typ=2)
    def k_office(s, b): f = b['f']; return s.solid(b, 3 * min(f, 20) + 5, str(s.rng().choice(['stonebeige', 'white', 'wall_tile', 'cream'])), 'win_blue', per=3.6, ww=2.6, wy=(.7, 2.5), bh=6, bw_='granite_dk', skip=2)
    def k_depot(s, b): return s.hall(b, 'steel_white', 'win_dark', [('維修廠', 'concrete', 'shop')] + [('辦公室', C_, 'office')], fh=6, per=6, ww=4.6, wy=(1, 4.6), doors_every=16) if b['a'] < 2500 else s.solid(b, 9, 'louver_gray', 'win_dark', typ=0, parapet=0)
    def k_station(s, b): return s.hall(b, 'white', 'win_teal', [('售票大廳', T_, 'stn')] + [('候車層', T_, 'waitl')] * (max(1, min(3, b['f'])) - 1), per=4, ww=3.4, typ=2, fh=5, wy=(.8, 4), back='#1d4f8a')
    def k_parking(s, b): f = max(2, min(6, b['f'])); return s.hall(b, 'concrete', 'win_dark', [('停車場', 'concrete', 'parkf')] * f, typ=1, per=6, ww=5.2, wy=(1.2, 3.4))
    def k_plant(s, b): return s.solid(b, 12 if b['a'] > 400 else 6, 'wall_gray', 'win_dark', typ=0)
    def k_crem(s, b): return s.solid(b, 11, 'stonebeige', 'win_dark', per=5, ww=3, fh=5, wy=(1, 3.6), bw_='granite_dk', bh=1)
    # ------------------------------------------------------------ single buildings
    def incinerator(s, b):
        """the city's waste-to-energy plant: a tall hall over the furnaces, a lower tipping hall, and the striped stack"""
        K = s.K; p = b['p']; o, u, v, L, D = s.frame(p); base = s.base_of(p); cut_ = lambda a, c: Polygon([o + u * L * a - v * 9, o + u * L * c - v * 9, o + u * L * c + v * (D + 9), o + u * L * a + v * (D + 9)]); r = None
        for a, c, h, w in ((0, .36, 18, 'steel_white'), (.36, .74, 38, 'white'), (.74, 1, 27, 'steel_blue')):
            for q in polys(p.intersection(cut_(a, c))):
                if q.area > 60: r = K['building'](q, h, w, 'win_blue', base=base, roof='roof_metal', typ=1, per=6, ww=4.6, fh=9, wy=(2, 4), skip=3, bw_='granite', bh=2)
        if r is not None: s.sign(b, r, 27); t = o + u * L * .9 + v * D * .5; s.stack(t[0], t[1], r, 100, 4.2)
        s.mark(b, '公共設施', '基隆市的垃圾焚化發電廠。廠房高度與煙囪高度為推估。'); return r
    def stack(s, x, z, base, h, r):
        K = s.K; ID = K['ID']; q = K['cyl'](x, z, r, 24); m, sub, x0, z0 = K['cellmask'](q); zz, xx = np.nonzero(m); y0 = 8 + base
        for y in range(y0, min(y0 + h, K['H'] - 2)): K['V'][zz + z0, xx + x0, y] = ID['road_red' if y > y0 + h - 30 and (y - y0) // 6 % 2 else 'white']
        K['FINE'].append((q, m, x0, z0)); s.LM['stacks'] = s.LM.get('stacks', []) + [(x, z, y0 + h)]
    def nmmst(s, b):
        """Museum of Marine Science: the former Northern Thermal Power Plant. Boiler house at the back, turbine hall towards the sea, coal hoppers kept inside"""
        K = s.K; p = b['p']; o, u, v, L, D = s.frame(p); base = s.base_of(p); cut_ = lambda a, c, e, g: Polygon([o + u * L * a + v * D * e, o + u * L * c + v * D * e, o + u * L * c + v * D * g, o + u * L * a + v * D * g]); r = None
        parts = ((.0, .30, 0, 1, 16, 'stonebeige', 'win_teal'), (.30, .80, .0, .46, 21, 'brick_pink', 'win_dark'), (.30, .80, .46, 1, 33, 'tan_dk', 'win_teal'), (.80, 1, 0, 1, 13, 'stonebeige', 'win_teal'))
        for k, (a, c, e, g, h, w, n_) in enumerate(parts):
            for q in polys(p.intersection(cut_(a, c, e, g))):
                if q.area < 80: continue
                if k == 1 and s.fits(q, 600, 14): t = {**b, 'p': q, 'a': q.area}; r = s.hall(t, w, n_, [('入口大廳與動力展區', T_, 'museum1'), ('海洋科學廳', W_, 'museum2'), ('船舶與海洋工程廳', W_, 'museum2'), ('深海展示廳', C_, 'aquar')], fh=5, base=base, roof='roof_metal', per=6, ww=4.4, wy=(.6, 4.2), typ=2, doors_every=24)
                else: r = K['building'](q, h, w, n_, base=base, roof='roof_metal', typ=2, per=6, ww=4.6, fh=8, wy=(1.5, 6), skip=1.5, bw_='granite', bh=2)
        s.mark(b, '公共設施', '國立海洋科技博物館主題館，由 1939 年啟用的北部火力發電廠改建。外牆材質與分段依公開照片，室內隔間為示意。'); return r
    def theatre(s, b):
        c = b['p'].centroid; r = s.solid(b, 14, 'steel_dark', 'win_teal', per=6, ww=5, fh=7, wy=(1, 5.6), typ=2, bw_='granite', bh=2)
        if r is not None: s.dome(c.x, c.y, 8 + r + 13, min(17, math.sqrt(b['a'] / PI) * .62), 'roof_white')
        s.mark(b, '公共設施', '海科館的海洋劇場，球幕影廳。'); return r
    def dome(s, x, z, y, r, n):
        K = s.K
        for i in range(int(r * .8)):
            q = math.sqrt(max(0, r * r - (i / .8) ** 2)); m, sub, x0, z0 = K['cellmask'](K['cyl'](x, z, q, 28)); zz, xx = np.nonzero(m); K['V'][zz + z0, xx + x0, y + i] = K['ID'][n]
    def explore(s, b): r = s.hall(b, 'stonebeige', 'win_teal', [('大廳', 'marble', 'atrium'), ('特展廳', W_, 'museum2'), ('教育中心', T_, 'class')], fh=5, per=6, ww=4.6, wy=(.6, 4.2), typ=2); s.mark(b, '公共設施', '海科館區域探索館。'); return r
    def aquarium(s, b): r = s.hall(b, 'steel_white', 'win_blue', [('水族展示', T_, 'aquar'), ('循環水處理與研究', 'concrete', 'lab')], fh=6, per=6, ww=5, wy=(.6, 5), typ=2, roof='roof_white'); s.mark(b, '公共設施', '潮境智能海洋館（IOCEAN），海科館的水族展館。'); return r
    def qidu(s, b):
        """a station over the tracks: the hall stands on columns above rails and platforms, with a lift and stairs on both sides"""
        K = s.K; V, ID = K['V'], K['ID']; p = b['p']; o, u, v, L, D = s.frame(p); base = s.base_of(p); y = 8 + base + 7; mid = p.intersection(Polygon([o + u * L * .36 - v * 9, o + u * L * .64 - v * 9, o + u * L * .64 + v * (D + 9), o + u * L * .36 + v * (D + 9)]))
        for q in polys(p): s.canopy(q, 8 + base + 6, mid)
        for q in polys(mid): q.area > 300 and s.raised(q, base, y, '七堵車站')
        s.mark(b, '交通', '七堵車站，跨站式站房，站體架在股道與月台上方。', y + 3); return base
    def level(s, q, base, r=14):
        """the ground inside an outline brought to one height, with a slope around it"""
        K = s.K; g = K['g']; x0, z0, x1, z1 = (int(t) for t in q.buffer(r + 2).bounds); sl = np.s_[max(0, z0):max(0, min(s.w, z1)), max(0, x0):max(0, min(s.w, x1))]
        if g[sl].size == 0: return
        m = K['ras']([q])[sl]; d = nd.distance_transform_edt(~m) if m.any() else shapely.distance(shapely.points(*np.meshgrid(np.arange(sl[1].start, sl[1].stop) + .5, np.arange(sl[0].start, sl[0].stop) + .5)), q); k = np.clip(1 - d / r, 0, 1); k = np.where(K['water'][sl], 0, k * k * (3 - 2 * k)); g[sl] += (base - g[sl]) * k
    def trainshed(s, b):
        """the workshop hall of a rail yard: one roof over all tracks, closed along the sides, open at the ends where the tracks run in"""
        K = s.K; V, ID, LM = K['V'], K['ID'], s.LM; p = b['p']; q = p.intersection(box(-60, -60, s.w + 60, s.w + 60)); base = b.get('base')
        if q.is_empty: return None
        s.level(p, base, 30); r, u, v, L, D = s.frame(p); m, sub, x0, z0 = K['cellmask'](q); z, x = np.nonzero(m)
        if len(z) < 40: return None
        Z, X = z + z0, x + x0; y = 8 + int(round(base)) + 12; a, c = (X + .5 - r[0]) * u[0] + (Z + .5 - r[1]) * u[1], (X + .5 - r[0]) * v[0] + (Z + .5 - r[1]) * v[1]
        full = m & ~nd.binary_erosion(K['ras']([p])[sub], iterations=1); rim = full[z, x]; n = K['nb'] = K['nb'] + 1; K['BID'][Z, X] = n
        V[Z, X, y] = np.where((a < 3) | (a > L - 3) | rim, ID['roof_white'], ID['roof_pv'])
        # which side of the outline a rim cell lies on: along the tracks it is a wall, across them a portal
        E = np.array(p.exterior.coords); A, B_ = E[:-1], E[1:]; t = B_ - A; l = np.maximum(np.hypot(*t.T), 1e-6); al = np.abs((t @ u) / l) > .7; P = np.c_[X[rim] + .5, Z[rim] + .5]; w_ = np.clip(((P[:, None] - A) * t).sum(-1) / l ** 2, 0, 1); j = np.hypot(*np.moveaxis(P[:, None] - A - w_[..., None] * t, -1, 0)).argmin(1); side = al[j]
        for zi, xi, sd in zip(Z[rim].tolist(), X[rim].tolist(), side.tolist()):
            g0 = 8 + int(round(float(K['g'][zi, xi])))
            if sd and not K['rail_'][zi, xi] and not K['road'][zi, xi]: V[zi, xi, g0:y] = ID['steel_white']; V[zi, xi, y - 5:y - 3] = ID['win_teal']; V[zi, xi, g0:g0 + 1] = ID['granite']
            else: V[zi, xi, y - 4:y] = ID['steel_blue']
        S_ = K['S']; fl = ~K['rail_'][Z, X] & ~K['road'][Z, X]; S_[Z[fl], X[fl]] = ID['concrete']; K['NOTREE'][sub] |= m; K['FINE'].append((q, m, x0, z0)); free = ~(K['rail_'] | K['road'])
        # ridges and the edge of the roof as straight beams
        top = y + 1; cut = []
        for c_ in np.arange(7, D + 7, 14): cut += [(t_, 2.0, .9) for t_ in lines(LineString([r + v * c_, r + u * L + v * c_]).intersection(q.buffer(-1)))]
        cut += [(LineString([a_, b_]), 1.5, .7) for a_, b_ in zip(E[:-1], E[1:])]
        for t_, w_, h_ in cut:
            n_ = max(1, math.ceil(t_.length / 60))
            for k_ in range(n_):
                P0, P1 = (np.array(t_.interpolate(f_, normalized=True).coords[0]) for f_ in (k_ / n_, (k_ + 1) / n_)); m_ = (P0 + P1) / 2; d_ = P1 - P0; l_ = float(np.hypot(*d_))
                if l_ > .5 and 0 <= m_[0] < s.w and 0 <= m_[1] < s.w: LM['props'].append(('bar', float(m_[0]), top, float(m_[1]), math.atan2(d_[1], d_[0]), round(l_ + .4, 1), w_, h_))
        for i in np.arange(8, L - 4, 14):
            for j_ in np.arange(7, D - 3, 7):
                t_ = r + u * i + v * j_; xi, zi = int(t_[0]), int(t_[1])
                if 1 < xi < s.w - 2 and 1 < zi < s.w - 2 and K['BID'][zi, xi] == n and free[zi, xi]: V[zi, xi, 8 + int(round(base)):y] = ID['steel_dark']
        s.mark(b, '交通', '七堵車輛基地的檢修廠房，屋頂鋪滿太陽能板，股道直接通進廠內。外形依空拍照片，廠內設備為示意。', y + 3); return base
    def canopy(s, q, y, hole=None):
        K = s.K; V, ID = K['V'], K['ID']; m, sub, x0, z0 = K['cellmask'](q.difference(hole) if hole is not None and not hole.is_empty else q); m &= K['BID'][sub] == 0; z, x = np.nonzero(m); V[z + z0, x + x0, y] = ID['roof_white']; K['NOTREE'][sub] |= m; K['FINE'].append((q, m, x0, z0)); r, u, v, L, D = s.frame(q); free = ~(K['rail_'] | K['road'])
        for a in np.arange(6, L - 3, 12):
            for c in np.arange(3, D - 2, 9):
                t = r + u * a + v * c; xi, zi = int(t[0]), int(t[1])
                if 1 < xi < s.w - 2 and 1 < zi < s.w - 2 and x0 <= xi < x0 + m.shape[1] and z0 <= zi < z0 + m.shape[0] and m[zi - z0, xi - x0] and free[zi - 1:zi + 2, xi - 1:xi + 2].all(): c_ = V[zi, xi, int(8 + K['g'][zi, xi]):y]; c_[c_ == 0] = ID['steel_white']
    def raised(s, q, base, y, name):
        K = s.K; V, ID, LM = K['V'], K['ID'], s.LM; m, sub, x0, z0 = K['prism'](q, y - 1, 8, 'white', 'win_teal', typ=2, per=4, ww=3.4, fh=7, wy=(1.6, 5.4), bw_='steel_dark', bh=1, roof='roof_white'); inn = nd.binary_erosion(m, structure=np.ones((3, 3))); z, x = np.nonzero(inn); z += z0; x += x0; V[z, x, y - 1] = ID['deck_base']; V[z, x, y:y + 5] = ID['indoor']; V[z, x, y + 5] = np.where((x % 6 == 0) & (z % 6 < 2), ID['ceil_light'], ID['wall_in']); r, u, v, L, D = s.frame(q); free = ~(K['rail_'] | K['road']); K['NOTREE'][sub] |= m; K['FINE'].append((q, m, x0, z0))
        for a in np.arange(4, L - 2, 9):
            for c in np.arange(3, D - 2, 8):
                t = r + u * a + v * c; xi, zi = int(t[0]), int(t[1])
                if 1 < xi < s.w - 2 and 1 < zi < s.w - 2 and m[np.clip(zi - z0, 0, m.shape[0] - 1), np.clip(xi - x0, 0, m.shape[1] - 1)] and free[zi - 1:zi + 2, xi - 1:xi + 2].all(): c_ = V[zi, xi, int(8 + K['g'][zi, xi]):y - 1]; c_[c_ == 0] = ID['granite']
        an = math.atan2(u[1], u[0])
        for k, c in ((0, 3.2), (1, D - 3.2)):      # a lift near each long side, where the floor below is open
            for a in np.r_[L / 2, np.arange(4, L - 3, 3)]:
                t = r + u * a + v * c; xi, zi = int(t[0]), int(t[1])
                if 3 < xi < s.w - 3 and 3 < zi < s.w - 3 and inn[np.clip(zi - z0, 0, m.shape[0] - 1), np.clip(xi - x0, 0, m.shape[1] - 1)] and not V[zi - 1:zi + 2, xi - 1:xi + 2, 9 + base:y - 1].any(): LM['lifts'].append([name, round(float(t[0]), 2), round(float(t[1]), 2), round(an, 3), 8 + base, y - 8 - base, 2]); [LM['furn'].append(('lift', yy, t[0] - u[0] * .9, t[1] - u[1] * .9, an)) for yy in (8 + base, y)]; break
        c = np.array(q.centroid.coords[0]); LM['rooms'].append((name, '售票大廳', 0, float(c[0]), float(c[1]), L / 2, D / 2, an, y, 5, 2))
        h0 = len(LM['furn']); K['furnish']('tickets', 2, 2, L - 2, D - 2, y, []); got = LM['furn'][h0:]; del LM['furn'][h0:]
        for kd, yy, x_, z_, a in got:
            t = r + u * x_ + v * z_; dv = u * math.cos(a) + v * math.sin(a)
            if 0 <= int(t[0]) < s.w and 0 <= int(t[1]) < s.w and V[int(t[1]), int(t[0]), y] == ID['indoor']: LM['furn'].append((kd, y, float(t[0]), float(t[1]), math.atan2(dv[1], dv[0]) % (2 * PI)))
        s.K['sign'](q, name, y + 4.2, 1.5, '#ffffff', '#1d4f8a')
    def agenna(s, b):
        """ruin of a shipyard: bare concrete frames without a roof"""
        K = s.K; V, ID = K['V'], K['ID']; p = b['p']; base = s.base_of(p); base = int(round(np.median(K['g'][K['cellmask'](p)[1]]))) if base is None else base; o, u, v, L, D = s.frame(p); m, sub, x0, z0 = K['cellmask'](p); K['g'][sub][m] = base; K['NOTREE'][sub] |= m; K['S'][sub][m] = ID['concrete']
        for a in np.arange(2, L - 1, 7.5):
            for c in np.arange(0, D + .1, 1):
                t = o + u * a + v * min(D - .6, max(.6, c)); xi, zi = int(t[0]), int(t[1])
                if not (0 <= xi - x0 < m.shape[1] and 0 <= zi - z0 < m.shape[0] and m[zi - z0, xi - x0]): continue
                h = 11 + 5 * (1 - abs(2 * c / D - 1)); post = c % max(8, D / 4) < 1.01 or c > D - 1.2; V[zi, xi, 8 + base:8 + base + int(h)] = ID['concrete'] if post else V[zi, xi, 8 + base:8 + base + int(h)]; V[zi, xi, 8 + base + int(h) - 1] = ID['concrete']
        for c in np.arange(.6, D, max(8, D / 4)):
            for a in np.arange(2, L - 1, .8):
                t = o + u * a + v * c; xi, zi = int(t[0]), int(t[1])
                if 0 <= xi - x0 < m.shape[1] and 0 <= zi - z0 < m.shape[0] and m[zi - z0, xi - x0]: V[zi, xi, 8 + base + 10] = ID['concrete']
        s.mark(b, '景點', '阿根納造船廠遺址：1919 年的運煤碼頭貯煤場，後來作為造船廠，留下成排的混凝土骨架。'); return base
    SPEC = {'焚化爐': incinerator, '海科館主題館區': nmmst, '海洋劇場': theatre, '區域探索館': explore, '潮境智能海洋館': aquarium, '七堵車站站房': qidu, '阿根納造船廠遺址': agenna}
    # ------------------------------------------------------------ grounds: courts, tracks, playgrounds, platforms, pylons, stops
    def grounds(s):
        from c5_region import S_
        K, LM, w = s.K, s.LM, s.w; ID, S, g, BID, V = K['ID'], K['S'], K['g'], K['BID'], K['V']; X = box(s.X0, s.Z0, s.X0 + w, s.Z0 + w); loc = lambda q: shapely.transform(q, lambda c: c - [s.X0, s.Z0]); full = lambda p: p.bounds[0] > 1 and p.bounds[1] > 1 and p.bounds[2] < w - 1 and p.bounds[3] < w - 1
        K['CT'] = LM['courts']; K['quad'] = lambda n, pts: LM['quads'].append((ID[n], [(float(x), float(z)) for x, z in pts])); K['NOT'] = K['NOTREE']; take('s7_export.py', ['court'], K); ct_ = K['court']; K['court'] = lambda *a: ct_(*a) if 20 < a[2] < w - 20 and 20 < a[3] < w - 20 and (a[0] != 'fb' or 60 < a[2] < w - 60 and 60 < a[3] < w - 60) else None; done = []
        sch = [q.buffer(4) for q in s.L['school']]
        for r in S_['lu']:
            if r['class'] not in ('pitch', 'track', 'playground', 'stadium') or not r['g'].area or not r['g'].intersects(X): continue
            p = loc(r['g'].buffer(0)); tags = dict(r.get('source_tags') or []); sp = tags.get('sport') or ''; a = p.area; m = K['ras'](p); ok = ~K['road'] & (BID == 0) & ~K['water']; m &= ok
            if m.sum() < 20: continue
            if r['class'] == 'track':
                lv = float(np.median(g[m])); ring = [Polygon(h) for q in polys(p) for h in q.interiors]; inner = unary_union(ring) if ring else Polygon(); fill = K['ras'](unary_union([p, inner])) & ok; g[fill] += (lv - g[fill]) * .85; S[fill] = ID['turf_a']; S[m] = ID['track_red'] if ring or a < 6000 else ID['turf_a']; K['NOTREE'] |= fill
                if not ring and a >= 6000:      # only the outside of the track is drawn on the map: the lanes are its rim
                    q = K['ras'](p.buffer(-7.3)) & ok; S[m & ~q] = ID['track_red']
                for q in polys(unary_union([p, inner])):
                    for k in range(1, 6): c = q.buffer(-1.22 * k); [s.ring(t, 5, 0) for t in polys(c)]
                continue
            if r['class'] == 'playground': lv = np.median(g[m]); g[m] = lv; S[m] = ID['track_blue' if int(a) % 2 else 'infield']; K['NOTREE'] |= m; s.play(p, 8 + lv); continue
            if r['class'] == 'stadium': continue
            o, u, v, L, D = s.frame(p); ang = math.atan2(u[1], u[0]); c = np.array(p.centroid.coords[0]); name = (r['name'] or s.owner(p)) or '球場'
            if 'basketball' in sp or sp == 'multi' or not sp and 330 < a < 1700:
                n = max(1, min(4, int(round(a / 560)))); along = L / n >= D * .9 or n == 1; i0 = len(done)
                for i in range(n):      # courts side by side along the longer edge of the ground
                    if n == 1: q, l_, d_, an = c, L, D, ang
                    else: q = o + u * L * (i + .5) / n + v * D / 2; l_, d_, an = (L / n, D, ang) if L / n > D else (D, L / n, ang + PI / 2)
                    k = min(1., (l_ - 2) / 28, (d_ - 1.6) / 15)
                    if k > .55: K['court']('bk', f'{name}{i + 1 if n > 1 else ""}', float(q[0]), float(q[1]), an, round(28 * k, 1), round(15 * k, 1), 'court_blue' if (i + int(a)) % 2 else 'court_green')
            elif 'tennis' in sp:
                n = max(1, int(round(min(L / 17, a / 560)))) if L > D * 1.1 and D > 28 else max(1, int(round(a / 620)))
                for i in range(min(n, 6)): q = o + u * L * (i + .5) / n + v * D / 2 if n > 1 else c; K['court']('tn', f'{name}{i + 1 if n > 1 else ""}', float(q[0]), float(q[1]), ang + (PI / 2 if n > 1 else 0), 23.77, 10.8, 'court_green')
            elif 'volleyball' in sp: K['court']('vb', name, float(c[0]), float(c[1]), ang, 18, 9, 'court_blue')
            elif 'badminton' in sp: K['court']('bd', name, float(c[0]), float(c[1]), ang, 13.4, 6.1, 'court_green')
            elif 'baseball' in sp: lv = np.median(g[m]); g[m] += (lv - g[m]) * .8; S[m] = ID['turf_a']; q = K['ras'](p.intersection(Point(o).buffer(34))) & ok; S[q] = ID['infield']; K['NOTREE'] |= m
            elif a > 2600 and ('soccer' in sp or 'athletics' in sp or not sp): lv = np.median(g[m]); g[m] += (lv - g[m]) * .8; S[m] = ID['turf_b']; K['NOTREE'] |= m; k = min(1, (L - 4) / 100, (D - 3) / 64); k > .4 and K['court']('fb', name, float(c[0]), float(c[1]), ang, round(100 * k, 1), round(64 * k, 1), 'turf_a')
            else: S[m] = ID['court_green']; g[m] += (np.median(g[m]) - g[m]) * .8; K['NOTREE'] |= m
        # railway platforms
        for r in S_['inf']:
            c = r['class']
            if r['g'].geom_type == 'Point':
                x, z = r['g'].x - s.X0, r['g'].y - s.Z0
                if not (2 < x < w - 2 and 2 < z < w - 2): continue
                xi, zi = int(x), int(z)
                if c == 'power_tower': s.pylon(x, z)
                elif BID[zi, xi] or K['water'][zi, xi]: continue
                elif c == 'bus_stop': s.stop(x, z, r['name'])
                elif c in ('toilets', 'viewpoint', 'information', 'artwork', 'bicycle_rental', 'charging_station', 'communication_tower', 'gate', 'bench'): s.point(c, x, z, r['name'])
            elif c == 'platform' and r['g'].area > 300 and r['g'].intersects(X):
                p = loc(r['g'].buffer(0)); m = K['ras'](p) & (BID == 0)
                if m.sum() < 30: continue
                lv = float(np.median(g[m])) + 1; g[m] = lv; S[m] = ID['tilepave']; K['NOTREE'] |= m; K['rail_'] &= ~m; K['road'] &= ~m; o, u, v, L, D = s.frame(p); an = math.atan2(u[1], u[0])
                for q in polys(p): s.ring(q.buffer(-.9), 22, 1)
                spine = polys(p.buffer(-1.5)); long = [t for t in np.arange(8, L - 6, 8)]
                for t in long:      # shelters follow the middle line of curved platforms
                    cr = LineString([o + u * t - v * 30, o + u * t + v * (D + 30)]).intersection(p); cr = max(lines(cr), key=lambda q: q.length, default=None)
                    if cr is not None and cr.length > 2.6: q = cr.interpolate(.5, normalized=True); s.prop('platroof', q.x, q.y, an, 8 + lv, round(min(cr.length, 9) - .6, 1))
        import sites; sites.run(s)
        s.K['rail'] = K['rail_']
    def ring(s, q, d, c):
        for h in [q.exterior, *q.interiors] if q.geom_type == 'Polygon' and not q.is_empty else []:
            P = np.array(h.simplify(.15).coords)
            for a, b in zip(P[:-1], P[1:]): 1 < a[0] < s.w - 1 and 1 < a[1] < s.w - 1 and 1 < b[0] < s.w - 1 and 1 < b[1] < s.w - 1 and s.LM['lines'].append([a[0], a[1], b[0], b[1], d, c])
    def owner(s, p, tail='球場', far=6):
        from c5_region import S_
        x, z = p.centroid.x + s.X0, p.centroid.y + s.Z0
        for r in S_['lu']:
            if r['name'] and r['class'] in ('school', 'college', 'university', 'park') and r['g'].area and r['g'].distance(Point(x, z)) < far and (tail or r['class'] != 'park'): return r['name'].split(' ')[0] + tail
        return ''
    def play(s, p, y):
        o, u, v, L, D = s.frame(p); an = math.atan2(u[1], u[0]); kinds = ['slide', 'swing', 'seesaw', 'climbf', 'spring', 'spring']; q = p.buffer(-1.6)
        for i, k in enumerate(kinds):
            t = o + u * L * ((i % 3) + .5) / 3 + v * D * (.3 if i < 3 else .74)
            if q.contains(Point(t)): s.prop(k, t[0], t[1], an, y)
    def pylon(s, x, z):
        from c5_region import S_
        if not s.K['BID'][int(z), int(x)]: s.LM.setdefault('pyl', []).append((x, z)); s.K['NOTREE'][max(0, int(z) - 4):int(z) + 5, max(0, int(x) - 4):int(x) + 5] = 1
    def stop(s, x, z, n):
        e, loc, md, cf, cr, cw = s.ed; k = np.nonzero(~cf & ~cr & (md != 4) & (cw > 4))[0]
        if not len(k): return
        d = shapely.distance(loc[k], Point(x, z)); i = k[d.argmin()]
        if d.min() > 30: return
        c = np.array(loc[i].coords); u = c[1] - c[0]; u = u / max(1e-6, np.hypot(*u)); v = np.array([-u[1], u[0]]); q = c[0] + u * ((np.array([x, z]) - c[0]) @ u); sd = 1 if (np.array([x, z]) - q) @ v > 0 else -1; t = q + v * sd * (cw[i] / 2 + 1.1); xi, zi = int(t[0]), int(t[1])
        if not (2 < xi < s.w - 3 and 2 < zi < s.w - 3) or s.K['BID'][zi, xi] or s.K['water'][zi, xi]: return
        s.prop('busstop', t[0], t[1], math.atan2(-v[1] * sd, -v[0] * sd)); y = 8 + float(s.K['g'][zi, xi]); f = -v * sd; s.LM['signs'].append(dict(t=(n or '公車站')[:12], p=[round(float(t[0] + f[0] * .09), 2), round(y + 2.35, 2), round(float(t[1] + f[1] * .09), 2)], a=round(math.degrees(math.atan2(f[0], f[1])), 1), w=1.1, h=.34, c='#ffffff', b='#1d4f8a', v=0))
    def point(s, c, x, z, n):
        a = 0.
        if s.K['road'][int(z), int(x)]: return
        k = {'toilets': 'wc', 'viewpoint': 'deckview', 'information': 'infob', 'artwork': 'sculp', 'bicycle_rental': 'bikes', 'charging_station': 'charger', 'communication_tower': 'mast', 'gate': None, 'bench': 'bench'}[c]
        if k: s.prop(k, x, z, a)
        if c == 'viewpoint' and n: s.LM['marks'].append(dict(n=n, x=x, z=z, y=10 + float(s.K['g'][int(z), int(x)]), c='景點', t='觀景點。'))
