# heights of all contour pieces: a levelling network of steps between neighbours, tied to the spot heights
from src import *
import time
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import cg
t0=time.time(); i0,j0,W,D=pickle.load(open('arr/b5m.pkl','rb')); R=pickle.load(open('arr/cont1.pkl','rb')); say=lambda *a:print(round(time.time()-t0),*a,flush=True)
off=0; Y=[];X=[];L=[];H=[];E=[];C=[]
for bz,bx,yy,xx,lb,h,e,c in R:
    mx=int(max(lb.max(),e[:,:2].max() if len(e) else 0))+1; Y.append(yy);X.append(xx);L.append(lb+off);H.append(h);e=e.astype('f8');e[:,:2]+=off;E.append(e);C.append(c);off+=mx
Y,X,L,H,E,C=map(np.concatenate,(Y,X,L,H,E,C)); n=off; say('pixels',len(Y),'nodes',n,'edges raw',len(E))
ln=np.bincount(L,minlength=n); hb=np.bincount(L,H,n)/np.maximum(ln,1)
# the same pixel seen from two blocks
key=Y.astype('i8')*W+X; o=np.argsort(key,kind='stable'); k=key[o]; d=np.nonzero(k[1:]==k[:-1])[0]; a,b=L[o[d]],L[o[d+1]]; u,cn=np.unique(a.astype('i8')*n+b,return_counts=True); same=[(u//n,u%n,np.zeros(len(u)),np.minimum(cn,20)*1.)]; say('overlap links',len(u))
# ends that go on behind a gap or a branch
keep=C; yy,xx,lb=Y[keep],X[keep],L[keep]; q=np.c_[yy,xx].astype('f4'); ends=[]
T=cKDTree(q); S_=np.arange(len(q)); cnt=np.zeros(len(q),'i2')
pr=T.query_pairs(1.5,output_type='ndarray'); s_=lb[pr[:,0]]==lb[pr[:,1]]; pr=pr[s_]; cnt=np.bincount(pr.ravel(),minlength=len(q)); e_=np.nonzero(cnt==1)[0]; say('ends',len(e_))
nb=T.query_ball_point(q[e_],12); dr=np.zeros((len(e_),2))
for i,(j,v) in enumerate(zip(e_,nb)): v=np.array(v); v=v[lb[v]==lb[j]]; w=q[j]-q[v].mean(0); dr[i]=w/(np.hypot(*w)+1e-9)
TE=cKDTree(q[e_]); p2=TE.query_pairs(34,output_type='ndarray'); A,B=p2[:,0],p2[:,1]; v=q[e_[B]]-q[e_[A]]; l=np.hypot(*v.T)+1e-6; v=v/l[:,None]; c0=(dr[A]*-dr[B]).sum(1); ca=(dr[A]*v).sum(1); cb=(-dr[B]*v).sum(1); ok=(lb[e_[A]]!=lb[e_[B]])&(c0>.8)&(((ca>.86)&(cb>.86))|(l<3.5)&(c0>.9)); dh=np.abs(H[keep][e_[A]]-H[keep][e_[B]]); ok&=dh<9
sc=c0+ca+cb-l/30; best={}
for i in np.nonzero(ok)[0]:
    for z in (A[i],B[i]):
        if z not in best or sc[i]>sc[best[z]]: best[z]=i
g=[i for i in np.nonzero(ok)[0] if best[A[i]]==i and best[B[i]]==i]; same.append((lb[e_[A[g]]].astype('i8'),lb[e_[B[g]]].astype('i8'),np.zeros(len(g)),8./(1+l[g]/8))); say('gaps closed',len(g))
# steps between neighbours
a,b=E[:,0].astype('i8'),E[:,1].astype('i8'); sw=a>b; d=np.where(sw,-E[:,2],E[:,2]); a,b=np.where(sw,b,a),np.where(sw,a,b); k_=a*n+b; u,inv=np.unique(k_,return_inverse=True); cn=np.bincount(inv); md=np.bincount(inv,d)/cn; ds=np.bincount(inv,E[:,3])/cn; a,b=u//n,u%n; ok=(a!=b)&(cn>=2); a,b,cn,md,ds=a[ok],b[ok],cn[ok],md[ok],ds[ok]
s=np.where(np.abs(md)>1.6,np.sign(md)*5,0.); w=np.minimum(cn,60)*np.where(s==0,.25,np.clip((np.abs(md)-1)/2.5,.15,1))*np.clip(40/(ds+10),.3,1.5); say('steps',len(a),'zero',int((s==0).sum()))
# spot heights: the nearest lines around each cross are the next ones below or above it
sp=np.load('arr/spots1.npy'); P_=np.load('arr/prior.npy'); px1,pz1=px(sp[:,0],sp[:,1],18); px1-=i0*256; pz1-=j0*256; a_,ds_=[],[]
hs=nd.map_coordinates(P_,((sp[:,1]+4608)/8,(sp[:,0]+11264)/8),order=1); tie=[]; Hk=H[keep]; nbs=T.query_ball_point(np.c_[pz1,px1],70)
for i,v in enumerate(nbs):
    v=np.array(v,int)
    if not len(v): continue
    r=q[v]-[pz1[i],px1[i]]; l=np.hypot(*r.T); an=((np.arctan2(r[:,0],r[:,1])+np.pi)/(2*np.pi)*24).astype(int)%24; o=np.lexsort((l,an)); f=np.r_[True,an[o][1:]!=an[o][:-1]]
    for j in o[f]:
        t=Hk[v[j]]-hs[i]; z=sp[i,2]; lo=np.floor(z/5)*5; hi=lo+5
        # the line is lo or hi; the shape of the prior says which
        t_=z+t; c_=lo if abs(t_-lo)<abs(t_-hi) else hi; tie.append((lb[v[j]],c_,min(1.5,abs(abs(t_-lo)-abs(t_-hi))/3)*min(1,25/(l[j]+5)),lo,t_,min(1,25/(l[j]+5))))
tie=np.array(tie); say('ties',len(tie))
sa=np.concatenate([x[0] for x in same]+[a]); sb=np.concatenate([x[1] for x in same]+[b]); ss=np.concatenate([x[2] for x in same]+[s]); ww=np.concatenate([x[3]*6 for x in same]+[w]); ns=sum(len(x[0]) for x in same); md_=np.r_[np.zeros(ns),md]
act=ln>0; wp=np.where(act,.0015*np.minimum(ln,400),1e-6)
TI=tie[:,0].astype(int); pull=np.zeros(n)
def solve(ss,ww,x0):
    I,J=sa.astype(int),sb.astype(int); A_=coo_matrix((-ww,(I,J)),(n,n)); A_=(A_+A_.T).tocsr(); dg=pull+np.bincount(I,ww,n)+np.bincount(J,ww,n)+wp+np.bincount(tie[:,0].astype(int),tie[:,2]*4,n); r=wp*hb+pull*np.round(x0/5)*5+np.bincount(tie[:,0].astype(int),tie[:,2]*4*tie[:,1],n)+np.bincount(J,ww*ss,n)-np.bincount(I,ww*ss,n); M=diags(1/dg); x,inf=cg(A_+diags(dg),r,x0=x0,rtol=1e-6,maxiter=3000,M=M); return x
x=solve(ss,ww,hb); say('solved',np.percentile((x-hb)[act],[1,25,50,75,99]).round(1))
for it in range(14):
    lo=tie[:,3]; v_=.75*x[TI]+.25*tie[:,4]; tie[:,1]=np.where(v_>lo+2.5,lo+5,lo); rt=tie[:,1]-x[TI]; tie[:,2]=tie[:,5]/(1+(rt/2.5)**2)*(1 if it else .5)
    if it>6: pull=act*(it-6)*2.
    dif=x[sb.astype(int)]-x[sa.astype(int)]; st=ss.copy(); k=np.arange(len(ss))>=ns; z=.6*dif+.4*np.clip(md_,-7,7); st[k]=np.where(np.abs(z[k])>2.2,np.sign(z[k])*5,0); rs=dif-st; w2=ww/(1+(rs/2.5)**2); x=solve(st,w2,x); ch=int((st!=ss).sum()); ss=st; fr=np.abs(x-np.round(x/5)*5)[act]; say('round',it,'changed',ch,'off the 5 m steps',np.percentile(fr,[50,75,90]).round(2),'residual',np.percentile(np.abs(rs),[50,90,98]).round(1))
HF=np.round(x/5)*5; t=tie[tie[:,5]>.7]; print('ties met',(HF[t[:,0].astype(int)]==t[:,1]).mean().round(3),'within 5',(np.abs(HF[t[:,0].astype(int)]-t[:,1])<=5).mean().round(3)); I,J=sa[ns:].astype(int),sb[ns:].astype(int); dd=np.abs(HF[I]-HF[J]); print('steps 0/5/more',[round(float((cn*(dd==v)).sum()/cn.sum()),3) for v in(0,5,10)],round(float((cn*(dd>10)).sum()/cn.sum()),3))
np.savez('arr/cont2.npz',y=Y[C],x=X[C],h=HF[L[C]].astype('f4'),f=np.abs(x-HF)[L[C]].astype('f4')); say('saved',int(C.sum()))
