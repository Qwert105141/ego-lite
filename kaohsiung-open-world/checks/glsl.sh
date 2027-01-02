#!/bin/bash
# glsl.sh port: compile the wall, ground and water shaders of web/shaders.js in the running page
python3 - > w_gl_$1.js <<'Y'
import json
s=open('web/shaders.js').read()
print('(()=>{const G=new Function(%s)();const I=E.meta?.ID||0;const r=[];const f=(n,a,b,d)=>{try{const p=E.prog(a,b,d||"");r.push(n+":"+(p?"ok":"null"))}catch(e){r.push(n+": "+String(e.message||e).slice(0,500))}};f("R",G.R_VS,G.R_FS.replaceAll("WALLIN","1").replaceAll("CEILID","2").replaceAll("WMINT","3").replaceAll("WSAND","4").replaceAll("WBLUE","5"));f("G",G.R_VS,G.G_FS.replaceAll("CONCID","1").replaceAll("QUAYID","2"));f("W",G.R_VS,G.W_FS);return r.join("\\n")+" err"+E.gl.getError()})()'%json.dumps(s+'\n;return GLS;'))
Y
curl -s -m 40 --data-binary @w_gl_$1.js "127.0.0.1:$1/"
