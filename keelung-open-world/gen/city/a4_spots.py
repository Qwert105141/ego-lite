# spot heights of the 1:5000 sheet, read by exact glyph matching
from src import *
from scipy import ndimage as nd
import collections
m=np.load(f'{CD}/arr/b5.npy',mmap_mode='r'); i0,j0,W,D=pickle.load(open(f'{CD}/arr/b5m.pkl','rb')); B=np.asarray(m)==1
a=B[8000:14000,12000:18000]; l,n=nd.label(a,np.ones((3,3))); S=nd.find_objects(l); C=collections.Counter(); ex={}
for i,s in enumerate(S):
    h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
    if h in(13,15) and 5<=w<=15: b=(l[s]==i+1); k=(h,w,b.tobytes()); C[k]+=1; ex[k]=b
T=[k for k,_ in C.most_common(60) if k[0]==13 and k[1] in(5,8,9)][:10]; G=dict(zip('1327645890',[ex[k] for k in T])); X=next(ex[k] for k,_ in C.most_common(60) if k[:2]==(15,15))
print({c:(g.shape,int(g.sum())) for c,g in G.items()},X.shape,X.sum())
yy,xx=np.nonzero(B); print('black',len(yy))
def find(g,extra):
    gy,gx=np.nonzero(g); q=np.argsort(((gy-gy.mean())**2+(gx-gx.mean())**2))[::-1]; gy,gx=gy[q],gx[q]; y,x=yy-gy[0],xx-gx[0]; k=(y>=1)&(x>=1)&(y+g.shape[0]+1<D)&(x+g.shape[1]+1<W); y,x=y[k],x[k]
    for a,b in zip(gy[1:],gx[1:]): k=B[y+a,x+b]; y,x=y[k],x[k]
    o=[(int(u),int(v)) for u,v in zip(y,x) if (B[u:u+g.shape[0],v:v+g.shape[1]]&~g).sum()<=extra]; return o
R=[]
for c,g in G.items(): f=find(g,7 if c=='1' else 12); R+=[(y,x if c!='1' else x-1,c) for y,x in f]; print(c,len(f),flush=True)
XS=find(X,60); print('X',len(XS))
R.sort(); by=collections.defaultdict(list)
for y,x,c in R: by[y].append((x,c))
out=[]
for y,L in by.items():
    L.sort(); cur=[L[0]]
    def flush(cur):
        # split where the decimal point sits: the gap to the last digit is wider by the point
        xs=[q[0] for q in cur]; s=''.join(q[1] for q in cur); gaps=np.diff(xs); w=[i for i,g in enumerate(gaps) if g>=12]
        if len(w)==1 and w[0]==len(s)-2 and 2<=len(s)<=4: out.append((xs[0],y,xs[-1]+8,float(s[:-1]+'.'+s[-1])))
    for q in L[1:]:
        if q[0]-cur[-1][0]<=16: cur.append(q)
        else: flush(cur); cur=[q]
    flush(cur)
print('labels',len(out)); from scipy.spatial import cKDTree
XC=np.array([(x+7,y+7) for y,x in XS]); kd=cKDTree(XC); P_=[]; used=set()
for x0,y,x1,h in out:
    # the cross stands just left of the first digit, or near the text
    c=[(np.hypot(XC[i][0]-x0+6,XC[i][1]-y-4),i) for i in kd.query_ball_point(((x0+x1)/2,y+6),46)]
    if c: d,i=min(c); P_.append((XC[i][0],XC[i][1],h,round(float(d),1)))
P_=np.array(P_); print(len(P_),'with a cross; offsets',np.percentile(P_[:,3],[10,50,90,99]))
n=2**18*256; lo=(P_[:,0]+.5+i0*256)/n*360-180; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(P_[:,1]+.5+j0*256)/n)))); x=(lo-LO0)*MX; z=(LA1-la)*MZ
d=np.load('dem8.npy'); e=nd.map_coordinates(d,((z+4608)/8,(x+11264)/8),order=1); r=e-P_[:,2]; print('dem minus spot',np.percentile(r,[1,5,25,50,75,95,99]).round(1)); np.save('arr/spots.npy',np.c_[x,z,P_[:,2],P_[:,3],r]); print('range',P_[:,2].min(),P_[:,2].max())
