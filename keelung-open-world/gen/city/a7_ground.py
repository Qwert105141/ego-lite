# bare ground of the whole city on a 4 m grid: contours and spot heights laid over the open elevation model
from src import *
import sys
from scipy import ndimage as nd
C=4; X0,X1,Z0,Z1=-11264,7680,-4608,12288; n,m=(X1-X0)//C,(Z1-Z0)//C; hold=len(sys.argv)>1
i0,j0,W,D=pickle.load(open('arr/b5m.pkl','rb')); q=np.load('arr/cont2.npz'); N=2**18*256
lo=(q['x']+.5+i0*256)/N*360-180; x=(lo-LO0)*MX; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(q['y']+.5+j0*256)/N)))); z=(LA1-la)*MZ; h=q['h']; ok=q['f']<1.2; x,z,h=x[ok],z[ok],h[ok]
pr=np.load('arr/prior.npy'); gx=(np.arange(n)+.5)*C+X0; gz=(np.arange(m)+.5)*C+Z0; h0=nd.zoom(pr,1,order=1); h0=nd.map_coordinates(pr,np.meshgrid((gz+4608)/8,(gx+11264)/8,indexing='ij'),order=3,mode='nearest').astype('f4')
sp=np.load('arr/spots1.npy'); te=np.zeros(len(sp),bool)
if hold: te=np.random.default_rng(1).random(len(sp))<.15
at=lambda F,x,z,o=1:nd.map_coordinates(F,((z-Z0)/C-.5,(x-X0)/C-.5),order=o,mode='nearest')
def acc(x,z,r,w):
    i=((z-Z0)//C).astype(int)*n+((x-X0)//C).astype(int); k=(x>X0)&(x<X1)&(z>Z0)&(z<Z1); return np.bincount(i[k],r[k]*w,n*m).reshape(m,n),np.bincount(i[k],minlength=n*m).reshape(m,n)*float(w)
a,b=acc(x,z,h-at(h0,x,z),1.); s=sp[~te]; a2,b2=acc(s[:,0],s[:,1],s[:,2]-at(h0,s[:,0],s[:,1]),6.); A,B=(a+a2).astype('f4'),(b+b2).astype('f4'); del a,b,a2,b2
L=[(A,B)]
for _ in range(7): A,B=L[-1]; p=(A.shape[0]%2,A.shape[1]%2); A,B=[np.pad(v,((0,p[0]),(0,p[1]))) for v in(A,B)]; L.append(tuple(v.reshape(v.shape[0]//2,2,v.shape[1]//2,2).sum((1,3)) for v in(A,B)))
r=None
for k in range(len(L)-1,-1,-1):
    A,B=L[k]; w=np.minimum(B,6)*3; c=np.where(B>0,A/np.maximum(B,1e-6),0); r=np.where(B>0,c,0) if r is None else np.repeat(np.repeat(r,2,0),2,1)[:A.shape[0],:A.shape[1]]
    for it in range(80 if k>1 else 50): p=np.pad(r,1,mode='edge'); r=((p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])+w*c)/(4+w)
H=(h0+r).astype('f4')
if hold: e=at(H,sp[te,0],sp[te,1])-sp[te,2]; print('left-out spots',te.sum(),'error percentiles',np.percentile(e,[2,10,25,50,75,90,98]).round(2)); e=at(h0,sp[te,0],sp[te,1])-sp[te,2]; print('   before contours',np.percentile(e,[2,10,25,50,75,90,98]).round(2))
else: np.save('arr/ground4.npy',H); print(H.min(),H.max())
