// GLSL shared by every pass.
export const MAXD = 14;
export const COMMON = `
precision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2DShadow;
uniform sampler2D tSlot,tGrid,tLight,tSign,tLeaf,tNoise,tEdge;uniform sampler2DArray tAlb,tNR;uniform samplerCube tEnv;uniform sampler2DShadow tSh;
uniform mat4 uSM[3];uniform vec4 uSB;uniform mat4 uLM[4];uniform vec4 uLid;
uniform vec3 uSunD,uSunC,uAmbU,uAmbH,uAmbG,uZen,uHor,uGlow,uFogC,uMoonD,uCam;uniform vec4 uFog,uG0,uBox;uniform float uTime,uWet,uPud,uRain,uPBR,uCloud,uNight,uStars,uLit,uFogF,uWind,uFlash;
uniform float uGI[8];uniform vec3 uGC[8];uniform vec4 uDP[${MAXD}],uDC[${MAXD}],uDD[${MAXD}];uniform int uDN;uniform vec4 uSig;
#define PI 3.14159265
float hash(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float vns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fog(vec3 a,vec3 b){vec3 d=b-a;float l=length(d),k=uFog.y,h0=max(a.y,0.),dy=d.y;float t=abs(dy)>.01?(exp(-h0*k)-exp(-max(b.y,0.)*k))/(k*dy):exp(-h0*k);float od=uFog.x*l*max(t,0.)+uFog.x*.12*l;return min(1.-exp(-od),uFog.z);}
vec3 fogCol(vec3 d){float s=max(dot(d,uSunD),0.);return uFogC+uGlow*(pow(s,6.)*.5+pow(s,40.)*.6);}
float puddle(vec2 p,float slot){float e=texture(tEdge,(p-uBox.xy)/uBox.zw).r*12.75;float n=texture(tNoise,p/43.).r*.62+texture(tNoise,p/11.3).g*.38;float road=slot<.5?1.:0.;n+=road*(.13*smoothstep(1.8,.3,e)+.05*(exp(-pow((e-1.)/.32,2.))+exp(-pow((e-2.55)/.32,2.))));float k=slot==${'${GRASS}'}?-.2:slot==${'${HILL}'}?-.6:road>.5?.02:-.045;float th=mix(.86,.47,uPud);return smoothstep(th,th+.075,n+k)*step(.001,uPud);}
float sunSh(vec3 P,float nl){for(int i=0;i<3;i++){vec4 q=uSM[i]*vec4(P,1.);vec3 s=q.xyz;vec2 o=vec2(i==1?.5:0.,i==2?.5:0.);vec2 l=(s.xy-o)*2.;float m=.012;if(l.x>m&&l.y>m&&l.x<1.-m&&l.y<1.-m&&s.z<1.){float b=(i==0?.0006:i==1?.0011:.0024)*(1.+1.5*(1.-nl));float t=uSB.x*(i==0?1.5:1.1),r=0.;for(int k=0;k<5;k++){vec2 d=k==0?vec2(0):k==1?vec2(1,.4):k==2?vec2(-.4,1):k==3?vec2(-1,-.4):vec2(.4,-1);r+=texture(tSh,vec3(s.xy+d*t,s.z-b));}r*=.2;return i==2?mix(r,1.,smoothstep(.36,.49,length(l-.5))):r;}}return 1.;}
float locSh(int k,vec3 P){vec4 q=uLM[k]*vec4(P,1.);if(q.w<.05)return 1.;vec3 s=q.xyz/q.w;if(s.z>1.)return 1.;vec2 o=vec2(.5+.25*float(k&1),.5+.25*float(k>>1)),l=(s.xy-o)*4.;if(l.x<.02||l.y<.02||l.x>.98||l.y>.98)return 1.;float t=uSB.x*2.3,r=0.,an=hash(fract(P.xz*37.)*91.+P.y)*6.283;vec2 e=vec2(cos(an),sin(an))*t;r+=texture(tSh,vec3(s.xy+e,s.z-.0014));r+=texture(tSh,vec3(s.xy-e,s.z-.0014));r+=texture(tSh,vec3(s.xy+vec2(-e.y,e.x)*.55,s.z-.0014));r+=texture(tSh,vec3(s.xy-vec2(-e.y,e.x)*.55,s.z-.0014));return r*.25;}
// one light: returns colour at P, writes direction
vec3 lightAt(vec4 a,vec4 b,vec4 c,vec3 P,out vec3 L){vec3 d=a.xyz-P;float d2=dot(d,d),r=a.w;L=d/sqrt(d2+1e-5);float w=1.-d2/(r*r);if(w<=0.)return vec3(0);w*=w;int g=int(b.w);float s=c.w<-1.5?1.:smoothstep(c.w,c.w+max(.04,(1.-c.w)*.55),dot(-L,c.xyz));return b.rgb*uGC[g]*(uGI[g]*w*s/(d2+.35));}
// ---- sky
vec3 skyBase(vec3 d){float h=max(d.y,0.);float k=pow(1.-h,mix(5.,2.6,uCloud));vec3 c=mix(uZen,uHor,k);float s=max(dot(d,uSunD),0.);c+=uGlow*(pow(s,5.)*.35+pow(s,28.)*.55)*(1.-uCloud*.75);return d.y<0.?mix(c,uAmbG,smoothstep(0.,-.12,d.y)):c;}
float cfb(vec2 p){return texture(tNoise,p).r*.5+texture(tNoise,p*2.1+.3).g*.28+texture(tNoise,p*4.7+.7).r*.14+texture(tNoise,p*10.3).g*.08;}
vec3 sky(vec3 d){vec3 c=skyBase(d);if(d.y>-.02){float sd=dot(d,uSunD);vec2 p=d.xz/(max(d.y,0.)+.12);
  if(uStars>.01&&d.y>0.){vec3 q=d*170.;vec2 u=vec2(atan(q.x,q.z)*60.,d.y*110.);vec2 i=floor(u),f=fract(u)-.5;float z=hash(i);c+=uStars*step(.985,z)*smoothstep(.22,.0,length(f-(.5-hash(i+7.))*.5))*vec3(.8,.9,1.)*(.35+.65*hash(i+3.))*smoothstep(0.,.25,d.y)*.35;}
  float md=dot(d,uMoonD);c+=(1.-smoothstep(.55,.85,uCloud))*uNight*(smoothstep(.99985,.9999,md)*vec3(1.5,1.45,1.3)*(.75+.4*texture(tNoise,d.xy*3.).r)+pow(max(md,0.),350.)*vec3(.09,.1,.13))*(1.-uCloud*.85);
  c+=smoothstep(.99988,.99994,sd)*uSunC*9.*(1.-uCloud*.9)*step(0.,uSunD.y+.02);
  float n=cfb(p*.055+uTime*vec2(.00055,.0002)),n2=cfb(p*.055+uSunD.xz*.02+uTime*vec2(.00055,.0002));float cv=smoothstep(mix(.68,.26,uCloud),mix(.86,.62,uCloud),n);float th=clamp((n-n2)*3.+.5,0.,1.);
  vec3 lit=uAmbU*1.25+uSunC*(.16+.3*pow(max(sd,0.),3.))*mix(1.,.35,uCloud),dk=mix(uAmbU*.62,uHor*.55,.4);vec3 cl=mix(dk,lit,mix(th,.55,.35))+uFlash*vec3(.8,.9,1.2)*n;c=mix(c,cl,cv*smoothstep(-.01,.16,d.y)*(.55+.45*uCloud));}
  return c+uFlash*.12;}
`;
export const VERT = `
in vec4 aS;in vec4 aC;
#ifdef INST
in vec4 iCol;in vec4 iP;
#endif
#ifdef SKIN
in vec4 aB;in vec4 aW;uniform sampler2D tBone;
mat4 bm(float j,float c){int x=int(j)*3,y=int(c);vec4 a=texelFetch(tBone,ivec2(x,y),0),b=texelFetch(tBone,ivec2(x+1,y),0),d=texelFetch(tBone,ivec2(x+2,y),0);return transpose(mat4(a,b,d,vec4(0,0,0,1)));}
#endif
#ifdef UNPACK
uniform vec4 uUn;
#define POS (position*uUn.w+uUn.xyz)
#else
#define POS position
#endif
uniform float uTime,uWind,uShN;
out vec3 vP,vN;out vec2 vUv;out vec4 vC;flat out vec4 vS;flat out vec4 vI;
#ifdef TRI
out vec3 vL,vLN;
#endif
void main(){vec3 p=POS,n=normal;vec4 inst=vec4(1),par=vec4(0);
#ifdef TRI
vL=p;vLN=n;
#endif
#ifdef SKIN
mat4 B=bm(aB.x,iP.w)*aW.x+bm(aB.y,iP.w)*aW.y+bm(aB.z,iP.w)*aW.z+bm(aB.w,iP.w)*aW.w;p=(B*vec4(p,1.)).xyz;n=mat3(B)*n;
#endif
mat4 M=modelMatrix;
#ifdef INST
M=M*instanceMatrix;inst=iCol;par=iP;
#endif
vec4 w=M*vec4(p,1.);n=normalize(mat3(M)*n);
if(aS.y>0.){float f=aS.y/255.;float g=sin(uTime*1.3+w.x*.13+w.z*.17)*.6+sin(uTime*2.9+w.x*.6+w.y*.4)*.25+sin(uTime*6.1+w.z*1.7+aS.z)*.12;w.xz+=vec2(.8,.45)*g*f*uWind;w.y-=abs(g)*f*uWind*.25;}
#ifdef DEPTH
w.xyz-=n*uShN;
#endif
vP=w.xyz;vN=n;vUv=uv;vC=vec4(aC.rgb,aS.w/255.);vS=vec4(aS.x,aS.z,par.z,0.);
#ifdef INST
int it=int(texelFetch(tSlot,ivec2(3,int(aS.x)),0).z);if(it==1)vC.rgb*=inst.rgb;else if(it==2)vC.rgb*=mix(vec3(1.,.85,.64),vec3(.6,.76,1.),step(.42,fract(par.y*3.7)))*(.06+.5*pow(fract(par.y*7.13),1.6));if(int(texelFetch(tSlot,ivec2(2,int(aS.x)),0).w)==1&&par.x>=0.&&aS.z<1.)vUv=vec2(par.x,par.y)+uv*vec2(par.z,par.w);
#endif
vI=par;gl_Position=projectionMatrix*viewMatrix*w;}`;
export const DEPTHF = `in vec3 vP,vN;in vec2 vUv;in vec4 vC;flat in vec4 vS;
void main(){
#ifdef LEAF
int k=int(vS.x);if((k==${'${LEAF}'}||k==${'${BLADE}'})&&texture(tLeaf,vUv).a<.42)discard;
#endif
}`;
const BRDF = `
vec3 gN,gV,gA,gF;float gR,gCC,gSh,gNV,gAO;int gK;vec3 gCN;
float D(float a2,float nh){float d=nh*nh*(a2-1.)+1.;return a2/(PI*d*d);}
vec3 lit(vec3 L,vec3 C){float nl=dot(gN,L);vec3 H=normalize(L+gV);float nh=max(dot(gN,H),0.),vh=max(dot(gV,H),0.);
  if(gK==2){float t=max(-nl,0.)*.55+max(nl,0.);return gA*C/PI*(t+.12)+gF*C*D(gR*gR*gR*gR,nh)*.12*max(nl,0.);}
  if(gK==8){vec3 w=clamp((nl+vec3(.34,.12,.07))/(1.+vec3(.34,.12,.07)),0.,1.);vec3 o=gA*C/PI*w;nl=max(nl,0.);float a=gR*gR;return o+C*nl*D(a*a,nh)*.03/max(mix(nl,1.,a)*mix(gNV,1.,a),.05)*.25*1.3;}
  if(nl<=0.)return vec3(0);float a=max(gR*gR,.0016),a2=a*a,k=a*.5+.01;vec3 F=gF+(1.-gF)*pow(1.-vh,5.);float G=.25/((nl*(1.-k)+k)*(gNV*(1.-k)+k));vec3 o=(gA/PI*(1.-F)+F*min(D(a2,nh)*G,60.))*nl;
  if(gSh>0.)o+=gSh*gA*pow(1.-vh,4.)*nl*.35+gSh*.03*pow(1.-gNV,3.)*nl;
  if(gCC>0.){float cn=max(dot(gCN,L),0.),ch=max(dot(gCN,H),0.);float f=.04+.96*pow(1.-vh,5.);o=o*(1.-f*gCC)+gCC*f*min(D(.0009,ch)*.25/max(.1+vh*vh,.1),80.)*cn;}
  return o*C;}
vec3 envS(vec3 R,float r){return uPBR>.5?textureLod(tEnv,R,r*5.2).rgb:mix(uAmbH,uAmbU,clamp(R.y*.5+.5,0.,1.));}
vec2 dfg(float r,float nv){vec4 c0=vec4(-1,-.0275,-.572,.022),c1=vec4(1,.0425,1.04,-.04),q=r*c0+c1;float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return vec2(-1.04,1.04)*a+q.zw;}
vec3 irr(vec3 n){return n.y>0.?mix(uAmbH,uAmbU,sqrt(n.y)):mix(uAmbH,uAmbG,sqrt(-n.y));}
vec3 allLights(vec3 P){vec3 o=vec3(0),L;float nl=dot(gN,uSunD);if(dot(uSunC,vec3(1))>.002){float s=(nl>0.||gK==2||gK==8)?sunSh(P+gN*.02,max(nl,0.)):0.;o+=lit(uSunD,uSunC*s);}
  if(uLit>.001){ivec2 c=ivec2((P.xz-uG0.xy)/uG0.z);if(c.x>=0&&c.y>=0&&c.x<int(uG0.w))for(int k=0;k<8;k++){vec4 q=texelFetch(tGrid,ivec2(c.x*2+(k>>2),c.y),0);float id=q[k&3];if(id<.5)break;int i=int(id);vec4 a=texelFetch(tLight,ivec2(0,i),0),b=texelFetch(tLight,ivec2(1,i),0),e=texelFetch(tLight,ivec2(2,i),0);vec3 C=lightAt(a,b,e,P,L);if(C.r+C.g+C.b>.002){for(int j=0;j<3;j++)if(uLid[j]==id)C*=locSh(j,P+gN*.03);o+=lit(L,C);}}
  for(int i=0;i<uDN;i++){vec3 C=lightAt(uDP[i],uDC[i],uDD[i],P,L);if(C.r+C.g+C.b>.002){if(uLid.w==float(i))C*=locSh(3,P+gN*.03);o+=lit(L,C);}}}
  return o;}
vec3 ambient(vec3 P,float ao,float vis){vec3 R=reflect(-gV,gN);vec2 b=dfg(gR,gNV);vec3 o=irr(gN)*gA*ao;float so=clamp(pow(gNV+ao,exp2(-16.*gR-1.))-1.+ao,0.,1.);vec3 e=envS(R,gR);o+=e*(gF*b.x+b.y)*so*vis;if(gK==2)o+=irr(-gN)*gA*.35;if(gCC>0.){float f=.04+.96*pow(1.-max(dot(gCN,gV),0.),5.);o=o*(1.-f*gCC)+envS(reflect(-gV,gCN),.05)*f*gCC*ao;}return o;}
`;
// ---- opaque surfaces
export const FRAG = `
in vec3 vP,vN;in vec2 vUv;in vec4 vC;flat in vec4 vS;flat in vec4 vI;
#ifdef TRI
in vec3 vL,vLN;
#endif
uniform float uHero,uPick;uniform sampler2D tRefl;uniform mat4 uRM;uniform vec4 uRP;
out vec4 o;
${BRDF}
vec2 rip(vec2 p,float t){vec2 n=vec2(0);for(int k=0;k<2;k++){vec2 q=p*(k==0?2.6:4.1)+float(k)*17.3,i=floor(q);for(int y=0;y<2;y++)for(int x=0;x<2;x++){vec2 c=i+vec2(x,y)-step(fract(q),vec2(.5))*0.;vec2 h=vec2(hash(c),hash(c+31.7));float T=fract(t*(.8+.5*h.x)+h.y);vec2 d=q-(c+.15+.7*h);float l=length(d),w=l-T*.62;n+=d/(l+.001)*sin(w*42.)*smoothstep(.09,.0,abs(w))*(1.-T)*(1.-T);}}return n;}
// a room behind every pane: the view ray is followed to the back wall, shelves, counter and ceiling tubes, so shops have depth without any extra geometry
vec3 room(vec2 m,vec3 d,float h,float h2,float shop){vec3 R=vec3(4.,3.2,shop>.5?4.2:3.),p=vec3(m,0.);vec3 t=(step(vec3(0),d)*R-p)/(d+vec3(d.x==0.?1e-4:0.,d.y==0.?1e-4:0.,0.));float k=min(t.x,min(t.y,t.z));vec3 q=p+d*k;vec3 wall=mix(vec3(.72,.68,.6),vec3(.62,.7,.68),h),c=wall;float L=1./(1.+.16*dot(q-vec3(2.,3.,2.),q-vec3(2.,3.,2.)));
  if(k==t.y){c=d.y>0.?wall*.9:mix(vec3(.38,.34,.3),vec3(.5,.49,.46),step(.5,fract(floor(q.x*1.7)*.5+floor(q.z*1.7)*.5)));if(d.y>0.){float tb=smoothstep(.16,.1,abs(abs(q.x-2.)-.9))*step(.6,q.z)*step(q.z,3.2);return mix(c*.6,vec3(2.6),tb);}}
  else{float x=k==t.z?q.x:q.z+7.;float sh=shop>.5?1.:step(.6,h2);if(sh>.5&&q.y>.35&&q.y<2.35){vec2 g=vec2(x*(4.+3.*h2),q.y*2.6),i=floor(g),f=fract(g);float a=hash(i+h*91.),b=hash(i+h2*53.);vec3 it=mix(vec3(.42,.38,.32),.5+.45*cos(6.283*(a*.55+h*.6+vec3(0.,.3,.6))),.42)*(.35+.75*b);if(b>.72)it=vec3(.7,.68,.62);float top=.35+.55*hash(i+3.3);c=f.y<.09?wall*.55:f.y<top+.1&&abs(f.x-.5)<.42?it:wall*.3;}
    else if(k==t.z&&q.y>2.45&&shop>.5)c=mix(wall,.45+.35*cos(6.283*(h+vec3(0.,.33,.67))),.5);}
  float zc=1.5+1.2*h2,kc=zc/d.z;if(kc<k){vec3 u=p+d*kc;float x0=.5+1.4*h,w=shop>.5?1.9:1.3;if(u.y<(shop>.5?1.02:.75)&&u.x>x0&&u.x<x0+w){c=mix(vec3(.45,.3,.18),vec3(.75,.74,.7),step(.5,h))*(.55+.45*step(.93-.27*(1.-shop),u.y)*1.6);L=.62;}
    else if(shop>.5&&h<.62){vec2 v=u.xy-vec2(x0+.95,0.);float bd=max(abs(v.x)-.21*smoothstep(1.62,1.3,v.y),v.y-1.45);float hd=length((v-vec2(0.,1.6))*vec2(1.,.85))-.11;if(min(bd,hd)<0.){c=hd<0.?vec3(.45,.3,.22):.2+.5*vec3(h2,fract(h*7.),fract(h2*5.));L=.6;}}}
  return c*(.35+1.05*L);}
void main(){
  int si=int(vS.x);vec4 a0=texelFetch(tSlot,ivec2(0,si),0),a1=texelFetch(tSlot,ivec2(1,si),0),a2=texelFetch(tSlot,ivec2(2,si),0),a3=texelFetch(tSlot,ivec2(3,si),0);gK=int(a2.w);
  if(uPick>.5){o=vec4((vS.x+.5)/255.,0.,0.,1.);return;}
  gV=normalize(uCam-vP);vec3 N=normalize(vN);if(!gl_FrontFacing&&N.y<.98)N=-N;float dist=length(uCam-vP);
  vec3 alb=a1.rgb*vC.rgb;float rough=.9,met=0.,ao=gK==1?1.:vC.a,mask=1.,al=1.;vec3 Ng=N;
#ifdef GROUND
  float wx=vS.x;vec2 w=vP.xz;float ed=texture(tEdge,(w-uBox.xy)/uBox.zw).r*12.75;
#endif
  if(uPBR>.5&&gK!=1&&gK!=2&&gK!=5){
    vec2 u,dx,dy;
#ifdef GROUND
    u=vP.xz*a0.y;dx=dFdx(u);dy=dFdy(u);
#elif defined(TRI)
    vec3 an=abs(vLN),lx=dFdx(vL)*a0.y,ly=dFdy(vL)*a0.y,lp=vL*a0.y;if(an.x>an.y&&an.x>an.z){u=lp.zy;dx=lx.zy;dy=ly.zy;}else if(an.y>an.z){u=lp.xz;dx=lx.xz;dy=ly.xz;}else{u=lp.xy;dx=lx.xy;dy=ly.xy;}
#else
    u=vUv*a0.y;if(gK==4)u=vec2(vUv.x*.25,vUv.y*.3125);dx=dFdx(u);dy=dFdy(u);
#endif
    vec4 t=textureGrad(tAlb,vec3(u,a0.x),dx,dy),q=textureGrad(tNR,vec3(u,a0.x),dx,dy);vec3 c=t.rgb*t.rgb;
    vec3 n=q.xyz*2.-1.;float ln=clamp(length(n),.35,1.);
#ifdef GROUND
    // break up the repeat: a second, larger, turned sample plus slow world-space stains, tyre polish and edge grime
    vec2 u2=mat2(.8,.6,-.6,.8)*vP.xz*a0.y*.37;vec4 t2=texture(tAlb,vec3(u2,a0.x));float mac=texture(tNoise,w/61.).r,mc2=texture(tNoise,w/17.).g,mc3=texture(tNoise,w/4.3).r;vec3 av=textureLod(tAlb,vec3(u2,a0.x),7.).rgb;c*=mix(vec3(1),t2.rgb*t2.rgb/max(vec3(.02),av*av),.35);c*=.74+.5*mac;
    float wear=0.;
    if(wx<.5){float tr=exp(-pow((ed-.95)/.3,2.))+exp(-pow((ed-2.55)/.3,2.))+exp(-pow((ed-4.4)/.35,2.));wear=tr*.8*(.55+.6*mc2);c*=1.-.2*tr*mc2;c=mix(c,c*vec3(1.35,1.28,1.15)+.012,smoothstep(.7,.0,ed)*.55*(.4+mc2));float oil=smoothstep(.7,.8,texture(tNoise,w/7.3+.4).g)*exp(-pow((ed-1.8)/.55,2.));c*=1.-.55*oil;q.a=mix(q.a,.45,oil);}
    else if(wx!=${'${GRASS}'}&&wx!=${'${HILL}'}){float gr=smoothstep(.5,.78,mc2*.6+mc3*.4);c*=1.-.32*gr;c=mix(c,vec3(.09,.11,.05),smoothstep(.66,.85,mac*.5+mc3*.5)*.35);float gum=smoothstep(.86,.9,texture(tNoise,w/.83).r)*step(.42,mc2);c*=1.-.28*gum;wear=(1.-gr)*.35;}
    else{c=mix(c,vec3(.21,.17,.09),smoothstep(.55,.8,mac*.55+mc2*.45)*.7);}
    q.a=mix(q.a,q.a*.82,wear);
    n.xy*=a0.z*mix(1.,.6,wear);N=normalize(vec3(n.x,n.z,n.y)+vec3(Ng.x,0.,Ng.z)*n.z);
#else
#ifdef TRI
    vec3 dp1=dFdx(vP),dp2=dFdy(vP);
#else
    vec3 dp1=dFdx(vP),dp2=dFdy(vP);
#endif
    vec3 d2=cross(dp2,N),d1=cross(N,dp1);vec3 TT=d2*dx.x+d1*dy.x,BB=d2*dx.y+d1*dy.y;float iv=inversesqrt(max(max(dot(TT,TT),dot(BB,BB)),1e-14));n.xy*=a0.z;N=normalize(TT*iv*n.x+BB*iv*n.y+N*max(n.z,.2));
#endif
    alb*=c;rough=clamp(q.a*a0.w,.04,1.);met=a1.a;ao*=gK==4?1.:mix(.55,1.,t.a);mask=t.a;
    // detail lost to the mip chain becomes roughness instead of sparkle
    float v=(1.-ln)/max(ln,.4)*.5*a0.z;rough=min(1.,sqrt(rough*rough+min(v,.35)));
    vec3 nx=dFdx(Ng),ny=dFdy(Ng);rough=min(1.,sqrt(rough*rough+min(.5*(dot(nx,nx)+dot(ny,ny)),.18)));
  }else if(gK==1){vec4 s=texture(tSign,vUv);alb=s.rgb*s.rgb*vC.rgb;rough=uPBR>.5?.38:.9;mask=1.;if(s.a<.35)discard;}
  else if(gK==2){vec4 s=texture(tLeaf,vUv);vec2 lx=dFdx(vUv)*2048.,ly=dFdy(vUv)*2048.;s.a*=1.+.24*max(0.,.5*log2(max(dot(lx,lx),dot(ly,ly))+1e-6));
#ifdef A2C
    al=clamp((s.a-.42)/max(fwidth(s.a),.0001)+.5,0.,1.);if(al<.02)discard;
#else
    if(s.a<.42)discard;
#endif
    alb*=s.rgb*s.rgb;rough=uPBR>.5?.52:.9;N=normalize(vN);}
  else if(gK==5){alb=vC.rgb;rough=uPBR>.5?.06:.6;}
  else{alb*=.5;if(gK==4||gK==3){alb=gK==3?vec3(.06,.07,.075):alb;}}
  vec3 em=vec3(0);int g=int(a2.y);
  if(gK==9){float on=1.;if(g==3){on=vI.x;if(si==${'${TAIL}'})on=on*.45+vI.y*1.6;}else if(g==7){float sl=vI.x>.5?uSig.y:uSig.x;on=si==${'${SIGR}'}?step(1.5,sl):si==${'${SIGY}'}?step(.5,sl)*step(sl,1.5):step(sl,.5);on+=.02;}
    em=a1.rgb*.6*a2.z*uGI[g]*uGC[g]*on*(g==4?.55+.45*pow(max(dot(N,gV),0.),.7):1.);if(g==4)em*=.94+.06*sin(uTime*2.+vP.x*3.);alb*=.7;}
  else if(gK==1)em=alb*a2.z*uGI[2]*uGC[2]*(si==${'${SIGNT}'}?0.:1.)*vC.a;
  else if(gK==4){vec2 cu=vec2(vUv.x*.25,vUv.y*.3125),cell=floor(cu)+vS.y*13.7,f=fract(cu);float shop=si==${'${SHOP}'}?1.:0.;if(uPBR<.5)mask=step(.14,f.x)*step(f.x,.86)*step(.3-.26*shop,f.y)*step(f.y,.78);
    if(mask>.02){float h=hash(cell),h3=hash(cell+5.5),h4=hash(cell+9.1);float fr=shop>.5?.86:.5;float onw=smoothstep(fr,fr-.02,h);vec3 wc=mix(vec3(1.,.72,.38),vec3(.78,.9,1.),step(.62,h3));float open=shop>.5?1.:step(.52,h4);
      vec3 T=normalize(cross(vec3(0,1,0),Ng)+1e-5),d=vec3(dot(-gV,T),-gV.y,max(dot(-gV,-Ng),.04));vec3 rm=room(f*vec2(4.,3.2),d,h3,h4,shop);float far=smoothstep(45.,110.,dist);rm=mix(rm,vec3(.42,.4,.37),far);
      vec3 cu2=vec3(.62,.6,.55)*(.6+.4*sin(f.x*95.+3.*sin(f.y*4.+h*9.)))*(.45+.55*smoothstep(.2,.8,f.y));vec3 inn=mix(cu2,rm,open);float fz=pow(1.-clamp(dot(Ng,gV),0.,1.),4.);
      em=wc*inn*onw*mask*a2.z*uGI[1]*uGC[1]*1.25*(1.-.6*fz);if(uPBR>.5)em+=inn*mask*uAmbH*(.05+.16*shop)*(1.-fz);}}
  float wet=uWet*(gK==9||gK==1?0.:1.)*mix(.4,1.,clamp(Ng.y,0.,1.));float pud=0.;vec3 Nw=N;
#ifdef GROUND
  if(uWet>.001){pud=puddle(w,wx);float damp=uWet*(.72+.28*texture(tNoise,w/8.).g);if(wx<.5)damp*=1.;alb*=mix(1.,mix(.62,.5,a2.x),damp*a2.x);alb*=mix(1.,.6,pud);float hgt=mask;rough=mix(rough,mix(.42,.2,damp)+.18*(1.-hgt),damp*.85);rough=mix(rough,.045,pud);vec3 fl=Ng;
    vec2 rp=vec2(0);if(uRain>.01&&dist<30.)rp=rip(w,uTime)*uRain*smoothstep(30.,8.,dist);vec2 wv=(texture(tNoise,w/2.1+uTime*vec2(.021,.013)).rg+texture(tNoise,w/.9-uTime*vec2(.03,-.02)).gr-1.)*.012*(1.+uWind*1.5);fl=normalize(vec3(Ng.x+wv.x+rp.x*.16,1.,Ng.z+wv.y+rp.y*.16));N=normalize(mix(N,fl,max(pud,damp*.62)));ao=mix(ao,1.,pud);met*=1.-pud;}
#else
  alb*=mix(1.,.66,wet*a2.x);rough=mix(rough,max(.12,rough*.5),wet*(1.-met)*(gK==8?.4:.8));
#endif
  gN=N;gNV=max(dot(gN,gV),.02);gR=clamp(rough,.045,1.);gA=alb*(1.-met);gF=mix(vec3(uPBR>.5?.04:.02),alb,met);gCC=uPBR>.5?a3.x:0.;gSh=uPBR>.5?a3.y:0.;gCN=Ng;if(gK==3){gA=vec3(.012);gF=vec3(.06);gR=.05;}
  vec3 c=allLights(vP);float vis=1.;
#ifdef GROUND
  float rw=0.;
  if(uRP.w>.5&&uWet>.001){ // planar mirror of everything above the ground; roughness blurs and stretches it, puddles keep it sharp
    vec4 s=uRM*vec4(vP,1.);vec2 uv=s.xy/s.w;float k=clamp(dist*.05,.25,1.);uv+=(N.xz-Ng.xz)*vec2(.16,.3)*k;float br=mix(gR,.03,pud);float lod=clamp(br*8.,0.,5.);vec2 st=vec2(.002,.012)*br*12.;float j=ign(gl_FragCoord.xy)-.5;vec3 r=vec3(0);for(int i=-2;i<=2;i++){vec2 q=uv+vec2(j,float(i)*.5+j*.5)*st;r+=min(textureLod(tRefl,clamp(q,.002,.998),lod).rgb,vec3(18.));}r*=.2;float f=.02+.98*pow(1.-gNV,5.);float str=mix((1.-smoothstep(.2,.62,gR))*uWet*.7,1.,pud);rw=str;c+=r*mix(f*1.25,f*1.3+.13,pud)*str;vis=1.-str;}
#endif
  c+=ambient(vP,ao,vis);c+=em;
  if(uFogF>.5){c=mix(c,fogCol(-gV),fog(uCam,vP));}
  o=vec4(c,1.-uHero);
#ifdef MARK
  float wa=texture(tNoise,vP.xz/3.1).r*.6+texture(tNoise,vP.xz/.7).g*.4;o.a=vC.a*smoothstep(.78,.5,wa+.12*(1.-mask))*.92;
#elif defined(A2C)
  o.a=gK==2?al:1.;
#endif
}`;
export const WATER = `
in vec3 vP;uniform sampler2D tRefl;uniform mat4 uRM;uniform vec4 uRP;uniform vec3 uWatC;uniform float uPick;out vec4 o;
${BRDF}
vec2 wn(vec2 p){float t=uTime;vec2 a=texture(tNoise,p/9.+t*vec2(.011,.007)).rg+texture(tNoise,p/3.7-t*vec2(.017,-.012)).gr+texture(tNoise,p/1.3+t*vec2(-.03,.022)).rg*.6-1.3;return a;}
// far water reads longer, turned swells, so the small tile never lines up into stripes
vec2 wf(vec2 p){float t=uTime;return texture(tNoise,mat2(.83,.56,-.56,.83)*p/73.+t*vec2(.0021,.0013)).rg+texture(tNoise,mat2(.36,-.93,.93,.36)*p/31.-t*vec2(.004,.003)).gr*.8-.9;}
void main(){if(uPick>.5){o=vec4(1.,0.,0.,1.);return;}gV=normalize(uCam-vP);float dist=length(uCam-vP);float am=(.035+.05*uWind+.05*uRain)*mix(1.,.35,smoothstep(20.,260.,dist));vec2 n=mix(wn(vP.xz),wf(vP.xz),smoothstep(25.,110.,dist))*am;
  if(uRain>.01&&dist<34.){for(int k=0;k<2;k++){vec2 q=vP.xz*(k==0?1.9:3.1)+float(k)*7.;vec2 i=floor(q);vec2 h=vec2(hash(i),hash(i+31.7));float T=fract(uTime*(.8+.5*h.x)+h.y);vec2 d=fract(q)-(.2+.6*h);float l=length(d),w=l-T*.5;n+=d/(l+.001)*sin(w*36.)*smoothstep(.1,.0,abs(w))*(1.-T)*.14*uRain*smoothstep(34.,10.,dist);}}
  gN=normalize(vec3(n.x,1.,n.y));gNV=max(dot(gN,gV),.02);gR=mix(.07,.2,smoothstep(10.,300.,dist));gF=vec3(.02);gCC=0.;gSh=0.;gK=0;gCN=gN;float big=texture(tNoise,vP.xz/130.).r;gA=uWatC*(.75+.5*big);
  vec3 c=allLights(vP);c+=irr(vec3(0,1,0))*gA;float f=.02+.98*pow(1.-gNV,5.);vec3 r;
  if(uRP.w>.5){vec4 s=uRM*vec4(vP.x,uRP.x,vP.z,1.);vec2 uv=s.xy/s.w+n*vec2(.45,1.3)*mix(1.,.5,smoothstep(0.,80.,dist));float j=ign(gl_FragCoord.xy)-.5;r=vec3(0);for(int i=-1;i<=1;i++)r+=min(textureLod(tRefl,clamp(uv+vec2(0.,(float(i)+j)*.006),.002,.998),1.+uWind).rgb,vec3(20.));r/=3.;}else{vec3 R=reflect(-gV,gN);R.y=abs(R.y);r=skyBase(R);}
  c=mix(c,r,min(f*1.15+.03,1.));if(uFogF>.5)c=mix(c,fogCol(-gV),fog(uCam,vP));o=vec4(c,1.);}`;
