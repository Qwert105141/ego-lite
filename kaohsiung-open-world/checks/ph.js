// phone views of the city sheets: node ph.js zone kinds
const { open } = require('./t.js'); (async () => { const [, , z, ks] = process.argv; const { b, p, err } = await open(z, { vp: { width: 390, height: 780 }, touch: 1 }); const F = [];
  await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); GAME.god = true; });
  for (const k of ks.split(',')) { const [kk, pick] = k.split(':'); await p.evaluate(([k, pk]) => { document.getElementById('sheet').hidden = true; document.getElementById('dlg').hidden = true; document.getElementById('arc')?.remove(); GAME.paused = false; if (k === 'wanted') { GAME.start('free'); GAME.wanted(3.4); } else if (k === 'dlv') GAME.start('dlv'); else { const s = CITY.shops.find(s => s.k === k); GAME.tele(s.c[0], s.c[1], s.a + Math.PI, s.y); for (let i = 0; i < 20; i++) GAME.frame(1 / 30); GAME.use(); if (pk) [...document.querySelectorAll('#sheet button')].find(b => b.textContent.includes(pk))?.click(); } }, [kk, pick]); await p.waitForTimeout(kk === 'dlv' || kk === 'wanted' ? 3500 : 1500); const ov = await p.evaluate(() => [document.documentElement.scrollWidth > innerWidth, ...[...document.querySelectorAll('button')].filter(b => b.offsetParent && b.getBoundingClientRect().right > innerWidth + 1).map(b => b.textContent.slice(0, 12))]); if (ov[0] || ov.length > 1) console.log(k, 'overflow', ov); const f = `ph-${F.length}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 80 }); F.push(f); }
  console.log(z, F.length, err); await b.close(); require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];im=Image.new('RGB',(390*len(f),780))
for i,q in enumerate(f): im.paste(Image.open(q).resize((390,780)),(390*i,0))
im.save(sys.argv[1],quality=82)`, `ph-${z}.jpg`, ...F]); })();
