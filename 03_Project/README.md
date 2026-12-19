# 03_Project

要交出去的成品：正式程式碼與最終實驗資料。研究、查證與測試放在 [01_Research](../01_Research/README.md)。

| 資料夾 | 用途 |
|---|---|
| `src/` | 正式程式碼（Arduino、Raspberry Pi） |
| `data/` | 最終實驗資料與分析腳本 |

## 智慧門鈴實驗

先讀[操作手冊](manual/manual2.pdf)第 1–5 頁。在 [src](src/) 開啟 PowerShell，執行 `python lab.py`，用同一台電腦開啟 http://127.0.0.1:8080 。這是單機教學版，無須開發板或第三方 Python 套件。結束前下載 CSV，按 Ctrl + C 停止。

| 程式 | 用途 |
|---|---|
| [lab.py](src/lab.py)、[lab.html](src/lab.html) | 本機簽收、模擬掃碼、瀏覽器簽章對照與實驗紀錄 |
| [doorbell.ino](src/doorbell/doorbell.ino) | 拿到 UNO 後依第 9–11 頁先校正，再切換控制模式 |
| [gateway.py](src/gateway.py) | 第 13 頁的 Pi 選做實驗，轉送 USB 與本機 MQTT 訊息 |

第 14–19 頁可獨立進行雷切和裝箱。第 20 頁起是後續開發規格。教學服務只有單一操作者，未提供登入或遠端存取，僅供本機使用。
