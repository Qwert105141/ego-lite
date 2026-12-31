// first walk through: start, stand, see the errors; then a flight over the whole port with frame times
const T=require('./t.js');(async()=>{const z=process.argv[2]||'z1',real=process.argv[3]==='real';const {b,p,err,sec}=await T.open(z,{real,wait:70000});console.log('sec',sec);
await p.evaluate(()=>UI&&document.getElementById('go').click()).catch(e=>console.log(e.message));
let t=Date.now();while(Date.now()-t<25000){await p.waitForTimeout(500);const r=await p.evaluate(()=>({f:E.focus,g:GAME.going,x:GAME.P.x,y:GAME.P.y,z:GAME.P.z,pl:GAME.playing}));if(r.pl&&!r.f&&!r.g){console.log(JSON.stringify(r),(Date.now()-t)/1000);break;}}
await p.waitForTimeout(3000);await p.screenshot({path:`shot/u2-${z}-${real?1:0}.png`});
console.log(await p.evaluate(()=>JSON.stringify({ok:[...E.pages.values()].filter(g=>g.ok).length,cars:SIM.cars.length,peds:SIM.peds?.length,air:SIM.air.length,bots:SIM.bots.length,id:ZONE.id,piers:BASE.mainPier()?.n})).catch(e=>e.message));
console.log(err.slice(0,8).join('\n'));await b.close()})()
