// close pictures of vehicles / aircraft: node v1.js zone [real] id id ...
const { open } = require('./t.js'); (async () => { const a = process.argv.slice(2), z = a.shift(), real = a[0] === 'real' ? (a.shift(), 1) : 0; const { b, p, err } = await open(z, { real, vp: { width: 640, height: 400 } }); const F = []; await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); GAME.god = true; GAME.flyMode(true); document.getElementById('hud').style.display = 'none'; document.getElementById('labels').style.display = 'none'; });
  for (const s of a) { await p.evaluate(t => { const m = GAME.mark('司令台廣場').n === '司令台廣場' ? GAME.mark('司令台廣場') : GAME.PL ? { x: GAME.P.x, z: GAME.P.z } : 0; const P = GAME.P; if (window.lc) lc.gone = lc.dead = 1; const air = /^a\d/.test(t); const c = air ? SIM.mkAir(+t.slice(1), m.x, m.z + 30, 0) : SIM.mkCar(t, m.x, m.z + 30, 0); window.lc = c; const L = air ? c.nose / .42 : (c.V.hb?.[1] || 3) * 2 + 2; const d = L * .95 + 2, an = 2.5; P.fly = true; P.x = c.x + Math.sin(.65) * d; P.z = c.z - Math.cos(.65) * d; P.y = c.y + L * .28 + .5; P.vx = P.vy = P.vz = 0; P.yaw = Math.atan2(c.x - P.x, -(c.z - P.z)); P.pitch = -.26; }, s); await p.waitForTimeout(+process.env.WAIT || 1500); const f = `v1-${F.length}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 85 }); F.push(f); }
  console.log(F.length, err); await b.close(); require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];im=Image.new('RGB',(1920,400*((len(f)+2)//3)))
for i,q in enumerate(f): im.paste(Image.open(q),(640*(i%3),400*(i//3)))
im.save(sys.argv[1],quality=82)`, process.env.OUT || 'v1.jpg', ...F]); })();
