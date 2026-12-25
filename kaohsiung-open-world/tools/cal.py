from s2_shadow import *
import pickle
from shapely.strtree import STRtree
O=pickle.load(open(f'{GEO}/s0.pkl','rb')); T=STRtree(O); K=[]
for r in load('building'):
    if not r['num_floors'] and not r['height']: continue
    if not WIN.buffer(-60).contains(r['g']): continue
    f=r['num_floors'] or r['height']/3.4
    c=[(O[i].intersection(r['g']).area,i) for i in T.query(r['g'])] if r['g'].is_valid else []
    if c and max(c)[0]>.4*r['g'].area: K.append((O[max(c)[1]],f,r['name']))
print(len(K))
f=np.array([k[1] for k in K])
for a in range(230,320,8):
    dx,dz=np.cos(np.radians(a)),np.sin(np.radians(a)); s=np.array([run(p,dx,dz,mx=230) for p,_,_ in K]); m=s>2
    print(a,round(np.corrcoef(s[m],f[m])[0,1],2),round(float(np.median(s[m]/f[m])),2),int(m.sum()))
