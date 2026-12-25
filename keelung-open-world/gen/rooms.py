"""Checks that every room of the furnished buildings can be walked to from the lift on its floor. Run after s6_voxel.py."""
import os
import numpy as np, pickle, json, collections
from scipy import ndimage as nd
G=os.environ['KL_GEO']; V=np.load(G+'/s6V.npy',mmap_mode='r'); LM=pickle.load(open(G+'/s6.pkl','rb'))['LM']
NM=json.load(open('names.json')); IN=NM.index('indoor'); R=collections.defaultdict(list)
for r in LM['rooms']: R[(r[0],r[8])].append(r)
L=collections.defaultdict(list)
for l in LM['lifts']: L[l[0]].append((l[1],l[2]))
bad=0; n=0; near=lambda q,x,z,k=4: max((q[b,a] for b in range(max(0,z-k),min(q.shape[0],z+k+1)) for a in range(max(0,x-k),min(q.shape[1],x+k+1))),default=0)
for (nm,y),rs in R.items():
    xs=[r[3] for r in rs]; zs=[r[4] for r in rs]; x0,x1,z0,z1=int(min(xs))-110,int(max(xs))+110,int(min(zs))-110,int(max(zs))+110; x0=max(0,x0); z0=max(0,z0)
    a=np.array(V[z0:z1,x0:x1,int(y):int(y)+2]); fr=(a==IN).all(2); lb,_=nd.label(fr)
    if not L[nm]: continue
    lf=set()
    for lx,lz in L[nm]:
        lx,lz=int(lx)-x0,int(lz)-z0
        if 3<=lx<lb.shape[1]-3 and 3<=lz<lb.shape[0]-3: lf|=set(np.unique(lb[lz-3:lz+4,lx-3:lx+4]))-{0}
    for r in rs:
        n+=1; cx,cz=int(r[3])-x0,int(r[4])-z0; q=set(np.unique(lb[max(0,cz-2):cz+3,max(0,cx-2):cx+3]))-{0}
        if not (q&lf): bad+=1; print('cut off',nm,r[1],r[2],'floor',r[10],round(r[3]),round(r[4]),'solid' if not q else '')
print('rooms',n,'bad',bad)
