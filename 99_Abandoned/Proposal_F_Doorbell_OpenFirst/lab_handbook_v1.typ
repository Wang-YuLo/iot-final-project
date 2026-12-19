#set document(title:"智慧門鈴遠端簽收實驗手冊")
#let ink=rgb("#183349")
#let teal=rgb("#00685e")
#let pale=rgb("#e5f4ef")
#let orange=rgb("#a74b20")
#set page(paper:"a4",margin:(x:18mm,y:21mm),header:context [#text(9pt,fill:teal,weight:"bold")[IoT LAB    /    REMOTE RECEIPT] #h(1fr) #text(9pt)[智慧門鈴　·　實驗手冊]],footer:context [#line(length:100%,stroke:0.5pt+teal) #text(size:9pt)[NTU　物聯網導論　／　教學原型 #h(1fr) BOX 01    ·    #counter(page).display()]])
#set text(font:("Arial","Microsoft JhengHei","Microsoft YaHei"),size:11pt,lang:"zh",region:"TW",fill:ink)
#set par(leading:.72em)
#set table(inset:7pt,stroke:0.4pt+rgb("#c8dcd8"),fill:(x,y)=>if y==0 {pale})
#let title(n,t)=[#text(10pt,fill:teal,weight:"bold")[LAB　/　#n] #v(1pt) #text(21pt,weight:"bold")[#t] #v(5pt)]
#let step(n,t)=block(above:12pt,below:5pt)[#text(fill:teal,weight:"bold",size:13pt)[Step #n　#t]]
#let box(body)=block(width:100%,fill:pale,inset:10pt,radius:4pt,body)
#let warn(body)=block(width:100%,fill:rgb("#fff0e5"),inset:9pt,radius:4pt)[#text(fill:orange)[#body]]
#let cap(t)=align(center,text(size:9pt,fill:teal,t))
#let cmd(body)=block(width:100%,inset:9pt,fill:ink,radius:4pt)[#text(size:9.5pt,fill:white,font:("Consolas","Microsoft JhengHei"),body)]
#let tile(t)=block(width:100%,fill:pale,radius:4pt,inset:9pt)[#align(center)[*#t*]]
#title("01","智慧門鈴的遠端簽收")
住戶正在公司開會，配送員已經到了家門口。住戶用手機答應開箱後，配送員卻發現包裹太大，無法放進去。此時，物流平台應該把訂單標成已簽收嗎？

