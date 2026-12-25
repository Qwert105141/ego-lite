from common import *
import collections
inf=load('infrastructure',0); print(ZID, dict(collections.Counter(r['class'] for r in inf).most_common(60)))
for r in inf:
    if r['class'] in ('generator','chimney','silo','lighthouse','crane','ferry_terminal','water_tower','tower','communication_tower','observation','windmill','cooling_tower','gasometer','monument','viewpoint','stop_position','weir') and (r['class']!='generator' or r['g'].area>0 or 'wind' in str(r.get('source_tags'))): c=r['g'].centroid; print(' ',r['class'],r['name'],int(c.x),int(c.y),int(r['g'].area),str(r.get('source_tags'))[:160])
lu=load('land_use',0); print(ZID,'LU',dict(collections.Counter(r['class'] for r in lu).most_common(40)))
print([ (r['class'],r['name'],int(r['g'].centroid.x),int(r['g'].centroid.y)) for r in lu if r['class'] in('pitch','track') and r['g'].area>150][:40])
print(pq.read_schema(f'{ROOT}/infrastructure.parquet').names)
