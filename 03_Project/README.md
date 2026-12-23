# 03_Project

[打開三階段實驗手冊](manual/manual2.pdf) · [組裝圖](manual/figures/) · [手冊原始檔](manual/manual2.tex) · [程式](src/)

從第 2 頁開始。住戶用 12 mm 鑰匙開關，配送員用 Pi 的 `/display`。上電前鑰匙先 OFF，復歸時 ON 兩秒，清空並關好兩蓋後轉回 OFF。

| 頁碼 | 目標 | 對應程式 |
|---|---|---|
| 2–20 | Stage 1 硬體。D2 留空，D3 內蓋，D4 外門，D5 蜂鳴器，D6 與 A0 光感測，D9 門閂，D12 取件鍵 | [doorbell.ino](src/doorbell/doorbell.ino) |
| 21–25 | Pi 相機、MQTT、HTTPS、住戶手寫、門口顯碼、配送員掃碼與手動投件 | [requirements.txt](src/requirements.txt)、[prepare.py](src/prepare.py)、[gateway.py](src/gateway.py)、[lab.py](src/lab.py)、[lab.html](src/lab.html) |
| 26–27 | Stage 2 手機登記、簽章、筆跡隱私與雙向 TLS | 閘道與網站都帶 `--stage 2`，使用 tls.conf |
| 28–29 | Stage 3 派件、地址、訂單、掛號、錯單及惡意 QR | 閘道與網站都帶 `--stage 3`，保留 TLS 和原手機網址 |
| 30–32 | 逐輪數據、驗收彙總、八分鐘口頭報告 | 第 30 頁記原始結果，第 31 頁彙總 |
| 33 | 依症狀排錯 | [check.py](src/check.py) 在暫存資料庫測試三個階段 |

## 啟動

```bash
bash ~/src/start.sh        # Stage 3，經 MQTT。加 --flip 可翻轉相機：start.sh 3 --flip
.venv/bin/python timing.py # 每一步花幾秒
```

[start.sh](src/start.sh) 一次開 Mosquitto、閘道、網站與 HTTPS 通道，並印出各頁網址。每次重開網址都會換，住戶手機要重新登入並登記。同學參與頁是 [join.html](src/join.html)，投影加 `?board`。手冊內的網頁截圖是改版前的樣式，流程相同。報告資料見 [04_Report](../04_Report/README.md)。

## 實物與程式

- D3、D4 用兩顆拉桿開關，COM 接地、NO 接各自訊號。麵包板靠 a 列的藍線排接 UNO GND，紅線排接 UNO 5V，插孔總表見手冊第 9 頁。D12 用鑰匙。D9 控制 P007 SG90，電源取自 Pi 排針第 2 腳（5V）與第 14 腳（GND），UNO GND 接 Pi 第 20 腳。整箱只用一顆 5 V 3 A 充電器接 Pi，UNO 由 Pi 的 USB 供電，第 21 頁以 `vcgencmd get_throttled` 驗收。
- 第 8 頁以 L6、L7 測綠燈與紅燈，L0 關燈。第 9 頁驗 D5，再依第 20 頁填入 BUZZ_MODE 和 E、O、P、B 校正值。蜂鳴器規格未確認時斷開，選 0。正面由左到右 D8 紅色異常、D7 綠色交付完成，進度由觸控螢幕顯示。韌體保留 A1–A5 進度輸出，本版不接。五個小孔作為 D5 蜂鳴器聲孔。
- Pi 更新時複製完整 src，重跑 prepare.py 並重啟 Mosquitto、閘道及網頁服務。按鈴事件經 bell/B01/ring 傳至閘道，送 R 給 UNO。瀏覽器試音只測瀏覽器。
- 第 11 頁用 F 開口挖下的木片當底座：UNO 以三顆 M2×20 加 10 mm 銅柱鎖在木片，木片以三顆 M2×20 穿過底板 H 的長槽固定，麵包板用背膠。壓克力 H 不鑽孔，兩根 15 mm 銅柱立在 H 上撐住螢幕托片 L。第 16 頁相機用兩顆 M2 與 5 mm 銅柱鎖在 A 的直槽；影像顛倒時 lab.py 加 `--flip`。位置與受力檢查見 [mount_check.py](../01_Research/trials/doorbell_laser/mount_check.py)。
- 箱體完成後重測開關、光差與舵盤。DONE 後實際輕拉外門，記錄有無扣合。

## 執行環境

- Pi 家目錄的 `src` 放全部程式。安裝及啟動順序見第 21、22 頁。開啟臨時通道前確認只使用假名、假簽名與受控的測試畫面。
- 登入資料、SQLite、TLS 私鑰與 QR 解碼器保留在 Pi 的 `~/.bell`。不要把這個資料夾複製到報告、Git 或公開下載區。
- 板子預設為校正模式。量測後按照第 20 頁改成控制模式並重新上傳。外門與內蓋都由配送員手動開關，D9 只控制門閂。
- 電腦自測不會對外門送命令。實體行程、失電支撐、防夾、薄信封、跨網路相機、掃碼及 Pi 的 Mosquitto 要另外實測，結果保留於 `data/`。
