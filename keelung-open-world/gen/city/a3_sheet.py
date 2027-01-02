# one mosaic of the 1:5000 sheet: palette index per pixel (0 none, 1 black, 2 magenta, 3 red, 4 blue, 5 cyan, 6 green)
from src import *
import concurrent.futures as cf
Z=18; F=[tuple(map(int,f.split('_'))) for f in os.listdir(f'{CD}/t/B5000_18')]; i0=min(f[0] for f in F); j0=min(f[1] for f in F); i1=max(f[0] for f in F); j1=max(f[1] for f in F); W=(i1-i0+1)*256; D=(j1-j0+1)*256
print(i0,j0,W,D)
m=np.lib.format.open_memmap(f'{CD}/arr/b5.npy','w+','u1',(D,W))
def one(f):
    a=np.asarray(Image.open(f'{CD}/t/B5000_18/{f[0]}_{f[1]}').convert('RGBA')).astype('i2'); r,g,b,al=[a[...,k] for k in range(4)]; on=al>128
    o=np.zeros((256,256),'u1'); R,G,B=r>127,g>127,b>127
    for k,(x,y,z) in {1:(0,0,0),2:(1,0,1),3:(1,0,0),4:(0,0,1),5:(0,1,1),6:(0,1,0)}.items(): o[on&(R==x)&(G==y)&(B==z)]=k
    y,x=(f[1]-j0)*256,(f[0]-i0)*256; m[y:y+256,x:x+256]=o
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one,F))
m.flush(); pickle.dump((i0,j0,W,D),open(f'{CD}/arr/b5m.pkl','wb')); print(np.bincount(np.asarray(m[::3,::3]).ravel()))
