// inside views: node i2.js zone [real] "building/room" ...   stands in a corner of each room and looks across it
const { open } = require('./t.js'); (async () => { const a = process.argv.slice(2), z = a.shift(), real = a[0] === 'real' ? (a.shift(), 1) : 0; const { b, p, err, sec } = await open(z, { real, vp: { width: 640, height: 400 } }); const F = [], T0 = Date.now(), miss = [];
  await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); GAME.god = true; GAME.flyMode(true); document.getElementById('hud').style.display = 'none'; const X = APP.world.X, r = X.room, q = new DataView(r.buffer, r.byteOffset, r.length); window.RM = []; for (let i = 0; i < r.length; i += 16) RM.push({ b: APP.meta.rt[r[i]], n: APP.meta.rt[r[i + 1]], x: q.getUint16(i + 4, true) / 16, z: q.getUint16(i + 6, true) / 16, u: q.getUint16(i + 8, true) / 16, v: q.getUint16(i + 10, true) / 16, a: r[i + 12] / 256 * Math.PI * 2, y: r[i + 13], h: r[i + 14] }); });
  for (const s of a) { const ok = await p.evaluate(s => { const [B, N, k] = s.split('/'), L = RM.filter(r => r.b === B && r.n === N), r = L[+(k || 0)]; if (!r) return 0; const P = GAME.P, c = Math.cos(r.a), t = Math.sin(r.a), u = Math.min(r.u - .7, 13), v = Math.min(r.v - .7, 10); const px = -u, pz = -v; P.fly = true; P.x = r.x + px * c - pz * t; P.z = r.z + px * t + pz * c; P.y = r.y + Math.min(r.h - 1.2, 3.1) - 1.1; P.vx = P.vy = P.vz = 0; const dx = r.x - P.x, dz = r.z - P.z; P.yaw = Math.atan2(dx, -dz); P.pitch = -.16; return 1; }, s); if (!ok) { miss.push(s); continue; }
    const t = Date.now(); let k = 0; while (Date.now() - t < (+process.env.WAIT || 5000) && k < 2) { await p.waitForTimeout(200); k = await p.evaluate(() => E.idle()) ? k + 1 : 0; } const f = `${process.env.TAG || ''}i-${F.length}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 82 }); F.push(f); if (Date.now() - T0 > 75000) break; }
  console.log(z, 'ready', sec | 0, 'views', F.length, (Date.now() - T0) / 1000 | 0, 's missing', miss, 'errors', err); await b.close();
  require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];n=len(f);im=Image.new('RGB',(1920,400*((n+2)//3)))
for i,q in enumerate(f): im.paste(Image.open(q),(640*(i%3),400*(i//3)))
im.save(sys.argv[1],quality=82)`, `${process.env.TAG || ''}ic-${z}${real ? 'r' : ''}.jpg`, ...F]); })();
