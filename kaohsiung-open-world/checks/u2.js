// menu pages: node u2.js w h "tab/filter" ...
const { open } = require('./t.js'); (async () => { const a = process.argv.slice(2), w = +a.shift(), h = +a.shift(), real = a[0] === 'real' ? (a.shift(), 1) : 0; const { b, p, err } = await open(process.env.Z || 'z8', { real, vp: { width: w, height: h }, touch: w < 500 }); const F = []; await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); GAME.god = true; }); await p.waitForTimeout(500);
  for (const s of a) { const [t, f, y] = s.split('/'); await p.evaluate(([t, f, y]) => { UI.open(t); const c = [...document.querySelectorAll('#pane .filt button, #chips button')].find(q => q.innerText.startsWith(f)); if (c) c.click(); else if (f) document.title = 'no filter ' + f; document.getElementById('pane').scrollTop = +(y || 0); }, [t, f, y]); await p.waitForTimeout(+process.env.WAIT || 1800); const n = `u2-${F.length}.jpg`; await p.screenshot({ path: n, type: 'jpeg', quality: 85 }); F.push(n); if (await p.evaluate(() => document.title.startsWith('no'))) console.log(await p.title()); }
  const ov = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth); console.log('views', F.length, 'overflow', ov, err); await b.close();
  require('child_process').execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:];a=[Image.open(q) for q in f];c=${w < 500 ? 4 : 2};w,h=a[0].size;im=Image.new('RGB',(w*c,h*((len(a)+c-1)//c)))
for i,q in enumerate(a): im.paste(q,(w*(i%c),h*(i//c)))
im.save(sys.argv[1],quality=82)`, process.env.OUT || 'u2.jpg', ...F]); })();
