"""Buildings: outlines of the national e-map, joined with the names, classes and floor counts of Overture; heights from shadows elsewhere."""
from common import *
import pickle, math, collections
from PIL import Image
from scipy import ndimage as nd
from shapely.strtree import STRtree
from s2_shadow import run, PER
import harbour as HB
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(717); A = np.load(f'{GEO}/s4a.npz'); K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); P1 = np.asarray(Image.open(f'{GEO}/P1.png').convert('RGB')).astype('f4'); lu = load('land_use'); inf = load('infrastructure')
water, road, tun, cut = A['water'], A['road'], A['tun'], A['cut']; B = []
KNOWN = {'漢來新世界中心': 42, '國立中山大學': 6, '高雄港務警察總隊': 4, '阮綜合醫院': 12, '旗津醫院': 5, '台灣領航大樓': 26, '台灣領袖企業大樓': 26, '海洋帝國': 32, '凱悅': 40, '大立百貨B館': 9, '高雄國軍英雄館': 9, '統帥大廈': 13, '城市商旅駁二館': 12, '港灣麗池': 24, '海洋美景': 24, '高雄港旅運大樓': 7, '臺灣港務公司高雄港分公司': 5, '柏林愛樂': 15, '長榮海景大樓': 24, '海邊幸福公寓': 14, '中鋼會館': 13, '前鎮漁港船員會館': 6, '高雄區漁會大樓': 9, '南部災害備援中心': 6, '東南水泥大樓': 12, '原高雄國賓大飯店': 0, '高雄市立旗津醫院': 6, '諾貝爾': 32, '漢王洲際飯店': 12, '翰品酒店': 13, '五福白宮名廈': 8, '中華財經廣場': 25, '亞太電信大樓': 14, '大元國際大樓': 14, '國泰人壽鹽埕商業大樓': 15, '高雄港港史館': 2, '高雄武德殿': 2, '旗後砲台': 1, '展示館': 2, '彩虹教堂': 1, '舊打狗驛故事館': 1, '哈瑪星台灣鐵道館': 2, '漁業署本部': 7, '好市多': 4, '高字塔': 8, '高雄港 VTC 塔台': 1, '船舶交通服務中心': 1, '打狗英國領事館官邸': 2, '前鎮觀光漁市': 2, '旗津魚市場': 2, '高雄佛教堂': 3, '光榮碼頭': 1, '真愛碼頭': 1, '鼓山輪渡站': 2, '旗津輪渡站': 2, '澎湖輪旅客中心': 2, '夢時代購物中心': 9, 'Live Warehouse': 2, '棧拾庫 KW10': 2, '中洲輪渡站': 2}
def med(p):
    x0, z0, x1, z1 = [int(v) for v in p.bounds]; x0, z0 = max(0, x0), max(0, z0); m = ras(p.buffer(-.8), w=x1 - x0 + 2, d=z1 - z0 + 2, x0=x0, z0=z0); a = P1[z0:z0 + m.shape[0], x0:x0 + m.shape[1]]; m = m[:a.shape[0], :a.shape[1]]
    return np.median(a[m], 0) if m.any() else np.array([140, 140, 140.])
def roofc(c):
    r, g, b = c; l = (r + g + b) / 3
    if r > b + 22 and r > g + 10: return 'roof_orange' if g > b + 4 and l > 115 else 'roof_red'
    if b > r + 34 and b > g + 6: return 'roof_blue'
    if g > r + 16 and g > b + 3: return 'roof_green'
    if l > 185: return 'roof_white'
    if l > 145: return 'roof_tin' if rng.random() < .55 else 'roof_gray'
    return 'roof_gray'
U = lambda q: unary_union([r['g'].buffer(0) for r in q if r['g'].area > 0])
port = U([r for r in lu if r['class'] in ('industrial', 'brownfield', 'construction', 'railway')] + [r for r in inf if r['class'] in ('pier', 'plant')]); mil = U([r for r in lu if r['subtype'] == 'military' or '海軍' in (r['name'] or '')]); edu = U([r for r in lu if r['class'] in ('school', 'university', 'college')])
yards = unary_union([Polygon(q).buffer(0) for q, _ in HB.YARDS]); tanks = U([r for r in inf if r['class'] in ('storage_tank', 'silo', 'gasometer')])
for q in (port, mil, edu, yards, tanks): shapely.prepare(q)
INN = WIN.buffer(-4, join_style='mitre'); O = pickle.load(open(f'{GEO}/s0.pkl', 'rb')); M = [r for r in load('building') if r['g'].area > 8 and r['g'].is_valid and WIN.contains(r['g'].centroid)]; T = STRtree([r['g'] for r in M]); hitM = set(); rows = []
for p in O:
    r = None; ix = T.query(p)
    if len(ix):
        a = [p.intersection(M[i]['g']).area for i in ix]; hitM.update(int(i) for i, v in zip(ix, a) if v > .25 * M[i]['g'].area); w_ = [(v / min(p.area, M[i]['g'].area) > .55) * (1 + 3 * (M[i]['name'] is not None) + 2 * (M[i]['num_floors'] is not None)) * v for i, v in zip(ix, a)]; j = int(np.argmax(w_)); r = M[ix[j]] if w_[j] > 0 else None
    rows.append((p, r, 'map'))
