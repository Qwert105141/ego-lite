// every mode in turn on the one map: does it begin, where, and does it keep running without errors
const T=require('./t.js');(async()=>{const part=+process.argv[2]||0,of=+process.argv[3]||1;const {b,p,err,sec}=await T.open('z1',{real:0,wait:70000,vp:{width:480,height:300}});console.log('ready',sec);
await p.evaluate(()=>{GAME.opt.q='x';Object.assign(E.Q,{scale:.5,ms:0,rs:.3,vs:.2})});const ms=(await p.evaluate(()=>Object.keys(GAME.MODES))).filter((_,i)=>i%of===part);const t0=Date.now();
for(const m of ms){if(Date.now()-t0>80000){console.log('left',m);continue;}const e0=err.length,t=Date.now();await p.evaluate(m=>{GAME.start(m)},m).catch(e=>err.push('START '+m+' '+e.message.slice(0,300)));
 for(;Date.now()-t<14000;){await p.waitForTimeout(250);if(await p.evaluate(()=>!E.focus&&!GAME.going))break;}const tl=Date.now()-t;await p.waitForTimeout(2200);
 console.log(m,tl+'ms',await p.evaluate(()=>JSON.stringify({mode:GAME.mode,z:ZONE.id,x:GAME.P.x|0,zz:GAME.P.z|0,y:+GAME.P.y.toFixed(1),veh:GAME.P.veh?.type,mis:GAME.mission?.txt||GAME.mission?.n,cars:SIM.cars.length,air:SIM.air.length,bots:SIM.bots.length,dead:document.getElementById('dead').hidden?0:1})).catch(e=>e.message),err.length>e0?'ERR '+err.slice(e0,e0+2).join(' | ').slice(0,600):'');}
console.log(err.length,'errors');await b.close()})()
