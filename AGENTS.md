# 專案規則（Codex 必須遵守）

本檔與 `.claude/CLAUDE.md` 對應段落保持一致；根目錄 `AGENTS.md` 為 Codex 自動讀取的版本，兩者內容相同。回覆使用者用台灣中文。

## 題目的硬條件（所有研究、提案、筆記都必須對照）
題目：無人機（或 IoT 裝置）第一次見面時的雙向身分認證。

**情境**
- 網路不可信。
- 沒有即時第三方（沒有可隨時查詢的公正第三方或伺服器）。
- 他人從旁觀察，即使找出規律，也沒辦法偽造身分。
- 他人取得實體機台並逆向工程，不會得知完整金鑰，也不會造成其他機台被控制。

**可探討的問題**
1. 如何辨別對方身分是否合法。
2. 一開始的金鑰如何給（人工一個個給容易出錯）。

**創新性的要求**
- 要加入小巧思，改良「驗證身分的方法本身」，作為創新性來源。
- 不可一望即知。例如「在 LoRa 上加密」這種一聽就知道內容會怎麼進行的做法，不算創新。

**注意**
- 不要把「驗證他人的方法」、「改善記憶體用量」或「縮短運算時間」當成創新性來源。專注在驗證方法本身。
- 提出題目前先查前人做法，確認創新點沒有人做過，再寫進文件。


## 資料夾配置
- 頂層：`00_Course/` 課程資料、`01_Research/` 題目確定前的研究、`02_Proposal/` 交給老師的提案、`03_Project/` 選定題目的筆記與程式（`notes/`、`src/`、`data/`）、`04_Report/` 報告、`99_Abandoned/` 早期 tex 格式的已放棄提案草稿。
- 頂層資料夾用「兩位數編號_英文名」。專案根目錄只放設定檔（`.gitignore` 等），不放內容檔。
- `01_Research/` 內：
  - `README.md` 是索引，新增、改名或搬移檔案時必須同步更新。
  - `notes/concepts/` 概念與既有方法；`notes/proposals/` 所有候選題目與提案；`notes/evidence/` 查證紀錄（查詢、查新、實驗）。
  - `papers/` 放論文 PDF（PDF 不進 git，出處網址記在筆記內）。

## 命名規則
- 筆記檔名：`兩位數流水號_主題.md`。流水號在各資料夾內獨立編號。
- 主題寫「內容講什麼」，不寫文件類型（不要「選題說明」「彙整」「報告」），不用日期，不用「第 X 輪」。
- 筆記內文第一行標題（H1）保留原標題，不必與檔名相同。
- 查證紀錄檔名：`主題_類型.md`，主題與所支持的筆記一致，例如 `民用機資格認證_文獻查證.md`。
- 筆記內不加「類型／狀態／原稱呼」標示行。這些只記在 `01_Research/README.md` 的表格。
- 放棄與否記在 README 的「狀態」欄（概念：參考／基準；提案：採用／候選／放棄），不靠資料夾位置。已放棄的候選提案仍留在 `notes/proposals/`。

## 新增檔案
1. 先決定放哪個資料夾，依上面的配置；不確定就問使用者，不要放進專案根目錄。
2. 依命名規則取名，流水號接該資料夾最大編號之後。
3. 在 `01_Research/README.md` 加一列（檔案、內容、狀態與結論、原稱呼）。
4. 相對連結寫完後檢查目標存在；搬移或改名後重新檢查所有 `.md` 連結，不能留下壞連結。
5. 不修改別人（其他 session）已寫的內文，除非使用者要求；改名時同步改指向它的連結。
6. 暫存檔、腳本輸出、下載的論文原檔不進專案資料夾（論文 PDF 例外，放 `01_Research/papers/`，且被 gitignore）。

## Git
- 不自動 commit 或 push。使用者要求後才做。
- Commit message 用英文，Conventional Commits：

  ```
  <type>(<scope>): <summary>

  <body, optional>
  ```
  - `type`：`feat` 新增內容、`docs` 筆記或文件修改、`refactor` 搬移或重組（不改內容）、`fix` 修正錯誤、`chore` 設定與雜項、`revert`。
  - `scope`：`research`、`report`、`proposal`、`project`、`course`、`config` 等。
  - `summary`：祈使句、小寫開頭、不加句號、不超過 72 字元。
  - `body`：只寫為什麼與需要注意的事，不重述 diff。
  - 一個 commit 只做一件事（整理多個檔案算一件事）；搬移與修改內容分開 commit，git 才認得出是改名。

## 同步更新（Claude 與 Codex 兩邊都要記得）
- 規則：`.claude/CLAUDE.md`、根目錄 `AGENTS.md`、`.agents/AGENTS.md` 三份的共同內容（題目的硬條件、資料夾配置、命名規則、新增檔案、Git）要一起改。改任何一份，就把另外兩份對應段落也改掉。
- Skill：`.claude/skills/<名稱>`（Claude Code，git subtree）與 `.agents/skills/<名稱>`（Codex，不進 git）是同一份內容。更新 skill 時，先在 `.claude/skills` 用 `git subtree pull` 更新，再把整個資料夾複製到 `.agents/skills/<名稱>`，確認兩邊一致。
- 目前的 skill：`op_ResearchLoop`（上游 https://github.com/Wang-YuLo/op_ResearchLoop）、`op_AddInstructions`（上游 https://github.com/Wang-YuLo/op_AddInstructions）。
- `git subtree pull` 要求工作目錄乾淨；有其他未 commit 的修改時，先處理或暫存再更新。
