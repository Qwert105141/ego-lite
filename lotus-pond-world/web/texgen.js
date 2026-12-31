// Material library. Every surface in the scene points at one of these layers; each layer is painted by the GPU at load as
// base colour + cavity, and normal + roughness, tileable, so nothing is downloaded and any slot can use any material.
import * as T from './three.module.min.js';
// id, name, tile size in metres, bare metal, note on what it does to light
export const LIB = [
  ['asphalt', '瀝青路面（細粒料）', 2.4, 0], ['asphalt2', '舊瀝青（龜裂與補丁）', 5, 0], ['concrete', '混凝土', 3, 0], ['paver', '水泥連鎖磚', 1.6, 0], ['brickp', '紅磚步道', 1.2, 0],
  ['granite', '花崗石板', 2.4, 0], ['pebble', '洗石子', 1, 0], ['terrazzo', '磨石子', 1.2, 0], ['coral', '咾咕石砌牆', 2.6, 0], ['deck', '木棧板', 1.8, 0],
  ['bark', '樹皮', 1.1, 0], ['wood', '原木', 1.4, 0], ['lacquer', '朱漆', 1.4, 0], ['rooftile', '琉璃瓦', 1.2, 0], ['tile', '二丁掛面磚', 1.2, 0],
  ['mosaic', '馬賽克磁磚', .6, 0], ['stucco', '水泥粉光刷漆', 3, 0], ['redbrick', '清水紅磚牆', 1.2, 0], ['grass', '草地', 2.2, 0], ['soil', '泥土', 2.6, 0],
  ['gravel', '碎石', 1.6, 0], ['steel', '不鏽鋼（髮絲紋）', .6, 1], ['corr', '烤漆鐵皮浪板', 1.2, 0], ['rust', '鏽蝕鐵件', 1.4, 0], ['bronze', '青銅', 1.2, 1],
  ['gold', '金箔', .8, 1], ['alu', '鋁擠型', .8, 1], ['paint', '汽車烤漆', .5, 0], ['rubber', '橡膠', .3, 0], ['plastic', '塑膠', .4, 0],
  ['denim', '丹寧布', .1, 0], ['cotton', '棉質針織', .07, 0], ['nylon', '尼龍風衣布', .09, 0], ['canvas', '帆布', .12, 0], ['leather', '皮革', .18, 0],
  ['skin', '皮膚', .11, 0], ['hair', '頭髮', .16, 0], ['marble', '大理石', 2.6, 0], ['scale', '彩塑龍鱗', 1, 0], ['plaster', '彩繪水泥', 1.2, 0],
  ['glass', '玻璃', 2, 0], ['facadeA', '面磚窗牆', 4, 0], ['facadeB', '刷漆窗牆', 4, 0], ['facadeC', '玻璃帷幕窗牆', 4, 0], ['facadeD', '校舍走廊牆', 4, 0],
  ['shop', '店面玻璃門', 4, 0], ['shutter', '鐵捲門', 2, 0], ['roadpaint', '熱拌標線漆', 1.5, 0], ['iron', '鑄鐵', .7, 1], ['foliage', '葉面', .4, 0]];
