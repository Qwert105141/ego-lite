// High-resolution materials for the realistic style: painted on the GPU at start-up, no image files.
const MAT = (() => {
  // name, tile size in metres, label for the inspector
  const L = [
    ['asphalt', 3, '瀝青路面'], ['concrete', 4, '清水混凝土'], ['slab', 4, '混凝土鋪面'], ['brickpave', 1.6, '紅磚鋪面'], ['tilepave', 2.4, '石材鋪面'], ['grass', 2.5, '草皮'], ['dry', 2.5, '乾草地'], ['dirt', 3, '泥土'],
    ['rubber', 1.5, 'PU 跑道'], ['court', 3, '壓克力球場'], ['turf', 1.5, '人工草皮'], ['crop', 2, '農作'], ['mosaic', 1, '小口磚外牆'], ['brickwall', 1.2, '二丁掛面磚'], ['stone', 2.4, '石材掛板'], ['plaster', 4, '粉刷牆面'],
    ['corrug', 1, '金屬浪板'], ['panel', 2, '烤漆鋼板'], ['membrane', 4, '屋頂防水層'], ['pv', 2, '太陽能板'], ['planks', 1.6, '木棧板'], ['wood', 1, '木地板'], ['terrazzo', 2.4, '磨石子地磚'], ['carpet', 1, '地毯'],
    ['gym', 2, '球場木地板'], ['hedge', 1, '樹籬'], ['rock', 3, '岩石'], ['rubble', 2.5, '瓦礫'], ['louver', .8, '遮陽百葉'], ['ceiling', 2.4, '輕鋼架天花板'], ['bark', 1, '樹皮'], ['gravel', 2, '碎石'], ['wave', 8, '水面波紋'], ['plastic', 1, '塑膠座椅'], ['grasspave', 1.2, '植草磚'],
    ['cloth', .055, '針織棉布'], ['denim', .05, '丹寧斜紋布'], ['leather', .16, '皮革'], ['skin', .06, '皮膚'], ['hair', .10, '頭髮'], ['brushed', .30, '髮絲紋裸鋼'], ['galv', .60, '鍍鋅鋼'], ['iron', .50, '烤漆鑄鐵（邊角掉漆）'], ['canvas', .07, '帆布尼龍'], ['tyre', .22, '輪胎橡膠'], ['lacquer', .25, '汽車烤漆'], ['rusty', .80, '生鏽烤漆鋼'], ['card', .40, '瓦楞紙'], ['ctn', 1.12, '貨櫃波浪鋼板']];
  const I = {}; L.forEach((l, i) => I[l[0]] = i);
  // block -> [material, roughness, metal, tint override]
  const M = {
    grass: ['grass', .95, 0, '#66753f'], drygrass: ['dry', .95, 0, '#8b7e60'], dirt: ['dirt', .95, 0, '#7a644c'], stone: ['rock', .9], asphalt: ['asphalt', .92, 0, '#56575a'], asphalt_w: ['asphalt', .92, 0, '#56575a'], asphalt_y: ['asphalt', .92, 0, '#56575a'], paver: ['brickpave', .86, 0, '#7c7571'], grasspave: ['grasspave', .95, 0, '#86866f'], kerb: ['concrete', .85, 0, '#a3a199'], concrete: ['concrete', .85, 0, '#99968e'], brickpave: ['brickpave', .82, 0, '#a8705d'], tilepave: ['tilepave', .7, 0, '#b8ae9a'], infield: ['dirt', .95],
    track_blue: ['rubber', .9], track_red: ['rubber', .9], court_blue: ['court', .8, 0, '#28568c'], court_green: ['court', .8, 0, '#577f62'], line_white: ['court', .7], turf_a: ['turf', .95, 0, '#466c42'], turf_b: ['turf', .95, 0, '#547c4d'], crop_a: ['crop', .95, 0, '#4b5c33'], crop_b: ['crop', .95, 0, '#586b3c'], crop_c: ['dry', .95, 0, '#8a7f5e'], mud: ['dirt', .8],
    brick_red: ['brickwall', .7], brick_pink: ['brickwall', .7], tan: ['mosaic', .55], tan_dk: ['mosaic', .55], stonebeige: ['stone', .6], cream: ['plaster', .8], granite: ['stone', .4], granite_dk: ['stone', .35], white: ['plaster', .7], wall_gray: ['mosaic', .5], wall_pink: ['mosaic', .55],
    louver_green: ['louver', .45], louver_gray: ['louver', .40, 1], steel_green: ['panel', .4], steel_blue: ['panel', .4], steel_red: ['panel', .35], steel_dark: ['panel', .42], steel_white: ['panel', .4], roof_gray: ['membrane', .9], roof_pv: ['pv', .15], roof_white: ['membrane', .8, 0, '#cfcfc9'], roof_metal: ['corrug', .6, .15, '#8e999f'], roof_green: ['corrug', .45],
    wood: ['planks', .7], marble: ['stone', .3], bronze: ['panel', .4, 1], gold: ['panel', .3, 1], rock: ['rock', .9], gate_brown: ['brickwall', .65], gate_band: ['stone', .5], town_white: ['mosaic', .5], town_gray: ['concrete', .8], town_brown: ['brickwall', .6], town_beige: ['mosaic', .55], roof_red: ['corrug', .55], roof_tin: ['corrug', .66, 0, '#a7b1b1'],
    seat_red: ['plastic', .5], seat_org: ['plastic', .5], seat_gray: ['plastic', .5], awning: ['corrug', .7], chrome: ['panel', .12, 1], rust: ['rubble', .9], windmill: ['panel', .5], container: ['corrug', .5], solar_side: ['corrug', .4, 1], road_red: ['asphalt', .85, 0, '#8f3f37'], plank: ['planks', .75], hedge: ['hedge', .9, 0, '#56703c'],
    floor_terrazzo: ['terrazzo', .22], floor_wood: ['wood', .4], floor_carpet: ['carpet', 1], floor_gym: ['gym', .2], wall_in: ['plaster', .85], wall_mint: ['plaster', .6, 0, '#a3c4ad'], wall_sand: ['plaster', .6, 0, '#d6c094'], wall_blue: ['plaster', .6, 0, '#adc3d2'], wall_tile: ['mosaic', .25, 0, '#e6eeee'], ceil_light: ['ceiling', .9], stair: ['terrazzo', .4], runway: ['asphalt', .85, 0, '#3f4246'], runway_w: ['asphalt', .85, 0, '#3f4246'], apron: ['slab', .85, 0, '#8f908b'], hangar: ['corrug', .45], rubble: ['rubble', .95], water: ['wave', .08, 0, '#2f6f86'],
    forest: ['dirt', .95, 0, '#46522f'], ghost: ['panel', .5], roof_blue: ['corrug', .45], roof_orange: ['corrug', .5], quay: ['slab', .85, 0, '#a9a79f'], rock_dark: ['rock', .9, 0, '#6f6a62'], ballast: ['gravel', .95, 0, '#77716a'], deck_wood: ['planks', .75], town_pink: ['mosaic', .55], town_green: ['mosaic', .55], runway_w: ['asphalt', .85, 0, '#3f4246'] };
  const FS = `in vec2 q;layout(location=0) out vec4 A;layout(location=1) out vec4 N;uniform int kind;
float h2(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float vn(vec2 p,float w){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h2(mod(i,w)),h2(mod(i+vec2(1,0),w)),f.x),mix(h2(mod(i+vec2(0,1),w)),h2(mod(i+1.,w)),f.x),f.y);}
float fb(vec2 u,float w,int o){float s=0.,a=.5,t=0.;for(int i=0;i<o;i++){s+=a*vn(u*w,w);t+=a;w*=2.;a*=.5;}return s/t;}
vec3 vor(vec2 u,float w){vec2 p=u*w,i=floor(p),f=fract(p);float d=9.,d2=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),c=mod(i+g,w);vec2 o=vec2(h2(c),h2(c+31.7));float l=length(g+o-f);if(l<d){d2=d;d=l;id=h2(c+7.3);}else if(l<d2)d2=l;}return vec3(d,d2,id);}
// tiles: xy local 0..1, z edge distance (in tile units), w random
vec4 tl(vec2 u,vec2 n,float sh){vec2 p=u*n;float r=floor(p.y);p.x+=mod(r,2.)*sh;vec2 c=floor(p),f=fract(p);vec2 e=min(f,1.-f)/n*max(n.x,n.y);return vec4(f,min(e.x,e.y),h2(mod(c,n)+3.1));}
float ht;vec3 cl;float ro;
void mat(vec2 u){
  float n1=fb(u,4.,6),n2=fb(u+.37,32.,3),n3=fb(u+.71,96.,2);cl=vec3(.8);ht=.5;ro=.5;
  if(kind==0){vec3 v=vor(u,150.);float s=smoothstep(.62,.2,v.x);cl=vec3(.70+.22*(v.z-.35)*s+.14*(n1-.5)+.07*(n3-.5));ht=.45+.22*s*v.z+.08*n2;ro=.62+.2*v.z;float cr=abs(fb(u+.2,5.,4)-.5);cl*=mix(.78,1.,smoothstep(.0,.005,cr+step(.47,n1)));}
  else if(kind==1){cl=vec3(.80+.16*(n1-.5)+.06*(n2-.5));vec2 g=abs(fract(u*vec2(2.,2.))-.5);float j=smoothstep(.496,.489,max(g.x,g.y));cl*=mix(.82,1.,j);vec2 b=fract(u*4.+.25)-.5;float bh=smoothstep(.028,.018,length(b));cl*=1.-.25*bh;ht=.5+.12*(n2-.5)+.25*(j-1.)-.3*bh+.08*(n3-.5);ro=.5+.2*n1;}
  else if(kind==2){vec4 t=tl(u,vec2(4.,4.),0.);float j=smoothstep(.0,.018,t.z);cl=vec3(.74+.14*(t.w-.5)+.18*(n1-.5)+.05*(n3-.5))*mix(.6,1.,j);ht=.2+.4*j+.06*n3;}
  else if(kind==3){vec4 t=tl(u,vec2(8.,16.),.5);float j=smoothstep(.02,.09,t.z);vec3 c=mix(vec3(.62,.60,.60),vec3(.95,.92,.90),t.w)*(.86+.2*n2);cl=mix(vec3(.62,.62,.58),c,j);ht=.2+.45*j+.1*n3;}
  else if(kind==4){vec4 t=tl(u,vec2(6.,6.),0.);float j=smoothstep(.01,.035,t.z);cl=vec3(.74+.18*(t.w-.5)+.08*(n2-.5))*mix(.62,1.,j);ht=.2+.45*j+.04*n3;ro=.4+.3*t.w;}
  else if(kind==5||kind==10||kind==6){ // blades scattered freely, neighbours included so no grid shows
    vec2 w=kind==5?vec2(34.):kind==10?vec2(46.):vec2(28.,22.);float a=0.,sh=0.;for(int k=0;k<4;k++){float fk=float(k);vec2 p=u*w+vec2(fk*7.3,fk*3.1),c=floor(p);for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=c+vec2(x,y),m=mod(g,w);float r=h2(m+fk*11.),r2=h2(m*1.7+fk*5.+3.),r3=h2(m+41.+fk);vec2 f=p-(g+vec2(r2,r3));float an=r*6.2832;f=mat2(cos(an),-sin(an),sin(an),cos(an))*f;f.x+=f.y*f.y*(r2-.5)*.9;float tp=1.-abs(f.y)/.85;float bl=smoothstep(.0,.05,.085*tp-abs(f.x)+.02)*step(0.,tp)*(.45+.55*r3);if(bl>a){a=bl;sh=r2;}}}
    if(kind==6){cl=mix(vec3(.52,.46,.37),mix(vec3(.72,.70,.58),vec3(1.06,1.0,.86),sh),clamp(a*1.2,0.,1.))*(.78+.4*n1);cl=mix(cl,vec3(.60,.74,.42),smoothstep(.55,.8,fb(u+.5,6.,4))*.5);ro=.85;}
    else{cl=mix(vec3(.40,.44,.33),mix(vec3(.70,.78,.58),vec3(1.05,1.05,.82),sh),clamp(a*1.2,0.,1.))*(.80+.42*n1);ro=.8;if(kind==5){float d=smoothstep(.66,.76,n1);cl=mix(cl,vec3(1.08,.9,.62)*.85,d*.4);}}ht=a*.6;}
  else if(kind==7){vec3 v=vor(u,26.);float pb=smoothstep(.34,.12,v.x)*step(.72,v.z);cl=vec3(.72+.42*(n1-.5)+.24*(n2-.5))+pb*vec3(.18,.17,.15);ht=.35+.4*n1+.2*n2+.35*pb;ro=.8;}
  else if(kind==8){vec3 v=vor(u,110.);cl=vec3(.66+.30*v.z*smoothstep(.6,.1,v.x)+.08*(n1-.5));ht=.4+.4*smoothstep(.6,.1,v.x)*v.z;}
  else if(kind==9){cl=vec3(.80+.10*(n1-.5)+.05*(n3-.5));ht=.5+.12*(n3-.5);}
  else if(kind==11){float r=sin(u.x*6.2832*4.)*.5+.5;vec3 v=vor(u,20.);cl=mix(vec3(.46,.38,.28),mix(vec3(.62,.74,.5),vec3(.95,.99,.74),v.z),smoothstep(.12,.42,r+.25*(n2-.5)))*(.75+.3*smoothstep(.7,.1,v.x));ht=r*.7+.2*v.z;ro=.85;}
  else if(kind==12){vec4 t=tl(u,vec2(10.,20.),0.);float j=smoothstep(.03,.11,t.z);cl=mix(vec3(.60),vec3(.80+.14*(t.w-.5)+.05*(n1-.5)),j);ht=.25+.4*j+.05*t.w;ro=mix(.9,.35+.2*t.w,j);}
  else if(kind==13){vec4 t=tl(u,vec2(5.,18.),.5);float j=smoothstep(.03,.13,t.z);cl=mix(vec3(.72,.72,.70)*.9,vec3(.80+.26*(t.w-.5)+.10*(n2-.5)),j);ht=.22+.42*j+.08*n3*j;ro=mix(.95,.55,j);}
  else if(kind==14){vec4 t=tl(u,vec2(2.,4.),0.);float j=smoothstep(.0,.010,t.z);vec3 v=vor(u,120.);cl=vec3(.78+.08*(t.w-.5)+.12*(n1-.5))+vec3(.10*(v.z-.5));cl*=mix(.45,1.,j);ht=.2+.45*j+.02*v.z;ro=.3+.15*v.z;}
  else if(kind==15){cl=vec3(.82+.08*(n1-.5)+.03*(n3-.5));ht=.5+.10*(n3-.5)+.06*(n2-.5);ro=.7;}
  else if(kind==16){float r=smoothstep(.10,.80,sin(u.x*6.2832*8.)*.5+.5);cl=vec3(.70+.18*r+.08*(n1-.5));ht=r;ro=.5+.2*n1;}
  else if(kind==17){vec2 g=abs(fract(u*2.)-.5);float j=smoothstep(.498,.492,max(g.x,g.y));cl=vec3(.82+.05*(n1-.5))*mix(.6,1.,j);ht=.3+.3*j;ro=.4+.15*n1;}
  else if(kind==18){float s=smoothstep(.0,.006,abs(fract(u.x*4.)-.5)-.0);cl=vec3(.74+.30*(n1-.5)+.10*(n2-.5))*mix(.86,1.,s);float p=smoothstep(.62,.72,fb(u+.13,3.,5));cl*=1.-.22*p;ht=.5+.1*n2-.12*(1.-s);ro=.7-.3*p;}
  else if(kind==19){vec2 c=fract(u*vec2(12.,12.)),p=fract(u*vec2(2.,1.));float g=step(.035,min(min(c.x,1.-c.x),min(c.y,1.-c.y)));float fr=step(.018,min(min(p.x,1.-p.x),min(p.y,1.-p.y)*.5));cl=mix(vec3(1.3),mix(vec3(1.05),vec3(.72,.74,.80)*(1.+.2*n1),g),fr);float bb=step(.94,abs(fract(u.x*36.)-.5)*2.);cl+=bb*.12*g*fr;ht=.4+.3*(1.-fr);ro=mix(.6,.15,fr);}
  else if(kind==20||kind==21){vec2 n=kind==20?vec2(1.,10.):vec2(1.,8.);float r=floor(u.y*n.y);float o=h2(vec2(r,2.));float xx=fract(u.x+o);float g=vn(vec2(xx*4.,u.y*160.),160.);float g2=fb(vec2(xx,u.y*6.+o),6.,4);float e=min(fract(u.y*n.y),1.-fract(u.y*n.y));float j=smoothstep(.01,.05,e)*smoothstep(.0,.004,min(xx,1.-xx));cl=vec3(.70+.20*(o-.5)+.16*(g-.5)+.25*(g2-.5))*vec3(1.06,1.,.92)*mix(.42,1.,j);ht=.25+.4*j+.08*g;ro=.5+.2*g;}
  else if(kind==22){vec4 t=tl(u,vec2(4.,4.),0.);vec3 v=vor(u,70.);float j=smoothstep(.0,.008,t.z);cl=mix(vec3(.80),vec3(.55+.55*v.z),smoothstep(.42,.25,v.x)*.45)*(.98+.08*(t.w-.5));cl*=mix(.72,1.,j);ht=.5+.03*j;ro=.2;}
  else if(kind==23){float w=vn(u*120.,120.);cl=vec3(.70+.30*(w-.5)+.14*(n1-.5));ht=w;ro=1.;}
  else if(kind==24){float r=floor(u.y*16.),o=h2(vec2(r,5.));float xx=fract(u.x*2.+o),c=floor(u.x*2.+o);float t=h2(vec2(mod(c,2.),r));float e=min(fract(u.y*16.),1.-fract(u.y*16.));float j=smoothstep(.0,.05,e)*smoothstep(.0,.006,min(xx,1.-xx));float g=vn(vec2(u.x*6.,u.y*220.),220.);cl=vec3(.82+.18*(t-.5)+.10*(g-.5))*mix(.7,1.,j);ht=.5+.04*j;ro=.2;}
  else if(kind==25){float a=0.,sh=0.;for(int k=0;k<4;k++){vec3 v=vor(u+float(k)*.137,14.+float(k)*3.);float s=smoothstep(.5,.1,v.x)*(.55+.45*v.z);if(s>a){a=s;sh=v.z;}}cl=mix(vec3(.24,.30,.18),mix(vec3(.66,.78,.52),vec3(1.05,1.08,.78),sh),a);ht=a;ro=.6;}
  else if(kind==26){vec3 v=vor(u,6.),w=vor(u+.3,17.);cl=vec3(.62+.30*(n1-.5)+.24*v.z+.14*(n2-.5))*mix(.62,1.,smoothstep(.02,.14,v.y-v.x));ht=.3+.45*smoothstep(.0,.3,v.y-v.x)+.2*w.x+.1*n2;ro=.8;}
  else if(kind==27){vec3 v=vor(u,9.),w=vor(u+.41,24.);float e=smoothstep(.02,.12,v.y-v.x);cl=mix(vec3(.34,.32,.30),mix(vec3(.62,.60,.58),vec3(1.02,.88,.78),v.z),e)*(.8+.35*w.z)*(.85+.3*n2);ht=e*(.3+.5*v.z)+.2*smoothstep(.0,.2,w.y-w.x);ro=.9;}
  else if(kind==28){float r=fract(u.y*8.);cl=vec3(.88-.55*smoothstep(.55,.95,r))*(.95+.1*n1);ht=1.-r;ro=.5;}
  else if(kind==29){vec4 t=tl(u,vec2(4.,4.),0.);float j=smoothstep(.012,.022,t.z);vec3 v=vor(u,64.);cl=mix(vec3(.95),vec3(.88-.22*smoothstep(.22,.12,v.x)*step(.6,v.z)),j);ht=.6-.1*j;ro=.9;}
  else if(kind==30){float r=vn(vec2(u.x*22.,u.y*5.),110.);float s=vn(vec2(u.x*50.+n1*3.,u.y*9.),450.);cl=vec3(.45+.6*r*s+.2*n1);ht=r*.7+s*.3;ro=.9;}
  else if(kind==31){vec3 v=vor(u,34.);float s=smoothstep(.55,.15,v.x);cl=vec3(.40+.6*v.z*s);ht=s*(.5+.5*v.z);ro=.85;}
  else if(kind==32){ht=fb(u,6.,5)*.7+fb(u+.31,18.,4)*.5;cl=vec3(ht);}
  else if(kind==34){vec2 c=fract(u*3.)-.5;c=abs(c);float h=smoothstep(.37,.33,max(c.x,c.y));float r=max(abs(fract(u.x*3.)-.5),abs(fract(u.y*3.)-.5));vec3 v=vor(u,60.);cl=mix(vec3(.92+.10*(n1-.5)+.06*(n3-.5)),mix(vec3(.42,.40,.28),vec3(.62,.80,.36),v.z*.7+.3*n2),h);cl*=mix(.7,1.,smoothstep(.5,.485,r));ht=mix(.62,.25+.4*v.z,h);ro=.85;}
  else if(kind==35){vec2 g=u*vec2(28.,20.);float c=fract(g.x)-.5;float k=sin((g.y+abs(c)*1.1)*6.2832)*.5+.5;float e=smoothstep(.5,.30,abs(c));cl=vec3(.80+.10*(k-.5)*e+.10*(n1-.5)+.05*(n3-.5));ht=(.35+.65*k)*e;ro=.92;}
  else if(kind==36){vec2 g=u*48.;float k=sin((g.x+g.y)*6.2832*.5)*.5+.5,t=vn(u*vec2(96.,24.),96.);cl=vec3(.62+.34*k*(.6+.8*t)+.16*(n1-.5));cl.b*=1.04;ht=k*.8+.2*t;ro=.88;}
  else if(kind==37){vec3 v=vor(u,30.),w=vor(u+.3,64.);float s=smoothstep(.02,.20,v.y-v.x);cl=vec3(.80+.08*(n1-.5))*mix(.72,1.,s);ht=.2+.6*s-.12*w.x;ro=.42+.16*(1.-s);}
  else if(kind==38){vec3 v=vor(u,60.);float s=smoothstep(.0,.16,v.y-v.x);cl=vec3(.82)+vec3(.05,-.01,-.02)*(n1-.5)*2.+vec3(.02*(n2-.5));cl*=mix(.94,1.,s);ht=.4+.3*s+.1*n3;ro=.48+.10*(1.-s);}
  else if(kind==39){float r=vn(vec2(u.x*90.,u.y*5.),90.),s=vn(vec2(u.x*220.+n1*4.,u.y*9.),220.);cl=vec3(.55+.55*r*s+.12*(n1-.5));ht=r*.6+s*.4;ro=.36+.2*s;}
  else if(kind==40){float r=vn(vec2(u.x*4.,u.y*260.),260.),s=vn(vec2(u.x*2.,u.y*90.+3.),90.);cl=vec3(.82+.08*(r-.5)+.05*(s-.5));ht=.5+.3*(r-.5);ro=.36+.35*r;}
  else if(kind==41){vec3 v=vor(u,11.);cl=vec3(.74+.20*(v.z-.5)+.05*(n2-.5));cl*=1.-.25*smoothstep(.60,.78,fb(u+.4,5.,5));ht=.5+.04*v.z;ro=.40+.35*v.z;}
  else if(kind==42){float c=.85*smoothstep(.745,.775,fb(u+.17,14.,5)+.06*(n3-.5));cl=mix(vec3(.80+.07*(n1-.5)+.05*(n3-.5)),vec3(.36,.24,.17)*(.8+.5*n2),c);ht=.5+.10*(n3-.5)-.35*c;ro=mix(.42+.12*n2,.95,c);}
  else if(kind==43){vec2 g=u*26.;vec2 f=fract(g)-.5;float o=mod(floor(g.x)+floor(g.y),2.);float k=o>.5?1.-abs(f.x)*1.6:1.-abs(f.y)*1.6;cl=vec3(.74+.16*k+.10*(n1-.5));ht=k;ro=.70+.15*(1.-k);}
  else if(kind==44){float r=smoothstep(.10,.16,abs(fract(u.x*4.)-.5))*smoothstep(.06,.12,abs(fract(u.y*7.+floor(u.x*4.)*.5)-.5));cl=vec3(.70+.18*r+.22*(n1-.5)+.06*(n3-.5));ht=.2+.55*r+.05*n3;ro=.86;}
  else if(kind==45){cl=vec3(.835+.02*(n3-.5));ht=.5+.16*(fb(u+.2,20.,2)-.5);float d=smoothstep(.80,.86,vn(u*70.,70.))*smoothstep(.55,.7,n1);cl*=1.-.12*d;ro=.45+.5*d;}
  else if(kind==46){float c=smoothstep(.60,.72,fb(u+.11,7.,6)),s=smoothstep(.48,.80,vn(vec2(u.x*26.,u.y*3.),26.))*smoothstep(.35,.6,n1);float r=max(c,s*.6);cl=mix(vec3(.80+.08*(n1-.5)),vec3(.52,.27,.14)*(.65+.8*n2),r);ht=.5-.2*c+.18*n3*r;ro=mix(.45,.96,r);}
  else if(kind==47){float k=sin(u.x*6.2832*60.)*.5+.5;cl=vec3(.80+.05*(k-.5)+.10*(n1-.5)+.04*(n3-.5));ht=.5+.12*k;ro=.95;}
  else if(kind==48){float f=abs(fract(u.x*4.)-.5)*2.,r=smoothstep(.22,.44,f)*(1.-smoothstep(.98,1.,f)*0.);cl=vec3(.62+.24*r+.10*(n1-.5)+.04*(n3-.5));float c=smoothstep(.735,.775,fb(u+.23,14.,5)),s=smoothstep(.72,.95,vn(vec2(u.x*34.,u.y*2.),34.))*smoothstep(.4,.65,n1);float q=max(c*.8,s*.28);cl=mix(cl,vec3(.42,.24,.14)*(.6+.8*n2)*(.7+.3*r),q);ht=r;ro=mix(.50,.95,q);}
  else {cl=vec3(.82+.04*(n1-.5));ht=.5+.05*n3;ro=.4;}
}
uniform float bump;
void main(){float e=1./512.;mat(fract(q+vec2(e,0.)));float hx=ht;mat(fract(q+vec2(0.,e)));float hy=ht;mat(q);vec2 n=vec2(ht-hx,ht-hy)*bump;n/=sqrt(1.+dot(n,n));A=vec4(sqrt(clamp(cl*.8,0.,1.)),ht);N=vec4(n*.5+.5,ro,ht);}`;
  const BUMP = [1.6, 2.5, 5, 7, 5, 7, 6, 8, 5, 1.2, 8, 9, 5, 7, 4, 1.6, 7, 3, 2, 4, 5, 2, .6, 5, .6, 10, 9, 12, 10, 2, 9, 9, 10, 1, 7, 3.2, 3, 5, 1.6, 4, 1.4, 1, 3, 6, 7, .5, 5, 1.6, 9];
  let texA, texN, lut, size;
  function bake(gl, prog, sz, aniso) {
    size = sz; const P = prog(`out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p*.5+.5;gl_Position=vec4(p,0.,1.);}`, FS), mk = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(sz) + 1, gl.RGBA8, sz, sz, L.length); return t; };
    texA = mk(); texN = mk(); const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, sz, sz); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.useProgram(P.p); gl.bindVertexArray(null);
    for (let i = 0; i < L.length; i++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, texA, 0, i); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, texN, 0, i); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); gl.uniform1i(P.u.kind, i); gl.uniform1f(P.u.bump, BUMP[i] * 1.0); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb);
    for (const t of [texA, texN]) { gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.REPEAT); if (aniso) gl.texParameterf(gl.TEXTURE_2D_ARRAY, aniso.e, aniso.v); }
    return { texA, texN };
  }
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  function table(names, tx) { // 256 x 2: [layer, size, roughness, metal] / [tint, class]   class: 1 glass, 2 light panel
    const px = new Uint8Array(256 * 2 * 4), tint = [];
    names.forEach((n, i) => {
      const m = M[n] || ['plaster', .8], l = I[m[0]]; let c = m[3] ? hex(m[3]) : tx.avg[tx.LAY[i * 3 + 1]] || [180, 180, 180]; if (/^floor|wall_in|ceil/.test(n)) c = { floor_terrazzo: [205, 200, 190], floor_wood: [176, 128, 84], floor_carpet: [92, 104, 122], floor_gym: [214, 160, 98], wall_in: [236, 232, 222], ceil_light: [240, 240, 236] }[n];
      px.set([l, Math.round(L[l][1] * 16), (m[1] ?? .8) * 255, (m[2] || 0) * 255], i * 4); const g = /^win_|town_win|red_glass|indoor/.test(n);
      px.set([...c.map(v => Math.max(0, Math.min(255, v))), g ? 128 : n === 'ceil_light' ? 255 : 0], (256 + i) * 4); tint[i] = c;
    });
    return { px, tint };
  }
  // things that are not part of the block map: code in the model -> [texture, roughness, metal]. Metal is 1 only where metal lies bare
  const X = []; const X_ = { 0: ['plastic', .58, 0, '霧面塑膠與漆面'], 1: ['lacquer', .24, 0, '汽車烤漆（透明漆層）'], 2: ['plastic', .05, 0, '玻璃'], 3: ['plastic', .5, 0, '燈罩與發光面'], 5: ['tyre', .92, 0, '橡膠輪胎'], 6: ['plaster', .8, 0, '遠方樓房外牆'], 16: ['cloth', .95, 0, '棉質上衣'], 17: ['denim', .90, 0, '牛仔布長褲'], 18: ['leather', .48, 0, '皮革'], 19: ['skin', .50, 0, '皮膚'], 20: ['hair', .44, 0, '頭髮'], 21: ['wood', .62, 0, '木頭'], 22: ['concrete', .88, 0, '水泥預鑄件'], 23: ['stone', .42, 0, '花崗石'], 24: ['galv', .46, 1, '鍍鋅鋼（裸露）'], 25: ['iron', .52, 0, '烤漆鑄鐵'], 26: ['canvas', .84, 0, '帆布、尼龍'], 27: ['card', .92, 0, '紙箱'], 28: ['plastic', .36, 0, '亮面塑膠'], 29: ['rusty', .62, 0, '生鏽的烤漆鋼'], 30: ['brushed', .30, 1, '髮絲紋裸鋼'], 31: ['hedge', .62, 0, '樹葉'], 32: ['brickwall', .80, 0, '磚'], 33: ['tilepave', .28, 0, '陶瓷'], 34: ['bark', .92, 0, '樹皮'], 35: ['gravel', .95, 0, '碎石與土'], 36: ['ctn', .50, 0, '貨櫃波浪鋼板（烤漆）'] };
  for (let i = 0; i < 37; i++) { const m = X_[i] || X_[0]; X.push({ i, on: !!X_[i], n: m[3], t: m[0], ro: m[1], me: m[2] }); }
  return { L, I, M, X, bake, table, get size() { return size; } };
})();
