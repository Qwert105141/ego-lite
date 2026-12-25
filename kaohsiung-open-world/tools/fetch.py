import sys; sys.path[:0]=['gen','tools']
from zones import *; from tiles import grab
import numpy as np, os
z=sys.argv[1]; G='work/geo'; os.makedirs(f'{G}/{z}',exist_ok=True); n,x,y,W,D=ZONES[z]; b=bounds(z)
grab('PHOTO2025',18,*b,W,D,12).save(f'{G}/{z}/P1.png')
grab('BUILDX',19,*b,W*4,D*4,12).save(f'{G}/{z}/BX.png')
grab('PHOTO2025',19,*b,W*3,D*3,12).save(f'{G}/{z}/P3.png')
