"""The directory of places of the city: schools, hospitals, police and fire stations, offices, libraries, markets, parks, stations, interchanges, waterworks, temples, mountains, with their district.

Names as they stand on the map; private businesses, military sites and obviously made-up names are left out."""
import re
from src import *
KU = ['七堵區', '安樂區', '中山區', '仁愛區', '信義區', '中正區', '暖暖區']
BAD = {'Amungus', '台灣豬腳', '室內不能拍照，沒持香不能拜拜', '偶然天堂', '蕨類盆栽', '小操場', '大操場', '前庭', '後庭', '中庭', '圓盤型鞦韆', '操場', '籃球場', '網球場', '後操場', '跑道', '遊戲塔', '觀景台', '土地公廟', '大殿', '舊大殿', '山門', '功德堂', '舊功德堂', '覺皇寶殿', '內寮𠅘', '安樂社區攀爬樂園', '基隆市早起會', '躲貓貓涵管', '廟埕', '變電所', '開關場', '體育館', '圖書館', '三角公園', '兒童遊樂場', '分館', '一線天', '石階梯步道', '夢泉', '姜子寮絕壁˙', '地下停車場', '陽明山國家公園', '海科館站', '主恩兒童之家', '佛山太平早起會', '基隆市公車處舊址', '財團法人 中華基督教碇內浸信會', '公園', '社區公園'}
KINDS = [      # category, kind, layer, classes, pattern
    ('學校', '學校', 'land_use', ('school', 'college', 'university'), None),
    ('醫療', '醫院', 'land_use', ('hospital', 'military_hospital'), None),
    ('運動公園', '公園', 'land_use', ('park', 'garden', 'recreation_ground', 'stadium', 'plaza'), '公園|廣場|田徑場|體育館|森林|活動區|溜冰場|步道|砲台|炮台|海灣'),
    ('運動公園', '球場', 'land_use', ('pitch',), '棒球場|基隆市立|棒壘'),
    ('市場', '市場', 'land_use', ('commercial', 'retail'), '市場'),
    ('宗教', '宗教場所', 'land_use', ('religious', 'cemetery', 'grave_yard'), None),
    ('交通', '車站', 'infrastructure', ('railway_station',), None),
    ('交通', '轉運站', 'infrastructure', ('bus_station',), None),
    ('交通', '交流道', 'infrastructure', ('motorway_junction',), '交流道$'),
    ('交通', '停車場', 'infrastructure', ('parking',), '立體停車場|公有'),
    ('水電環保', '變電所', 'infrastructure', ('substation',), '..變電所'),
    ('水電環保', '水利設施', 'infrastructure', ('weir', 'dam'), None),
    ('水電環保', '水電環保設施', 'land_use', ('industrial',), '水資源|抽水站|淨水|配電|發電'),
    ('景點', '觀景點', 'infrastructure', ('viewpoint', 'observation'), None),
    ('景點', '海灘', 'land', ('beach',), None),
    ('山', '山峰', 'land', ('peak',), '山$|峰$|尖$|岩$'),
]
BK = dict(school=None, uni=None, gov=('機關里民', '機關'), library=('圖書文化', '圖書館'), museum=('圖書文化', '展館'), police=('警政消防', '警察機關'), fire=('警政消防', '消防隊'), market=('市場', '市場'), sport=('運動公園', '運動設施'), temple=('宗教', '廟宇'), church=('宗教', '教會'), hospital=('醫療', '醫院'), station=('交通', '車站'), depot=('交通', '車輛機構'), plant=('水電環保', '水電環保設施'), crem=('宗教', '殯葬設施'), parking=('交通', '停車場'))
def places(have, build, skip_home=True):
    """have: names already on the map. -> list of marks"""
    T, CITY = bound(); out = []; seen = set(have); near = {}
    def ku(p):
        for k, g in T.items():
            if g.contains(p): return k
        return min(T, key=lambda k: T[k].distance(p))
    def add(n, c, kind, p):
        n = re.sub(r'[˙\s]+', ' ', n or '').strip()
        if not n or n in BAD or not re.search('[\u4e00-\u9fff]{2}', n) or len(n) > 22 or re.search('廢|請勿|預定|基地|自助|便利|廁|早起會|管理委員|營區|國軍|後備|憲兵|海軍|陸軍|軍火|機房|台船|司令', n): return
        if not CITY.buffer(150).contains(p) or n in seen: return
        for m in near.get(c, []):      # the same thing under two names
            if np.hypot(m['x'] - p.x, m['z'] - p.y) < 60 and (n[:2] == m['n'][:2] or n[-3:] == m['n'][-3:] or kind == '學校'): return
        seen.add(n); q = ku(p); m = dict(n=n, x=round(p.x, 1), z=round(p.y, 1), c=c, d=q, t=f'{q}，{kind}。'); out.append(m); near.setdefault(c, []).append(m)
    for c, kind, lay, cls, rx in KINDS:
        R = sorted((r for r in load(lay) if r.get('class') in cls and r.get('name')), key=lambda r: -r['g'].area)
        for r in R:
            if rx and not re.search(rx, r['name']): continue
            k = '幼兒園' if '幼兒園' in r['name'] else kind; add(r['name'] + ('車站' if kind == '車站' else ''), c, k, r['g'].representative_point())
    for b in sorted(build, key=lambda b: -b['a']):
        if not isinstance(b['n'], str) or not BK.get(b['k']): continue
        c, kind = BK[b['k']]; n = b['n']
        if re.search('會堂|活動中心|公所|行政大樓', n): c, kind = '機關里民', '里民與行政設施'
        elif '郵局' in n: kind = '郵局'
        elif '衛生所' in n: c, kind = '醫療', '衛生所'
        add(n, c, kind, b['p'].representative_point())
    return out, T
