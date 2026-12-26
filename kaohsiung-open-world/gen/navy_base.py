"""Zone z8 has no survey: sea everywhere, the invented islands of navy_plan.py on top. Stands in for s0..s3 and s5."""
from common import *
import pickle
from PIL import Image
from navy_plan import LAND_
assert ZID == 'z8'; os.makedirs(GEO, exist_ok=True)
sea = WIN.difference(LAND_); water = ras(sea)
np.savez_compressed(f'{GEO}/s1.npz', water=water, veg=np.zeros((D, W), bool), e=np.zeros((D, W), 'f4'), lum=np.full((D, W), 150, 'f4'))
Image.fromarray(np.full((D, W, 3), 150, 'u1')).save(f'{GEO}/P1.png'); Image.fromarray(np.full((8, 8, 3), 150, 'u1')).save(f'{GEO}/P3.png')
pickle.dump([], open(f'{GEO}/s5.pkl', 'wb')); print('z8 land', int((~water).sum()))
