// 規格與來源。lv: 1 = 原廠車主手冊／零件目錄（經搜尋摘要取得），2 = 百科、媒體、維修書，3 = 車友論壇或經銷資料
globalThis.MD = globalThis.MD || {};
MD.SOURCES = {
 s1:["2017 Grom125 車主手冊（Honda）","https://cdn.powersports.honda.com/documentum/MWOM/ml.remawmom.2017_31k26a20_grom125.pdf"],
 s2:["Haynes MSX125 維修手冊 2013–2018（Scribd 頁面）","https://www.scribd.com/document/839100370/Haynes-Honda-MSX125-GROM-GROM-SF-13-to-19-Service-Manual"],
 s3:["2017 Grom 原廠零件圖（RevZilla）","https://www.revzilla.com/oem/honda/2017-honda-grom-msx125"],
 s4:["台灣 MSX125 規格介紹（SuperMoto8）","https://www.supermoto8.com/articles/2112"],
 s5:["MSX125／Grom 故障碼表（Motorkit）","https://blog.motorkit.com/en/2026/11/21/honda-msx-125-pgm-fi-fault-codes/"],
 s6:["Grom 幫浦召回公告 16V-661（NHTSA）","https://static.nhtsa.gov/odi/rcl/2016/RCRIT-16V661-1241.pdf"],
 s7:["山葉勁戰（維基百科）","https://zh.wikipedia.org/zh-tw/%E5%B1%B1%E8%91%89%E5%8B%81%E6%88%B0"],
 s8:["Cygnus-X NXC125 車主手冊（ManualsLib）","https://www.manualslib.com/manual/597213/Yamaha-Cygnus-X-Nxc125.html"],
 s9:["Yamaha XC125 維修手冊（ManualsLib）","https://www.manualslib.com/manual/983364/Yamaha-Xc125.html"],
 s10:["勁戰 3 代熄火討論（Mobile01）","https://www.mobile01.com/topicdetail.php?f=661&t=5604801&p=2"],
 s11:["新勁戰故障碼（小老婆論壇）","https://forum.jorsindo.com/thread-17492-1-1.html"],
 s12:["三代勁戰試駕（汽車線上）","https://www.auto-online.com.tw/news/21845"],
 s13:["勁戰車系曲軸異音維修","https://cold92312.pixnet.net/blog/posts/12222696615"],
 s14:["三代勁戰齒輪箱維修","https://zhanmao168.pixnet.net/blog/posts/13031994949"],
 s15:["起步與中速抖動處理（小老婆論壇）","https://forum.jorsindo.com/thread-2534708-1-1.html"],
 s16:["MSX125 打檔與啟動討論（Mobile01）","https://www.mobile01.com/topicdetail.php?f=656&t=4940749&p=2"],
 s17:["2017 Grom SF 電瓶零件圖（RevZilla）","https://www.revzilla.com/oem/honda/2017-honda-grom-msx125/battery?submodel=grom125ac"],
 s18:["勁戰三代 1MS 料號（FindPrice）","https://www.findprice.com.tw/fg/%E6%B8%85%E5%80%89%E5%BA%AB%20%E6%96%99%E8%99%9F:1MS-H2310-00%20YAMAHA%E5%B1%B1%E8%91%89%E5%8E%9F%E5%BB%A0%E9%83%A8%E5%93%81%20%E9%BB%9E%E7%81%AB%E7%B7%9A%E5%9C%88%E7%B8%BD%E6%88%90%20%E5%8B%81%E6%88%B0%E4%B8%89%E4%BB%A3"],
 s19:["五期新勁戰故障碼一長五短（小老婆論壇）","https://forum.jorsindo.com/thread-2363194-1-2.html"],
 s20:["Yamaha FJR1300 補充維修手冊故障碼表","https://www.manualslib.com/manual/802254/Yamaha-Fjr1300-S.html?page=23"]
};
MD.BIKES = {
 M:{name:"Honda MSX125 二代",sub:"MSX125SF／Grom，約 2016–2020 年式",specs:[
  ["引擎","124.9 cc 氣冷單缸 SOHC 2 汽門，PGM-FI",2,"s4"],
  ["缸徑 × 行程","52.4 × 57.9 mm",2,"s4"],["壓縮比","9.3 : 1",2,"s4"],
  ["離合器與變速","濕式多片手拉離合器，4 速，鏈條傳動",2,"s4"],
  ["怠速","1,400 ± 100 rpm",1,"s1"],
  ["火星塞","NGK CPR6EA-9，間隙 0.80–0.90 mm",1,"s1"],
  ["汽門間隙（冷車）","進氣 0.10 ± 0.02 mm，排氣 0.17 ± 0.02 mm",2,"s2"],
  ["機油量","換油約 0.9 L，全拆約 1.1 L",1,"s1"],
  ["鏈條垂度","30–40 mm",1,"s1"],
  ["離合器拉桿間隙","10–20 mm",2,"s2"],
  ["胎壓","前 200 kPa（29 psi）；後輪依車上標籤",1,"s1"],
  ["輪胎","前 120/70-12，後 130/70-12",2,"s4"],
  ["煞車","前 220 mm 碟，後 190 mm 碟",2,"s4"],
  ["來令片","低於 1 mm 視為過度磨耗",2,"s2"],
  ["電瓶","12 V 3.5 Ah，YTZ5S",1,"s17"],["主保險絲","15 A",1,"s1"]]},
 C:{name:"Yamaha 勁戰 三代",sub:"CYGNUS-X NXC125N（1MS），2012–2015 年",specs:[
  ["引擎","124 cc 氣冷單缸 SOHC 4 汽門，噴射",2,"s7"],
  ["缸徑 × 行程","52.4 × 57.9 mm",2,"s7"],["壓縮比","10.0 : 1",2,"s7"],
  ["變速","CVT 皮帶無段變速",2,"s7"],
  ["普利珠","原廠由二代 9 g 改為 10 g",2,"s12"],
  ["火星塞","NGK CR7E，間隙 0.6–0.7 mm（同系列手冊）",1,"s8"],
  ["汽門間隙（冷車）","進氣 0.12 ± 0.02 mm，排氣 0.18 ± 0.02 mm（車友提供）",3,"s10"],
  ["機油量","換油約 0.9 L（同系列手冊）",1,"s8"],
  ["皮帶寬度","新品 19.5 mm，極限 17.5 mm，18,000 km 更換（同系列手冊）",2,"s9"],
  ["輪胎","前 110/70-12，後 120/70-12",2,"s7"],
  ["前煞車","245 mm 碟盤；後煞車依版本為鼓煞或碟煞",2,"s7"],
  ["油箱","7.4 L",2,"s7"],
  ["電瓶","12 V 6 Ah，YTX7A-BS（同系列手冊）",1,"s8"],["主保險絲","30 A（同系列手冊）",1,"s8"]]}
};
// 故障碼 → 訊號。閃法：長閃 = 10，短閃 = 1
MD.CODES = {
 M:{7:["eot","引擎溫度感知器","s5"],8:["tps","節流閥位置感知器","s5"],9:["iat","進氣溫度感知器","s5"],12:["inj","噴油嘴","s5"],21:["o2","含氧感知器","s5"],33:["ecu","ECU（記憶體）","s5"],54:["tip","傾倒感知器","s5"]},
 C:{12:["ckp","曲軸位置感知器","s11",1],13:["map","進氣壓力感知器（斷路或短路）","s11"],14:["map","進氣壓力感知器（管路）","s11"],15:["tps","節流閥位置感知器","s19"],16:["tps","節流閥位置感知器卡住","s20",1],22:["iat","進氣溫度感知器","s20",1],24:["o2","含氧感知器",null,1],28:["eot","引擎溫度感知器",null,1],30:["tip","傾倒感知器","s11"],33:["ign","點火輸出異常","s11"],39:["inj","噴油嘴","s11"],42:["speed","車速訊號","s19",1],46:["volt","供電電壓異常","s11",1],50:["ecu","ECU 內部異常","s11"]}
};
MD.SYSTEMS = {top:"汽缸頭與汽門",btm:"汽缸、活塞、曲軸",lub:"潤滑",cool:"冷卻",int:"進氣與節流閥",fuel:"供油",ign:"點火與噴射控制",exh:"排氣",start:"啟動",chg:"充電與電瓶",clutch:"離合器",gear:"變速箱／齒輪箱",cvt:"CVT 傳動",drv:"鏈條傳動",fbr:"碟煞",rbr:"後鼓煞",fsus:"前叉與轉向",rsus:"後懸吊",whl:"輪胎與輪圈",elec:"燈光、儀表、線路",body:"車架與外觀"};
