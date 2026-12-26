// The port is loaded one zone at a time. This file knows where the zones lie, which one to open, and how to carry the player over a border.
// Global metres: x east of 120.25 E, z south of 22.64 N. Local metres inside a zone start at its north-west corner.
const ZONE = (() => {
  const T = {
    z1: { n: '一港口・哈瑪星・駁二・亞洲新灣區', s: '一港口、駁二', x: 1280, z: 1488, W: 3968, D: 2416, at: '大港橋' },
    z2: { n: '中島・夢時代・旗津中段', s: '中島、夢時代', x: 2240, z: 3904, W: 3712, D: 2240, at: '夢時代' },
    z3: { n: '前鎮漁港・過港隧道・第二至第四貨櫃中心', s: '前鎮漁港、過港隧道', x: 4096, z: 6144, W: 3840, D: 2816, at: '前鎮漁港' },
    z4: { n: '二港口・第五與第六貨櫃中心・造船廠', s: '二港口、五櫃六櫃', x: 5184, z: 8960, W: 4064, D: 2336, at: '高雄港塔台' },
    z5: { n: '洲際貨櫃中心・第七貨櫃中心', s: '洲際、第七貨櫃中心', x: 4544, z: 11296, W: 3840, D: 2240, at: '第七貨櫃中心' },
    z6: { n: '洲際二期北端・外海防波堤', s: '洲際外堤', x: 3616, z: 9344, W: 1568, D: 1952, at: '洲際二期散裝倉' },
    z7: { n: '西子灣・第一港口防波堤', s: '西子灣、一港口外堤', x: 448, z: 496, W: 1344, D: 2400, at: '西子灣海水浴場' },
    z8: { n: '鐵錨島海軍基地（虛構）', s: '鐵錨島海軍基地', x: 1568, z: 9344, W: 2048, D: 1952, at: '基地司令部' } };
  for (const k in T) T[k].id = k;
  const KEY = 'kh-cross', ss = f => { try { return f(sessionStorage); } catch { return null; } }, ls = f => { try { return f(localStorage); } catch { return null; } };
  const read = () => { for (const f of [() => ss(s => s.getItem(KEY)), () => ls(s => s.getItem(KEY)), () => window.name]) { try { const d = JSON.parse(f() || 'null'); if (d && d.kh && T[d.to]) return d; } catch {} } return null; };
  const wipe = () => { ss(s => s.removeItem(KEY)); ls(s => s.removeItem(KEY)); try { if (window.name.includes('"kh"')) window.name = ''; } catch {} };
  // what to open: a crossing under way, then the address, then the zone of the last visit
  let state = read(); if (state && Math.abs(Date.now() - state.t) > 9e4) state = null; const pic = ss(s => s.getItem(KEY + '-pic')); wipe(); ss(s => s.removeItem(KEY + '-pic'));
  const h = (location.hash || '').slice(1).split('-'), last = ls(s => JSON.parse(s.getItem('kh-open-world') || '{}').zone);
  const id = state ? state.to : T[h[0]] ? h[0] : T[last] ? last : 'z1', Z = T[id], style = h.includes('real') ? 1 : h.includes('voxel') ? 0 : null;
  const inside = (z, gx, gz, m = 0) => gx >= z.x + m && gz >= z.z + m && gx < z.x + z.W - m && gz < z.z + z.D - m;
  // the neighbour that takes over at a point just outside, or on the rim of, the loaded zone
  function beyond(gx, gz) { let b = null, bd = -1; for (const k in T) if (k !== id && inside(T[k], gx, gz)) { const z = T[k], d = Math.min(gx - z.x, gz - z.z, z.x + z.W - gx, z.z + z.D - gz); if (d > bd) { bd = d; b = z; } } return b; }
  // called with the player's local position and heading every frame; m = how close to the rim counts
  function rim(x, z, vx, vz, m) { let ox = 0, oz = 0; if (x < m && vx < -.05) ox = -1; else if (x > Z.W - m && vx > .05) ox = 1; if (z < m && vz < -.05) oz = -1; else if (z > Z.D - m && vz > .05) oz = 1; if (!ox && !oz) return null; const gx = Z.x + x + ox * (m + 3), gz = Z.z + z + oz * (m + 3); return beyond(gx, gz) || beyond(Z.x + x + ox * (m + 3), Z.z + z) || beyond(Z.x + x, Z.z + z + oz * (m + 3)) || false; }
  let going = 0;
  function go(to, s = {}) {
    if (going) return; going = 1; const d = JSON.stringify({ kh: 1, t: Date.now(), from: id, to, ...s }); ss(q => q.setItem(KEY, d)); ls(q => q.setItem(KEY, d)); try { window.name = d; } catch {}
    try { const c = document.createElement('canvas'), v = E.cv; c.width = 560; c.height = Math.round(560 * v.height / v.width); GAME.redraw(); c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); const j = c.toDataURL('image/jpeg', .62); ss(q => q.setItem(KEY + '-pic', j)); UI.leaving(T[to].n, j); } catch (e) { UI.leaving(T[to].n); }
    setTimeout(() => { try { history.replaceState(null, '', '#' + to); } catch { try { location.hash = to; } catch {} } try { location.reload(); } catch {} setTimeout(() => { going = 0; UI.stuck(); }, 4000); }, 60);
  }
  return { T, id, Z, state, pic, style, inside, beyond, rim, go, get going() { return going; }, gl: (x, z) => [x + Z.x, z + Z.z], lo: (x, z) => [x - Z.x, z - Z.z], bytes: { z1: 9554396, z2: 6055551, z3: 9328980, z4: 3761936, z5: 4063103, z6: 727324, z7: 1568988, z8: 886987 } };
})();
