// The eight districts of the one map: names and where they lie. Nothing is loaded or unloaded here; the player walks, drives, sails or flies from one into the next.
// World metres: x to the east, z to the south. x = 2048 lies at 120.25 E, z = 1024 at 22.64 N.
const ZONE = (() => {
  const T = {
    z1: { n: '一港口・哈瑪星・駁二・亞洲新灣區', s: '一港口、駁二', x: 3328, z: 2512, W: 3968, D: 2416, at: '大港橋' },
    z2: { n: '中島・夢時代・旗津中段', s: '中島、夢時代', x: 4288, z: 4928, W: 3712, D: 2240, at: '夢時代' },
    z3: { n: '前鎮漁港・過港隧道・第二至第四貨櫃中心', s: '前鎮漁港、過港隧道', x: 6144, z: 7168, W: 3840, D: 2816, at: '前鎮漁港' },
    z4: { n: '二港口・第五與第六貨櫃中心・造船廠', s: '二港口、五櫃六櫃', x: 7232, z: 9984, W: 4064, D: 2336, at: '高雄港塔台' },
    z5: { n: '洲際貨櫃中心・第七貨櫃中心', s: '洲際、第七貨櫃中心', x: 6592, z: 12320, W: 3840, D: 2240, at: '第七貨櫃中心' },
    z6: { n: '洲際二期北端・外海防波堤', s: '洲際外堤', x: 5664, z: 10368, W: 1568, D: 1952, at: '洲際二期散裝倉' },
    z7: { n: '西子灣・第一港口防波堤', s: '西子灣、一港口外堤', x: 2496, z: 1520, W: 1344, D: 2400, at: '西子灣海水浴場' },
    z8: { n: '鐵錨島海軍基地（虛構）', s: '鐵錨島海軍基地', x: 3616, z: 10368, W: 2048, D: 1952, at: '基地司令部' } };
  for (const k in T) T[k].id = k;
  const ls = f => { try { return f(localStorage); } catch { return null; } }, deep = (z, x, y) => Math.min(x - z.x, y - z.z, z.x + z.W - x, z.z + z.D - y);
  // the district a point belongs to: the one it lies deepest in, or the nearest one out at sea and in the streets between
  function at(x, y) { let b = 'z1', bd = -1e9; for (const k in T) { const d = deep(T[k], x, y); if (d > bd) { bd = d; b = k; } } return b; }
  const h = (location.hash || '').slice(1).split('-'), last = ls(s => JSON.parse(s.getItem('kh-open-world') || '{}').zone), first = T[h[0]] ? h[0] : T[last] ? last : 'z1';
  let id = first;
  return { T, first, at, style: h.includes('real') ? 1 : h.includes('voxel') ? 0 : null, get id() { return id; }, get Z() { return T[id]; },
    // follow the player; true when another district begins (60 m of grace, so that a border does not flicker)
    follow(x, y) { const k = at(x, y); if (k === id || deep(T[id], x, y) > -60 && deep(T[k], x, y) < 60) return false; id = k; return true; }, set(k) { if (T[k]) id = k; },
    inside: (x, y) => x >= 2300 && y >= 1300 && x < 11600 && y < 14700 };
})();
