"""Real street names along the centre lines (OpenStreetMap through Overture Maps), for the name plates and the night market."""
import json, pickle, re
from common import GEO

K = pickle.load(open(f'{GEO}/s4a.pkl', 'rb')); names, segs = [], []
for p in K['pieces']:
    n = p['s'].get('name')
    if not n or p['s']['foot'] or not re.search('[路街巷弄]$', n) or len(n) > 9: continue
    if n not in names: names.append(n)
    c = list(p['ln'].coords)
    for a, b in zip(c, c[1:]): segs += [names.index(n), *[round(v * 4) for v in (*a, *b)], round(p['s']['w'] * 4)]
json.dump(dict(src='© OpenStreetMap contributors (ODbL), Overture Maps 2026-12', n=names, s=segs), open('harbour/streets.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(names), 'names', len(segs) // 6, 'segments')