export const LI = Object.fromEntries(LIB.map((l, i) => [l[0], i]));
const NOISE = `
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
vec2 h22(vec2 p){return vec2(h2(p),h2(p+37.7));}
float vn(vec2 p,float per){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 a=mod(i,per),b=mod(i+1.,per);return mix(mix(h2(a),h2(vec2(b.x,a.y)),f.x),mix(h2(vec2(a.x,b.y)),h2(b),f.x),f.y);}
float fbm(vec2 u,float per){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(u*per+float(i)*3.,per);per*=2.;a*=.5;}return s;}
vec3 vor(vec2 u,float per){vec2 p=u*per,i=floor(p),f=fract(p);float d1=9.,d2=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),c=mod(i+g,per),o=h22(c)*.85+.07;float d=length(g+o-f);if(d<d1){d2=d1;d1=d;id=h2(c+5.);}else if(d<d2)d2=d;}return vec3(d1,d2,id);}
float box(vec2 p,vec2 c,vec2 h,float e){vec2 d=abs(p-c)-h;return 1.-smoothstep(-e,e,max(d.x,d.y));}
vec2 brick(vec2 u,vec2 n,float off,out vec2 id){vec2 p=u*n;p.x+=off*mod(floor(p.y),2.);id=mod(floor(p),vec2(n.x,n.y));return fract(p);}
float edge(vec2 f,vec2 g){vec2 d=min(f,1.-f)/g;return smoothstep(0.,1.,min(d.x,d.y));}
`;
const MAT = `
void mat(int m,vec2 u,out vec3 c,out float h,out float r,out float a){
  float n=fbm(u,4.),n2=fbm(u+.37,16.),g=vn(u*256.,256.),g2=vn(u*128.+9.,128.);vec2 id,f;vec3 v;a=1.;c=vec3(.5);h=.5;r=.8;
  if(m==0){v=vor(u,88.);vec3 w=vor(u+.3,128.);float s=smoothstep(.55,.1,v.x);c=mix(vec3(.105,.105,.11),vec3(.24,.235,.225)*(.6+.8*v.z),s*.55);c*=.8+.35*n;h=.35*s*(.5+v.z*.5)+.2*smoothstep(.5,.1,w.x)+n2*.25;r=.86+.1*g-.12*s;a=.6+.4*s;}
  else if(m==1){v=vor(u,104.);vec3 k=vor(u+n*.05,5.);float s=smoothstep(.55,.1,v.x),cr=smoothstep(.035,.0,abs(k.y-k.x)-.004*n2)*step(1.14,k.z+n*.4);float pt=box(u,vec2(.66,.36),vec2(.16,.1),.004);c=mix(vec3(.13,.128,.127),vec3(.27,.265,.25)*(.6+.8*v.z),s*.45)*(.78+.4*n);c=mix(c,vec3(.075,.075,.08)*(.8+.4*g2),pt*.8);c*=1.-.5*cr;h=.3*s+n2*.3-cr*.4+pt*.12;r=.9-.1*s-.1*pt;a=1.-cr*.7;}
  else if(m==2){float st=smoothstep(.45,.8,fbm(u*vec2(1.,1.)+.6,3.)),po=smoothstep(.12,.05,vor(u,40.).x)*step(.72,h2(floor(u*40.)));c=vec3(.5,.49,.465)*(.82+.3*n)*(1.-.18*st)+g*.03;h=.5+n2*.18+g*.08-po*.4;r=.84+.1*n2-.05*st;a=1.-po*.4;}
  else if(m==3){f=brick(u,vec2(8.,16.),.5,id);float e=edge(f,vec2(.05,.1)),q=h2(id+3.);c=mix(vec3(.46,.44,.42),vec3(.5,.36,.31),step(.72,q))*(.78+.35*q)*(.85+.3*n)+g*.03;c=mix(vec3(.16,.15,.13),c,e);h=e*.6+g2*.12*e+q*.08;r=.88+.08*g;a=.45+.55*e;}
  else if(m==4){vec2 p=u*8.;vec2 cll=mod(floor(p/2.),4.);bool t=mod(cll.x+cll.y,2.)<1.;vec2 q=mod(p,2.);f=t?vec2(q.x*.5,fract(q.y)):vec2(fract(q.x),q.y*.5);id=cll*2.+(t?vec2(0.,floor(q.y)):vec2(floor(q.x),0.));float e=edge(f,t?vec2(.03,.06):vec2(.06,.03)),z=h2(id+(t?7.:1.));c=mix(vec3(.42,.17,.115),vec3(.56,.27,.18),z)*(.75+.45*n2)+g*.03;c=mix(vec3(.2,.17,.14),c,e);c=mix(c,vec3(.17,.2,.12),smoothstep(.55,.75,n)*(1.-e)*.8);h=e*.6+g2*.15*e+z*.1;r=.86+.1*g;a=.45+.55*e;}
  else if(m==5){f=brick(u,vec2(4.,4.),.0,id);float e=edge(f,vec2(.012)),q=h2(id+9.),s=vn(u*190.,190.),d=vn(u*150.+4.,150.);c=vec3(.56,.545,.53)*(.86+.2*q);c=mix(c,vec3(.22,.21,.21),smoothstep(.72,.86,s));c=mix(c,vec3(.72,.66,.62),smoothstep(.72,.9,d));c*=.88+.2*n;c=mix(vec3(.2,.19,.17),c,e);h=e*.5+g*.05+q*.04;r=.52+.16*n+.1*s;a=.5+.5*e;}
  else if(m==6){v=vor(u,52.);float s=smoothstep(.52,.2,v.x);c=mix(vec3(.4,.38,.34),mix(vec3(.62,.58,.5),vec3(.3,.29,.27),v.z)*(.8+.5*h1(v.z*91.)),s)*(.88+.2*n);h=s*.8;r=.72-.2*s+.1*g;a=.55+.45*s;}
  else if(m==7){v=vor(u,46.);vec3 w=vor(u+.4,80.);c=vec3(.6,.58,.53);c=mix(c,mix(vec3(.25,.24,.22),vec3(.72,.55,.4),v.z),smoothstep(.42,.32,v.x)*step(.3,v.z));c=mix(c,vec3(.85,.83,.8),smoothstep(.35,.25,w.x)*step(.6,w.z));c*=.92+.12*n;h=.5+g*.02;r=.26+.12*n;}
  else if(m==8){v=vor(u+vec2(n2,n)*.02,8.);float e=smoothstep(.02,.16,v.y-v.x),po=smoothstep(.3,.1,vor(u,44.).x);c=mix(vec3(.36,.34,.3),vec3(.6,.57,.5),v.z)*(.72+.5*n2);c*=1.-.45*po;c=mix(vec3(.34,.32,.29),c,e);c=mix(c,vec3(.2,.24,.13),smoothstep(.5,.72,n)*.45);h=e*.7+v.z*.2-po*.25+n2*.2;r=.93;a=.5+.5*e*(1.-po*.5);}
  else if(m==9){vec2 p=u*vec2(1.,12.);float row=floor(p.y),fy=fract(p.y),e=smoothstep(0.,.07,min(fy,1.-fy)),q=h1(row+2.);float gr=vn(vec2(u.x*8.+q*7.,p.y*9.),64.)*.6+vn(vec2(u.x*32.,p.y*30.),256.)*.4;c=mix(vec3(.3,.2,.13),vec3(.5,.37,.25),gr)*(.75+.4*q);c=mix(c,vec3(.42,.4,.36),smoothstep(.4,.8,n)*.5);float sc=smoothstep(.007,.004,length(vec2(fract(u.x*3.)-.5,(fy-.5)/12.*3.)*vec2(.33,.33)));c=mix(c*e,vec3(.3),sc);h=e*.7+gr*.18-sc*.2;r=.74+.15*gr;a=.35+.65*e;}
  else if(m==10){float w=fbm(u*vec2(1.,1.)+.2,6.),k=vn(vec2(u.x*22.+w*4.,u.y*6.),66.);k=abs(k*2.-1.);float q=smoothstep(.05,.55,k);c=mix(vec3(.17,.14,.115),vec3(.32,.275,.235),q)*(.8+.4*n2);c=mix(c,vec3(.34,.38,.28),smoothstep(.6,.8,n)*.5);h=q*.5+n2*.25;r=.92;a=.5+.5*q;}
  else if(m==11||m==12){float gr=vn(vec2(u.x*5.+n*2.,u.y*70.),70.)*.6+vn(vec2(u.x*20.,u.y*150.),300.)*.4;if(m==11){c=mix(vec3(.26,.155,.085),vec3(.48,.32,.19),gr)*(.8+.35*n);h=gr*.4;r=.58+.18*gr;}else{float wr=smoothstep(.66,.8,fbm(u+.11,7.));c=vec3(.56,.55,.54)*(.9+.14*n)*(1.-.45*wr);h=.5+gr*.06-wr*.25;r=.27+.1*n+.4*wr;a=1.-wr*.3;}}
  else if(m==13){float x=u.x*6.,y=u.y*4.,fx=abs(fract(x)-.5)*2.,cy=sqrt(max(0.,1.-pow(min(1.,fx/.62),2.)));float fy=fract(y),lap=smoothstep(0.,.09,fy);float pan=1.-step(.62,fx);id=vec2(mod(floor(x),6.),mod(floor(y),4.));float q=h2(id+2.);c=vec3(.6)*(.78+.34*q)*(.86+.22*n);c*=mix(.55,1.,pan>.5?1.:smoothstep(1.,.62,fx)*.5+.5);c*=.55+.45*lap;h=(pan>.5?cy*.8+.2:.12*(fx-.62))+(1.-fy)*.2;h*=mix(.75,1.,lap);r=.2+.16*n+.25*(1.-lap);a=mix(.45,1.,pan)*(.6+.4*lap);}
  else if(m==14){f=brick(u,vec2(5.,20.),.5,id);float e=edge(f,vec2(.028,.1)),q=h2(id+4.);c=vec3(.58)*(.84+.24*q)*(.9+.15*n);float s=smoothstep(.5,.85,vn(vec2(u.x*24.,u.y*3.),24.));c*=1.-.16*s;c=mix(vec3(.36,.35,.33),c,e);h=e*.5+q*.05;r=.3+.14*q+.4*(1.-e)+.1*s;a=.6+.4*e;}
  else if(m==15){f=brick(u,vec2(20.,20.),0.,id);float e=edge(f,vec2(.09)),q=h2(id+6.);c=vec3(.58)*(.72+.44*q)*(.92+.12*n);c=mix(vec3(.42,.41,.39),c,e);h=e*.6+q*.06;r=.22+.16*q+.4*(1.-e);a=.65+.35*e;}
  else if(m==16){float s=smoothstep(.42,.9,vn(vec2(u.x*20.,u.y*2.),20.)*.7+n*.4),k=smoothstep(.012,.0,abs(vor(u+n*.06,3.).y-vor(u+n*.06,3.).x));c=vec3(.58,.575,.565)*(.88+.18*n)*(1.-.2*s)*(1.-.07*k);h=.5+n2*.14+g*.07-k*.05;r=.82+.1*n2;a=1.-k*.1;}
  else if(m==17){f=brick(u,vec2(5.,16.),.5,id);float e=edge(f,vec2(.04,.11)),q=h2(id+8.);c=mix(vec3(.44,.17,.11),vec3(.6,.3,.2),q)*(.72+.5*n2);c=mix(vec3(.52,.49,.44)*(.8+.3*n),c,e);h=e*.6+g2*.16+q*.07;r=.86+.08*g;a=.5+.5*e;}
  else if(m==18){float b=vn(vec2(u.x*150.+n2*6.,u.y*46.),150.)*.6+vn(vec2(u.x*70.,u.y*170.+n*6.),170.)*.4;c=mix(vec3(.055,.09,.03),vec3(.2,.29,.09),b)*(.7+.6*n);c=mix(c,vec3(.34,.31,.17),smoothstep(.58,.8,fbm(u+.5,5.))*.55);h=b*.8;r=.88;a=.4+.6*b;}
  else if(m==19){v=vor(u,30.);float s=smoothstep(.4,.15,v.x)*step(.6,v.z);c=mix(vec3(.24,.17,.115),vec3(.36,.27,.19),n)*(.75+.45*n2);c=mix(c,vec3(.4,.37,.33),s*.7);h=n2*.6+s*.35;r=.93-.1*s;}
  else if(m==20){v=vor(u,26.);float e=smoothstep(.02,.25,v.y-v.x);c=mix(vec3(.28,.27,.25),vec3(.62,.59,.54),v.z)*(.75+.3*n2);c*=.35+.65*e;h=e*(.45+.5*v.z);r=.86;a=.35+.65*e;}
  else if(m==21){float s=vn(vec2(u.x*4.,u.y*230.),230.)*.6+vn(vec2(u.x*9.,u.y*400.),400.)*.4;c=vec3(.6,.61,.62)*(.92+.12*s);h=s*.16;r=.24+.13*s+.1*smoothstep(.55,.8,n);}
  else if(m==22){float w=sin(u.x*6.2832*12.);float s=smoothstep(.5,.85,vn(vec2(u.x*30.,u.y*2.),30.)*.6+n*.5),k=smoothstep(.72,.8,fbm(u+.3,9.));c=vec3(.6)*(.86+.2*n)*(1.-.22*s);c=mix(c,vec3(.3,.15,.08),k*.8);h=.5+w*.45;r=.42+.18*s+.4*k;a=.75+.25*w;}
  else if(m==23){c=mix(vec3(.2,.085,.045),vec3(.46,.24,.12),n2);c=mix(c,vec3(.13,.1,.09),smoothstep(.5,.75,n));h=n2*.6+g2*.2;r=.88+.08*g;a=.8;}
  else if(m==24){float p=smoothstep(.44,.66,n*.7+n2*.4);c=mix(vec3(.52,.36,.2),vec3(.26,.44,.38),p*.75);h=n2*.3;r=.36+.32*p;}
  else if(m==25){f=brick(u,vec2(5.,5.),0.,id);float e=edge(f,vec2(.015)),k=vn(u*40.+n2*5.,40.);c=vec3(.95,.7,.32)*(.86+.18*h2(id))*(.75+.25*e);h=k*.25+n2*.2;r=.2+.14*k;}
  else if(m==26){float s=vn(vec2(u.x*200.,u.y*3.),200.);c=vec3(.66,.67,.68)*(.95+.07*s);h=s*.1;r=.36+.08*s;}
  else if(m==27){float op=vn(u*50.,50.)*.6+vn(u*90.,90.)*.4;c=vec3(.6)*(.97+.05*g);h=.5+op*.05;r=.2+.05*n;}
  else if(m==28){c=vec3(.6)*(.86+.22*n2);h=g2*.35+n2*.15;r=.88+.08*g;}
  else if(m==29){c=vec3(.6)*(.95+.07*n);h=g2*.14+n*.1;r=.42+.1*n2;}
  else if(m==30){vec2 p=u*vec2(64.,64.);float tw=fract((p.x+p.y)*.5),w=smoothstep(0.,.35,tw)*smoothstep(1.,.6,tw),wv=.7+.3*sin(p.y*6.2832);float sl=vn(vec2(u.x*64.,u.y*5.),64.);c=mix(vec3(.3),vec3(.72),w*wv*.75+sl*.3)*(.86+.24*n);h=w*wv*.8;r=.86+.08*w;a=.6+.4*w;}
  else if(m==31){vec2 p=u*vec2(26.,34.);float ch=abs(fract(p.x)-.5)*2.,ry=fract(p.y+ch*.45),k=smoothstep(.0,.35,ry)*smoothstep(1.,.65,ry)*smoothstep(1.,.75,ch);c=vec3(.62)*(.66+.42*k)*(.93+.12*n);h=k*.8+g*.1;r=.92;a=.55+.45*k;}
  else if(m==32){vec2 p=u*90.;float x=abs(sin(p.x*3.1416)),y=abs(sin(p.y*3.1416)),w=mod(floor(p.x)+floor(p.y),2.)<1.?x:y;float rs=box(fract(u*9.),vec2(.5),vec2(.47),.04);c=vec3(.62)*(.86+.16*w)*(.96+.07*n);h=w*.35+(1.-rs)*.45;r=.46+.12*w;a=.8+.2*w;}
  else if(m==33){vec2 p=u*44.;float x=abs(sin(p.x*3.1416)),y=abs(sin(p.y*3.1416)),w=mod(floor(p.x)+floor(p.y),2.)<1.?x:y;c=vec3(.6)*(.7+.35*w)*(.88+.22*n);h=w*.7;r=.9;a=.6+.4*w;}
  else if(m==34){v=vor(u+n2*.02,38.);float e=smoothstep(.0,.16,v.y-v.x);c=vec3(.6)*(.7+.3*e)*(.8+.36*n);h=e*.6+n2*.2;r=.44+.16*(1.-e)+.1*n;a=.7+.3*e;}
  else if(m==35){v=vor(u,60.);float e=smoothstep(0.,.22,v.y-v.x),b=fbm(u+.2,7.);c=vec3(.62,.585,.565)*(.9+.12*b);c.r*=1.+.09*smoothstep(.5,.8,n);h=e*.45+g*.1;r=.46+.12*b+.06*(1.-e);a=.92+.08*e;}
  else if(m==36){float s=vn(vec2(u.x*120.+n*5.,u.y*3.),120.)*.6+vn(vec2(u.x*250.,u.y*6.),250.)*.4;c=vec3(.6)*(.5+.75*s);h=s*.7;r=.42+.2*(1.-s);a=.5+.5*s;}
  else if(m==37){float w=fbm(u+vec2(n,n2)*.35,3.),k=pow(1.-abs(w*2.-1.),14.);f=brick(u,vec2(2.,2.),0.,id);float e=edge(f,vec2(.006));c=mix(vec3(.8,.79,.77),vec3(.4,.4,.42),k*.7)*(.94+.08*n);c*=.6+.4*e;h=e*.4;r=.14+.1*n+.3*(1.-e);}
  else if(m==38){vec2 p=u*vec2(8.,12.);float b=1e3,q=0.,hh=0.;for(int i=1;i>=-1;i--){vec2 o=vec2(mod(floor(p.y)+float(i),2.)*.5,0.);float ry=floor(p.y)+float(i),cx=floor(p.x+o.x);vec2 l=vec2(p.x+o.x-cx-.5,(p.y-ry)-.25);float d=length(l*vec2(1.,.72));if(d<.56&&b>99.){b=d;q=h2(vec2(mod(cx,8.),mod(ry,12.)));hh=d;}}float rm=smoothstep(.56,.44,hh);c=mix(vec3(.72,.66,.3),vec3(.5,.52,.52)*(.75+.5*q),rm)*(.62+.55*smoothstep(.6,.0,hh))*(.9+.16*n);h=(1.-hh)*.9;r=.34+.18*n+.15*(1.-rm);a=.55+.45*rm;}
  else if(m==39){float k=smoothstep(.01,.0,abs(vor(u+n*.05,4.).y-vor(u+n*.05,4.).x)),w=smoothstep(.68,.8,fbm(u+.21,8.));c=vec3(.6)*(.9+.15*n)*(1.-.35*k);c=mix(c,vec3(.5,.48,.45),w*.35);h=.5+n2*.14-k*.25-w*.08;r=.5+.14*n+.3*w;a=1.-.4*k;}
  else if(m==40){c=vec3(.6)*(.96+.05*n);h=.5;r=.05+.07*smoothstep(.45,.8,n);}
  else if(m<=43){ // window bays: 4 m wide, one storey; a = glass mask
    float s=smoothstep(.45,.9,vn(vec2(u.x*26.,u.y*2.),26.)*.7+n*.35);vec2 p=u;float e;
    if(m==41){f=brick(u,vec2(17.,48.),.5,id);e=edge(f,vec2(.03,.1));float q=h2(id+4.);c=vec3(.58)*(.84+.24*q);c=mix(vec3(.38,.37,.35),c,e);h=.3+e*.12;r=.34+.14*q+.35*(1.-e);}
    else if(m==42){c=vec3(.58)*(.88+.16*n);h=.36+n2*.06;r=.84;}else{c=vec3(.34,.35,.37)*(.95+.1*n);h=.3;r=.35;}
    c*=1.-.2*s;vec2 wc=m==43?vec2(.5,.52):vec2(.5,.55),wh=m==43?vec2(.485,.4):m==41?vec2(.31,.24):vec2(.26,.21);
    float fr=box(p,wc,wh+vec2(.014,.017),.002),gl=box(p,wc,wh,.002);float nb=m==43?3.:2.;float mu=smoothstep(.012,.008,abs(fract((p.x-wc.x+wh.x)/(2.*wh.x)*nb)-.0)*0.+min(fract((p.x-wc.x+wh.x)/(2.*wh.x)*nb),1.-fract((p.x-wc.x+wh.x)/(2.*wh.x)*nb))*(2.*wh.x/nb));gl*=1.-mu;
    float sill=box(p,vec2(wc.x,wc.y-wh.y-.03),vec2(wh.x+.03,.014),.002);c=mix(c,vec3(.52,.53,.54),fr);c=mix(c,vec3(.6),sill);h=mix(h,.42,fr);h=mix(h,.12,gl);h=mix(h,.62,sill);r=mix(r,.4,fr);
    c*=1.-.35*box(p,vec2(wc.x,wc.y-wh.y-.1),vec2(wh.x,.06),.05)*s;c=mix(c,vec3(.075,.085,.095)*(.8+.5*n),gl);r=mix(r,.07,gl);
    if(m==41){vec2 q=fract(vec2(p.x*22.,p.y*9.));float gb=(smoothstep(.09,.05,min(q.x,1.-q.x))+smoothstep(.06,.03,min(q.y,1.-q.y)))*box(p,wc-vec2(0.,.02),wh+vec2(.0,.03),.002);gb=min(gb,1.);c=mix(c,vec3(.5,.51,.52),gb);h=mix(h,.8,gb);r=mix(r,.35,gb);gl*=1.-gb;}
    a=gl;}
  else if(m==44){vec2 p=u;float o=box(p,vec2(.5,.56),vec2(.5,.33),.004);c=vec3(.62,.57,.48)*(.9+.14*n);h=.6;r=.7;float dr=box(p,vec2(.27,.5),vec2(.11,.27),.003),w=box(p,vec2(.7,.6),vec2(.2,.17),.003);vec3 b=vec3(.4,.38,.34);b=mix(b,vec3(.2,.26,.24),dr);b=mix(b,vec3(.08,.09,.1),w);c=mix(c,b*.62,o);h=mix(h,.1,o);float rl=box(p,vec2(.5,.27),vec2(.5,.05),.003);c=mix(c,vec3(.6,.58,.52),rl);float col=box(p,vec2(.0,.5),vec2(.045,.5),.003)+box(p,vec2(1.,.5),vec2(.045,.5),.003);c=mix(c,vec3(.6,.55,.47),min(col,1.));h=mix(h,.75,min(1.,col+rl));r=mix(r,.1,w*o);a=w*o*(1.-min(col,1.));}
  else if(m==45){vec2 p=u;float gl=box(p,vec2(.5,.42),vec2(.455,.4),.002);float q=fract(p.x*4.);float mu=smoothstep(.03,.02,min(q,1.-q));float kick=box(p,vec2(.5,.06),vec2(.46,.05),.002),top=box(p,vec2(.5,.92),vec2(.5,.075),.003);c=vec3(.5,.5,.49)*(.9+.15*n);h=.5;r=.5;c=mix(c,vec3(.07,.08,.09),gl);h=mix(h,.2,gl);r=mix(r,.06,gl);c=mix(c,vec3(.55,.56,.57),max(mu*gl,kick));h=mix(h,.5,max(mu*gl,kick));r=mix(r,.35,max(mu*gl,kick));c=mix(c,vec3(.45,.44,.42),top);a=gl*(1.-mu)*(1.-kick);}
  else if(m==46){float y=u.y*24.,fy=fract(y),w=sin(fy*3.1416);float s=smoothstep(.5,.85,vn(vec2(u.x*20.,u.y*2.),20.)*.7+n*.4);c=vec3(.56)*(.72+.34*w)*(1.-.25*s);c=mix(c,vec3(.3,.17,.1),smoothstep(.7,.82,fbm(u+.4,8.))*.7*smoothstep(.4,.0,u.y));h=w*.8;r=.45+.2*s;a=.6+.4*w;}
  else if(m==47){float w=smoothstep(.5,.72,fbm(u,9.)*.8+g2*.25);v=vor(u,60.);c=mix(vec3(.62),vec3(.2,.2,.2),w*.8)*(.9+.12*n);h=.5+smoothstep(.5,.1,v.x)*.2*w+(1.-w)*.1;r=.62+.25*w;a=1.-w;}
  else if(m==48){vec2 q=fract(u*8.),i8=mod(floor(u*8.),2.);float t=i8.x==i8.y?abs(q.x-.5):abs(q.y-.5);float k=smoothstep(.2,.12,t);c=vec3(.3,.29,.28)*(.75+.35*k)*(.8+.4*n);c=mix(c,vec3(.3,.17,.1),smoothstep(.55,.75,n)*.5);h=k*.7;r=.5+.2*n-.12*k;a=.6+.4*k;}
  else{float x=abs(u.x-.5),v2=abs(fract(u.y*7.+x*3.)-.5);float k=smoothstep(.06,.02,v2)*.6+smoothstep(.02,.008,x);c=vec3(.42,.5,.3)*(.8+.3*n)*(1.-.18*k);h=.5-k*.3+n2*.1;r=.42+.1*n;}
}`;
const VS = 'out vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}';
export function makeLibrary(R, size, onStep) {
  const n = LIB.length, opt = { generateMipmaps: false, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, depthBuffer: false, anisotropy: Math.min(8, R.capabilities.getMaxAnisotropy()) };
  const alb = new T.WebGLArrayRenderTarget(size, size, n, opt), nr = new T.WebGLArrayRenderTarget(size, size, n, opt);
  const tmp = new T.WebGLRenderTarget(size, size, { count: 2, type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, depthBuffer: false });
  const sc = new T.Scene(), cam = new T.Camera(), q = new T.Mesh(new T.PlaneGeometry(2, 2)); q.frustumCulled = false; sc.add(q);
  const mk = (fs, u) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false });
  const A = mk(`precision highp float;in vec2 vU;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform int m;${NOISE}${MAT}void main(){vec3 c;float h,r,a;mat(m,vU,c,h,r,a);o0=vec4(sqrt(clamp(c,0.,1.)),clamp(a,0.,1.));o1=vec4(h,clamp(r,.03,1.),0.,1.);}`, { m: { value: 0 } });
  const B = mk('precision highp float;in vec2 vU;out vec4 o;uniform sampler2D t;void main(){o=texture(t,vU);}', { t: { value: tmp.textures[0] } });
  // stored normals are averaged by the mip chain, so their length shrinks where detail is lost: the shader turns that into roughness (no far shimmer)
  const C = mk('precision highp float;in vec2 vU;out vec4 o;uniform sampler2D t;uniform float s,k;float H(ivec2 p){int z=int(s);return texelFetch(t,(p+z)%z,0).r;}void main(){ivec2 p=ivec2(gl_FragCoord.xy);float dx=H(p+ivec2(1,0))-H(p-ivec2(1,0)),dy=H(p+ivec2(0,1))-H(p-ivec2(0,1));vec3 n=normalize(vec3(-dx*k,-dy*k,1.));o=vec4(n*.5+.5,texelFetch(t,p,0).g);}', { t: { value: tmp.textures[1] }, s: { value: size }, k: { value: 2.6 * size / 512 } });
  const draw = (mat, rt, l) => { q.material = mat; R.setRenderTarget(rt, l || 0); R.render(sc, cam); };
  let i = 0;
  const finish = () => { const gl = R.getContext(); for (const rt of [alb, nr]) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, R.properties.get(rt.texture).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); } R.resetState(); R.setRenderTarget(null); tmp.dispose(); for (const x of [A, B, C]) x.dispose(); };
  return { alb: alb.texture, nr: nr.texture, n, step() { if (i >= n) return false; A.uniforms.m.value = i; draw(A, tmp); draw(B, alb, i); draw(C, nr, i); i++; onStep && onStep(i / n); if (i === n) { finish(); return false; } return true; } };
}
// small lit swatches for the material menu
export function swatches(R, lib, px = 72) {
  const cols = 10, rows = Math.ceil(lib.n / cols), rt = new T.WebGLRenderTarget(px * cols, px * rows, { depthBuffer: false }), sc = new T.Scene(), q = new T.Mesh(new T.PlaneGeometry(2, 2)); q.frustumCulled = false; sc.add(q);
  q.material = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, uniforms: { a: { value: lib.alb }, n: { value: lib.nr } }, depthTest: false, fragmentShader: `precision highp float;precision highp sampler2DArray;in vec2 vU;out vec4 o;uniform sampler2DArray a,n;void main(){vec2 p=vec2(vU.x*${cols}.,(1.-vU.y)*${rows}.),f=fract(p);float l=floor(p.y)*${cols}.+floor(p.x);if(l>=${lib.n}.){o=vec4(0);return;}vec2 s=(f*2.-1.);float r2=dot(s,s);vec3 N=vec3(s*.55,sqrt(1.-r2*.3));vec2 u=f*.55+.2;vec4 c=texture(a,vec3(u,l)),q=texture(n,vec3(u,l));N=normalize(N+vec3((q.xy*2.-1.)*.9,0.));vec3 L=normalize(vec3(-.5,.65,.7)),H=normalize(L+vec3(0,0,1));float rr=q.a*q.a;float sp=pow(max(dot(N,H),0.),2./(rr*rr+.002))*(.25/(rr+.05));vec3 k=c.rgb*c.rgb;bool m=l==${LI.steel}.||l==${LI.bronze}.||l==${LI.gold}.||l==${LI.alu}.||l==${LI.iron}.;vec3 x=m?k*(.35+.5*max(N.y+.4,0.)+sp*1.6):k*(.3+max(dot(N,L),0.)*1.1)+sp*.12;o=vec4(sqrt(x),1.);}` });
  R.setRenderTarget(rt); R.render(sc, new T.Camera()); const b = new Uint8Array(px * cols * px * rows * 4); R.readRenderTargetPixels(rt, 0, 0, px * cols, px * rows, b); R.setRenderTarget(null); rt.dispose();
  const cv = document.createElement('canvas'); cv.width = px * cols; cv.height = px * rows; const x = cv.getContext('2d'), im = x.createImageData(cv.width, cv.height); for (let y = 0; y < cv.height; y++) im.data.set(b.subarray((cv.height - 1 - y) * cv.width * 4, (cv.height - y) * cv.width * 4), y * cv.width * 4); x.putImageData(im, 0, 0);
  return { url: cv.toDataURL('image/png'), cols, rows, px, canvas: cv };
}
