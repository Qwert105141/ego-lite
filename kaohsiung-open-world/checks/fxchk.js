// lights stay with their lamps while the camera moves; feet splash only where water stands; run in the page
(async()=>{const out={},wait=n=>new Promise(r=>{const f=E.frame,k=()=>E.frame>=f+n?r():setTimeout(k,30);k()}),P=GAME.P;
 LOOK.set(21,'rain',{lights:'on'},{mist:.3});await wait(3);
 const snap=()=>{const L=FX.lights,V=E.eye||[GAME.V.x,GAME.V.y,GAME.V.z],o=[];for(let i=0;i<L.n;i++)o.push([0,1,2].map(k=>+(L.p[i*4+k]+V[k]).toFixed(2)).concat(L.c[i*4+3]));return o};
 const a=snap();P.yaw+=.7;P.by=P.yaw;await wait(4);const b=snap(),all=E.lampAll;let same=0,off=[];for(const q of a){const m=b.map(p=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])).sort((x,y)=>x-y)[0];if(m<.05)same++;else off.push([q,+m.toFixed(1)])}
 out.lights=[a.length,b.length,same];out.moved=off.slice(0,4);
 // every street lamp in use has a post in the map
 let post=0,n=0;for(const q of b)if(q[3]===-2||q[3]>=0){n++;for(let i=0;i<all.length;i+=4)if(Math.hypot(all[i]+Math.cos(all[i+3])-q[0],all[i+2]+Math.sin(all[i+3])-q[2])<.1){post++;break}}out.lampPosts=[n,post];out.shadowed=b.filter(q=>q[3]>=0).length;
 // splashes
 let hit={wet:0,dry:0},cnt=[0,0];const seen=SIM.splash;for(let i=0;i<4000;i++){const x=P.x+Math.random()*60-30,z=P.z+Math.random()*60-30,y=SIM.gnd(x,z);const w=FX.puddle(x,z)>=.35;cnt[w?0:1]++;if(seen&&seen(x,y,z,.01))hit[w?'wet':'dry']++}
 out.spots=cnt;out.splash=hit;P.yaw-=.7;P.by=P.yaw;return JSON.stringify(out)})()
