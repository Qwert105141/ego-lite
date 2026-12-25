// Loading and the main loop.
const APP = { ready: false, meta: null, world: null, tx: null };
(async () => {
  const $ = i => document.getElementById(i), fail = m => { UI.fail(m); };
  if (!E.gl) return fail('這個瀏覽器不支援 WebGL2，請更新瀏覽器，或改用 Chrome、Safari、Edge。');
  E.cv.addEventListener('webglcontextlost', e => { e.preventDefault(); fail('顯示卡記憶體不足，畫面中斷了。請重新整理，並在設定改用「省電」畫質。'); });
  const got = {}, total = ZONE.bytes[ZONE.id] || 6e6, bar = v => UI.bar(v), prog = () => bar(Math.min(.5, Object.values(got).reduce((a, b) => a + b, 0) / total * .5));
  const load = async f => { const res = await fetch(f); if (!res.ok) throw new Error(f + ' ' + res.status); const rd = res.body?.getReader(); if (!rd) return res.text(); const p = []; for (;;) { const { done, value } = await rd.read(); if (done) break; p.push(value); got[f] = (got[f] || 0) + value.length; prog(); } return new Blob(p).text(); };
  const unpack = async txt => { const a = JSON.parse(txt), bin = atob(a.slice(1).join('')), gz = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) gz[i] = bin.charCodeAt(i); if (self.DecompressionStream) return [a[0], new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())]; if (!self.fflate) await new Promise((r, j) => document.head.append(Object.assign(document.createElement('script'), { src: 'https://cdn.jsdelivr.net/npm/fflate@0.8.2/umd/index.js', onload: r, onerror: j }))); return [a[0], fflate.gunzipSync(gz)]; };
  const [t1, t2, src1, src2, t3, t4] = await Promise.all([load(ZONE.id + '-world.json'), load(ZONE.id + '-extra.json'), load('core.js'), load('real.js'), load('far.json'), load('routes.json')]), [[meta, raw], [m2, x2]] = await Promise.all([unpack(t1), unpack(t2)]);
  const tx = TEX.build(meta.names); tx.nat = ['grass', 'drygrass', 'dirt', 'stone'].reduce((a, n) => Math.max(a, tx.id[n]), 0) + .5; meta.waterLayer = tx.id.water; meta.railLayer = tx.id.rail; meta.roads = m2.roads; meta.furn = m2.furn; meta.link = m2.link; meta.courts = m2.courts; meta.rt = m2.rt; meta.lifts = m2.lifts;
  const [base, X] = decodeWorld(raw, meta, x2, m2); meta.port = m2.port; meta.waterId = tx.id.water; APP.far = await unpack(t3); APP.routes = JSON.parse(t4); const world = makeWorld(base, meta, X, m2); world.setCap(E.touch ? 300 : 420); Object.assign(APP, { meta, world, tx }); bar(.6);
  E.init(meta, world, tx); bar(.7); await new Promise(r => setTimeout(r)); await E.spawn(base, X, m2, src1 + src2, (navigator.hardwareConcurrency || 2) > 4 ? 2 : 1);
  FAR.init(APP.far, world); bar(.8); GAME.init(); UI.init(); const st = ZONE.state?.style ?? ZONE.style ?? SAVE.get().style ?? 0; E.setStyle(st); UI.style(E.style);
  let last = 0; const loop = t => { requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (document.hidden || window.__hold) return; GAME.frame(dt); }; requestAnimationFrame(loop);
  // another address in the same tab (#z3, #z3-real) opens that part of the port or changes the look
  addEventListener('hashchange', () => { if (ZONE.going) return; const h = location.hash.slice(1).split('-'); if (ZONE.T[h[0]] && h[0] !== ZONE.id) return location.reload(); const st = h.includes('real') ? 1 : h.includes('voxel') ? 0 : null; if (st !== null && st !== E.style) { E.setStyle(st); UI.style(E.style); } });
  const need = E.touch ? 220 : 330, tk = setInterval(() => { bar(Math.min(1, .8 + E.built / need * .2)); if (E.built >= need && (!E.style || E.gready)) { clearInterval(tk); APP.ready = true; UI.ready(); } }, 80);
})().catch(e => { console.error(e); UI.fail('載入時發生問題：' + (e.message || e) + '。請重新整理再試一次。'); });
