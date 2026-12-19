# 03_Project

要交出去的成品：正式程式碼與最終實驗資料。研究、查證與測試放在 [01_Research](../01_Research/README.md)。

| 資料夾 | 用途 |
|---|---|
| `src/` | 正式程式碼（Arduino、Raspberry Pi） |
| `data/` | 最終實驗資料與分析腳本 |

## 智慧門鈴實驗

先開[實驗手冊](manual/manual2.pdf)，從第 1 頁目錄點選 Stage 1A。第 2 頁用 UNO、麵包板、一顆按鈕和三條跳線接門鈴。第 3 頁接上 USB，透過 Arduino IDE 上傳程式。先不用啟動網站，也不用等雷切。

| 程式 | 用途 |
|---|---|
| [doorbell.ino](src/doorbell/doorbell.ino) | 第 2–9 頁逐組接線和校正。第 10 頁設定實測角度並切換控制模式，重新上傳 |
| [lab.py](src/lab.py)、[lab.html](src/lab.html) | 第 10–11 頁使用 USB 模式，以實體按鈕、感測器和伺服測試同機簽收。配送員讀票仍以按鈕模擬 |
| [gateway.py](src/gateway.py) | 第 12 頁將 USB 移至 Pi，透過本機 MQTT 轉送資料與控制指令 |

第 13 頁列出各 Stage 的完成條件。第 14–19 頁可獨立進行雷切和裝箱。第 20–24 頁是無硬體時才用的模擬。第 25 頁起是後續開發規格。教學服務只有單一操作者，未提供登入或遠端存取，僅供本機使用。停止前請先下載 CSV。
