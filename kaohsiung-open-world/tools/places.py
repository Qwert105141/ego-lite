"""public places of Overture (schools, temples, libraries, markets, stations ...) per zone -> gen/places.json: [name, kind, x, z]"""
import pyarrow.parquet as pq, shapely, sys, json, collections, re
sys.path.insert(0, 'gen'); from zones import *
t = pq.read_table('work/geo/place.parquet', columns=['geometry', 'confidence', 'names', 'basic_category', 'taxonomy', 'operating_status']).to_pylist()
c = collections.Counter(); out = {z: [] for z in ZONES}
for r in t:
    g = shapely.from_wkb(r['geometry']); gx, gz = (g.x - LON0) * MLON, (LAT0 - g.y) * MLAT
    for k, (n, a, b, w, d) in ZONES.items():
        if a < gx < a + w and b < gz < b + d: out[k].append([(r['names'] or {}).get('primary'), r['basic_category'], round(gx - a, 1), round(gz - b, 1), round(r['confidence'], 2), r['operating_status']]); c[r['basic_category']] += 1; break
if len(sys.argv) > 1: print(c.most_common(140))
json.dump(out, open('work/geo/places_all.json', 'w'), ensure_ascii=False)
PAT = [('廟宇', r'^[\u4e00-\u9fff]{2,9}(宮|廟|寺|殿|壇|祠|佛堂|講堂|精舍)$'), ('教會', r'^[\u4e00-\u9fff]{3,14}(教會|教堂|禮拜堂)$'), ('學校', r'^(高雄(市立|市)?)?[\u4e00-\u9fff]{2,9}(國小|國中|高中|國民小學|國民中學|高級中學|大學|幼兒園|高職|高工|海事)$'), ('圖書館', r'^[\u4e00-\u9fff]{2,14}(圖書館|分館|總館|文化中心|活動中心|社教館)$'), ('博物館', r'^[\u4e00-\u9fff]{2,14}(博物館|美術館|文物館|故事館|紀念館|展示館|戲院|影城)$'), ('市場', r'^[\u4e00-\u9fff]{2,8}(市場|夜市|商圈)$'), ('醫療', r'^[\u4e00-\u9fff]{2,14}(醫院|衛生所)$'), ('車站', r'^[\u4e00-\u9fff0-9]{2,10}(站|車站|輪渡站|碼頭)$'), ('公園', r'^[\u4e00-\u9fff]{2,10}(公園|廣場|綠地|森林公園|濕地)$'), ('古蹟', r'^[\u4e00-\u9fff]{2,14}(舊址|砲台|故居|古厝|洋行|遺址|牌樓|古蹟|燈塔|紀念碑)$'), ('公務', r'^[\u4e00-\u9fff]{2,14}(區公所|戶政事務所|消防分隊|消防隊|郵局|地政事務所|稅捐稽徵處|海關)$')]
BAD = re.compile('海軍|陸軍|空軍|國軍|軍港|營區|陸戰|憲兵|監獄|看守所|停車|公廁|廁所|加油|租|店|民宿|飯店|旅館|鐵板|火鍋|咖啡')
res = {}; NEW = ('z9', 'z10', 'z11', 'z12', 'z13', 'z14')
for z, L in out.items():
    seen, q = {}, []
    for n, k, x, y, cf, st in sorted(L, key=lambda e: -e[4]):
        n = (n or '').replace('臺', '台').strip(); n = re.split(r'[ (（|｜/-]', n)[0]
        if cf < .5 or st not in (None, 'open') or BAD.search(n): continue
        if z in NEW and (sum(e[2] == x and e[3] == y for e in L) > 2 or re.search('加水|冷飲|長照', n)): continue      # several places on one spot = only the middle of the district
        for kind, p in PAT:
            if re.match(p, n):
                b = re.sub('^高雄(市立|市)?', '', n)
                if b in seen and any((x - u) ** 2 + (y - v) ** 2 < 400 ** 2 for u, v in seen[b]): break
                seen.setdefault(b, []).append((x, y)); q.append([n, kind, x, y]); break
    res[z] = q
if len(sys.argv) > 1:
    for z in res: print(z, len(res[z]), ' '.join(f'{n}@{x:.0f},{y:.0f}' for n, k, x, y in res[z]))
json.dump(res, open('gen/places.json', 'w'), ensure_ascii=False)