used = collections.Counter()
for i, r in enumerate(M):      # what the e-map does not have yet; machine-traced container stacks are left out
    if i in hitM: continue
    c = r['g'].centroid
    if not r['name'] and (r['g'].area < 35 or yards.contains(c) and not r['class'] or tanks.intersects(c.buffer(6))): continue
    for q in polys(r['g'].buffer(0)): rows.append((q, r, 'osm'))
rows.sort(key=lambda t: -(t[1] is not None and t[1]['name'] is not None) * 1e6 - t[0].area); bid = np.zeros((D, W), 'i4')
for p, r, src in rows:
    n = r['name'] if r else None; cl = r['class'] if r else None
    if n:
        used[n] += 1
        if used[n] > (3 if src == 'osm' else 1) : n = None
    if cl in ('storage_tank', 'silo'): continue
    p = Polygon(p.exterior).buffer(0).simplify(.75)
    if p.geom_type != 'Polygon' or p.area < 11: continue
    if not INN.contains(p):
        p = p.intersection(INN)
        if p.geom_type != 'Polygon' or p.area < 60: continue
    x0, z0, x1, z1 = [int(v) for v in p.bounds]; m = ras(p, w=x1 - x0 + 2, d=z1 - z0 + 2, x0=x0, z0=z0); sub = np.s_[z0:z0 + m.shape[0], x0:x0 + m.shape[1]]; t = m.sum()
    if t < 6 or (bid[sub][m] > 0).mean() > .3 or water[sub][m].mean() > (.8 if n else .3) or (tun | cut)[sub][m].mean() > .1 or not n and road[sub][m].mean() > .5: continue
    ce = p.representative_point(); a = p.area
    if tanks.contains(ce) and not n: continue
    if n and n[-1] in '廟宮寺堂殿祠' and cl != 'church' and not any(q in n for q in ('武德', '教堂', '體育', '學堂')) or cl in ('temple', 'shrine'): k = 'temple'
    elif cl in ('church', 'cathedral'): k = 'church'
    elif mil.contains(ce): k = 'mil'
    elif cl in ('school', 'university', 'dormitory', 'library', 'college') or edu.contains(ce): k = 'school'
    elif cl in ('industrial', 'warehouse', 'hangar', 'garage') or port.contains(ce): k = 'port'
    elif cl in ('roof', 'shed', 'service', 'shelter', 'carport'): k = 'shed'
    elif a > 900 and p.area / p.minimum_rotated_rectangle.area > .82 and not n: k = 'port?'
    else: k = 'town'
    f = (r['num_floors'] or (r['height'] / 3.4 if r['height'] else None)) if r and (src == 'osm' or n or p.intersection(r['g']).area > .5 * p.area) else None; f = f or KNOWN.get(n)
    B.append(dict(p=p, f=f, k=k, n=n, c=med(p), src=src, a=a, est=not f)); bid[sub][m & (bid[sub] == 0)] = len(B)
todo = [i for i, b in enumerate(B) if not b['f']]
for i in todo:
    b = B[i]; s, n = run(b['p'], bid, i + 1); b['sh'] = s if n else None
# a wall-to-wall house takes the typical height of its row
C = np.array([b['p'].centroid.coords[0] for b in B]); from scipy.spatial import cKDTree
okk = [i for i in todo if B[i]['sh'] is not None and B[i]['sh'] > 1.5]; tr = cKDTree(C[okk]) if okk else None
for i in todo:
    b = B[i]; s, a, k = b['sh'], b['a'], b['k']
    if s is None or s < 1.6: near = [B[okk[j]]['sh'] for j in np.atleast_1d(tr.query(C[i], k=min(6, len(okk)))[1])] if tr else [6.]; s = float(np.median(near)) if k == 'town' and a > 30 else None
    f = s / PER if s else 2
    if k == 'port?': b['k'] = k = 'town' if f > 5.5 else 'port'
    if k in ('port', 'mil'): f = np.clip(f, 1, 5) if s else (2 if a > 200 else 1)
    elif k == 'school': f = np.clip(f, 2, 9) if s and a > 200 else 3 if a > 200 else 1
    elif k in ('temple', 'church'): f = 2
    elif k == 'shed': f = 1
    elif b['n'] and a < 600: f = np.clip(f, 1, 5)
    else: f = np.clip(f + rng.uniform(-.5, .5), 1, 6 if a < 90 else 9 if a < 170 else 16 if a < 320 else 26)
    b['f'] = float(f)
for b in B: b['f'] = max(1, int(round(b['f']))); b['roof'] = roofc(b['c'])
if ZID == 'i6':      # paint and shade on the runway, the taxiways and the aprons are not buildings
    _u = unary_union([r['g'].buffer({'runway': 31, 'taxiway': 12}[r['class']]) if r['g'].area == 0 else r['g'] for r in inf if r.get('subtype') == 'airport' and (r['class'] == 'apron' or r['class'] in ('runway', 'taxiway') and r['g'].area == 0)])
    B = [b for b in B if b['p'].intersection(_u).area < .25 * b['p'].area or b['n']]
pickle.dump(B, open(f'{GEO}/s5.pkl', 'wb')); print(ZID, 'buildings', len(B), dict(collections.Counter(b['k'] for b in B)), dict(collections.Counter(b['src'] for b in B)), 'edges', sum(len(b['p'].exterior.coords) - 1 for b in B), 'floors', np.percentile([b['f'] for b in B], [10, 50, 90, 99, 100]) if B else '', flush=True)
