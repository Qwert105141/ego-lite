// GLSL for both styles.
const GLS = (() => {
  const U = `uniform vec3 zen,hor,sunc,sund,amb,cam;uniform float night,fog,time,wet,ovc,rain,alg,fmx,mst;uniform vec4 pl;uniform vec3 plc;float gt=1.,evk=1.,lin_=0.;${FX.LIB}${FX.LOC}
  vec3 extra(vec3 p,vec3 n){vec3 c=vec3(0.);if(pl.w>0.){vec3 d=pl.xyz-p;float l=length(d);c+=plc*max(0.,1.-l/pl.w)*max(0.,1.-l/pl.w)*(.35+.65*max(dot(n,d/l),0.));}return c;}
  vec3 locd(vec3 p,vec3 n){vec3 s;return loc(p,n,-n,1.,s);}`;
  const H = `float h2(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+17.1;a*=.5;}return s;}`;
  // block style sky (display-referred colours)
  const SKYV = `vec3 skyc(vec3 d){float t=clamp(d.y,0.,1.);vec3 sc=sunc*1.35;vec3 c=mix(hor,zen,pow(t,.55));float s=max(dot(d,sund),0.);return c+sc*(pow(s,180.)*.55+pow(s,8.)*.10)*(1.-night*.85)*(1.-ovc*.95);}`;
  // realistic style: linear light + tone curve
  const REAL = `uniform float hdr;vec3 lin(vec3 c){return c*c;}
  vec3 aces(vec3 x){x*=.60;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  vec3 outc(vec3 c){if(hdr>.5)return c;c=aces(c);c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,.90);return pow(c,vec3(.4545));}
  vec3 skyR(vec3 d){float t=max(d.y,0.);vec3 c=mix(hor,zen,1.-exp(-t*3.4));float s=max(dot(d,sund),0.);return c+sunc*(pow(s,420.)*1.4+pow(s,10.)*.05)*(1.-ovc*.96);}
  vec3 skyE(vec3 d){float t=max(d.y,0.);return mix(hor,zen,1.-exp(-t*3.4))+sunc*pow(max(dot(d,sund),0.),10.)*.05*(1.-ovc*.96);}
  vec3 fogR(vec3 c,vec3 v,float ds){float f=(1.-exp(-pow(ds*fog,1.3)))*min(1.,fmx+.05*smoothstep(500.,3500.,ds));vec3 d=v/ds;return mix(c,mix(hor,zen,.10)+sunc*pow(max(dot(d,sund),0.),6.)*(.05+.10*mst)*(1.-ovc),f);}
  uniform highp sampler2DShadow shT;uniform mat4 shM;uniform float shOn,shTx;
  float shadow(vec3 p,vec3 n,float bk){bk=mix(.50+.36*bk,bk,alg);if(shOn<.5)return bk;vec4 q=shM*vec4(p+n*.09,1.);vec3 c=q.xyz*.5+.5;float e=max(abs(q.x),abs(q.y));if(e>.98||c.z>=1.)return bk;c.z-=.0006;float s=0.;
    s+=texture(shT,c+vec3(-.7,-.35,0.)*shTx);s+=texture(shT,c+vec3(.7,.35,0.)*shTx);s+=texture(shT,c+vec3(-.35,.7,0.)*shTx);s+=texture(shT,c+vec3(.35,-.7,0.)*shTx);return mix(s*.25,bk,smoothstep(.82,.97,e));}
  vec3 lit(vec3 p,vec3 alb,vec3 n,vec3 vd,float ro,float me,float sv,float sk,float la){
    float nl=max(dot(n,sund),0.),nv=max(dot(n,-vd),.02);vec3 h=normalize(sund-vd);float nh=max(dot(n,h),0.),vh=max(dot(-vd,h),0.);float a=ro*ro+.004,a2=a*a,d=nh*nh*(a2-1.)+1.;
    vec3 F0=mix(vec3(.04),alb,me);float sp=min(a2/(3.1416*d*d)*.25/(max(vh*vh,.1)*(ro+.5)),mix(18.,.9,smoothstep(.12,.45,ro)));vec3 df=alb*(1.-me);
    vec3 c=sunc*nl*sv*(df+F0*sp);c+=df*amb*mix(.50,1.,n.y*.5+.5)*sk;c+=df*sunc*vec3(.11,.105,.085)*(.7-.45*n.y)*sk*sk;
    vec3 r=reflect(vd,n);vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);vec3 en=skyE(vec3(r.x,abs(r.y)+.02,r.z));en=mix(en,mix(hor,amb*1.1+sunc*.10,.5),me*clamp(.30+ro,0.,.85)); /* dull metal mirrors the whole bright sky, not just its darkest blue spot */ c+=en*F*sk*(1.-ro*.85)*evk;
    vec3 ls;gt=smoothstep(0.,.06,la);vec3 ll=loc(p,n,vd,ro,ls);c+=df*(vec3(1.9,1.25,.62)*la*night*1.3*(Ln>0?mix(.16,1.,smoothstep(30.,72.,length(p))):1.)+extra(p,n)*2.2+ll)+F0*ls;return c;}
  vec3 litIn(vec3 p,vec3 alb,vec3 n,vec3 vd,float ro,float me,float su,float ao){
    vec3 L=vec3(.86,.84,.79)*(1.-.10*night)*(n.y>.5?1.:n.y<-.5?.62:.80+.08*n.x);lin_=1.;vec3 ls;vec3 c=alb*(L*ao+sunc*max(dot(n,sund),0.)*su*.55*(1.-night)+extra(p,n)*2.2+loc(p,n,vd,ro,ls));c+=ls*.04;
    vec3 r=reflect(vd,n);float nv=max(dot(n,-vd),0.);float F=.04+.8*pow(1.-nv,5.)*(1.-ro);float str=smoothstep(.55,.62,abs(fract(r.x/max(abs(r.y),.1)*.35+p.x*.0)-.5)*2.);c+=vec3(.75,.74,.70)*F*(1.-ro)*(.55+.45*str)*ao;return c;}`;
  const head = `precision highp sampler2DArray;`;
  // wet ground: puddles by one fixed mask, a mirror picture of the world above it, ripples and rings of falling drops
  const WET = `uniform sampler2D mirT;uniform vec4 mirK;${FX.PUD}
  vec2 rings(vec2 p){vec2 s=vec2(0.);for(int k=0;k<2;k++){float f=k==0?1.7:2.9;vec2 q=p*f+float(k)*7.3,g=floor(q);float r=h2(g+float(k)*31.),t=fract(time*(.8+.5*r)+r*7.);vec2 c=vec2(h2(g+3.1),h2(g+5.7))*.4+.3,d=q-g-c;float l=length(d),e=l-t*.34;s+=d/max(l,.001)*sin(e*60.)*exp(-abs(e)*26.)*(1.-t)*(1.-t);}return s;}
  vec3 mir(vec2 off,float lod){return textureLod(mirT,clamp(gl_FragCoord.xy*mirK.zw+off,.002,.998),lod).rgb;}
  float mirAt(float y){return mirK.x*(1.-smoothstep(.10,.42,abs(y-mirK.y)));}
  void wetg(vec2 p,float y,vec3 n,float ds,float ht,inout vec3 alb,inout vec3 nn,inout float ro,out float pd,out float mk,out float film){float w=smoothstep(0.,.8,wet);pd=clamp(pud(p)*1.25-.25*ht*(1.-smoothstep(20.,60.,ds)),0.,1.)*smoothstep(.972,.992,n.y)*w;film=w*(1.-pd)*.6;
    alb*=1.-.46*w*(1.-.25*pd);ro=mix(ro,ro*.40+.08,w*.85);ro=mix(ro,.04,pd);float k=1.-smoothstep(18.,70.,ds);vec2 wv=(vec2(n2(p*4.6+time*.9),n2(p*4.6-time*1.1+9.))-.5)*.022+rings(p)*rain*.16*k;nn=normalize(mix(nn,n+vec3(wv.x,0.,wv.y),pd));mk=mirAt(y);evk=1.-mk*(pd+film);}
  vec3 wetm(vec3 nn,vec3 vd,float ds,float pd,float film){float nv=max(dot(nn,-vd),0.),F=min(1.,.045+.955*pow(1.-nv,4.1)+.20*pdh.w*pd);vec2 of=nn.xz*vec2(.55,.95)/(1.+ds*.05);return mir(of,.35)*F*pd+(film>.01?mir(of*.7,2.7)*F*film*.75:vec3(0.));}`;

  // ================= block style =================
  const V_VS = `layout(location=0) in uvec4 a;layout(location=1) in vec4 b;uniform mat4 vp;uniform vec3 org,cam;uniform float sc,wl,time;
  out vec3 wp,li;flat out int fc;flat out float ly;flat out float ind;flat out int gp;uniform float gset[12],wset[18];
  void main(){fc=int(a.w);ind=fc>63?1.:0.;fc&=63;vec3 l=vec3(a.xyz);if(fc>7){l.xz*=.125;fc-=8;}vec3 p=org+l*sc;ly=floor(b.x*255.+.5);gp=0;if(fc==2&&ind<.5)for(int i=0;i<12;i++)if(gset[i]==ly)gp=1;if(fc!=2&&fc!=3&&fc<6&&ind<.5)for(int i=0;i<18;i++)if(wset[i]==ly)gp=2;if(ly==wl){p.y=min(p.y,6.);if(fc==2)p.y=6.;}if(ly==wl)p.y-=.16+.04*sin(time*1.3+p.x*.7+p.z*.5);wp=p;li=b.yzw;gl_Position=vp*vec4(p-cam,1.);}`;
  const V_FS = `${head}precision highp usampler2D;in vec3 wp,li;flat in int fc,gp;uniform sampler2D mk;uniform vec4 bx;uniform usampler2D pnt;flat in float ly,ind;uniform sampler2DArray tex;uniform vec3 lampc;uniform float cut,wl,natl,lampl,open,glp,ceill;out vec4 o;${U}${H}${SKYV}${WET}
  float h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h3(vec3(i,1.)),b=h3(vec3(i+vec2(1,0),1.)),c=h3(vec3(i+vec2(0,1),1.)),d=h3(vec3(i+1.,1.));return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
  void main(){
    vec3 n=fc==0?vec3(1,0,0):fc==1?vec3(-1,0,0):fc==2?vec3(0,1,0):fc==3?vec3(0,-1,0):fc==4?vec3(0,0,1):fc==5?vec3(0,0,-1):vec3(0,1,0);
    vec2 uv=fc<2?vec2(wp.z*(fc==0?-1.:1.),-wp.y):fc<4?wp.xz:fc<6?vec2(wp.x*(fc==4?1.:-1.),-wp.y):vec2(wp.x,-wp.y);
    if(ly==wl){if(wp.y<6.1&&bx.z>0.&&textureLod(mk,(wp.xz-bx.xy)/bx.zw,0.).r>.5)discard;uv=uv*.5+vec2(time*.03,time*.02);}
    if(fc!=2&&fc!=3&&wp.y<2.06)discard;
    vec4 t=textureGrad(tex,vec3((floor(uv*16.)+.5)/16.,ly),dFdx(uv),dFdy(uv));vec3 v=wp-cam;float ds=length(v);
    bool isG=cut<.5&&t.a<.9&&ly!=wl&&fc!=2&&fc!=3;if(open>.5&&isG&&glp<.5)discard;if(glp>.5&&!isG)discard;
    if(cut>.5){if(t.a<.45)discard;t.a=1.;}
    vec3 cell=floor(wp-n*.01);float near=1.-smoothstep(60.,220.,ds);
    vec3 c=t.rgb*(1.+(h3(cell)-.5)*.13*near);
    float pk=0.;if(gp==1){vec2 px=max(fwidth(wp.x),fwidth(wp.z))*vec2(4.);float fd=clamp(1.7-px.x,0.,1.);if(fd>0.){ivec2 pc=ivec2(floor(wp.xz));ivec2 sb=ivec2(floor(fract(wp.xz)*4.));int i=sb.y*4+sb.x;uvec4 pv=texelFetch(pnt,pc%textureSize(pnt,0),0);uint by=i<4?pv.r:i<8?pv.g:i<12?pv.b:pv.a;uint k=(by>>uint((i&3)*2))&3u;if(k>0u){float nz=.92+.14*h3(vec3(floor(wp.xz*16.),3.));vec3 pcx=k==1u?vec3(.88,.88,.85):k==2u?vec3(.91,.68,.17):vec3(.70,.69,.655);c=mix(c,pcx*nz,fd*(k==3u?1.:.90));pk=1.;}}}
    if(ly<natl&&pk<.5)c*=mix(vec3(.88,.93,.84),vec3(1.10,1.05,1.04),vn(wp.xz*.045)*.6+vn(wp.xz*.21)*.4);
    c*=1.-.24*wet*(1.-ind)*(fc==2?1.:.4);float sx=mix(smoothstep(.30,.9,li.y)*.92,li.x,alg);
    float nd=fc==6?.8:max(dot(n,sund),0.)*1.36;
    float fa=fc==2?1.:fc==3?.8:fc<2?.90:.96;vec3 L;
    if(ind>.5){float ao=clamp(li.y*2.45,0.,1.);lin_=1.;L=vec3(.92,.89,.82)*fa*(.30+.70*ao)*.88+sunc*nd*li.x*.55;if(ly==ceill)L=vec3(1.25);}
    else{gt=smoothstep(0.,.06,li.z);L=sunc*nd*sx+amb*fa*li.y+lampc*li.z*night*1.25*(Ln>0?mix(.3,1.,smoothstep(30.,72.,ds)):1.)+vec3(.05);}
    L+=extra(v,n)+locd(v,n)*lgk;
    vec3 r=c*L;
    if(cut<.5&&t.a<.9&&ly!=wl){float g=1.-t.a;vec3 vd=v/ds,rf=reflect(vd,n);float fr=.12+.55*pow(1.-abs(dot(vd,n)),3.);vec3 sk=skyc(vec3(rf.x,abs(rf.y),rf.z))*(.45+.55*li.y);
      if(glp>.5){o=vec4(mix(t.rgb*.5*(amb+sunc*.3),sk,.6),(ind>.5?.10:.22)+fr*.5);return;}
      r=mix(r,sk,fr*g);float on=step(.52,h3(vec3(floor(cell.x/2.),floor(cell.y/3.),floor(cell.z/2.))+7.));r=mix(r,vec3(1.,.80,.50)*(.72+.28*t.g*2.),on*g*smoothstep(.25,.95,night)*.92);}
    if(ly==lampl)r=mix(c*(L+.2),vec3(1.,.90,.64)*(.55+.5*t.r),smoothstep(.1,.7,night));
    if(gp==2){float q=floor(fc<2?wp.z:wp.x),yy=wp.y-9.,f3=floor(yy/3.),cy=floor(yy)-f3*3.,cx=mod(q,4.),uq=fract(fc<2?wp.z:wp.x),vq=fract(wp.y);float m=step(.5,cy)*step(cy,1.5)*step(.5,cx)*step(cx,2.5);float fr_=(cx<1.5?step(uq,.10):step(.90,uq))+step(vq,.10)+step(.90,vq)+step(.94,cx<1.5?uq:1.-uq);float hw=h3(vec3(floor(q/4.),f3,fc<2?floor(wp.x+.5):floor(wp.z+.5)));m*=step(.08,hw)*step(1.,f3+1.);float near2=1.-smoothstep(420.,900.,ds);vec3 vd=v/ds,rf=reflect(vd,n);vec3 gwn=mix(vec3(.13,.17,.20)*(amb+sunc*.35),skyc(vec3(rf.x,abs(rf.y),rf.z)),.18+.5*pow(1.-abs(dot(vd,n)),3.));gwn=mix(gwn,vec3(1.,.80,.50)*(.7+.3*hw),step(.55,hw)*smoothstep(.25,.95,night)*.92);vec3 wn=mix(gwn,r*.80,min(fr_,1.)*near2);r=mix(mix(r,r*.86+vec3(1.,.8,.5)*.10*night,.8),mix(r,wn,m),near2);}
    float al=1.;
    if(ly==wl){vec3 vd=v/ds;vec3 w=normalize(vec3(sin(wp.x*1.7+time)*.03+sin(wp.z*.9-time*.7)*.03,1.,cos(wp.z*1.9+time*.8)*.03));vec3 rf=reflect(vd,w);float fr=.10+.80*pow(1.-max(dot(-vd,w),0.),4.);vec3 sk=skyc(vec3(rf.x,abs(rf.y),rf.z));float mk=mirAt(wp.y+.16);if(rain>0.)w.xz+=rings(floor(wp.xz*8.)/8.)*.12*rain;if(mk>0.)sk=mix(sk,mir(w.xz*vec2(.5,1.1)/(1.+ds*.015),.8),mk);r=mix(r*.85,sk,fr);al=mix(.80,.97,fr);}
    if(wet>.002&&fc==2&&ind<.5&&(gp==1||pk>.5)){vec2 q=(floor(wp.xz*8.)+.5)/8.;float pd=smoothstep(.3,.7,pud(q))*smoothstep(0.,.8,wet),mk=mirAt(wp.y);vec2 wv=(vec2(vn(q*3.+time*.8),vn(q*3.-time*.9+9.))-.5)*.02+rings(q)*.14*rain;vec3 vd=v/ds,rf=reflect(vd,normalize(vec3(wv.x,1.,wv.y)));float fr=.10+.86*pow(1.-max(-vd.y,0.),3.6)+.18*pdh.w;vec3 sk=skyc(vec3(rf.x,abs(rf.y),rf.z))*(.4+.6*li.y);sk=mix(sk,mir(wv*vec2(.6,1.)/(1.+ds*.04),.4),mk);r=mix(r,sk,fr*pd);r=mix(r,mk>0.?mir(vec2(0.),3.5):sk,fr*.25*(1.-pd)*wet);}
    if(fc==2&&wp.y<2.06&&ind<.5)r=vec3(.15,.37,.46)*(sunc*.75+amb);
    float f=(1.-exp(-pow(ds*fog,1.7)))*fmx;o=vec4(mix(r,mix(hor,zen,.06),f),al);
  }`;
  const SKY_VS = `out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,.99999,1.);}`;
  const V_SKY = `in vec2 q;uniform vec3 rx,ry,rz;out vec4 o;${U}${H}${SKYV}float ld(vec2 p){return 0.;}float rdg(vec3 d){float a=atan(d.x,-d.z);float k=smoothstep(.55,1.0,a)*(1.-smoothstep(1.9,2.5,a));return k*(.020+.016*sin(a*5.+1.)+.012*sin(a*11.+.6)+.006*sin(a*27.)+.004*sin(a*61.+2.));}
  void main(){vec3 d=normalize(rz+rx*q.x+ry*q.y);vec3 c=skyc(vec3(d.x,max(d.y,0.),d.z));
    float s=dot(d,sund);if(s>.9992&&night<.8&&ovc<.5)c=vec3(1.,.97,.86);
    if(night>.6&&d.y>0.&&ovc<.5){vec3 g=floor(d*160.);float st=step(.9965,h2(g.xy+g.z*17.));c+=st*(night-.5)*1.5*smoothstep(0.,.25,d.y);}
    if(d.y>.02&&cam.y<185.){vec2 p=cam.xz+d.xz/d.y*(190.-cam.y)+vec2(time*1.6,0.);float l=length(d.xz/d.y)*(190.-cam.y);vec2 g=floor(p/14.);float k=n2(g*.16)*.65+n2(g*.43+9.)*.35;float a=step(.60-ovc*.28,k)*(1.-smoothstep(900.,2600.,l));vec3 cc=mix(vec3(1.),hor,.25+ovc*.5)*(1.-night*.78);c=mix(c,cc,a*.82);}
    float rg=rdg(d);if(d.y>=0.&&d.y<rg)c=mix(mix(vec3(.24,.38,.25),vec3(.30,.44,.30),step(.5,fract(d.y*60.)))*(sunc*.8+amb),mix(hor,zen,.06),.62);
    if(d.y<0.){float y=max(cam.y-5.84,.3),l=y/max(-d.y,.0005);float f=1.-exp(-pow(l/2900.,1.7));vec2 p=cam.xz+d.xz/max(-d.y,.0005)*y;float k=n2(floor(p/40.)*.7);vec3 sea=mix(vec3(.17,.40,.50),vec3(.20,.45,.54),n2(floor(p/6.)))*(sunc*.75+amb);float fr=.10+.80*pow(1.+d.y,4.);sea=mix(sea*.85,skyc(vec3(d.x,-d.y,d.z)),fr);vec3 ln=mix(vec3(.20,.36,.17),vec3(.27,.42,.20),k)*(sunc+amb);c=mix(mix(sea,ln,ld(p)),mix(hor,zen,.06),f);c=mix(vec3(.36,.35,.33)*(sunc*.6+amb),c,smoothstep(70.,260.,l));}
    if(d.y>=0.)c=mix(c,mix(hor,zen,.06),mst*exp(-d.y*mix(5.,1.6,mst)));o=vec4(c,1.);}`;

  // ================= realistic style =================
  const R_VS = `layout(location=0) in ivec4 a;layout(location=1) in vec4 b;layout(location=2) in ivec4 c;uniform mat4 vp;uniform vec3 org,cam;
  out vec3 wp,li,nr;flat out int fid,bid,fl;
  void main(){vec3 p=org+vec3(a.xyz)/vec3(256.,160.,256.)-cam;fl=c.w;fid=int(a.w&65535)|(fl&4)<<14;bid=int(b.x*255.+.5);li=b.yzw;nr=vec3(c.xyz)/127.;wp=p;gl_Position=vp*vec4(p,1.);}`;
  const MATS = `uniform sampler2DArray tA,tN;uniform sampler2D lut;
  void smp(vec2 uv,int id,out vec3 alb,out vec3 tn,out float ro,out float me,out float ht){vec4 m=texelFetch(lut,ivec2(id,0),0),k=texelFetch(lut,ivec2(id,1),0);float l=floor(m.x*255.+.5),s=max(m.y*255./16.,.1);vec4 A=texture(tA,vec3(uv/s,l)),N=texture(tN,vec3(uv/s,l));vec3 c=A.rgb*A.rgb*1.25;alb=pow(k.rgb,vec3(2.2))*c*1.18;tn=vec3(N.xy*2.-1.,0.);ro=clamp(m.z*(.6+.8*N.z),.05,1.);me=m.w;ht=N.w;}`;
  const R_FS = `${head}in vec3 wp,li,nr;flat in int fid,bid,fl;uniform sampler2D fac;uniform float open,glp,cut;out vec4 o;${U}${H}${REAL}${MATS}
  vec3 room(vec2 p,vec3 V,float w,float h,float sd){float dp=5.2;float tx=(V.x>0.?w-p.x:-p.x)/(abs(V.x)<.001?.001:V.x),ty=(V.y>0.?h-p.y:-p.y)/(abs(V.y)<.001?.001:V.y),tz=dp/max(V.z,.02);float t=min(tx,min(ty,tz));vec3 q=vec3(p,0.)+V*t;float lum=exp(-q.z*.22);
    vec3 c;if(t==tz){c=vec3(.52,.49,.43);float dr=step(abs(q.x-w*.72),.45)*step(q.y,2.1);c=mix(c,vec3(.22,.14,.09),dr);float bd=step(abs(q.x-w*.32),w*.22)*step(abs(q.y-1.5),.5);c=mix(c,vec3(.10,.17,.14),bd*step(.5,sd));}
    else if(t==ty){c=V.y<0.?vec3(.30,.28,.25):vec3(.72);if(V.y>0.){float ls=step(abs(fract(q.z*.5)-.5),.09)*step(abs(q.x-w*.5),w*.3);c+=ls*(vec3(.8)+vec3(2.6,2.3,1.8)*night);}}
    else{c=vec3(.58,.55,.48);float sh=step(.25,fract(q.y*2.6))*step(q.z,3.5)*step(.6,fract(sd*7.));c*=1.-.35*sh;}
    float ds=step(q.y,.75)*step(.35,fract(q.z*.7))*step(.3,fract(q.x*.8))*step(.03,q.x)*step(q.x,w-.03);c*=1.-.4*ds*step(q.y,h*.5);
    float on=step(.55,fract(sd*13.7));vec3 L=(amb*.55+sunc*.10)*lum*(1.-night*.6)+vec3(1.35,1.12,.78)*on*night*1.7+vec3(.20)*on*(1.-night);return c*L;}
  void main(){
    float ds=length(wp);vec3 vd=wp/ds,W=wp+cam,n=normalize(nr);bool ind=(fl&1)==1,inn=(fl&2)==2;if(W.y<2.06&&abs(n.y)<.5)discard;
    vec2 uv;vec3 T,Bt=vec3(0,1,0);if(abs(n.y)>.6){uv=W.xz;T=vec3(1,0,0);Bt=vec3(0,0,1);}else if(abs(n.x)>abs(n.z)){uv=vec2(W.z,W.y);T=vec3(0,0,1);}else{uv=vec2(W.x,W.y);T=vec3(1,0,0);}
    int id=bid;float rv=1.,nmk=1.;float cls=texelFetch(lut,ivec2(bid,1),0).a;
    if(cut>.5){float y=li.z,u=abs(n.x)>.5?W.z:W.x;float bar=step(abs(fract(u*7.)-.5),.10)+step(.955,y)+step(abs(y-.10),.03)+step(abs(fract(u*.5)-.5),.016);if(ds>45.)bar=step(.35-.0*u,.5+.5*step(.95,y));if(bar<.5)discard;vec3 a=vec3(.42,.44,.45);vec3 nn=normalize(vec3(n.x,.5,n.z));float s=shadow(wp,nn,li.x);o=vec4(outc(fogR(lit(wp,a,nn,vd,.42,1.,s,li.y,li.z),wp,ds)),1.);return;}
    bool glass=false;vec3 gc=vec3(0.);float sk=li.y,tq=li.y;float stain=0.,hq=-1.;bool shut=false;
    if(fid>0){
      int fi=fid-1;ivec2 b=ivec2((fi&63)*6,fi>>6);vec4 f0=texelFetch(fac,b,0),f1=texelFetch(fac,b+ivec2(1,0),0),f2=texelFetch(fac,b+ivec2(2,0),0),f3=texelFetch(fac,b+ivec2(3,0),0),f4=texelFetch(fac,b+ivec2(4,0),0);
      vec2 dr=f0.zw;float u=dot(W.xz-f0.xy,dr),y=W.y-f1.y,L=f1.x,h=f1.z;int ty=int(f1.w+.5);float per=f3.x,ww=f3.y,fh=f3.z,wy0=f3.w,wy1=f4.x,bh=f4.y,sk_=f4.z,sd=f4.w;bool town=f2.w>1.5&&f2.w<3.5||f2.w>4.5,rm=f2.w>.5&&f2.w<1.5||f2.w>2.5;
      uv=vec2(u,W.y);T=vec3(dr.x,0.,dr.y);id=int((y<bh?f2.z:f2.x)+.5);
      vec3 V=vec3(dot(vd,T),vd.y,-dot(vd,n));V.z=max(V.z,.02);V.xy+=vec2(lessThan(abs(V.xy),vec2(1e-3)))*2e-3;
      if(ty>0&&ty!=6){
        float nw=max(floor((L-2.*sk_)/per+.001),1.),of=(L-nw*per)*.5,q=u-of,k=clamp(floor(q/per),0.,nw-1.),lu=q-(k+.5)*per,fl_=floor(y/fh),lyy=y-fl_*fh;hq=lyy;if(f2.w>3.5&&fl_>.5)rm=false; /* a shop fills the ground floor only */
        float hw=min(ww,per-.12)*.5,cy=(wy0+wy1)*.5,hh=(wy1-wy0)*.5;float dep=ty==3?1.5:ty==2||ty==5?.05:.17;
        if(town&&fl_<.5){hw=per*.44;cy=1.32;hh=1.30;dep=.25;shut=h2(vec2(k,sd*91.))<.5;}
        vec2 p=vec2(lu,lyy-cy),hs=vec2(hw,hh);bool in_=abs(p.x)<hw&&abs(p.y)<hh&&u>of&&u<L-of&&fl_*fh+cy+hh<h-.35&&(!inn||lyy<fh-1.);
        float rw=ty==3?per*2.:per;float wsd=h2(vec2(k+fl_*17.,sd*157.+floor(L)));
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
                else{vec2 rp=vec2(mod(q,rw),lyy)+V.xy/V.z*dep;rp=clamp(rp,vec2(.02),vec2(rw-.02,fh-1.05+.9));gc=room(rp,normalize(V),rw,fh-.55,h2(vec2(floor(q/rw)+fl_*31.,sd*77.)));
                  float cu=h2(vec2(k*3.+fl_*7.,sd*13.));if(cu>.72&&ty==1){float cv=smoothstep(.02,.0,g.y-hh+2.*hh*(cu-.72)*3.);gc=mix(gc,vec3(.62,.60,.54)*(.85+.15*sin(g.x*38.))*(amb*.7+sunc*.25*li.x+vec3(.5,.4,.25)*night*step(.5,wsd)),1.-cv);}}}
            }}
        } else {float un=smoothstep(hw+.05,hw-.25,abs(p.x))*smoothstep(-hh-1.6,-hh,p.y)*step(p.y,-hh);stain=un*fb(vec2(u*5.,W.y*.35))*.9*step(.5,float(ty==1));if(abs(p.x)<hw+.10&&p.y<-hh&&p.y>-hh-.10&&ty==1&&!inn&&fl_*fh+cy+hh<h-.35){n=normalize(n+vec3(0.,.7,0.));rv=1.08;}}
        if(ty!=2&&ty!=5&&!inn){float sl=min(lyy,fh-lyy);if(sl<.02&&y>.1)rv*=.72;}
      }
      if(ty==6){float by=fract(y/3.);if(by<.06)rv*=.55;}
      // a large plain wall is a shed: columns, a plinth, high windows, roller doors and downpipes instead of a blank face
      if(ty==0&&!inn&&!ind&&h>3.6&&h<19.&&L>6.5&&W.y+0.>7.5&&!(W.x<2330.&&W.z>6130.&&W.z<8110.)){
        float nb=max(floor(L/6.2+.5),1.),bw=L/nb,k=clamp(floor(u/bw),0.,nb-1.),lu=u-(k+.5)*bw,ed=bw*.5-abs(lu),r0=h2(vec2(k+3.,sd*61.)),r1=h2(vec2(floor(L*7.),sd*29.));bool col=ed<.20,tall=h>5.6;vec2 g=vec2(1e3);float gw=0.,gh=0.,dp=.12;int wt=0;
        if(!col){if(r0<(tall?.34:.22)&&y<(tall?3.7:2.6)){gw=min(bw*.38,tall?2.1:1.4);gh=(tall?3.5:2.45)*.5;g=vec2(lu,y-gh);wt=1;dp=.22;}
          else if(tall&&y>h-2.7){gw=bw*.5-.55;gh=.55;g=vec2(lu,y-(h-2.0));wt=2;}
          else if(r0>.45&&y<3.2&&y>.8){gw=min(bw*.26,1.3);gh=.55;g=vec2(lu,y-1.9);wt=2;}}
        vec2 hs=vec2(gw,gh);
        if(wt>0&&abs(g.x)<gw&&abs(g.y)<gh){vec2 q=g+V.xy/V.z*dp;vec2 e=hs-abs(q);if(min(e.x,e.y)<0.){vec2 tt=(sign(V.xy)*hs-g)/(V.xy/V.z+sign(V.xy)*1e-4);n=tt.x<tt.y?-sign(V.x)*T:vec3(0.,-sign(V.y),0.);rv=.6;sk*=.7;T=tt.x<tt.y?vec3(0.):T;}
          else if(wt==1){float s=sin(q.y*38.)*(1.-smoothstep(30.,80.,ds));id=-3;gc=mix(mix(vec3(.46,.50,.53),vec3(.24,.36,.46),step(.5,r1)),vec3(.30,.40,.33),step(.78,r1))*(.80+.16*s)*(.82+.3*fb(vec2(q.x*2.,q.y*.5)+k));if(min(e.x,e.y)<.07)gc=vec3(.20);if(abs(e.y-.16+step(0.,q.y)*99.)<.04)gc=vec3(.62,.50,.08);sk*=.85;}
          else{float mu=min(min(e.x,e.y),min(abs(mod(q.x+gw,gw*.5)-.0),abs(q.y)*1.+.0));if(mu<.035+.0006*ds)id=-2;else{glass=true;float lt=step(.62,h2(vec2(k,sd*17.)))*night;gc=mix(vec3(.045,.055,.058),vec3(.11,.12,.115),n2(vec2(u*.8,y*1.7)))*(amb+vec3(.25))+vec3(1.1,.9,.6)*lt*.7;}}}
        else if(wt>0&&abs(g.x)<gw+.14&&abs(g.y)<gh+.14){rv=1.07;stain*=.5;}
        if(wt!=1&&wt!=2||abs(g.x)>gw||abs(g.y)>gh){if(col){rv=1.08;n=normalize(n+T*smoothstep(.05,.20,bw*.5-ed<0.?0.:.20-ed)*0.);}else if(ed<.28)rv=.70;if(y<.55)rv*=.80;else if(y<.60)rv*=.62;if(h-y<.30)rv*=1.05;else if(h-y<.36)rv*=.66;if(wt==2&&g.y<-gh)stain=max(stain,smoothstep(1.6,0.,-g.y-gh)*step(abs(g.x),gw)*fb(vec2(u*5.,W.y*.35)));
          float pu=bw*.5-abs(lu)-.46;if(mod(k+step(0.,lu),3.)<.5&&abs(pu)<.065){id=-3;gc=vec3(.34,.35,.34)*(.7+.5*smoothstep(-.065,.065,pu*sign(lu)));if(fract(y/2.4)<.03)gc*=.6;}else if(mod(k+step(0.,lu),3.)<.5&&abs(pu)<.11)rv*=.72;}
      }
      if(!inn){float top=smoothstep(1.2,0.,h-y);stain=max(stain,top*fb(vec2(u*2.2,W.y*.25))*.8);float g0=smoothstep(1.1,0.,y);stain=max(stain,g0*(.25+.5*n2(vec2(u*1.7,W.y*3.))));}
      if(inn&&(id>=0||shut)){id=-1;shut=false;}
    } else if(ind&&n.y<-.5&&cls<.9){id=CEILID;} else if(cls>.4&&cls<.6){ // free-standing glazing
      vec2 g=abs(fract(uv*vec2(.5,.66))-.5);if(max(g.x,g.y)>.475)id=-2;else{glass=true;gc=vec3(.03,.05,.055)*(amb*2.+vec3(.3));if(open>.5&&ind&&glp<.5)discard;if(open>.5&&!ind&&glp<.5&&bid==-9)discard;}
    }
    bool dado=bid==WMINT||bid==WSAND||bid==WBLUE;if(ind&&dado&&!glass&&abs(n.y)<.5&&(fid==0||id==-1)){if(hq<0.)hq=tq*(abs(dFdx(W.y))+abs(dFdy(W.y)))/max(abs(dFdx(tq))+abs(dFdy(tq)),1e-5);id=hq<1.02?bid:-1;if(abs(hq-1.04)<.035)rv*=.62;if(hq<.09){id=-3;gc=vec3(.42,.40,.37);}}
    if(glp>.5){if(!glass)discard;float nv=abs(dot(n,vd));float fr=.05+.85*pow(1.-nv,4.);vec3 r=reflect(vd,n);vec3 c=skyR(vec3(r.x,abs(r.y),r.z));if(ind)c=vec3(.5,.48,.44)*.5;float s=ind?0.:shadow(wp,n,li.x);c+=sunc*pow(max(dot(r,sund),0.),600.)*8.*s*(1.-ovc);o=vec4(outc(fogR(mix(vec3(.05,.10,.10)*amb,c,.8),wp,ds)),ind?.05+fr*.25:.14+fr*.8);return;}
    vec3 c;
    if(glass){float nv=max(dot(n,-vd),0.);float fr=.05+.9*pow(1.-nv,5.);vec2 wb=vec2(n2(uv*.7),n2(uv*.7+9.))-.5;vec3 r=reflect(vd,normalize(n+T*wb.x*.02+Bt*wb.y*.02));float s=shadow(wp,n,li.x);c=gc*vec3(.80,.88,.86)*(1.-fr)+skyR(vec3(r.x,abs(r.y),r.z))*(fr+.06)*(.35+.65*sk);c+=sunc*pow(max(dot(r,sund),0.),900.)*14.*s*(1.-ovc);{vec3 ls;lin_=ind?1.:0.;gt=smoothstep(0.,.06,li.z);loc(wp,n,vd,.10,ls);c+=ls*.05;}}
    else{vec3 alb,tn=vec3(0.);float ro=.6,me=0.,ht;
      if(id==-3){alb=lin(gc);ro=.5;}
      else if(id==-2){alb=vec3(.60,.61,.61);ro=.38;me=1.;}
      else if(id==-1){smp(uv,${'WALLIN'},alb,tn,ro,me,ht);}
      else smp(uv,id,alb,tn,ro,me,ht);
      tn*=nmk*(1.-smoothstep(40.,140.,ds));vec3 nn=normalize(n+T*tn.x+Bt*tn.y);
      if(!ind){float mv=fb(uv*vec2(.11,.17)+7.);alb*=.86+.28*mv;alb*=mix(vec3(1.),vec3(.50,.47,.42),clamp(stain,0.,1.)*.62);alb*=1.-.30*wet;ro=mix(ro,ro*.45,wet*step(.5,n.y+.3));}
      alb*=min(rv,1.05);
      if(cls>.9&&ind&&fid==0&&n.y<-.5){vec2 q=abs(fract(uv)-.5);float p=step(q.x,.44)*step(q.y,.17);c=mix(litIn(wp,alb,nn,vd,ro,me,0.,tq),vec3(2.4,2.35,2.2),p);}
      else if(ind){float ao=n.y>.5||n.y<-.5?tq:mix(.55,1.,smoothstep(0.,.22,tq))*mix(.72,1.,smoothstep(1.,.82,tq));c=litIn(wp,alb,nn,vd,ro,me,li.x,ao);if(n.y>-.5&&abs(n.y)<.5&&fid==0){}}
      else{float s=shadow(wp,n,li.x);if(fid==0)s*=smoothstep(.0,.04,li.x);c=lit(wp,alb,nn,vd,ro,me,s*min(rv,1.),sk*mix(1.,.55+.45*ht*1.6,.5),li.z);}
    }
    o=vec4(outc(ind?c:fogR(c,wp,ds)),1.);
  }`;
  const G_FS = `${head}precision highp usampler2D;in vec3 wp,li,nr;flat in int fid,bid,fl;uniform usampler2D idm;uniform sampler2D lgt,mac,hgt,sdf;uniform float litR;out vec4 o;${U}${H}${REAL}${MATS}${WET}
  uniform ivec4 spc,hrd; // grass-like ids for macro variation; paved ids
  bool hd(int i){return i==CONCID||i==hrd.x||i==hrd.y||i==hrd.z||i==hrd.w;}
  // the decks of the offshore base: welded plates with a rough grey-green coat, rust along the seams, lashing points
  bool dkb(vec2 p){return p.x<2330.&&p.y>6130.&&p.y<8110.;}
  void deck(vec2 p,int A,inout vec3 a,inout vec3 tn,inout float ro,inout float me){vec2 g=vec2(p.x/9.6,p.y/2.4);g.x+=.5*step(.5,fract(floor(g.y)*.5));vec2 c=floor(g),q=abs(fract(g)-.5);float e=min((.5-q.x)*9.6,(.5-q.y)*2.4),sm=smoothstep(.05,.015,e),n1=n2(p*.9),n3=n2(p*23.);
    a=mix(vec3(.056,.066,.070),vec3(.076,.086,.089),h2(c+3.))*(.86+.18*n1+.16*n3);if(A==QUAYID)a=mix(a,vec3(.088,.086,.080),.5);float ru=smoothstep(.62,.95,n2(p*.35+7.))*(.35+.65*n2(p*vec2(6.,5.)));ru=max(ru*.6,smoothstep(.22,.0,e)*smoothstep(.45,.9,n2(p*.6+31.))*.8);a=mix(a,vec3(.105,.054,.028),ru*.55);a*=1.-.35*sm;
    vec2 t=mod(p,6.)-3.;float r=length(t),th=atan(t.y,t.x);a=mix(a,vec3(.055),smoothstep(.20,.17,r)*.9);a=mix(a,vec3(.22,.23,.22),smoothstep(.028,.0,abs(r-.155))*.8);float tk=smoothstep(.60,.72,n2(p*vec2(.11,.37)+3.))*.16;a*=1.-tk;ro=mix(.72,.52,n1)*(1.-.18*sm);me=0.;tn=vec3((n2(p*31.)-.5)*.22,0.,(n2(p*31.+9.)-.5)*.22);tn.y=tn.z;}

  void main(){if(wp.y+cam.y<2.06){float dq=length(wp);o=vec4(outc(fogR(vec3(.030,.070,.068)*(amb+sunc*.5)*1.5,wp,dq)),1.);return;}
    float ds=length(wp);vec3 vd=wp/ds,W=wp+cam;vec2 p=W.xz;ivec2 sz=textureSize(idm,0);vec2 gs=vec2(sz);vec4 l=texture(lgt,p/gs);ivec2 hc=ivec2(floor(p));bool ind=texelFetch(lgt,hc%sz,0).a>.5;if(!ind){const float e_=.62;for(int k=0;k<4&&!ind;k++){vec2 o_=k==0?vec2(e_,0):k==1?vec2(-e_,0):k==2?vec2(0,e_):vec2(0,-e_);ivec2 q_=ivec2(floor(p+o_))%sz;ind=texelFetch(lgt,q_,0).a>.5&&texelFetch(idm,q_,0).r==texelFetch(idm,hc%sz,0).r;}}
    float e=1.;vec2 hu=1./vec2(textureSize(hgt,0));vec2 hp=(p+.5)*hu;float hx=texture(hgt,hp+vec2(e*hu.x,0.)).r-texture(hgt,hp-vec2(e*hu.x,0.)).r,hz=texture(hgt,hp+vec2(0.,e*hu.y)).r-texture(hgt,hp-vec2(0.,e*hu.y)).r;vec3 n=normalize(vec3(-hx,2.*e,-hz));if(ind)n=vec3(0,1,0);
    vec3 alb;float ro=.9,me=0.,ht=.5;vec3 tn=vec3(0.);float far=smoothstep(110.,190.,ds);
    vec3 mc=pow(texture(mac,p/gs).rgb,vec3(2.2));
    if(far<1.){
      vec2 wq=ind?p:p+(vec2(n2(p*1.3),n2(p*1.3+19.))-.5)*.16;ivec2 c=ivec2(floor(wq));vec2 f=fract(wq);vec3 wx=vec3(.5*(1.-f.x)*(1.-f.x),.75-(f.x-.5)*(f.x-.5),.5*f.x*f.x),wz=vec3(.5*(1.-f.y)*(1.-f.y),.75-(f.y-.5)*(f.y-.5),.5*f.y*f.y);
      int ids[9];float ws[9];int k=0;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ids[k]=int(texelFetch(idm,(c+ivec2(i,j))%sz,0).r);ws[k]=wx[i+1]*wz[j+1];k++;}
      int A=ids[4],B=-1;float wa=0.,wb=0.;if(ind){B=-1;wa=1.;}else{float bw=0.;for(int i=0;i<9;i++){float s=0.;for(int j=0;j<9;j++)if(ids[j]==ids[i])s+=ws[j];if(s>bw){bw=s;A=ids[i];}}wa=bw;for(int i=0;i<9;i++)if(ids[i]!=A){float s=0.;for(int j=0;j<9;j++)if(ids[j]==ids[i])s+=ws[j];if(s>wb){wb=s;B=ids[i];}}}
      float wd=wa-wb;if(B>=0){vec2 sd=(texture(sdf,p/gs).rg-.50196)*5.3125;bool ra=A==spc.x,rb=B==spc.x;if(ra!=rb&&abs(sd.x)<1.7){float t=ra?sd.x:-sd.x;if(t<0.){int q=A;A=B;B=q;t=-t;}wd=t*.8;}else if(!ra&&!rb&&abs(sd.y)<1.4&&hd(A)!=hd(B)){float t=hd(A)?sd.y:-sd.y;if(t<0.){int q=A;A=B;B=q;t=-t;}wd=t*.8;}}
      smp(p,A,alb,tn,ro,me,ht);if(!ind&&(A==spc.y||A==spc.z||A==spc.w)){vec3 a3,t3;float r3,m3,h3_;smp(mat2(.8,-.6,.6,.8)*p*.37+3.7,A,a3,t3,r3,m3,h3_);float mxx=smoothstep(.35,.65,fb(p*.7));alb=mix(alb,a3,mxx);tn=mix(tn,t3*.6,mxx);ht=mix(ht,h3_,mxx);}
      if(B>=0&&wd<.22){vec3 a2,t2;float r2,m2,h_;smp(p,B,a2,t2,r2,m2,h_);float t=smoothstep(-.16,.16,wd+(ht-h_)*.12);alb=mix(a2,alb,t);tn=mix(t2,tn,t);ro=mix(r2,ro,t);
      }
      if(!ind&&(A==CONCID||A==QUAYID)&&dkb(p)){vec3 a0=alb;float w_=wd<.22&&B>=0&&B!=CONCID&&B!=QUAYID?smoothstep(-.16,.16,wd):1.;deck(p,A,alb,tn,ro,me);alb=mix(a0,alb,w_);}
      if(A==hrd.z&&!ind&&dkb(p)){ // the parade ground of the base: dark slabs, white marks for the ranks, a compass rose in the middle
        vec2 c=p-vec2(816.,6620.),ac=abs(c);alb*=vec3(.20,.24,.275);vec2 g=abs(fract(c/vec2(8.,8.)+.5)-.5)*8.;float ln=step(max(g.x,g.y),.55)*step(min(g.x,g.y),.06)*step(max(ac.x-98.,ac.y-54.),0.)*step(26.,length(c));ln=max(ln,step(abs(max(ac.x-106.,ac.y-62.)),.14));
        float r=length(c),th=atan(c.y,c.x),s4=abs(fract(th/1.5708+.5)-.5)*1.5708,s8=abs(fract(th/1.5708)-.5)*1.5708;float st=max(step(r*(cos(s4)+sin(s4)*3.1),17.),step(r*(cos(s8)+sin(s8)*2.6),11.5));vec3 pc=mix(vec3(.10,.17,.27),vec3(.55,.53,.47),st);float hf=step(0.,sin(th*8.))*st;pc*=1.-.35*hf;float em=step(r,20.);float rg=step(abs(r-20.),.45)+step(abs(r-18.4),.16);float wr=.72+.28*n2(p*2.3);
        alb=mix(alb,pc*wr,em*.92);alb=mix(alb,vec3(.52,.40,.16)*wr,min(rg,1.)*.9);alb=mix(alb,vec3(.50)*wr,ln*.85*(1.-em));}
      if(A==spc.x&&!ind){float ed=(texture(sdf,p/gs).r-.50196)*5.3125;
        alb*=.90+.13*fb(p*.052+17.)+.10*n2(p*.9+3.);
        vec2 g=floor(p/29.),q=p-(g+.5)*29.-(vec2(h2(g),h2(g+3.7))-.5)*20.;float r=length(q);if(ed>1.05&&r<.6&&h2(g+9.)>.35){float mh=smoothstep(.345,.33,r),rg=smoothstep(.43,.42,r)*(1.-mh);float pn=step(.42,fract((q.x+q.y)*8.))*step(.42,fract((q.x-q.y)*8.));alb=mix(alb,vec3(.075,.073,.070)*(.75+.7*pn),mh);alb=mix(alb,vec3(.20,.195,.185),rg);ro=mix(ro,.5,mh);tn*=1.-max(mh,rg);}
        {float tk=exp(-pow((ed-1.05)/.26,2.))+exp(-pow((ed-2.15)/.20,2.));tk*=.55+.45*n2(p*vec2(.23,.19)+5.);alb*=1.-.07*tk;ro=mix(ro,ro*.86,tk);tn*=1.-.30*tk;} // polished by tyres
        {vec2 c=floor(p/13.),q=p-(c+.5)*13.;float r=h2(c+41.);if(r>.62&&ed>.6){float an=floor(h2(c+7.)*4.)*.7854;q=mat2(cos(an),-sin(an),sin(an),cos(an))*q;vec2 hs=vec2(.7+1.6*h2(c+3.),.45+.7*h2(c+5.));vec2 e=abs(q-(vec2(h2(c+1.),h2(c+2.))-.5)*5.)-hs;float d=max(e.x,e.y);float in_=smoothstep(.02,-.02,d);alb=mix(alb,alb*(.66+.22*r),in_);alb*=1.-.45*smoothstep(.05,.0,abs(d));}} // trenches filled again
        {vec2 c=floor(p/7.),q=p-(c+.25+.5*vec2(h2(c+11.),h2(c+12.)))*7.;float r=length(q*vec2(1.,1.3))+.25*(n2(p*4.)-.5);float o_=smoothstep(.36,.10,r)*step(.72,h2(c+13.));alb*=1.-.55*o_;ro=mix(ro,.34,o_*.8);}} // oil under parked engines
      if(!ind&&hd(A)&&!dkb(p)){float l1=abs(n2(p*.21+vec2(n2(p*.07)*3.,0.)+60.)-.5),l2=abs(n2(p*.17+vec2(0.,n2(p*.05)*4.)+90.)-.5);float sk=(smoothstep(.016,.004,l1)+smoothstep(.013,.003,l2))*smoothstep(.45,.75,n2(p*.045+20.))*(.35+.65*n2(p*vec2(9.,9.)));alb*=1.-.34*min(sk,1.);float st=smoothstep(.52,.95,fb(p*.33+44.));alb*=1.-.13*st;ro=mix(ro,ro*.86,st);} // rubber of turning forklifts and lorries, old stains
      if(!ind){float m1=fb(p*.045),m2=fb(p*.31+3.);alb*=.86+.20*m1+.12*m2;if(A==spc.y)alb*=mix(vec3(1.),vec3(1.12,1.0,.74),smoothstep(.45,.75,m1)*.8);}
      alb=mix(alb,mc*1.02,far);
    }else alb=mc;
    if(far>0.&&!ind&&dkb(p)){int A=int(texelFetch(idm,hc%sz,0).r);if(A==CONCID||A==QUAYID)alb=mix(alb,vec3(.066,.076,.079)*(.9+.2*n2(p*.09)),far);else if(A==hrd.z)alb=mix(alb,length(p-vec2(816.,6620.))<20.?vec3(.26,.28,.30):vec3(.105,.122,.135),far);}
    tn*=1.-smoothstep(25.,90.,ds);vec3 nn=normalize(n+vec3(tn.x,0.,tn.y));vec3 c;
    if(ind)c=litIn(wp,alb,nn,vd,ro,me,l.r*.0,.96);
    else{float s=shadow(wp,n,smoothstep(.25,.75,l.r));float pd=0.,mk=0.,film=0.;if(wet>.002){wetg(p,W.y,n,ds,ht,alb,nn,ro,pd,mk,film);}
      c=lit(wp,alb,nn,vd,ro,me,s,l.g*mix(1.,.45+.9*ht,.6*(1.-far)*(1.-pd)),l.b);if(mk>0.)c+=wetm(nn,vd,ds,pd,film)*mk*mix(.35,1.,l.g);}
    o=vec4(outc(ind?c:fogR(c,wp,ds)),1.);
  }`;
  const W_FS = `${head}in vec3 wp,li,nr;flat in int fid,bid,fl;uniform sampler2DArray tN;uniform sampler2D lgt,mk;uniform vec4 bx;uniform float wvl;out vec4 o;${U}${H}${REAL}${WET}
  void main(){if(textureLod(mk,(wp.xz+cam.xz-bx.xy)/bx.zw,0.).r>.5&&wp.y+cam.y<6.)discard;float ds=length(wp);vec3 vd=wp/ds,W=wp+cam;vec2 p=W.xz;vec2 a=texture(tN,vec3(p/7.+vec2(time*.020,time*.013),wvl)).xy*2.-1.,b=texture(tN,vec3(p/2.9-vec2(time*.031,-time*.022),wvl)).xy*2.-1.;float wf=smoothstep(60.,260.,ds);vec2 w=(a+b)*.085*(1.-wf);if(rain>0.)w+=rings(p)*.22*rain*(1.-smoothstep(20.,70.,ds));vec3 n=normalize(vec3(w.x,1.,w.y));
    float nv=max(dot(n,-vd),0.);float fr=.025+.975*pow(1.-nv,5.);vec3 r=reflect(vd,n);r.y=abs(r.y);float s=shadow(wp,vec3(0,1,0),texture(lgt,p/WDIM).r);vec3 deep=mix(vec3(.016,.046,.047),vec3(.030,.068,.064),fb(p*.05));vec3 rf=skyR(r);float mk=mirAt(W.y);if(mk>0.)rf=mix(rf,mir(w*vec2(.45,.9)/(1.+ds*.012),.6+smoothstep(20.,200.,ds)*1.4),mk);vec3 ls;vec3 ll=loc(wp,n,vd,.12,ls);vec3 c=deep*(amb+sunc*.5*s+ll*.5)*1.5*(1.-fr)+rf*fr+ls*.05+sunc*min(pow(max(dot(r,sund),0.),mix(380.,46.,wf))*mix(7.,.20+.55*smoothstep(.42,.72,fb(p*.11+vec2(time*.10,time*.07))),wf),3.)*s*(1.-ovc);
    o=vec4(outc(fogR(c,wp,ds)),mix(.86,1.,fr));}`;
  const R_SKY = `in vec2 q;uniform vec3 rx,ry,rz;out vec4 o;${U}${H}${REAL}float ld(vec2 p){return 0.;}float rdg(vec3 d){float a=atan(d.x,-d.z);float k=smoothstep(.55,1.0,a)*(1.-smoothstep(1.9,2.5,a));return k*(.020+.016*sin(a*5.+1.)+.012*sin(a*11.+.6)+.006*sin(a*27.)+.004*sin(a*61.+2.));}
  float cd(vec2 p){float b=fb(p);return b+.32*fb(p*3.7+4.)-.16;}
  void main(){vec3 d=normalize(rz+rx*q.x+ry*q.y);vec3 c=skyR(d);float s=dot(d,sund);c+=sunc*(smoothstep(.99985,.99993,s)*18.+pow(max(s,0.),1800.)*2.)*(1.-smoothstep(.2,.6,ovc));
    if(night>.6&&d.y>0.&&ovc<.5){vec3 g=floor(d*260.);float k=h2(g.xy+g.z*17.);float st=smoothstep(.9982,1.,k);c+=st*vec3(.8,.85,1.)*(night-.5)*.9*smoothstep(0.,.2,d.y);}
    if(d.y>.015){vec2 p=(cam.xz*.3+d.xz/(d.y+.06)*900.+vec2(time*4.,time*1.5))/1500.;float den=cd(p);float cov=mix(.50,.18,ovc);float a=smoothstep(cov,cov+.26,den);if(a>0.){vec2 sd=normalize(sund.xz)*.055;float d2=cd(p+sd);float lt=clamp(exp(-max(d2-cov,0.)*4.2)+.10,0.,1.);float ed=1.-a;vec3 cc=amb*(.72+.2*ed)*(1.-ovc*.35)+sunc*lt*.34*(1.-ovc*.92);cc+=sunc*pow(max(s,0.),18.)*ed*.5*(1.-ovc);a*=smoothstep(.015,.16,d.y)*mix(.93,.98,ovc);c=mix(c,cc,a);}}
    float rg=rdg(d);if(d.y>=0.&&d.y<rg)c=mix(vec3(.030,.060,.026)*(sunc*.7+amb),c,.62);
    if(d.y<0.){float y=max(cam.y-5.8,.3),l=y/max(-d.y,.0005);vec2 p=cam.xz+d.xz/max(-d.y,.0005)*y;float k=fb(p/160.);vec3 g=mix(vec3(.030,.058,.022),vec3(.060,.090,.030),smoothstep(.35,.65,k))*(sunc*.7+amb*.9);float fr=.025+.975*pow(1.+max(d.y,-1.),5.);vec3 sea=vec3(.023,.057,.056)*(amb+sunc*.5)*1.5*(1.-fr)+skyR(vec3(d.x,-d.y,d.z))*fr;c=fogR(mix(sea,g,ld(p)),d*l,l);c=mix(vec3(.10,.098,.092)*(sunc*.7+amb),c,smoothstep(70.,260.,l));} // near by, only the hairline seams of the ground let this through: they must not glitter
   
    if(d.y>=0.)c=mix(c,mix(hor,zen,.10)+sunc*pow(max(s,0.),6.)*.10*(1.-ovc),mst*exp(-d.y*mix(5.,1.6,mst)));o=vec4(outc(c),1.);}`;
  // painted lines on the ground, shop signs and lettering
  const LN_VS = `layout(location=0) in vec4 a;uniform mat4 vp;uniform vec3 cam,org;out vec3 wp;flat out float col;void main(){col=a.w;wp=a.xyz+(org-cam);vec3 p=wp;p.y+=.012+length(wp)*.0007;gl_Position=vp*vec4(p,1.);}`;
  const LN_FS = `in vec3 wp;flat in float col;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}${FX.PUD}void main(){vec3 W=wp+cam;float ds=length(wp);float wr=smoothstep(.18,.42,fb(W.xz*3.1));vec3 a=col>1.5&&col<2.5?vec3(.10,.085,.07):col>.5&&col<1.5?vec3(.74,.45,.05):vec3(.74);vec4 l=texture(lgt,W.xz/WDIM);float s=shadow(wp,vec3(0,1,0),smoothstep(.25,.75,l.r));vec3 c=lit(wp,a*(.7+.3*wr),vec3(0,1,0),wp/ds,.7,0.,s,l.g,l.b);o=vec4(outc(fogR(c,wp,ds)),(.55+.40*wr)*(1.-smoothstep(260.,420.,ds))*(wet>.002?1.-.82*pud(W.xz)*smoothstep(0.,.8,wet):1.));}`;
  // kerb stones: cast concrete, 1 m pieces with a dark joint
  const KU_VS = `layout(location=0) in vec3 p;layout(location=1) in vec4 n;uniform mat4 vp;uniform vec3 cam,org;out vec3 wp,nr;out float al;void main(){wp=p+(org-cam);nr=n.xyz;al=n.w;gl_Position=vp*vec4(wp,1.);}`;
  const KU_FS = `in vec3 wp,nr;in float al;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}void main(){float ds=length(wp);if(ds>165.)discard;vec3 W=wp+cam;vec3 n=normalize(nr);float j=smoothstep(.0,.02,abs(fract(al)-.5)-.478)*(1.-smoothstep(12.,40.,ds));float g=n2(W.xz*7.)*.5+fb(W.xz*1.3)*.5;vec3 a=vec3(.44,.43,.405)*(.72+.46*g);a*=1.-.45*j;a*=mix(.62,1.,smoothstep(-.02,.09,fract(W.y+.02)>.5?0.:fract(W.y+.02)));vec4 l=texture(lgt,W.xz/WDIM);float s=shadow(wp,n,smoothstep(.25,.75,l.r));vec3 c=lit(wp,a*(1.-.3*wet),n,wp/ds,.8,0.,s,l.g,l.b);o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  // sports surfaces: exact polygons over the 1 m ground map
  const QD_FS = `${head}in vec3 wp;flat in float col;uniform sampler2D lgt;out vec4 o;${U}${H}${REAL}${MATS}${WET}void main(){vec3 W=wp+cam;float ds=length(wp);vec3 a,t;float ro,me,ht;smp(W.xz,int(col+.5),a,t,ro,me,ht);a*=.84+.22*fb(W.xz*.05)+.08*fb(W.xz*.4+3.);t*=1.-smoothstep(25.,90.,ds);vec4 l=texture(lgt,W.xz/WDIM);vec3 n=normalize(vec3(t.x,1.,t.y));float s=shadow(wp,vec3(0,1,0),smoothstep(.25,.75,l.r)),pd=0.,mk=0.,film=0.;if(wet>.002)wetg(W.xz,W.y,vec3(0,1,0),ds,ht,a,n,ro,pd,mk,film);vec3 c=lit(wp,a,n,wp/ds,ro,me,s,l.g*(.6+.6*ht),l.b);if(mk>0.)c+=wetm(n,wp/ds,ds,pd,film)*mk;o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  const SG_VS = `layout(location=0) in vec3 a;layout(location=1) in vec2 b;layout(location=2) in vec3 c;uniform mat4 vp;uniform vec3 cam,org;out vec2 uv;out vec3 wp;flat out vec3 nr;void main(){uv=b;wp=a+(org-cam);nr=c;gl_Position=vp*vec4(wp,1.);}`;
  const SG_FS = r => `in vec2 uv;in vec3 wp;flat in vec3 nr;uniform sampler2D tex;out vec4 o;${U}${r ? REAL : SKYV}void main(){vec4 t=texture(tex,uv);if(t.a<.35)discard;float ds=length(wp);vec3 n=vec3(nr.x,0.,nr.y);${r ? 'float lt=nr.z;vec3 a=pow(t.rgb,vec3(2.2));vec3 c=lit(wp,a,n,wp/ds,.4,0.,shadow(wp,n,1.),.9,0.)+a*lt*night*2.2;o=vec4(outc(fogR(c,wp,ds)),1.);' : 'float f=1.-exp(-pow(ds*fog,1.7));o=vec4(mix(t.rgb*mix(mix(.82,1.,max(dot(n,sund),0.)),mix(.72,1.05,nr.z),night),hor,f),1.);'}}`;
  // trees
  const TR_VS = `layout(location=0) in vec4 p;layout(location=1) in vec4 q;layout(location=2) in vec4 i0;layout(location=3) in vec4 i1;layout(location=4) in vec4 e;uniform mat4 vp;uniform vec3 cam;uniform float time,bill,tmin,tdy;uniform vec3 cr,cu;
  out vec2 uv;out vec3 nr,wp;out float ao;flat out vec4 kd;
  void main(){ // p: position (leaf: unit canopy, bark: x,z radius y 0..1), w part | q: uv, size, random | e: branch thickness direction | i0: x,y,z,r | i1: trunk h, canopy h, kind, seed
    float r=i0.w,s=i1.w*6.2832;if(r<=0.||bill>.5&&length(vec3(i0.x-cam.x,tdy,i0.z-cam.z))<(i1.z>3.5?tmin*1.6:tmin)){gl_Position=vec4(2.,2.,2.,1.);return;}mat2 R=mat2(cos(s),-sin(s),sin(s),cos(s));vec3 c;kd=vec4(i1.z,p.w,i1.w,q.w);uv=q.xy;ao=1.;
    float sw=sin(time*1.4+i0.x*.7+i0.z*.4)*.012+sin(time*3.1+i0.x)*.005;float tr=(.062+.0205*r);
    if(p.w>.5&&p.w<1.5){float y=p.y,br=tr*(i1.z>3.5?.95:mix(1.,.55,y))*(1.+.55*exp(-y*i1.x*2.6));c=vec3(p.x*br,y*(i1.x+i1.y*(i1.z>3.5?.55:.42)),p.z*br);c.xz=R*c.xz;nr=normalize(vec3(R*p.xz,0.).xzy);ao=.78;uv=vec2(q.x*2.,c.y*.8);}
    else if(p.w>1.5&&p.w<2.5){vec3 b=vec3(p.x*r*.80,i1.x*.82+p.y*(i1.y*.95),p.z*r*.80);c=b+e.xyz*e.w*tr;c.xz=R*c.xz;nr=e.xyz;nr.xz=R*nr.xz;ao=.62;uv=vec2(q.x,q.y*r*.35);}
    else{vec3 u=p.xyz;c=vec3(u.x*r,i1.x+(u.y*.5+.42)*i1.y*1.25,u.z*r);c.xz=R*c.xz;nr=normalize(vec3(c.x/r,(u.y+.25)*1.1,c.z/r));ao=mix(.42,1.,clamp(length(u)*.75+u.y*.3,0.,1.));
      if(bill>.5){vec2 k=(q.xy-.5)*2.;float hh=i1.y*.72+.4;vec3 ce=vec3(0.,i1.x+i1.y*.52,0.);c=ce+cr*k.x*(r*1.12)+cu*k.y*mix(hh,r,abs(cu.y)<.5?.8:.1);nr=vec3(k,0.);ao=1.;}
      c.xz+=sw*(1.+c.y*.35);}
    wp=i0.xyz+c-cam;gl_Position=vp*vec4(wp,1.);}`;
  const TR_FS = `${head}in vec2 uv;in vec3 nr,wp;in float ao;flat in vec4 kd;uniform sampler2DArray leaf;uniform sampler2DArray tA;uniform float bill,barkl,dep;uniform vec3 cr,cu;uniform sampler2D lgt;out vec4 o;${U}${REAL}
  void main(){float ds=length(wp);vec3 vd=wp/ds;vec3 n=normalize(nr);vec3 alb;float tr=0.;
    if(kd.y>.5&&kd.y<2.5){if(bill>.5)discard;vec3 b=texture(tA,vec3(uv,barkl)).rgb;alb=b*b*vec3(.34,.27,.20);}
    else{float L=bill>.5?2.:kd.x>3.5?1.:kd.x>2.5?3.:0.;vec4 t=texture(leaf,vec3(uv,L));float lod=textureQueryLodFix(uv);float ef=1.;if(bill<.5&&dep<.5&&kd.x<3.5){vec3 gn=cross(dFdx(wp),dFdy(wp));ef=smoothstep(.10,.42,abs(dot(gn,vd))/max(length(gn),1e-9));}if(t.a*(1.+lod*.28)*ef<.42)discard;
      vec3 k=kd.x<.5?vec3(.060,.098,.030):kd.x<1.5?vec3(.085,.128,.036):kd.x<2.5?vec3(.100,.132,.044):kd.x<3.5?vec3(.30,.13,.035):vec3(.090,.150,.040);k*=(.78+.45*kd.z)*(.74+.52*kd.w);k=mix(k,k.grb*vec3(.75,1.25,.9),(fract(kd.z*7.)-.5)*.25);alb=k*(.45+t.r*1.25);if(kd.x>2.5&&kd.x<3.5&&bill<.5)alb=t.rgb*t.rgb*1.15;tr=1.;
      if(bill>.5){vec2 q=nr.xy;float z=sqrt(max(0.,1.-dot(q,q)));vec3 f=normalize(cross(cr,cu));n=normalize(cr*q.x+cu*q.y+f*z*.9+vec3(0.,.25,0.));alb*=.62+.42*t.g;}}
    if(dep>.5){o=vec4(1.);return;}
    vec4 l=texture(lgt,(wp.xz+cam.xz)/WDIM);gt=smoothstep(0.,.05,l.b);float s=bill>.5?mix(.8,1.,alg):shadow(wp,n,1.);if(bill<.5)s=min(s+.0,1.);vec3 c;
    float nl=dot(n,sund);float w=mix(max(nl,0.),max(nl*.6+.4,0.),tr);float back=tr*pow(max(dot(vd,sund),0.),3.)*.7*ao;vec3 a=alb*(1.-.25*wet);
    c=a*(sunc*(w*s*mix(.55,1.,ao)+back*s)+amb*(.55+.45*n.y)*ao*1.05+extra(wp,n)*2.+locd(wp,n)*.8+locd(wp,-n)*.3)+a*vec3(1.8,1.2,.6)*l.b*night*.8*(Ln>0?smoothstep(30.,72.,ds):1.);
    o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  const GR_VS = `precision highp usampler2D;layout(location=0) in vec4 p;uniform mat4 vp;uniform vec3 cam;uniform float time,rad;uniform int cols;uniform usampler2D idm;uniform sampler2D hgt,lgt;uniform ivec4 spc;uniform ivec3 gp;out vec2 uv;out vec3 wp;out vec3 tn;out vec2 lg;
  float h2(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
  void main(){float st=2.*rad/float(cols);vec2 g=vec2(gl_InstanceID%cols,gl_InstanceID/cols)-float(cols)*.5;vec2 b=floor(cam.xz/st)+g;float r=h2(mod(b,911.)),r2=h2(mod(b,701.)+5.);vec2 q=(b+vec2(r,r2))*st;ivec2 c=ivec2(floor(q));ivec2 sz=textureSize(idm,0);int id=int(texelFetch(idm,c%sz,0).r);float d=length(q-cam.xz);uv=p.zw;float ok=(id==spc.y||id==spc.z||id==spc.w)&&d<rad?1.:0.;{ivec2 pg=ivec2(floor(q/512.))-gp.xy+1;if(pg.x<0||pg.y<0||pg.x>2||pg.y>2||(gp.z>>(pg.y*3+pg.x)&1)==0)ok=0.;}
    vec2 hp=(q+.5)/vec2(textureSize(hgt,0));float h=texture(hgt,hp).r;vec4 l=texture(lgt,q/vec2(sz));if(l.a>.02)ok=0.;{vec2 e=vec2(.8)/vec2(textureSize(hgt,0));float hx=abs(texture(hgt,hp+vec2(e.x,0.)).r-texture(hgt,hp-vec2(e.x,0.)).r),hz=abs(texture(hgt,hp+vec2(0.,e.y)).r-texture(hgt,hp-vec2(0.,e.y)).r);if(hx+hz>1.1)ok=0.;}lg=l.rg;float sc=(.55+.75*r2)*smoothstep(rad,rad*.6,d)*ok;float a=r*6.28;vec2 dx=vec2(cos(a),sin(a));float wv=sin(time*2.2+q.x*.6+q.y*.4)*.05*p.y;float wd=sc*(id==spc.y?.30:.8);vec3 o=vec3(q.x+dx.x*p.x*wd+wv,h-.02+p.y*sc*(id==spc.y?.21:id==spc.z?.32:.42),q.y+dx.y*p.x*wd);tn=id==spc.y?mix(vec3(.080,.125,.034),vec3(.140,.180,.055),r2):id==spc.z?vec3(.25,.21,.125):vec3(.085,.150,.040);wp=o-cam;gl_Position=ok>.5?vp*vec4(wp,1.):vec4(2.,2.,2.,1.);}`;
  const GR_FS = `${head}in vec2 uv;in vec3 wp;in vec3 tn;in vec2 lg;uniform sampler2DArray leaf;out vec4 o;${U}${REAL}void main(){vec4 t=texture(leaf,vec3(uv,4.));if(t.a<.4)discard;float ds=length(wp);float s=shadow(wp,vec3(0,1,0),lg.r);vec3 a=tn*(.45+.75*(1.-uv.y))*(.8+.4*t.r);vec3 c=a*(sunc*s*.78+amb*lg.g+extra(wp,vec3(0,1,0))*2.+locd(wp,vec3(0,1,0)));o=vec4(outc(fogR(c,wp,ds)),1.);}`;
  // the ground beyond the loaded pages: colours from the air, open where there is water
  const FG_VS = `layout(location=0) in vec3 a;layout(location=1) in vec3 b;uniform mat4 vp;uniform vec3 cam,org;out vec3 wp,nr;void main(){wp=a+(org-cam);nr=b;gl_Position=vp*vec4(wp,1.);}`;
  const FG_FS = r => `in vec3 wp,nr;uniform sampler2D gdT,mk;uniform vec4 bx,ib;out vec4 o;${U}${H}${r ? REAL : SKYV}void main(){vec3 W=wp+cam;if(ib.z>ib.x&&W.x>ib.x&&W.z>ib.y&&W.x<ib.z&&W.z<ib.w)discard;vec2 t=(W.xz-bx.xy)/bx.zw;if(texture(mk,t).r>.5)discard;float ds=length(wp);vec3 a=texture(gdT,t).rgb;a*=.9+.2*n2(W.xz*.21);if(ib.z>ib.x){a.b=min(a.b,a.g*.74+.02);float q=1.-smoothstep(500.,2600.,ds);float q2=1.-smoothstep(40.,420.,ds);a*=mix(1.,.72+.56*fb(W.xz*.045),q)*mix(1.,.55+.55*fb(W.xz*.42)+.35*n2(W.xz*2.3),q2);a=mix(a,a*vec3(1.25,1.05,.62),q*smoothstep(.45,.75,fb(W.xz*.021+9.))*.5);a=mix(a,vec3(.72,.66,.52),smoothstep(.62,.5,1.-texture(mk,t,1.5).r)*.6*step(W.y,9.5));}vec3 n=normalize(nr);
    ${r ? 'a=pow(a,vec3(2.2));vec3 c=lit(wp,a,n,wp/ds,.9,0.,1.,.92,0.);o=vec4(outc(fogR(c,wp,ds)),1.);' : 'vec3 c=a*(sunc*max(dot(n,sund),0.)*1.36+amb+.05);float f=1.-exp(-pow(ds*fog,1.7));o=vec4(mix(c,mix(hor,zen,.06),f),1.);'}}`;
  // ---------- the open sea ----------
  // a net of rings around the eye, lifted by the waves of outer.js; waves that the net or a pixel cannot carry any more fade into roughness
  const WAVES = `uniform vec4 wv[6];uniform vec3 sq;uniform sampler2D exT;uniform float sst;`;
  const OC_VS = `layout(location=0) in vec3 a;uniform mat4 vp;uniform vec3 cam;uniform vec4 bx,lb;uniform sampler2D mk,om;${WAVES}out vec3 wp;out float ex;
  float landAt(vec2 W,float l){if(W.x>bx.x&&W.y>bx.y&&W.x<bx.x+bx.z&&W.y<bx.y+bx.w)return 1.-textureLod(mk,(W-bx.xy)/bx.zw,l+2.).r;vec2 t=(W-lb.xy)/lb.zw;if(t.x<0.||t.y<0.||t.x>1.||t.y>1.)return 0.;return 1.-textureLod(om,t,l).r;}
  void main(){vec2 W=a.xy+cam.xz;ex=textureLod(exT,(W-sq.xy)/sq.z,0.).r;float nr=ex>.1?smoothstep(.02,.45,landAt(W,2.)):0.;ex*=1.-.9*nr;float h=0.;for(int i=0;i<6;i++){float l=6.2832/length(wv[i].xy),w=1.-smoothstep(.20,.48,a.z/l);if(w>0.)h+=wv[i].z*w*(exp(sin(dot(wv[i].xy,a.xy)+wv[i].w)-1.)-.466)*1.7;}wp=vec3(a.x,5.84+h*sst*ex-cam.y,a.y);gl_Position=vp*vec4(wp,1.);}`;
  const OC_FS = r => `${r ? head : ''}in vec3 wp;in float ex;uniform vec4 bx,lb;uniform sampler2D mk,om,dpT;uniform float pxw;${r ? 'uniform sampler2DArray tN;uniform float wvl;' : ''}out vec4 o;${U}${H}${r ? REAL : SKYV}${WET}${WAVES}
  void main(){vec3 W3=wp+cam;vec2 W=W3.xz;float ds=length(wp);vec3 vd=wp/ds;float foot=ds*pxw/max(-vd.y,.035),ld=0.,sh=0.;bool inn=W.x>bx.x&&W.y>bx.y&&W.x<bx.x+bx.z&&W.y<bx.y+bx.w;
    if(inn){vec2 t=(W-bx.xy)/bx.zw;if(textureLod(mk,t,max(0.,log2(foot/4.)-1.)).r<.5)discard;ld=1.-textureLod(mk,t,3.).r;sh=1.-textureLod(mk,t,4.3).r;}else{vec2 t=(W-lb.xy)/lb.zw;if(t.x>0.&&t.y>0.&&t.x<1.&&t.y<1.){if(textureLod(om,t,max(0.,log2(foot/16.)-1.)).r<.5)discard;ld=1.-textureLod(om,t,1.).r;sh=1.-textureLod(om,t,2.3).r;}}
    vec2 g=vec2(0.);float cr=0.,lost=0.;for(int i=0;i<6;i++){float k=length(wv[i].xy),w=1.-smoothstep(.16,.55,foot*k/6.2832);float a=dot(wv[i].xy,wp.xz)+wv[i].w,e=exp(sin(a)-1.);g+=wv[i].xy*wv[i].z*1.7*e*cos(a)*w;cr+=wv[i].z*(e-.466)*w;lost+=(1.-w)*k*wv[i].z;}
    float A=sst*ex;g*=A;cr*=A*1.7;
    ${r ? `vec2 dn=vec2(0.);{float f1=1.-smoothstep(.5,2.4,foot),f2=1.-smoothstep(.16,.9,foot),f3=1.-smoothstep(1.6,8.,foot);vec2 q=W;if(f3>0.)dn+=(textureGrad(tN,vec3(q/31.+vec2(time*.011,-time*.008),wvl),dFdx(wp.xz)/31.,dFdy(wp.xz)/31.).xy*2.-1.)*f3*1.1;if(f1>0.)dn+=(textureGrad(tN,vec3(q/8.3+vec2(time*.021,time*.014),wvl),dFdx(wp.xz)/8.3,dFdy(wp.xz)/8.3).xy*2.-1.)*f1;if(f2>0.)dn+=(textureGrad(tN,vec3(q/2.7-vec2(time*.034,-time*.025),wvl),dFdx(wp.xz)/2.7,dFdy(wp.xz)/2.7).xy*2.-1.)*f2*.8;}dn*=.055+.085*A;` : `vec2 dn=(vec2(n2(floor(W*.8)+floor(time*1.5)),n2(floor(W*.8)+floor(time*1.5)+31.))-.5)*.10*(1.-smoothstep(60.,300.,ds));`}
    if(rain>0.)dn+=rings(W)*.22*rain*(1.-smoothstep(20.,70.,ds));
    vec3 n=normalize(vec3(-g.x+dn.x,1.,-g.y+dn.y));float nv=dot(n,-vd);if(nv<.02){n=normalize(n-vd*(.02-nv));nv=.02;}float sl=clamp(lost*A*1.5+.03+.05*A,.03,.5);
    float fr=.022+.978*pow(1.-nv,5.)/(1.+5.*sl);vec3 rf=reflect(vd,n);rf.y=abs(rf.y);
    float dq=textureLod(dpT,(W-sq.xy)/sq.z,0.).r;float deep=smoothstep(.06,.55,dq);
    ${r ? `vec3 body=mix(vec3(.0075,.036,.046),vec3(.0030,.0135,.036),deep);body=mix(body,vec3(.022,.098,.092),smoothstep(.05,.80,sh)*ex);body=mix(vec3(.016,.046,.045),body,smoothstep(.06,.35,ex));
    float s=shadow(wp,vec3(0,1,0),1.);vec3 sky=skyR(normalize(rf+vec3(0.,sl*.5,0.)));float mk_=mirAt(5.84);if(mk_>0.&&cr<1.6)sky=mix(sky,mir((n.xz)*vec2(.55,.95)/(1.+ds*.010),.6+smoothstep(20.,300.,ds)*1.8),mk_*(1.-.5*min(A,1.)));
    vec3 ls;vec3 ll=loc(wp,n,vd,.12,ls);float sss=pow(max(dot(vd,sund),0.),3.)*max(cr,0.)*.5+max(cr,0.)*.10;vec3 c=body*(amb*1.35+sunc*(.55*max(sund.y,0.)+.12)*s+ll*.6)*1.5*(1.-fr)+vec3(.012,.085,.070)*sunc*sss*s+sky*fr+ls*.05;
    vec3 hv=normalize(sund-vd);float a=sl*.55+.018,a2=a*a,nh=max(dot(n,hv),0.),d=nh*nh*(a2-1.)+1.;c+=sunc*min(a2/(3.1416*d*d)*(.022+.978*pow(1.-max(dot(-vd,hv),0.),5.))/max(4.*nv,.25),9.)*s*(1.-ovc)*smoothstep(-.02,.06,sund.y);`
    : `vec3 body=mix(vec3(.15,.42,.50),vec3(.07,.24,.40),deep);body=mix(body,vec3(.22,.58,.58),smoothstep(.04,.75,sh)*ex);float s=1.;vec3 sky=skyc(vec3(rf.x,rf.y,rf.z));float mk_=mirAt(5.84);if(mk_>0.)sky=mix(sky,mir(n.xz*vec2(.5,1.1)/(1.+ds*.015),.8),mk_);vec3 c=mix(body*(sunc*.75+amb)*(1.+cr*.35),sky,min(fr*.9+.06,1.));`}
    // foam: white horses on the steepest crests, and lines that run up to the shore
    float fn=fb(W*vec2(.16,.16)+vec2(time*.05,0.))*.65+fb(W*.9-vec2(time*.12,time*.07))*.35;float wh=smoothstep(.62,1.25,cr*1.15+(fn-.5)*1.5+(A-.75)*.45)*smoothstep(.35,.7,A);wh*=1.-.75*smoothstep(1.,9.,foot);
    float wa=ld*6.5+n2(W*.05)*2.-time*.28;float sf=smoothstep(.03,.22,ld)*smoothstep(.35,.95,sin(wa)*.5+.5+fn*.45-.15)+smoothstep(.34,.48,ld);sf*=smoothstep(.14,.45,ex/max(1.-.9*smoothstep(.02,.45,sh),.1))*(.35+.65*smoothstep(.38,.62,fn));
    float fo=clamp(wh+sf,0.,1.);c=mix(c,${r ? 'vec3(.82,.86,.88)*(amb*1.05+sunc*.62*s)' : 'vec3(.92,.96,.97)*(sunc*.75+amb)'},fo*.88);
    ${r ? 'o=vec4(outc(fogR(c,wp,ds)),1.);' : 'float f=1.-exp(-pow(ds*fog,1.7));o=vec4(mix(c,mix(hor,zen,.06),f*fmx),1.);'}}`;
  // the white water behind a hull: a ribbon laid on the waves that widens and breaks up with age
  const WK_VS = `layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform mat4 vp;uniform vec3 cam;${WAVES}out vec3 wp;out vec4 k;void main(){vec2 p=a.xy-cam.xz;float ex=textureLod(exT,(a.xy-sq.xy)/sq.z,0.).r,h=0.;for(int i=0;i<6;i++)h+=wv[i].z*(exp(sin(dot(wv[i].xy,p)+wv[i].w)-1.)-.466)*1.7;wp=vec3(p.x,5.84+h*sst*ex+.05-cam.y,p.y);k=vec4(a.zw,b.xy);vec4 q=vp*vec4(wp,1.);q.z-=q.w*.00004+.012;gl_Position=q;}`;
  const WK_FS = r => `in vec3 wp;in vec4 k;out vec4 o;${U}${H}${r ? REAL : SKYV}void main(){vec2 W=wp.xz+cam.xz;float ds=length(wp),x=abs(k.x),age=k.y;float n=fb(W*.55)*.6+fb(W*1.9+7.)*.4;float core=smoothstep(.62,.05,x)*(1.-age)*(1.-age*.4),arm=smoothstep(.16,.02,abs(x-.86))*(1.-age)*.75;float a=clamp(smoothstep(.30,.72,n+core*.62-.18)*core*1.25+smoothstep(.42,.75,n+arm*.5-.05)*arm,0.,1.)*k.z*smoothstep(1.,.93,x);if(a<.01)discard;vec3 c=${r ? 'outc(fogR(vec3(.80,.85,.87)*(amb*1.05+sunc*.60),wp,ds))' : 'vec3(.90,.95,.96)*(sunc*.75+amb)'};o=vec4(c,a*.9);}`;
  // models: people, vehicles, furniture, weapons
  const M_VS = `layout(location=0) in vec3 p;layout(location=1) in vec4 n;layout(location=2) in vec4 c;
#ifdef INST
  layout(location=3) in vec4 ip;
#ifdef SCAT
  layout(location=4) in vec4 ix;
#endif
#else
  uniform mat4 M[16];
#endif
  uniform mat4 vp;uniform vec3 cam,tint[6];uniform int slot[6];out vec3 wp,nr,cl,lp,ln;flat out int mt;
  void main(){int m=int(c.a*255.+.5);cl=c.rgb;lp=p;ln=n.xyz;if(m>9&&m<16){cl=tint[m-10];mt=slot[m-10];}else mt=m;
#ifdef INST
#ifdef SCAT
    cl=mix(cl,cl*vec3(ix.y,ix.z,ix.w),m==0||m==1||(m>15&&m<36)?1.:0.);lp*=ix.x;float s=sin(ip.w),k=cos(ip.w);wp=vec3(p.x*k-p.z*s,p.y,p.x*s+p.z*k)*ix.x+ip.xyz-cam;
#else
    float s=sin(ip.w),k=cos(ip.w);wp=vec3(p.x*k-p.z*s,p.y,p.x*s+p.z*k)+ip.xyz-cam;
#endif
    nr=vec3(n.x*k-n.z*s,n.y,n.x*s+n.z*k);
#else
    mat4 A=M[int(n.w+.5)];wp=(A*vec4(p,1.)).xyz-cam;nr=mat3(A)*n.xyz;
#endif
    gl_Position=vp*vec4(wp,1.);}`;
  const M_FS = r => `${r ? head : ''}in vec3 wp,nr,cl,lp,ln;flat in int mt;uniform float ind,fade,dep,lit_,hero;uniform vec2 lg;uniform sampler2D lgt,atl;out vec4 o;${U}${r ? REAL + `uniform sampler2DArray tA,tN;uniform vec4 mmt[37];
  // base colour, relief and roughness of a thing, laid on along the axis it faces most; the pattern fades out before it becomes finer than a pixel
  void mtex(int k,float ds,inout vec3 a,inout vec3 n,out float ro,out float me){vec4 m=mmt[k];ro=m.z;me=m.w;vec3 w=abs(ln);vec2 uv=(w.x>w.y&&w.x>w.z?lp.zy:w.y>w.z?lp.xz:lp.xy)/m.y;vec3 d1=dFdx(wp),d2=dFdy(wp);vec2 u1=dFdx(uv),u2=dFdy(uv);float px=max(dot(u1,u1),dot(u2,u2));float fd=1.-smoothstep(.0012,.02,px);if(fd<=0.)return;vec4 A=textureGrad(tA,vec3(uv,m.x),u1,u2),N=textureGrad(tN,vec3(uv,m.x),u1,u2);a*=mix(vec3(1.),A.rgb*A.rgb*1.52,fd);ro=clamp(ro*mix(1.,.6+.8*N.z,fd),.04,1.);vec2 t=(N.xy*2.-1.)*fd;vec3 T=d1*u2.y-d2*u1.y,B=d2*u1.x-d1*u2.x;float L=inversesqrt(max(dot(T,T),dot(B,B))+1e-20);n=normalize(n+(T*t.x+B*t.y)*L);}` : SKYV}
  void main(){if(dep>.5){if(mt==2&&ind>5.)discard;o=vec4(1.);return;}if(fade<1.&&fract(dot(floor(gl_FragCoord.xy),vec2(.75487766,.56984029)))>fade)discard;if(fade>1.5&&(mt==2)==(fade<2.5))discard;float al=fade>2.5?.26:1.;float ds=length(wp);vec3 vd=wp/ds,n=normalize(nr);vec3 kl=cl;if(mt>36){vec4 tx=texture(atl,cl.xy);kl=tx.rgb;if(mt==39){if(max(kl.r,max(kl.g,kl.b))<.35)discard;}}float wg=0.,wh=0.;
  if(mt==6&&abs(n.y)<.4){vec3 q=wp+cam;float u=(abs(n.x)>.5?q.z:q.x)/3.4,v=(q.y-8.6)/3.2;vec2 g=vec2(fract(u),fract(v));wh=fract(sin(dot(floor(vec2(u,v)),vec2(127.1,311.7))+floor(q.x*.05)+floor(q.z*.05)*7.)*4375.5);float k=1.-smoothstep(260.,800.,ds);wg=mix(.27,step(.2,g.x)*step(g.x,.8)*step(.3,g.y)*step(g.y,.78),k)*step(0.,v);kl=mix(kl,vec3(.17,.22,.27),wg*.85);}
  ${r ? `vec3 a=pow(kl,vec3(2.2));float ro,me;mtex(mt>36?28:mt,ds,a,n,ro,me);if(ind<.5){float dn=wet*(mt==2||mt==19?0.:1.);if(me<.5&&mt!=1)a*=1.-.22*dn*step(-.2,n.y);ro=mix(ro,ro*.62,dn*step(-.2,n.y));}vec3 c;if(mt==3||mt==38)c=a*(1.1+3.2*lit_*max(night,.25));else if(ind>.5)c=litIn(wp,a,n,vd,ro,me,0.,.78+.22*n.y);else{float s=shadow(wp,n,lg.x);c=lit(wp,a,n,vd,ro,me,s,lg.y,texture(lgt,(wp.xz+cam.xz)/WDIM).b*.6);if(mt==1||mt==2){float f=.04+.96*pow(1.-max(dot(n,-vd),0.),5.);vec3 q=reflect(vd,n);float g=smoothstep(-.12,.10,q.y);vec3 e=mix(vec3(.10,.10,.09)*(amb+sunc*.3),skyR(vec3(q.x,max(q.y,0.),q.z)),g);c=c*(1.-f)+e*f*lg.y*(mt==2?1.25:1.)+sunc*pow(max(dot(q,sund),0.),mt==2?900.:400.)*(mt==2?9.:5.)*s*(1.-ovc);}}if(fade>2.5&&ind<.5)al=min(1.,al+.5*pow(1.-abs(dot(n,vd)),4.));c+=vec3(1.3,.95,.55)*wg*step(.6,wh)*smoothstep(.25,.95,night)*.55;o=vec4(outc(ind>.5?c:fogR(c,wp,ds)),al);`
      : `if(mt==36){float u_=(abs(ln.x)>abs(ln.z)?lp.z:lp.x)*3.6,w_=fwidth(u_);kl*=mix(1.,.80+.24*step(.42,fract(u_)),(1.-smoothstep(.25,.7,w_))*step(abs(ln.y),.5));}float nd=max(dot(n,sund),0.)*1.3;vec3 L=ind>.5?vec3(.86,.84,.78)*(.84+.16*n.y):sunc*nd*lg.x+amb*(.86+.14*n.y)*lg.y+vec3(.06);lin_=ind>.5?1.:0.;L+=extra(wp,n)+locd(wp,n)*lgk;vec3 c=kl*L;c=mix(c,vec3(1.,.80,.50)*.9,wg*step(.6,wh)*smoothstep(.25,.95,night)*.8);if(mt==2)c=mix(c,skyc(vec3(reflect(vd,n).x,abs(reflect(vd,n).y),reflect(vd,n).z)),.35);if(mt==3||mt==38)c=kl*(.75+.6*lit_*max(night,.2));float f=1.-exp(-pow(ds*fog,1.7));o=vec4(mix(c,mix(hor,zen,.06),f*fmx),al);`}if(hero>.5&&fade<1.5)o.a=.5;}`;
  // particles, tracers, beacons, blob shadows
  const PX_VS = `layout(location=0) in vec2 k;layout(location=1) in vec4 a;layout(location=2) in vec4 b;layout(location=3) in vec4 c;uniform mat4 vp;uniform vec3 cam,cr,cu;out vec2 q;out vec4 cl;flat out float ty;out vec3 wp;
  void main(){q=k;cl=c;ty=b.w;vec3 p=a.xyz-cam;float s=a.w;if(ty>2.5&&ty<3.5){vec3 d=b.xyz;vec3 e=normalize(cross(d,normalize(p)+vec3(1e-4)));p+=d*(k.x*.5+.5)+e*k.y*s;}else if(ty>4.5&&ty<5.5||ty>6.5){p+=vec3(k.x*s,.03+length(p)*.001,k.y*s);}else{float g=b.x;vec2 r=mat2(cos(g),-sin(g),sin(g),cos(g))*k;p+=(cr*r.x+cu*r.y)*s;}wp=p;gl_Position=vp*vec4(p,1.);}`;
  const PX_FS = `in vec2 q;in vec4 cl;flat in float ty;in vec3 wp;uniform float real_,hdr;out vec4 o;${U}${H}
  void main(){float r=length(q);vec3 c=cl.rgb;float a=cl.a;
    if(ty<.5){if(r>1.)discard;float n=real_>.5?fb(q*2.1+cl.rg*9.+wp.xz*.05):step(.45,n2(floor(q*3.)+cl.rg*40.))*.5+.35;a*=smoothstep(1.,.25,r)*smoothstep(.18,.62,n+.22*(1.-r));vec3 L=(amb+sunc*(.35+.3*q.y))*(real_>.5?.55+.9*n:1.);c=c*(real_>.5?pow(clamp(L*.42,0.,1.4),vec3(.6)):L);}
    else if(ty<1.5){if(r>1.)discard;float n=real_>.5?fb(q*1.9-vec2(0.,time*2.)+cl.rg*7.):n2(floor(q*4.)+cl.rg*9.);a*=smoothstep(1.,.1,r)*smoothstep(.15,.7,n+.35*(1.-r));c=mix(vec3(1.,.28,.04),vec3(1.,.86,.42),clamp(1.-r*1.2+n*.4,0.,1.));}
    else if(ty<2.5){a*=smoothstep(1.,0.,r);}
    else if(ty<3.5){a*=smoothstep(1.,.2,abs(q.y));}
    else if(ty<4.5){a*=(1.-abs(q.x))*(1.-(q.y*.5+.5));}
    else if(ty<5.5){a*=smoothstep(1.,.35,r);}
    else if(ty>6.5){a*=smoothstep(1.,.93,r)*smoothstep(.70,.95,r);}
    else{if(max(abs(q.x),abs(q.y))>1.)discard;}
    if(a<.004)discard;if(hdr>.5&&real_>.5)c=pow(max(c,vec3(0.)),vec3(2.2))*(ty>.5&&ty<4.5?3.4:1.12);o=vec4(c*a,ty<.5||ty>4.5?a:a*.12);}`;
  const BC_VS = `layout(location=0) in vec3 p;uniform mat4 vp;uniform vec3 cam,pos;uniform float rad,hei;out vec2 q;void main(){q=vec2(p.x,p.y);vec3 w=pos+vec3(p.x*rad,p.y*hei,p.z*rad)-cam;gl_Position=vp*vec4(w,1.);}`;
  const BC_FS = `in vec2 q;uniform vec3 col;uniform float time,hdr;out vec4 o;void main(){float a=pow(1.-q.y,2.2)*(.42+.16*sin(q.y*30.-time*4.));o=vec4(hdr>.5?pow(col,vec3(2.2))*1.9:col,a);}`;
  const SD_VS = `layout(location=0) in ivec4 a;uniform mat4 vp;uniform vec3 org,cam;void main(){gl_Position=vp*vec4(org+vec3(a.xyz)/vec3(256.,160.,256.)-cam,1.);}`;
  const SD_FS = `out vec4 o;void main(){o=vec4(1.);}`;
  const FULL = `out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
  const lodfix = `float textureQueryLodFix(vec2 u){vec2 a=dFdx(u)*512.,b=dFdy(u)*512.;return max(0.,.5*log2(max(dot(a,a),dot(b,b))));}`;
  return { OC_VS, OC_FS, WK_VS, WK_FS, FG_VS, FG_FS, V_VS, V_FS, SKY_VS, V_SKY, R_VS, R_FS, G_FS, W_FS, R_SKY, LN_VS, LN_FS, KU_VS, KU_FS, QD_FS, SG_VS, SG_FS, TR_VS, TR_FS: TR_FS.replace('void main(){', lodfix + 'void main(){'), GR_VS, GR_FS, M_VS, M_FS, PX_VS, PX_FS, BC_VS, BC_FS, SD_VS, SD_FS, FULL };
})();
