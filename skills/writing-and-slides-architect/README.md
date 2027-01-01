# writing-and-slides-architect (v11.1 AI 自動化雙產線版)

**Bee 老師作文教室** 完整作文教學設計、雙軌簡報與電腦引導用 A4 構思學習單之跨平台技能包。

## 目錄結構

```text
writing-and-slides-architect/
├── SKILL.md                  # 跨平台自包含主檔（單檔即可獨立運作）
├── scripts/
│   ├── lint_pack.py             # 六合一自動質檢（臺灣用字、簡繁、去AI味、低年級超齡詞、學生版隱私、學習單定位）
│   ├── render_worksheet.py      # A4 構思學習單 HTML＋向量 PDF 渲染（鎖定 >=12pt，支援彩色圖解／黑白線稿雙模式）
│   ├── package_outputs.py       # 產線 A（預設）：4 子目錄＋PNG ZIP 與壓縮 PDF
│   └── export_editable_deck.py  # 產線 B（可選）：匯出 Canva CSV 與 Google Slides JSON
├── references/
│   ├── lesson_pack_template.json# 統一結構化 JSON 範本（供質檢、學習單渲染與可編輯匯出共用）
│   ├── grade-matrix.md          # G1–G6 完整矩陣＋Down/Core/Up 三層句型階梯
│   ├── style-typography.md   # 視覺風格系譜＋T01–T06 繁中字形 DNA 基線
│   └── worksheet-scaffolds.md# 電腦引導用 A4 學習單雙模式＋特色文體 4 格節奏
├── README.md                 # 各平台安裝與使用說明
├── CHANGELOG.md              # v10.4 → v11.1 變更紀錄與舊版封存清單
└── VALIDATION.md             # 100% 保留核對與正反例回歸測試結果
```

## 各 AI 平台使用方式

| 平台 | 安裝／載入方式 | 預期輸出模式 |
| :--- | :--- | :--- |
| **Gemini（個人版／Workspace）** | 匯入 `SKILL.md`（或搭配本資料夾 ZIP），依生圖與 Drive 能力分別處理 | 可生圖且有 Drive：Drive 歸檔＋16:9 PNG ZIP＋壓縮 PDF＋彩色圖解 A4 構思學習單 |
| **Claude / Claude Projects / Claude Code** | 將本資料夾放入專案 skills 目錄，或直接貼上 `SKILL.md` 作為 Project Instructions | 依能力：本機結構或完整逐頁雙欄腳本＋生圖 Prompt＋HTML／Markdown 學習單骨架 |
| **OpenAI Codex / ChatGPT** | 放入 `.codex/skills/writing-and-slides-architect/` 或上傳 `SKILL.md` | 依生圖、Drive 與檔案權限分別判斷 |
| **Antigravity** | 直接放入 `skills/writing-and-slides-architect/` 即可自動識別 `SKILL.md` YAML frontmatter | 依工具能力自動切換並保留相同 4 子目錄規範 |

## 常用觸發例句
- 正例：「幫我設計四年級作文《我最喜歡的一堂課》，採故事山結構與 3 條生活分歧路徑。」
- 正例：「我要給五年級上議論文《小學生該不該帶手機》，請做雙軌簡報與電腦引導用構思學習單。」
- 分流反例：「依康軒四上國語第 12 課做一張課後短文單。」（應轉由 `postlesson-short-writing-worksheet` 處理）

## 建議放置位置（GitHub）
建議提交至 `beyelin6/vmax-teaching-skills` 之 `skills/writing-and-slides-architect/` 路徑。
