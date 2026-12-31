// Weather, light, wet ground, fog, colour, scattered objects and every material: kept, applied and shown in one place.
const LOOK = (() => {
  const $ = i => document.getElementById(i), O = FX.O, FX0 = { ...O, shc: [...O.shc], hic: [...O.hic] }; let U, st = {}, cmpOn = 0, X0, M0 = {};
  const HOURS = [12, 17.6, 21, 7], TONE = { ca: ['冷青與琥珀', [-.030, .010, .034], [.050, .012, -.052]], gold: ['暖金', [.012, .004, -.006], [.060, .030, -.050]], moon: ['月光藍', [-.020, .000, .050], [-.010, .006, .020]], neon: ['港夜霓虹', [.018, -.012, .046], [.052, -.006, .010]], plain: ['只加對比', [0, 0, 0], [0, 0, 0]] };
  // whole atmospheres: hour, weather, settings of light and colour that differ from the usual ones
  const SC = [['晴朗早晨', 7, 'clear'], ['晴朗中午', 12, 'clear'], ['晴朗黃昏', 17.6, 'clear'], ['晴朗夜晚', 21, 'clear'], ['陰天', 12, 'cloud'], ['雨後早晨', 7.4, 'after'], ['雨後黃昏', 17.9, 'after'], ['雨後夜晚', 21, 'after'], ['午後大雨', 14, 'rain'], ['雨夜', 21, 'rain'], ['晨霧', 6.6, 'fog'], ['霧夜', 21, 'fog'], ['沙塵午後', 15, 'dust'], ['沙塵夜晚', 20.5, 'dust']];
  const OFF = { lights: 'off', beams: 0, refl: 0, grade: 0, bloom: 0 };
  // the six steps of dressing the scene, one on top of the other
  const STEP = [
    ['物件', '陰天的漫射光，沒有積水、燈光與調色，只看場景裡多了哪些東西。', () => set(12, 'cloud', { ...OFF })],
    ['材質', '同樣的陰天，切到現實風，每樣東西都是基礎色、法線、粗糙度三張貼圖。', () => { U.style(1); set(12, 'cloud', { ...OFF }); }],
    ['雨後倒影', '路面剛下過雨。鏡頭會往下帶，看完倒影再回到原位。', () => { set(12, 'after', { ...OFF, refl: 1 }, { ovc: .9 }); peek(); }],
    ['開燈', '路燈、窗戶、招牌、車燈和燈籠全部打開，地上的倒影跟著亮。', () => set(21, 'after', { lights: 'on', beams: 0, grade: 0 })],
    ['霧雨光束', '沿用同樣的燈位，空氣裡有雨和霧，光束遇到東西會被擋住。', () => set(21, 'rain', { lights: 'on', grade: 0 }, { mist: .26 })],
    ['調色', '陰影偏冷青、燈光偏琥珀。停在同一個畫面，左右拉動比較前後。', () => { set(21, 'rain', { lights: 'on', grade: 1 }, { mist: .26 }); setTimeout(() => compare(), 400); }]
  ];
  const keep = () => { st = { ...st, h: E.hour, wx: E.wx, wt: { ...E.wt }, fx: { grade: O.grade, bloom: O.bloom, refl: O.refl, pud: O.pud, lights: O.lights, beams: O.beams, expo: O.expo, tone: st.tone || 'ca' }, on: SCAT.on, den: SCAT.dens }; SAVE.put({ look: st }); };
  function fx(o) { Object.assign(O, o); }
  function set(h, wx, f = {}, wt) { fx({ ...FX0, shc: O.shc, hic: O.hic, ...f }); E.setWx(wx, 1); if (wt) E.tune(wt, 1); E.setHour(h, 1); keep(); }
  const tone = k => { const t = TONE[k] || TONE.ca; st.tone = k; O.shc = t[1]; O.hic = t[2]; };
  const peek = () => { UI.close(); if (!GAME.playing) { $('start').hidden = true; GAME.start('free'); setTimeout(() => GAME.peek(), 1600); } else GAME.peek(); };
  // ---------- the same instant with and without the grade ----------
  function compare(v = .5) {
    if (!GAME.playing) { U.toast('先進入港區，才有畫面可以比較'); return; } UI.close(); GAME.paused = true; cmpOn = 1; E.freeze(1); if (!O.grade) O.grade = 1; const d = $('cmp'); d.hidden = false; document.body.classList.add('cine'); document.exitPointerLock?.();
    d.textContent = ''; const r = Object.assign(document.createElement('input'), { type: 'range', min: 0, max: 1, step: .005, value: v }); r.setAttribute('aria-label', '左右拉動，比較調色前後'); const at = x => { r.value = x; O.split = +x; }; r.oninput = () => at(r.value);
    const b = U.el('div', 'row'); b.append(U.btn('調色前', () => at(1)), U.btn('左右各半', () => at(.5)), U.btn('調色後', () => at(0)), U.btn('完成', done, 'tile hot')); d.append(U.el('p', '', '畫面停在同一秒。白線左邊是調色前，右邊是調色後。'), r, b); at(v);
  }
  function done() { if (!cmpOn) return; cmpOn = 0; O.split = 0; E.freeze(0); $('cmp').hidden = true; document.body.classList.remove('cine'); GAME.paused = false; keep(); E.cv.focus({ preventScroll: true }); }

  // ---------- panel: weather and light ----------
  const hm = h => `${String(Math.floor(h) % 24).padStart(2, '0')}:${String(Math.round(h % 1 * 60)).padStart(2, '0')}`;
  function pane(p) {
    const { el, btn, seg } = U, again = () => { const y = $('pane').scrollTop; UI.show('light'); $('pane').scrollTop = y; }, h3 = t => p.append(el('h3', '', t)), row = (n, ...c) => { const r = el('div', 'set'); r.append(el('span', '', n), ...c); p.append(r); return r; };
    const rng = (n, get, put, a = 0, b = 1, fmt = v => Math.round(v * 100) + '%', s = .01) => { const i = el('input'), t = el('span', 'num', fmt(get())), q = el('div', 'rg'); i.type = 'range'; i.min = a; i.max = b; i.step = s; i.value = get(); i.setAttribute('aria-label', n); i.oninput = () => { put(+i.value); t.textContent = fmt(+i.value); keep(); }; q.append(i, t); row(n, q); return i; };
    const pick = (n, L, cur, f, re) => row(n, seg(L, cur, v => { f(v); keep(); re && again(); }));
    h3('六個步驟，一次加一層'); const g = el('div', 'steps'); STEP.forEach(([n, d, f], i) => { const b = btn('', () => { f(); if (!$('menu').hidden) again(); }, ''); b.append(el('b', '', `${i + 1}　${n}`), el('small', '', d)); g.append(b); }); p.append(g);
    h3('整套情境'); const c = el('div', 'chips'); for (const [n, h, wx] of SC) { const b = btn(n, () => { set(h, wx, {}); again(); }, ''); b.setAttribute('aria-pressed', E.wx === wx && Math.abs(E.hour - h) < .06); c.append(b); } p.append(c);
    h3('時間'); pick('時段', [[3, '早晨'], [0, '中午'], [1, '黃昏'], [2, '夜晚']], HOURS.indexOf(E.hour) < 0 ? -1 : HOURS.indexOf(E.hour), v => E.setHour(HOURS[v], 1), 1); rng('時刻', () => E.hour, v => E.setHour(v, 1), 0, 23.75, hm, .25);
    h3('天氣'); const wr = el('div', 'chips'); for (const k in E.WX) { const b = btn(E.WX[k].n, () => { E.setWx(k, 1); keep(); again(); }, ''); b.setAttribute('aria-pressed', E.wx === k); wr.append(b); } p.append(wr);
    for (const [k, n] of [['ovc', '雲量'], ['rain', '雨勢'], ['mist', '霧'], ['dust', '沙塵'], ['wet', '地面潮濕']]) rng(n, () => E.wt[k], v => E.tune({ [k]: v }, 1)); rng('積水面積', () => O.pud, v => O.pud = v, 0, 1.6);
    h3('倒影'); pick('地面與水面倒影', [[1, '開'], [0, '關']], +!!O.refl, v => O.refl = v); row('腳下的倒影', btn('鏡頭往下看', () => { if (E.wt.wet < .5) E.tune({ wet: 1 }, 1); O.refl = 1; keep(); peek(); }));
    h3('燈光'); pick('路燈、窗戶、招牌', [['auto', '天黑自動亮'], ['on', '全開'], ['off', '全關']], O.lights, v => O.lights = v); pick('空氣中的光束', [[1, '開'], [0, '關']], +!!O.beams, v => O.beams = v); rng('光暈', () => O.bloom, v => O.bloom = v, 0, 2); rng('曝光', () => O.expo, v => O.expo = v, .5, 1.6);
    h3('調色'); const tn = el('div', 'chips'); for (const k in TONE) { const b = btn(TONE[k][0], () => { tone(k); if (!O.grade) O.grade = 1; keep(); again(); }, ''); b.setAttribute('aria-pressed', !!O.grade && (st.tone || 'ca') === k); tn.append(b); } p.append(tn); rng('濃度', () => O.grade, v => O.grade = v); row('同一秒的前後對照', btn('開始對照', () => compare()));
    h3('主角與物件'); pick('主角', [[1, '完整細節'], [0, '簡單方塊']], GAME.opt.hero, v => { GAME.opt.hero = v; SAVE.put({ opt: { ...GAME.opt } }); }); pick('街頭物件', [[1, '全部'], [.5, '一半'], [.2, '少量'], [0, '不放']], SCAT.on ? SCAT.dens : 0, v => { SCAT.on = v > 0 ? 1 : 0; if (v) SCAT.dens = v; }, 0);
    p.append(el('p', '', `目前畫面附近有 ${SCAT.count.toLocaleString('zh-TW')} 件，共 ${Object.values(SCAT.kinds).filter(q => q.n).length} 種。每種只有一份網格，用實例重複畫出來。`)); list(p); row('全部設定', btn('恢復原本', () => { fx({ ...FX0 }); st = {}; SCAT.on = 1; SCAT.dens = 1; for (const k in M0) MAT.M[k] = [...M0[k]]; MAT.X.forEach((x, i) => Object.assign(x, X0[i])); E.relut(); E.remat(); E.unpaint(); set(17.9, 'after', {}); again(); }));
  }
  // what stands around in the real place, by group
  const BIG = { 建築外牆與屋頂: ['招牌', '遮雨棚', '冷氣', '管線', '屋頂'], 店家與廟口: ['立牌', '燈籠', '桌椅', '攤車', '雜物'], 植物: ['盆栽', '花槽', '灌木', '草叢', '海岸植物'], 道路與廣場: ['路燈', '電線桿', '標誌', '站牌', '告示', '車阻', '護欄', '交通錐', '箱體', '消防栓', '郵筒', '垃圾桶', '座椅', '停車'], 車輛: ['機車', '自行車'], 碼頭與漁港: ['碼頭', '漁港', '貨物', '海岸'], 動物: ['動物'] };
  function list(p) {
    const { el } = U, d = el('details'), G = {}; d.append(el('summary', '', '物件清單')); for (const k in SCAT.D) { const q = SCAT.D[k], b = Object.keys(BIG).find(x => BIG[x].includes(q.g)) || '其他', n = q.n.replace(/「.*」|[ 　]?[A-Z0-9]$/g, ''), r = (G[b] ||= {})[n] ||= [0, 0]; r[0]++; r[1] += SCAT.kinds[k]?.n || 0; }
    d.append(el('p', '', '數字是目前畫面附近的件數。樓房、廟、倉庫、貨櫃堆、起重機、船、輕軌、路樹、路燈和地標本來就在地圖上，下面是另外鋪上去的。')); for (const g of [...Object.keys(BIG), '其他']) { if (!G[g]) continue; d.append(el('h4', '', g)); const t = el('div', 'tag'); for (const n in G[g]) t.append(el('span', G[g][n][1] ? 'on' : '', n + (G[g][n][1] ? ` ${G[g][n][1]}` : ''))); d.append(t); } p.append(d);
  }

  // ---------- panel: materials ----------
  let kind = 's', cur = null, xi = 1;
  // surfaces under a grid of rays through the picture, most seen first
  function seen() { const V = GAME.V, n = {}, q = Math.tan(V.fov * Math.PI / 360), a = innerWidth / innerHeight; if (!GAME.playing) return []; for (let j = -4; j <= 4; j++) for (let i = -6; i <= 6; i++) { const d = [0, 1, 2].map(k => V.F[k] + V.R[k] * i / 6.5 * q * a + V.U[k] * j / 4.5 * q), l = Math.hypot(...d), h = SIM.ray([V.x, V.y, V.z], d.map(v => v / l), 220); if (!h) continue; let id = h.v; const g = APP.world; if (h.n && h.n[1] > .5 && Math.abs(h.y - g.HG(h.z * APP.meta.W + h.x)) < 2) id = g.S(h.z * APP.meta.W + h.x) || id; n[id] = (n[id] || 0) + 1; } return Object.keys(n).map(Number).sort((x, y) => n[y] - n[x]); }
  const hexOf = c => '#' + c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
  function mats(p, NM, used) {
    const { el, btn, seg, cvs, job } = U, nm = i => APP.meta.names[i], lab = i => NM[nm(i)] || nm(i), real = E.style === 1; if (real) E.needReal(); const again = () => { const y = $('pane').scrollTop; UI.show('mat'); $('pane').scrollTop = y; };
    const row = (n, ...c) => { const r = el('div', 'set'); r.append(el('span', '', n), ...c); p.append(r); }, sw = (q, id, m) => job(() => E.swatch(q.getContext('2d'), id, real ? 1 : 0, 1, .4, m));
    p.append(seg([['s', '建築與地面'], ['x', '人物、車輛與物件']], kind, v => { kind = v; again(); })); const slider = (n, v, f) => { const i = el('input'); i.type = 'range'; i.min = 0; i.max = 1; i.step = .01; i.value = v; i.setAttribute('aria-label', n); const t = el('span', 'num', (+v).toFixed(2)); i.oninput = () => { t.textContent = (+i.value).toFixed(2); f(+i.value); }; const q = el('div', 'rg'); q.append(i, t); row(n, q); };
    if (kind === 'x') {
      const x = MAT.X[xi]; p.append(el('h3', '', x.n)); if (!real) { p.append(el('p', '', '這些材質貼圖用在現實風。'), btn('切到現實風', () => { U.style(1); again(); }, 'tile hot')); }
      const put = () => { st.xm ||= {}; st.xm[xi] = [x.t, x.ro, x.me]; E.remat(); keep(); }; slider('粗糙度（越低越亮）', x.ro, v => { x.ro = v; put(); }); row('裸露金屬', seg([[0, '不是'], [1, '是']], x.me, v => { x.me = v; put(); }));
      p.append(el('h3', '', '換成這種材質')); const g = el('div', 'mats'); MAT.L.forEach((l, i) => { const b = btn('', () => { x.t = l[0]; put(); again(); }, ''), q = cvs(88, 88); b.append(q, document.createTextNode(l[2])); b.setAttribute('aria-pressed', x.t === l[0]); g.append(b); if (real) sw(q, 1, [l[0], x.ro, x.me, '#b9b4aa']); else q.hidden = true; }); p.append(g);
      p.append(el('h3', '', '全部物件材質')); const c = el('div', 'chips'); MAT.X.forEach((y, i) => { if (!y.on) return; const b = btn(y.n, () => { xi = i; UI.show('mat'); }, ''); b.setAttribute('aria-pressed', i === xi); c.append(b); }); p.append(c); return;
    }
    const see = seen().filter(i => NM[nm(i)]), ids = [...new Set([...see, ...used])]; if (cur === null || !ids.includes(cur)) cur = see[0] ?? ids[0]; const id = cur, n = nm(id), m = MAT.M[n] ||= ['plaster', .8]; M0[n] ||= [...m];
    p.append(el('h3', '', see.length ? '畫面裡的材質' : '附近的材質')); const c = el('div', 'chips'); for (const i of (see.length ? see : ids).slice(0, 18)) { const b = btn(lab(i), () => { cur = i; again(); }, ''); b.setAttribute('aria-pressed', i === id); c.append(b); } p.append(c);
    p.append(el('h3', '', lab(id))); const big = cvs(300, 170); big.className = 'bigsw'; p.append(big); sw(big, id);
    if (real) {
      const L = MAT.L[MAT.I[m[0]]], put = () => { (st.mats ||= {})[n] = [...m]; E.relut(); keep(); sw(big, id); }; p.append(el('p', '', `現在是「${L[2]}」，貼圖每 ${L[1]} 公尺重複一次，固定在世界座標上。`)); slider('粗糙度（越低越亮）', m[1] ?? .8, v => { m[1] = v; put(); }); row('裸露金屬', seg([[0, '不是'], [1, '是']], m[2] ? 1 : 0, v => { m[2] = v; put(); }));
      const ci = el('input'); ci.type = 'color'; ci.value = m[3] || hexOf(E.tintOf(id)); ci.setAttribute('aria-label', '底色'); ci.oninput = () => { m[3] = ci.value; put(); }; row('底色', ci); row('這個表面', btn('恢復原本', () => { MAT.M[n] = [...M0[n]]; if (st.mats) delete st.mats[n]; E.relut(); keep(); again(); }));
      p.append(el('h3', '', '換成這種材質')); const g = el('div', 'mats'); MAT.L.forEach(l => { const b = btn('', () => { m[0] = l[0]; put(); again(); }, ''), q = cvs(88, 88); b.append(q, document.createTextNode(l[2])); b.setAttribute('aria-pressed', m[0] === l[0]); g.append(b); sw(q, id, [l[0], m[1], m[2], m[3] || hexOf(E.tintOf(id))]); }); p.append(g);
    } else {
      p.append(el('p', '', '方塊風用 16 × 16 像素貼圖。選一種就會換掉畫面裡所有同類的表面。')); row('這個表面', btn('恢復原本', () => { E.paint(id, id); if (st.vox) delete st.vox[n]; keep(); again(); })); p.append(el('h3', '', '換成這種貼圖')); const g = el('div', 'mats'); for (const i of Object.keys(NM).map(k => APP.world.ID[k]).filter(i => i !== undefined && !/^win_|water|ghost/.test(nm(i)))) { const b = btn('', () => { E.paint(id, i); (st.vox ||= {})[n] = nm(i); keep(); again(); }, ''), q = cvs(88, 88); b.append(q, document.createTextNode(lab(i))); b.setAttribute('aria-pressed', (st.vox?.[n] || n) === nm(i)); g.append(b); sw(q, i, 'own'); } p.append(g);
    }
    p.append(el('h3', '', '附近載入的全部表面')); const a = el('div', 'chips'); for (const i of ids) { const b = btn(lab(i), () => { cur = i; UI.show('mat'); }, ''); b.setAttribute('aria-pressed', i === id); a.append(b); } p.append(a);
  }
  // ---------- at start: what was chosen last time, or the harbour just after rain ----------
  function init(u) {
    U = u; X0 = MAT.X.map(x => ({ t: x.t, ro: x.ro, me: x.me })); st = SAVE.get().look || {}; try {
      for (const k in st.mats || {}) if (MAT.M[k] && MAT.I[st.mats[k][0]] !== undefined) { M0[k] = [...MAT.M[k]]; MAT.M[k] = [...st.mats[k]]; } for (const i in st.xm || {}) if (MAT.X[i] && MAT.I[st.xm[i][0]] !== undefined) [MAT.X[i].t, MAT.X[i].ro, MAT.X[i].me] = st.xm[i]; for (const k in st.vox || {}) { const a = APP.world.ID[k], b = APP.world.ID[st.vox[k]]; if (a !== undefined && b !== undefined) E.paint(a, b); }
      if (st.fx) { const { tone: t, ...f } = st.fx; fx(f); tone(t); } if (st.den) SCAT.dens = st.den; if (st.on === 0) SCAT.on = 0;
    } catch { st = {}; } E.setWx(st.wx || 'after', 1); if (st.wt) E.tune(st.wt, 1); E.setHour(st.h ?? 17.9, 1); E.relut(); E.remat();
  }
  return { init, pane, mats, compare, done, set, tone, peek, keep, seen, STEP, SC, TONE, HOURS, get cmp() { return cmpOn; }, get st() { return st; } };
})();
