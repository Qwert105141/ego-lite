// Loading and the main loop. The whole port is one world: a small base file first, then pages of 512 m as the camera moves.
const APP = { ready: false, meta: null, world: null, tx: null };
(async () => {
  const $ = i => document.getElementById(i), fail = m => { UI.fail(m); };
  if (!E.gl) return fail('這個瀏覽器不支援 WebGL2，請更新瀏覽器，或改用 Chrome、Safari、Edge。');
  E.cv.addEventListener('webglcontextlost', e => { e.preventDefault(); fail('顯示卡記憶體不足，畫面中斷了。請重新整理，並在設定改用「省電」畫質。'); });
  const got = {}, total = 6.1e6, bar = v => UI.bar(v), prog = () => bar(Math.min(.5, Object.values(got).reduce((a, b) => a + b, 0) / total * .5));
  const load = async f => { const res = await fetch(f); if (!res.ok) throw new Error(f + ' ' + res.status); const rd = res.body?.getReader(); if (!rd) return res.text(); const p = []; for (;;) { const { done, value } = await rd.read(); if (done) break; p.push(value); got[f] = (got[f] || 0) + value.length; prog(); } return new Blob(p).text(); };
  const pic = src => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => j(new Error(src)); i.src = src; });
  const unpack = async txt => { const a = JSON.parse(txt), bin = atob(a.slice(1).join('')), gz = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) gz[i] = bin.charCodeAt(i); if (self.DecompressionStream) return [a[0], new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())]; if (!self.fflate) await new Promise((r, j) => document.head.append(Object.assign(document.createElement('script'), { src: 'https://cdn.jsdelivr.net/npm/fflate@0.8.2/umd/index.js', onload: r, onerror: j }))); return [a[0], fflate.gunzipSync(gz)]; };
  const sea = Promise.all([load('outer.json').then(unpack), pic('outer.jpg')]); sea.catch(() => 0); const src = Promise.all(['core.js', 'real.js', 'mb.js', 'page.js'].map(load)), [t1, t2, img] = await Promise.all([load('base.json'), load('routes.json'), pic('ground.jpg')]), [meta, raw] = await unpack(t1);
  let o = 0; for (const [k, n] of meta.cut) { meta[k] = raw.subarray(o, o + n); o += (n + 3) & ~3; } for (const k of ['door', 'room']) { const b = meta[k]; meta[k] = new Int32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); }
  const tx = TEX.build(meta.names); tx.nat = ['grass', 'drygrass', 'dirt', 'stone'].reduce((a, n) => Math.max(a, tx.id[n]), 0) + .5; meta.waterLayer = tx.id.water; meta.railLayer = tx.id.rail; meta.waterId = tx.id.water; meta.W = meta.D = WW; meta.tint = MAT.table(meta.names, tx).tint; meta.SHOP = DATA.SHOP; meta.shopNames = [...new Set((meta.port.pts?.shops || []).map(s => s.n.split(' ')[0]))];
  APP.routes = JSON.parse(t2); const world = makeWorld(meta); world.setCap(E.touch ? 300 : 420); Object.assign(APP, { meta, world, tx }); bar(.6);
  const [[om, ob], oi] = await sea; OUT.init(om, ob, world); E.init(meta, world, tx); E.OCEAN.init(oi); bar(.7); await new Promise(r => setTimeout(r)); const n = E.touch ? 2 : Math.max(2, Math.min(4, (navigator.hardwareConcurrency || 4) - 1)); await E.spawn((await src).join('\n'), n);
  // the houses of the far city come a little later, so that nobody has to wait for them
  const city = async k => { try { E.outlines((await unpack(await load('outl.json')))[1].slice()); } catch (e) { if (k) setTimeout(city, 2500, k - 1); } }; city(4);
  E.FARV.picture(img, meta.wm); FAR.init(world); bar(.8); GAME.init(); UI.init(); const st = ZONE.style ?? SAVE.get().style ?? (E.touch ? 0 : 1); E.setStyle(st); UI.style(E.style);
  let last = 0; const loop = t => { requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (document.hidden || window.__hold) return; GAME.frame(dt); }; requestAnimationFrame(loop);
  // #z3 or #z3-real in the address only says where to begin and in which look; later changes move the player on the same map
  addEventListener('hashchange', () => { const h = location.hash.slice(1).split('-'), st = h.includes('real') ? 1 : h.includes('voxel') ? 0 : null; if (st !== null && st !== E.style) { E.setStyle(st); UI.style(E.style); } if (ZONE.T[h[0]] && h[0] !== ZONE.id && APP.ready) GAME.hop(h[0]); });
  const need = E.touch ? 220 : 330, tk = setInterval(() => { bar(Math.min(1, .8 + E.built / need * .2)); if (E.built >= need && (!E.style || E.gready)) { clearInterval(tk); APP.ready = true; UI.ready(); } }, 80);
})().catch(e => { console.error(e); UI.fail('載入時發生問題：' + (e.message || e) + '。請重新整理再試一次。'); });