本實驗把「同意開箱」和「確認簽收」分開。你會扮演住戶和配送員，操作一個紙箱模型，並用資料庫確認物流平台何時可以結案。
#v(4pt)
#grid(columns:(1fr,1fr),gutter:8pt,tile[住戶手機 \ 同意開箱、署名確認],tile[配送端瀏覽器 \ 建立訂單、核銷收據])
#align(center)[↕　HTTP　／　隔離的實驗區網　↕]
#tile[Raspberry Pi 4　·　Python 模擬物流平台 \ 角色權限　／　事件判定　／　HMAC　／　SQLite]
#align(center)[↕　USB Serial　·　9600 bps　↕]
#tile[Arduino UNO　·　門鈴、箱蓋、底板與板載 L 燈]
#cap[圖 1　實線接線以第 5 頁為準。上下兩個畫面可在同一台電腦開兩個分頁。]
#step("1","選擇實驗路徑")
第一次操作先做第 2–4 頁的純軟體模擬。硬體備妥後做第 5–7 頁。第 8–10 頁提供異常測試、資料分析和排錯。最後一頁是展示與繳交清單。
#step("2","確認實驗的假設")
假設合作物流業者接受指定訂單的遠端確認。住戶必須在線，核對單號後主動署名。模擬只用虛構姓名與訂單，不開住宅大門，不連郵局或正式物流平台。
#warn[本實驗採區網 HTTP。請勿轉發連接埠到網際網路。HMAC 由平台產生，無法證明本人身分或取代法定親收。]
#pagebreak()
#title("02","準備檔案與第一次啟動")
#step("1","找到隨附程式")
打開專案中的 03_Project 資料夾，確認下列三個檔案同時存在。若從壓縮檔取得，先完整解壓縮，再執行。請保留 doorbell 資料夾及同名的 ino 檔。
#cmd[`03_Project/` \
`  src/lab.py`　物流平台與序列埠閘道 \
`  src/index.html`　兩個角色共用的操作頁 \
`  src/doorbell/doorbell.ino`　UNO 韌體]
#step("2","在 src 資料夾開終端機")
Windows 可在檔案總管進入 src，點路徑列輸入 powershell 後按 Enter。Linux 或 Raspberry Pi OS 可在檔案管理器的 src 資料夾選擇「在終端機開啟」。建議 Python 3.10 以上。模擬模式只用標準函式庫。
#cmd[Windows PowerShell \
`python --version` \
`python lab.py --db sim01.db` \
#v(5pt)
Linux 或 macOS，與上方二選一 \
`python3 --version` \
`python3 lab.py --db sim01.db`]
#step("3","辨識角色碼")
保持終端機開著。第一行會出現 IDLE BOOT，下一行包含網址與兩組隨機角色碼。下面的字串僅為格式示意，請複製你終端機實際顯示的值，不含引號。
#cmd[`http://127.0.0.1:8080/` \
`{'resident': '8d101ab21c', 'courier': '35cef60a2b'}`]
#cap[圖 2　啟動畫面示意。角色碼每次重啟都會改變。]
#box[*檢查點*　同一資料夾應出現 sim01.db。若提示找不到 lab.py，用 Windows 的 Get-Location 或 Linux 的 pwd 確認位於 src。若 8080 被占用，先回原本的實驗終端按 Ctrl+C。]
#pagebreak()
#title("03","模擬配送與遠端開箱")
#step("1","開兩個分頁")
在同一台電腦的瀏覽器開啟兩次下方網址。左頁輸入 courier 的角色碼，右頁輸入 resident 的角色碼，分別按「進入」。不要直接雙擊 index.html。
#cmd[`http://127.0.0.1:8080/`]
#grid(columns:(1fr,1fr),gutter:9pt,box[*左頁　配送端 · 模擬* \
A101　〔建立配送〕 \
〔按鈴〕〔切換箱門〕 \
〔切換有物〕 \
〔帶入收據碼〕〔核銷〕],box[*右頁　住戶端 · 模擬* \
〔同意本次開箱〕 \
〔拒絕〕 \
測試署名　Lin \
〔確認簽收〕])
#cap[圖 3　依隨附網頁繪製的操作位置示意。按鈕排列隨螢幕寬度改變。]
#step("2","建立本次配送")
左頁選 A101，按「建立配送」。兩頁先後變成 ARMED，顯示門關、空箱。比對單號下方的 32 位十六進位字串，兩頁應相同。這是本輪識別碼，重新建單會改變。
#step("3","按鈴後再授權")
左頁按「按鈴」，等右頁出現 WAIT 與倒數。右頁確認是 A101，再按「同意本次開箱」。兩頁應變成 ALLOW。若直接按「確認簽收」，應看到 STATE_OR_ROLE，流程仍停在 ALLOW。
#step("4","模擬放入")
左頁每按一次等畫面更新，再做下一步。先按「切換箱門」看到 OPEN、門開。再按「切換有物」看到有物。最後按「切換箱門」關箱，確認 READY、門關、有物。
#warn[請在按鈴後 120 秒內完成核銷。若已 STOP，先切回空箱、門關，再重新建單。按下建立配送不會清除上一件已完成的紀錄。]
#pagebreak()
#title("04","住戶簽收與收據核銷")
#step("1","核對住戶看見的資料")
右頁看到 A101 / READY，檢查「門關｜有物」與 BOX 01。使用假名 Lin 填入「測試署名」，閱讀確認文字並按「確認簽收」。兩頁變成 SIGNED。若不願收件就按「拒絕」，等待人工處理，不會核銷。
#step("2","由配送端送出收據碼")
左頁出現 64 位十六進位碼。點「帶入收據碼」，確認下方文字框已填入，再按「核銷」。頁面顯示 DONE，終端機出現 REDEEM。這一步是模擬承運端掃碼後送出資料，不必準備印表機或相機。
#step("3","驗證只能使用一次")
保留文字框原值，再按一次「核銷」。應顯示 INVALID_OR_USED，狀態維持 DONE。此時才取出道具，依序開箱、切成空箱、關箱。再次建立 A101 會收到 ALREADY_DONE。改用 B202 或另開新資料庫。
#table(columns:(1fr,2.5fr),[平台狀態],[可以對外說什麼？],[ALLOW],[住戶同意本輪開箱，尚未收件。],[READY],[箱蓋已關，底板有物。感測器無法辨識內容。],[SIGNED],[住戶端已確認，平台已發碼，尚待核銷。],[DONE],[配送端完成本輪核銷。])
#cap[表 1　訂單狀態不可互相替代。]
#box[*金鑰在哪裡？*　平台啟動時產生 32 B 暫時密鑰，以 HMAC-SHA256 處理版本、箱號、單號、本輪識別碼、同意動作與測試署名。核銷同時檢查狀態與時間。改一個字元或換單都應失敗。密鑰和署名未寫入資料庫，重開後無法用舊碼再驗證。]
#pagebreak()
#title("05","製作門鈴與收件箱模型")
#step("1","備料並先斷開 USB")
準備 Arduino UNO R3、USB 資料線、麵包板、跳線、常開按鈕 1 顆、微動開關 2 顆、紙箱和測試物。沒有微動開關時，可用常開按鈕模擬。先移除盾板，僅使用無外加電源的乾接點。板載 L 燈代表開箱許可，不接實際門鎖。
#box[
#grid(columns:(1fr,2fr,1fr),gutter:6pt,
[*UNO D2*],[──　門鈴按鈕　──],[GND],
[*UNO D3*],[──　箱蓋 COM / NO　──],[GND],
[*UNO D4*],[──　底板 COM / NO　──],[GND],
[*UNO L*],[板載指示燈],[免接線])
]
#cap[圖 4　三個開關共用 UNO 的 GND。COM 是共點，NO 是常開端。]
#step("2","接線與安裝")
先從 UNO 的 GND 接到麵包板共用排。門鈴開關兩端分別接 D2 與共用排。箱蓋開關 COM 接共用排、NO 接 D3，固定在闔上時才會被壓下的位置。底板開關同理，NO 接 D4。以紙板做活動底板，放上道具會壓下開關，移除後應彈回。
#step("3","確認接點方向")
韌體使用 INPUT_PULLUP，壓下時讀到 LOW，輸出字元 1。三位依序代表「鈴按下、門關、有物」。開關不接 5 V。若開關有四腳，需跨越按下才導通的兩側。
#table(columns:(1.5fr,1fr,1.5fr,1fr),[情境],[輸出],[情境],[輸出],[關門空箱],[010],[關門按鈴、空箱],[110],[開門空箱],[000],[開門放入],[001],[關門有物],[011],[取走並關門],[010])
#warn[若用手按住 D3、D4 代替實際箱門與物品，報告請註明「模擬接點」。L 燈亮只能證明收到指令，不能當作鎖具已動作的證據。]
#pagebreak()
#title("06","燒錄 UNO，核對感測器")
#step("1","從電腦上傳程式")
安裝 #link("https://www.arduino.cc/en/software/")[Arduino IDE 2]。用可傳輸資料的 USB 線接上 UNO。選 File → Open，開啟 src/doorbell/doorbell.ino。若尚未安裝 Arduino AVR Boards，從 Boards Manager 搜尋並安裝。
#step("2","選板子與連接埠")
選 Tools → Board → Arduino AVR Boards → Arduino Uno，再從 Tools → Port 選 UNO 出現的埠，例如 COM4。先按勾號 Verify，再按右箭頭 Upload，等待 IDE 顯示上傳完成。不要把範例 COM4 直接當作實際埠。
#step("3","開啟 Serial Monitor")
將速度設為 9600 baud。每隔約 0.25 秒應有一筆讀值。先保持箱門關閉且空箱，再按鈴、開門、放入、關門。每個動作停留一秒。對照下圖，重複行可忽略。
#cmd[`010   110   010   000   001   011` \
關空　按鈴　放開　開箱　有物　關箱]
#cap[圖 5　依韌體預期的序列輸出，實機結果請自行截圖存證。]
#step("4","測試回傳命令")
在 Serial Monitor 輸入 1 並送出。L 燈應短暫亮起，約 1.5 秒未收到下個命令會熄滅。再送 0 可以主動熄燈。這只測試通道，不會產生任何訂單紀錄。
#step("5","把 UNO 交給 Pi")
關閉 Serial Monitor，將 UNO 接到 Pi 的 USB 埠。取出模型內物品並關蓋。將整個 src 資料夾複製到 Pi 家目錄下的 bell/src，保留 index.html 和 lab.py 的相對位置。
#box[*檢查點*　讀值若始終相反，檢查是否把 NO 接成 NC。若全部為 000，檢查共用地線與箱蓋是否壓到開關。]
#pagebreak()
#title("07","啟動 Pi 與手機操作頁")
#step("1","建立 Python 環境")
使用具備 Python 3 的 Raspberry Pi OS。先在可下載套件的網路完成安裝。下列指令逐行執行，若已有 venv 可略過第一組安裝。實機模式僅多用 pyserial。
#cmd[`sudo apt update` \
`sudo apt install python3-venv` \
`cd ~/bell/src` \
`python3 -m venv .venv` \
`source .venv/bin/activate` \
`python -m pip install pyserial==3.5` \
`python -m serial.tools.list_ports -v`]
#step("2","找出 USB 埠與區網位址")
拔插 UNO 比對清單，常見為 /dev/ttyACM0 或 /dev/ttyUSB0。將手機、筆電和 Pi 接到同一個允許裝置互通的私人網路。執行下列指令，找出 Pi 在該網路的 IPv4。若有多個位址，選與手機同網段者。
#cmd[`hostname -I`]
#step("3","啟動閘道與模擬平台")
以下假設 Pi 為 192.168.1.50，務必代換 IP 與埠。若前一個模擬程式也在 Pi 執行，先按 Ctrl+C。下列為一行指令。
#cmd[`python lab.py --serial /dev/ttyACM0 --bind 192.168.1.50 --db run01.db`]
#step("4","改用兩台裝置")
在手機及筆電分別開 http://192.168.1.50:8080/，代入實際 IP。手機輸入 resident，筆電輸入 courier 對應的隨機碼。確認頁面是 UNO、連線、門關、空箱。實機畫面沒有「切換」按鈕。
#box[*檢查點*　按第 3–4 頁重做 A101。用實體門鈴代替按鈕，ALLOW 時確認 L 燈亮；開蓋後燈熄滅，放入再關蓋。手機署名，筆電核銷。若要讓 Pi 只用軟體模擬，移除 --serial 與埠名即可。]
#pagebreak()
#title("08","驗證哪些情況不能結案")
每次確認左右畫面同一單號。從關門空箱起步。停止後先人工檢查道具，將箱子恢復為空、關門，再建立下一輪。已核銷的單號不能在同一資料庫重做。
#step("1","先做不會消耗單號的測試")
#table(columns:(1.05fr,2.35fr,1.25fr),[案例],[操作],[預期結果],
[當面限定],[選 P303，按建立配送。],[STOP / IN_PERSON],
[拒收],[選 A101，按鈴後住戶按拒絕。],[STOP / DECLINED],
[提早署名],[A101 按鈴後直接署名確認。再按拒絕以結束。],[STATE_OR_ROLE],
[空箱關門],[同意開箱、開蓋、不放物品、關蓋。],[STOP / EMPTY],
[放妥後拒絕],[完成放入關門，住戶在 READY 按拒絕。人工處理箱內物。],[STOP / DECLINED],
[箱況改變],[放妥後署名，核銷前重新開蓋。],[STOP / CHANGED],
[逾時],[按鈴後不回答，等倒數結束。],[STOP / EXPIRED])
#step("2","測試收據與訂單是否相符")
先完成 A101 到 SIGNED。按「帶入收據碼」，只改一個字元再核銷，應顯示 INVALID_OR_USED。重新帶入正確碼，按核銷看到 DONE，再按一次應拒絕。記下原碼，只用於下面的測試。
#step("3","跨單重用")
取出 A101 物品、關箱，建立 B202。正常操作到 SIGNED。把 A101 舊碼貼到 B202 的核銷欄再送出，應被拒絕。最後用 B202 正確碼核銷。若資料庫已有完成紀錄，換新檔名重跑。
#warn[STOP 是暫停交付的訊號。若箱內有物，須先由現場人員處理。示範不會自動退貨、放行或改投。逾時測試可另用 --ttl 15 啟動，和正常計時分開記錄。]
#pagebreak()
#title("09","讀取紀錄，做使用前後比較")
#step("1","匯出事件")
按 Ctrl+C 停止平台。在同一個 src 目錄使用下列 Linux 指令。把 run01.db 改為本次實際檔名。第一行安裝查詢工具，已安裝者可略過。匯出檔同名會被覆寫，第二次操作請換新名稱。
#cmd[`sudo apt install sqlite3` \
`sqlite3 -header -csv run01.db 'SELECT * FROM events ORDER BY rowid;'` \
`sqlite3 -header -csv run01.db 'SELECT * FROM events;' > run01.csv`]
#step("2","讀一筆配送的時間軸")
用試算表開 CSV。ts 是秒，order_id 是單號，sid 是單次流程識別碼。相同訂單重試時分開計算。以 action 欄為主，detail 記錄感測變化或錯誤。正常路徑應依序包含：
#cmd[`START > RING > AUTHORIZE > LID_OPEN > DEPOSIT > CONSENT > REDEEM`]
#cap[圖 6　為方便閱讀已省略 SENSOR。重複核銷的 REJECT 不會取消原先的 DONE。]
#step("3","同一批紀錄，重算三條結案規則")
#table(columns:(1.2fr,1.45fr,2fr),[比較模式],[首個結案事件],[可用來看出差異的情境],
[只看授權],[AUTHORIZE],[同意後空箱關門。],
[只看放入],[DEPOSIT],[放妥後住戶仍拒絕。],
[完整流程],[REDEEM],[必須署名且有效核銷。])
這是離線重算的教學基線。先由觀察者依測試腳本註明該輪應否結案，再去看資料庫。每個情境建議獨立做五輪。核銷碼錯誤及重複提交以「次」另計，勿和整輪完成率混合。
#box[*計算*　誤結案率＝不應結案卻被判完成的輪數 ÷ 不應結案輪數。正常完成率＝正常完成輪數 ÷ 正常測試輪數。只對已完成的正常輪次計算結案時間，取結案事件 ts 減 RING 的 ts。分母為零請填不適用。]
#pagebreak()
#title("10","故障排除與重做實驗")
#table(columns:(1.15fr,2.4fr),[症狀],[依序檢查],
[網頁打不開],[先看終端機是否在執行。手機不能用 127.0.0.1 連到 Pi。確認 IP、8080、Wi-Fi 用戶隔離及防火牆。不要開公網轉發。],
[TOKEN],[重新整理頁面，輸入目前終端印出的角色碼，勿包含引號。重啟後舊角色碼失效。],
[BOX_BUSY],[確認是 IDLE、STOP 或 DONE，且裝置在線、門關、空箱。ARMED 只需按鈴，不要重複建立。],
[STALE],[另一頁可能剛重新建單。等資料更新，核對單號和本輪識別碼，勿照舊頁直接重送。],
[STATE_OR_ROLE],[確認按鈕由正確角色在正確狀態使用。只有 READY 能署名。NAME 表示需填 1–24 個可列印字元。],
[連接埠拒絕存取],[先關閉 Serial Monitor。執行 id 與 ls -l /dev/ttyACM0 查埠與群組。請設備管理者確認串列埠權限，不以 root 啟動網頁。],
[STOP / LINK_LOST],[檢查 USB 與鮑率。若已斷線，人工核對箱況、停止服務，重新列舉埠後再啟動。],
[沒有實體裝置],[省略 --serial 和埠名。若不用第二台裝置也省略 --bind，回第 2 頁。])
#step("1","開始另一組實驗")
確認前一輪結果已匯出。停止執行，改用尚未用過的資料庫檔名，並重新輸入兩個角色碼。切勿用刪除舊資料來重設。若同時更改測試時限，請在紀錄表備註。
#cmd[`python lab.py --db sim02.db --ttl 120`]
#step("2","結束實驗")
先停止程式，再拔除 UNO。保留程式版本、接線照片與 CSV。對外分享前遮蔽角色碼、收據碼及任何真實個資。重啟後不會自動恢復未結案交易。
#pagebreak()
#title("11","現場展示與實驗紀錄表")
#step("1","用一個反例開始展示")
先問觀眾：「住戶同意開箱，包裹卻放不進去，現在可以簽收嗎？」用 A101 展示開箱後空關，讓觀眾看到 EMPTY。下一輪重新建立 A101，放妥、署名、核銷後再送一次原碼。最後以 P303 說明哪些訂單不適用。
#step("2","照表記錄實測結果")
每輪另記日期、操作人代號、模擬或實機、資料庫檔名及時限。不要把程式預期結果填成實測。可複製此表至試算表。
#table(columns:(1.35fr,1fr,1fr,1fr,1fr),[情境],[應結案？],[授權即結案],[放妥即結案],[完整流程],
[正常放妥],[是],[　],[　],[　],
[空關],[否],[　],[　],[　],
[放妥後拒絕],[否],[　],[　],[　],
[逾時未確認],[否],[　],[　],[　],
[核銷前重開],[否],[　],[　],[　])
#cap[表 2　各欄填完成次數／試驗次數。另記正常輪次的等待秒數。]
#step("3","交付前檢查")
- 簡報交代四層架構、原本困擾、設計差異、示範和比較分母。
- 另存接線照、螢幕錄影、CSV 及圖表。記錄人工回應造成的時間差。
- 說明限制。只有一個箱子、一筆進行中的訂單。感測器可能被替代物觸發，本系統不查驗商品或法律身分。
#step("4","參考資料與範圍")
課程教材 Ch8_AWS_20261118.pdf 第 5–9 頁示範 UNO 至 Pi 的序列資料、逐步設定與檢查。本實驗使用本機 HTTP 與 SQLite，無須 AWS 帳號。下列連結可點選。
#text(size:10pt,fill:teal)[#link("https://docs.arduino.cc/hardware/uno-rev3/")[Arduino UNO R3]　／　#link("https://pyserial.readthedocs.io/en/latest/tools.html")[pySerial]　／　#link("https://www.rfc-editor.org/rfc/rfc2104")[RFC 2104]　／　#link("https://www.post.gov.tw/post/internet/Postal/index.jsp?ID=297&control_type=page&group_name=&news_cat=4&news_no=72980")[中華郵政智慧箱公告]]
