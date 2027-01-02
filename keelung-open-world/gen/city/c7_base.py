"""Brings everything together in web/base.json: list of packs, names of blocks, marks and courts of the whole city."""
import glob, json, re, sys
from src import *
from reuse import GEN
WEB = os.path.join(os.path.dirname(GEN), 'web'); b = json.load(open(f'{WEB}/base.json')); IX = pickle.load(open(f'{CD}/arr/index.pkl', 'rb')); b['names'] = json.load(open(f'{GEN}/names.json')); b['furn'] = json.load(open(f'{GEN}/furn.json'))
H0 = f'{CD}/arr/harbour_base.json'
if not os.path.exists(H0): json.dump(dict(marks=b['marks'], courts=b['courts'], roads=b['roads']), open(H0, 'w'), ensure_ascii=False)
h = json.load(open(H0)); b['packs'] = sorted([int(v) for v in re.findall(r'p_(-?\d+)_(-?\d+)', os.path.basename(f))[0]] for f in glob.glob(f'{WEB}/city/p_*.json'))
import places as PL
seen = {m['n'] for m in h['marks']}; M = list(h['marks']); C = list(h['courts']); MEET = re.compile('會堂|活動中心')
for k in sorted(IX):
    for m in IX[k]['marks']:
        if m['n'] and m['n'] not in seen and m['n'] not in PL.BAD and not MEET.search(m['n']): seen.add(m['n']); M.append(m)
    C += IX[k]['courts']
new, T = PL.places(seen, pickle.load(open(f'{CD}/arr/build.pkl', 'rb'))); M += new
HAND = {'大武崙砲台': ('景點', '大武崙山頂的清代、日治砲台遺址。石牆與空地依空拍照片定位，樹林下的砲座與營舍遺構為示意。'), '槓子寮砲台': ('景點', '槓子寮山稜線上的日治時期砲台遺址。空地、步道與建物依空拍照片定位，砲座數量與形式為示意。'), '低砲台砲座區': ('景點', '深澳坑砲台的低砲台。空地與步道依空拍照片定位，砲座為示意。'), '高砲台砲座區': ('景點', '深澳坑砲台的高砲台。空地與步道依空拍照片定位，砲座為示意。'),
    '潮境公園': ('景點', '八斗子海邊的大草坪。半圓看臺、圓形舞台、步道與海堤依空拍照片建置；飛天掃帚、鸚鵡螺溜滑梯與魚群雕塑的造型參考公開照片，位置為概略。'), '寄居蟹廣場': ('景點', '潮境公園北側的圓形廣場，有半圓看臺、圓形舞台與鸚鵡螺溜滑梯。'), '和平島公園': ('景點', '和平島北岸的地質公園，有海蝕平台、環山步道、海水池與遊客中心。'), '和平島遊客中心': ('景點', '和平島公園入口的遊客中心。旁邊有礁岩圍成的海水池、沙灘、圓形的漫郵廣場與大草坪，都依空拍照片建置。'), '留夏沙灘': ('景點', '和平島公園海水池旁的人工沙灘與遮陽棚。')}
M.append(dict(n='情人湖', x=-2984, z=838, y=90, c='景點', t='安樂區山谷裡的小湖，湖邊有觀景平台。湖面範圍依國土測繪圖。'))
for m in M:
    if m['n'] in HAND: m['c'], m['t'] = HAND[m['n']]
for m in M:
    if 'd' not in m:
        p = Point(m['x'], m['z']); d = next((k for k, g in T.items() if g.contains(p)), None)
        if d: m['d'] = d
    if m['c'] == '公共設施': m['c'] = '水電環保' if '焚化' in m['n'] else '圖書文化'
b['dist'] = [[k, [int(v) for c in max(polys(g.simplify(30)), key=lambda q: q.area).exterior.coords for v in c]] for k, g in T.items()]; b['marks'] = M; b['courts'] = C; b.pop('roads', None); json.dump(b, open(f'{WEB}/base.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(b['packs']), 'packs', len(M), 'marks', len(C), 'courts', os.path.getsize(f'{WEB}/base.json') >> 10, 'KB')