export const FLATV = 'uniform float uTime;out vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
export const SKYV = 'out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}';
export const SKYF = 'in vec3 vD;out vec4 o;void main(){vec3 d=normalize(vD);vec3 c=sky(d);float f=uFog.x*900.*exp(-max(d.y,0.)*22.*(1.-uCloud*.4));c=mix(c,fogCol(d),clamp(1.-exp(-f),0.,1.)*.92);o=vec4(c,1.);}';
export const QV = 'out vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}';
const DEP = 'uniform sampler2D tDep;uniform mat4 uIVP;uniform vec2 uNF;float zl(float d){return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}vec3 wp(vec2 u,float d){vec4 p=uIVP*vec4(u*2.-1.,d*2.-1.,1.);return p.xyz/p.w;}';
// ambient occlusion from depth, half size
export const AO = `in vec2 vU;out vec4 o;${DEP}uniform vec2 uPx;uniform float uTanF;
void main(){float d=texture(tDep,vU).r;if(d>.99999){o=vec4(1);return;}vec3 P=wp(vU,d);float z=zl(d);vec3 a=dFdx(P),b=dFdy(P);vec3 N=normalize(cross(a,b));if(dot(N,uCam-P)<0.)N=-N;float r=min(.55*uTanF/z,.16);float an=ign(gl_FragCoord.xy)*6.283,s=0.;const int K=12;for(int i=0;i<K;i++){float t=(float(i)+.5)/float(K),A=an+float(i)*2.4;vec2 q=vU+vec2(cos(A)*uPx.x/uPx.y,sin(A))*sqrt(t)*r;float e=texture(tDep,q).r;vec3 v=wp(q,e)-P;float l=length(v);s+=max(0.,dot(v,N)/(l+.01)-.12)*smoothstep(1.3,.25,l);}o=vec4(clamp(1.-s*2.1/float(K),0.,1.),z/400.,0.,1.);}`;
export const BLUR = `in vec2 vU;out vec4 o;uniform sampler2D tA,tDep;uniform vec2 uPx,uNF,uDir;uniform float uOne;float zl(float d){return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}
void main(){float z=zl(texture(tDep,vU).r);vec4 s=vec4(0);float w=0.;for(int i=-3;i<=3;i++){vec2 q=vU+uDir*uPx*float(i);float k=exp(-float(i*i)*.14)*exp(-abs(zl(texture(tDep,q).r)-z)/(.04*z+.12));s+=texture(tA,q)*k;w+=k;}o=s/max(w,1e-4);}`;
// participating media: sun and lamps, each stopped by whatever stands in their way
export const VOL = `in vec2 vU;out vec4 o;${DEP}uniform float uVol;uniform int uN;
float ph(float c,float g){return (1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*c,1.5));}
void main(){float d=texture(tDep,vU).r;vec3 P=wp(vU,min(d,.99999)),D=P-uCam;float L=length(D);D/=L;float far=min(L,120.);float jit=ign(gl_FragCoord.xy);vec3 s=vec3(0);float T=1.,t0=.3;
  if(uVol>.001){float n=float(uN);float sph=mix(ph(dot(D,uSunD),.72),.08,.25);for(int i=0;i<uN;i++){float a=(float(i)+jit)/n;float t=.3+(far-.3)*a*a,dt=(far-.3)*2.*a/n;vec3 Q=uCam+D*t;float den=uFog.w*exp(-max(Q.y,0.)*uFog.y*1.4)*(.65+.7*texture(tNoise,Q.xz/23.+vec2(Q.y*.05+uTime*.008,uTime*.005)).r);vec3 l=vec3(0),Ld;if(dot(uSunC,vec3(1))>.01)l+=uSunC*sph*sunSh(Q,1.)*1.6;
    if(uLit>.001){ivec2 c=ivec2((Q.xz-uG0.xy)/uG0.z);if(c.x>=0&&c.y>=0&&c.x<int(uG0.w))for(int k=0;k<8;k++){float id=texelFetch(tGrid,ivec2(c.x*2+(k>>2),c.y),0)[k&3];if(id<.5)break;int j=int(id);vec3 C=lightAt(texelFetch(tLight,ivec2(0,j),0),texelFetch(tLight,ivec2(1,j),0),texelFetch(tLight,ivec2(2,j),0),Q,Ld);if(C.r+C.g+C.b>.004){for(int m=0;m<3;m++)if(uLid[m]==id)C*=locSh(m,Q);l+=C*(ph(dot(D,-Ld)*-1.,.35)*1.3+.03);}}
    for(int k=0;k<uDN;k++){vec3 C=lightAt(uDP[k],uDC[k],uDD[k],Q,Ld);if(C.r+C.g+C.b>.004){if(uLid.w==float(k))C*=locSh(3,Q);l+=C*(ph(dot(D,Ld),.45)*.6+.02);}}}
    float e=den*dt;s+=T*(l*uVol)*e;T*=exp(-e*.35);}}
  o=vec4(min(s,vec3(40.)),T);}`;
