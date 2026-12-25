"""stitch WMTS tiles and resample to a lat/lon window: tiles.py LAYER z lat1 lon0 lat0 lon1 outW outH out.png"""
import sys, math, io, os, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def grab(layer,z,la1,lo0,la0,lo1,W,H,threads=16):
    n=2**z; X=lambda lo:(lo+180)/360*n*256; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256
    x0,x1,y0,y1=X(lo0),X(lo1),Y(la1),Y(la0); tx0,tx1,ty0,ty1=[int(v//256) for v in (x0,x1,y0,y1)]
    im=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256),(255,0,255)); s=requests.Session(); s.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=threads)); bad=[]
    def f(t):
        x,y=t
        for k in range(4):
            try:
                r=s.get(f'https://wmts.nlsc.gov.tw/wmts/{layer}/default/GoogleMapsCompatible/{z}/{y}/{x}',timeout=25)
                if r.status_code==200 and len(r.content)>100: return t,Image.open(io.BytesIO(r.content)).convert('RGBA')
            except Exception: pass
            time.sleep(.5*(k+1))
        bad.append(t); return t,None
    with ThreadPoolExecutor(threads) as p:
        for (x,y),t in p.map(f,[(x,y) for y in range(ty0,ty1+1) for x in range(tx0,tx1+1)]):
            if t is not None: im.paste(t,((x-tx0)*256,(y-ty0)*256),t)
    print(layer,z,'tiles',(tx1-tx0+1)*(ty1-ty0+1),'bad',len(bad),flush=True)
    ox,oy=tx0*256,ty0*256
    return im.resize((W,H),Image.LANCZOS if (x1-x0)>W else Image.BICUBIC,box=(x0-ox,y0-oy,x1-ox,y1-oy))
if __name__=='__main__':
    a=sys.argv; grab(a[1],int(a[2]),*map(float,a[3:7]),int(a[7]),int(a[8])).save(a[9])
