// 模擬驗證：對每個故障抽出症狀，再由追問流程逐題作答，看真正故障的排名。
// 三種條件：乾淨、答案有 10% 答錯、模型機率整體失準（每個值隨機乘 0.6–1.4）。
import "./symptoms.js"; import "./faults.js"; import "./parts.js"; import "./specs.js"; import "./engine.js";
const MD = globalThis.MD;
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export function sim({ noise = 0, warp = 0, N = 3, Q = [0, 3, 6, 10] } = {}) {
  let walk = [];
  const hit = Object.fromEntries(Q.map(q => [q, [0, 0]])); let n = 0; const per = {};
  for (const b of "MC") for (const f of MD.faults.filter(f => MD.fits(f, b))) for (let k = 0; k < N; k++) {
    const truth = {}, p = id => { const base = MD.prob(f, id); return Math.min(.98, Math.max(.01, base * (1 + warp * (2 * rnd() - 1)))); };
    for (const s of Object.values(MD.findings)) if (MD.fits(s, b)) truth[s.id] = rnd() < p(s.id);
    for (const s of Object.values(MD.findings)) if (s.parent && truth[s.id] && f.own[s.id]) truth[s.parent] = true; // 只有故障本身造成的子症狀才帶動上層
    // 車主主訴：從該故障真的出現的症狀中，取機率最高的前 1–2 項（不含量測與故障碼）
    const seen = Object.keys(f.own).filter(s => truth[s] && MD.fits(MD.findings[s], b) && MD.findings[s].kind === "sym").sort((x, y) => f.own[y] - f.own[x]).slice(0, 1 + (rnd() < .5));
    if (!seen.length) continue;
    n++; let ev = MD.prune(Object.fromEntries(seen.map(s => [s, true]))), last = 0;
    for (const q of Q) {
      for (; last < q; last++) {
        const r = MD.infer(ev, b), c = MD.nextQuestions(r, ev, b, 1)[0]; if (!c) break;
        let a = truth[c.f.id]; if (rnd() < noise) a = !a;
        ev = MD.prune({ ...ev, [c.f.id]: a });
      }
      const i = MD.infer(ev, b).findIndex(x => x.f.id === f.id);
      if (q === Q.at(-1)) walk.push(i);
      if (i === 0) hit[q][0]++; if (i < 3) hit[q][1]++;
      if (q === Q.at(-1)) (per[b + ":" + f.id] ??= []).push(i);
    }
  }
  return { n, hit, per, walk };
}
if (process.argv[1].endsWith("simulate.mjs")) {
  // 用法：node simulate.mjs clean|noisy|warp
  const mode = process.argv[2] || "clean", r = sim({ clean: {}, noisy: { noise: .1 }, warp: { warp: .4 } }[mode]);
  console.log(mode, "n=" + r.n, Object.entries(r.hit).map(([q, [a, c]]) => `問${q}題 第一${(100 * a / r.n).toFixed(0)}% 前三${(100 * c / r.n).toFixed(0)}%`).join("｜"));
  const w = r.walk.sort((a, b) => a - b); console.log("  依排名逐項檢查：中位", w[w.length >> 1] + 1, "項；5 項內", (100 * w.filter(i => i < 5).length / w.length).toFixed(0) + "%；10 項內", (100 * w.filter(i => i < 10).length / w.length).toFixed(0) + "%");
}
