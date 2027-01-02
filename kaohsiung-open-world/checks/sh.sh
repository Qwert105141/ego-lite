#!/bin/bash
# sh.sh port names... (r g w ...): compile web/shaders.js anew and put the named programs into the running page
P=$1; shift; python3 - "$@" > w_sh_$P.js <<'Y'
import json,sys
s=open('web/shaders.js').read(); V={'r':('R_VS','R_FS'),'g':('R_VS','G_FS'),'w':('R_VS','W_FS'),'t':('TR_VS','TR_FS'),'gr':('GR_VS','GR_FS'),'ln':('LN_VS','LN_FS'),'ku':('KU_VS','KU_FS'),'sr':('SKY_VS','R_SKY')}
print('(()=>{const G=new Function(%s)(),I=APP.world.ID,r=[];const fx=s=>s.replaceAll("WALLIN",I.wall_in).replaceAll("CEILID",I.ceil_light).replaceAll("WMINT",I.wall_mint).replaceAll("WSAND",I.wall_sand).replaceAll("WBLUE",I.wall_blue).replaceAll("CONCID",I.apron).replaceAll("QUAYID",I.quay);for(const [k,a,b] of %s){const q=E.prog(G[a],fx(G[b]));for(const u in E.GP[k])delete E.GP[k][u];Object.assign(E.GP[k],q);r.push(k)}return r.join()})()'%(json.dumps(s+'\n;return GLS;'),json.dumps([[k,*V[k]] for k in sys.argv[1:]])))
Y
curl -s -m 60 --data-binary @w_sh_$P.js "127.0.0.1:$P/"
