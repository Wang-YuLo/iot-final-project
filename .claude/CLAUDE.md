# 工作規則

## 回覆使用者
- 用台灣中文。
- 只寫使用者需要知道或需要決定的事。不要寫工作狀態（例如「只改在本機、沒推 GitHub」「編譯沒有錯誤」「版面看過了」），除非出了問題或需要使用者動作。

## 事實與查證（曾犯過的重大錯誤，禁止再犯）
- 引用規格或論文前，必須讀完相關的**所有**章節，不能只讀一段就下結論。
  - 前例：只讀 FDO §4.2（TCP 串流斷線就重來），沒讀 §4.3.1（HTTP 傳輸必須能承受斷線並接續），把錯誤前提寫成 A 案的核心。
- 提出題目或貢獻之前，先搜尋前人解法（標準、論文、現有產品），確認缺口真的存在，再寫進文件。
- 每一句陳述都要分清楚：有出處的事實、自己的假設、尚未實測的推測。假設和推測不得寫成事實。
  - 前例：「LoRa 常斷線」沒有任何數據；「FDO 的加密讓閘道讀不到訊息」是錯的（訊息 80–85 是明文）。
- 不誇大：不把「沒上鎖的 UNO 能被讀出金鑰」寫成「金鑰一定能被讀出」；不把有前提的效果（例如只在金鑰交換後有效的續傳）寫成無條件成立。
- 檢查情境和威脅模型是否自相矛盾。
  - 前例：「惡意閘道」想阻斷時直接全部擋掉即可，續傳只對「不穩」有用；「被擊落的無人機」原機在敵人手上，不會和複製機同時飛行；「失聯就撤銷」在被干擾的環境會誤傷正常裝置。
- 主動站在老師的角度找質疑，寫出來之前先確認答得出來，不要等使用者挑錯。

## 使用者提出質疑時
- 先判斷該改，還是該解釋原本的理由；不要直接照著改。
- 說明判斷和建議改法，使用者同意後才動手改。

## Git
- 不自動 commit／push。使用者確認內容並要求後才推。
- Commit message 用英文，格式（Conventional Commits）：

  ```
  <type>(<scope>): <summary>

  <body, optional>
  ```
  - `type`：`feat` 新增內容、`docs` 研究筆記或文件修改、`refactor` 搬移或重組（不改內容）、`fix` 修正錯誤、`chore` 設定與雜項（.gitignore、CLAUDE.md）、`revert`。
  - `scope`：資料夾或主題，例如 `research`、`report`、`proposal`、`course`、`config`。
  - `summary`：祈使句、小寫開頭、結尾不加句號、不超過 72 字元，例如 `refactor(research): number notes and move evidence into subfolder`。
  - `body`：只寫「為什麼」和需要注意的事（例如刪了什麼、哪裡找得回來），不重述 diff。
  - 一個 commit 只做一件事（整理多個檔案算一件事）；搬移檔案與修改內容分開 commit，git 才認得出是改名。
  - 結尾保留系統提供的 `Co-Authored-By` 行。

## 文件（給老師看的 proposal、報告）
- 英文撰寫；格式參考 `99_Abandoned/Proposal_1_SecureMoodLightbox/proposal.tex`。
- 只寫要做什麼。最多兩頁，不用寫滿。
- 刪掉廢話：老師本來就知道的事（例如「as in the CH5 lab」）、鋪陳句、重複內容、不影響判斷的接線與細節。
- 章節沒必要分開就合併；做到一半沒有貢獻的工作不要拆成「階段」。
- 不編造動機或情境。沒有實測過的數字或效能不寫成事實。

## 專案限制
- 截止日：2026-12-24。
- 老師希望盡量不用中國廠晶片（例如 ESP32）。
- LoRa 沿用課堂的 RadioHead、915.3 MHz。
- 老師的評分要求見 `00_Course/checklist.png`、`00_Course/report_elements.png`（NABCDR、使用前後的定性與定量結果、參考資料附 URL）。
- 題目更改期限：2026-12-16 12:00。目前研究資料與各候選題目見 `01_Research/README.md`；已放棄的提案在 `99_Abandoned/`。

## 資料夾與檔案命名
- 頂層：`00_Course/` 課程資料、`01_Research/` 題目確定前的研究、`02_Proposal/` 交給老師的提案、`03_Project/` 選定題目的筆記與程式（`notes/`、`src/`、`data/`）、`04_Report/` 報告、`99_Abandoned/` 已放棄的提案。資料夾用「兩位數編號_英文名」；專案根目錄只放設定檔，不放內容檔。
- `01_Research/` 內：`README.md` 為索引（新增、改名或搬移檔案時同步更新）；現行主提案草稿放在這一層；`papers/` 放論文 PDF。
- `01_Research/notes/`：`concepts/` 概念與既有方法，`proposals/` 候選題目與提案，`evidence/` 查證紀錄（查詢、查新、實驗，支持前兩者）。
- 檔名用「兩位數流水號_主題」，主題是內容講什麼，不寫文件類型（不要「選題說明」「彙整」「報告」）；標題 H1 與檔名主題一致。標題下一行固定寫 `**類型**　概念／提案　**狀態**　參考／基準／採用／候選／放棄　**原稱呼**　…`（查證紀錄寫 `**類型**　查證　**支持**　…`）。流水號，流水號在各資料夾內獨立編號，不用日期，也不用「第 X 輪」這類外人看不懂的字眼；舊的輪次稱呼記在 README 的對照欄。
- 查證紀錄檔名用「主題_類型」，主題與所支持的筆記一致，例如 `民用機資格認證_文獻查證.md`。
- 候選題目與提案都放 `notes/proposals/`，是否放棄記在 README 與筆記標題下的「狀態」，不靠資料夾位置。`99_Abandoned/` 只放早期 tex 格式的提案草稿（Proposal_1、A–D）。
- 搬移或改名後，用相對連結重新檢查所有 .md，不能留下壞連結。

## Skill 更新
- `.claude/skills/op_ResearchLoop` 是 git subtree，上游為 https://github.com/Wang-YuLo/op_ResearchLoop。更新用 `git subtree pull --prefix=.claude/skills/op_ResearchLoop https://github.com/Wang-YuLo/op_ResearchLoop main --squash`；不要直接在這個資料夾內改檔，要改請改上游。
