// node --test test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import "./symptoms.js"; import "./faults.js"; import "./parts.js"; import "./specs.js"; import "./engine.js";
const MD = globalThis.MD;
const run = (t, b) => { const p = MD.parse(t, b); return { p, r: MD.infer(p.ev, p.bike, p.swapped) }; };

test("資料完整性：故障、症狀、零件互相參照都存在", () => {
  const bad = [], ids = new Set();
  for (const f of MD.faults) {
    if (ids.has(f.id)) bad.push("重複 " + f.id); ids.add(f.id);
    if (!MD.SYSTEMS[f.sys]) bad.push(f.id + " 系統 " + f.sys);
    if (![1, 2, 3].includes(f.sev) || !(f.prior >= 1 && f.prior <= 10) || !"BMC".includes(f.bike)) bad.push(f.id + " 欄位");
    for (const k of ["name", "why", "chk", "fix"]) if (!f[k]) bad.push(f.id + " 缺 " + k);
    for (const [s, p] of Object.entries(f.own)) {
      if (!MD.findings[s]) bad.push(`${f.id} 未知症狀 ${s}`);
      else if (f.bike !== "B" && MD.findings[s].bike !== "B" && MD.findings[s].bike !== f.bike) bad.push(`${f.id} 症狀車種不合 ${s}`);
      if (!(p > 0 && p < 1)) bad.push(`${f.id} 機率 ${s}`);
    }
  }
  for (const s of Object.values(MD.findings)) if (s.parent && !MD.findings[s.parent]) bad.push("上層 " + s.id);
  for (const p of MD.parts) { if (!MD.SYSTEMS[p.sys]) bad.push("零件系統 " + p.name); for (const f of p.faults) { const x = MD.fault[f]; if (!x) bad.push(`${p.name} 未知故障 ${f}`); } }
  assert.deepEqual(bad, []);
});
test("兩車的每個零件都有適用的故障，每個故障都有適用的零件", () => {
  const bad = [];
  for (const b of "MC") {
    for (const p of MD.parts.filter(p => MD.fits(p, b))) if (!p.faults.some(f => MD.fits(MD.fault[f], b))) bad.push(`${b} 零件無故障 ${p.name}`);
    for (const f of MD.faults.filter(f => MD.fits(f, b))) if (!f.parts.some(p => MD.fits(p, b))) bad.push(`${b} 故障無零件 ${f.id}`);
    for (const s of Object.values(MD.findings).filter(s => MD.fits(s, b))) if (!MD.faults.some(f => MD.fits(f, b) && f.p[s.id] >= .1)) bad.push(`${b} 症狀無故障 ${s.id}`);
  }
  assert.deepEqual(bad, []);
});
test("每個症狀名稱與追問句都能被自己的樣式辨識", () => {
  const bad = [];
  for (const s of Object.values(MD.findings).filter(s => s.kind === "sym")) {
    const b = s.bike === "B" ? "M" : s.bike, got = MD.parse(s.name, b).ev;
    if (!got[s.id] && !Object.keys(got).some(k => got[k] && MD.findings[k].parent === s.id)) bad.push(s.id + " " + s.name + " → " + JSON.stringify(got));
  }
  assert.deepEqual(bad, []);
});
test("否定句、正常句與問句", () => {
  const e = (t, b = "C") => MD.parse(t, b).ev;
  assert.equal(e("沒有異音").noise, false);
  assert.equal(e("傳動沒有異音").noise_cvt, false);
  assert.equal(e("不會熄火").stall, false);
  assert.ok(!("noise" in e("有沒有異音要注意")));
  const a = e("冷車正常，熱車會熄火"); assert.equal(a.stall_hot, true); assert.notEqual(a.stall_cold, true);
  assert.equal(e("怠速正常但是高速上不去").power_hi, true); assert.equal(e("怠速正常但是高速上不去").idle_unst, false);
  const h = e("騎到熱車，熄火後再發就發不動"); assert.equal(h.hot_hard, true); assert.ok(!h.stall_hot);
});
test("電壓與故障碼解析", () => {
  assert.equal(MD.parse("靜置電壓11.8V", "M").ev.t_batt_low, true);
  assert.equal(MD.parse("電壓 12.7v", "M").ev.t_batt_low, false);
  assert.equal(MD.parse("發動後電壓12.5V", "M").ev.t_chg_low, true);
  assert.equal(MD.parse("發動後電壓15.8V", "C").ev.t_chg_high, true);
  assert.equal(MD.parse("充電電壓 14.2V", "C").ev.t_chg_low, false);
  assert.deepEqual(MD.parse("故障燈三長三短", "C").codes, [33]);
  assert.equal(MD.parse("引擎燈亮，故障碼15", "C").ev.code_tps, true);
  assert.equal(MD.parse("故障碼 12", "M").ev.code_inj, true);
  assert.equal(MD.parse("故障碼 12", "C").ev.code_ckp, true);
  assert.deepEqual(MD.parse("故障碼 77", "C").unknownCodes, [77]);
  assert.equal(MD.parse("我的MSX怠速不穩", "C").bike, "M");
});
test("空白或無關文字不產生證據", () => { assert.deepEqual(MD.parse("今天天氣很好", "M").ev, {}); assert.deepEqual(MD.parse("", "C").ev, {}); });
test("機率總和為 1，且不出現不屬於該車的故障", () => {
  for (const b of "MC") { const { r } = run("發不動", b); assert.ok(Math.abs(r.reduce((s, x) => s + x.p, 0) - 1) < 1e-9); assert.ok(r.every(x => MD.fits(x.f, b))); }
});
test("每個故障給齊典型症狀（機率 ≥ 0.3）時，都排在前三", () => {
  const bad = [];
  for (const b of "MC") for (const f of MD.faults.filter(f => MD.fits(f, b))) {
    const ev = MD.prune(Object.fromEntries(Object.entries(f.own).filter(([s, p]) => p >= .3 && MD.fits(MD.findings[s], b) && !(MD.findings[s].kind === "code" && !Object.values(MD.CODES[b]).some(c => "code_" + c[0] === s))).map(([s]) => [s, true])));
    const i = MD.infer(ev, b).findIndex(x => x.f.id === f.id); if (i > 2) bad.push(`${b}:${f.id} #${i + 1}`);
  }
  assert.deepEqual(bad, []);
});
test("每個故障碼都會把對應故障排到第一或第二", () => {
  const bad = [];
  for (const b of "MC") for (const n of Object.keys(MD.CODES[b])) {
    const d = [Math.floor(n / 10), n % 10], t = d[0] && d[1] ? `故障燈閃${d[0]}長${d[1]}短` : `故障碼${n}`, { p, r } = run(t, b), k = "code_" + MD.CODES[b][n][0];
    if (p.codes[0] !== +n || !r.slice(0, 2).some(x => x.f.own[k])) bad.push(b + n + " " + r[0].f.id);
  }
  assert.deepEqual(bad, []);
});
test("規格與故障碼的來源都存在，連結皆為 https", () => {
  for (const b of "MC") { for (const s of MD.BIKES[b].specs) assert.ok(MD.SOURCES[s[3]], s[0]); for (const c of Object.values(MD.CODES[b])) assert.ok(c[2] === null || MD.SOURCES[c[2]], c[1]); }
  for (const [, u] of Object.values(MD.SOURCES)) assert.match(u, /^https:/);
});
test("極端輸入不會出錯，數值仍有限", () => {
  for (const t of ["？？？", "<script>alert(1)</script>", "發不動".repeat(3000), "0長0短", "99V", "故障碼0", "\n\n", "𠮷野家"]) for (const b of "MC") { const { r } = run(t, b); assert.ok(r.every(x => Number.isFinite(x.p))); }
  for (const b of "MC") for (const v of [true, false]) { const ev = Object.fromEntries(Object.values(MD.findings).filter(f => MD.fits(f, b)).map(f => [f.id, v])); assert.ok(MD.infer(ev, b).every(x => Number.isFinite(x.p))); MD.nextQuestions(MD.infer(ev, b), ev, b); }
});
test("車主描述案例：已知案例前三命中率不得低於 95%", async () => {
  const C = await import("./cases.js"); let n = 0, ok = 0;
  for (const [b, t, a] of Object.values(C).flat()) { const { p, r } = run(t, b); n++; if (Object.keys(p.ev).length && r.slice(0, 3).some(x => a.split(" ").includes(x.f.id))) ok++; }
  assert.ok(ok / n >= .95, `${ok}/${n}`);
});
