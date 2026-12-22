# 03_Project

[打開三階段實驗手冊](manual/manual2.pdf) · [手冊原始檔](manual/manual2.tex) · [程式](src/)

從第 2 頁開始。住戶用 12 mm 鑰匙開關，配送員用 Pi 的 `/display`。上電前鑰匙先 OFF，復歸時 ON 兩秒，清空並關好兩蓋後轉回 OFF。

| 頁碼 | 目標 | 對應程式 |
|---|---|---|
| 2–19 | Stage 1 硬體。D2 留空，D3 內蓋，D4 外門，D5 蜂鳴器，D6 與 A0 光感測，D9 門閂，D12 取件鍵 | [doorbell.ino](src/doorbell/doorbell.ino) |
| 20–24 | Pi 相機、MQTT、HTTPS、住戶手寫、門口顯碼、配送員掃碼與手動投件 | [requirements.txt](src/requirements.txt)、[prepare.py](src/prepare.py)、[gateway.py](src/gateway.py)、[lab.py](src/lab.py)、[lab.html](src/lab.html) |
| 25–26 | Stage 2 手機登記、簽章、筆跡隱私與雙向 TLS | 閘道與網站都帶 `--stage 2`，使用 tls.conf |
| 27–28 | Stage 3 派件、地址、訂單、掛號、錯單及惡意 QR | 閘道與網站都帶 `--stage 3`，保留 TLS 和原手機網址 |
| 29–31 | 逐輪數據、驗收彙總、八分鐘口頭報告 | 第 29 頁記原始結果，第 30 頁彙總 |
| 32 | 依症狀排錯 | [check.py](src/check.py) 在暫存資料庫測試三個階段 |

## 實物與程式

- D3、D4 用兩顆拉桿開關，COM 接地、NO 接各自訊號。D12 用鑰匙。D9 控制 P007 SG90，獨立電源依馬達規格確認，與 UNO 共地。
- 第 8 頁以 L1 至 L7 逐燈測試，L0 關燈。第 9 頁驗 D5，再依第 19 頁填入 BUZZ_MODE 和 E、O、P、B 校正值。蜂鳴器規格未確認時斷開，選 0。正面由左到右 D7 黃色提醒、D8 紅色異常，下排 A1–A5 五盞綠燈依序代表解閂命令、外門開、內蓋開、光差合格、上鎖流程完成。三綠加黃請重放，四綠加黃請關外門。
- Pi 更新時複製完整 src，重跑 prepare.py 並重啟 Mosquitto、閘道及網頁服務。按鈴事件經 bell/B01/ring 傳至閘道，送 R 給 UNO。瀏覽器試音只測瀏覽器。
- 箱體完成後重測開關、光差與舵盤。DONE 後實際輕拉外門，記錄有無扣合。

## 執行環境

- Pi 家目錄的 `src` 放全部程式。安裝及啟動順序見第 9、10 頁。開啟臨時通道前確認只使用假名、假簽名與受控的測試畫面。
- 登入資料、SQLite、TLS 私鑰與 QR 解碼器保留在 Pi 的 `~/.bell`。不要把這個資料夾複製到報告、Git 或公開下載區。
- 板子預設為校正模式。量測後按照第 19 頁改成控制模式並重新上傳。外門與內蓋都由配送員手動開關，D9 只控制門閂。
- 電腦自測不會對外門送命令。實體行程、失電支撐、防夾、薄信封、跨網路相機、掃碼及 Pi 的 Mosquitto 要另外實測，結果保留於 `data/`。
