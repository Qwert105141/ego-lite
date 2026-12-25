from common import *
from PIL import Image
im=np.asarray(Image.open(f'{GEO}/P1.png').convert('RGB')).copy()
import collections
wat=load('water'); print(ZID,[(r['name'],r['class'],int(r['g'].area)) for r in wat if r['g'].area>3000])
m=ras([r['g'] for r in wat if r['g'].area>0]); im[m]=im[m]*.6+np.array([0,0,255])*.4
seg=load('segment')
for r in seg:
    c={'motorway':(255,0,0),'primary':(255,120,0),'secondary':(255,255,0),'tertiary':(0,255,0)}.get(r['class'],(0,255,255) if r['subtype']=='road' else (255,0,255))
    im[ras(r['g'].buffer(1.5))]=c
b=load('building'); print('bld',len(b), 'floors',sum(1 for r in b if r['num_floors']), 'height',sum(1 for r in b if r['height']))
im[ras([r['g'].boundary for r in b],touched=True)]=(255,255,255)
Image.fromarray(im).resize((W//2,D//2)).save(f'{GEO}/c1.png')
