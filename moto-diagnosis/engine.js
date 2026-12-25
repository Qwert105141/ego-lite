// 判讀引擎：文字 → 訊號 → 貝氏排序 → 最有鑑別力的下一個問題
globalThis.MD = globalThis.MD || {};
(() => {
  const MD = globalThis.MD;
  const lines = raw => raw.split("\n").map(l => l.trim()).filter(Boolean);
  const re = s => new RegExp(s.replaceAll("@COLD", MD.COLD).replaceAll("@HOT", MD.HOT + "|騎.{0,4}(分鐘|小時|公里)|關掉引擎(後|之後|再|一下)"));

  // ---------- 載入 ----------
  // 樣式欄本身含有 |，所以症狀列前四欄與後兩欄由兩端切出
  MD.findings = {};
  for (const l of lines(MD.SYMPTOMS_RAW)) {
    const a = l.split("|"), id = a.shift(), group = a.shift(), name = a.shift(), q = a.shift();
    const bike = a.pop() || "B", parent = a.pop() || null;
    MD.findings[id] = { id, group, name, q, parent, bike, pats: compile(a.join("|")), kind: group === "狀況" ? "ctx" : "sym" };
  }
  function compile(s) {
    const [l, r] = s.split(" && ");
    return r ? [re(l), re(r)] : [re(l)];
  }
  for (const l of lines(MD.TESTS_RAW)) {
    const [id, name, how, bike] = l.split("|");
    MD.findings[id] = { id, group: "量測", name, q: name + "？", how, bike: bike || "B", parent: null, pats: [], kind: "test" };
  }
  for (const b of "MC") for (const [n, [k, name]] of Object.entries(MD.CODES[b])) {
    const id = "code_" + k, f = MD.findings[id];
    if (f) { if (!f.bike.includes(b)) f.bike = "B"; }
    else MD.findings[id] = { id, group: "故障碼", name: "故障碼：" + name, q: "", bike: b, parent: "mil", pats: [], kind: "code" };
  }
  MD.faults = lines(MD.FAULTS_RAW).map(l => {
    const [id, sys, bike, prior, sev, name, sy, why, chk, fix] = l.split("|");
    const p = Object.fromEntries(sy.trim().split(/\s+/).map(t => { const i = t.indexOf("."); return [t.slice(0, i), +t.slice(i)]; }));
    return { id, sys, bike, prior: +prior, sev: +sev, name, p, own: { ...p }, why, chk, fix, parts: [] };
  });
  MD.fault = Object.fromEntries(MD.faults.map(f => [f.id, f]));
  // 具體症狀成立時，上層的概括症狀必然成立
  for (const f of MD.faults) for (const [s, v] of Object.entries(f.own)) {
    const par = MD.findings[s]?.parent;
    if (par) f.p[par] = Math.max(f.p[par] || 0, v);
  }
  MD.parts = [];
  let asm = null;
  for (const l of lines(MD.PARTS_RAW)) {
    if (l[0] === "#") { const i = l.indexOf(" "); asm = { sys: l.slice(1, i), asm: l.slice(i + 1) }; continue; }
    const [name, bike, fail, fs, note] = l.split("|");
    const part = { ...asm, name, bike, fail, faults: fs.split(" "), pn: note && note[0] !== "?" ? note : "", note: note?.[0] === "?" ? note.slice(1) : "" };
    MD.parts.push(part);
    for (const id of part.faults) MD.fault[id]?.parts.push(part);
  }
  const fits = (x, b) => x.bike === "B" || x.bike === b;
  MD.fits = fits;

  // ---------- 文字解析 ----------
  const S2T = Object.fromEntries("发發动動机機车車启啟离離电電压壓灯燈闪閃异異声聲转轉轮輪链鏈胎胎档檔漏漏烟煙热熱过過进進气氣门門油油盘盤压壓头頭响響冲衝错錯没沒会會换換轻輕红紅抖抖滚滾线線坏壞断斷脏髒数數规規鸣鳴带帶样樣后後顶頂软軟边邊长長掉掉开開关關无無仪儀飘飄滑滑杆桿刹剎"
    .match(/../gu).map(p => [...p]));
  function normalize(t) {
    return [...t.toLowerCase()].map(c => S2T[c] || c).join("")
      .replace(/[０-９]/g, c => String.fromCharCode(c.charCodeAt(0) - 65248))
      .replace(/[剎煞]車/g, "煞車").replace(/([前後左右])煞(?!車)/g, "$1煞車").replace(/氣門/g, "汽門").replace(/氣缸|汽缸蓋/g, m => m === "氣缸" ? "汽缸" : "汽缸頭")
      .replace(/([打入換進空卡跳檔高低一二三四])[擋檔]/g, "$1檔").replace(/鍊/g, "鏈").replace(/起動/g, "啟動").replace(/著車/g, "發動")
      .replace(/發的動/g, "發得動").replace(/儀錶/g, "儀表").replace(/碼錶/g, "碼表").replace(/油錶/g, "油表").replace(/電池/g, "電瓶")
      .replace(/待速/g, "怠速").replace(/(咑|搭搭|噠答)/g, "噠噠").replace(/避震器/g, "避震").replace(/輪呔|車胎/g, "輪胎").replace(/引擎故障燈|引擎警告燈/g, "引擎燈")
      .replace(/(?<!突然|自動|自己|會|就|直接)熄火(?=後|之後|再|一下|放|休息|停)/g, "關掉引擎").replace(/\s+/g, "");
  }
  MD.normalize = normalize;
  const TAIL = /(時候|時|後|之後|以後|的話|狀態|狀況下|情況下)$/;
  const FILL = /(的|在|是|就|會|了|也|都|我|如果|只要|有時|而且|然後|但|但是|不過|通常)/g;
  const COND = new RegExp(`${MD.COLD}|${MD.HOT}|怠速|停?紅燈|騎到一半|起步|高速|爬坡|過坑洞?|煞車|加油門?`, "g");
  function clauses(t) {
    const raw = t.split(/[，。！？；,!?;\n]|(?<!\d)\.|\.(?!\d)|(?=但是|不過|可是)/).filter(Boolean), out = [];
    let carry = "";
    for (const c of raw) {
      const cur = carry + c;
      if (TAIL.test(c) || (c.length < 9 && c.replace(COND, "").replace(FILL, "").length === 0)) { carry = cur; continue; }
      out.push(cur); carry = "";
    }
    if (carry) out.push(carry);
    return out;
  }
  const NEG = /(沒有?看到|沒發現|看不到|沒有?|無|不會|不是|並未|沒什麼|沒在|不再|不)(什麼|任何|明顯|太|很|再)?$/;
  const ASK = /(有沒有|會不會|是不是|有無)$/;
  const INNER = /(沒有|沒|不會|無)(什麼|任何|明顯)?(異音|怪聲|雜音|抖|漏|滲|熄|震|晃|偏|打滑)/;
  // 明說「正常」的說法 → 否定證據
  const NORMAL = [
    [/怠速(很|都|是|也)?(正常|穩定|很穩)/, ["idle_unst", "idle_high", "idle_low"]],
    [/煞車(都|是|也)?(正常|沒問題)/, ["brk_weak", "brk_soft", "brk_drag"]],
    [/大燈(都|是|也)?(正常|會亮|有亮)/, ["light_dead", "elec_dead"]],
    [/(儀表|燈)(都|也)?(正常|會亮|有亮)/, ["elec_dead"]],
    [/(冷車|早上)(都|是|很|就)?(正常|沒問題|好發|沒事|一發就著)/, ["cold_hard", "stall_cold"]],
    [/熱車(後|之後)?(都|就|是|也|很)?(正常|沒問題|好發|沒事|好了)/, ["hot_hard", "stall_hot"]],
    [/電瓶(是|都|也)?(有電|新的|正常|沒問題|剛換)|電壓(都|是)?正常/, ["t_batt_low"]],
    [/(有火|跳火正常|有跳火|火花正常)/, ["t_nospark"]],
    [/幫浦(都|是|也)?(有聲|有在轉|會轉|正常|有作動)/, ["t_pump_dead"]],
    [/缸壓(都|是)?(正常|沒問題)/, ["t_comp_low"]],
    [/機油(量)?(都|是)?(正常|足夠|夠)/, ["t_oil_low"]],
    [/汽門間隙(都|是)?(正常|調過|剛調)/, ["t_vc_tight", "t_vc_loose"]],
    [/加速(都|也|是)?(正常|順暢|沒問題)/, ["power", "bog"]],
    [/胎壓(都|是)?(正常|剛打|剛補)/, ["t_tire_low"]]
  ];
  const TESTPAT = [
    [/(滴|加)機油.{0,8}(上來|上升|回升|變高|有上)/, "t_comp_oil"], [/機油.{0,3}(剩一點|只剩)/, "t_oil_low"],
    [/油箱蓋.{0,6}(吸氣|嘶|洩氣|咻)/, "t_cap_vac"],
    [/(不跳火|沒跳火|沒有?火花|沒有?火(?!星)|無火花)/, "t_nospark"], [/火星塞.{0,4}(濕|溼)/, "t_plug_wet"], [/火星塞.{0,5}(黑|積碳)/, "t_plug_black"],
    [/火星塞.{0,4}白/, "t_plug_white"], [/火星塞.{0,4}(有油|機油)/, "t_plug_oil"], [/(幫浦|油泵|開電門).{0,6}(沒有?(聲|動|作動|滋|轉)|不轉|聽不到)/, "t_pump_dead"],
    [/油壓.{0,4}(低|不足|不夠)/, "t_fp_low"], [/(缸壓|壓縮).{0,4}(低|不足|不夠|沒有|很小)/, "t_comp_low"], [/汽門間隙.{0,4}(太?小|過小|太緊)/, "t_vc_tight"],
    [/汽門間隙.{0,4}(太?大|過大|太鬆)/, "t_vc_loose"], [/機油.{0,5}(快沒|剩|低於|見底|不足|太少|量不到|沾不到|很少|沒了)/, "t_oil_low"], [/齒輪油.{0,14}(鐵|屑|黑)/, "t_gear_metal"], [/搖臂.{0,5}(會動|間隙|晃|鬆)|吊架.{0,5}(鬆|間隙|晃)/, "t_swing"],
    [/(鐵屑|金屬屑|鐵粉).{0,6}|機油.{0,5}鐵/, "t_oil_metal"],
    [/節流閥.{0,5}(髒|積碳|黑)/, "t_tb_dirty"], [/空濾.{0,5}(髒|黑|堵|塞)|濾芯.{0,4}(髒|黑)/, "t_filter"], [/皮帶.{0,5}(裂|磨|變窄|老化|缺齒)/, "t_belt"],
    [/(普利珠|珠子).{0,5}(磨|平|變形|吃)/, "t_roller"], [/(蹄片|離合器皮|離合器片).{0,5}(磨|薄|沒了|硬)/, "t_shoe"], [/碗公.{0,6}(藍|失圓|變形|溝|磨)/, "t_bell"],
    [/(死點)|鏈條.{0,4}(有鬆有緊|鬆緊不)/, "t_chainkink"], [/來令.{0,8}(薄|磨完|見底|沒了|到底|磨光|剩)/, "t_pad"], [/碟盤.{0,5}(變形|偏擺|翹|歪)/, "t_disc_warp"],
    [/保險絲.{0,4}(燒|斷|熔)/, "t_fuse"], [/胎壓.{0,4}(低|不足|太少)/, "t_tire_low"], [/(前輪|後輪|輪子).{0,6}(有間隙|左右晃|會晃)|左右.{0,2}[扳搖晃].{0,4}(間隙|會動|鬆)/, "t_whl_play"]
  ];
  // 已更換的零件：對應故障的先驗降低
  const SWAPS = [["電瓶", "batt"], ["火星塞", "plug"], ["皮帶", "belt"], ["普利珠", "roller"], ["碗公", "bell"], ["離合器", "shoe clplate"], ["整流器", "rect"], ["啟動馬達", "motor_st"], ["繼電器", "relay_st"],
    ["汽油幫浦|幫浦", "pump"], ["噴油嘴", "injclog injelec"], ["來令", "pad"], ["空濾|濾芯", "airfilter"], ["鏈條", "chainworn"], ["碟盤", "disc"], ["避震", "shock"], ["珠碗", "headbrg"], ["線圈|考耳", "coil"], ["輪胎", "tireworn"], ["齒輪油", "gearoil"]];
  const CN = { 零: 0, 一: 1, 二: 2, 兩: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };
  const num = s => s in CN ? CN[s] : /^\d+$/.test(s) ? +s : 0;

  const COMBO = MD.COMBO.map(([i, a, b]) => [i, re(a), re(b)]);
  MD.parse = (text, bike) => {
    const t = normalize(text), ev = {}, unknownCodes = [], codes = [], swapped = [], notes = [];
    let auto = null;
    if (/msx|grom|小猴|猴子/.test(t)) auto = "M"; else if (/勁戰|cygnus|三代戰|1ms/.test(t)) auto = "C";
    const b = auto || bike;
    const set = (id, v) => { if (!fits(MD.findings[id], b)) return; if (v || !(id in ev)) ev[id] = v || ev[id] || false; };
    for (const c of clauses(t)) {
      for (const f of Object.values(MD.findings)) {
        if (!f.pats.length) continue;
        let m, bad = false;
        if (f.pats.length === 2) { if (!f.pats[0].test(c)) continue; m = f.pats[1].exec(c); } else m = f.pats[0].exec(c);
        if (!m) continue;
        const pre = c.slice(Math.max(0, m.index - 6), m.index);
        if (ASK.test(pre)) continue;
        if (NEG.test(pre) || (!["crank_none", "horn_dead"].includes(f.id) && INNER.test(m[0]))) bad = true;
        if (bad && f.kind === "ctx") continue;
        // 「冷車會熄火，熱車不會」裡的否定只落在該子句
        set(f.id, !bad);
      }
      for (const [id, a, x] of COMBO) {
        if (id.startsWith("noise_") && c.includes("煞車")) continue; // 煞車聲另有專屬症狀
        if (ev[id] !== undefined || !a.test(c) || /有沒有|會不會|是不是/.test(c)) continue;
        const m = x.exec(c.replace(a, z => "＿".repeat(z.length))); // 遮掉部位字，避免同一個字兩用
        if (m) set(id, !(NEG.test(c.slice(Math.max(0, m.index - 6), m.index)) || /正常/.test(c)));
      }
      for (const [r, ids] of NORMAL) if (r.test(c) && !/不正常|沒有?正常/.test(c)) for (const id of ids) set(id, false);
      for (const [r, id] of TESTPAT) { const m = r.exec(c); if (m && !NEG.test(c.slice(Math.max(0, m.index - 4), m.index))) set(id, true); }
      for (const [k, ids] of SWAPS) if (new RegExp(`(換過|剛換|換了|換新|新換|更換)(新的?|了|過|整組)?.{0,3}(${k})|(${k}).{0,3}(也|都|才|剛)*(換過|剛換|換了|換新|新的|更換過)`).test(c) && !/沒(有)?換/.test(c)) for (const i of ids.split(" ")) if (fits(MD.fault[i], b)) swapped.push(i);
      // 電壓
      for (const m of c.matchAll(/(\d{1,2}(?:\.\d+)?)(?:v|伏)/g)) {
        const v = +m[1]; if (v < 5 || v > 20) continue;
        if (/(啟動|發動|電發)(時|瞬間|那)|瞬間|掉到/.test(c) && v < 11) { set("t_crank_drop", v < 9.5); notes.push(`啟動瞬間 ${v} V`); }
        else if (/充電|發動後|發動中|發動著|拉轉|催油|怠速/.test(c) || v > 13.2) { set("t_chg_low", v < 13); set("t_chg_high", v > 15); notes.push(`充電電壓 ${v} V`); }
        else { set("t_batt_low", v < 12.4); notes.push(`靜置電壓 ${v} V`); }
      }
    }
    // 「轉速飆高，可是速度沒變」常跨子句，整句再比一次
    const whole = t.replace(/[，。,]|但是|可是|不過|但|卻/g, "");
    if (!("slip" in ev) && MD.findings.slip.pats[0].test(whole)) set("slip", true);
    if (ev.brk_squeal || ev.brk_grind) delete ev.noise_front;
    // 故障碼（長閃 10、短閃 1）
    const add = n => { if (!n || codes.includes(n)) return; codes.push(n); const k = MD.CODES[b][n]; if (k) set("code_" + k[0], true); else { unknownCodes.push(n); set("mil", true); } };
    for (const m of t.matchAll(/([\d一二兩三四五六七八九])長([\d一二兩三四五六七八九])短/g)) add(num(m[1]) * 10 + num(m[2]));
    for (const m of t.matchAll(/(?:故障碼|代碼|故障代碼|code|錯誤碼)(?:是|為|:|：|顯示|出現)?(\d{1,2})(?!\d|長|短)/g)) add(+m[1]);
    for (const m of t.matchAll(/(?:引擎燈|故障燈|燈).{0,3}閃(\d{1,2})[下次]/g)) add(+m[1]);
    return { ev: prune(ev), auto, bike: b, codes, unknownCodes, swapped: [...new Set(swapped)], notes };
  };
  // 有具體症狀時移除概括症狀，避免同一件事被算兩次；否定的上層若與成立的下層衝突，也以下層為準
  function prune(ev) {
    const o = { ...ev };
    for (const [id, v] of Object.entries(ev)) { const p = MD.findings[id].parent; if (v && p && p in o) delete o[p]; }
    return o;
  }
  MD.prune = prune;

  // 完全沒對到樣式時，用字組重疊度找最接近的症狀讓使用者點選
  MD.similar = (text, bike, ev = {}) => {
    const g = s => new Set([...s].slice(0, -1).map((c, i) => c + [...s][i + 1]));
    const t = g(normalize(text).replace(/[，。！？,.!?\s]/g, ""));
    return Object.values(MD.findings).filter(f => f.kind === "sym" && fits(f, bike) && !(f.id in ev)).map(f => {
      let n = 0; for (const x of g(normalize(f.name + f.q))) if (t.has(x)) n++;
      return { f, n };
    }).filter(x => x.n > 0).sort((a, b) => b.n - a.n).slice(0, 6).map(x => x.f);
  };

  // ---------- 推論 ----------
  const LEAK = { after_serv: .15, long_park: .1, after_wet: .12, after_fall: .05, after_refuel: .04, power: .05, noise: .06, vib: .05, fuel_bad: .05, t_tb_dirty: .3, t_filter: .15, t_oil_low: .06, t_plug_black: .12, t_tire_low: .08, idle_unst: .04, crank_ok: .1, kick_ok: .05, neutral: .05 };
  const leak = id => LEAK[id] ?? (id.startsWith("t_") ? .04 : id.startsWith("code_") ? .004 : .02);
  // 引擎點不著的故障，啟動馬達本來就有力、改踩也沒用：未列出的值由結構推得
  const STARTSYS = new Set(["batt", "battterm", "fuse_main", "relay_st", "motor_st", "btn_st", "inhibit_m", "inhibit_c", "oneway", "keysw", "killsw", "stator", "rect", "drain", "seize", "volt_c", "sidestand", "harness"]);
  const prob = (f, id) => {
    let p = f.p[id] || 0;
    if (id === "crank_ok" && !STARTSYS.has(f.id)) p = Math.max(p, (f.p.no_start || 0) * .8);
    // 壓縮極端值：車主可能看錯、聽錯，單一答案不該直接判死一個故障
    return .015 + .955 * (1 - (1 - p) * (1 - leak(id)));
  };
  MD.prob = prob;
  MD.infer = (ev, bike, swapped = [], excluded = []) => {
    const keys = Object.keys(ev);
    const r = MD.faults.filter(f => fits(f, bike)).map(f => {
      let s = Math.log(f.prior) + (swapped.includes(f.id) ? Math.log(.25) : 0) + (excluded.includes(f.id) ? Math.log(.02) : 0);
      for (const k of keys) s += Math.log(ev[k] ? prob(f, k) : 1 - prob(f, k));
      return { f, s };
    });
    const mx = Math.max(...r.map(x => x.s)); let z = 0;
    for (const x of r) z += x.p = Math.exp(x.s - mx);
    for (const x of r) {
      x.p /= z;
      x.hit = keys.filter(k => ev[k] && (x.f.p[k] || 0) >= .1);
      x.miss = keys.filter(k => ev[k] && (x.f.p[k] || 0) < .1 && MD.findings[k].kind !== "ctx" && k !== "crank_ok");
    }
    return r.sort((a, b) => b.p - a.p);
  };
  // 首要原因無法解釋的症狀，另外找第二個原因
  MD.second = (rank, ev, bike) => {
    const miss = rank[0].miss; if (!miss.length) return null;
    const r = MD.infer(Object.fromEntries(miss.map(k => [k, true])), bike).filter(x => x.hit.length && x.f.id !== rank[0].f.id);
    return { miss, top: r.slice(0, 3) };
  };
  const H = a => -a.reduce((s, p) => s + (p > 0 ? p * Math.log2(p) : 0), 0);
  MD.nextQuestions = (rank, ev, bike, n = 5, skip = new Set()) => {
    // 車還能騎時，不必再問「完全發不動」這類問題
    const rides = Object.keys(ev).some(k => ev[k] && /動力|抖動|打檔|煞車|操控|熄火/.test(MD.findings[k].group) && !["no_drive", "brk_drag"].includes(k));
    const DEADQ = new Set(["no_start", "crank_none", "crank_click", "crank_spin", "crank_ok", "elec_dead", "seized", "no_drive", "kick_ok", "interlock"]);
    const HARDT = new Set(["t_comp_low", "t_comp_oil", "t_fp_low", "t_vc_tight", "t_vc_loose", "t_bell", "t_shoe", "t_roller", "t_belt", "t_nospark", "t_mspring", "t_cvtbrg", "t_primary"]); // 需要工具或拆裝，較晚才問
    const base = H(rank.map(x => x.p)), out = [];
    for (const f of Object.values(MD.findings)) {
      if (f.id in ev || skip.has(f.id) || f.kind === "code" || !fits(f, bike)) continue;
      if (Object.keys(ev).some(k => ev[k] && MD.findings[k].parent === f.id) || ev[f.parent] === false) continue;
      if (f.id === "crank_ok" && ["crank_none", "crank_click", "crank_spin"].some(k => ev[k])) continue;
      if (rides && DEADQ.has(f.id)) continue;
      let y = 0; const a = [], b = [];
      for (const x of rank) { const q = prob(x.f, f.id); y += x.p * q; a.push(x.p * q); b.push(x.p * (1 - q)); }
      if (y < .03 || y > .97) continue;
      const g = base - y * H(a.map(v => v / y)) - (1 - y) * H(b.map(v => v / (1 - y)));
      out.push({ f, g: g * (HARDT.has(f.id) ? .5 : f.kind === "test" ? .75 : f.kind === "ctx" ? .8 : 1) });
    }
    return out.sort((a, b) => b.g - a.g).slice(0, n);
  };
  MD.systemHeat = rank => { const h = {}; for (const x of rank) h[x.f.sys] = (h[x.f.sys] || 0) + x.p; return h; };
  const DANGER = { brk_weak: "煞車力不足", brk_soft: "煞車拉桿過軟", brk_grind: "煞車鐵磨鐵", brk_drag: "煞車咬死", leak_fuel: "漏汽油，有起火風險", leak_brake: "煞車油滲漏", thr_stick: "油門不回", front_play: "車頭鬆動", stall_run: "騎行中熄火", seized: "引擎卡死", steer_stiff: "龍頭卡滯", overheat: "引擎過熱", tire_flat: "輪胎漏氣", stall_cut: "行駛中斷電" , t_pad: "來令片已到極限", t_oil_low: "機油不足" };
  MD.danger = (ev, rank) => ({ sym: Object.keys(ev).filter(k => ev[k] && DANGER[k]).map(k => DANGER[k]), stop: rank.filter(x => x.f.sev === 3 && x.p >= .2).map(x => x.f.name) });
})();