export const HALOV = `in vec4 hP,hC;uniform sampler2D tDep;uniform vec2 uAsp;uniform float uHalo;uniform vec4 uFog;uniform float uGI[8];uniform vec3 uGC[8];out vec2 vQ;flat out vec3 vCo;
void main(){vec4 c=projectionMatrix*viewMatrix*vec4(hP.xyz,1.);int g=int(hC.a);float vis=0.;if(c.w>.5&&uGI[g]>.001){vec3 n=c.xyz/c.w;for(int i=0;i<5;i++){vec2 u=n.xy*.5+.5+(i==0?vec2(0):i==1?vec2(.004,0):i==2?vec2(-.004,0):i==3?vec2(0,.006):vec2(0,-.006));if(all(greaterThan(u,vec2(0)))&&all(lessThan(u,vec2(1)))&&texture(tDep,u).r>=n.z-.00012-.3/(c.w*c.w))vis+=.2;}}
  float s=hP.w*(1.+uFog.x*160.)*(.35+c.w*.02);vQ=position.xy;vCo=hC.rgb*uGC[g]*uGI[g]*vis*uHalo*exp(-uFog.x*c.w*1.5)*smoothstep(600.,250.,c.w)/(1.+c.w*.012);c.xy+=position.xy*s*uAsp;gl_Position=vis>0.?c:vec4(2,2,2,1);}`;
