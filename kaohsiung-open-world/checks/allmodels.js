// every aircraft, vehicle and ship model in both styles, without a browser
require('./nl.js'); let bad = 0; const vm=require('vm'),fs=require('fs');
for (const r of [0,1]) { DATA.AIR.forEach((a,i)=>{ try { const m = i>4? MDL.air2(r,a.g): MDL.plane(r,i); const v=m.v||m.pos||m.b; if(!m||!(m.len>0))console.log('len?',a.n,m&&m.len);} catch(e){bad++; console.log('AIR',i,a.n,r,e.message);} });
 for(const k in DATA.V){const V=DATA.V[k]; if(V.boat||!V.tk)continue; try{V.md?MDL.tank2(r,V):MDL.tank(r)}catch(e){bad++;console.log('V',k,r,e.message)}} }
console.log('bad',bad);
