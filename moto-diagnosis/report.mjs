import "./symptoms.js"; import "./faults.js"; import "./parts.js"; import "./specs.js"; import "./engine.js";
import * as C from "./cases.js";
const MD = globalThis.MD;
export function evalCases(set) {
  let t1 = 0, t3 = 0, t5 = 0; const fail = [];
  for (const [b, text, ok] of set) {
    const p = MD.parse(text, b), r = MD.infer(p.ev, p.bike, p.swapped), good = ok.split(" ");
    const k = Object.keys(p.ev).length ? r.findIndex(x => good.includes(x.f.id)) : 99;
    if (k === 0) t1++; if (k < 3) t3++; if (k < 5) t5++;
    if (k >= 1) fail.push(`#${k + 1} ${b} ${text}\n     要 ${ok}｜得 ${r.slice(0, 3).map(x => x.f.id + " " + (x.p * 100).toFixed(0)).join(", ")}｜${Object.entries(p.ev).map(([a, v]) => (v ? "" : "!") + a).join(" ")}`);
  }
  return { n: set.length, t1, t3, t5, fail };
}
if (process.argv[1].endsWith("report.mjs")) for (const [k, s] of Object.entries(C)) {
  const r = evalCases(s); console.log(`\n${k}: 第一名 ${r.t1}/${r.n}　前三 ${r.t3}/${r.n}　前五 ${r.t5}/${r.n}`); console.log(r.fail.join("\n"));
}
