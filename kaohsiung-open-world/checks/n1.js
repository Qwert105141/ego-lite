// staged scenes of the naval base: node n1.js zone scene [real]   scenes are listed in S below; each step runs the game quickly and then takes a picture
const { open } = require('./t.js'); const S = {
  nuke: [["GAME.start('free');GAME.god=true;NAVY.init();GAME.tele(...GAME.spot(GAME.mark('地下發射管制所'),14,70));NAVY.fire({t:'silo'},980,560,null)", 2.2], ['', 2.6], ['', 3.4], ['', 2.4], ['', 8, "NAVY.la?.ph==='hit'"], ['', .5], ['', 1.6], ['', 3], ['', 3.6]],
  space: [["GAME.start('free');GAME.god=true;NAVY.init();NAVY.space('com')", 6], ['', 5], ['', 2.5], ['', 6], ['', 5], ['', 6]],
  sub: [["GAME.start('free');GAME.god=true;NAVY.init();window.c=BASE.moor('n_ssb',900,1300,0);GAME.enter(c)", 1], ["NAVY.fire({t:'sub',v:c},980,560,null)", 7.4], ['', 1.5], ["NAVY.skip()", 1]],
  battle: [["GAME.start('navy');GAME.god=true;", 1.2], ['', 5], ["window.hit0=SIM.bots.map(b=>b.hp)", 4], ["SIM.bots.filter(b=>b.sh).slice(0,1).forEach(b=>SIM.hurtBot(b,1e6))", 2.5], ['', 5]],
  tel: [["GAME.start('free');GAME.god=true;const s=GAME.spot(GAME.mark('核彈發射井'),20,70);window.c=SIM.mkCar(DATA.TW.sam.at(-1),s[0],s[1],0);c.keep=1;GAME.enter(c);GAME.P.yaw=.6", 1], ["NAVY.fire({t:'tel',v:c},980,560,null)", 4], ['', 4]],
};
(async () => { const [, , z, sc, real] = process.argv; const { b, p, err, sec } = await open(z, { real, vp: { width: 800, height: 500 } }); const F = [], T0 = Date.now();
  await p.evaluate(() => { window.__hold = 1; window.D0 = E.draw; window.P0 = E.pre; document.getElementById('start').hidden = true; document.getElementById('coach').style.visibility = 'hidden'; window.sim = (t, stop) => { E.draw = () => {}; E.pre = () => {}; const f = stop ? new Function('return ' + stop) : 0; for (let i = 0; i < t * 30; i++) { GAME.frame(1 / 30); if (f && f()) break; } E.draw = D0; E.pre = P0; }; });
  let i = 0; for (const [js, t, stop] of S[sc]) { try { await p.evaluate(([js, t, stop]) => { if (js) (0, eval)(js.replace(/\bconst /g, 'var ')); sim(t, stop); }, [js, t, stop]); } catch (e) { console.log('EXC', i, String(e.message).slice(0, 900)); break; }
    const t1 = Date.now(); let ok = 0; while (Date.now() - t1 < (+process.env.WAIT || 6000) && ok < 2) ok = await p.evaluate(async () => { for (let i = 0; i < 3; i++) { GAME.frame(1e-5); await new Promise(r => setTimeout(r, 40)); } return E.idle(); }) ? ok + 1 : 0;
    const f = `${process.env.TAG || ''}n-${z}-${sc}${i++}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 82 }); F.push(f); if (Date.now() - T0 > 100000) break; }
  console.log(sc, 'ready', sec | 0, 's shots', F.length, (Date.now() - T0) / 1000 | 0, 's', await p.evaluate(() => JSON.stringify({ la: NAVY.la && NAVY.la.ph, bots: SIM.bots.map(b => b.name + ':' + (b.hp | 0)), ms: NAVY.ms.length, x: GAME.P.x | 0, z: GAME.P.z | 0, veh: GAME.P.veh?.V?.n, hp: GAME.P.veh?.hp, blocks: SIM.stat.blocks })), 'errors', err); await b.close();
  require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];n=len(f);im=Image.new('RGB',(1600,500*((n+1)//2)))
for i,q in enumerate(f): im.paste(Image.open(q),(800*(i%2),500*(i//2)))
im.save(sys.argv[1],quality=82)`, `${process.env.TAG || ''}nc-${z}-${sc}${real ? 'r' : ''}.jpg`, ...F]);
})();
