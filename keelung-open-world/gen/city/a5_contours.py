# contour pieces of one block and how neighbouring pieces lie to each other
from src import *
import sys, rasterio, time
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from multiprocessing import Pool
i0,j0,W,D=pickle.load(open(f'{CD}/arr/b5m.pkl','rb')); N=3072; C8=np.ones((3,3))
def prior():
    r=rasterio.open('cop/N25_00_E121.tif'); a=r.read(1).astype('f8'); T=~r.transform; gx=np.arange(-11264,7681,8.); gz=np.arange(-4608,12289,8.); lo,la=np.meshgrid(LO0+gx/MX,LA1-gz/MZ); c,w=T*(lo,la); d=nd.map_coordinates(a,(w-.5,c-.5),order=3).astype('f4')
    sp=np.load('arr/spots.npy')[:,:3]; at=lambda q:nd.map_coordinates(d,((q[:,1]+4608)/8,(q[:,0]+11264)/8),order=1); e=at(sp); r_=e-sp[:,2]
    dd,ii=cKDTree(sp[:,:2]).query(sp[:,:2],k=13); med=np.median(r_[ii[:,1:]],1); bad=np.abs(r_-med)>18; fix=0
    for k in np.nonzero(bad)[0]:      # a leading digit lost under the cross
        for a_ in (100,200,300,400,500,600):
            if abs(r_[k]-a_-med[k])<9 and sp[k,2]<100: sp[k,2]+=a_; r_[k]-=a_; bad[k]=0; fix+=1; break
    sp,r_=sp[~bad],r_[~bad]; print('spots',len(sp),'dropped',bad.sum(),'repaired',fix,'residual',np.percentile(r_,[5,50,95]).round(1)); np.save('arr/spots1.npy',sp)
    X,Z=np.meshgrid(gx,gz); dd,ii=cKDTree(sp[:,:2]).query(np.c_[X.ravel(),Z.ravel()],k=10); w_=1/(dd+30)**2; q=((r_[ii]*w_).sum(1)/w_.sum(1)).reshape(X.shape); far=np.clip((dd[:,0].reshape(X.shape)-500)/800,0,1); d=d-nd.gaussian_filter(q*(1-far)+1.8*far,1.5); np.save('arr/prior.npy',d.astype('f4'))
def block(q):
    bz,bx=q; m=np.load(f'{CD}/arr/b5.npy',mmap_mode='r'); y0,y1,x0,x1=max(0,bz-64),min(D,bz+N+64),max(0,bx-64),min(W,bx+N+64); a=np.asarray(m[y0:y1,x0:x1]); M=a==2
    if not M.any(): return None
    l,n=nd.label(M,C8); s=np.bincount(l.ravel()); M&=(s>=14)[l]
    # branch points go, so every piece is one line
    K=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]; R=[np.roll(M,(-i,-j),(0,1)) for i,j in K]; cn=sum((~R[k]&R[(k+1)%8]).astype('i1') for k in range(8)); nb=sum(r.astype('i1') for r in R); br=M&((cn>2)|(nb>3)); M2=M&~nd.binary_dilation(br,C8); l,n=nd.label(M2,C8); s=np.bincount(l.ravel()); l[(s<7)[l]]=0
    yy,xx=np.nonzero(l); lb=l[yy,xx]; o=np.argsort(lb,kind='stable'); yy,xx,lb=yy[o],xx[o],lb[o]
    P_=np.load('arr/prior.npy',mmap_mode='r'); n_=2**18*256
    def world(x,y): lo=(x+.5+(x0+i0*256))/n_*360-180; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(y+.5+(y0+j0*256))/n_)))); return (lo-LO0)*MX,(LA1-la)*MZ
    X,Z=world(xx,yy); h=nd.map_coordinates(P_,((Z+4608)/8,(X+11264)/8),order=1)
    # normals from the line itself: covariance of the neighbours along it
    f=nd.gaussian_filter(M2.astype('f4'),2.2); gy=nd.sobel(f,0); 
    T=[nd.gaussian_filter((M2*0+M2).astype('f4')*0,1)]  if 0 else None
    k=3; w=7; jj,ii=np.mgrid[-w:w+1,-w:w+1]; 
    # direction of a piece at a pixel: difference of the piece pixels within 7 px
    t=cKDTree(np.c_[yy,xx]); sel=np.arange(0,len(yy),3); nbr=t.query_ball_point(np.c_[yy[sel],xx[sel]],7.5); nx,ny=np.zeros(len(sel)),np.zeros(len(sel))
    for u,(i,v) in enumerate(zip(sel,nbr)):
        v=np.array(v); v=v[lb[v]==lb[i]]; dy,dx=yy[v]-yy[v].mean(),xx[v]-xx[v].mean(); a11,a22,a12=(dx*dx).sum(),(dy*dy).sum(),(dx*dy).sum(); th=.5*np.arctan2(2*a12,a11-a22); nx[u],ny[u]=-np.sin(th),np.cos(th)
    H_,W_=l.shape; E=[]
    for sg in (1,-1):
        live=np.ones(len(sel),bool); hit=np.zeros(len(sel),int); ds=np.zeros(len(sel))
        for st in range(2,111):
            py=np.rint(yy[sel]+ny*sg*st).astype(int); px_=np.rint(xx[sel]+nx*sg*st).astype(int); ok=(py>=1)&(py<H_-1)&(px_>=1)&(px_<W_-1)&live; v=np.zeros(len(sel),int); i=np.nonzero(ok)[0]; v[i]=l[py[i],px_[i]]; z_=v[i]==0; v[i[z_]]=l[py[i[z_]]+1,px_[i[z_]]]; new=ok&(v>0)&((v!=lb[sel])|(st>8)); hit[new]=v[new]; ds[new]=st; live&=~new&ok
            # a branch blob ends the ray, nothing is known behind it
            b=ok&live; b[b]=br[py[b],px_[b]]; live&=~b
            if not live.any(): break
        k_=np.nonzero(hit>0)[0]; i=sel[k_]; X2,Z2=world(xx[i]+nx[k_]*sg*ds[k_],yy[i]+ny[k_]*sg*ds[k_]); h2=nd.map_coordinates(P_,((Z2+4608)/8,(X2+11264)/8),order=1); E.append(np.c_[lb[i],hit[k_],h2-h[i],ds[k_]])
    E=np.concatenate(E); c=(yy>=bz-y0)&(yy<bz-y0+N)&(xx>=bx-x0)&(xx<bx-x0+N)
    return bz,bx,(yy+y0).astype('i4'),(xx+x0).astype('i4'),lb.astype('i4'),h.astype('f4'),E.astype('f4'),c
if __name__=='__main__':
    t0=time.time(); prior(); print(round(time.time()-t0)); Q=[(z,x) for z in range(0,D,N) for x in range(0,W,N)]; out=[]
    if len(sys.argv)>1: r=block(Q[int(sys.argv[1])]); print(len(r[2]),r[4].max(),len(r[6]),round(time.time()-t0)); print(np.histogram(r[6][:,2],np.arange(-17.5,18,2.5))); sys.exit()
    with Pool(4) as p: out=[r for r in p.imap_unordered(block,Q) if r]
    pickle.dump(out,open('arr/cont1.pkl','wb')); print('pixels',sum(len(r[2]) for r in out),'pieces',sum(len(np.unique(r[4])) for r in out),'pairs',sum(len(r[6]) for r in out),round(time.time()-t0))