export const HALOF = 'in vec2 vQ;flat in vec3 vCo;out vec4 o;void main(){float r=length(vQ);float k=pow(max(1.-r,0.),2.6)*.32+pow(max(1.-r*2.5,0.),3.)*.5;o=vec4(vCo*k,0.);}';
export const DOWN = 'in vec2 vU;out vec4 o;uniform sampler2D tA;uniform vec2 uPx;uniform float uTh,uExp;vec3 f(vec2 q){vec3 c=min(texture(tA,vU+q*uPx).rgb,vec3(60.));if(uTh>0.){c*=uExp;float l=max(c.r,max(c.g,c.b));c*=max(l-uTh,0.)/max(l,1e-4)/(1.+l*.06);}return c;}void main(){vec3 c=f(vec2(0))*.25+(f(vec2(1,1))+f(vec2(-1,1))+f(vec2(1,-1))+f(vec2(-1,-1)))*.1875;o=vec4(c,1.);}';
export const UP = 'in vec2 vU;out vec4 o;uniform sampler2D tA,tB;uniform vec2 uPx;uniform float uR;void main(){vec3 c=vec3(0);for(int y=-1;y<2;y++)for(int x=-1;x<2;x++)c+=texture(tA,vU+vec2(x,y)*uPx).rgb*(x==0?2.:1.)*(y==0?2.:1.)/16.;o=vec4(texture(tB,vU).rgb+c*uR,1.);}';
// exposure -> highlight-safe film curve -> split-tone grade
export const FINAL = `in vec2 vU;out vec4 o;uniform sampler2D tA,tAO,tVol,tBl,tDep;uniform float uExp,uBloom,uGrade,uSplit,uAOk,uVig,uSat,uCon,uFade,uHurt;uniform vec3 uShT,uHiT;uniform vec2 uPx,uNF;uniform mat4 uIVP;uniform float uFogA;
vec3 wp(vec2 u,float d){vec4 p=uIVP*vec4(u*2.-1.,d*2.-1.,1.);return p.xyz/p.w;}
vec3 film(vec3 x){ // roll-off is taken on the brightest channel so lamps and signs keep their hue and lettering
  float m=max(x.r,max(x.g,x.b))+1e-5;vec3 a=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);float q=(m*(2.51*m+.03))/(m*(2.43*m+.59)+.14);vec3 h=x/m*q;return clamp(mix(h,a,.55),0.,1.);}
void main(){vec4 h=texture(tA,vU);vec3 c=h.rgb;float d=texture(tDep,vU).r;float ao=mix(1.,texture(tAO,vU).r,uAOk);float lu=dot(c,vec3(.3,.6,.1))*uExp;c*=mix(ao,1.,smoothstep(.9,2.2,lu));
  if(d<.99999){vec3 P=wp(vU,d);vec3 fd=P-uCam;float fl=length(fd);c=mix(c,fogCol(fd/fl),max(fog(uCam,P),smoothstep(3200.,8200.,fl))*uFogA);}
  vec4 v=texture(tVol,vU);c=c*v.a+v.rgb;c=c*uExp+texture(tBl,vU).rgb*uBloom;c+=uFlash*.05;c=film(c);vec3 g=pow(c,vec3(1./2.2));
  float hero=clamp(1.-h.a,0.,1.);vec3 b=g;float L=dot(g,vec3(.299,.587,.114));
  float sh=1.-smoothstep(.0,.5,L),hi=smoothstep(.45,.95,L);float keep=mix(1.,.28,hero);vec3 t=g*(1.+(uShT*2.-1.)*sh*.42*keep)*(1.+(uHiT*2.-1.)*hi*.2*keep);t+=(uShT-.5)*sh*(1.-sh)*.09*keep;
  vec3 s=t*t*(3.-2.*t);t=mix(t,s,uCon*(1.-.55*smoothstep(.72,1.,L)));float l2=dot(t,vec3(.299,.587,.114));t=mix(vec3(l2),t,mix(uSat,1.,hero*.7));t=min(t,vec3(1.));
  float on=uGrade*step(uSplit,vU.x);b=mix(b,t,on);vec2 q=vU-.5;b*=1.-dot(q,q)*uVig;if(uSplit>0.&&uSplit<1.&&abs(vU.x-uSplit)<uPx.x)b=vec3(1);b+=(ign(gl_FragCoord.xy)-.5)/255.;o=vec4(b*uFade,1.);}`;
