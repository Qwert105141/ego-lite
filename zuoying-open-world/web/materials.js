// High-resolution materials for the realistic style: painted on the GPU at start-up, no image files.
const MAT = (() => {
  // name, tile size in metres, label for the inspector
  const L = [
    ['asphalt', 3, '瀝青路面'], ['concrete', 4, '清水混凝土'], ['slab', 4, '混凝土鋪面'], ['brickpave', 1.6, '紅磚鋪面'], ['tilepave', 2.4, '石材鋪面'], ['grass', 2.5, '草皮'], ['dry', 2.5, '乾草地'], ['dirt', 3, '泥土'],
    ['rubber', 1.5, 'PU 跑道'], ['court', 3, '壓克力球場'], ['turf', 1.5, '人工草皮'], ['crop', 2, '農作'], ['mosaic', 1, '小口磚外牆'], ['brickwall', 1.2, '二丁掛面磚'], ['stone', 2.4, '石材掛板'], ['plaster', 4, '粉刷牆面'],
    ['corrug', 1, '金屬浪板'], ['panel', 2, '烤漆鋼板'], ['membrane', 4, '屋頂防水層'], ['pv', 2, '太陽能板'], ['planks', 1.6, '木棧板'], ['wood', 1, '木地板'], ['terrazzo', 2.4, '磨石子地磚'], ['carpet', 1, '地毯'],
    ['gym', 2, '球場木地板'], ['hedge', 1, '樹籬'], ['rock', 3, '岩石'], ['rubble', 2.5, '瓦礫'], ['louver', .8, '遮陽百葉'], ['ceiling', 2.4, '輕鋼架天花板'], ['bark', 1, '樹皮'], ['gravel', 2, '碎石'], ['wave', 8, '水面波紋'], ['plastic', 1, '塑膠座椅'], ['grasspave', 1.2, '植草磚'],
    ['knit', .10, '棉布'], ['denim', .09, '牛仔布'], ['nylon', .07, '尼龍（防撕裂格紋）'], ['canvas', .12, '帆布'], ['leather', .16, '皮革'], ['wool', .14, '毛呢'], ['skin', .07, '皮膚'], ['hair', .10, '頭髮'], ['carpaint', .5, '汽車烤漆'], ['powder', .5, '粉體烤漆（刮痕）'], ['brushed', .5, '髮絲紋金屬'], ['galv', .7, '熱浸鍍鋅'], ['rust', .9, '鏽蝕鋼'], ['tyre', .22, '橡膠'], ['foam', .16, '保麗龍'], ['glaze', .5, '釉面陶瓷'], ['rope', .12, '繩索編織'], ['card', .3, '瓦楞紙板'], ['speck', .7, '花崗石（燒面）'], ['terra', .4, '素燒陶'], ['cast', .6, '鑄鐵烤漆'], ['tarp', .10, '塑膠帆布'],
    ['washed', 1.6, '抿石子'], ['hextile', .9, '六角磚'], ['oldasph', 3, '老舊瀝青'], ['cobble', 1.4, '小石塊鋪面'],
    ['rooftile', 1.2, '琉璃筒瓦'], ['cutporc', .6, '剪黏瓷片'], ['scale', .9, '龍鱗瓷片'], ['coral', 2.4, '咾咕石牆'], ['lacquer', .8, '朱漆木作']];
  const I = {}; L.forEach((l, i) => I[l[0]] = i);
  // block -> [material, roughness, metal, tint override]
  const M = {
    grass: ['grass', .95, 0, '#66753f'], drygrass: ['dry', .95, 0, '#8b7e60'], dirt: ['dirt', .95, 0, '#7a644c'], stone: ['rock', .9], asphalt: ['asphalt', .92, 0, '#56575a'], asphalt_w: ['asphalt', .92, 0, '#56575a'], asphalt_y: ['asphalt', .92, 0, '#56575a'], paver: ['brickpave', .86, 0, '#7c7571'], grasspave: ['grasspave', .95, 0, '#86866f'], kerb: ['concrete', .85, 0, '#a3a199'], concrete: ['concrete', .85, 0, '#99968e'], brickpave: ['brickpave', .82, 0, '#a8705d'], tilepave: ['tilepave', .7, 0, '#b8ae9a'], infield: ['dirt', .95],
    track_blue: ['rubber', .9], track_red: ['rubber', .9], court_blue: ['court', .8, 0, '#28568c'], court_green: ['court', .8, 0, '#577f62'], line_white: ['court', .7], turf_a: ['turf', .95, 0, '#466c42'], turf_b: ['turf', .95, 0, '#547c4d'], crop_a: ['crop', .95, 0, '#4b5c33'], crop_b: ['crop', .95, 0, '#586b3c'], crop_c: ['dry', .95, 0, '#8a7f5e'], mud: ['dirt', .8],
    brick_red: ['brickwall', .7], brick_pink: ['brickwall', .7], tan: ['mosaic', .55], tan_dk: ['mosaic', .55], stonebeige: ['stone', .6], cream: ['plaster', .8], granite: ['stone', .4], granite_dk: ['stone', .35], white: ['plaster', .7], wall_gray: ['mosaic', .5], wall_pink: ['mosaic', .55],
    louver_green: ['louver', .45, 0], louver_gray: ['louver', .4, 1], steel_green: ['panel', .4, 0], steel_blue: ['panel', .4, 0], steel_red: ['panel', .35, 0], steel_dark: ['panel', .4, 0], steel_white: ['panel', .4, 0], roof_gray: ['membrane', .9], roof_pv: ['pv', .15, 0], roof_white: ['membrane', .8, 0, '#cfcfc9'], roof_metal: ['corrug', .4, 1], roof_green: ['corrug', .45, 0],
    wood: ['planks', .7], marble: ['stone', .3], bronze: ['panel', .4, 1], gold: ['panel', .3, 1], rock: ['rock', .9], gate_brown: ['brickwall', .65], gate_band: ['stone', .5], town_white: ['mosaic', .5], town_gray: ['concrete', .8], town_brown: ['brickwall', .6], town_beige: ['mosaic', .55], roof_red: ['corrug', .55, 0], roof_tin: ['corrug', .45, 1],
    seat_red: ['plastic', .5], seat_org: ['plastic', .5], seat_gray: ['plastic', .5], awning: ['corrug', .7], chrome: ['panel', .12, 1], rust: ['rubble', .9], windmill: ['panel', .5], container: ['corrug', .5, 0], solar_side: ['corrug', .4, 1], road_red: ['asphalt', .85, 0, '#8f3f37'], plank: ['planks', .75], hedge: ['hedge', .9, 0, '#56703c'],
    floor_terrazzo: ['terrazzo', .22], floor_wood: ['wood', .4], floor_carpet: ['carpet', 1], floor_gym: ['gym', .2], wall_in: ['plaster', .85], wall_mint: ['plaster', .6, 0, '#a3c4ad'], wall_sand: ['plaster', .6, 0, '#d6c094'], wall_blue: ['plaster', .6, 0, '#adc3d2'], wall_tile: ['mosaic', .25, 0, '#e6eeee'], ceil_light: ['ceiling', .9], stair: ['terrazzo', .4], runway: ['asphalt', .85, 0, '#3f4246'], runway_w: ['asphalt', .85, 0, '#3f4246'], apron: ['slab', .85, 0, '#8f908b'], hangar: ['corrug', .45, 0], rubble: ['rubble', .95], water: ['wave', .08, 0, '#2f6f86'],
    forest: ['dirt', .95, 0, '#46522f'], ghost: ['panel', .5, 0], roof_blue: ['corrug', .45, 0], roof_orange: ['corrug', .5, 0], quay: ['slab', .85, 0, '#a9a79f'], rock_dark: ['rock', .9, 0, '#6f6a62'], ballast: ['gravel', .95, 0, '#77716a'], deck_wood: ['planks', .75], boardwalk: ['planks', .8, 0, '#6f655b'], town_pink: ['mosaic', .55], town_green: ['mosaic', .55], runway_w: ['asphalt', .85, 0, '#3f4246'] };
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
  else if(kind==16){float r=sin(u.x*6.2832*8.)*.5+.5;cl=vec3(.78+.10*(r-.5)+.08*(n1-.5));ht=r;ro=.5+.2*n1;}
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
  else if(kind==35||kind==40){float w=kind==35?22.:16.;vec2 p=u*vec2(w,w*1.3);float o=mod(floor(p.x),2.);p.y+=o*.0+abs(fract(p.x)-.5)*1.1;vec2 f=fract(p)-.5;float v=smoothstep(.55,.05,length(f*vec2(1.,.75)));cl=vec3(.66+.24*v+.10*(n1-.5)+.10*(n3-.5));if(kind==40){float fz=fb(u+.2,60.,4);cl=mix(cl,vec3(.60+.5*fz),.55);v=mix(v,fz,.5);}ht=v;ro=kind==40?.98:.90;}
  else if(kind==36){float a=u.x*26.+u.y*26.;float tw=smoothstep(.15,.6,abs(fract(a)-.5)*2.);float y=vn(u*vec2(110.,26.),110.);cl=mix(vec3(1.02,1.02,1.0),vec3(.62,.64,.68),tw)*(.72+.42*y)*(.86+.3*n1);ht=.3+.4*tw+.15*y;ro=.82;}
  else if(kind==37){vec2 p=u*32.;vec2 g=abs(fract(u*4.)-.5);float rp=smoothstep(.44,.48,max(g.x,g.y));float w=.5+.25*sin(p.x*6.2832)*sin(p.y*6.2832);cl=vec3(.80+.08*w+.05*(n1-.5)-.05*rp);ht=.35+.25*w+.3*rp;ro=.42;}
  else if(kind==38||kind==56){float n_=kind==38?20.:26.;vec2 p=u*n_;float o=mod(floor(p.x)+floor(p.y),2.);vec2 f=fract(p)-.5;float v=o>.5?cos(f.x*3.1):cos(f.y*3.1);v*=.8+.2*vn(u*n_,n_);cl=vec3(.64+.22*v+.14*(n1-.5)+.10*(n2-.5));ht=v*.8;ro=kind==38?.88:.46;if(kind==56)cl=vec3(.80+.08*v+.04*(n1-.5));}
  else if(kind==39){vec3 v=vor(u,16.),w=vor(u+.3,40.);float e=smoothstep(.0,.16,v.y-v.x);cl=vec3(.68+.16*e+.10*(v.z-.5)+.18*(n1-.5))*mix(.86,1.,smoothstep(0.,.1,w.y-w.x));ht=.3+.45*e+.1*w.z;ro=.48+.12*n2;}
  else if(kind==41){vec3 v=vor(u,46.);float e=smoothstep(.0,.2,v.y-v.x);cl=vec3(.80+.04*e+.05*(n1-.5)+.03*(n3-.5));ht=.45+.18*e;ro=.56+.08*n2;}
  else if(kind==42){float h=vn(vec2(u.x*90.,u.y*4.),360.),h_=vn(vec2(u.x*220.,u.y*7.),880.);cl=vec3(.50+.42*h+.26*(h_-.5));ht=h*.7+h_*.3;ro=.46+.15*h;}
  else if(kind==43){float f=vn(u*260.,260.);cl=vec3(.85+.03*(n1-.5)+.025*(f-.5));ht=.5+.10*(n3-.5);ro=.5+.06*n1;}
  else if(kind==44){cl=vec3(.82+.05*(n1-.5));ht=.55+.06*(n3-.5);ro=.5+.12*n1;float sc=smoothstep(.006,.0,abs(fb(u*vec2(1.,1.)+.13,7.,3)-.5))*step(.62,n1);cl*=1.-.14*sc;float ch=smoothstep(.79,.81,fb(u+.61,19.,4));cl=mix(cl,vec3(.50,.42,.36),ch*.7);ht-=.25*ch;ro=mix(ro,.95,ch);}
  else if(kind==45){float b=vn(vec2(u.x*3.,u.y*220.),220.),c=vn(vec2(u.x*9.,u.y*430.),430.);cl=vec3(.84+.12*(b-.5)+.08*(c-.5)+.05*(n1-.5));ht=.5+.10*(b-.5)+.08*(c-.5);ro=.44+.22*b;}
  else if(kind==46){vec3 v=vor(u,20.),w=vor(u+.43,9.);cl=vec3(.74+.20*(v.z-.5)+.10*(w.z-.5)+.08*(n1-.5));ht=.5+.05*v.z;ro=.42+.26*v.z;float wh=smoothstep(.60,.75,n1);cl=mix(cl,vec3(.90),wh*.5);ro=mix(ro,.85,wh);}
  else if(kind==47){float r=fb(u+.2,9.,6),q=fb(u+.6,30.,4);cl=mix(vec3(.60,.34,.20),vec3(1.05,.62,.34),r)*(.62+.7*q);cl=mix(cl,vec3(.30,.22,.18),smoothstep(.58,.7,r)*.7);ht=.25+.5*q+.2*r;ro=.93;}
  else if(kind==48){vec2 p=u*vec2(8.,8.);float g=smoothstep(.42,.47,abs(fract(p.x+sin(u.y*25.13)*.12)-.5));vec3 v=vor(u,60.);cl=vec3(.74+.10*(n1-.5)+.10*v.z)*mix(1.,.72,g);ht=.5-.35*g+.08*v.z;ro=.84;}
  else if(kind==49){vec3 v=vor(u,22.);float e=smoothstep(.0,.16,v.y-v.x);cl=vec3(.84+.05*e+.05*(v.z-.5));cl*=1.-.12*smoothstep(.62,.8,n1);ht=.35+.5*e;ro=.80;}
  else if(kind==50){cl=vec3(.86+.03*(n1-.5));ht=.5+.03*n1;ro=.26+.10*n1;}
  else if(kind==51){vec2 p=u*vec2(6.,12.);float a=fract(p.x+p.y*.5),v=sin(a*3.1416);float f=vn(vec2((p.x+p.y*.5)*9.,(p.x-p.y)*3.),54.);cl=vec3(.58+.26*v+.2*(f-.5));ht=v*.8+f*.15;ro=.88;}
  else if(kind==52){float r=.5+.5*sin(u.x*6.2832*40.);cl=vec3(.78+.05*r+.10*(n1-.5)+.06*(n3-.5));ht=.4+.2*r;ro=.9;}
  else if(kind==53){vec3 v=vor(u,70.),w=vor(u+.2,34.);cl=vec3(.55+.55*v.z)*mix(1.,.55,step(.78,w.z)*smoothstep(.4,.2,w.x));ht=.4+.3*v.z;ro=.72;}
  else if(kind==54){vec3 v=vor(u,50.);cl=vec3(.78+.14*(n1-.5)+.08*(n2-.5));cl=mix(cl,vec3(.95),smoothstep(.66,.8,fb(u+.31,7.,4))*.35);ht=.4+.2*n2+.1*v.z;ro=.88;}
  else if(kind==55){vec3 v=vor(u,60.);cl=vec3(.80+.06*(n1-.5));ht=.4+.28*v.z*smoothstep(.6,.1,v.x);ro=.52+.1*v.z;float ch=smoothstep(.70,.74,fb(u+.17,8.,5));cl=mix(cl,vec3(.40,.27,.20),ch);ro=mix(ro,.95,ch);}
  else if(kind==57){vec3 v=vor(u,64.);float s=smoothstep(.55,.2,v.x);cl=mix(vec3(.62),mix(vec3(.55,.52,.48),vec3(1.05,1.02,.96),v.z),s)*(.92+.2*(n1-.5));ht=.25+.5*s;ro=.78;}
  else if(kind==58){vec2 p=u*vec2(6.,6.*1.1547*.8660*1.1547);p=u*vec2(8.,9.);float r=floor(p.y);p.x+=mod(r,2.)*.5;vec2 f=abs(fract(p)-.5);float d=max(f.x*1.,f.y*.92+f.x*.22);float j=smoothstep(.485,.45,d);float id=h2(mod(floor(p),vec2(8.,9.)));cl=mix(vec3(.55),vec3(.78+.16*(id-.5)+.06*(n2-.5)),j);ht=.2+.4*j;ro=mix(.9,.42,j);}
  else if(kind==59){vec3 v=vor(u,95.);float s=smoothstep(.62,.2,v.x);cl=vec3(.62+.40*(v.z-.25)*s+.26*(n1-.5)+.08*(n3-.5));ht=.35+.45*s*v.z+.08*n2;ro=.72+.15*v.z;float a1=smoothstep(.0,.014,abs(fb(u+.2,7.,4)-.5)),a2=smoothstep(.0,.016,vor(u+.07,9.).y-vor(u+.07,9.).x);cl*=mix(.55,1.,a1)*mix(.62,1.,mix(1.,a2,smoothstep(.45,.6,n1)));ht-=.25*(1.-a1);}
  else if(kind==60){vec4 t=tl(u,vec2(12.,12.),.5);vec2 f=(t.xy-.5)*2.;float d=length(pow(abs(f),vec2(3.)));float s=smoothstep(1.02,.62,d);cl=mix(vec3(.45,.44,.41),vec3(.66+.30*(t.w-.5)+.12*(n2-.5)),s);ht=s*(.6+.12*t.w)+.05*n3;ro=mix(.95,.62,s);}
  else if(kind==61){ // half-round cover tiles in rows down the slope, pans between them, a lip at every course
    float x=fract(u.x*5.)-.5,c=floor(u.x*5.),y=u.y*4.,r=floor(y),f=fract(y),a=abs(x);float id=h2(mod(vec2(c,r),vec2(5.,4.))+2.3);float co=smoothstep(.27,.25,a),rd=sqrt(max(0.,1.-x*x/.0729)),pn=.30*(1.-smoothstep(.25,.5,a));
    cl=vec3(.80+.20*(id-.5)+.10*(n1-.5))*mix(.62,1.,mix(smoothstep(.5,.38,a)*.5,.55+.45*rd,co))*mix(.66,1.,smoothstep(.0,.07,f))*(1.-.10*f);ht=mix(pn*.4,.34+.62*rd,co)+.12*(1.-f);ro=.30+.22*n2+.3*(1.-co);}
  else if(kind==62){vec3 v=vor(u,16.);float e=smoothstep(.03,.12,v.y-v.x);cl=mix(vec3(.40),vec3(.70+.42*(v.z-.4)),e);ht=.2+.5*e+.25*v.z*e;ro=mix(.9,.16+.10*v.z,e);}
  else if(kind==63){vec2 p=u*vec2(8.,10.);float b=0.,s=0.,id=0.;for(int k=1;k>=0;k--){float r=floor(p.y)-float(k)+1.;float x=p.x+mod(r,2.)*.5;vec2 f=vec2(fract(x)-.5,p.y-r+.62);float d=length(f*vec2(1.,.82));if(d<.66&&f.y>-.2){b=smoothstep(.66,.54,d);s=1.-f.y*.55;id=h2(mod(vec2(floor(x),r),vec2(8.,10.))+5.1);}}cl=vec3(mix(.34,.72+.26*(id-.5)+.22*(s-.5),b));ht=.2+.6*b*s;ro=mix(.8,.24+.1*id,b);}
  else if(kind==64){vec3 v=vor(u,6.),w=vor(u+.31,44.);float e=smoothstep(.02,.10,v.y-v.x),pit=smoothstep(.30,.14,w.x)*step(.42,w.z);cl=mix(vec3(.58,.55,.50),vec3(.74,.72,.66)*(1.+.30*(v.z-.5)),e)*(.84+.34*n1)*(1.-.42*pit);cl=mix(cl,vec3(.40,.44,.34),smoothstep(.56,.74,fb(u+.4,7.,5))*.45);ht=e*(.45+.25*v.z)+.1*n2-.25*pit;ro=.92;}
  else if(kind==65){float g=vn(vec2(u.x*7.,u.y*90.),630.);cl=vec3(.84+.07*(g-.5)+.10*(n1-.5));float ch=smoothstep(.80,.83,fb(u+.27,15.,4));cl=mix(cl,vec3(.52,.44,.36),ch*.5);ht=.5+.10*(g-.5)-.2*ch;ro=mix(.30+.12*n1,.9,ch);}
  else {cl=vec3(.82+.04*(n1-.5));ht=.5+.05*n3;ro=.4;}
}
uniform float bump;
void main(){float e=1./512.;mat(fract(q+vec2(e,0.)));float hx=ht;mat(fract(q+vec2(0.,e)));float hy=ht;mat(q);vec2 n=vec2(ht-hx,ht-hy)*bump;n/=sqrt(1.+dot(n,n));A=vec4(sqrt(clamp(cl*.8,0.,1.)),ht);N=vec4(n*.5+.5,ro,ht);}`;
  const BUMP = [1.6, 2.5, 5, 7, 5, 7, 6, 8, 5, 1.2, 8, 9, 5, 7, 4, 1.6, 7, 3, 2, 4, 5, 2, .6, 5, .6, 10, 9, 12, 10, 2, 9, 9, 10, 1, 7,
    7, 6, 2.5, 6, 6, 9, 2.2, 7, .5, 2.5, 1.6, .5, 7, 5, 5, .4, 9, 3, 3, 3, 2.6, 2.4, 6, 5, 3, 9, 9, 5, 6, 10, 1.6];
  // materials of things: [name, layer, roughness, bare metal, metres per tile]. The first 20 can carry a tint.
  const T = [['塑膠', 'plastic', .55, 0], ['汽車烤漆', 'carpaint', .24, 0], ['髮絲紋鋼', 'brushed', .34, 1], ['橡膠', 'tyre', .86, 0], ['棉布', 'knit', .92, 0, .045], ['牛仔布', 'denim', .90, 0, .06], ['尼龍', 'nylon', .44, 0, .05], ['帆布', 'canvas', .90, 0, .07], ['皮革', 'leather', .46, 0], ['毛呢', 'wool', .97, 0], ['皮膚', 'skin', .52, 0], ['頭髮', 'hair', .50, 0], ['亮面塑膠', 'glaze', .34, 0], ['粉體烤漆鋼', 'powder', .50, 0], ['熱浸鍍鋅鋼', 'galv', .46, 1], ['鏽蝕鋼', 'rust', .94, 0], ['木材', 'wood', .74, 0], ['烤漆浪板', 'corrug', .50, 0], ['釉面陶瓷', 'glaze', .20, 0], ['保麗龍', 'foam', .82, 0],
    ['不鏽鋼', 'brushed', .24, 1], ['鋁', 'brushed', .40, 1], ['花崗石', 'speck', .62, 0], ['素燒陶', 'terra', .90, 0], ['繩索與漁網', 'rope', .92, 0], ['紙板', 'card', .92, 0], ['葉片', 'hedge', .62, 0, .8], ['紅磚', 'brickwall', .82, 0], ['混凝土', 'concrete', .88, 0, 1.6], ['泥土', 'dirt', .96, 0, 1], ['黃銅', 'brushed', .30, 1], ['塑膠帆布', 'tarp', .46, 0], ['鑄鐵烤漆', 'cast', .50, 0], ['木棧板', 'planks', .84, 0, .9],
    ['琉璃瓦', 'rooftile', .36, 0], ['剪黏瓷片', 'cutporc', .26, 0], ['龍鱗瓷片', 'scale', .30, 0], ['咾咕石', 'coral', .92, 0], ['朱漆木作', 'lacquer', .36, 0], ['彩繪泥塑', 'plaster', .56, 0, 2], ['貼金', 'brushed', .30, 1, .3], ['白色大理石', 'stone', .40, 0, 2]], TI = {}; T.forEach((t, i) => TI[t[0]] = i);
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
  const thing = (l, ro, me, sc) => [I[l], Math.round(Math.min(1, ro) * 255), me ? 255 : 0, Math.max(1, Math.min(255, Math.round((sc || L[I[l]][1]) / 4 * 255)))];
  function table(names, tx) { // 256 x 4, rows 2 and 3 for things: [layer, size, roughness, metal] / [tint, class]   class: 1 glass, 2 light panel
    const px = new Uint8Array(256 * 4 * 4), tint = []; T.forEach((t, i) => px.set(thing(t[1], t[2], t[3], t[4]), (512 + i) * 4));
    names.forEach((n, i) => {
      const m = M[n] || ['plaster', .8], l = I[m[0]]; let c = m[3] ? hex(m[3]) : tx.avg[tx.LAY[i * 3 + 1]] || [180, 180, 180]; if (/^floor|wall_in|ceil/.test(n)) c = { floor_terrazzo: [205, 200, 190], floor_wood: [176, 128, 84], floor_carpet: [92, 104, 122], floor_gym: [214, 160, 98], wall_in: [236, 232, 222], ceil_light: [240, 240, 236] }[n];
      px.set([l, Math.round(L[l][1] * 16), (m[1] ?? .8) * 255, (m[2] || 0) * 255], i * 4); const g = /^win_|town_win|red_glass|indoor/.test(n);
      px.set([...c.map(v => Math.max(0, Math.min(255, v))), g ? 128 : n === 'ceil_light' ? 255 : 0], (256 + i) * 4); tint[i] = c;
    });
    return { px, tint };
  }
  return { L, I, M, T, TI, thing, hex, bake, table, get size() { return size; } };
})();
