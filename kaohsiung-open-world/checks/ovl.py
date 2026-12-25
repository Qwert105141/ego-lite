import json,pickle,sys
from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
z=sys.argv[1]; G=f'work/geo/{z}/'; P=Image.open(G+'P3.png'); B=pickle.load(open(G+'s5.pkl','rb')); R=json.load(open(f'out/{z}-extra.json'))[0]['roads']; out=[]
for a in sys.argv[3:]:
    x,y,h=[int(v) for v in a.split(',')]; im=P.crop(((x-h)*3,(y-h)*3,(x+h)*3,(y+h)*3)).convert('RGB').resize((640,640)); d=ImageDraw.Draw(im); s=320/h; T=lambda p:((p[0]-x+h)*s,(p[1]-y+h)*s)
    for b in B:
        q=b['p']; bb=q.bounds
        if bb[2]<x-h or bb[0]>x+h or bb[3]<y-h or bb[1]>y+h: continue
        d.line([T(c) for c in q.exterior.coords],fill={'osm':(255,60,60)}.get(b['src'],(255,170,0)),width=2)
    for e in R['e']:
        n,m=R['n'][e[0]],R['n'][e[1]]
        if min(n[0],m[0])>x+h or max(n[0],m[0])<x-h or min(n[1],m[1])>y+h or max(n[1],m[1])<y-h: continue
        d.line([T(n),T(m)],fill=(0,255,255) if e[5] else (255,0,255),width=max(1,int(1)))
        d.ellipse([T(n)[0]-3,T(n)[1]-3,T(n)[0]+3,T(n)[1]+3],outline=(0,255,0))
    d.ellipse([314,314,326,326],outline=(255,255,0),width=2); out.append(im)
w=Image.new('RGB',(640*min(3,len(out)),640*((len(out)+2)//3)))
for i,im in enumerate(out): w.paste(im,(640*(i%3),640*(i//3)))
w.save(sys.argv[2],quality=80)
