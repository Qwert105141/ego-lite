// GLSL for both styles.
const GLS = (() => {
  // is this place loaded? the slots hold the pack numbers
  const INW = `uniform ivec2 slt[SLN];bool inw(vec2 p){ivec2 c=ivec2(floor(p/512.));return slt[(c.y&(SLN/SLW-1))*SLW+(c.x&(SLW-1))]==c;}`;
  const U = `uniform vec3 zen,hor,sunc,sund,amb,cam;uniform float late,night,fog,time,wet,cld,fcap,post,rfx;uniform vec4 pl,hl;uniform vec3 plc,hld;
  float fa(vec3 v){return rfx>.5?length(v)*.01:1.;}
  vec3 extra(vec3 p,vec3 n){vec3 c=vec3(0.);if(pl.w>0.){vec3 d=pl.xyz-p;float l=length(d);c+=plc*max(0.,1.-l/pl.w)*max(0.,1.-l/pl.w)*(.35+.65*max(dot(n,d/l),0.));}
    if(hl.w>0.){vec3 d=p-hl.xyz;float l=length(d);float a=dot(d/l,hld);c+=vec3(1.,.93,.78)*hl.w*smoothstep(.82,.97,a)*max(0.,1.-l/55.)*(.3+.7*max(dot(n,-d/l),0.));}return c;}`;
  const H = `float h2(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+17.1;a*=.5;}return s;}`;
  // lamps, signs, lanterns and headlights: a grid of 4 m cells lists the lights that reach it; walls block them through a ring of 64 distances, moving things through depth maps
  const LGT = `uniform highp usampler2D lgr;uniform highp sampler2D ldt;uniform vec4 lgo;uniform highp sampler2DArrayShadow lsm;uniform mat4 lsM[4];
  float ring(int i,vec2 d){float a=atan(d.y,d.x)*10.18592+64.,f=fract(a);int k=int(floor(a))&63,q=(k+1)&63;float r=mix(texelFetch(ldt,ivec2(4+(k>>2),i),0)[k&3],texelFetch(ldt,ivec2(4+(q>>2),i),0)[q&3],f);return smoothstep(r+1.3,r+.5,length(d));}
  float lsh(int s,vec3 v){vec4 q=lsM[s]*vec4(v,1.);if(q.w<=.05)return 1.;vec3 c=q.xyz/q.w;float e=max(abs(c.x),abs(c.y));if(e>.97||c.z>1.)return 1.;c=c*.5+.5;c.z-=.0016;const float t=1./512.;float r=texture(lsm,vec4(c.xy+vec2(-.9,-.4)*t,float(s),c.z))+texture(lsm,vec4(c.xy+vec2(.9,.4)*t,float(s),c.z))+texture(lsm,vec4(c.xy+vec2(-.4,.9)*t,float(s),c.z))+texture(lsm,vec4(c.xy+vec2(.4,-.9)*t,float(s),c.z));return mix(r*.25,1.,smoothstep(.86,.97,e));}
  vec3 lampAt(int i,vec3 W,vec3 n,out vec3 d){vec4 a=texelFetch(ldt,ivec2(0,i),0);d=a.xyz-W;float l2=dot(d,d);if(l2>a.w*a.w)return vec3(0.);float l=sqrt(l2);vec3 v=d;d/=l;vec4 b=texelFetch(ldt,ivec2(1,i),0),c=texelFetch(ldt,ivec2(2,i),0),e=texelFetch(ldt,ivec2(3,i),0);float q=l2/(a.w*a.w);q=1.-q*q;float co=smoothstep(c.w,e.x,dot(-d,c.xyz));if(co<=0.)return vec3(0.);float s=ring(i,-v.xz);if(e.y>-.5&&s>0.)s*=mix(1.,lsh(int(e.y+.5),-v+n*(.03+.012*l)),e.z);return b.rgb*(q*q/(l2+.6)*co*s);}
  bool cellAt(vec2 W,out uvec4 a,out uvec4 b){if(lgo.w<.5)return false;ivec2 c=ivec2(floor((W-lgo.xy)/lgo.z));if(any(lessThan(c,ivec2(0)))||any(greaterThanEqual(c,ivec2(64))))return false;a=texelFetch(lgr,ivec2(c.x*2,c.y),0);b=texelFetch(lgr,ivec2(c.x*2+1,c.y),0);return a.x>0u;}
  vec3 lampsD(vec3 p,vec3 n,float wr){vec3 W=p+cam,c=vec3(0.),d;uvec4 a,b;if(!cellAt(W.xz,a,b))return c;for(int k=0;k<8;k++){uint id=k<4?a[k]:b[k-4];if(id==0u)break;vec3 l=lampAt(int(id)-1,W,n,d);c+=l*max((dot(n,d)+wr)/(1.+wr),0.);}return c;}`;
  // rain water: where it stands, how it ripples, and the mirrored picture of the scene
  const PUD = `uniform sampler2D pud;uniform vec4 pdc;uniform float pdl,rain;uniform sampler2D rfl;uniform vec4 rfp;
  float pmask(vec2 p,float g){float v=texture(pud,p/64.).r+g*.34;v+=pdc.w*.6*smoothstep(1.25,.45,length(p-pdc.xy)/max(pdc.z,.1)+(texture(pud,p/9.).r-.5)*.7);return smoothstep(0.,.045,v-1.+pdl*.30)*step(.001,pdl);}
  vec2 drops(vec2 p,float t){vec2 r=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?3.1:4.7)+float(k)*7.3,i=floor(q),f=fract(q)-.5;vec3 h=fract(sin(vec3(dot(i,vec2(127.1,311.7)),dot(i,vec2(269.5,183.3)),dot(i,vec2(419.2,371.9))))*43758.5453);float a=fract(t*(.75+.5*h.z)+h.x);vec2 o=f-(h.xy-.5)*.5;float d=length(o),w=d-a*.42;r+=o/max(d,.01)*sin(w*46.)*smoothstep(.075,0.,abs(w))*(1.-a)*step(1.-rain,fract(h.z*7.7+floor(t*(.75+.5*h.z)+h.x)*.37));}return r;}
  // v: point on the ground seen from the eye; rp: tilt of the water; ro: how far the picture is spread
  vec4 mirr(mat4 M,vec3 v,vec2 rp,float ro){float ds=length(v);vec3 d=v/ds;float dh=2.*(rfp.x-v.y-cam.y);vec4 q=M*vec4(v+d*4.+vec3(0.,dh,0.),1.);vec2 u=q.xy/q.w*.5+.5;float a0=textureLod(rfl,u,0.).a,t=clamp(a0*100.-ds,.0,60.);if(rfp.w>1.5&&a0>50.){q=M*vec4(v+d*30.+vec3(rp.x*30.,dh,rp.y*30.),1.);if(textureLod(rfl,clamp(q.xy/q.w*.5+.5,.002,.998),0.).a>50.)return vec4(-1.);}vec4 s=vec4(0.);float w=0.,k=ro*min(t,14.);for(int i=-2;i<3;i++){float g=float(i);vec3 e=v+d*t+vec3(rp.x*t,dh+g*k*.42,rp.y*t);q=M*vec4(e,1.);u=clamp(q.xy/q.w*.5+.5,.002,.998);float m=exp(-g*g*.35);s+=textureLod(rfl,u,min(ro*k*1.6+ro*3.,5.))*m;w+=m;if(ro<.02)break;}return s/w;}`;
  // what a moving hull leaves on the water: foam along the bow, two arms spreading out, a broad streak astern that bends with the track
  const WAKE = `uniform vec4 wka[WKN],wkb[WKN];uniform int wkn;
  float wake(vec2 p){float f=0.;for(int i=0;i<WKN;i++){if(i>=wkn)break;vec2 d=p-wka[i].xy;if(dot(d,d)>wkb[i].x*wkb[i].x*7.3+wkb[i].z*wkb[i].z*330.+900.)continue;float u=d.x*wka[i].z-d.y*wka[i].w,v=d.x*wka[i].w+d.y*wka[i].z,hl=wkb[i].x,hb=wkb[i].y,sp=wkb[i].z,len=18.+sp*17.+hl*1.6;if(u>hl*1.04||u<-hl-len)continue;float a=-u-hl*.94;if(a>0.)v-=clamp(.5*wkb[i].w*a*a,-len*.5,len*.5);float b=hl-u,av=abs(v);if(av>hb+6.+b*.42)continue;float s1=min(1.,sp/7.);
    float hw=hb*(a>0.?1.:min(1.,pow(max(b,0.)/(hl*.62),.6)));if(a<0.){float e=av-hw;f+=smoothstep(.8+sp*.16+hb*.10,0.,e)*smoothstep(-1.2,-.2,e)*s1*(.35+.65*smoothstep(hl*.9,0.,b));}
    float arm=hb*.25+b*.33,w=.35+b*.030+hb*.05;f+=smoothstep(w,0.,abs(av-arm))*exp(-b/(len*.55))*.55*s1;
    if(a>0.){float q=hb*(.62+a/len*1.0)+.3;f+=smoothstep(q,q*.35,av)*exp(-a/(len*.42))*(.45+.55*min(1.,sp/5.))*.95;}}return min(f,1.3);}`;
  // block style sky (display-referred colours)
  const SKYV = `vec3 skyc(vec3 d){float t=clamp(d.y,0.,1.);vec3 sc=sunc*1.35;vec3 c=mix(hor,zen,pow(t,.55));float s=max(dot(d,sund),0.);return c+sc*(pow(s,180.)*.55+pow(s,8.)*.10)*(1.-night*.85)*(1.-cld*.9);}`;
  // realistic style: linear light + tone curve
  const REAL = `${LGT}
  vec3 lin(vec3 c){return c*c;}
  vec3 aces(vec3 x){x*=.60;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  vec3 outc(vec3 c){if(post>.5){c=clamp(c,0.,48.);return post>1.5?sqrt(c/(1.+c)):c;}c=aces(c);c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,.90);return pow(c,vec3(.4545));}
  vec3 skyR(vec3 d){float t=max(d.y,0.);vec3 c=mix(hor,zen,1.-exp(-t*3.4));float s=max(dot(d,sund),0.);return c+sunc*(pow(s,420.)*1.4+pow(s,10.)*.05)*(1.-cld*.93);}
  vec3 skyE(vec3 d){float t=max(d.y,0.);return mix(hor,zen,1.-exp(-t*3.4))+sunc*pow(max(dot(d,sund),0.),10.)*.05*(1.-cld*.93);}
  vec3 fogR(vec3 c,vec3 v,float ds){float f=fcap*(1.-exp(-pow(ds*fog,1.3)));vec3 d=v/ds;return mix(c,mix(hor,zen,.10)+sunc*pow(max(dot(d,sund),0.),6.)*.05*(1.-cld),f);}
  uniform highp sampler2DShadow shT,shT2;uniform mat4 shM,shM2;uniform float shOn,shTx,sh2;
  float shadow(vec3 p,vec3 n,float bk){if(shOn<.5)return bk;if(sh2>.5){vec4 q=shM2*vec4(p+n*.5,1.);vec3 c=q.xyz*.5+.5;float e=max(abs(q.x),abs(q.y));c.z-=.0012;bk=e>.98||c.z>=1.?1.:mix(texture(shT2,c)*.5+.25*(texture(shT2,c+vec3(.0008,.0004,0.))+texture(shT2,c-vec3(.0004,.0008,0.))),1.,smoothstep(.85,.98,e));}vec4 q=shM*vec4(p+n*.09,1.);vec3 c=q.xyz*.5+.5;float e=max(abs(q.x),abs(q.y));if(e>.98||c.z>=1.)return bk;c.z-=.0006;float s=0.;
    s+=texture(shT,c+vec3(-.7,-.35,0.)*shTx);s+=texture(shT,c+vec3(.7,.35,0.)*shTx);s+=texture(shT,c+vec3(-.35,.7,0.)*shTx);s+=texture(shT,c+vec3(.35,-.7,0.)*shTx);return mix(s*.25,bk,smoothstep(.82,.97,e));}
  vec4 gEnv=vec4(0.);float gSpec=1.;
  float calm(vec3 n,float ro){vec3 a=dFdx(n),b=dFdy(n);return sqrt(min(1.,ro*ro+min(.35,.6*(dot(a,a)+dot(b,b)))));}
  vec3 lampsL(vec3 p,vec3 n,vec3 vd,vec3 df,vec3 F0,float ro){vec3 W=p+cam,c=vec3(0.),d;uvec4 A,B;if(!cellAt(W.xz,A,B))return c;float a=ro*ro+.004,a2=a*a;for(int k=0;k<8;k++){uint id=k<4?A[k]:B[k-4];if(id==0u)break;vec3 l=lampAt(int(id)-1,W,n,d);float nl=dot(n,d);if(nl<=0.||l.r+l.g+l.b<.0004)continue;vec3 h=normalize(d-vd);float nh=max(dot(n,h),0.),vh=max(dot(-vd,h),0.),e=nh*nh*(a2-1.)+1.;c+=l*nl*(df+F0*gSpec*min(a2/(3.1416*e*e)*.25/(max(vh*vh,.1)*(ro+.5)),24.));}return c;}
  vec3 lit(vec3 p,vec3 alb,vec3 n,vec3 vd,float ro,float me,float sv,float sk,float la){ro=calm(n,ro);
    float nl=max(dot(n,sund),0.),nv=max(dot(n,-vd),.02);vec3 h=normalize(sund-vd);float nh=max(dot(n,h),0.),vh=max(dot(-vd,h),0.);float a=ro*ro+.004,a2=a*a,d=nh*nh*(a2-1.)+1.;
    vec3 F0=mix(vec3(.04),alb,me);float sp=min(a2/(3.1416*d*d)*.25/(max(vh*vh,.1)*(ro+.5)),mix(18.,.9,smoothstep(.12,.45,ro)));vec3 df=alb*(1.-me);
    vec3 c=sunc*nl*sv*(df+F0*sp);c+=df*amb*mix(.50,1.,n.y*.5+.5)*sk;c+=df*sunc*vec3(.11,.105,.085)*(.7-.45*n.y)*sk*sk;
    vec3 r=reflect(vd,n);vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);c+=mix(skyE(vec3(r.x,abs(r.y)+.02,r.z))*sk*(1.-ro*.85),gEnv.rgb,gEnv.a)*F;
    c+=df*(vec3(1.9,1.25,.62)*la*night*1.3*(lgo.w>.5?smoothstep(lgo.w*.74,lgo.w*.98,length(p)):1.)+extra(p,n)*2.2)+lampsL(p,n,vd,df,F0,ro);return c;}
  vec3 litIn(vec3 p,vec3 alb,vec3 n,vec3 vd,float ro,float me,float su,float ao){
    vec3 L=vec3(.86,.84,.79)*(1.-.10*night)*(n.y>.5?1.:n.y<-.5?.62:.80+.08*n.x);vec3 c=alb*(L*ao+sunc*max(dot(n,sund),0.)*su*.55*(1.-night)+extra(p,n)*2.2);
    vec3 r=reflect(vd,n);float nv=max(dot(n,-vd),0.);float F=.04+.8*pow(1.-nv,5.)*(1.-ro);float str=smoothstep(.55,.62,abs(fract(r.x/max(abs(r.y),.1)*.35+p.x*.0)-.5)*2.);c+=vec3(.75,.74,.70)*F*(1.-ro)*(.55+.45*str)*ao;return c;}`;
  const head = `precision highp sampler2DArray;`;

  // ================= block style =================
  const V_VS = `layout(location=0) in uvec4 a;layout(location=1) in vec4 b;uniform mat4 vp;uniform vec3 org,cam;uniform float sc,wl,time;
  out vec3 wp,li;flat out int fc;flat out float ly;flat out float ind;flat out int gp;uniform float gset[12],wset[18];
  void main(){fc=int(a.w);ind=fc>63?1.:0.;fc&=63;vec3 l=vec3(a.xyz);if(fc>7){l.xz*=.125;fc-=8;}vec3 p=org+l*sc;ly=floor(b.x*255.+.5);gp=0;if(fc==2&&ind<.5)for(int i=0;i<12;i++)if(gset[i]==ly)gp=1;if(fc!=2&&fc!=3&&fc<6&&ind<.5)for(int i=0;i<18;i++)if(wset[i]==ly)gp=2;if(ly==wl){p.y=min(p.y,6.);if(fc==2)p.y=6.;}if(ly==wl)p.y-=.16+.04*sin(time*1.3+p.x*.7+p.z*.5);wp=p;li=b.yzw;gl_Position=vp*vec4(p-cam,1.);}`;
  const V_FS = `${head}precision highp usampler2D;in vec3 wp,li;flat in int fc,gp;uniform usampler2D pnt;flat in float ly,ind;uniform sampler2DArray tex;uniform vec3 lampc;uniform float cut,wl,natl,lampl,open,glp,ceill;uniform mat4 vp;out vec4 o;${U}${SKYV}${LGT}${PUD}${WAKE}
  float h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h3(vec3(i,1.)),b=h3(vec3(i+vec2(1,0),1.)),c=h3(vec3(i+vec2(0,1),1.)),d=h3(vec3(i+1.,1.));return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
  void main(){
    vec3 n=fc==0?vec3(1,0,0):fc==1?vec3(-1,0,0):fc==2?vec3(0,1,0):fc==3?vec3(0,-1,0):fc==4?vec3(0,0,1):fc==5?vec3(0,0,-1):vec3(0,1,0);
    vec2 uv=fc<2?vec2(wp.z*(fc==0?-1.:1.),-wp.y):fc<4?wp.xz:fc<6?vec2(wp.x*(fc==4?1.:-1.),-wp.y):vec2(wp.x,-wp.y);
    if(ly==wl)uv=uv*.5+vec2(time*.03,time*.02);
    if(fc!=2&&fc!=3&&wp.y<2.06)discard;
    vec4 t=textureGrad(tex,vec3((floor(uv*16.)+.5)/16.,ly),dFdx(uv),dFdy(uv));vec3 v=wp-cam;float ds=length(v);
    bool isG=cut<.5&&t.a<.9&&ly!=wl&&fc!=2&&fc!=3;if(open>.5&&isG&&glp<.5)discard;if(glp>.5&&!isG)discard;
    if(cut>.5){if(t.a<.45)discard;t.a=1.;}
    vec3 cell=floor(wp-n*.01);float near=1.-smoothstep(60.,220.,ds);
    vec3 c=t.rgb*(1.+(h3(cell)-.5)*.13*near);
    float pk=0.;if(gp==1){vec2 px=max(fwidth(wp.x),fwidth(wp.z))*vec2(4.);float fd=clamp(1.7-px.x,0.,1.);if(fd>0.){ivec2 pc=ivec2(floor(wp.xz));ivec2 sb=ivec2(floor(fract(wp.xz)*4.));int i=sb.y*4+sb.x;uvec4 pv=texelFetch(pnt,pc&(textureSize(pnt,0)-1),0);uint by=i<4?pv.r:i<8?pv.g:i<12?pv.b:pv.a;uint k=(by>>uint((i&3)*2))&3u;if(k>0u){float nz=.92+.14*h3(vec3(floor(wp.xz*16.),3.));vec3 pcx=k==1u?vec3(.88,.88,.85):k==2u?vec3(.91,.68,.17):vec3(.70,.69,.655);c=mix(c,pcx*nz,fd*(k==3u?1.:.90));pk=1.;}}}
    if(ly<natl&&pk<.5)c*=mix(vec3(.88,.93,.84),vec3(1.10,1.05,1.04),vn(wp.xz*.045)*.6+vn(wp.xz*.21)*.4);
    c*=1.-.18*wet*(1.-ind);
    float nd=fc==6?.8:max(dot(n,sund),0.)*1.36;
    float fc_=fc==2?1.:fc==3?.8:fc<2?.90:.96;vec3 L;
    if(ind>.5){float ao=clamp(li.y*2.45,0.,1.);L=vec3(.92,.89,.82)*fc_*(.30+.70*ao)*.88+sunc*nd*li.x*.55;if(ly==ceill)L=vec3(1.25);}
    else{L=sunc*nd*li.x+amb*fc_*li.y+lampc*li.z*night*1.25*(lgo.w>.5?smoothstep(lgo.w*.74,lgo.w*.98,ds):1.)+vec3(.05);L+=min(lampsD(v,n,.15)*.55,vec3(1.6));}
    L+=extra(v,n);
    vec3 r=c*L;
    if(cut<.5&&t.a<.9&&ly!=wl){float g=1.-t.a;vec3 vd=v/ds,rf=reflect(vd,n);float fr=.12+.55*pow(1.-abs(dot(vd,n)),3.);vec3 sk=skyc(vec3(rf.x,abs(rf.y),rf.z))*(.45+.55*li.y);
      if(glp>.5){o=vec4(mix(t.rgb*.5*(amb+sunc*.3),sk,.6),(ind>.5?.10:.22)+fr*.5);return;}
      r=mix(r,sk,fr*g);float on=step(.52,h3(vec3(floor(cell.x/2.),floor(cell.y/3.),floor(cell.z/2.))+7.));r=mix(r,vec3(1.,.80,.50)*(.72+.28*t.g*2.),on*g*smoothstep(.25,.95,night)*.92);}
    if(gp==1&&ind<.5&&wet>.01){vec2 q=(floor(wp.xz*4.)+.5)/4.;float pm=pmask(q,0.)*wet;vec3 rf=reflect(v/ds,vec3(0,1,0));vec4 mr=vec4(skyc(rf),1.);if(rfp.y>.5)mr=mirr(vp,v,pm*drops(q,time)*.05,pm>.5?.01:.3);float fr=.10+.75*pow(1.-max(-v.y/ds,0.),4.);r=mix(r,mr.rgb,mix(.45*wet*fr,min(1.,fr+.18),pm));}
    if(ly==lampl)r=mix(c*(L+.2),vec3(1.,.90,.64)*(.55+.5*t.r),smoothstep(.1,.7,night));
    if(gp==2){float q=floor(fc<2?wp.z:wp.x),yy=wp.y-9.,f3=floor(yy/3.),cy=floor(yy)-f3*3.,cx=mod(q,4.),uq=fract(fc<2?wp.z:wp.x),vq=fract(wp.y);float m=step(.5,cy)*step(cy,1.5)*step(.5,cx)*step(cx,2.5);float fr_=(cx<1.5?step(uq,.10):step(.90,uq))+step(vq,.10)+step(.90,vq)+step(.94,cx<1.5?uq:1.-uq);float hw=h3(vec3(floor(q/4.),f3,fc<2?floor(wp.x+.5):floor(wp.z+.5)));m*=step(.08,hw)*step(1.,f3+1.);float near2=1.-smoothstep(420.,900.,ds);vec3 vd=v/ds,rf=reflect(vd,n);vec3 gwn=mix(vec3(.13,.17,.20)*(amb+sunc*.35),skyc(vec3(rf.x,abs(rf.y),rf.z)),.18+.5*pow(1.-abs(dot(vd,n)),3.));gwn=mix(gwn,vec3(1.,.80,.50)*(.7+.3*hw),step(.55,hw)*smoothstep(.25,.95,night)*.92);vec3 wn=mix(gwn,r*.80,min(fr_,1.)*near2);r=mix(mix(r,r*.86+vec3(1.,.8,.5)*.10*night,.8),mix(r,wn,m),near2);}
    float al=1.;
    if(ly==wl){vec3 vd=v/ds;vec3 w=normalize(vec3(sin(wp.x*1.7+time)*.03+sin(wp.z*.9-time*.7)*.03,1.,cos(wp.z*1.9+time*.8)*.03));vec3 rf=reflect(vd,w);float fr=.10+.80*pow(1.-max(dot(-vd,w),0.),4.);float fw=smoothstep(40.,420.,ds);vec2 wc=floor(wp.xz/6.);vec3 sf=mix(vec3(.17,.40,.50),vec3(.20,.45,.54),vn(wc+.5))*(sunc*.75+amb);r=mix(mix(r,sf,fw)*.85,skyc(vec3(rf.x,abs(rf.y),rf.z)),mix(fr,.10+.80*pow(1.-max(-vd.y,0.),4.),fw));al=mix(mix(.80,.97,fr),1.,fw);float wk=wkn>0&&ds<700.?wake(wp.xz):0.;if(wk>.01){vec2 wq=floor(wp.xz);float wf=wk*step(.38,fract(sin(dot(wq,vec2(12.9898,78.233)))*43758.5453)*.5+wk*.5);r=mix(r,vec3(.92,.95,.96)*(sunc*.7+amb),clamp(wf*.85,0.,.92));}}
    if(fc==2&&wp.y<2.06)r=vec3(.15,.37,.46)*(sunc*.75+amb);
    float f=fcap*(1.-exp(-pow(ds*fog,1.7)));o=vec4(mix(r,mix(hor,zen,.06),f),al<1.?al:fa(v));
  }`;
  const SKY_VS = `out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,.99999,1.);}`;
  // skm 1: the sea pass paints all that lies below the horizon outside the modelled harbour, so only the colour under it is needed here; 2: the sky in the sea's mirror, which is never looked at itself
  const V_SKY = `in vec2 q;uniform vec3 rx,ry,rz;uniform float skf,skm;out vec4 o;${U}${H}${SKYV}float ld(vec2 p){return 0.;}float rdg(vec3 d){float a=atan(d.x,-d.z);float k=smoothstep(.75,1.35,abs(a));return k*(.020+.016*sin(a*5.+1.)+.012*sin(a*11.+.6)+.006*sin(a*27.)+.004*sin(a*61.+2.));}
  void main(){vec3 d=normalize(rz+rx*q.x+ry*q.y);if(skm>1.5){o=vec4(skyc(vec3(d.x,max(d.y,0.),d.z)),60.);return;}if(skm>.5)if(d.y<-.0006){vec2 p=cam.xz-d.xz/d.y*(cam.y-5.7);if(p.x<-40.||p.y<-40.||p.x>2216.||p.y>3496.){o=vec4(vec3(.16,.36,.44)*(sunc*.75+amb),1.);return;}}vec3 c=skyc(vec3(d.x,max(d.y,0.),d.z));
    float s=dot(d,sund);if(s>.9992&&night<.8&&cld<.5)c=vec3(1.,.97,.86);
    if(night>.6&&d.y>0.&&cld<.5){vec3 g=floor(d*160.);float st=step(.9965,h2(g.xy+g.z*17.));c+=st*(night-.5)*1.5*smoothstep(0.,.25,d.y);}
    if(d.y>.02&&cam.y<185.){vec2 p=cam.xz+d.xz/d.y*(190.-cam.y)+vec2(time*1.6,0.);float l=length(d.xz/d.y)*(190.-cam.y);vec2 g=floor(p/14.);float k=n2(g*.16)*.65+n2(g*.43+9.)*.35;float a=step(.60-cld*.28,k)*(1.-smoothstep(900.,2600.,l));vec3 cc=mix(vec3(1.),hor,.25+cld*.5)*(1.-night*.78);c=mix(c,cc,a*.82);}
    float rg=rdg(d);if(d.y>=0.&&d.y<rg)c=mix(mix(vec3(.24,.38,.25),vec3(.30,.44,.30),step(.5,fract(d.y*60.)))*(sunc*.8+amb),mix(hor,zen,.06),.9);
    if(d.y<0.){float y=max(cam.y-5.84,.3),l=y/max(-d.y,.0005);float f=1.-exp(-pow(l/2900.,1.7));vec2 p=cam.xz+d.xz/max(-d.y,.0005)*y;float k=n2(floor(p/40.)*.7);vec3 sea=mix(vec3(.17,.40,.50),vec3(.20,.45,.54),n2(floor(p/6.)))*(sunc*.75+amb);float fr=.10+.80*pow(1.+d.y,4.);sea=mix(sea*.85,skyc(vec3(d.x,-d.y,d.z)),fr);vec3 ln=mix(vec3(.20,.36,.17),vec3(.27,.42,.20),k)*(sunc+amb);c=mix(mix(sea,ln,ld(p)),mix(hor,zen,.06),f);}
    c=mix(c,mix(hor,zen,.06),skf*(1.-.4*smoothstep(0.,.8,d.y)));o=vec4(c,rfx>.5?60.:1.);}`;

  // ================= realistic style =================
  const R_VS = `layout(location=0) in ivec4 a;layout(location=1) in vec4 b;layout(location=2) in ivec4 c;uniform mat4 vp;uniform vec3 org,cam;
  out vec3 wp,li,nr;flat out int fid,bid,fl;
  void main(){vec3 p=org+vec3(a.xyz)/vec3(256.,160.,256.)-cam;fid=a.w&65535;bid=int(b.x*255.+.5);li=b.yzw;nr=vec3(c.xyz)/127.;fl=c.w;wp=p;gl_Position=vp*vec4(p,1.);}`;
  const MATS = `uniform sampler2DArray tA,tN;uniform sampler2D lut;
  void smp(vec2 uv,int id,out vec3 alb,out vec3 tn,out float ro,out float me,out float ht){vec4 m=texelFetch(lut,ivec2(id,0),0),k=texelFetch(lut,ivec2(id,1),0);float l=floor(m.x*255.+.5),s=max(m.y*255./16.,.1);vec4 A=texture(tA,vec3(uv/s,l)),N=texture(tN,vec3(uv/s,l));vec3 c=A.rgb*A.rgb*1.25;alb=pow(k.rgb,vec3(2.2))*c*1.18;tn=vec3(N.xy*2.-1.,0.);ro=clamp(m.z*(.6+.8*N.z),.05,1.);me=m.w;ht=N.w;}`;
  const R_FS = `${head}in vec3 wp,li,nr;flat in int fid,bid,fl;uniform sampler2D fac;uniform float open,glp,cut;out vec4 o;${U}${H}${REAL}${MATS}
  vec3 room(vec2 p,vec3 V,float w,float h,float sd,float shop){float dp=5.2;float tx=(V.x>0.?w-p.x:-p.x)/(abs(V.x)<.001?(V.x>0.?.001:-.001):V.x),ty=(V.y>0.?h-p.y:-p.y)/(abs(V.y)<.001?(V.y>0.?.001:-.001):V.y),tz=dp/max(V.z,.02);float t=min(tx,min(ty,tz));vec3 q=vec3(p,0.)+V*t;float lum=exp(-q.z*.22);
    vec3 c;if(t==tz){c=vec3(.52,.49,.43);float dr=step(abs(q.x-w*.72),.45)*step(q.y,2.1);c=mix(c,vec3(.22,.14,.09),dr);float bd=step(abs(q.x-w*.32),w*.22)*step(abs(q.y-1.5),.5);c=mix(c,vec3(.10,.17,.14),bd*step(.5,sd));}
    else if(t==ty){c=V.y<0.?vec3(.30,.28,.25):vec3(.72);if(V.y>0.){float ls=step(abs(fract(q.z*.5)-.5),.09)*step(abs(q.x-w*.5),w*.3);c+=ls*(vec3(.8)+vec3(2.6,2.3,1.8)*night);}}
    else{c=vec3(.58,.55,.48);float sh=step(.25,fract(q.y*2.6))*step(q.z,3.5)*step(.6,fract(sd*7.));c*=1.-.35*sh;}
    float ds=step(q.y,.75)*step(.35,fract(q.z*.7))*step(.3,fract(q.x*.8));c*=1.-.4*ds*step(q.y,h*.5);
    float on=step(mix(.46,.86,late)-shop*mix(.34,.02,late),fract(sd*13.7));vec3 tn=mix(vec3(1.40,1.08,.66),vec3(1.10,1.18,1.20),step(.55,fract(sd*29.3)));vec3 L=(amb*.55+sunc*.10)*lum*(1.-night*.6)+tn*on*night*(1.05+.30*shop)*mix(1.,lum,.35)+vec3(.20)*on*(1.-night);return c*L;}
  void main(){
    float ds=length(wp);vec3 vd=wp/ds,W=wp+cam,n=normalize(nr);bool ind=(fl&1)==1,inn=(fl&2)==2;if(W.y<2.06&&abs(n.y)<.5)discard;
    vec2 uv;vec3 T,Bt=vec3(0,1,0);if(abs(n.y)>.6){uv=W.xz;T=vec3(1,0,0);Bt=vec3(0,0,1);}else if(abs(n.x)>abs(n.z)){uv=vec2(W.z,W.y);T=vec3(0,0,1);}else{uv=vec2(W.x,W.y);T=vec3(1,0,0);}
    int id=bid;float rv=1.,nmk=1.;float cls=texelFetch(lut,ivec2(bid,1),0).a;
    if(cut>.5){float y=li.z,u=abs(n.x)>.5?W.z:W.x;float bar=step(abs(fract(u*7.)-.5),.10)+step(.955,y)+step(abs(y-.10),.03)+step(abs(fract(u*.5)-.5),.016);if(ds>45.)bar=step(.35-.0*u,.5+.5*step(.95,y));if(bar<.5)discard;vec3 a=vec3(.42,.44,.45);vec3 nn=normalize(vec3(n.x,.5,n.z));float s=shadow(wp,nn,li.x);o=vec4(outc(fogR(lit(wp,a,nn,vd,.34,1.,s,li.y,0.),wp,ds)),fa(wp));return;}
    bool glass=false;vec3 gc=vec3(0.);float sk=li.y,tq=li.y;float stain=0.,hq=-1.;bool shut=false;
    if(fid>0){
      int fi=fid-1;ivec2 b=ivec2((fi&63)*6,fi>>6);vec4 f0=texelFetch(fac,b,0),f1=texelFetch(fac,b+ivec2(1,0),0),f2=texelFetch(fac,b+ivec2(2,0),0),f3=texelFetch(fac,b+ivec2(3,0),0),f4=texelFetch(fac,b+ivec2(4,0),0);
      vec2 dr=f0.zw;float u=dot(W.xz-f0.xy,dr),y=W.y-f1.y,L=f1.x,h=f1.z;int ty=int(f1.w+.5);float per=f3.x,ww=f3.y,fh=f3.z,wy0=f3.w,wy1=f4.x,bh=f4.y,sk_=f4.z,sd=f4.w;bool town=f2.w>1.5,rm=f2.w>.5&&f2.w<1.5||f2.w>2.5;
      uv=vec2(u,W.y);T=vec3(dr.x,0.,dr.y);id=int((y<bh?f2.z:f2.x)+.5);
      vec3 V=vec3(dot(vd,T),vd.y,-dot(vd,n));V.z=max(V.z,.02);
      if(ty>0&&ty!=6){
        float nw=max(floor((L-2.*sk_)/per+.001),1.),of=(L-nw*per)*.5,q=u-of,k=clamp(floor(q/per),0.,nw-1.),lu=q-(k+.5)*per,fl_=floor(y/fh),lyy=y-fl_*fh;hq=lyy;
        float hw=min(ww,per-.12)*.5,cy=(wy0+wy1)*.5,hh=(wy1-wy0)*.5;float dep=ty==3?1.5:ty==2||ty==5?.05:.17;
        if(town&&fl_<.5){hw=per*.44;cy=1.32;hh=1.30;dep=.25;shut=h2(vec2(k,sd*91.))<.5;}
        vec2 p=vec2(lu,lyy-cy),hs=vec2(hw,hh);bool in_=abs(p.x)<hw&&abs(p.y)<hh&&u>of&&u<L-of&&fl_*fh+cy+hh<h-.35&&(!inn||lyy<fh-1.);
        float rw=ty==3?per*2.:per;float wsd=h2(vec2(k+fl_*17.,sd*57.+float(fi&15)));
        if(in_){
          float D=inn?(town?.10:.80):dep;vec2 g=p+V.xy/V.z*D;bool side=abs(g.x)>hw||abs(g.y)>hh;
          if(ty==3&&!inn){ // open corridor behind a railing
            float ry=lyy-wy0;if(ry<.85){float bz=step(abs(fract(u*6.)-.5),.13)+step(.78,ry)+step(ry,.07);if(bz>.5){id=int(f2.x+.5);sk*=.9;uv=vec2(u,W.y);in_=false;}}
          }
          if(in_){
            if(side){vec2 tt=(sign(V.xy)*hs-p)/(V.xy/V.z+sign(V.xy)*1e-4);float t=min(tt.x,tt.y);n=tt.x<tt.y?-sign(V.x)*T:vec3(0.,-sign(V.y),0.);uv=tt.x<tt.y?vec2(t,W.y):vec2(u,t);rv=.62+.25*(1.-t/D);T=tt.x<tt.y?vec3(0.):T;nmk=.3;sk*=rv;if(inn)id=-1;}
            else if(shut){vec2 e=hs-abs(g);id=-3;float s=sin(g.y*42.);gc=mix(vec3(.50,.53,.55),mix(vec3(.30,.42,.50),vec3(.55,.38,.26),step(.6,wsd)),step(.45,wsd))*(.8+.2*s);if(min(e.x,e.y)<.05)gc=vec3(.2);sk*=.85;}
            else{vec2 e=hs-abs(g);float m=per*.5;float mx=ty==2||ty==5?1e3:min(abs(fract(g.x/max(hw,.01)*(hw>1.4?1.5:1.)+(hw>1.4?.0:.0))),1.);float fr=.055;bool frame=min(e.x,e.y)<fr||(hw>.5&&abs(mod(g.x+hw,hw>1.4?hw*.6667:hw)-(0.))<fr*.55)||(hh>1.2&&abs(g.y-hh+.75)<fr*.5&&ty!=3);
              if(frame&&!(inn&&ty==3)){id=-2;sk*=.9;}
              else{glass=true;if(open>.5&&(rm)){if(glp<.5)discard;}
                else{vec2 rp=vec2(mod(q,rw),lyy)+V.xy/V.z*dep;rp=clamp(rp,vec2(.02),vec2(rw-.02,fh-1.05+.9));gc=room(rp,normalize(V),rw,fh-.55,h2(vec2(floor(q/rw)+fl_*31.,sd*77.)),float(town&&fl_<.5));
                  float cu=h2(vec2(k*3.+fl_*7.,sd*13.));if(cu>.72&&ty==1){float cv=smoothstep(.02,.0,g.y-hh+2.*hh*(cu-.72)*3.);gc=mix(gc,vec3(.62,.60,.54)*(.85+.15*sin(g.x*38.))*(amb*.7+sunc*.25*li.x+vec3(.5,.4,.25)*night*step(.5,wsd)),1.-cv);}}}
            }}
        } else {float un=smoothstep(hw+.05,hw-.25,abs(p.x))*smoothstep(-hh-1.6,-hh,p.y)*step(p.y,-hh);stain=un*fb(vec2(u*5.,W.y*.35))*.9*step(.5,float(ty==1));if(abs(p.x)<hw+.10&&p.y<-hh&&p.y>-hh-.10&&ty==1&&!inn&&fl_*fh+cy+hh<h-.35){n=normalize(n+vec3(0.,.7,0.));rv=1.08;}}
        if(ty!=2&&ty!=5&&!inn){float sl=min(lyy,fh-lyy);if(sl<.02&&y>.1)rv*=.72;}
      }
      if(ty==6){float by=fract(y/3.);if(by<.06)rv*=.55;}
      if(!inn){float top=smoothstep(1.2,0.,h-y);stain=max(stain,top*fb(vec2(u*2.2,W.y*.25))*.8);float g0=smoothstep(1.1,0.,y);stain=max(stain,g0*(.25+.5*n2(vec2(u*1.7,W.y*3.))));}
      if(inn&&(id>=0||shut)){id=-1;shut=false;}
    } else if(ind&&n.y<-.5&&cls<.9){id=CEILID;} else if(cls>.4&&cls<.6){ // free-standing glazing
      vec2 g=abs(fract(uv*vec2(.5,.66))-.5);if(max(g.x,g.y)>.475)id=-2;else{glass=true;gc=vec3(.03,.05,.055)*(amb*2.+vec3(.3));if(open>.5&&ind&&glp<.5)discard;if(open>.5&&!ind&&glp<.5&&bid==-9)discard;}
    }
    bool dado=bid==WMINT||bid==WSAND||bid==WBLUE;if(ind&&dado&&!glass&&abs(n.y)<.5&&(fid==0||id==-1)){if(hq<0.)hq=tq*(abs(dFdx(W.y))+abs(dFdy(W.y)))/max(abs(dFdx(tq))+abs(dFdy(tq)),1e-5);id=hq<1.02?bid:-1;if(abs(hq-1.04)<.035)rv*=.62;if(hq<.09){id=-3;gc=vec3(.42,.40,.37);}}
    if(glp>.5){if(!glass)discard;float nv=abs(dot(n,vd));float fr=.05+.85*pow(1.-nv,4.);vec3 r=reflect(vd,n);vec3 c=skyR(vec3(r.x,abs(r.y),r.z));if(ind)c=vec3(.5,.48,.44)*.5;float s=ind?0.:shadow(wp,n,li.x);c+=sunc*pow(max(dot(r,sund),0.),600.)*8.*s*(1.-cld);o=vec4(outc(fogR(mix(vec3(.05,.10,.10)*amb,c,.8),wp,ds)),ind?.05+fr*.25:.14+fr*.8);return;}
    vec3 c;
    if(glass){float nv=max(dot(n,-vd),0.);float fr=.05+.9*pow(1.-nv,5.);vec2 wb=vec2(n2(uv*.7),n2(uv*.7+9.))-.5;vec3 r=reflect(vd,normalize(n+T*wb.x*.02+Bt*wb.y*.02));float s=shadow(wp,n,li.x);c=gc*vec3(.80,.88,.86)*(1.-fr)+skyR(vec3(r.x,abs(r.y),r.z))*(fr+.06)*(.35+.65*sk);c+=sunc*pow(max(dot(r,sund),0.),900.)*14.*s*(1.-cld);}
    else{vec3 alb,tn=vec3(0.);float ro=.6,me=0.,ht;
      if(id==-3){alb=lin(gc);ro=.42;me=0.;}
      else if(id==-2){alb=vec3(.62,.63,.64);ro=.33;me=1.;}
      else if(id==-1){smp(uv,${'WALLIN'},alb,tn,ro,me,ht);}
      else smp(uv,id,alb,tn,ro,me,ht);
      tn*=nmk*(1.-smoothstep(40.,140.,ds));vec3 nn=normalize(n+T*tn.x+Bt*tn.y);
      if(!ind){float mv=fb(uv*vec2(.11,.17)+7.);alb*=.86+.28*mv;alb*=mix(vec3(1.),vec3(.50,.47,.42),clamp(stain,0.,1.)*.62);alb*=1.-.26*wet*(.55+.45*step(.5,n.y+.3));ro=mix(ro,ro*(n.y>.5?.42:.72),wet);}
      alb*=min(rv,1.05);
      if(cls>.9&&ind&&fid==0&&n.y<-.5){vec2 q=abs(fract(uv)-.5);float p=step(q.x,.44)*step(q.y,.17);c=mix(litIn(wp,alb,nn,vd,ro,me,0.,tq),vec3(2.4,2.35,2.2),p);}
      else if(ind){float ao=n.y>.5||n.y<-.5?tq:mix(.55,1.,smoothstep(0.,.22,tq))*mix(.72,1.,smoothstep(1.,.82,tq));c=litIn(wp,alb,nn,vd,ro,me,li.x,ao);if(n.y>-.5&&abs(n.y)<.5&&fid==0){}}
      else{float s=shadow(wp,n,li.x);if(fid==0&&sh2<.5)s*=smoothstep(.0,.04,li.x);c=lit(wp,alb,nn,vd,ro,me,s*min(rv,1.),sk*mix(1.,.55+.45*ht*1.6,.5),li.z);}
    }
    o=vec4(outc(ind?c:fogR(c,wp,ds)),fa(wp));
  }`;
  const G_FS = `${head}precision highp usampler2D;in vec3 wp,li,nr;flat in int fid,bid,fl;uniform usampler2D idm;uniform sampler2D lgt,mac,hgt,sdf;uniform float litR,wear;uniform mat4 vp;out vec4 o;${U}${H}${REAL}${MATS}${PUD}
  uniform ivec4 spc,hrd; // grass-like ids for macro variation; paved ids
  bool hd(int i){return i==CONCID||i==hrd.x||i==hrd.y||i==hrd.z||i==hrd.w;}

  void main(){if(wp.y+cam.y<2.06){float dq=length(wp);o=vec4(outc(fogR(vec3(.030,.070,.068)*(amb+sunc*.5)*1.5,wp,dq)),1.);return;}
    float ds=length(wp);vec3 vd=wp/ds,W=wp+cam;vec2 p=W.xz;ivec2 sz=textureSize(idm,0);vec2 gs=vec2(sz);vec4 l=texture(lgt,p/gs);ivec2 hc=ivec2(floor(p));bool ind=texelFetch(lgt,(hc&(sz-1)),0).a>.5;if(!ind){ivec2 z1=sz-1;const float e_=.62;for(int k=0;k<4&&!ind;k++){vec2 o_=k==0?vec2(e_,0):k==1?vec2(-e_,0):k==2?vec2(0,e_):vec2(0,-e_);ivec2 q_=(ivec2(floor(p+o_))&z1);ind=texelFetch(lgt,q_,0).a>.5&&texelFetch(idm,q_,0).r==texelFetch(idm,(hc&z1),0).r;}}
    float e=1.;vec2 hu=1./gs;vec2 hp=(p+.5)*hu;float h0=texture(hgt,hp).r;vec2 hs=h0>24.&&h0<104.?vec2(1,0):vec2(0,1);float hx=dot(texture(hgt,hp+vec2(e*hu.x,0.)).rg-texture(hgt,hp-vec2(e*hu.x,0.)).rg,hs),hz=dot(texture(hgt,hp+vec2(0.,e*hu.y)).rg-texture(hgt,hp-vec2(0.,e*hu.y)).rg,hs);vec3 n=normalize(vec3(-hx,2.*e,-hz));if(ind)n=vec3(0,1,0);
    vec3 alb;float ro=.9,me=0.,ht=.5;vec3 tn=vec3(0.);float far=smoothstep(110.,190.,ds);
    vec3 mc=pow(texture(mac,p/gs).rgb,vec3(2.2));
    if(far<1.){
      vec2 wq=ind?p:p+(vec2(n2(p*1.3),n2(p*1.3+19.))-.5)*.16;ivec2 c=ivec2(floor(wq));vec2 f=fract(wq);vec3 wx=vec3(.5*(1.-f.x)*(1.-f.x),.75-(f.x-.5)*(f.x-.5),.5*f.x*f.x),wz=vec3(.5*(1.-f.y)*(1.-f.y),.75-(f.y-.5)*(f.y-.5),.5*f.y*f.y);
      int ids[9];float ws[9];int k=0;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ids[k]=int(texelFetch(idm,((c+ivec2(i,j))&(sz-1)),0).r);ws[k]=wx[i+1]*wz[j+1];k++;}
      int A=ids[4],B=-1;float wa=0.,wb=0.;if(ind){B=-1;wa=1.;}else{float bw=0.;for(int i=0;i<9;i++){float s=0.;for(int j=0;j<9;j++)if(ids[j]==ids[i])s+=ws[j];if(s>bw){bw=s;A=ids[i];}}wa=bw;for(int i=0;i<9;i++)if(ids[i]!=A){float s=0.;for(int j=0;j<9;j++)if(ids[j]==ids[i])s+=ws[j];if(s>wb){wb=s;B=ids[i];}}}
      float wd=wa-wb;if(B>=0){vec2 sd=(texture(sdf,p/gs).rg-.50196)*5.3125;bool ra=A==spc.x,rb=B==spc.x;if(ra!=rb&&abs(sd.x)<1.7){float t=ra?sd.x:-sd.x;if(t<0.){int q=A;A=B;B=q;t=-t;}wd=t*.8;}else if(!ra&&!rb&&abs(sd.y)<1.4&&hd(A)!=hd(B)){float t=hd(A)?sd.y:-sd.y;if(t<0.){int q=A;A=B;B=q;t=-t;}wd=t*.8;}}
      smp(p,A,alb,tn,ro,me,ht);if(!ind&&(A==spc.y||A==spc.z||A==spc.w)){vec3 a3,t3;float r3,m3,h3_;smp(mat2(.8,-.6,.6,.8)*p*.37+3.7,A,a3,t3,r3,m3,h3_);float mxx=smoothstep(.35,.65,fb(p*.7));alb=mix(alb,a3,mxx);tn=mix(tn,t3*.6,mxx);ht=mix(ht,h3_,mxx);}
      if(B>=0&&wd<.22){vec3 a2,t2;float r2,m2,h_;smp(p,B,a2,t2,r2,m2,h_);float t=smoothstep(-.16,.16,wd+(ht-h_)*.12);alb=mix(a2,alb,t);tn=mix(t2,tn,t);ro=mix(r2,ro,t);
      }
      if(A==spc.x&&!ind){float ed=(texture(sdf,p/gs).r-.50196)*5.3125;float du=smoothstep(1.1,.10,ed)*(.30+.70*n2(p*2.1));alb=mix(alb,vec3(.165,.150,.125),du*.42);
        alb*=.90+.13*fb(p*.052+17.)+.10*n2(p*.9+3.);
        vec2 g=floor(p/29.),q=p-(g+.5)*29.-(vec2(h2(g),h2(g+3.7))-.5)*20.;float r=length(q);if(ed>1.05&&r<.6&&h2(g+9.)>.35){float mh=smoothstep(.345,.33,r),rg=smoothstep(.43,.42,r)*(1.-mh);float pn=step(.42,fract((q.x+q.y)*8.))*step(.42,fract((q.x-q.y)*8.));alb=mix(alb,vec3(.075,.073,.070)*(.75+.7*pn),mh);alb=mix(alb,vec3(.20,.195,.185),rg);ro=mix(ro,.5,mh);tn*=1.-max(mh,rg);}
        // repairs with a tar edge, cracks, oil drips, polished wheel paths
        {vec2 pg=floor(p/13.),pq=p-(pg+.5)*13.-(vec2(h2(pg+4.1),h2(pg+6.3))-.5)*6.;float ph=h2(pg+21.);if(ph>.60){float an=(h2(pg+5.)-.5)*.7;pq=mat2(cos(an),-sin(an),sin(an),cos(an))*pq;vec2 e2=vec2(.7+1.9*h2(pg+2.),.5+1.2*h2(pg+8.))-abs(pq);float me_=min(e2.x,e2.y)+(n2(p*7.)-.5)*.05,in_=smoothstep(-.02,.03,me_);alb*=mix(1.,.66+.24*h2(pg+3.),in_*wear);alb=mix(alb,vec3(.022),smoothstep(.055,.02,abs(me_))*.6*wear);ro=mix(ro,.62,smoothstep(.055,.02,abs(me_))*wear);}
        float cm=smoothstep(.52,.68,fb(p*.075+9.))*(1.-smoothstep(16.,34.,ds));if(cm>.01){vec2 cq=p*1.15+(vec2(n2(p*3.1),n2(p*3.1+7.))-.5)*.5,cg=floor(cq),cf=cq-cg;float d1=9.,d2=9.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 e=vec2(i,j),r=e+vec2(h2(cg+e+.7),h2(cg+e+31.))-cf;float d=dot(r,r);if(d<d1){d2=d1;d1=d;}else d2=min(d2,d);}float ck=sqrt(d2)-sqrt(d1),kw=.012+.020*n2(p*2.3+5.),kk=smoothstep(kw,kw*.25,ck)*cm*smoothstep(.34,.52,n2(p*.8+3.));alb*=1.-.62*kk*wear;tn*=1.-.6*kk;}
        vec2 og=floor(p/3.7);float oh=h2(og+51.);if(oh>.70){float od=length(p-(og+.2+.6*vec2(h2(og+1.),h2(og+2.)))*3.7),os=smoothstep(.36*oh,.04,od+.14*n2(p*9.));alb*=1.-.45*os*wear;ro=mix(ro,.42,os*wear);}
        alb*=1.-.10*wear*smoothstep(.42,.0,abs(ed-1.55));alb=mix(alb,alb*vec3(1.16,1.12,1.03),smoothstep(.52,.70,n2(p*.33+61.))*.5*wear);}}
      if(!ind&&hd(A)){ // gum, grime and the green-black film of a rainy port
        vec2 gg=floor(p*2.3);float gh=h2(gg+77.);if(gh>.80){float gd=length(p*2.3-gg-.25-.5*vec2(h2(gg+3.),h2(gg+9.)));alb*=1.-.42*wear*smoothstep(.075*gh,.045*gh,gd);}
        float ms=smoothstep(.50,.74,fb(p*.23+70.))*(.35+.65*n2(p*3.7));alb=mix(alb,alb*vec3(.60,.64,.52),ms*.75*wear);alb*=1.-.20*wear*smoothstep(.55,.80,fb(p*1.1+15.));}
      if(!ind){float m1=fb(p*.045),m2=fb(p*.31+3.);alb*=.72+.50*m1+.12*m2;if(A==spc.y)alb*=mix(vec3(1.),vec3(1.12,1.0,.74),smoothstep(.45,.75,m1)*.8);}
      alb=mix(alb,mc*1.02,far);
    }else alb=mc;
    tn*=1.-smoothstep(25.,90.,ds);vec3 nn=normalize(n+vec3(tn.x,0.,tn.y));vec3 c;
    if(ind)c=litIn(wp,alb,nn,vd,ro,me,l.r*.0,.96);
    else{float s=shadow(wp,n,smoothstep(.25,.75,l.r));
      if(wet>.004){int A0=int(texelFetch(idm,(hc&(sz-1)),0).r);bool rd=A0==spc.x;float so=rd||hd(A0)?1.:.35,gu=rd?smoothstep(1.7,.2,(texture(sdf,p/gs).r-.50196)*5.3125):0.;float pd=pmask(p,gu)*smoothstep(.970,.990,n.y)*so*wet;
        vec2 rp=(vec2(n2(p*2.1+time*.8),n2(p*2.1-time*.7+9.))-.5)*.016;if(rain>.01&&ds<28.)rp+=drops(p,time)*.085*min(1.,rain*1.5)*(1.-ds/28.);
        alb*=1.-mix(.34*so,.58,pd)*wet;ro=mix(ro,mix(mix(.62,.33,so)+.10*(ht-.5),.05,pd),wet);nn=normalize(mix(nn,n+vec3(rp.x,0.,rp.y),pd));gSpec=mix(1.,.30,pd);
        float on=rfp.y*wet*so*(1.-smoothstep(55.,85.,ds))*smoothstep(1.8,.7,abs(W.y-rfp.x));if(on>.01){vec4 m=mirr(vp,wp,mix(tn.xy*.018,rp,pd),mix(.26,.010,pd));gEnv=vec4(m.rgb*mix(.80,1.30,pd)*(1.+1.5*min(pdc.w,1.)*pd*smoothstep(1.35,.7,length(W.xz-pdc.xy)/max(pdc.z,.1))),on);}}
      c=lit(wp,alb,nn,vd,ro,me,s,l.g*mix(1.,.45+.9*ht,.6*(1.-far)),l.b);}
    o=vec4(outc(ind?c:fogR(c,wp,ds)),fa(wp));
  }`;
  const W_FS = `${head}in vec3 wp,li,nr;flat in int fid,bid,fl;uniform sampler2DArray tN;uniform sampler2D lgt;uniform float wvl;uniform mat4 vp;out vec4 o;${U}${H}${REAL}${PUD}${WAKE}
  void main(){float ds=length(wp);vec3 vd=wp/ds,W=wp+cam;vec2 p=W.xz;vec2 a=texture(tN,vec3(p/7.+vec2(time*.020,time*.013),wvl)).xy*2.-1.,b=texture(tN,vec3(p/2.9-vec2(time*.031,-time*.022),wvl)).xy*2.-1.;vec2 w=(a+b)*.085*(1.-smoothstep(60.,260.,ds));if(rain>0.){w+=(vec2(n2(p*7.+time*5.),n2(p*7.-time*5.))-.5)*.14*rain;if(ds<30.)w+=drops(p*.8,time)*.10*rain*(1.-ds/30.);}vec3 n=normalize(vec3(w.x,1.,w.y));
    float nv=max(dot(n,-vd),0.),gust=.5+.5*texture(pud,p*.00055+time*.0018).r,far=smoothstep(80.,900.,ds);nv=mix(nv,max(nv,.07+.05*gust),far);float fr=.025+.975*pow(1.-nv,5.);vec3 r=reflect(vd,n);r.y=abs(r.y)+far*.05;r=normalize(r);float s=shadow(wp,vec3(0,1,0),texture(lgt,p/WSZ).r);vec3 deep=mix(vec3(.014,.044,.050),vec3(.026,.070,.070),texture(pud,p*.0011).r);vec3 sr=skyR(r);float on=rfp.y*(1.-smoothstep(260.,420.,ds));if(on>.01)sr=mix(sr,mirr(vp,wp,w*.55,.07).rgb,on);vec3 c=deep*(amb+sunc*.5*s)*1.5*(1.-fr)+sr*fr+sunc*pow(max(dot(r,sund),0.),380.)*7.*s*(1.-cld)+lampsL(wp,n,vd,vec3(.006),vec3(.03),.16);
    float wk=wkn>0&&ds<700.?wake(p):0.;if(wk>.01){float f=clamp(wk*smoothstep(.10,.62,fb(p*.55+vec2(time*.05,0.))*.8+wk*.45),0.,1.);c=mix(c,vec3(.66,.70,.71)*(amb*1.05+sunc*.34*s),f*.86);fr=max(fr,f);}
    o=vec4(outc(fogR(c,wp,ds)),mix(.86,1.,fr));}`;
  // the open sea: one surface from the harbour mouth to the horizon, with depth of its own, so that hulls sit in it. Long waves, whitecaps, a path of light under the sun or moon, and a wake behind every ship.
  const SEA_FS = r => `in vec2 q;uniform vec3 rx,ry,rz;uniform vec2 zab;uniform float sh_,ruf,wvl;uniform vec4 inr;uniform mat4 vp;uniform mediump sampler2DArray tN;out vec4 o;${U}${H}${r ? REAL : SKYV}${PUD}${WAKE}
  // six waves that come in groups: slope in xy, height in z, breaking crests in w; each one fades out where it gets thinner than a pixel
  // sine and cosine from two parabolas: within 0.2 % of the real ones at a fraction of the cost, and there are a dozen per pixel
  vec2 sc(float f){vec2 x=fract(vec2(f,f+1.5707963)*.15915494)*2.-1.;x*=4.*abs(x)-4.;return x*(.775+.225*abs(x));}
  // one wave: q direction, wave number and speed; g its place in the row; m how high the group it belongs to runs here
  vec4 wv(vec2 p,float px,vec4 q,float g,float m){float w=px*q.z*.51;w*=w;w=1./(1.+w*w);if(w<.02)return vec4(0.);float r=dot(p,vec2(-q.y,q.x)),u=dot(p,q.xy);vec2 k=sc(u*q.z+time*q.w+g*1.7+1.3*sc(r*q.z*.31+g).x);float e=w*(.35+1.3*m),c=0.;
    if((g==1.||g==2.)&&k.x>.6)c=pow(k.x,14.)*w*smoothstep(.90-ruf*.13,1.0-ruf*.11,texture(pud,vec2(r*.0077+g*.37,u*.003+time*.023)).r);return vec4(q.xy*k.y*e*(.035-.003*g),k.x*e*(.12+.05*g),c);}
  vec4 swell(vec2 p,float px){float m=texture(pud,p*.0013+time*.0011).r,m2=texture(pud,p*.0034-time*.0018).r;vec4 s=wv(p,px,vec4(-.70427,.70993,.4189,1.46),1.,1.-m)+wv(p,px,vec4(-.46870,.88336,.2618,1.15),2.,m2)+wv(p,px,vec4(-.99739,.07219,.1532,.88),3.,m)+wv(p,px,vec4(-.43071,.90249,.0938,.69),4.,1.-m)+wv(p,px,vec4(-.74336,.66889,.0561,.53),5.,m2);
    if(NWV>5)s+=wv(p,px,vec4(-.98560,.16906,.6981,1.88),0.,m);return s;}
  void main(){vec3 d=rz+rx*q.x+ry*q.y;if(d.y>-1e-5)discard;float y=max(cam.y-sh_,.12),t=y/-d.y;vec3 wp=d*t;vec2 p=wp.xz+cam.xz;if(p.x>inr.x&&p.y>inr.y&&p.x<inr.z&&p.y<inr.w)discard;float ds=length(wp);vec3 vd=wp/ds;float px=ds*ds/y*.0016;
    // close to the modelled harbour the swell dies down, so the two waters meet without a line
    float op=.12+.88*smoothstep(0.,420.,length(max(max(inr.xy-p,p-inr.zw),0.)))*(1.-smoothstep(1900.,2400.,p.y));vec4 sw=swell(p,px)*op;sw.xyz*=ruf;{float h=(sw.z*.20-.10)*smoothstep(140.,30.,ds);t=(y-h)/-d.y;}
    float z=min(-zab.x+zab.y/t,.999988);gl_FragDepth=z*.5+.5;float wk=ds<1500.?wake(p):0.,gust=.5+.5*texture(pud,p*.00055+time*.0018).r;
    ${r ? `vec2 w=sw.xy*(.75+.5*gust);{float k=1.-smoothstep(50.,240.,ds);if(k>0.){vec2 a=texture(tN,vec3(p/7.+vec2(time*.020,time*.013),wvl)).xy*2.-1.,b=texture(tN,vec3(p/2.9-vec2(time*.031,-time*.022),wvl)).xy*2.-1.;w+=(a+b)*.085*k;}}
    if(rain>0.){float k=rain*smoothstep(90.,20.,ds);w+=(vec2(n2(p*7.+time*5.),n2(p*7.-time*5.))-.5)*.14*k;if(ds<30.)w+=drops(p*.8,time)*.10*rain*(1.-ds/30.);}
    vec3 n=normalize(vec3(w.x,1.,w.y));float nv=max(dot(n,-vd),0.),far=smoothstep(80.,900.,ds);nv=mix(nv,max(nv,.07+.05*gust),far);float fr=.025+.975*pow(1.-nv,5.);vec3 rf=reflect(vd,n);rf.y=abs(rf.y)+far*.05;rf=normalize(rf);float s=ds<220.?shadow(wp,vec3(0,1,0),1.):1.;
    vec3 deep=mix(vec3(.014,.044,.050),vec3(.026,.070,.070),texture(pud,p*.0011).r)*(1.+sw.z*.35);vec3 sr=skyR(rf);float on=rfp.y*(1.-smoothstep(300.,620.,ds));if(on>.01){vec4 m=mirr(vp,wp,w*.55,.07);if(m.x>=0.)sr=mix(sr,m.rgb,on);}
    float sd=max(dot(rf,sund),0.),gl=pow(sd,mix(420.,60.,far))*mix(7.,1.1,far)*(.35+1.3*texture(pud,p*mix(.13,.011,far)+time*.05).r);vec3 c=deep*(amb+sunc*.5*s)*1.5*(1.-fr)+sr*fr+sunc*gl*s*(1.-cld);
    if(wk>.01||sw.w>.01){float fo=texture(pud,p*.075+vec2(time*.004,0.)).r*.6+texture(pud,p*.21).r*.4,cap=min(sw.w,1.)*smoothstep(.25,.62,fo);float wf=wk*smoothstep(.10,.62,fo*.8+wk*.45)*(1.-.5*smoothstep(300.,1400.,ds));float f=clamp(cap*.8+wf,0.,1.);
    c=mix(c,vec3(.66,.70,.71)*(amb*1.05+sunc*.34*s),f*.86);fr=max(fr,f);}o=vec4(outc(mix(fogR(c,wp,ds),mix(hor,zen,.10),max(smoothstep(11600.,12700.,p.y),smoothstep(-10800.,-11900.,p.x)*step(-3000.,p.y)))),mix(.90,1.,fr));`
  : `float q1=ds<160.?1.:ds<420.?3.:8.;vec2 c0=(floor(p/q1)+.5)*q1;vec4 s0=swell(c0,max(px,q1))*op;s0.xyz*=ruf;float k=texture(pud,c0*.0137).r,far=smoothstep(60.,700.,ds),nr=1.-smoothstep(.25,.9,px);vec2 rp=nr>.01?vec2(sc(p.x*1.7+time).x,sc(p.y*1.9+time*.8).y)*.03*nr:vec2(0.);vec3 w=normalize(vec3(s0.x*.9+rp.x,1.,s0.y*.9+rp.y));vec3 rf=reflect(vd,w);rf.y=abs(rf.y);
    float band=floor((s0.z*.5+.5)*4.+k*.6)/4.;vec3 sea=mix(vec3(.15,.37,.47),vec3(.23,.49,.58),clamp(mix(band,k,far),0.,1.))*(sunc*.75+amb);float fr=.10+.80*pow(1.-max(dot(-vd,w),0.),4.);vec3 sk=skyc(rf);float on=rfp.y*(1.-smoothstep(300.,620.,ds));if(on>.01){vec4 m=mirr(vp,wp,w.xz*.5,.05);if(m.x>=0.)sk=mix(sk,m.rgb,on);}vec3 c=mix(sea*.85,sk,min(fr,.86));
    float gl=pow(max(dot(rf,sund),0.),mix(90.,26.,far));c+=sunc*step(.62,gl*1.3+h2(floor(c0/q1)+floor(time*3.))*.42*gl)*(.55+.6*night)*(1.-cld);
    float cap=step(.34,s0.w*(.5+h2(floor(c0)))),wf=wk*step(.38,h2(floor(p/max(q1*.5,.5)))*.5+wk*.5);c=mix(c,vec3(.92,.95,.96)*(sunc*.7+amb),clamp(cap*.7+wf*.85,0.,.92));
    float f=fcap*(1.-exp(-pow(ds*fog,1.7)));c=mix(c,mix(hor,zen,.06),max(f,max(smoothstep(11600.,12700.,p.y),smoothstep(-10800.,-11900.,p.x)*step(-3000.,p.y))));o=vec4(c,mix(.86,1.,max(fr,far)));`}
  }`;
  const R_SKY = `in vec2 q;uniform vec3 rx,ry,rz;uniform float skf,skm;out vec4 o;${U}${H}${REAL}float ld(vec2 p){return 0.;}float rdg(vec3 d){float a=atan(d.x,-d.z);float k=smoothstep(.75,1.35,abs(a));return k*(.020+.016*sin(a*5.+1.)+.012*sin(a*11.+.6)+.006*sin(a*27.)+.004*sin(a*61.+2.));}
  float cd(vec2 p){float b=fb(p);return b+.32*fb(p*3.7+4.)-.16;}
  void main(){vec3 d=normalize(rz+rx*q.x+ry*q.y);if(skm>1.5){o=vec4(outc(skyR(d)),60.);return;}if(skm>.5)if(d.y<-.0006){vec2 p=cam.xz-d.xz/d.y*(cam.y-5.7);if(p.x<-40.||p.y<-40.||p.x>2216.||p.y>3496.){o=vec4(outc(vec3(.023,.057,.056)*(amb+sunc*.5)*1.5),1.);return;}}vec3 c=skyR(d);float s=dot(d,sund);if(cld<.5)c+=sunc*(smoothstep(.99985,.99993,s)*18.+pow(max(s,0.),1800.)*2.);
    if(night>.6&&d.y>0.&&cld<.5){vec3 g=floor(d*260.);float k=h2(g.xy+g.z*17.);float st=smoothstep(.9982,1.,k);c+=st*vec3(.8,.85,1.)*(night-.5)*.9*smoothstep(0.,.2,d.y);}
    if(d.y>.015){vec2 p=(cam.xz*.3+d.xz/(d.y+.06)*900.+vec2(time*4.,time*1.5))/1500.;float den=cd(p);float cov=mix(.50,.18,cld);float a=smoothstep(cov,cov+.26,den);if(a>0.){vec2 sd=normalize(sund.xz)*.055;float d2=cd(p+sd);float lt=clamp(exp(-max(d2-cov,0.)*4.2)+.10,0.,1.);float ed=1.-a;vec3 cc=amb*(.72+.2*ed)*(1.-cld*.35)+sunc*lt*.34*(1.-cld*.92);cc+=sunc*pow(max(s,0.),18.)*ed*.5*(1.-cld);a*=smoothstep(.015,.16,d.y)*mix(.93,.98,cld);c=mix(c,cc,a);}}
    float rg=rdg(d);if(d.y>=0.&&d.y<rg)c=mix(vec3(.030,.060,.026)*(sunc*.7+amb),c,.9);
    if(d.y<0.){float y=max(cam.y-5.8,.3),l=y/max(-d.y,.0005);vec2 p=cam.xz+d.xz/max(-d.y,.0005)*y;float fr=.025+.975*pow(1.+max(d.y,-1.),5.);vec3 sea=vec3(.023,.057,.056)*(amb+sunc*.5)*1.5*(1.-fr)+skyR(vec3(d.x,-d.y,d.z))*fr;c=fogR(sea,d*l,l);}
    c=mix(c,mix(hor,zen,.10),skf*(1.-.4*smoothstep(0.,.8,d.y)));o=vec4(outc(c),rfx>.5?60.:1.);}`;
  // painted lines on the ground, shop signs and lettering
  const LN_VS = `layout(location=0) in vec4 a;uniform mat4 vp;uniform vec3 cam;out vec3 wp;flat out float col;void main(){col=a.w;wp=a.xyz-cam;vec3 p=wp;p.y+=.012+length(wp)*.0007;gl_Position=vp*vec4(p,1.);}`;
  const LN_FS = `in vec3 wp;flat in float col;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}void main(){vec3 W=wp+cam;float ds=length(wp);float wr=smoothstep(.18,.42,fb(W.xz*3.1));vec3 a=col>1.5&&col<2.5?vec3(.10,.085,.07):col>.5&&col<1.5?vec3(.74,.45,.05):vec3(.74);vec4 l=texture(lgt,W.xz/WSZ);float s=shadow(wp,vec3(0,1,0),smoothstep(.25,.75,l.r));vec3 c=lit(wp,a*(.7+.3*wr)*(1.-.3*wet),vec3(0,1,0),wp/ds,mix(.7,.34,wet),0.,s,l.g,l.b);o=vec4(outc(fogR(c,wp,ds)),(.55+.40*wr)*(1.-smoothstep(260.,420.,ds)));}`;
  // kerb stones: cast concrete, 1 m pieces with a dark joint
  const KU_VS = `layout(location=0) in vec3 p;layout(location=1) in vec4 n;uniform mat4 vp;uniform vec3 cam;out vec3 wp,nr;out float al;void main(){wp=p-cam;nr=n.xyz;al=n.w;gl_Position=vp*vec4(wp,1.);}`;
  const KU_FS = `in vec3 wp,nr;in float al;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}void main(){float ds=length(wp);if(ds>165.)discard;vec3 W=wp+cam;vec3 n=normalize(nr);float j=smoothstep(.0,.02,abs(fract(al)-.5)-.478)*(1.-smoothstep(12.,40.,ds));float g=n2(W.xz*7.)*.5+fb(W.xz*1.3)*.5;vec3 a=vec3(.44,.43,.405)*(.72+.46*g);a*=1.-.45*j;a*=mix(.62,1.,smoothstep(-.02,.09,fract(W.y+.02)>.5?0.:fract(W.y+.02)));vec4 l=texture(lgt,W.xz/WSZ);float s=shadow(wp,n,smoothstep(.25,.75,l.r));vec3 c=lit(wp,a*(1.-.3*wet),n,wp/ds,mix(.8,.4,wet*.8),0.,s,l.g,l.b);o=vec4(outc(fogR(c,wp,ds)),fa(wp));}`;
  // sports surfaces: exact polygons over the 1 m ground map
  const QD_FS = `${head}in vec3 wp;flat in float col;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}${MATS}void main(){vec3 W=wp+cam;float ds=length(wp);vec3 a,t;float ro,me,ht;smp(W.xz,int(col+.5),a,t,ro,me,ht);a*=.84+.22*fb(W.xz*.05)+.08*fb(W.xz*.4+3.);t*=1.-smoothstep(25.,90.,ds);vec4 l=texture(lgt,W.xz/WSZ);vec3 n=normalize(vec3(t.x,1.,t.y));float s=shadow(wp,vec3(0,1,0),smoothstep(.25,.75,l.r));vec3 c=lit(wp,a*(1.-.3*wet),n,wp/ds,mix(ro,.32,wet*.7),me,s,l.g*(.6+.6*ht),l.b);o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  const SG_VS = `layout(location=0) in vec3 a;layout(location=1) in vec2 b;layout(location=2) in vec3 c;uniform mat4 vp;uniform vec3 cam;out vec2 uv;out vec3 wp;flat out vec3 nr;void main(){uv=b;wp=a-cam;nr=c;gl_Position=vp*vec4(wp,1.);}`;
  const SG_FS = r => `in vec2 uv;in vec3 wp;flat in vec3 nr;uniform sampler2D tex;uniform float sgn;out vec4 o;${U}${r ? REAL : SKYV}void main(){vec4 t=texture(tex,uv);if(t.a<.35)discard;float ds=length(wp);vec3 n=vec3(nr.x,0.,nr.y);${r ? 'float lt=nr.z;vec3 a=pow(t.rgb,vec3(2.2));vec3 c=lit(wp,a,n,wp/ds,.4,0.,shadow(wp,n,1.),.9,0.);float lm=dot(a,vec3(.25,.65,.10));c=mix(c,a*(lm>.55?1.55:2.1)+.02,clamp(lt*night*1.15,0.,1.)*sgn);o=vec4(outc(fogR(c,wp,ds)),fa(wp));' : 'float f=1.-exp(-pow(ds*fog,1.7));o=vec4(mix(t.rgb*mix(mix(.82,1.,max(dot(n,sund),0.)),mix(.72,1.05,nr.z*sgn),night),hor,f*fcap),fa(wp));'}}`;
  // trees
  const TR_VS = `layout(location=0) in vec4 p;layout(location=1) in vec4 q;layout(location=2) in vec4 i0;layout(location=3) in vec4 i1;layout(location=4) in vec4 e;uniform mat4 vp;uniform vec3 cam;uniform float time,bill;uniform vec2 bcut;uniform vec3 cr,cu;
  out vec2 uv;out vec3 nr,wp;out float ao;flat out vec4 kd;
  void main(){ // p: position (leaf: unit canopy, bark: x,z radius y 0..1), w part | q: uv, size, random | e: branch thickness direction | i0: x,y,z,r | i1: trunk h, canopy h, kind, seed
    float r=i0.w,s=i1.w*6.2832;mat2 R=mat2(cos(s),-sin(s),sin(s),cos(s));vec3 c;kd=vec4(i1.z,p.w,i1.w,q.w);uv=q.xy;ao=1.;
    float sw=sin(time*1.4+i0.x*.7+i0.z*.4)*.012+sin(time*3.1+i0.x)*.005;float tr=(.062+.0205*r);
    if(p.w>.5&&p.w<1.5){float y=p.y,br=tr*(i1.z>3.5?.95:mix(1.,.55,y))*(1.+.55*exp(-y*i1.x*2.6));c=vec3(p.x*br,y*(i1.x+i1.y*(i1.z>3.5?.55:.42)),p.z*br);c.xz=R*c.xz;nr=normalize(vec3(R*p.xz,0.).xzy);ao=.78;uv=vec2(q.x*2.,c.y*.8);}
    else if(p.w>1.5&&p.w<2.5){vec3 b=vec3(p.x*r*.80,i1.x*.82+p.y*(i1.y*.95),p.z*r*.80);c=b+e.xyz*e.w*tr;c.xz=R*c.xz;nr=e.xyz;nr.xz=R*nr.xz;ao=.62;uv=vec2(q.x,q.y*r*.35);}
    else{vec3 u=p.xyz;c=vec3(u.x*r,i1.x+(u.y*.5+.42)*i1.y*1.25,u.z*r);c.xz=R*c.xz;nr=normalize(vec3(c.x/r,(u.y+.25)*1.1,c.z/r));ao=mix(.42,1.,clamp(length(u)*.75+u.y*.3,0.,1.));
      if(bill>.5){vec2 k=(q.xy-.5)*2.;float hh=i1.y*.72+.4;vec3 ce=vec3(0.,i1.x+i1.y*.52,0.);c=ce+cr*k.x*(r*1.12)+cu*k.y*mix(hh,r,abs(cu.y)<.5?.8:.1);nr=vec3(k,0.);ao=1.;}
      c.xz+=sw*(1.+c.y*.35);}
    wp=i0.xyz+c-cam;gl_Position=vp*vec4(wp,1.);if(bill>.5){float dt=length(vec3(i0.xz-cam.xz,bcut.y));if(dt<bcut.x*(i1.z>3.5?1.6:1.)||r<.01)gl_Position=vec4(2.,2.,2.,1.);}}`;
  const TR_FS = `${head}in vec2 uv;in vec3 nr,wp;in float ao;flat in vec4 kd;uniform sampler2DArray leaf;uniform sampler2DArray tA;uniform float bill,barkl,dep;uniform vec4 hro;uniform vec3 cr,cu;uniform sampler2D lgt;out vec4 o;${U}${REAL}
  void main(){float ds=length(wp);vec3 vd=wp/ds;vec3 n=normalize(nr);vec3 alb;float tr=0.;
    if(kd.y>.5&&kd.y<2.5){if(bill>.5)discard;vec3 b=texture(tA,vec3(uv,barkl)).rgb;alb=b*b*vec3(.34,.27,.20);}
    else{float L=bill>.5?2.:kd.x>3.5?1.:kd.x>2.5?3.:0.;vec4 t=texture(leaf,vec3(uv,L));float lod=textureQueryLodFix(uv);float ef=1.;if(bill<.5&&dep<.5&&kd.x<3.5){vec3 gn=cross(dFdx(wp),dFdy(wp));ef=smoothstep(.10,.42,abs(dot(gn,vd))/max(length(gn),1e-9));}if(t.a*(1.+lod*.28)*ef<.42)discard;
      vec3 k=kd.x<.5?vec3(.060,.098,.030):kd.x<1.5?vec3(.085,.128,.036):kd.x<2.5?vec3(.100,.132,.044):kd.x<3.5?vec3(.30,.13,.035):vec3(.090,.150,.040);k*=(.78+.45*kd.z)*(.74+.52*kd.w);k=mix(k,k.grb*vec3(.75,1.25,.9),(fract(kd.z*7.)-.5)*.25);alb=k*(.45+t.r*1.25);if(kd.x>2.5&&kd.x<3.5&&bill<.5)alb=t.rgb*t.rgb*1.15;tr=1.;
      if(bill>.5){vec2 q=nr.xy;float z=sqrt(max(0.,1.-dot(q,q)));vec3 f=normalize(cross(cr,cu));n=normalize(cr*q.x+cu*q.y+f*z*.9+vec3(0.,.25,0.));alb*=.62+.42*t.g;}}
    if(dep>.5){o=vec4(1.);return;}if(hro.w>0.){float t=dot(wp,hro.xyz)/dot(hro.xyz,hro.xyz);if(t<.93&&t>0.&&fract(dot(floor(gl_FragCoord.xy),vec2(.75487766,.56984029)))<.84*smoothstep(1.,.35,length(wp-hro.xyz*t)/(hro.w*(.5+.8*t))))discard;}
    vec4 l=texture(lgt,(wp.xz+cam.xz)/WSZ);float s=bill>.5?1.:shadow(wp,n,1.);if(bill<.5)s=min(s+.0,1.);vec3 c;
    float nl=dot(n,sund);float w=mix(max(nl,0.),max(nl*.6+.4,0.),tr);float back=tr*pow(max(dot(vd,sund),0.),3.)*.7*ao;vec3 a=alb*(1.-.25*wet);
    c=a*(sunc*(w*s*mix(.55,1.,ao)+back*s)+amb*(.55+.45*n.y)*ao*1.05+extra(wp,n)*2.)+a*vec3(1.8,1.2,.6)*l.b*night*.8*(lgo.w>.5?smoothstep(lgo.w*.74,lgo.w*.98,ds):1.)+(bill>.5?vec3(0.):a*lampsD(wp,n,.5*tr)*ao);
    o=vec4(outc(fogR(c,wp,ds)),fa(wp));}`;
  const GR_VS = `precision highp usampler2D;${INW}layout(location=0) in vec4 p;uniform mat4 vp;uniform vec3 cam;uniform float time,rad;uniform int cols;uniform usampler2D idm;uniform sampler2D hgt,lgt;uniform ivec4 spc;out vec2 uv;out vec3 wp;out vec3 tn;out vec2 lg;
  float h2(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
  void main(){float st=2.*rad/float(cols);vec2 g=vec2(gl_InstanceID%cols,gl_InstanceID/cols)-float(cols)*.5;vec2 b=floor(cam.xz/st)+g;float r=h2(mod(b,911.)),r2=h2(mod(b,701.)+5.);vec2 q=(b+vec2(r,r2))*st;ivec2 c=ivec2(floor(q));ivec2 sz=textureSize(idm,0);int id=inw(q)?int(texelFetch(idm,c&(sz-1),0).r):0;float d=length(q-cam.xz);uv=p.zw;float ok=(id==spc.y||id==spc.z||id==spc.w)&&d<rad?1.:0.;
    vec2 hp=(q+.5)/vec2(sz);vec2 h2_=texture(hgt,hp).rg;vec2 hs=h2_.x>24.&&h2_.x<104.?vec2(1,0):vec2(0,1);float h=hs.x>.5?h2_.x:h2_.y-64.;h+=128.*floor((cam.y-h)/128.+.5);vec4 l=texture(lgt,q/vec2(sz));if(l.a>.02)ok=0.;{vec2 e=vec2(.8)/vec2(sz);float hx=abs(dot(texture(hgt,hp+vec2(e.x,0.)).rg-texture(hgt,hp-vec2(e.x,0.)).rg,hs)),hz=abs(dot(texture(hgt,hp+vec2(0.,e.y)).rg-texture(hgt,hp-vec2(0.,e.y)).rg,hs));if(hx+hz>1.1)ok=0.;}lg=l.rg;float sc=(.55+.75*r2)*smoothstep(rad,rad*.6,d)*ok;float a=r*6.28;vec2 dx=vec2(cos(a),sin(a));float wv=sin(time*2.2+q.x*.6+q.y*.4)*.05*p.y;float wd=sc*(id==spc.y?.30:.8);vec3 o=vec3(q.x+dx.x*p.x*wd+wv,h-.02+p.y*sc*(id==spc.y?.21:id==spc.z?.32:.42),q.y+dx.y*p.x*wd);tn=id==spc.y?mix(vec3(.080,.125,.034),vec3(.140,.180,.055),r2):id==spc.z?vec3(.25,.21,.125):vec3(.085,.150,.040);wp=o-cam;gl_Position=ok>.5?vp*vec4(wp,1.):vec4(2.,2.,2.,1.);}`;
  const GR_FS = `${head}in vec2 uv;in vec3 wp;in vec3 tn;in vec2 lg;uniform sampler2DArray leaf;out vec4 o;${U}${REAL}void main(){vec4 t=texture(leaf,vec3(uv,4.));if(t.a<.4)discard;float ds=length(wp);float s=shadow(wp,vec3(0,1,0),lg.r);vec3 a=tn*(.45+.75*(1.-uv.y))*(.8+.4*t.r);vec3 c=a*(sunc*s*.78+amb*lg.g+extra(wp,vec3(0,1,0))*2.+lampsD(wp,vec3(0,1,0),.3));o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  // models: people, vehicles, furniture, weapons, street things. Material byte: 0-5 the old classes, 10-15 tint slots, 20-99 a material with the vertex colour, 100+20*slot+material a tinted one
  const M_VS = `layout(location=0) in vec3 p;layout(location=1) in vec4 n;layout(location=2) in vec4 c;
#ifdef INST
  layout(location=3) in vec4 ip;
#ifdef SCL
  layout(location=4) in vec4 is;layout(location=5) in vec4 c0;layout(location=6) in vec4 c1;
#endif
#else
  uniform mat4 M[16];
#endif
  uniform mat4 vp;uniform vec3 cam,tint[6];out vec3 wp,nr,cl,op,on;flat out int mt,mk;flat out vec2 sd;
  void main(){int m=int(c.a*255.+.5);cl=c.rgb;sd=vec2(.5,1.);int sl=-1;mk=0;
    if(m>99){sl=(m-100)/20;mk=(m-100)%20;mt=mk==1?1:0;}else if(m>19){mk=m-20;mt=0;}else if(m>9){sl=m-10;mt=m==10?1:m==11?1:0;mk=mt;}else{mt=m;mk=m==1?1:m==4?2:m==5?3:0;}
#ifdef SCL
    if(sl==0)cl=c0.rgb;else if(sl==1)cl=c1.rgb;sd=vec2(c0.a,c1.a);
#else
    if(sl>=0)cl=tint[sl];
#endif
    op=p;on=n.xyz;
#ifdef INST
    vec3 q=p;vec3 nn=n.xyz;
#ifdef SCL
    q*=is.xyz;q.y+=p.z*is.w;nn/=is.xyz;op=q;
#endif
    float s=sin(ip.w),k=cos(ip.w);wp=vec3(q.x*k-q.z*s,q.y,q.x*s+q.z*k)+ip.xyz-cam;nr=vec3(nn.x*k-nn.z*s,nn.y,nn.x*s+nn.z*k);
#else
    mat4 A=M[int(n.w+.5)];wp=(A*vec4(p,1.)).xyz-cam;nr=mat3(A)*n.xyz;
#endif
    gl_Position=vp*vec4(wp,1.);}`;
  const M_FS = r => `in vec3 wp,nr,cl,op,on;flat in int mt,mk;flat in vec2 sd;uniform float ind,fade,dep,lit_,hero,mark;uniform vec2 lg;uniform vec4 hro;${r ? 'precision highp sampler2DArray;uniform sampler2DArray tA,tN;uniform sampler2D lut;' : ''}
#ifdef SCL
  uniform sampler2D lgt;uniform float fdr;
#endif
  out vec4 o;${U}${r ? REAL : SKYV + LGT}
  float dit(){return fract(dot(floor(gl_FragCoord.xy),vec2(.75487766,.56984029)));}
  void main(){if(dep>.5){if(mt==2&&ind>5.)discard;o=vec4(1.);return;}if(fade<1.&&dit()>fade)discard;if(fade>1.5&&(mt==2)==(fade<2.5))discard;float al=fade>2.5?.26:1.;float ds=length(wp);vec3 vd=wp/ds,n=normalize(nr);vec2 LG=lg;float LT=lit_;
#ifdef SCL
  if(hro.w>0.){float t=dot(wp,hro.xyz)/dot(hro.xyz,hro.xyz);if(t<.93&&t>0.&&dit()<.86*smoothstep(1.,.35,length(wp-hro.xyz*t)/(hro.w*(.35+.65*t))))discard;} // never hide the person being played
  vec4 gL=texture(lgt,(wp.xz+cam.xz)/WSZ);LG=vec2(1.,max(.45,gL.g));LT=sd.y*lit_;if(fdr>0.&&dit()<smoothstep(fdr*.80,fdr*.985,ds))discard; // melt away at the far limit instead of popping
#endif
  float mk_=mark*(.55+.45*sin(time*4.))*(.35+.65*pow(1.-abs(dot(n,vd)),2.));
  ${r ? `vec3 a=pow(cl,vec3(2.2));vec4 m0=texelFetch(lut,ivec2(mk,2),0),m1=texelFetch(lut,ivec2(mk,3),0);float sc=max(m0.w*4.,.02),ro=m0.y,me=step(.5,m0.z),L_=floor(m0.x*255.+.5);if(m1.a>.5)a=pow(m1.rgb,vec3(2.2))*(.55+.45*step(.02,a.g));
    vec3 an=abs(on),px=dFdx(op),py=dFdy(op);vec2 uv,gx,gy;if(an.x>an.y&&an.x>an.z){uv=op.zy;gx=px.zy;gy=py.zy;}else if(an.y>an.z){uv=op.xz;gx=px.xz;gy=py.xz;}else{uv=op.xy;gx=px.xy;gy=py.xy;}
    if(mt!=2&&mt!=3){vec4 A=textureGrad(tA,vec3(uv/sc,L_),gx/sc,gy/sc),N=textureGrad(tN,vec3(uv/sc,L_),gx/sc,gy/sc);a*=A.rgb*A.rgb*1.475;ro=clamp(ro*(.6+.8*N.z),.05,1.);float nf=1.-smoothstep(9.,34.,ds);if(nf>0.){vec3 d1=dFdx(wp),d2=dFdy(wp),p1=cross(d2,n),p2=cross(n,d1),T=p1*gx.x+p2*gy.x,B=p1*gx.y+p2*gy.y;float im=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));vec2 t=(N.xy*2.-1.)*nf;n=normalize(n+(T*im*t.x+B*im*t.y)*(dot(vd,nr)<0.?1.:0.));}}
    else ro=mt==2?.05:.5;if(mt==2||mt==3)me=0.;
    if(ind<.5&&wet>0.&&mt!=3){float up=smoothstep(.2,.8,n.y);a*=1.-.22*wet*(me>.5?0.:.5+.5*up);ro=mix(ro,ro*(mk==4||mk==5||mk==9||mk==7?.85:mix(.70,.35,up)),wet);}
    vec3 c;if(mt==3)c=a*(.75+.45*(1.-night)+min(3.2*LT,4.6)*max(night,.12));
    else if(ind>.5)c=litIn(wp,a,n,vd,ro,me,0.,.78+.22*n.y);
    else{float s=shadow(wp,n,LG.x);c=lit(wp,a,n,vd,ro,me,s,LG.y,0.);
      if(mk>3&&mk<11&&mt==0){float rm=pow(1.-max(dot(n,-vd),0.),3.);c+=(mk==10?vec3(.30,.07,.035):mk==6||mk==8?vec3(0.):a*.55+.012)*rm*(amb*LG.y+sunc*s*.22);} // nap of cloth, blood under skin
      if(mt==1||mt==2){float f=.04+.96*pow(1.-max(dot(n,-vd),0.),5.);if(me>.5)f*=.4;vec3 q=reflect(vd,n);float g=smoothstep(-.12,.10,q.y);vec3 e=mix(vec3(.10,.10,.09)*(amb+sunc*.3),skyR(vec3(q.x,max(q.y,0.),q.z)),g);float gls=smoothstep(.55,.2,ro);if(mt==1)f*=gls;c=c*(1.-f)+e*f*LG.y*(mt==2?1.25:1.)+sunc*pow(max(dot(q,sund),0.),mt==2?900.:400.)*(mt==2?9.:5.*gls)*s*(1.-cld);}}
    if(fade>2.5&&ind<.5)al=min(1.,al+.5*pow(1.-abs(dot(n,vd)),4.));c=mix(c,vec3(.10,1.5,1.7),mk_*.8);o=vec4(outc(ind>.5?c:fogR(c,wp,ds)),al<1.?al:rfx>.5?length(wp)*.01:hero>.5?0.:1.);`
      : `float nd=max(dot(n,sund),0.)*1.3;vec3 L=ind>.5?vec3(.86,.84,.78)*(.84+.16*n.y):sunc*nd*LG.x+amb*(.86+.14*n.y)*LG.y+vec3(.06);L+=extra(wp,n)+(ind>.5?vec3(0.):min(lampsD(wp,n,.15)*.55,vec3(1.6)));vec3 c=cl*L;if(mt==2)c=mix(c,skyc(vec3(reflect(vd,n).x,abs(reflect(vd,n).y),reflect(vd,n).z)),.35);if(mt==3)c=cl*(.75+.6*min(LT,1.6)*max(night,.2));c=mix(c,vec3(.2,1.,1.),mk_*.8);float f=fcap*(1.-exp(-pow(ds*fog,1.7)));o=vec4(mix(c,mix(hor,zen,.06),f),al<1.?al:rfx>.5?length(wp)*.01:hero>.5?0.:1.);`}}`;
  // particles, tracers, beacons, blob shadows
  const PX_VS = `layout(location=0) in vec2 k;layout(location=1) in vec4 a;layout(location=2) in vec4 b;layout(location=3) in vec4 c;uniform mat4 vp;uniform vec3 cam,cr,cu;out vec2 q;out vec4 cl;flat out float ty;out vec3 wp;
  void main(){q=k;cl=c;ty=b.w;vec3 p=a.xyz-cam;float s=a.w;if(ty>2.5&&ty<3.5){vec3 d=b.xyz;vec3 e=normalize(cross(d,normalize(p)+vec3(1e-4)));p+=d*(k.x*.5+.5)+e*k.y*s;}else if(ty>4.5&&ty<5.5||ty>6.5){p+=vec3(k.x*s,.03+length(p)*.001,k.y*s);}else{float g=b.x;vec2 r=mat2(cos(g),-sin(g),sin(g),cos(g))*k;p+=(cr*r.x+cu*r.y)*s;}wp=p;gl_Position=vp*vec4(p,1.);}`;
  const PX_FS = `in vec2 q;in vec4 cl;flat in float ty;in vec3 wp;uniform float real_;out vec4 o;${U}${H}
  void main(){float r=length(q);vec3 c=cl.rgb;float a=cl.a;
    if(ty<.5){if(r>1.)discard;float n=real_>.5?fb(q*2.1+cl.rg*9.+wp.xz*.05):step(.45,n2(floor(q*3.)+cl.rg*40.))*.5+.35;a*=smoothstep(1.,.25,r)*smoothstep(.18,.62,n+.22*(1.-r));vec3 L=(amb+sunc*(.35+.3*q.y))*(real_>.5?.55+.9*n:1.);c=c*(real_>.5?pow(clamp(L*.42,0.,1.4),vec3(.6)):L);}
    else if(ty<1.5){if(r>1.)discard;float n=real_>.5?fb(q*1.9-vec2(0.,time*2.)+cl.rg*7.):n2(floor(q*4.)+cl.rg*9.);a*=smoothstep(1.,.1,r)*smoothstep(.15,.7,n+.35*(1.-r));c=mix(vec3(1.,.28,.04),vec3(1.,.86,.42),clamp(1.-r*1.2+n*.4,0.,1.));}
    else if(ty<2.5){a*=smoothstep(1.,0.,r);}
    else if(ty<3.5){a*=smoothstep(1.,.2,abs(q.y));}
    else if(ty<4.5){a*=(1.-abs(q.x))*(1.-(q.y*.5+.5));}
    else if(ty<5.5){a*=smoothstep(1.,.35,r);}
    else if(ty>6.5){a*=smoothstep(1.,.93,r)*smoothstep(.70,.95,r);}
    else{if(max(abs(q.x),abs(q.y))>1.)discard;}
    if(a<.004)discard;if(post>.5&&real_>.5)c=c*c/(1.12-min(c*c,1.)*.86)*(ty<2.5&&ty>.5||ty>2.5&&ty<3.5?2.6:1.);o=vec4(c*a,ty<.5||ty>4.5?a:a*.12);}`;
  const BC_VS = `layout(location=0) in vec3 p;uniform mat4 vp;uniform vec3 cam,pos;uniform float rad,hei;out vec2 q;void main(){q=vec2(p.x,p.y);vec3 w=pos+vec3(p.x*rad,p.y*hei,p.z*rad)-cam;gl_Position=vp*vec4(w,1.);}`;
  const BC_FS = `in vec2 q;uniform vec3 col;uniform float time,post;out vec4 o;void main(){float a=pow(1.-q.y,2.2)*(.42+.16*sin(q.y*30.-time*4.));o=vec4(col*(1.+post),a);}`;
  const SD_VS = `layout(location=0) in ivec4 a;uniform mat4 vp;uniform vec3 org,cam;void main(){gl_Position=vp*vec4(org+vec3(a.xyz)/vec3(256.,160.,256.)-cam,1.);}`;
  const SD_FS = `out vec4 o;void main(){o=vec4(1.);}`;
  // rain: streaks in three depths, longer and faster the nearer they fall; lit by the lamps they pass
  const RN_VS = `${INW}layout(location=0) in vec2 k;uniform mat4 vp;uniform vec3 cam;uniform sampler2D top;uniform float time,rain,shut,slow;uniform vec2 wnd;uniform vec3 sunc,amb;uniform float night,real_;out vec2 q;out vec3 cl;
  ${LGT}
  float h(float n){return fract(sin(n)*43758.5453);}
  void main(){float i=float(gl_InstanceID),f=i/float(RAINN);float z=f<.16?3.2:f<.55?11.:27.;vec3 r=vec3(h(i*1.31+.3),h(i*2.17+1.7),h(i*3.71+4.1));float sz=.55+.9*h(i*5.3),v=(7.2+2.6*sz);vec3 vel=vec3(wnd.x,-v,wnd.y);vec3 p=r*2.*z+vel*time;p=mod(p-cam+z,2.*z)-z;vec3 W=p+cam;q=k;float d=length(p);
    float T=inw(W.xz)?texelFetch(top,ivec2(floor(W.xz))&ivec2(WSZ-1.),0).r:0.;float ok=step(T+.4,W.y)*step(h(i*7.9),rain*1.15);float len=v*shut*(.7+.5*sz);vec3 dr=normalize(vel);vec3 sd=normalize(cross(dr,p/max(d,.01)));float wd=max(.0011*sz+.0009,d*.00085);p+=dr*len*(k.y*.5)+sd*wd*k.x;
    float a=smoothstep(.35,1.1,d)*smoothstep(z*1.02,z*.75,max(abs(W.x-cam.x),abs(W.z-cam.z)))*min(1.,.0019*sz/wd+.22);vec3 L=(amb*.9+sunc*.12)*(real_>.5?.85:.9);{uvec4 A,B;vec3 dd;if(cellAt(W.xz,A,B))for(int j=0;j<4;j++){uint id=A[j];if(id==0u)break;L+=lampAt(int(id)-1,W,vec3(0,1,0),dd)*.55;}}cl=L*a*ok;gl_Position=ok*a>.002?vp*vec4(p,1.):vec4(2.,2.,2.,1.);}`;
  const RN_FS = `in vec2 q;in vec3 cl;uniform float real_;out vec4 o;void main(){float a=(1.-q.x*q.x)*smoothstep(1.,.35,abs(q.y));o=vec4(cl*a*.30,a*.10*real_*min(1.,dot(cl,vec3(.6))));}`;
  const FULL = `out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
  const lodfix = `float textureQueryLodFix(vec2 u){vec2 a=dFdx(u)*512.,b=dFdy(u)*512.;return max(0.,.5*log2(max(dot(a,a),dot(b,b))));}`;
  return { V_VS, V_FS, SKY_VS, V_SKY, R_VS, R_FS, G_FS, W_FS, SEA_FS, R_SKY, LN_VS, LN_FS, KU_VS, KU_FS, QD_FS, SG_VS, SG_FS, TR_VS, TR_FS: TR_FS.replace('void main(){', lodfix + 'void main(){'), GR_VS, GR_FS, M_VS, M_FS, PX_VS, PX_FS, BC_VS, BC_FS, SD_VS, SD_FS, FULL, RN_VS, RN_FS, LGT, U, H };
})();
