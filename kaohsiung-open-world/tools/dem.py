import sys,math,io,numpy as np,requests; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
from zones import *
G='work/geo'; Zm=14; n=2**Zm
X=lambda lo:(lo+180)/360*n*256; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256
la1,lo0,la0,lo1=22.641,120.255,22.515,120.345; x0,x1,y0,y1=X(lo0),X(lo1),Y(la1),Y(la0); T=[(x,y) for y in range(int(y0//256),int(y1//256)+1) for x in range(int(x0//256),int(x1//256)+1)]
def f(t):
    r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Zm}/{t[0]}/{t[1]}.png',timeout=30); return t,np.asarray(Image.open(io.BytesIO(r.content)).convert('RGB')).astype(float)
ox,oy=T[0]; A=np.zeros(((T[-1][1]-oy+1)*256,(T[-1][0]-ox+1)*256))
with ThreadPoolExecutor(8) as p:
    for (x,y),a in p.map(f,T): A[(y-oy)*256:(y-oy+1)*256,(x-ox)*256:(x-ox+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
from scipy import ndimage as nd
for z in (sys.argv[1:] or ZONES):
    W,D=ZONES[z][3:]; b=bounds(z); gx=X(b[1]+(np.arange(0,W,4)+2)/MLON)-ox*256; gy=np.array([Y(b[0]-(k+2)/MLAT) for k in range(0,D,4)])-oy*256
    e=nd.map_coordinates(A,np.meshgrid(gy-.5,gx-.5,indexing='ij'),order=1); e=np.maximum(e,-5); np.save(f'{G}/{z}/dem4.npy',e.astype('f4')); print(z,e.min(),e.max(),np.percentile(e,[50,90,99]))
