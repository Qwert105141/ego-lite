// 零件模型。"#系統id 總成名" 開始一個總成；之後每行：名稱 | 車種 | 會怎麼壞 | 對應故障id | 料號或註記
// 料號只填搜尋來源查得到的；以 ? 開頭的是「配備依版本／未查證」註記。
globalThis.MD = globalThis.MD || {};
MD.PARTS_RAW = `
#top 汽缸頭本體
汽缸頭|M|平面變形、火星塞牙滑牙、裂痕|headgasket valveleak|12200-K26-902
汽缸頭|C|平面變形、火星塞牙滑牙、裂痕|headgasket valveleak
汽缸頭墊片|M|燒穿漏氣|headgasket|12251-KYZ-901
汽缸頭墊片|C|燒穿漏氣|headgasket
汽缸頭側蓋|M|O 環滲油|headcover|12341-K26-900
汽缸頭蓋（汽門調整蓋）|B|滲油、螺牙損壞|headcover
頭蓋墊片／O 環|B|硬化滲油|headcover
缸頭螺栓、墊圈與定位銷|B|扭力流失、拉長|headgasket
#top 汽門機構
進氣汽門（MSX 1 支、勁戰 2 支）|B|積碳、桿部磨損|valveleak vc_loose
排氣汽門（MSX 1 支、勁戰 2 支）|B|燒蝕、下沉|valveleak vc_tight
汽門座圈|B|下沉、寬度變大|valveleak vc_tight
汽門導管|B|間隙過大|valveseal valveleak
汽門油封|B|硬化、吃機油|valveseal
汽門彈簧|B|疲乏、斷裂|vspring
彈簧座與汽門鎖片|B|磨損、脫落|vspring
汽門間隙調整螺絲與螺帽|B|鬆動、頂端凹陷|vc_loose vc_tight
進氣搖臂與滾輪|B|滾輪剝離|rocker
排氣搖臂與滾輪|B|滾輪剝離|rocker
搖臂軸|B|磨出段差|rocker
#top 凸輪軸與正時
凸輪軸|B|凸輪尖磨平|cam
凸輪軸培林|B|鬆曠、剝離|cam
凸輪軸止擋片|B|磨損、軸向竄動|cam
凸輪齒盤|B|齒尖磨損、螺栓鬆|camchain timing
內鏈條（正時鏈條）|B|拉長|camchain timing
內鏈導板|C|溝痕、斷裂|camchain
張力臂（後導板）|C|溝痕、斷裂|camchain tensioner
內鏈張力器（自動頂桿式）|C|彈簧疲乏、棘輪卡住|tensioner
張力器墊片|C|滲油|tensioner headcover
張力臂|M|磨損|tensioner|14500-K26-900
張力器彈簧|M|疲乏|tensioner|14541-GB4-681
張力器推桿|M|磨短、卡滯|tensioner|14550-GB0-911
推桿橡膠頭|M|硬化、磨平|tensioner|14566-086-030
內鏈導輪（上）|M|橡膠磨耗|camchain|14610-KYY-901
內鏈導輪（下）|M|橡膠磨耗|camchain|14670-KYZ-900
張力器密封螺栓|M|滲油|drainbolt tensioner|90081-035-000
#btm 汽缸與活塞
汽缸本體|B|磨耗、直紋刮傷|cylinder ring
汽缸底座墊片與定位銷|B|滲油|basegasket
活塞|B|裙部刮傷、頂部積碳|cylinder carbon seize
第一道壓縮環|B|磨耗、斷裂|ring
第二道壓縮環|B|磨耗、卡死|ring
油環組|B|張力不足、積碳卡死|ring
活塞銷|B|磨損敲擊|pistonpin
活塞銷扣環|B|脫落刮缸|pistonpin cylinder
#btm 曲軸與曲軸箱
曲軸曲柄（左、右）|B|偏擺、軸頸磨損|crankbrg bigend
連桿|B|小端磨損、彎曲|bigend pistonpin
連桿大端滾針軸承與曲柄銷|B|鬆曠敲擊|bigend
曲軸主軸承（左）|B|剝離、鬆曠|crankbrg
曲軸主軸承（右）|B|剝離、鬆曠|crankbrg
曲軸油封|B|唇口硬化漏油|crankseal
正時驅動齒輪|B|齒磨損|timing camchain
曲軸箱左、右半|B|軸承座鬆曠、裂損|crankbrg basegasket
曲軸箱接合墊片|B|滲油|basegasket
曲軸箱右蓋與墊片|M|滲油|basegasket
電盤側蓋與墊片|B|滲油、線套漏油|basegasket crankseal
#lub 潤滑系統
機油|B|不足、劣化、乳化、過多|oillow oilbad oilover oilwater
油尺／加油蓋與 O 環|B|滲油|oilover drainbolt
洩油螺絲|B|滑牙|drainbolt
洩油螺絲墊片|B|重複使用滲油|drainbolt
機油幫浦內、外轉子|B|磨損、油壓不足|oilpump
機油幫浦驅動齒輪／鏈條|B|斷裂、磨損|oilpump
機油濾網|B|碎屑堵塞|strainer
離心式濾清器轉子|M|油泥堆積|strainer|?依 Honda 橫置引擎慣用構造，建議拆檢確認
曲軸箱通氣管|B|堵塞、脫落|breather
缸頭供油油道|B|油泥堵塞|strainer oilpump
#cool 強制／自然氣冷
冷卻風扇葉片|C|斷裂、鬆脫|fan
風扇固定螺絲|C|鬆動、斷裂|fan
風扇外蓋|C|破裂、刮擦|fan shroud
汽缸導風罩（上、下）|C|破損、漏裝|shroud
汽缸與缸頭散熱鰭片|B|泥垢堵塞|fins
#int 空氣濾清系統
空氣濾芯|B|堵塞、泡油|airfilter oilover
空濾盒與盒蓋|B|破裂、未密合、進水|airleak airfilter waterin
空濾盒排水管|B|堵塞積油|breather airfilter
空濾連接軟管與束環|B|龜裂、脫落|airleak
#int 節流閥與進氣
節流閥體|B|積碳|tbdirty isc idleadj
節流閥片與軸|B|卡滯、磨損|tbdirty thrcable
怠速調整螺絲|M|跑位、鬆動|idleadj
怠速馬達（ISC）|C|積碳卡滯|isc
進氣歧管|B|橡膠龜裂|airleak
進氣歧管 O 環／墊片|B|老化漏氣|airleak
油門線|B|鏽蝕、分岔|thrcable
油門轉把套管|B|磨損、卡滯|thrcable
真空管|C|脫落、龜裂|map airleak
#fuel 供油系統
油箱|M|鏽蝕、滲漏|badfuel fuelleak fuelfilter
油箱（腳踏板下方）|C|鏽蝕、滲漏|badfuel fuelleak fuelfilter
油箱蓋與通氣孔|B|堵塞、進水|capvent badfuel
汽油|B|用完、變質、含水|nofuel badfuel
汽油幫浦總成|M|葉輪卡住、磨損|pump pumppwr|16700-K26-B01
汽油幫浦總成|C|磨損、異音|pump pumppwr
幫浦濾網|B|堵塞|fuelfilter
燃油調壓閥|B|洩壓|fuelfilter
幫浦座墊片|B|老化滲漏|fuelleak
高壓油管與快速接頭|B|硬化、未扣緊|fuelleak
噴油嘴|B|堵塞、線圈斷路|injclog injelec
噴油嘴 O 環與固定座|B|漏油、漏氣|fuelleak airleak
油量浮筒感知器|B|電阻片磨損|fuelsender
#ign 點火系統
火星塞|M|積碳、間隙變大|plug flooded|NGK CPR6EA-9
火星塞|C|積碳、間隙變大|plug flooded|NGK CR7E
火星塞帽|B|裂縫漏電|plugcap
高壓線|B|硬化漏電|plugcap
點火線圈|M|層間短路|coil|30510-K26-B01
點火線圈|C|層間短路|coil|1MS-H2310-00
曲軸位置感知器（脈衝線圈）|B|斷路、間隙不當|ckp
#ign 噴射控制
ECU|B|進水、內部故障|ecu
節流閥位置感知器（TPS）|B|磨損、接觸不良|tps
進氣溫度感知器|B|斷路、短路|iat
引擎溫度感知器|B|斷路、短路|eot
進氣壓力感知器（MAP）|C|斷路、管路堵塞|map
傾倒感知器|B|觸發、裝反|tip
診斷插頭|B|氧化、進水|harness
#exh 排氣系統
排氣管前墊片|B|燒蝕漏氣|exgasket
排氣管螺帽與螺樁|B|鏽斷、鬆動|exgasket
排氣管本體與消音器|B|鏽穿、隔板脫落|muffler
觸媒轉換器|B|碎裂堵塞|exclog muffler
含氧感知器|B|污染、線斷|o2
排氣管隔熱板|B|螺絲鬆動共振|rattle muffler
#start 啟動系統
啟動馬達總成|B|轉子燒損|motor_st
啟動馬達碳刷|B|磨短|motor_st
啟動馬達 O 環|B|滲油|motor_st basegasket
啟動繼電器|B|接點燒蝕|relay_st
啟動鈕|B|氧化|btn_st
啟動單向離合器（啟動盤）|B|滾柱、彈簧磨損|oneway
啟動大齒輪／過橋齒輪|B|崩齒|oneway
啟動鏈條或惰輪|B|拉長、崩齒|oneway|?兩車傳動形式請以零件圖確認
空檔開關|M|接觸不良|inhibit_m
離合器開關|M|卡住、斷線|inhibit_m
踩發桿|C|鬆動、滑齒|kickmech
踩發軸、回彈簧|C|斷裂、不回|kickmech
踩發小齒輪與扇形齒|C|崩齒、卡滯|kickmech
#chg 充電與電瓶
電瓶（12V 3.5Ah）|M|硫化、虧電|batt|YTZ5S（31500-K26-911AH）
電瓶（12V 6Ah）|C|硫化、虧電|batt|YTX7A-BS
電瓶正、負極線與搭鐵|B|鬆動、氧化|battterm
飛輪（磁鐵轉子）|B|磁鐵脫落、鍵槽損壞|stator ckp
定子發電線圈|B|燒損|stator
整流穩壓器|B|擊穿、過充|rect volt_c
主保險絲（15A）|M|熔斷|fuse_main
主保險絲（30A）|C|熔斷|fuse_main
分路保險絲|B|熔斷|harness fuse_main pumppwr
改裝電器與防盜器接線|B|漏電、短路|drain harness
#clutch 離合器總成
離合器外殼（大籃）|M|溝槽敲痕|clbasket|22100-KPG-T00
外殼導套|M|磨損|clbasket|22116-KPG-T00
離合器中心套|M|花鍵磨損|clwarp clbasket|22120-KPG-T00
摩擦片 ×3|M|磨薄、燒焦|clplate|22201-KPG-T00
鋼片 ×4|M|翹曲、燒藍|clwarp clplate|22321-KPG-T00
壓盤|M|刮傷、變形|clplate clwarp|22350-KPG-T00
彈簧壓板（分離板）|M|裂損|cllifter clspring_m|22361-KPG-T00
離合器彈簧 ×6|M|疲乏|clspring_m|22401-KPH-900
分離軸承|M|磨損異音|cllifter
分離推桿與搖臂|M|磨短|cllifter
離合器線|M|鏽蝕斷股|clcable cladj
離合器拉桿與座|M|彎曲、樞軸磨損|clcable cladj
一次減速主、被動齒輪|M|點蝕|primary
#gear 四速變速箱與打檔
主軸與齒輪組（1–4 檔）|M|狗齒磨圓|geardog
副軸與齒輪組（1–4 檔）|M|狗齒磨圓|geardog
主軸軸承|M|剝離|gearbrg_m
副軸軸承|M|剝離|gearbrg_m
撥叉（左、右）|M|彎曲、爪部磨損|shiftfork
撥叉軸|M|彎曲|shiftfork
打檔鼓|M|溝槽磨損|shiftdrum shiftfork
檔位定位臂、滾輪與彈簧|M|磨損、斷裂|shiftdrum
打檔軸與回位彈簧|M|彈簧斷裂|shiftspring
打檔桿|M|彎曲、鬆動|shiftlever
副軸油封|M|漏油|spr_seal
打檔軸油封|M|漏油|spr_seal
#gear 後齒輪箱
齒輪油|C|不足、劣化|gearoil
驅動軸（後普利軸）|C|花鍵磨損|gearbrg_c
中間軸與齒輪|C|點蝕、崩齒|gearbrg_c
後輪軸與齒輪|C|點蝕、軸面磨溝|gearbrg_c gearseal_c
齒輪箱培林（整組）|C|剝離異音|gearbrg_c
驅動軸油封|C|漏油進傳動箱|gearseal_c cvtwet
後輪軸油封|C|漏油到後煞車|gearseal_c
齒輪箱蓋墊片|C|滲油|gearseal_c
齒輪油洩油與加油螺絲|C|滲油、滑牙|gearseal_c gearoil
#cvt 前組（普利盤）
傳動皮帶|C|變窄、龜裂、斷裂|belt beltsnap
普利盤（滑動盤）|C|滑道磨溝|variator roller
風葉盤（固定盤）|C|盤面磨損、葉片斷|variator cranknut
普利珠 ×6|C|磨平吃珠|roller wrongratio
滑鍵（滑塊）|C|磨損鬆曠|variator
壓板（鐵板）|C|磨損|variator
普利盤軸襯（套筒）|C|磨損晃動|variator
普利盤螺帽與墊圈|C|鬆脫|cranknut
#cvt 後組（開閉盤與離合器）
開閉盤（活動盤）|C|溝槽磨損|torquecam
開閉盤（固定盤）|C|盤面磨損|torquecam belt
導銷與導銷滾子|C|缺油磨損|torquecam
開閉盤油封與 O 環|C|油脂外漏|torquecam cvtwet
開閉盤滾針軸承與培林|C|乾掉、剝離|cvtbrg
大彈簧|C|疲乏|mainspring wrongratio
離合器蹄片組|C|磨耗、硬化|shoe
離合器小彈簧 ×3|C|疲乏、斷裂|clspring
離合器底板與緩衝橡膠|C|鬆曠|shoe
碗公（離合器外蓋）|C|失圓、發藍|bell
碗公固定螺帽|C|鬆脫|bell cranknut
#cvt 傳動箱
傳動外蓋|C|裂損、變形|cvtwet
傳動外蓋墊片／膠條|C|老化進水|cvtwet
傳動蓋後軸培林|C|剝離異音|cvtbrg
傳動箱濾棉|C|堵塞|cvtfilter
傳動箱進、排氣管|C|破裂進水|cvtwet cvtfilter
#drv 鏈條傳動
前齒盤（15T）|M|齒尖磨鉤|chainworn|23801-K26-900
前齒盤固定片與螺絲|M|鬆脫|sprocket_nut
後齒盤|M|齒尖磨鉤|chainworn
後齒盤螺栓、螺帽|M|鬆動|chainworn cushion
鏈條（420）|M|拉長、死點|chainworn chainslack
鏈條快扣（接頭）|M|脫落、裝反|chainworn chainslack
鏈條調整器|M|左右不一致、滑牙|chainalign chainslack
鏈條護蓋與滑塊|M|磨穿、鬆動|chainslack rattle|40510-K26-B00
後輪緩衝橡膠|M|硬化|cushion
後齒盤座軸承|M|鬆曠|whlbrg_r cushion
#fbr 前煞車
前煞車拉桿與樞軸|B|彎曲、缺油|levercable
前煞車總泵與皮碗|B|壓力回漏|mcyl
煞車油與油壺|B|吸水、進空氣|brkair
前煞車油管與銅墊片|B|龜裂、滲漏|hose
前卡鉗與活塞|B|卡死|caliper
卡鉗油封、防塵套|B|老化滲漏|caliper mcyl
卡鉗滑動銷與橡膠套|B|缺油卡滯|caliper
前來令片|B|磨耗、釉化|pad padglaze
來令插銷與彈片|B|鏽蝕、異音|padglaze caliper
前碟盤（220 mm）|M|翹曲、磨薄|disc
前碟盤（245 mm）|C|翹曲、磨薄|disc
#fbr 後碟煞
後煞車踏板與連桿|M|彎曲、卡滯|levercable
後煞車總泵與油壺|M|壓力回漏|mcyl brkair
後煞車油管|M|滲漏|hose
後卡鉗、活塞與滑動銷|M|卡死|caliper
後來令片|M|磨耗|pad padglaze
後碟盤（190 mm）|M|翹曲、磨薄|disc
ABS 輪速感知器與齒圈|M|髒污、線斷|abs|?僅 ABS 版
ABS 油壓模組|M|內部故障|abs|?僅 ABS 版
後碟盤、卡鉗與油管（雙碟版）|C|磨耗、卡滯|pad caliper disc hose|?僅雙碟版
#rbr 後鼓煞（單碟版）
後煞車蹄片|C|磨耗、沾油|drum|?鼓煞版，請依實車確認
煞車鼓內壁|C|磨溝失圓|drum
煞車凸輪與臂|C|缺油卡滯|drum drumadj
後煞車線與調整螺帽|C|拉長、鏽蝕|drumadj
左煞車拉桿|C|彎曲、樞軸磨損|drumadj levercable
#fsus 前叉與轉向
前叉內管|B|鏽點、彎曲|forkseal forkbent
前叉外管|B|磨損、裂損|forkbent forkseal
前叉彈簧|B|疲乏變短|forkoil
前叉油|B|劣化、流失|forkoil forkseal
前叉油封|B|漏油|forkseal
前叉防塵套|B|龜裂|forkseal
前叉襯套與阻尼桿|B|磨損|forkoil
上三角台|M|變形|forkbent
下三角台與轉向柱|B|變形|forkbent headbrg
上、下珠碗與珠架|B|壓痕、鏽蝕|headbrg
轉向柱螺帽|B|鬆動|headbrg
龍頭（手把）與固定座|B|彎曲、鬆動|forkbent bodywear
#rsus 後懸吊
後避震器（中置單槍）|M|漏油、失效|shock
後避震器（雙槍）|C|漏油、失效|shock
避震器橡膠襯套與螺栓|B|老化鬆曠|shock
後搖臂|M|變形、裂紋|swingarm framecrack
搖臂軸心與軸襯|M|磨損|swingarm
引擎吊架與橡膠襯套|C|老化鬆曠|enginehanger
#whl 前後輪
前輪圈（12 吋）|B|撞凹、裂紋|rim
後輪圈（12 吋）|B|撞凹、裂紋|rim
前輪胎（120/70-12）|M|磨平、老化|tireworn puncture tirelow
後輪胎（130/70-12）|M|磨平、老化|tireworn puncture tirelow
前輪胎（110/70-12）|C|磨平、老化|tireworn puncture tirelow
後輪胎（120/70-12）|C|磨平、老化|tireworn puncture tirelow
氣嘴|B|龜裂漏氣|puncture
配重塊|B|脫落|balance
前輪軸承與油封|B|鬆曠、進水|whlbrg_f
後輪軸承與油封|M|鬆曠、進水|whlbrg_r
前輪軸與間隔套|B|鬆動、鏽蝕|axle whlbrg_f
後輪軸與螺帽|M|鬆動|axle chainalign
後輪固定螺帽|C|鬆動|axle
#elec 燈光
LED 大燈組|M|模組故障|headlamp
大燈燈泡（鹵素，來源記為 H4）|C|斷絲|headlamp
大燈座與線組|B|燒焦、接觸不良|dimmersw
定位燈／小燈|B|故障|headlamp harness
尾燈與煞車燈|B|斷絲、LED 損壞|taillamp
牌照燈|B|斷絲|taillamp
前方向燈（左、右）|B|燒毀、撞斷|flasher
後方向燈（左、右）|B|燒毀、撞斷|flasher
閃光器（方向燈繼電器）|B|失效|flasher
#elec 儀表、開關與線組
液晶儀表總成|M|進水、缺字|meter
儀表總成|C|進水、缺字、指針故障|meter|1MS-H3510-00
車速感知器|M|沾鐵粉、斷線|spdsens_m
碼表線與前輪碼表齒輪|C|扭斷、磨損|spdcable_c
主開關（電門鎖）|B|接點磨損|keysw
紅色熄火開關|M|氧化、誤關|killsw
左手把開關組（遠近燈、方向燈、喇叭）|B|氧化|dimmersw flasher horn
前、後煞車燈開關|B|卡住、失調|brksw inhibit_c
側柱開關|M|髒污、斷線|sidestand|?依各國版本配備
喇叭|B|氧化、進水|horn
主線組|M|磨破、斷線|harness|32100-K26-B00
主線組|C|磨破、斷線|harness
幫浦繼電器／主繼電器|B|接點燒蝕|pumppwr|?配置依版本，請對照線路圖
插頭與端子|B|氧化、鬆脫|harness battterm
#body 車架與腳架
車架（鋼管）|B|裂紋、鏽蝕、變形|framecrack forkbent
引擎固定螺栓|M|鬆動|mount
引擎吊架螺栓|C|鬆動|mount enginehanger
側柱與彈簧|B|彈簧疲乏、軸鬆|stand
中柱與彈簧|C|軸鏽蝕、晃動|stand
腳踏與腳踏座|B|撞斷、鬆動|bodywear
#body 外觀件
前面板與車頭罩|B|卡榫斷裂共振|rattle
側蓋與油箱護蓋|M|卡榫斷裂共振|rattle
H 殼、側條與內箱|C|卡榫斷裂共振|rattle
前土除|B|鬆動、碰胎|rattle
後土除與牌照架|B|斷裂、共振|rattle
坐墊與椅鎖|B|老化、鎖不住|bodywear
置物箱（馬桶）|C|裂損|bodywear rattle|1MS-F473R-00
後扶手／尾架|C|鬆動|rattle bodywear
後視鏡|B|鬆動、斷裂|bodywear rattle
握把套與平衡端子|B|滑動、老化|bodywear
螺絲、卡扣與減震墊|B|遺失共振|rattle
`;
