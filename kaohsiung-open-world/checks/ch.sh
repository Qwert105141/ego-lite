#!/bin/bash
# ch.sh port "chapter ship" ...: play chapters of the campaign with the automatic captain
P=$1; shift; for q in "$@"; do set -- $q; M=45 ./h.sh $P "AUTO('',0,{ch:$1,ship:'$2',ms:${MS:-12000},T:${T:-300}})" | python3 -c "
import sys,json
s=sys.stdin.read()
try: r=json.loads(s); print('ch $1 $2',r['k'],'t',r['t'],'hp',r['hpm'],'|',(r['end'][0]+' '+r['end'][1][:90]) if r['end'] else 'NO END '+str(r['txt']))
except Exception: print('ERR $1',s[:300])"; done
