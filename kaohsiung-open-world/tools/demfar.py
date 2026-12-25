import math,io,numpy as np,requests; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as nd
from zones import *
G='work/geo'; Zm=13; n=2**Zm
X=lambda lo:(lo+180)/360*n*256; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256
gx=(np.arange(372)+.5)*32; gz=-224+(np.arange(438)+.5)*32
px=np.array([X(LON0+v/MLON) for v in gx]); py=np.array([Y(LAT0-v/MLAT) for v in gz]); xs=range(int(px[0]//256),int(px[-1]//256)+1); ys=range(int(py[0]//256),int(py[-1]//256)+1); T=[(x,y) for y in ys for x in xs]
def f(t): r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Zm}/{t[0]}/{t[1]}.png',timeout=30); return t,np.asarray(Image.open(io.BytesIO(r.content)).convert('RGB')).astype(float)
A=np.zeros((len(ys)*256,len(xs)*256))
with ThreadPoolExecutor(8) as p:
    for (x,y),a in p.map(f,T): A[(y-ys[0])*256:(y-ys[0]+1)*256,(x-xs[0])*256:(x-xs[0]+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
e=nd.map_coordinates(A,np.meshgrid(py-ys[0]*256-.5,px-xs[0]*256-.5,indexing='ij'),order=1); np.save(f'{G}/dem_far.npy',e.astype('f4')); print(e.min(),e.max(),e[:20].max())
