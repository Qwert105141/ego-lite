// shared helper: open a zone and wait until ready
const { chromium } = require('playwright');
exports.open = async (zone, o = {}) => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const c = await b.newContext({ viewport: o.vp || { width: 960, height: 600 }, hasTouch: !!o.touch, isMobile: !!o.touch, deviceScaleFactor: 1 }); const p = await c.newPage(); const err = [];
  p.on('console', m => { if (m.type() === 'error') err.push(m.text().slice(0, 500)); }); p.on('pageerror', e => err.push('PAGE ' + (e.stack || e.message).slice(0, 700)));
  // files come straight from the disk, no server needed
  const fs = require('fs'), TY = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', bin: 'application/octet-stream' };
  await c.route('http://127.0.0.1:8123/**', r => { const f = __dirname + '/site/' + decodeURIComponent(new URL(r.request().url()).pathname).slice(1); if (f.includes('..') || !fs.existsSync(f)) return r.fulfill({ status: 404, body: '' }); return r.fulfill({ status: 200, body: fs.readFileSync(f), contentType: TY[f.split('.').pop()] || 'application/octet-stream' }); });
  await p.goto('http://127.0.0.1:8123/index.html#' + zone + (o.real ? '-real' : '-voxel'));
  if (process.env.LOW) p.evaluate(() => { const k = setInterval(() => { if (typeof GAME !== 'undefined' && GAME.opt) { GAME.opt.q = 'x'; window.__Q0 = { ...E.Q }; Object.assign(E.Q, { scale: .25, ms: 0, rs: .2, vs: .2, shOn: 0, }); window.__D0 = E.draw; E.draw = v => E.pre(v); clearInterval(k); } }, 30); }).catch(() => {});
  const t = Date.now(); while (Date.now() - t < (o.wait || 100000)) { const r = await p.evaluate(() => typeof APP !== 'undefined' && APP.ready).catch(() => false); if (r) break; if (err.length > 3 || err.some(e => e.startsWith("PAGE"))) break; await p.waitForTimeout(500); }
  await p.evaluate(() => { if (window.__D0) { E.draw = __D0; __D0 = null; } }).catch(() => {});
  return { b, c, p, err, sec: (Date.now() - t) / 1000 };
};
