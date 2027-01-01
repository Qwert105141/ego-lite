"""Lanes of the map that houses stand on: after drive.py, can a 2 m (car) or 1 m (scooter, walker) body get through over any ground?
With `save` the blocked centre lines go to alley.pkl; s6_voxel.py then cuts them out of the houses."""
import sys,os; sys.path.insert(0,'.'); from common import *; import pickle
from scipy import ndimage as nd
K=pickle.load(open(f'{GEO}/s4a.pkl','rb'));A=np.load(f'{GEO}/s4a.npz');Z=np.load(f'{GEO}/s6v.npz');V=np.load(f'{GEO}/s6V.npy',mmap_mode='r');g=Z['g'];r=pickle.load(open(f'{GEO}/drive.pkl','rb'))
bad=[*r['severed'][1],*r['no_surface'][1]]; key={(b[0],b[1],b[2]) for b in bad}; res={1:[0,[]],2:[0,[]]}; n=0; CUT=[]
for p in K['pieces']:
    if p['s']['foot']: continue
    e=[K['nodes'][p['a']],K['nodes'][p['b']]]; k=(round(p['l']),*map(int,np.mean(e,0)))
    if k not in key: continue
    n+=1; x0,z0,x1,z1=map(int,p['ln'].buffer(14).bounds); x0,z0=max(0,x0),max(0,z0); s=np.s_[z0:z1+1,x0:x1+1]; G_=g[s]; y=8+np.round(G_).astype(int); v=np.asarray(V[s]); fr=np.ones(G_.shape,bool)
    for q in (1,2): fr&=np.take_along_axis(v,np.clip(y+q,0,H-1)[...,None],2)[...,0]==0
    fr&=~A['water'][s]; fr&=~(nd.maximum_filter(G_,2)-nd.minimum_filter(G_,2)>1.1)
    for w in (1,2):
        m=nd.binary_opening(fr,np.ones((w,w))); lb,_=nd.label(m); S=[]
        for a,b in e:
            X,Y=int(a)-x0,int(b)-z0; u=lb[max(0,Y-4):Y+5,max(0,X-4):X+5]; S.append(set(u[u>0].tolist()))
        if not S[0]&S[1]: res[w][0]+=p['l']; w==2 and CUT.append(p['ln']); res[w][1].append(k+(p['s']['name'] or p['s']['c'],p['lv']))
print('pieces',n); 
for w in (2,1): print('width',w,'blocked m',round(res[w][0]),len(res[w][1]),sorted(res[w][1],reverse=True)[:14])
if 'save' in sys.argv: pickle.dump(CUT,open(f'{GEO}/alley.pkl','wb')); print('saved',len(CUT))
