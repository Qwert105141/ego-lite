# 左營蓮池潭開放世界

瀏覽器裡的 1:1 高雄左營蓮池潭（5,824 × 2,048 公尺，一格一公尺），可走路、開車、開船、開飛機。方塊風與現實風共用同一個世界。

所有要求、模型、操作介面與查驗結果的整理見 [左營蓮池潭開放世界-總整理.md](左營蓮池潭開放世界-總整理.md)。

## 執行

用任何靜態伺服器開 `web/index.html`，例如 `python3 -m http.server -d web 8080`。網址後加 `#voxel` 是方塊風，`#real` 是現實風。需要 WebGL2。

## 資料夾

- `web/`：網頁本體。引擎、玩法、艦艇、武器與介面沿用基隆港開放世界，地標與任務地點為左營重做。
  - `landmark.js`、`landmark.json`：龍虎塔、春秋閣、五里亭、玄天上帝像、孔廟、廟宇屋頂與石欄杆的模型。
  - `street.js`：街道物件、招牌與夜市，依路段與門面用固定亂數產生。
  - `real.js`、`post.js`、`lights.js`、`materials.js`、`weather.js`：現實風的面片、倒影、接觸陰影、光束、調色、燈位、材質與天氣。
  - `helm.js`、`port.js`：艦艇自動出港、返航與外海船流。
  - `studio.js`：場景設定面板，時段、天氣、光影、材質與物件都能自己選。
- `gen/`：由公開圖資產生 `world.json`、`extra.json`。
  - `fetch.py` 下載圖資；`s0_emap` 到 `s7_export` 依序執行，`run.sh` 從 `s4` 一次跑完。
  - 圖資資料夾由環境變數 `KL_GEO` 指定，輸出位置由 `KL_OUT` 指定。原始圖資不在本庫。
  - `pond.py`、`statues.py`、`landmarks.py` 產生潭邊地標，`navybase.py` 產生虛構外海基地，`cityrooms.py` 產生店家室內。

## 檢查程式

- `gen/audit.py`：房屋與道路重疊、高低差、坡度、斷頭路。
- `gen/rooms.py`：每間房都走得到。
- `gen/alleys.py`：巷道淨寬。
- `gen/drive.py`：車子能不能從路的一端開到另一端。

## 真實與虛構

路面、水域、建築外輪廓與地標位置依公開圖資。建築高度、街屋分戶、室內隔間與街道物件位置是推估。真實軍港只有岸線；海軍基地、聯絡道、航空母艦、飛行平臺、角色、店家、攤位與大部分武器都是虛構。

## 資料來源

© OpenStreetMap 貢獻者（ODbL）、內政部國土測繪中心、Overture Maps Foundation、AWS Terrain Tiles、維基百科與維基共享資源。
