// light and weather sheet: one place, several weathers and times. node g1.js zone real|voxel "wx,tod;wx,tod" [w h] [js]
const T=require('./t.js');(async()=>{const [z,st,list,W,H,js]=process.argv.slice(2);const {b,p,err,sec}=await T.open(z,{real:st==='real',wait:100000,vp:{width:+W||640,height:+H||400}});console.log('sec',sec,err.slice(0,3).join('\n').slice(0,1500));
await p.evaluate(()=>document.getElementById('go').click()).catch(e=>console.log(e.message));
let t=Date.now();while(Date.now()-t<40000){await p.waitForTimeout(500);const r=await p.evaluate(()=>({f:E.focus,g:GAME.going,pl:GAME.playing}));if(r.pl&&!r.f&&!r.g)break;}
await p.waitForTimeout(2500);if(js)await p.evaluate(js).catch(e=>console.log('JS',e.message));let i=0;
for(const q of list.split(';')){const [w,d,e]=q.split(',');await p.evaluate(([w,d,e])=>{E.setWx(w,1);E.setEnv(+d,1);if(e)eval(e)},[w,d,e]).catch(e=>console.log('E',e.message));await p.waitForTimeout(3500);await p.screenshot({path:`shot/g1-${i++}.png`}).catch(e=>console.log(e.message.slice(0,200)));}
console.log(await p.evaluate(()=>JSON.stringify({l:FX.lights.n,sh:FX.lights.sh.length,hdr:FX.hdr,gl:E.gl.getError(),lvl:E.level(),lamps:E.lampAll.length/4,tris:E.stats.tris})).catch(e=>e.message));
console.log([...new Set(err)].slice(0,6).join('\n').slice(0,3000));await b.close()})()
