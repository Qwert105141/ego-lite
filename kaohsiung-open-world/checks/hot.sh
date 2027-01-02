#!/bin/bash
# hot.sh port file...: swap self-contained modules (STRAIT, OPS, NAVY ...) into the running page without loading it again
P=$1; shift; for f in "$@"; do python3 - "$f" > w_hot_$P.js <<'Y'
import sys,json,re
s=open('web/'+sys.argv[1]).read(); n=re.search(r'^const ([A-Z]+) = ',s,re.M).group(1)
print('(()=>{for(const i of ["sdT","sdB","sdR","sdK","sdF"])if("%s"==="STRAIT")document.getElementById(i)?.remove();const n=new Function(%s)();Object.defineProperties(%s,Object.getOwnPropertyDescriptors(n));if(n.MODES&&GAME.MODES)Object.assign(GAME.MODES,n.MODES);return "%s swapped"})()'%(n,json.dumps(s+'\n;return '+n+';'),n,n))
Y
curl -s -m 15 --data-binary @w_hot_$P.js "127.0.0.1:$P/"; done
