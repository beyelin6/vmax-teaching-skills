# V-MAX Adapter｜Gemini 2.7

共用載入與更新依 `core/governance/shared-platform-loading-policy.md`。本 Adapter 的流程重述僅供工具轉譯參考；階段、核准、standalone 路由與續作以同一快照的 Bootstrap／Core 為準，不另設平台 Gate。

## 目的

本檔只定義 Gemini 如何載入與執行 V-MAX。Gemini 可作為分析／生成執行器，但不得以自己的對話記憶、Gem 或專案內舊提示覆蓋 GitHub 現行 Core。

## 啟動與來源分析

BUNDLED 離線包直接讀本包入口和本機規則，不啟動遠端更新或依賴外部 API。僅 REMOTE 模式優先使用 `launchers/vmax-teaching-skills-gemini/SKILL.md`，按共用載入契約讀同一 commit 的 Core；Gemini App 與 CLI 的工具能力分別確認。新教材來源完整性、LKB 重用／增補、階段與教師審核均依共用 Bootstrap、Source Anchor Policy、Lesson Master Preflight 與目前 workflow。

分析時可讀 `adapters/gemini/source-analysis-contract.md` 與 `schemas/gemini-source-analysis-report.md` 保留來源頁碼、覆蓋範圍與分析證據。歷史 GEMINI_SOURCE_ANALYSIS_GATE／GEMINI_KNOWLEDGE_GATE_APPROVED 是舊報告欄位，不是額外 Runtime stage 或核准條件；國語簡報候選集中於 VP1 審核。Machine Payload 保存完整分析，教師畫面依共用 Teacher Review View。

## 圖片能力

Gemini 必須依當前環境實際工具判斷能否生圖，不得把文字模型產生的 prompt 視為圖片。需要圖片時載入 `skills/vmax-image-renderer/SKILL.md`：有圖片生成／編輯與檢視能力才實際渲染並驗證；否則輸出 `IMAGE_HANDOFF_READY`，交給具備能力的 Gemini image/API、Canva 或其他 renderer 執行。

## Gemini 的主要責任

Gemini 可適合：
- 大量教材來源解析與比對
- Source Master 草擬
- 教學候選分析
- Renderer Script / Visual YAML 生成
- NotebookLM 前置資料整理
- 視覺／角色提示語轉譯

但「適合」不代表可跳過來源分析、教師 HOLD 或證據式驗證。

但不得自行改寫：
- Golden Path
- Teacher Intent
- Lesson Map / Session Map
- Knowledge selection
- Runtime stage

## NotebookLM 邊界

Gemini 若要把資料交給 NotebookLM：
- 以 Source Master / Renderer Script / Visual YAML MD 為橋接層。
- NotebookLM 的批次、頁數、格式限制不得反向決定 Lesson / Session 結構。
- 若 NotebookLM 不支援某格式，僅做格式轉譯，不改內容母體與教學結構。

## Google Drive 邊界

- Source Library：讀原始教師手冊／課本／習作。
- V-MAX 教材庫：存完整 Lesson Package。
- 能連 Drive 時應實際驗證；不能連時明確回報 `CONNECTOR_BLOCKED`。

## 核心金句

> Gemini 可以換，V-MAX 不跟著換；平台只負責轉譯與執行。

## 社會試行
App 用受信包，CLI 用固定 checkout。提示語可依工具轉英文，學生文字不變。

社會試行回條依 shared-platform-loading-policy。區分 App 和 CLI，逐項報告查卷、讀圖與影音能力。未執行記 NOT_RUN。
