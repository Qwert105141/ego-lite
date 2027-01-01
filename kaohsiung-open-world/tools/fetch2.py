"""the lighter windows: outlines at full scale, the photo one step coarser (its colours and trees are all that is used)"""
import sys; sys.path[:0]=['gen','tools']
from zones import *; from tiles import grab
import os; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
z=sys.argv[1]; G='work/geo'; os.makedirs(f'{G}/{z}',exist_ok=True); n,x,y,W,D=ZONES[z]; b=bounds(z)
p=grab('PHOTO2025',18,*b,W,D,10); p.save(f'{G}/{z}/P1.png'); p.resize((W*3,D*3),Image.BILINEAR).save(f'{G}/{z}/P3.png',compress_level=1)
grab('BUILDX',19,*b,W*4,D*4,10).save(f'{G}/{z}/BX.png',compress_level=3)
