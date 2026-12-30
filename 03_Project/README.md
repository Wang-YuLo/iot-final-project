# 03_Project

**所有操作步驟都在同一份手冊：[硬體與系統手冊](manual/硬體與系統手冊.pdf)**（要複製指令用 [文字版](manual/硬體與系統手冊.md)）。第 1 頁是工作清單，圖號等於步驟號。

| 步驟 | 內容 |
|---|---|
| 1–20 | 組裝與接線，已完成，修理時查 |
| 21–23 | 校正、門閂 K、碰撞測試 |
| 24–25 | 換正式版韌體、更新並啟動系統（含 Cloudflare 對外網址） |
| 26 | 彩排、量測、出門清單 |

| 檔案 | 用途 |
|---|---|
| [doorbell.ino](src/doorbell/doorbell.ino) | UNO 韌體：兩蓋開關、光感測、門閂、燈與蜂鳴器 |
| [gateway.py](src/gateway.py) | 閘道：USB 序列轉 MQTT |
| [lab.py](src/lab.py) | 伺服器：派件、簽章、一次性開箱碼、資料庫 |
| [lab.html](src/lab.html)、[join.html](src/join.html)、[panel.html](src/panel.html)、[show.html](src/show.html)、[wall.html](src/wall.html) | 箱子螢幕與真的住戶、配送員；全班加入頁；戰情室；簽名給誰看；投影用的加入與開門 QR Code。字體 `font.woff2` 是 Noto Sans TC（OFL）的子集 |
| [start.sh](src/start.sh) | 一次啟動全部 |
| [prepare.py](src/prepare.py)、[requirements.txt](src/requirements.txt) | 產生憑證與設定、套件 |
| [check.py](src/check.py) | 在暫存資料庫測三個階段，不會動到箱子 |
| [timing.py](src/timing.py) | 印出每一步花幾秒 |
| [trial.py](src/trial.py) | 實機測試：一個人按鈴、放東西，程式扮演所有手機並記錄結果；加 `attack` 是不用動手的攻擊測試 |
| [draw_figures.py](manual/figures/draw_figures.py)、[build_pdf.py](manual/build_pdf.py) | 重畫手冊的圖、重做 PDF |

三個階段用同一套程式：`bash start.sh 1`、`2`、`3`，展示用 3。只用假名和假簽名。Pi 上的 `~/.bell` 有密碼、私鑰和簽名，不要複製出來。報告在 [04_Report/report](../04_Report/report/)。
