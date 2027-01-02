#!/bin/bash
# auto.sh port "kind lv" "kind lv" ... : play missions with the automatic captain, one after the other
P=$1; shift; M=5 ./h.sh $P "$(cat w_auto.js)" >/dev/null; for q in "$@"; do set -- $q; M=40 ./h.sh $P "AUTO('$1',$2,{ms:${MS:-9000},log:${LOG:-0},ship:'${SHIP:-n_hqc}'${OPT}})" | python3 -c "
import sys,json
s=sys.stdin.read()
try:
  r=json.loads(s); print('##',r['k'],r['lv'],'t',r['t'],'hp',r['hpm'],'ten',r['ten'],'roe',r['roe'],'ms',r['ms'],r.get('n'),'|',(r['end'][0]+' '+r['end'][1][:110]) if r['end'] else 'NO END '+str(r['txt'])); 
  if not r['end']: print('   foes',r['foes'][:9],'own',r['own'])
  for l in r['log'][-14:]: print('   ',l[:230])
except Exception as e: print('ERR',s[:400])
"; done; M=3 ./h.sh $P -e | head -c 700
