// Loading and the main loop.
const APP = { ready: false, meta: null, world: null, tx: null };
(async () => {
  const $ = i => document.getElementById(i), fail = m => { UI.fail(m); };
  if (!E.gl) return fail('這個瀏覽器不支援 WebGL2，請更新瀏覽器，或改用 Chrome、Safari、Edge。');
  E.cv.addEventListener('webglcontextlost', e => { e.preventDefault(); fail('顯示卡記憶體不足，畫面中斷了。請重新整理，並在設定改用「省電」畫質。'); });
  const got = {}, total = 3.6e6, bar = v => UI.bar(v), prog = () => bar(Math.min(.3, Object.values(got).reduce((a, b) => a + b, 0) / total * .3));
  const load = async f => { const res = await fetch(f); if (!res.ok) throw new Error(f + ' ' + res.status); const rd = res.body?.getReader(); if (!rd) return res.text(); const p = []; for (;;) { const { done, value } = await rd.read(); if (done) break; p.push(value); got[f] = (got[f] || 0) + value.length; prog(); } return new Blob(p).text(); };
  const [t1, t3, src1, src2, t4] = await Promise.all([load('base.json'), load('outer.json'), load('core.js'), load('real.js'), load('roads.json')]), meta = JSON.parse(t1); COAST.init(...await CITY.unpack(t3)); ROADS.init(meta, JSON.parse(t4));
  const tx = TEX.build(meta.names); tx.nat = ['grass', 'drygrass', 'dirt', 'stone'].reduce((a, n) => Math.max(a, tx.id[n]), 0) + .5; meta.waterLayer = tx.id.water; meta.railLayer = tx.id.rail; meta.waterId = tx.id.water;
  const world = makeWorld(meta, { W: 2048, D: E.touch ? 2048 : 4096, sdf: 1 }); world.setCap(E.touch ? 300 : 420); Object.assign(APP, { meta, world, tx }); bar(.3);
  E.init(meta, world, tx); STREET.init(); STUDIO.init(); CITY.init(world, meta.packs); bar(.4); await new Promise(r => setTimeout(r)); await E.spawn(src1 + src2, (navigator.hardwareConcurrency || 2) > 4 ? 2 : 1);
  // the packs around the starting point first
  const at = { x: 640, z: 2700 }; for (;;) { CITY.update(at.x, at.z); bar(.4 + .4 * (1 - CITY.left / Math.max(1, CITY.total))); if (!CITY.left) break; if (CITY.err > 12) throw new Error('地圖資料下載不完整'); await new Promise(r => setTimeout(r, 60)); }
  GAME.init(); UI.init(); const h = (location.hash || '').slice(1); const st = h === 'real' ? 1 : h === 'voxel' ? 0 : SAVE.get().style2 ?? 1; E.setStyle(st); UI.style(E.style);
  let last = 0; const loop = t => { requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (document.hidden || window.__hold) return; GAME.frame(dt); }; requestAnimationFrame(loop);
  const need = E.touch ? 220 : 330, tk = setInterval(() => { bar(Math.min(1, .8 + E.built / need * .2)); if (E.built >= need && (!E.style || E.gready)) { clearInterval(tk); APP.ready = true; UI.ready(); } }, 80);
})().catch(e => { console.error(e); UI.fail('載入時發生問題：' + (e.message || e) + '。請重新整理再試一次。'); });