export const RAINV = `in vec4 rS;uniform vec2 uRes;uniform float uExpT;out vec2 vQ;out float vA;flat out vec3 vL;
void main(){float ly=rS.w;float R=ly<.18?4.5:ly<.5?15.:42.,H=ly<.18?5.:ly<.5?14.:30.;vec3 sz=vec3(R,H,R);float sp=ly<.18?9.5:ly<.5?8.6:7.6;sp*=.9+.2*rS.x;vec3 vel=vec3(uWind*2.6,-sp,uWind*1.4);vec3 p=rS.xyz*sz*2.+vel*uTime*vec3(1);p=mod(p-uCam+sz,sz*2.)-sz+uCam;
  float ln=sp*uExpT;vec3 dir=normalize(vel),to=normalize(p-uCam);vec3 sd=normalize(cross(dir,to));float z=length(p-uCam);float wd=ly<.18?.0021:ly<.5?.0026:.0034;float px=z*2./(projectionMatrix[1][1]*uRes.y);float w=max(wd,px*.55);vA=min(1.,wd/w)*(ly<.18?.5:.62)*smoothstep(R,R*.6,z)*smoothstep(.35,1.1,z);vec3 q=p+dir*position.y*ln+sd*position.x*w;vQ=position.xy;
  vec3 l=uAmbU*.5+uAmbH*.35,L;l+=uSunC*.1;if(uLit>.001){ivec2 c=ivec2((p.xz-uG0.xy)/uG0.z);if(c.x>=0&&c.y>=0&&c.x<int(uG0.w))for(int k=0;k<4;k++){float id=texelFetch(tGrid,ivec2(c.x*2,c.y),0)[k];if(id<.5)break;int i=int(id);l+=lightAt(texelFetch(tLight,ivec2(0,i),0),texelFetch(tLight,ivec2(1,i),0),texelFetch(tLight,ivec2(2,i),0),p,L)*.35;}for(int i=0;i<uDN;i++)l+=lightAt(uDP[i],uDC[i],uDD[i],p,L)*.3;}
  vL=l;gl_Position=(p.y<.0||rS.x*0.+fract(rS.y*91.7)>uRain)?vec4(2,2,2,1):projectionMatrix*viewMatrix*vec4(q,1.);}`;
