# city elevation: terrarium tiles, resampled to an 8 m grid over the city with a margin
import numpy as np,requests,io,math,concurrent.futures as cf
from PIL import Image
from scipy.ndimage import map_coordinates
LA1,LO0=25.1590,121.7366; MX=2176/.0216; MZ=3456/.0312
def grab(Z,X0,X1,Z0,Z1,step,out):
    f=lambda la,lo:((lo+180)/360*2**Z*256,(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*2**Z*256)
    gx=np.arange(X0,X1+1,step);gz=np.arange(Z0,Z1+1,step);px,_=f(25.,LO0+gx/MX);_,py=f(LA1-gz/MZ,121.)
    tx0,tx1,ty0,ty1=int(px[0]//256),int(px[-1]//256),int(py[0]//256),int(py[-1]//256);a=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256),'f4')
    def g(q):
        x,y=q
        for k in range(5):
            try:
                r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=40);r.raise_for_status();i=np.asarray(Image.open(io.BytesIO(r.content)).convert('RGB')).astype('f4');return x,y,i[...,0]*256+i[...,1]+i[...,2]/256-32768
            except Exception as e: err=e
        raise err
    Q=[(x,y) for x in range(tx0,tx1+1) for y in range(ty0,ty1+1)];print(len(Q),'tiles')
    with cf.ThreadPoolExecutor(8) as ex:
        for x,y,v in ex.map(g,Q): a[(y-ty0)*256:(y-ty0+1)*256,(x-tx0)*256:(x-tx0+1)*256]=v
    o=map_coordinates(a,np.meshgrid(py-ty0*256-.5,px-tx0*256-.5,indexing='ij'),order=1).astype('f4');np.save(out,o);print(out,o.shape,o.min(),o.max())
grab(15,-11264,7680,-4608,12288,8,'dem8.npy'); grab(12,-14000,11000,-8000,15500,32,'dem32.npy')
