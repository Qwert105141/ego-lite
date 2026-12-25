// 故障模型。每行：id | 系統 | 車種(B兩車/M/C) | 常見度1-10 | 風險(3停駛 2儘快 1可短程) | 名稱 | 症狀.機率 ... | 成因 | 怎麼確認 | 怎麼處理
// 機率是專家判斷值（該故障存在時，車主會觀察到這個症狀的機率），不是統計數據。
globalThis.MD = globalThis.MD || {};
MD.FAULTS_RAW = `
batt|chg|B|10|1|電瓶老化或虧電|no_start.6 hard_start.5 cold_hard.45 crank_slow.75 crank_click.55 crank_none.15 meter_reset.7 batt_flat.75 kick_ok.7 long_park.4 light_dim.2 elec_dead.12 horn_dead.15 t_batt_low.85 t_crank_drop.9|鉛酸電瓶極板硫化後內阻變大，靜置電壓可能看似正常，一抽大電流就垮|量靜置電壓，再看按啟動瞬間是否跌破 9.5 V；只看靜置電壓會誤判|充飽再測，仍跌落就換同規格電瓶；換之前先確認充電電壓，否則新電瓶也會壞
battterm|chg|B|6|1|電瓶樁頭鬆動、氧化或搭鐵線不良|no_start.5 crank_none.4 crank_click.45 crank_slow.3 meter_reset.55 elec_dead.45 stall_cut.45 stall_run.3 after_serv.3 light_dim.2 t_crank_drop.35|接觸電阻過高，大電流時電壓都掉在接點上|手扭樁頭是否會動；量電瓶負極到引擎的壓降|清潔氧化物、鎖緊，搭鐵點磨乾淨後重新鎖上
fuse_main|chg|B|4|2|主保險絲燒斷|elec_dead.85 no_start.7 crank_none.7 fuse_blow.7 stall_run.35 after_serv.25 after_wet.15 t_fuse.98|過電流或線路短路使保險絲熔斷|拆出保險絲目視加導通測試|換同安培數；若又燒斷表示有短路，不可改裝更大的保險絲
relay_st|start|B|4|1|啟動繼電器故障|no_start.5 crank_none.45 crank_click.65 kick_ok.8|接點燒蝕，線圈會吸合但主接點不導通|按啟動時量繼電器輸出端有無電瓶電壓；短接兩個大樁頭馬達會轉就是它|更換啟動繼電器
motor_st|start|B|4|1|啟動馬達碳刷磨耗或轉子故障|no_start.45 crank_none.5 crank_slow.45 crank_click.35 kick_ok.8 noise_start.15|碳刷磨短接觸不良，或軸承磨損使轉子拖底|電瓶與繼電器都正常，但馬達端有電仍不轉|換碳刷組或馬達總成
btn_st|start|B|3|1|啟動鈕或啟動線路接觸不良|no_start.4 crank_none.85 kick_ok.8 after_wet.3 interlock.15|開關接點氧化、進水或線路斷裂|按下時量繼電器控制端有無訊號|清潔接點或更換開關組
inhibit_m|start|M|5|1|啟動連鎖未成立（空檔開關、離合器開關）|no_start.4 crank_none.85 kick_ok.5 neutral.2 interlock.55 elec_dead.02|未在空檔或離合器開關失效，啟動電路會被切斷|確認空檔燈亮；打入空檔並拉滿離合器再試，量兩個開關的導通|調整或更換空檔開關、離合器開關
inhibit_c|start|C|5|1|煞車開關失效導致不能電發|no_start.4 crank_none.85 kick_ok.8 tail_fault.6 interlock.5|勁戰需按煞車才能電發；煞車燈開關不導通就沒有啟動訊號|按左右煞車看煞車燈亮不亮；換另一邊煞車再試一次|更換煞車燈開關或修復接頭
killsw|elec|M|3|1|紅色熄火開關在 OFF 或接觸不良|no_start.7 crank_none.6 stall_run.3 stall_cut.25 kick_ok.02 after_wet.15 t_pump_dead.7|開關切斷點火與供油電源|確認開關在 RUN，來回撥動看幫浦有沒有作動聲|切回 RUN；接點氧化就清潔或更換右開關組
sidestand|elec|M|2|1|側柱開關故障（有配備的版本）|no_start.35 crank_none.4 cl_drag.05 stall_run.3 stall_cut.3 after_wet.25 t_nospark.4|側柱收起訊號沒回到 ECU，入檔就被斷火|入檔瞬間熄火時收放側柱再試；量開關導通|清潔、潤滑或更換側柱開關。各國版本配備不同，請先確認車上有沒有
oneway|start|B|4|2|啟動單向離合器（啟動盤）打滑|crank_spin.9 no_start.45 noise_start.65 kick_ok.8 cold_hard.3 hard_start.4|滾柱、彈簧磨損，馬達轉但咬不住飛輪|聽到馬達高速空轉而引擎不轉；拆電盤側檢查滾柱與接觸面|更換單向離合器滾柱組，接觸面有凹痕一起換
kickmech|start|C|3|1|踩發機構磨損或卡住|kick_slip.95 noise_cvt.25|踩發齒輪、回彈簧或扇形齒卡滯磨損|拆傳動蓋檢查小齒輪與扇形齒|清潔上油，更換磨損齒輪或彈簧
stator|chg|B|3|2|發電線圈（電盤內定子）燒損|batt_flat.75 crank_slow.4 light_dim.4 stall_run.35 meter_reset.35 no_start.3 crank_click.2 mil.15 t_chg_low.95 t_batt_low.8|線圈絕緣受熱老化後層間短路，發電不足|拔開定子插頭量各相電阻與對地絕緣，拉轉量交流輸出|更換定子線圈，同時檢查整流器
rect|chg|B|5|2|整流穩壓器故障|batt_flat.65 bulb_blow.45 light_dim.35 crank_slow.35 meter_reset.35 no_start.25 fuse_blow.15 mil.25 light_dead.15 t_chg_low.6 t_chg_high.4 t_batt_low.6|整流元件擊穿會充電不足，穩壓失效則會過充|量充電電壓：低於 13 V 或高於 15 V；再排除定子|更換整流穩壓器並檢查插頭是否燒焦
drain|chg|B|3|1|線路暗電流漏電（防盜器、改裝電器）|batt_flat.8 long_park.35 after_serv.35 no_start.35 crank_slow.4 meter_reset.3 t_batt_low.7|熄火後仍有電器耗電|熄火拔鑰匙，電流表串接負極，逐一拔保險絲找來源|拆除或改接耗電裝置，修復漏電線路
keysw|elec|B|3|2|主開關（電門鎖）接觸不良|elec_dead.55 stall_cut.45 stall_run.35 no_start.4 crank_none.35 meter_dead.25 after_wet.1|接點磨損、線頭被龍頭拉扯斷裂|轉動鑰匙或龍頭時電源忽有忽無|更換主開關或重做接頭
harness|elec|B|4|2|主線組磨破、插頭氧化或進水|stall_cut.55 stall_run.35 after_wet.5 fuse_blow.45 mil.35 elec_dead.2 no_start.3 misfire.25 after_fall.2 light_dead.1 after_serv.2|車頭轉折處線皮磨破搭鐵，或防水插頭進水|發動後左右打龍頭、搖動線組，看是否熄火或燈閃|修補線路、更換端子、重新固定走線並塗絕緣脂
plug|ign|B|8|1|火星塞老化、積碳或間隙不對|hard_start.55 cold_hard.45 no_start.35 misfire.55 bog.45 idle_unst.4 stall_idle.3 power.4 power_hi.35 fuel_bad.35 smoke_blk.15 crank_ok.35 backfire.1 t_plug_black.5 t_plug_wet.25 t_nospark.25|電極磨耗後所需電壓升高，火花變弱或跳不過去|拆下看顏色、量間隙（兩車規格不同，見規格資料）|更換指定熱值的火星塞並調好間隙；若很快又變黑，要找混合氣或機油原因
plugcap|ign|B|4|1|高壓線或火星塞帽漏電|misfire.65 after_wet.5 bog.45 no_start.3 hard_start.35 stall_run.2 power.25 idle_unst.25 crank_ok.25 t_nospark.4|橡膠老化後高壓電沿裂縫跳到引擎|暗處發動看有無藍色漏電火花，或噴水霧重現|剪短線頭重鎖、更換火星塞帽或線圈總成
coil|ign|B|4|2|點火線圈故障|no_start.55 crank_ok.45 stall_hot.35 hot_hard.35 misfire.5 stall_run.35 power_hi.2 mil.35 code_ign.7 bog.3 t_nospark.8|線圈受熱後層間短路，熱車才失效很典型|量一次側與二次側電阻；用正常線圈對換|更換點火線圈
ckp|ign|B|3|2|曲軸位置感知器（脈衝線圈）失效|no_start.65 crank_ok.55 stall_run.4 stall_hot.4 hot_hard.35 mil.4 code_ckp.8 misfire.2 t_nospark.8 t_pump_dead.05|沒有曲軸訊號，ECU 不點火也不噴油|量線圈電阻與間隙，熱車時再量一次|更換感知器；勁戰、MSX 多與定子線圈組成一體
ecu|ign|B|2|2|ECU 本體或電源異常|no_start.45 crank_ok.4 mil.5 stall_run.3 code_ecu.8 idle_unst.2 cold_hard.15 after_serv.15 t_nospark.4 t_pump_dead.4|內部元件故障、進水，或改裝電腦設定不當|先排除供電、搭鐵、感知器後，以正常品對換|更換 ECU 並重做節流閥初始化
tip|ign|B|3|1|傾倒感知器觸發或故障|no_start.6 crank_ok.45 after_fall.6 stall_run.3 mil.4 code_tip.8 t_pump_dead.5 t_nospark.6|車輛傾倒後 ECU 會鎖住供油與點火|車扶正後關電門再重開；檢查感知器有沒有裝正|重開電門解除；仍不行就更換感知器
tps|ign|B|3|2|節流閥位置感知器異常|bog.55 idle_unst.5 idle_high.35 stall_idle.35 power.35 mil.6 code_tps.85 fuel_bad.2 after_serv.2|電阻軌磨損或接頭鬆，ECU 誤判油門開度|量訊號電壓，慢轉油門應平順上升|清潔接頭、重做學習或更換（多為節流閥總成）
iat|ign|B|2|1|進氣溫度感知器異常|cold_hard.3 fuel_bad.35 bog.25 mil.65 code_iat.85 idle_unst.2|開路或短路後 ECU 改用固定值，混合氣偏差|量電阻隨溫度變化|清潔接頭或更換
eot|ign|B|3|1|引擎溫度感知器異常|cold_hard.55 hot_hard.3 hard_start.35 stall_cold.35 fuel_bad.35 smoke_blk.25 idle_unst.3 mil.65 code_eot.85 t_plug_black.3|ECU 誤判溫度，冷車加濃不足或熱車過濃|冷、熱車各量一次電阻|更換感知器並檢查插頭
o2|exh|B|3|1|含氧感知器老化或斷線|fuel_bad.55 idle_unst.25 power.2 bog.2 mil.6 code_o2.85 smoke_blk.2|感知元件被碳或機油污染，回饋修正失準|看訊號電壓是否持續跳動；檢查線有沒有燙斷|更換含氧感知器；先解決吃機油問題再換
map|ign|C|3|2|進氣壓力感知器或管路異常|no_start.35 idle_unst.45 bog.45 stall_idle.35 power.35 mil.65 code_map.85 crank_ok.2 after_serv.25|感知器斷路，或真空管脫落、堵塞|檢查真空管有沒有脫落破裂，再量訊號電壓|接回或更換真空管、感知器
spdsens_m|elec|M|3|1|車速感知器故障|speedo_zero.9 mil.25|感應端沾鐵粉、線斷或插頭鬆|推車時量訊號是否變化|清潔感應端、修線或更換
spdcable_c|elec|C|5|1|碼表線或車速感應斷裂|speedo_zero.92 mil.45 code_speed.85 noise_front.1|碼表線缺油後扭斷，或前輪碼表齒輪磨損|拆下錶頭端，轉前輪看線芯有沒有跟著轉|更換碼表線並上油，磨損則換碼表齒輪
volt_c|chg|C|3|2|供電電壓異常觸發故障碼|mil.7 code_volt.9 meter_reset.45 crank_slow.35 batt_flat.45 idle_unst.15 t_chg_low.45 t_chg_high.3|電瓶、整流或接點不良使 ECU 供電超出範圍|先量靜置與充電電壓，再查 ECU 電源插頭|處理電瓶、整流器或接點後清除故障碼
isc|int|C|5|1|怠速馬達（ISC）髒污或卡滯|idle_unst.65 stall_idle.6 idle_low.45 stall_hot.35 idle_high.25 cold_hard.3 stall_cold.3 after_serv.15 stall_run.05 t_tb_dirty.6|積碳卡住步進馬達，補氣量控制不了|拆檢旁通氣道積碳；開電門聽有無作動聲|用棉棒沾清潔劑擦拭（不要直噴步進馬達），裝回後做怠速學習
idleadj|int|M|5|1|怠速設定偏低或調整螺絲跑位|idle_low.65 stall_idle.55 stall_cold.45 cold_hard.45 idle_high.2 after_serv.25|怠速低於規格時，冷車阻力大就會熄火|熱車後看轉速是否在 1,400 ± 100 rpm|熱車微調怠速螺絲；清潔節流閥後再調
tbdirty|int|B|7|1|節流閥積碳|stall_idle.6 idle_unst.6 idle_low.4 bog.3 cold_hard.3 stall_hot.25 hard_start.25 t_tb_dirty.95 stall_run.05|曲軸箱油氣與回火積碳堵住怠速氣道|拆進氣軟管看節流閥片邊緣|清潔節流閥，完成後做學習／重設
airfilter|int|B|6|1|空氣濾芯堵塞|power.5 power_hi.45 fuel_bad.45 smoke_blk.35 bog.25 idle_low.1 after_wet.1 t_filter.95 t_plug_black.4|進氣受限，混合氣偏濃|打開空濾盒目視|更換濾芯並清潔空濾盒積油
waterin|int|B|2|3|涉水後進氣或電系進水|no_start.75 after_wet.97 crank_ok.35 seized.2 stall_run.45 misfire.35 oil_milk.25 bog.3 elec_dead.1 t_plug_wet.4 t_filter.5|水從空濾進入汽缸或泡到 ECU、插頭；硬打馬達可能頂彎連桿|先不要發動，開空濾盒看有沒有積水，拆火星塞看有沒有水|排水、換機油與空濾，吹乾插頭；傳動箱與齒輪箱也要檢查
airleak|int|B|4|2|進氣歧管或束環漏氣|idle_high.5 idle_unst.5 backfire.3 stall_idle.3 bog.3 power.2 overheat.15 after_serv.35 t_airleak.9 t_plug_white.5|歧管橡膠龜裂或 O 環老化，未計量空氣進入|怠速時對接縫少量噴清潔劑看轉速變化|更換歧管、O 環並鎖緊束環
thrcable|int|B|3|3|油門線卡滯、分岔或自由間隙不當|thr_stick.9 idle_high.35 after_fall.2 after_serv.15 bog.05|線芯鏽蝕或走線打折，節流閥關不回|熄火轉油門，放開應立刻彈回；左右打龍頭再試一次|卡住時不要騎；潤滑或更換油門線並調整間隙
pump|fuel|B|4|2|汽油幫浦故障|no_start.6 crank_ok.55 stall_run.5 stall_hot.25 hot_hard.25 power_hi.35 bog.35 long_park.15 power.25 t_pump_dead.65 t_fp_low.9|馬達磨損或葉輪卡住，油壓建立不起來|開電門聽兩秒作動聲，再量油壓|更換幫浦總成。美規 2014–2015 Grom 有幫浦召回（NHTSA 16V-661），買一代件或外匯車要留意
pumppwr|fuel|B|2|2|幫浦供電中斷（繼電器、保險絲、插頭）|no_start.6 crank_ok.55 stall_run.45 stall_cut.3 fuse_blow.15 after_wet.15 t_pump_dead.95 t_fp_low.9|幫浦本體正常但沒電|開電門瞬間量幫浦插頭電壓|修復線路、插頭或繼電器
fuelfilter|fuel|B|4|2|汽油濾網堵塞或調壓閥失效|power_hi.55 bog.5 power.4 stall_run.25 hard_start.25 t_fp_low.85 fuel_bad.05 t_plug_white.35|油箱鏽渣堵住濾網，高負載時油量跟不上|量油壓，並在加油門時觀察是否下降|更換濾網／幫浦組並清洗油箱
injclog|fuel|B|5|1|噴油嘴阻塞或霧化不良|bog.5 idle_unst.45 power.4 hard_start.35 cold_hard.3 stall_idle.3 fuel_bad.35 no_start.15 long_park.2 misfire.2 crank_ok.1 t_plug_white.35|汽油膠質堆積在噴孔|拆下看噴霧，做流量測試|清洗噴油嘴，效果不佳則更換
injelec|fuel|B|2|2|噴油嘴線圈或電路故障|no_start.75 crank_ok.55 stall_run.35 mil.6 code_inj.88 after_serv.15 t_pump_dead.02|線圈斷路或插頭鬆脫，完全不噴油|量線圈電阻；用噴油嘴測試燈看驅動訊號|修復插頭或更換噴油嘴
badfuel|fuel|B|4|2|汽油變質或含水|no_start.35 hard_start.45 long_park.6 after_refuel.5 bog.45 misfire.35 stall_run.25 idle_unst.3 power.35 crank_ok.3 knock.2 after_wet.1|久放氧化或油箱進水|從油箱取樣靜置，看有沒有分層水珠或酸味|放掉舊油、清洗油箱與油路，加新油
nofuel|fuel|B|5|1|沒有汽油（油表不準）|no_start.55 crank_ok.5 stall_run.55 gauge_bad.55 bog.3 t_fp_low.5|油量低於幫浦吸油口|直接打開油箱看油量，不要只看油表|加油後開關電門數次讓油壓建立
capvent|fuel|B|2|1|油箱蓋通氣孔堵塞|stall_run.55 bog.3 power_hi.3 after_wet.15 after_refuel.05 t_cap_vac.9|油箱產生負壓，騎一段時間後供油不足|熄火時打開油箱蓋，聽到吸氣聲後就能再發動|清通通氣孔或更換油箱蓋
fuelleak|fuel|B|2|3|油管、接頭或油箱墊片漏汽油|leak_fuel.95 fuel_bad.4 hard_start.15 after_serv.25|橡膠油管硬化龜裂、快接未扣好|熄火遠離火源，沿油箱、幫浦座、油管到噴油嘴找濕痕|立刻停駛，更換油管或墊片
flooded|fuel|B|2|1|淹缸（混合氣過濃、火星塞泡濕）|no_start.55 crank_ok.45 leak_fuel.2 smoke_blk.25 hard_start.3 cold_hard.2 t_plug_wet.95|反覆短暫啟動，未燃汽油泡濕火星塞|拆火星塞看是否濕潤|油門全開打馬達數秒排油，或吹乾火星塞再裝回
fuelsender|elec|B|4|1|油量浮筒感知器故障|gauge_bad.92 meter_dead.05|電阻片磨損或浮筒卡住|拆插頭量電阻，上下移動浮筒應連續變化|更換油量感知器
vc_tight|top|B|6|2|汽門間隙過小（汽門關不緊）|stall_hot.6 stall_idle.45 hot_hard.45 idle_unst.45 hard_start.35 power.35 no_start.15 backfire.15 idle_low.25 cold_hard.2 t_vc_tight.95 t_comp_low.55|汽門與座圈下沉使間隙縮小，熱膨脹後關不密，常見於排氣門|冷車在壓縮上死點量厚薄規|調整到規格；若間隙反覆縮小，代表汽門座已受損
vc_loose|top|B|6|1|汽門間隙過大|noise_top.85 power.1 noise.4 t_vc_loose.95 noise_cold.3|調整螺絲或搖臂磨耗，敲擊聲隨轉速變快|冷車在壓縮上死點量厚薄規|調整到規格
valveleak|top|B|5|2|汽門積碳、燒蝕而漏氣|stall_idle.5 stall_hot.5 idle_unst.45 power.5 hard_start.45 no_start.3 backfire.3 hot_hard.35 fuel_bad.3 cold_hard.3 crank_ok.15 t_comp_low.9|積碳墊住汽門面或高溫燒蝕，壓縮從汽門跑掉|缸壓低且滴機油後不回升；漏氣測試聽排氣管、進氣端|除碳、研磨汽門，嚴重時換汽門並修座
valveseal|top|B|5|2|汽門油封硬化|smoke_blue.75 oil_burn.65 cold_hard.05 t_plug_oil.6 power.05|停放時機油沿汽門桿流進燃燒室，發動初期冒藍煙最明顯|冷車發動瞬間或長下坡收油後再加油時冒煙，缸壓正常|更換汽門油封，檢查導管間隙
vspring|top|B|1|2|汽門彈簧疲乏或斷裂|power_hi.6 noise_top.35 misfire.25 no_start.15 power.3 t_comp_low.2|高轉時汽門跟不上凸輪|拆檢量自由長|更換彈簧組
rocker|top|B|3|2|搖臂、滾輪或搖臂軸磨損|noise_top.8 power.2 noise.4 oil_burn.02 t_oil_metal.25 t_vc_loose.35|潤滑不足使滾輪剝離、軸孔變鬆|間隙調好後噠噠聲仍在，拆頭蓋檢查|更換搖臂與軸，並確認上部供油
cam|top|B|2|2|凸輪軸磨損或軸承損壞|noise_top.65 power.45 power_hi.35 noise.4 t_oil_metal.35|凸輪尖磨平使升程不足，或兩端培林鬆曠|量凸輪高度，徒手轉培林|更換凸輪軸與培林
camchain|top|B|4|2|內鏈條（正時鏈條）拉長或導板磨耗|noise_chain.85 noise.4 power.15 noise_top.2 stall_idle.05 noise_cold.3|鏈節磨耗後拍打導板與鏈室|張力器已伸到底仍有聲音，拆蓋看正時記號偏移|更換內鏈條、導板與張力器
tensioner|top|B|4|2|內鏈條張力器失效|noise_chain.8 noise.4 noise_start.2 cold_hard.02 noise_cold.45|張力器彈簧疲乏或棘輪不再前推。MSX 是下方推桿加滾輪式，勁戰是側面自動張力器|冷車初發最明顯；拆下檢查伸出與鎖定是否正常|更換張力器與墊片，MSX 同時檢查推桿頭與滾輪
timing|top|B|1|3|正時跳齒|no_start.7 crank_ok.4 power.4 backfire.35 noise_chain.35 hard_start.3 idle_unst.25 after_serv.3 t_comp_low.7|內鏈過鬆或裝配錯誤，汽門開閉時機跑掉|拆蓋核對飛輪與凸輪齒盤記號|不要再打馬達，重新對時並檢查汽門是否頂彎
headgasket|top|B|2|2|汽缸頭墊片漏氣|power.5 leak_top.45 noise_exh.25 hard_start.35 overheat.3 no_start.2 idle_unst.25 t_comp_low.85|過熱變形或螺栓扭力不足|在缸頭接縫塗肥皂水看冒泡|量缸頭平面度，更換墊片並依序鎖到規定扭力
headcover|top|B|5|1|汽缸頭蓋墊片／O 環滲油|leak_top.9 smell_burn.15 smoke_blue.05|橡膠墊片受熱硬化|清潔後騎一段再看滲出位置|更換墊片與 O 環
ring|btm|B|4|2|活塞環磨損或卡死|oil_burn.7 smoke_blue.65 power.5 hard_start.35 cold_hard.3 power_hi.3 fuel_bad.3 no_start.1 t_comp_low.8 t_comp_oil.9 t_plug_oil.65|環張力不足，機油竄入、壓縮漏到曲軸箱|滴機油後缸壓回升；看曲軸箱通氣管冒煙量|更換活塞環，並量汽缸磨耗決定是否搪缸
cylinder|btm|B|2|3|汽缸或活塞刮傷|power.55 noise_btm.35 oil_burn.5 smoke_blue.5 overheat.4 knock.1 noise.4 t_comp_low.75 t_comp_oil.6 t_oil_metal.5|缺油或過熱使活塞裙咬傷缸壁|內視鏡從火星塞孔看缸壁直紋刮痕|搪缸或更換汽缸活塞組，並找出缺油或過熱原因
seize|btm|B|1|3|引擎縮缸咬死|seized.9 no_start.8 overheat.5 stall_run.6 crank_click.4 power.25 t_oil_low.6 t_oil_metal.5|嚴重缺油或過熱，活塞、曲軸咬死|拆火星塞後用扳手轉曲軸，仍轉不動|停止發動，拆缸檢修
bigend|btm|B|2|3|連桿大端軸承磨損|noise_btm.85 noise.4 vib_idle.2 power.15 t_oil_metal.6|機油劣化或不足使滾針軸承鬆曠|活塞在上死點附近上下撥動連桿感覺間隙|更換曲軸總成或連桿組，並清洗油路
crankbrg|btm|B|4|2|曲軸培林（軸承座）鬆曠|noise_btm.75 noise.4 vib_idle.25 noise_whine.15 vib.2 t_oil_metal.35 noise_cold.4|軸承或軸承座磨耗。勁戰車系論壇常見此例，怠速「摳摳」聲、升溫後變小|拆掉傳動組後從電盤側聽音；檢查曲軸徑向間隙|更換曲軸培林，軸承座鬆曠時要加工
pistonpin|btm|B|1|2|活塞銷或活塞裙間隙過大|noise_top.35 noise_btm.4 noise.4 cold_hard.02 knock.2 noise_cold.75|冷車拍擊、熱車後變小|冷熱車對比聲音，拆檢量間隙|更換活塞、活塞銷
carbon|btm|B|3|1|燃燒室積碳|knock.65 fuel_bad.2 overheat.2 idle_unst.2 hot_hard.1 power.15|積碳提高壓縮比並形成熱點，導致爆震|內視鏡看活塞頂|除碳，使用指定辛烷值汽油
basegasket|btm|B|2|1|汽缸底座或曲軸箱接合面滲油|leak_btm.7 leak_oil.6|墊片老化或接合面受損|清潔後撒粉找滲漏起點|更換墊片，清潔接合面後依扭力鎖緊
crankseal|btm|B|3|2|曲軸油封漏油|leak_btm.6 leak_oil.6 smell_burn.12 slip.12 oil_burn.25 noise_cvt.02|油封唇硬化。勁戰左側漏油會流進傳動箱，造成皮帶打滑|拆電盤蓋或傳動蓋看曲軸端有沒有油|更換油封，受油污的皮帶與離合器要清潔或更換
drainbolt|lub|B|5|1|洩油螺絲或墊片滲油、滑牙|leak_btm.9 leak_oil.6 after_serv.6 oil_burn.1|墊片重複使用或鎖太緊滑牙|看油滴是否從洩油螺絲開始|換新墊片並依扭力鎖緊；滑牙要護牙修復
oillow|lub|B|6|3|機油量不足|noise_top.5 overheat.4 noise.4 oil_burn.45 power.2 noise_btm.25 leak_oil.2 smell_burn.05 t_oil_low.98|消耗或漏油後未補充，汽缸頭最先缺油|油尺確認油面|立刻補到規定範圍，再找出是漏掉還是燒掉
oilbad|lub|B|4|1|機油劣化或規格錯誤|noise_top.35 shift_hard.35 power.15 cl_drag.15 slip.1 overheat.15 noise.3 after_serv.15 t_oil_old.85|黏度下降使油膜變薄。MSX 是濕式離合器，誤用含減摩劑機油會打滑|看里程與油質，MSX 確認是機車用油（JASO MA）|更換規定黏度機油並清潔濾網
oilover|lub|B|3|1|機油加太多|oil_burn.1 smoke_blue.35 power.25 after_serv.55 leak_oil.25 t_filter.3 t_plug_oil.25|油面過高被曲軸打成泡沫，從通氣管進入空濾|油尺確認超過上限，空濾盒有機油|放掉多餘機油，清潔空濾盒
oilwater|lub|B|3|2|機油乳化（水氣或進水）|oil_milk.92 after_wet.4 long_park.15 noise_top.1|短程騎乘水氣蒸不掉，或涉水進水|看油尺與加油蓋內側|更換機油；涉水後要連換並檢查空濾、傳動箱
oilpump|lub|B|1|3|機油幫浦磨損或驅動失效|noise_top.65 overheat.55 noise.4 noise_btm.35 seized.15 t_oil_metal.45 power.2|供油壓力不足，上部零件先壞|鬆開上部油路螺絲，怠速看有沒有機油流出|立即熄火，更換機油幫浦並檢查受損零件
strainer|lub|B|3|2|機油濾網（MSX 含離心濾清器）堵塞|noise_top.4 overheat.3 noise.35 t_oil_metal.35 oil_burn.02 t_oil_old.3|碎屑堵住吸油口，供油量下降|換油時拆洗濾網，看碎屑種類|清洗濾網與離心濾清器轉子，出現大量金屬屑要拆檢
breather|lub|B|2|1|曲軸箱通氣管堵塞或脫落|leak_oil.45 leak_top.2 oil_burn.25 t_filter.25 idle_unst.1 t_breather.92|內壓升高把油從油封擠出|檢查通氣管有沒有打折、積水或油泥|清通或更換管路
fan|cool|C|3|3|冷卻風扇葉片斷裂或鬆脫|noise_fan.8 overheat.6 vib_idle.2 vib.2 power.1|強制氣冷靠曲軸端風扇，缺葉就散熱不良並失去平衡|拆右側風扇蓋目視|更換風扇，檢查固定螺絲與風罩
shroud|cool|C|2|2|導風罩破損或漏裝|overheat.65 noise_fan.3 after_serv.35 power.2 noise_body.2|冷風沒被導到汽缸|檢查導風罩卡榫與缺口|裝回或更換導風罩
fins|cool|B|2|1|散熱鰭片被泥垢堵塞|overheat.7 power.25 knock.2|泥、油垢隔熱|目視汽缸與缸頭鰭片|冷車清洗鰭片
exgasket|exh|B|4|1|排氣管前墊片漏氣|noise_exh.85 backfire.4 noise.3 power.1 after_serv.3 idle_unst.05|墊片燒蝕或螺帽鬆動，空氣被吸入排氣管|冷車發動時手靠近接口感覺噴氣（不要碰觸）|更換墊片，均勻鎖緊螺帽
muffler|exh|B|2|1|排氣管鏽穿、內部隔板或觸媒鬆脫|noise_exh.75 noise.3 power.2 after_fall.1 noise_body.15|冷凝水鏽蝕或撞擊|冷車輕敲聽內部異物聲|補焊或更換排氣管
exclog|exh|B|1|2|排氣管或觸媒堵塞|power.65 power_hi.65 overheat.35 hard_start.2 idle_unst.15 no_start.05|積碳或觸媒碎裂造成背壓過高|冷車檢查管口排氣是否微弱，用排氣背壓測試|更換排氣管；先解決吃機油或過濃問題
belt|cvt|C|7|2|傳動皮帶磨耗、硬化|power_hi.5 power.35 slip.55 vib_mid.25 vib_go.25 noise_cvt.35 power_lo.3 fuel_bad.25 smell_burn.3 vib.15 t_belt.95|皮帶變窄後變速比範圍縮小，表面硬化會打滑|量寬度：新品 19.5 mm，極限 17.5 mm|到限或滿 18,000 km 更換，並清除箱內粉塵
beltsnap|cvt|C|3|3|傳動皮帶斷裂|no_drive.92 noise_cvt.4 smell_burn.25 slip.3 stall_run.05 t_belt.95|皮帶老化或受油污後斷裂|引擎能轉但後輪完全沒動力，拆蓋即見|拖吊；更換皮帶並清掉纏繞碎屑，檢查踩發與油封
roller|cvt|C|7|1|普利珠磨平（吃珠）|vib_mid.65 power_lo.35 power_hi.4 noise_cvt.35 power.3 vib.25 bog.15 t_roller.95|珠子磨出平面後，在滑道上跳動而非滾動|拆普利盤檢查珠子|整組更換同重量普利珠（三代原廠由 9 g 改為 10 g），檢查滑道
variator|cvt|C|4|2|普利盤滑道、軸襯或滑鍵磨損|noise_cvt.6 vib_mid.45 power_hi.25 vib.2 power.2 noise.3 t_roller.3|軸襯間隙過大使普利盤晃動、撞擊|拿起普利盤套上軸襯搖晃看間隙；檢查滑鍵塑膠塊|更換普利盤、軸襯與滑鍵
cranknut|cvt|C|1|3|普利盤固定螺帽鬆脫|noise_cvt.75 no_drive.35 after_serv.55 slip.25 vib.2|扭力不足，花鍵齒被打壞|拆蓋檢查螺帽與風葉盤齒|立即停駛，更換損傷的花鍵件並依扭力鎖緊
shoe|cvt|C|6|1|離合器蹄片磨耗或硬化|vib_go.6 slip.4 power_lo.5 smell_burn.25 noise_cvt.25 vib.25 no_drive.05 t_shoe.95|摩擦材硬化後咬合時斷時續|拆碗公看蹄片厚度與亮面|更換蹄片組，並清潔碗公
bell|cvt|C|6|1|碗公失圓、過熱發藍或積粉|vib_go.7 noise_cvt.35 smell_burn.2 vib.3 after_wet.2 power_lo.15 t_bell.95|高溫後變形，接觸面跳動。手工用砂紙磨只會短暫改善|目視變色，量內徑圓度|清潔粉塵；失圓就更換，不建議手磨
clspring|cvt|C|4|2|離合器小彈簧疲乏或斷裂|creep.75 vib_go.45 stall_idle.15 noise_cvt.25 vib.2 idle_low.1 power_lo.15|彈簧變軟，蹄片在怠速就張開|怠速架中柱看後輪是否持續被帶動、手煞得住嗎|整組更換小彈簧
mainspring|cvt|C|3|1|大彈簧疲乏|slip.45 power_lo.4 power.3 vib_go.15 power_hi.05 smell_burn.15 t_mspring.92|後普利夾緊力不足，皮帶打滑|量自由長並與新品比較|更換大彈簧
torquecam|cvt|C|4|1|開閉盤導銷缺油或溝槽磨損|vib_mid.35 power_lo.45 vib_go.25 power.25 noise_cvt.25 slip.2 jerk.2 vib.15|開閉盤卡滯，再加速時降不了檔|拆後組扭轉開閉盤看是否順暢|清潔後重上耐高溫油脂，磨損則更換並換油封
cvtbrg|cvt|C|3|2|傳動後軸或開閉盤培林損壞|noise_cvt.7 noise.35 noise_whine.25 vib.1 t_cvtbrg.92|粉塵與高溫使油脂乾掉|拆皮帶後徒手轉後組聽聲|更換培林
cvtwet|cvt|C|3|2|傳動箱進水或進油|slip.7 after_wet.6 noise_cvt.3 power_lo.35 no_drive.25 smell_burn.1 after_serv.1|皮帶與盤面有水或油，摩擦力喪失|拆蓋看有沒有水痕或油污|清潔擦乾；有油要找曲軸或齒輪箱油封
cvtfilter|cvt|C|3|1|傳動箱濾棉堵塞|smell_burn.5 power.15 noise_cvt.1 overheat.1|冷卻風量不足，皮帶壽命縮短|拆傳動箱濾棉目視|清潔或更換濾棉
gearoil|gear|C|4|2|齒輪油不足或劣化|noise_whine.6 noise.3 t_gear_metal.3 leak_gear.2 noise_cvt.05|油膜不足使齒輪與培林磨耗|放出齒輪油看油量、顏色與鐵屑|更換齒輪油，有大量鐵屑就要拆檢
gearbrg_c|gear|C|4|2|齒輪箱培林或齒輪磨損|noise_whine.88 noise.35 rear_sway.12 leak_gear.2 vib.1 jerk.2 t_gear_metal.8 t_whl_play.35|培林剝離或齒面點蝕，聲音隨車速升高|架中柱轉後輪聽聲、手感有無顆粒|更換全組培林、油封；齒輪受損成對更換
gearseal_c|gear|C|4|2|齒輪箱或後輪軸油封漏油|leak_gear.93 leak_oil.3 brk_weak.3 noise_whine.15|油封老化或軸心磨出溝。油可能流到後煞車|拆後輪看軸心周圍油漬|更換油封與墊片，受油污的來令要換
cladj|clutch|M|6|1|離合器拉線間隙不當|cl_drag.5 stall.25 cl_lever.55 slip.35 shift_hard.45 neutral.45 after_serv.2 vib_go.1 t_cl_free.95|間隙太大切不開，太小會一直半離合|量拉桿末端自由行程是否 10–20 mm|先調拉桿端再調引擎端
clcable|clutch|M|3|2|離合器線鏽蝕、斷股|cl_lever.8 cl_drag.35 shift_hard.3 neutral.2|線芯生鏽阻力變大，拉桿孔處最容易斷股|拆下拉桿看線頭有沒有散開|更換離合器線並潤滑
clplate|clutch|M|5|2|離合器摩擦片磨耗或燒焦|slip.88 power.35 power_hi.35 smell_burn.45 power_lo.3 fuel_bad.15 vib_go.2|摩擦材變薄，彈簧夾緊力不足|高檔位重油門時轉速衝高；拆右蓋量片厚|更換摩擦片（原廠零件圖列 3 片）、鋼片（4 片）並檢查彈簧
clspring_m|clutch|M|2|2|離合器彈簧疲乏|slip.7 power.25 smell_burn.25 power_lo.2|壓緊力下降|量自由長|6 支整組更換
clwarp|clutch|M|3|1|離合器鋼片翹曲或片子沾黏|cl_drag.7 stall.35 shift_hard.5 neutral.5 vib_go.35 cold_hard.02 long_park.3 smell_burn.1|片子過熱變形或久放黏住|拉滿離合器入檔仍拖動；久放後入檔衝一下|更換變形鋼片，換油
clbasket|clutch|M|3|2|離合器外殼溝槽磨痕、軸承鬆曠|noise_clutch.75 cl_drag.35 shift_hard.25 vib_go.3 noise.35|摩擦片耳在外殼敲出凹痕，分離不順|拆右蓋看溝槽|輕微可修平，嚴重更換外殼與導套
cllifter|clutch|M|2|2|離合器分離軸承或推桿磨損|noise_clutch.6 cl_lever.3 cl_drag.45 noise.3 shift_hard.2|軸承磨損，分離行程不足|拉離合器時出現摩擦聲|更換分離軸承與推桿機構
primary|clutch|M|1|2|一次減速齒輪磨損|noise_whine.25 noise_btm.4 noise_clutch.2 noise.4 t_oil_metal.45 t_primary.92|齒面點蝕，聲音隨引擎轉速|拆右蓋看齒面與間隙|成對更換齒輪
shiftfork|gear|M|2|2|撥叉彎曲或磨損|shift_pop.6 shift_hard.65 neutral.25 t_oil_metal.3|暴力換檔使撥叉變形，齒輪咬合不到位|拆曲軸箱檢查撥叉爪厚|更換撥叉與受損齒輪
geardog|gear|M|2|2|齒輪爪（狗齒）磨圓|shift_pop.9 jerk.3 noise.2 t_oil_metal.35|爪角磨圓後受力就滑開|特定檔位重油門才跳檔|成對更換齒輪
shiftdrum|gear|M|3|1|打檔鼓定位機構磨損|neutral.65 shift_hard.45 shift_pop.25 shift_dead.1|定位滾輪或星形板磨損，檔位感模糊|拆右蓋檢查定位臂與彈簧|更換定位臂、彈簧與星形板
shiftspring|gear|M|2|2|打檔軸回位彈簧斷裂|shift_dead.92 shift_hard.45|彈簧疲乏斷裂|踩下後打檔桿軟垂不回|拆右蓋更換回位彈簧
shiftlever|gear|M|4|1|打檔桿鬆動、彎曲或連桿卡滯|shift_dead.4 shift_hard.5 after_fall.4 neutral.25|夾緊螺絲鬆或摔車撞彎|手搖打檔桿看有無空隙|鎖緊、校正或更換打檔桿
gearbrg_m|gear|M|2|2|變速箱軸承磨損|noise_whine.75 noise.35 jerk.1 t_oil_metal.45 noise_clutch.25|軸承剝離，負載時嗡鳴|空檔放離合器有聲、拉起離合器消失，偏向主軸軸承|拆曲軸箱更換軸承
spr_seal|gear|M|3|1|副軸（前齒盤）或打檔軸油封漏油|leak_spr.92 leak_oil.6 leak_btm.25|鏈條過緊或砂粒磨損油封唇|拆前齒盤蓋清潔後觀察|更換油封，檢查鏈條鬆緊度
chainslack|drv|M|8|2|鏈條過鬆或過緊|chain_slack.85 noise_drive.6 jerk.6 shift_hard.2 noise.3 vib.05|鏈條自然磨耗或後輪調整不當|用側柱撐車量下段中央垂度，規格 30–40 mm|調整鏈條，兩側刻度要一致，再鎖緊後軸
chainworn|drv|M|7|2|鏈條或齒盤磨損、死點|noise_drive.75 jerk.5 chain_slack.45 vib_mid.2 vib.2 noise.35 t_chainkink.92 power.05|420 小鏈條負荷大，銷套磨耗後節距拉長，齒尖變鉤狀|後齒盤後緣拉鏈條，能看到半個齒就該換；轉輪找死點|鏈條、前後齒盤一起更換
chainalign|drv|M|2|1|後輪調整不正（鏈條歪斜）|steer_pull.55 noise_drive.45 after_serv.45 tire_wear.2 noise.2|左右調整刻度不一致|比對兩側刻度或拉直線量測|重新校正後輪並鎖緊
cushion|drv|M|2|1|後輪緩衝橡膠老化|jerk.75 noise_drive.3 chain_slack.1|橡膠硬化後，後齒盤座與輪圈有間隙|固定後輪轉動齒盤看間隙|更換緩衝橡膠
sprocket_nut|drv|M|1|3|前齒盤固定片或花鍵磨損|noise_drive.55 jerk.5 no_drive.4 chain_slack.15 after_serv.2|固定螺絲鬆脫，花鍵被磨掉|拆前齒盤蓋，搖動齒盤|更換齒盤與固定片，花鍵壞要換副軸
wrongratio|cvt|C|2|1|改裝普利珠、彈簧搭配不當|after_serv.8 power_lo.35 power_hi.4 slip.25 fuel_bad.4 vib_go.25|珠重與彈簧不匹配，轉速不在有效區|回復原廠設定比較|改回原廠或依轉速重新搭配
pad|fbr|B|8|3|煞車來令片磨耗到底|brk_weak.6 brk_grind.7 brk_squeal.45 brk_soft.25 leak_brake.12 noise.2 t_pad.95|摩擦材用完，鐵板直接磨碟盤|目視來令厚度，低於 1 mm 視為過度磨耗|更換來令片，碟盤有深溝一起換
padglaze|fbr|B|5|1|來令硬化或碟盤污染|brk_squeal.75 brk_weak.5 after_serv.25 noise.2 after_wet.2|過熱釉化，或沾到油、清潔劑|看來令表面是否光亮或有油漬|輕微可打磨；沾油的來令要換，碟盤以煞車清潔劑擦淨
brkair|fbr|B|5|3|煞車油路有空氣或油變質|brk_soft.88 brk_weak.6 after_serv.35 leak_brake.1|空氣可壓縮；吸水的煞車油在高溫會汽化|連按拉桿變硬、放一陣子又變軟|更換煞車油並排氣（油號依油壺蓋標示）
mcyl|fbr|B|3|3|煞車總泵皮碗磨損或漏油|brk_soft.75 brk_weak.5 leak_brake.5 brk_drag.12|皮碗老化，壓力回漏|按住拉桿不放，拉桿會慢慢下沉|更換總泵修理包或總成
caliper|fbr|B|5|3|卡鉗活塞或滑動銷卡滯|brk_drag.85 brk_weak.3 brk_squeal.3 steer_pull.12 overheat.02 vib_brake.15 fuel_bad.12 power.12 noise_front.3|鏽蝕、髒污或滑動銷缺油，放開後不回位|架起車輪，煞放後轉動有明顯拖滯|清潔活塞、滑動銷並上煞車專用油脂，必要時換油封
hose|fbr|B|2|3|煞車油管龜裂或接頭滲漏|leak_brake.8 brk_soft.6 brk_weak.55 after_fall.15|橡膠老化或空心螺絲墊片重用|按住拉桿，檢查油管有沒有鼓起或滲油|更換油管與銅墊片後排氣
disc|fbr|B|4|2|煞車碟盤變形或磨薄|vib_brake.9 brk_weak.2 brk_squeal.15 vib.2 after_fall.15 t_disc_warp.92|過熱翹曲或厚薄不均|量偏擺與厚度，極限以碟盤刻印為準|更換碟盤與來令
levercable|fbr|B|3|2|煞車拉桿、踏板軸缺油或彎曲|brk_drag.5 after_fall.4 brk_on.2 brk_soft.05|樞軸卡滯，煞車沒有完全釋放|手動看拉桿、踏板是否自動回位|清潔潤滑，彎曲就更換
drum|rbr|C|4|2|後鼓煞蹄片磨耗、積粉或沾油（鼓煞版）|brk_weak.6 brk_squeal.5 brk_grind.35 brk_soft.3 brk_drag.2 noise.2|蹄片磨薄或齒輪油滲入|看煞車臂磨耗指示位置，拆輪檢查|更換蹄片、清潔煞車鼓；有油先換油封
drumadj|rbr|C|4|1|後煞車拉線鬆弛或未調整（鼓煞版）|brk_soft.75 brk_weak.5 brk_drag.15 after_serv.15|蹄片磨耗後拉線行程變長|量左拉桿自由間隙|轉後煞調整螺帽，已調到底就換蹄片
abs|fbr|M|2|2|ABS 輪速感知器或模組異常（ABS 版）|abs_lamp.95 after_serv.2 after_fall.15|感知器沾鐵粉、間隙不對或線斷|清潔感知器與齒圈，讀取 ABS 故障碼|修復線路、清潔或更換感知器
headbrg|fsus|B|5|2|龍頭轉向軸承（珠碗）磨損或鬆動|steer_stiff.6 front_play.7 noise_bump.5 vib_hi.4 steer_pull.15 vib.15 vib_brake.1|鋼珠在軸承座壓出凹痕，正中央出現段落感|架起前輪左右轉看有無段落，按前煞前後推看間隙|更換珠碗珠架並調整預緊
forkseal|fsus|B|5|2|前叉油封漏油|leak_fork.95 bouncy_f.3 brk_weak.15 noise_bump.1|油封唇老化或內管鏽點刮傷|內管擦乾，壓數下看油圈|更換油封、防塵套與前叉油，鏽點要處理
forkoil|fsus|B|3|1|前叉油劣化或彈簧疲乏|bouncy_f.75 noise_bump.4 vib_hi.15|阻尼與支撐力下降|按住前煞下壓，應回彈一次就停|更換前叉油，彈簧過短一起換
forkbent|fsus|B|2|3|前叉、三角台或車台變形|steer_pull.75 after_fall.85 vib_hi.35 steer_stiff.25 tire_wear.2|撞擊造成幾何偏移|放鬆三角台後看前叉能否回正，滾動內管量彎曲|校正或更換；車台變形需專業量測
shock|rsus|B|4|1|後避震阻尼失效或漏油|bouncy_r.8 rear_sway.35 noise_bump.35 vib.1|油封漏油或氣體流失|下壓車尾，彈超過兩下即失效；看桿身油漬|更換避震器（勁戰雙槍成對更換）
swingarm|rsus|M|2|2|後搖臂軸襯磨損|rear_sway.75 t_swing.92 noise_bump.3 vib_hi.2 noise_drive.1|軸襯缺油或進水磨損|架起後輪左右推搖臂看間隙|更換軸襯並上油
enginehanger|rsus|C|3|2|引擎吊架橡膠襯套老化|rear_sway.6 t_swing.9 vib_idle.5 noise_bump.35 vib.35 vib_go.2|勁戰引擎兼作後搖臂，襯套壞了車尾會鬆|架中柱左右推後輪，看吊架處位移|更換襯套，檢查吊架螺栓
whlbrg_f|whl|B|4|3|前輪軸承磨損|noise_front.75 vib_hi.35 front_play.25 noise_whine.2 noise.25 t_whl_play.92 speedo_zero.03|進水、油脂流失使內外環鬆曠|架起前輪左右扳動並轉動，有沙沙聲或間隙|更換軸承與油封
whlbrg_r|whl|M|3|3|後輪軸承磨損|noise_whine.55 rear_sway.45 noise.25 t_whl_play.92 noise_drive.15|進水或鏈條過緊加速磨耗|架起後輪左右扳動|更換後輪與齒盤座軸承
rim|whl|B|3|2|輪圈變形|vib_hi.55 vib_mid.25 tire_flat.35 vib.3 after_fall.45|撞坑洞使輪圈失圓|架起車輪轉動，看輪緣與固定點的距離變化|校正或更換輪圈
balance|whl|B|3|1|輪胎平衡或安裝不良|vib_hi.7 after_serv.45 vib.25|換胎後沒有配重或胎唇未到位|看胎唇線與輪緣是否等距|重新安裝並做平衡
puncture|whl|B|7|3|輪胎刺破或氣嘴漏氣|tire_flat.95 rear_sway.35 steer_stiff.15 vib.1 t_tire_low.95|異物刺入或氣嘴橡膠龜裂|噴肥皂水找氣泡|補胎或換胎；胎側破損不可補
tirelow|whl|B|5|2|胎壓不足|steer_stiff.35 fuel_bad.35 rear_sway.3 power.15 tire_wear.25 steer_pull.1 bouncy.05 t_tire_low.95|自然漏氣未補|冷胎量胎壓|補到規定值並複查是否持續下降
tireworn|whl|B|6|2|輪胎磨平或老化|tire_wear.92 rear_sway.25 vib_hi.25 vib.15 brk_weak.1|胎紋低於磨耗標記或橡膠硬化|看磨耗指示塊與製造週期|更換輪胎
axle|whl|B|1|3|輪軸螺帽鬆動|rear_sway.45 front_play.35 noise_bump.35 after_serv.65 vib_hi.35|拆輪後沒鎖到規定扭力|用扭力扳手確認|停駛並依手冊扭力鎖緊
mount|body|B|2|2|引擎固定螺栓鬆動|vib.5 vib_idle.4 noise.3 vib_hi.2 noise_bump.2 after_serv.35|長期震動使螺栓鬆脫|逐一檢查吊點螺栓|依扭力鎖緊，螺紋損傷就更換
headlamp|elec|B|6|2|大燈燈泡或燈組故障|light_dead.92 bulb_blow.2 after_wet.05|勁戰為鹵素燈泡，燈絲會燒斷；二代 MSX 為 LED 燈組|勁戰拆燈泡看燈絲；MSX 量燈組插頭有無供電|勁戰換同瓦數燈泡；MSX 有電不亮則換 LED 燈組
dimmersw|elec|B|2|1|遠近燈開關或大燈線路接觸不良|light_dead.75 light_dim.35 after_wet.2|開關接點燒蝕|遠近燈都試一次，量開關輸出|清潔接點或更換開關組
flasher|elec|B|5|1|方向燈泡、閃光器或開關故障|turn_fault.95 after_wet.1|單顆燈不亮時負載改變，閃爍會變快|先看四顆燈是否都亮，再查閃光器與開關|更換壞掉的燈泡或閃光器；改 LED 要配專用閃光器
taillamp|elec|B|5|2|尾燈／煞車燈燈組故障|tail_fault.85 brk_on.05 bulb_blow.2 after_wet.1|燈泡斷絲、LED 損壞或插座氧化|量燈座電壓|更換燈泡或燈組
brksw|elec|B|4|2|煞車燈開關卡住或失調|tail_fault.8 brk_on.6 batt_flat.15|開關行程跑掉，恆亮或不亮|分別作動前後煞車看煞車燈|調整或更換開關
horn|elec|B|4|1|喇叭或喇叭開關故障|horn_dead.95 after_wet.25|接點氧化或進水|直接供 12 V 給喇叭，會響就查開關與線路|更換喇叭或清潔開關
meter|elec|B|3|1|儀表總成故障或進水|meter_dead.85 speedo_zero.3 gauge_bad.25 after_wet.3 meter_reset.08|防水失效或電路板老化|確認儀表供電與搭鐵正常後仍異常|乾燥或更換儀表總成
rattle|body|B|5|1|車殼卡榫、螺絲鬆動共振|noise_body.92 noise.45 after_serv.3 noise_bump.35 after_fall.25|卡榫斷裂或墊圈遺失|發動後用手逐片壓住，看聲音是否消失|補螺絲、墊片，貼減震棉
stand|body|B|2|2|側柱、中柱彈簧或軸鬆動|noise_bump.4 noise.2 noise_body.25 stall_cut.02 t_stand.92|軸心磨損，過坑時拍打車台|手搖腳架看間隙與回彈力|更換彈簧、潤滑或換軸心
bodywear|body|B|2|1|外觀操控件損壞（後視鏡、握把、椅鎖、腳踏）|after_fall.5 noise_body.4 vib_hi.05|撞擊、日曬老化|目視並用手搖動|更換損壞零件，握把滑動要重新黏合
framecrack|body|B|1|2|車台裂紋或焊道鏽蝕|rear_sway.35 steer_pull.35 after_fall.5 noise_bump.35 vib_hi.25|撞擊或長期鏽蝕|清潔後檢查龍頭管、吊架與焊道周邊|停駛，交由專業單位判斷可否修復
`;
