# 01_Research

智慧門鈴的研究、查證與測試。要交出去的內容放 `03_Project/`。無人機題目的舊研究在[封存索引](../99_Abandoned/Research_Drone_Auth/README.md)。

| 資料夾 | 用途 |
|---|---|
| `notes/` | `concepts/` 概念與背景、`proposals/` 設計與候選、`evidence/` 查證紀錄 |
| `trials/` | 測試與實驗用的程式 |

## 筆記索引

| 檔案 | 內容 | 狀態與結論 | 原稱呼 |
|---|---|---|---|
| [02_智慧門鈴遠端簽收](notes/proposals/02_智慧門鈴遠端簽收.md) | 遠端簽收流程、防詐與分階段規劃的中文設計草稿 | 現行設計，對應 02_Proposal | 遠端簽收 |
| [01_台灣到府收件與智慧櫃](notes/concepts/01_台灣到府收件與智慧櫃.md) | 台灣收領流程、競品與風險 | 參考，私人箱不取代 i 郵箱 | 智慧門鈴 |
| [01_智慧門鈴與單格收件箱](notes/proposals/01_智慧門鈴與單格收件箱.md) | 家庭接待、單次寄放與實驗 | 舊流程（先開箱再確認），已由 02 取代 | 智慧門鈴加金鑰 |
| [智慧門鈴與單格收件箱_產品查證](notes/evidence/智慧門鈴與單格收件箱_產品查證.md) | 官方規定、產品功能及未驗證事項 | 查證，競品未實測 | — |
| [智慧門鈴提案_審查討論](notes/evidence/智慧門鈴提案_審查討論.md) | 對 proposal 的批評與修改決定 | 討論紀錄 | discussion.md |

## 測試程式

| 資料夾 | 內容 | 狀態 |
|---|---|---|
| [智慧門鈴實驗](../03_Project/README.md) | [三階段手冊](../03_Project/manual/manual2.pdf)、[程式與韌體](../03_Project/src/)、[部署準備](../03_Project/src/prepare.py)、[套件](../03_Project/src/requirements.txt)、[驗收測試](../03_Project/src/check.py) | 本機流程已測，待接硬體及跨網路驗收 |
| [trials/doorbell_laser](trials/doorbell_laser/README.md) | NOVA 35 雙蓋收件箱，3 mm 密迪板加工圖、試片與組裝 | 幾何檢查，實體待試切 |
| [混合材質收件箱](trials/doorbell_laser/01_混合材質收件箱.md) | [分材質加工檔](trials/doorbell_laser/doorbell_hybrid.zip)、[組裝圖](trials/doorbell_laser/hybrid.png)與[製圖程式](trials/doorbell_laser/make_hybrid.py)，透明承物板及側牆搭配可拆遮光板 | 幾何檢查，待試切與光測 |
| [trials/doorbell_open_first](trials/doorbell_open_first/) | 舊流程的原型：doorbell.ino、index.html、lab.py | 舊流程，尚未依新流程改寫 |
