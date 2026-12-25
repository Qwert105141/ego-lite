import json,urllib.request,sys,rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from PIL import Image
sys.path.insert(0,'gen'); from zones import *
q={"collections":["sentinel-2-l2a"],"bbox":[120.25,22.52,120.37,22.64],"datetime":"2026-09-01T00:00:00Z/2026-12-25T00:00:00Z","query":{"eo:cloud_cover":{"lt":25}},"limit":20,"sortby":[{"field":"properties.datetime","direction":"desc"}]}
r=json.load(urllib.request.urlopen(urllib.request.Request('https://earth-search.aws.element84.com/v1/search',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'}),timeout=60))
for f in r['features']: print(f['id'],f['properties']['eo:cloud_cover'])
f=r['features'][[i for i,f in enumerate(r['features']) if f['id'].startswith('S2B_50QRL_20261130')][0]]; u=f['assets']['visual']['href']; print(u)
d=rasterio.open('/vsicurl/'+u)
for z in ZONES:
    la1,lo0,la0,lo1=bounds(z); b=transform_bounds('EPSG:4326',d.crs,lo0,la0,lo1,la1); w=from_bounds(*b,d.transform); a=d.read(window=w).transpose(1,2,0); print(z,a.shape); Image.fromarray(a).resize((ZONES[z][3]//3,ZONES[z][4]//3),3).save(z+'.png')
