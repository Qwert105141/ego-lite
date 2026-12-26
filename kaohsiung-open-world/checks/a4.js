// several views in one page, small frames: node a4.js zone [real] name:x,y,z,yaw,pitch[,tod]
const { open } = require('./t.js'); (async () => {
  const a = process.argv.slice(2), z = a.shift(), real = a[0] === 'real' ? (a.shift(), 1) : 0; const { b, p, err, sec } = await open(z, { real, vp: { width: 800, height: 500 } }); const T0 = Date.now(); if (process.env.R0) await p.evaluate(v => { window.R0_ = v; }, process.env.R0.split(',').map(Number));
  await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); GAME.god = true; GAME.flyMode(true); if (window.R0_) { E.Q.R0 = R0_[0]; E.Q.R1 = R0_[1]; } document.getElementById('hud').style.display = 'none'; }); const F = [];
  for (const s of a) { const [n, v] = s.split(':'), q = v.split(',').map(Number); await p.evaluate(([x, y, z, a, q, tod]) => { const P = GAME.P; if (P.veh) P.veh = null; P.fly = true; P.x = x; P.y = y; P.z = z; P.vx = P.vy = P.vz = 0; P.yaw = a * Math.PI / 180; P.pitch = q * Math.PI / 180; if (tod !== undefined) E.setEnv(tod, 1); }, q);
    const t = Date.now(); let ok = 0; while (Date.now() - t < (+process.env.WAIT || 9000) && ok < 2) { await p.waitForTimeout(250); ok = await p.evaluate(() => E.idle()) ? ok + 1 : 0; } const f = `${process.env.TAG || ""}s-${z}-${n}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 82 }); F.push(f); }
  console.log(z, 'ready', sec | 0, 'views', (Date.now() - T0) / 1000 | 0, 'errors', err); await b.close();
  require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];n=len(f);c=2;im=Image.new('RGB',(1600,500*((n+1)//2)))
for i,q in enumerate(f): im.paste(Image.open(q),(800*(i%2),500*(i//2)))
im.save(sys.argv[1],quality=82)`, `${process.env.TAG || ""}c-${z}${real ? 'r' : ''}.jpg`, ...F]);
})();
