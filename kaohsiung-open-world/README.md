# 高雄港開放世界

以高雄港為藍本的一比一開放世界（WebGL2，無外部相依）。整個港區分成七段，走路、開車、開船、開飛機、搭渡輪或輕軌都能一路接過去。

- `web/`：網頁端。`index.html` 旁邊需要產生器輸出的 `z1…z7-world.json`、`z1…z7-extra.json`、`far.json`、`routes.json`、`map.jpg`。
- `gen/`：產生器。依序執行 `s0_outlines`、`s1_ground`、`s2_shadow`、`s3_roads`、`s4_world`、`s5_build`、`build`（`ZONE=z1` … `z7`），最後 `far.py`、`routes.py`。
  環境變數 `KH_GEO` 指向圖資資料夾，`KH_OUT` 指向輸出資料夾。
- `tools/`：下載與對位圖資（空拍、電子地圖、Overture／OSM 向量、高程、Sentinel-2）。
- `checks/`：以 Playwright 逐項檢查的腳本（道路逐段走訪、駕駛、任務、大樓門與電梯、介面、區域銜接）。

圖資來源：內政部國土測繪中心空拍與電子地圖、Overture Maps／OpenStreetMap、Copernicus Sentinel-2、Terrain Tiles 高程。
模型中的海上飛行平臺、角色、任務、船名與店招為虛構；建物高度、貨櫃層數與高架高度為推估。