export const RAINF = 'in vec2 vQ;in float vA;flat in vec3 vL;out vec4 o;void main(){float a=vA*(1.-abs(vQ.x))*smoothstep(1.,.55,abs(vQ.y));o=vec4(vL,a);}';
export const DROPV = `in vec4 dP;in vec4 dV;out vec2 vQ;out float vA;flat out vec3 vL;flat out float vK;
void main(){float a=uTime-dP.w;float life=dV.w;float k=a/abs(life);vK=life<0.?1.:0.;vQ=position.xy;vec3 l=uAmbU*.6+uAmbH*.4+uSunC*.18,L;vec3 p=dP.xyz;if(uLit>.001){ivec2 c=ivec2((p.xz-uG0.xy)/uG0.z);if(c.x>=0&&c.y>=0&&c.x<int(uG0.w))for(int j=0;j<4;j++){float id=texelFetch(tGrid,ivec2(c.x*2,c.y),0)[j];if(id<.5)break;int i=int(id);l+=lightAt(texelFetch(tLight,ivec2(0,i),0),texelFetch(tLight,ivec2(1,i),0),texelFetch(tLight,ivec2(2,i),0),p+vec3(0,.2,0),L)*.4;}for(int i=0;i<uDN;i++)l+=lightAt(uDP[i],uDC[i],uDD[i],p,L)*.3;}vL=l;
  if(k<0.||k>1.){gl_Position=vec4(2,2,2,1);return;}
  if(life<0.){float r=.04+dV.x*k;vec3 q=p+vec3(position.x*r,.012,position.y*r);vA=(1.-k)*.5;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}
  else{p+=dV.xyz*a+vec3(0,-4.9*a*a,0);p.y=max(p.y,dP.y);vec4 v=viewMatrix*vec4(p,1.);vec3 vv=mat3(viewMatrix)*(dV.xyz+vec3(0,-9.8*a,0));vec2 d=normalize(vv.xy+1e-4);float s=.0055*(1.4-k);v.xy+=d*position.y*(s+length(vv.xy)*.011)+vec2(-d.y,d.x)*position.x*s;vA=(1.-k*k)*.75;gl_Position=projectionMatrix*v;}}`;
export const DROPF = 'in vec2 vQ;in float vA;flat in vec3 vL;flat in float vK;out vec4 o;void main(){float r=length(vQ);float a=vK>.5?smoothstep(.16,.0,abs(r-.82)):smoothstep(1.,.3,r);o=vec4(vL,a*vA);}';
