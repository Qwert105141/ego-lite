import json,base64,gzip,numpy as np
from scipy import ndimage as nd
import contourpy
L=json.load(open('out/outer.json')); m=L[0]; raw=gzip.decompress(b''.join(base64.b64decode(c) for c in L[1:])) if isinstance(L[1],str) else 0
p=0
for k,n in m['cut']:
    if k=='m': M=np.frombuffer(raw,np.uint8,n,p)
    p+=(n+3)&~3
M=np.unpackbits(M.reshape(-1,392),axis=1)
B,SQ=m['box'],m['sq']; f=16; g=M[:M.shape[0]//f*f,:M.shape[1]//f*f].reshape(M.shape[0]//f,f,-1,f).mean((1,3))>.5 # 256 m
N=320+160; A=np.zeros((N+40,N),bool) # room around so that the line bends right at the rim
ox,oz=(B[0]-SQ[0])//256,(B[1]-SQ[1])//256+20; A[oz:oz+g.shape[0],ox:ox+g.shape[1]]=g[:,:N-ox]; A[:20]=A[20]; A[oz+g.shape[0]:,-60:]=0; A[:, ox+g.shape[1]:]=A[:, ox+g.shape[1]-1:ox+g.shape[1]]
d=nd.distance_transform_edt(~A)*256/1852
for q in (12,24):
    for c in contourpy.contour_generator(z=nd.gaussian_filter(d,3)).lines(q):
        c=c[::14] if len(c)>40 else c; P=[[round(SQ[0]+x*256+128),round(SQ[1]+(y-20)*256+128)] for x,y in c]; print(q,len(P),json.dumps(P).replace(' ',''))
