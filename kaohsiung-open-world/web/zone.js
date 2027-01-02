// The sixteen districts of the one map: names and where they lie. Nothing is loaded or unloaded here; the player walks, drives, sails or flies from one into the next.
// World metres: x to the east, z to the south. x = 2048 lies at 120.25 E, z = 1024 at 22.64 N.
const ZONE = (() => {
  const T = {
    z1: { n: '一港口・哈瑪星・駁二・亞洲新灣區', s: '一港口、駁二', x: 3328, z: 2512, W: 3968, D: 2416, at: '大港橋' },
    z2: { n: '中島・夢時代・旗津中段', s: '中島、夢時代', x: 4288, z: 4928, W: 3712, D: 2240, at: '夢時代' },
    z3: { n: '前鎮漁港・過港隧道・第二至第四貨櫃中心', s: '前鎮漁港、過港隧道', x: 6144, z: 7168, W: 3840, D: 2816, at: '前鎮漁港' },
    z4: { n: '二港口・第五與第六貨櫃中心・造船廠', s: '二港口、五櫃六櫃', x: 7232, z: 9984, W: 4064, D: 2336, at: '高雄港塔台' },
    z5: { n: '洲際貨櫃中心・第七貨櫃中心', s: '洲際、第七貨櫃中心', x: 6592, z: 12320, W: 3840, D: 2240, at: '第七貨櫃中心' },
    z6: { n: '洲際二期北端・外海防波堤', s: '洲際外堤', x: 5664, z: 10368, W: 1568, D: 1952, at: '洲際二期散裝倉' },
    z7: { n: '西子灣・第一港口防波堤', s: '西子灣、一港口外堤', x: 2496, z: 1520, W: 1344, D: 2400, at: '西子灣風景區' },
    z8: { n: '鐵錨海上平台・海軍基地（虛構）', s: '鐵錨海上平台', x: 256, z: 6144, W: 2048, D: 1952, at: '基地司令部' },
    z10: { n: '小港市區・小港商港區', s: '小港', x: 9984, z: 8960, W: 1312, D: 1024, at: '小港第一市場' },
    z11: { n: '鳳鼻頭・大林火力發電廠', s: '鳳鼻頭、大林電廠', x: 10432, z: 12320, W: 864, D: 1440, at: '大林火力發電廠' },
    z12: { n: '中鋼・台船・臨海工業區', s: '中鋼、臨海工業區', x: 11296, z: 10112, W: 1504, D: 2624, at: '中國鋼鐵' },
    // the city behind the port: real streets and outlines, houses seen from outside
    c1: { n: '鹽埕北・三民・前金', s: '三民、前金', x: 4352, z: 1024, W: 2944, D: 1488, at: '三鳳宮' },
    c2: { n: '新興・苓雅', s: '新興、苓雅', x: 7296, z: 1024, W: 2752, D: 3904, at: '高雄車站' },
    c3: { n: '衛武營・鳳山西側', s: '衛武營、鳳山', x: 10048, z: 1024, W: 2752, D: 3904, at: '衛武營國家藝術文化中心' },
    c4: { n: '前鎮東側・五甲', s: '前鎮東、五甲', x: 8000, z: 4928, W: 4800, D: 2240, at: '五甲公園' },
    c5: { n: '高雄國際機場・小港北側', s: '小港機場', x: 9984, z: 7168, W: 2816, D: 1792, at: '高雄國際機場' } };
  for (const k in T) T[k].id = k;
  const ls = f => { try { return f(localStorage); } catch { return null; } }, deep = (z, x, y) => Math.min(x - z.x, y - z.z, z.x + z.W - x, z.z + z.D - y);
  // the district a point belongs to: the one it lies deepest in, or the nearest one out at sea and in the streets between
  function at(x, y) { let b = 'z1', bd = -1e9; for (const k in T) { const d = deep(T[k], x, y); if (d > bd) { bd = d; b = k; } } return b; }
  const h = (location.hash || '').slice(1).split('-'), last = ls(s => JSON.parse(s.getItem('kh-open-world') || '{}').zone), first = T[h[0]] ? h[0] : T[last] ? last : 'z1';
  let id = first;
  return { T, first, at, style: h.includes('real') ? 1 : h.includes('voxel') ? 0 : null, get id() { return id; }, get Z() { return T[id]; },
    // follow the player; true when another district begins (60 m of grace, so that a border does not flicker)
    follow(x, y) { const k = at(x, y); if (k === id || deep(T[id], x, y) > -60 && deep(T[k], x, y) < 60) return false; id = k; return true; }, set(k) { if (T[k]) id = k; },
    inside: (x, y) => x > -44800 && y > -29600 && x < 34400 && y < 49800 };
})();
