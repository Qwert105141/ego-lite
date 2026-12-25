import pyarrow.parquet as pq,shapely,sys
sys.path.insert(0,'gen'); from zones import *
t=pq.read_table('work/geo/%s.parquet'%sys.argv[1]).to_pylist()
def zone(x,y):
    gx,gz=(x-LON0)*MLON,(LAT0-y)*MLAT
    for k,(n,a,b,w,d) in ZONES.items():
        if a<gx<a+w and b<gz<b+d: return k,int(gx-a),int(gz-b)
o={}
for r in t:
    n=(r['names'] or {}).get('primary'); g=shapely.from_wkb(r['geometry']); c=g.centroid; k=zone(c.x,c.y)
    if n and k: o.setdefault(k[0],[]).append(f"{n}@{k[1]},{k[2]}"+(f":{r.get('num_floors') or ''}F{r.get('height') or ''}" if r.get('num_floors') or r.get('height') else '')+('/'+r['class'] if r.get('class') and len(sys.argv)>2 else ''))
    elif k and (r.get('num_floors') or r.get('height')): o.setdefault(k[0],[]).append(f"?@{k[1]},{k[2]}:{r.get('num_floors') or ''}F{r.get('height') or ''}")
for k in sorted(o): print(k,' ; '.join(o[k]))
