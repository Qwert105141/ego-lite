# crop.py zone x0 z0 x1 z1 out [scale] : piece of the 3 px/m photo with a metre grid
import sys; from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS=None
z,x0,z0,x1,z1=sys.argv[1],*map(int,sys.argv[2:6]); o=sys.argv[6]; s=float(sys.argv[7]) if len(sys.argv)>7 else 1
S='work/geo/'; im=Image.open(f'{S}{z}/P3.png').convert('RGB').crop((x0*3,z0*3,x1*3,z1*3)); im=im.resize((int((x1-x0)*s),int((z1-z0)*s)),1); d=ImageDraw.Draw(im); st=100 if s<2 else 50
for x in range((x0//st+1)*st,x1,st): d.line([((x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,255,0)); d.text(((x-x0)*s+2,2),str(x),fill=(255,255,0))
for y in range((z0//st+1)*st,z1,st): d.line([(0,(y-z0)*s),(im.width,(y-z0)*s)],fill=(255,255,0)); d.text((2,(y-z0)*s+2),str(y),fill=(255,255,0))
im.save(o)
