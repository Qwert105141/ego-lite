// shared helper: open a zone and wait until ready
const { chromium } = require('playwright');
exports.open = async (zone, o = {}) => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const c = await b.newContext({ viewport: o.vp || { width: 960, height: 600 }, hasTouch: !!o.touch, isMobile: !!o.touch, deviceScaleFactor: 1 }); const p = await c.newPage(); const err = [];
  p.on('console', m => { if (m.type() === 'error') err.push(m.text().slice(0, 500)); }); p.on('pageerror', e => err.push('PAGE ' + (e.stack || e.message).slice(0, 700)));
  await p.goto('http://127.0.0.1:8123/index.html#' + zone + (o.real ? '-real' : '-voxel'));
  if (process.env.LOW) p.evaluate(() => { const k = setInterval(() => { if (typeof GAME !== 'undefined' && GAME.opt) { GAME.opt.q = 'x'; Object.assign(E.Q, { scale: .4, ms: 0, rs: .3, vs: .2 }); clearInterval(k); } }, 100); }).catch(() => {});
  const t = Date.now(); while (Date.now() - t < (o.wait || 100000)) { const r = await p.evaluate(() => typeof APP !== 'undefined' && APP.ready).catch(() => false); if (r) break; if (err.length > 3 || err.some(e => e.startsWith("PAGE"))) break; await p.waitForTimeout(500); }
  return { b, c, p, err, sec: (Date.now() - t) / 1000 };
};
