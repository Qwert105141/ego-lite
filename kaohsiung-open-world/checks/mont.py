import sys
from PIL import Image
o,*L=sys.argv[1:]; ims=[Image.open(f'shot/{n}.png').convert('RGB') for n in L]; w,h=ims[0].size; c=2 if len(L)>1 else 1; r=(len(L)+c-1)//c; O=Image.new('RGB',(w*c,h*r))
for k,i in enumerate(ims): O.paste(i,(w*(k%c),h*(k//c)))
O.save(f'shot/{o}.png')
