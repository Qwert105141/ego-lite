// The waters around Kaohsiung: names, limits, lanes and anchorages for the chart, the HUD and the missions. Place names and positions are real; the two limit lines are drawn
// 12 and 24 nautical miles off the coast of this map and are a sketch, as are lanes and anchorages. The base and everything that happens around it are made up.
const WATERS = (() => {
  const L12 = [[-27717,-28544],[-26752,-22328],[-25136,-16768],[-23878,-10880],[-21632,-5942],[-20042,-384],[-19169,6016],[-17477,11392],[-15079,16256],[-13245,21632],[-10701,26240],[-9057,31104],[-9444,37760],[-8073,43648],[-5657,48256],[-2357,52096],[31164,51840],[34432,52254]], L24 = [[-45952,-5455],[-43687,-384],[-41970,4992],[-40832,11067],[-39180,16512],[-37248,21806],[-35028,26752],[-33025,31872],[-31722,37760],[-30959,44160],[-29480,49792],[-28537,52352]];
  // name, x, z, kind: h harbour, i island, t town on the coast, w water
  const P = [['高雄第一港口', 3000, 3300, 'h'], ['高雄第二港口', 7000, 11050, 'h'], ['洲際貨櫃中心', 8100, 12900, 'h'], ['左營', 3900, -5600, 't'], ['蚵仔寮漁港', 2200, -8650, 'h'], ['彌陀', 400, -14000, 't'], ['永安液化天然氣港', -3650, -18400, 'h'], ['興達港', -3700, -24000, 'h'], ['鳳鼻頭漁港', 11900, 15000, 'h'], ['林園中芸漁港', 18500, 18200, 'h'], ['高屏溪口', 19500, 19500, 'w'], ['東港', 21600, 20700, 'h'], ['大鵬灣', 24600, 22100, 'w'], ['枋寮', 35000, 30500, 't'], ['小琉球', 14400, 34300, 'i'], ['高屏海底峽谷', 13200, 26500, 'w'], ['台灣海峽', -30000, -20000, 'w'], ['南海方向', -18000, 44000, 'w'], ['巴士海峽方向', 22000, 46500, 'w']];
  const BASE_ = { n: '鐵錨海上平台', x: 1256, z: 7094, r: 2600 };
  const ZN = [['一港口外錨泊區', -600, 2300, 1500], ['二港口外錨泊區', 3600, 12600, 1500], ['小琉球北錨泊區', 9800, 29600, 1900], ['永安外海錨泊區', -8600, -17800, 1700], ['漁船作業區', -3800, -9600, 2600], ['射擊演習區', -9000, 15500, 3400], ['潛艦操演深水區', 1200, 33000, 4200]];
  const LANE = [['南北沿岸航路', [[-17500, -30700], [-13500, -12000], [-9500, 4000], [-4200, 19000], [4500, 33000], [7600, 51000]]], ['一港口進港航道', [[-7300, 3900], [-1500, 3350], [2700, 3310]]], ['二港口進港航道', [[-2000, 15800], [3000, 12300], [6900, 11300]]], ['小琉球交通船航線', [[21000, 21300], [18600, 27500], [15300, 32600]]]];
  // which side of the lines a place lies on: 0 inside 12 miles, 1 between the lines, 2 outside. The lines run from north to south, so the crossing at the same z decides
  const side = (L, x, z) => { for (let i = 0; i + 1 < L.length; i++) { const a = L[i], b = L[i + 1]; if (z >= a[1] && z <= b[1]) return x < a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] || 1); } return false; };
  const belt = (x, z) => side(L24, x, z) ? 2 : side(L12, x, z) ? 1 : 0;
  // the name of the water somebody is on
  function at(x, z) {
    if (Math.hypot(x - BASE_.x, z - BASE_.z) < BASE_.r) return '鐵錨海上平台海域'; for (const [n, a, b, r] of ZN) if (Math.hypot(x - a, z - b) < r) return n; const q = belt(x, z); let b = null, bd = 4200; for (const p of P) { const d = Math.hypot(x - p[1], z - p[2]); if (d < bd && p[3] !== 'w') { bd = d; b = p; } } if (b) return b[0] + (b[3] === 'i' ? '周邊海域' : '外海');
    return q === 2 ? '24 浬線外' : q === 1 ? '鄰接區（12 至 24 浬）' : z < -2500 ? '高雄北部外海' : z > 15500 ? x > 9000 ? '高屏外海' : '高雄西南外海' : '高雄港外海';
  }
  let img = null; const SQ = [-46080, -30720, 81920];
  const pic = f => { if (!img) { img = new Image(); img.src = 'chart.jpg'; } if (img.complete) return img.naturalWidth ? img : null; if (f) img.addEventListener('load', f, { once: true }); return null; };
  // a piece of the chart in a box of a canvas
  function paint(g, x, z, a, b, dx, dy, dw, dh) { const I = pic(); if (!I) return false; const k = I.naturalWidth / SQ[2], X0 = Math.max(x, SQ[0]), Z0 = Math.max(z, SQ[1]), X1 = Math.min(x + a, SQ[0] + SQ[2]), Z1 = Math.min(z + b, SQ[1] + SQ[2]); if (X1 > X0 && Z1 > Z0) g.drawImage(I, (X0 - SQ[0]) * k, (Z0 - SQ[1]) * k, (X1 - X0) * k, (Z1 - Z0) * k, dx + (X0 - x) / a * dw, dy + (Z0 - z) / b * dh, (X1 - X0) / a * dw, (Z1 - Z0) / b * dh); return true; }
  // lines and names over it; m turns world metres into canvas pixels, u is the size of a pixel of the page
  function over(g, m, u, o = {}) {
    const line = (L, c, w, d) => { g.beginPath(); L.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](...m(...p))); g.setLineDash(d.map(v => v * u)); g.lineWidth = w * u; g.strokeStyle = c; g.stroke(); g.setLineDash([]); }, font = (s, b) => g.font = `${b || 600} ${s * u}px "PingFang TC","Noto Sans TC",sans-serif`;
    // names are put down in the order of their weight; one that would lie over another tries the other sides and is left out if none is free
    const bx = [], put = (t, x, y, c, near) => { const w = g.measureText(t).width + 5 * u, h = parseFloat(g.font.split(' ')[1]) * 1.25, r = 6 * u; for (const [p, q] of near ? [[x + w / 2 + r, y], [x - w / 2 - r, y], [x, y - h / 2 - r], [x, y + h / 2 + r]] : [[x, y], [x, y - h], [x, y + h], [x, y - 2 * h], [x, y + 2 * h]]) { const b = [p - w / 2, q - h / 2, w, h]; if (b[0] < 2 || b[1] < 2 || b[0] + w > g.canvas.width - 2 || b[1] + h > g.canvas.height - 2 || bx.some(o => b[0] < o[0] + o[2] && o[0] < b[0] + w && b[1] < o[1] + o[3] && o[1] < b[1] + h)) continue; bx.push(b); g.lineWidth = 3.2 * u; g.strokeStyle = '#f4f8f4cc'; g.lineJoin = 'round'; g.strokeText(t, p, q); g.fillStyle = c; g.fillText(t, p, q); return; } }; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [n, L] of LANE) line(L, '#7a4f9cb0', 1.6, [7, 5]); line(L24, '#b0472fb0', 1.4, [3, 4]); line(L12, '#b0472f', 2.2, [10, 4]);
    const zn = []; for (const [n, x, z, r] of ZN) { const [a, b] = m(x, z), q = m(x + r, z)[0] - a; g.beginPath(); g.arc(a, b, q, 0, 6.3); g.setLineDash([4 * u, 4 * u]); g.lineWidth = 1.2 * u; g.strokeStyle = '#3a5d86c0'; g.stroke(); g.setLineDash([]); if (q > 7 * u) zn.push([n, a, b]); }
    { const [a, b] = m(BASE_.x, BASE_.z), q = Math.max(6 * u, m(BASE_.x + BASE_.r, 0)[0] - a); g.beginPath(); g.arc(a, b, q, 0, 6.3); g.fillStyle = '#1f6f5a30'; g.fill(); g.lineWidth = 2 * u; g.strokeStyle = '#1f6f5a'; g.stroke(); bx.push([a - q * .8, b - q * .8, q * 1.6, q * 1.6]); font(12.5, 700); put(BASE_.n, a - q - 5 * u - g.measureText(BASE_.n).width / 2, b, '#14503f'); }
    const dots = P.filter(p => p[3] !== 'w').map(([n, x, z]) => [n, ...m(x, z)]); for (const [, a, b] of dots) { g.beginPath(); g.arc(a, b, 2.6 * u, 0, 6.3); g.fillStyle = '#2b2622'; g.fill(); bx.push([a - 3 * u, b - 3 * u, 6 * u, 6 * u]); }
    font(11.5, 700); for (const [n, a, b] of dots) put(n, a, b, '#2b2622', 1); font(12); for (const [n, x, z, t] of P) if (t === 'w') put(n, ...m(x, z), '#38678c'); font(10.5); { const q = m(...L12[8]); put('12 浬線（示意）', q[0], q[1], '#9a3820'); } { const q = m(...L24[9]); put('24 浬線（示意）', q[0] + 34 * u, q[1], '#9a3820'); } for (const [n, a, b] of zn) put(n, a, b, '#2f4f74');
  }
  return { L12, L24, P, ZN, LANE, BASE: BASE_, SQ, belt, at, pic, paint, over };
})();
