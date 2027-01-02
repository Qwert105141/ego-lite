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
for m in M:
    if 'd' not in m:
        p = Point(m['x'], m['z']); d = next((k for k, g in T.items() if g.contains(p)), None)
        if d: m['d'] = d
    if m['c'] == '公共設施': m['c'] = '水電環保' if '焚化' in m['n'] else '圖書文化'
b['dist'] = [[k, [int(v) for c in max(polys(g.simplify(30)), key=lambda q: q.area).exterior.coords for v in c]] for k, g in T.items()]; b['marks'] = M; b['courts'] = C; b.pop('roads', None); json.dump(b, open(f'{WEB}/base.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(b['packs']), 'packs', len(M), 'marks', len(C), 'courts', os.path.getsize(f'{WEB}/base.json') >> 10, 'KB')
