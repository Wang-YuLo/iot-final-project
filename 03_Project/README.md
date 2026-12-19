# 03_Project

[打開三階段實驗手冊](manual/manual2.pdf) · [手冊原始檔](manual/manual2.tex) · [程式](src/)

從第 2 頁接實體門鈴。第一次只拿 UNO、USB 傳輸線、麵包板、四腳按鈕和三條跳線。先以空載舵盤驗證控制順序，裝箱另看附錄。

| 頁碼 | 目標 | 對應程式 |
|---|---|---|
| 2–10 | Stage 1 硬體。D9 解閂與上鎖，D10 自動掀蓋，D5 全開，D4 全關，D7 防夾，D12 復歸 | [doorbell.ino](src/doorbell/doorbell.ino) |
| 11–15 | Pi 相機、MQTT、HTTPS、住戶手寫、門口顯碼、配送員掃碼與七步交付 | [requirements.txt](src/requirements.txt)、[prepare.py](src/prepare.py)、[gateway.py](src/gateway.py)、[lab.py](src/lab.py)、[lab.html](src/lab.html) |
| 16–17 | Stage 2 手機登記、簽章、筆跡隱私與雙向 TLS | 閘道與網站都帶 `--stage 2`，使用 tls.conf |
| 18–19 | Stage 3 派件、地址、訂單、掛號、錯單及惡意 QR | 閘道與網站都帶 `--stage 3`，保留 TLS 和原手機網址 |
| 20–21 | 實驗記錄、簡報及排錯 | [check.py](src/check.py) 在暫存資料庫測試三個階段 |
| 22–28 | 密迪板與混合版雷切、外門驅動改裝 | [密迪板](../01_Research/trials/doorbell_laser/doorbell_cut.zip)、[混合版](../01_Research/trials/doorbell_laser/doorbell_hybrid.zip) |

## 執行環境

- Pi 家目錄的 `src` 放全部程式。安裝及啟動順序見第 11、12 頁。開啟臨時通道前確認只使用假名、假簽名與受控的測試畫面。
- 登入資料、SQLite、TLS 私鑰與 QR 解碼器保留在 Pi 的 `~/.bell`。不要把這個資料夾複製到報告、Git 或公開下載區。
- 板子預設為校正模式。量測後按照第 10 頁改成控制模式並重新上傳。現有雷切圖不含第二顆伺服的支架。安裝方式與配件見第 28 頁。
- 電腦自測不會對外門送命令。實體行程、失電支撐、防夾、薄信封、跨網路相機、掃碼及 Pi 的 Mosquitto 要另外實測，結果保留於 `data/`。
