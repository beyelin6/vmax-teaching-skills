---
name: postlesson-short-writing-worksheet
description: 將已核准的課文知識、核心詞語、句型、修辭與學習目標，轉成課後短文、微寫作或童詩／新詩仿作學習單。當教師要課後寫作任務、短文學習單或可列印的寫作單時使用。
---

# V-MAX Post-lesson Short Writing Worksheet Skill

版本：1.4.2

製作童詩／新詩仿作單時，依 `core/pedagogy/genre-comprehension-illustration-policy.md` 的「仿作層次與多主題遷移」及「年級校準與寫作支持」執行。

## 目的

本技能定義 V-MAX 課後短文／童詩 Bonus 寫作單的內容鷹架、版面骨架與輸出規格。

核心定位：

> 短文單不是傳統作文稿紙；它是一張 A4 橫式、圖像化、可直接啟動寫作的任務單。先幫學生找到畫面與素材，再提供可自由選用的語文 Bonus，最後留下足夠空間完成短文或童詩。

## 必讀與前置閘門

由國語簡報分支製作時依 `core/governance/chinese-visual-presentation-workflow.md`「預習單與短文單」節：課程內容已核准且教師已要求該產物，即可讀共享課程主檔／LKB 做本任務 Coverage Diff；不等待簡報逐頁稿、角色圖或代表頁。整份產物集中審核，引用 source_artifact_refs 並保存分支 resume_stage；不覆寫簡報進度。必要的課程調整尚未核准時，只等待依賴該變更的題目。

1. 先執行 `core/governance/lesson-master-preflight.md`。
2. 依 `core/governance/task-knowledge-requirement-registry.md` 的 Post-lesson Writing Worksheet 最低需求執行 Coverage Diff。
3. 只有 `LKB_SUFFICIENT_FOR_TASK` 才進入寫作設計；有缺口時先建立並核准 LKB Patch。
4. 完整讀取 `references/design-rules.md`，執行語詞評分、困難題材轉譯及內容檢核。
5. 需要實際 PNG／PDF 時使用 `skills/vmax-image-renderer/SKILL.md`，並遵守 `skills/vmax-typography-bridge/SKILL.md`。

---

## A. 預設版型

- 尺寸：A4 橫式。
- 風格：與本課預習單同一視覺家族，可愛、清楚、有任務感。
- 主體：大面積白／米白書寫底，手繪框線與少量主題插圖。
- 閱讀對象：三、四年級優先。
- **學生可見、需要閱讀或勾選的任何文字，列印於 A4、100% 尺寸時不得小於 12 pt。**
- 建議層級：正文／提示／Bonus 項目 12–14 pt 以上；區塊標題 14–18 pt 以上；主標題 20 pt 以上。可依版面放大，不得因工具箱內容多而縮到最低值以下。
- 班級／座號／姓名、勾選項、Bonus 標籤、角色提示、圖說、底部自我回顧等，只要需要學生辨讀，都受 12 pt 下限約束。
- 純裝飾符號、不承載閱讀資訊的圖形不受字級規範。
- 角色：可放在頁首或側邊做短提示，但不得占用主要寫作區。

### A1. 字級不足時的處理順序

若內容放不下，依序：

`刪除低價值 Bonus → 縮短提示 → 重組版面 → 增加頁數（若教師允許）`

**不得以縮小到 12 pt 以下解決版面問題。**

若輸出為圖片或 PDF，需以 A4 實際列印尺寸檢查等效字級；不得因整張縮圖、畫布縮放或輸出 DPI 造成實際閱讀尺寸低於 12 pt。

---

## B. 三段式寫作鷹架

預設三大區：

### B1. 素材／畫面啟動區

功能：先讓學生有東西可寫，而不是直接面對空白作文格。

依課文自然選擇 3–5 個提示，例如：

- 我想寫的活動／人物／場景
- 最有畫面的動作
- 我覺得自己像……
- 我看到／聽到／感受到……
- 我的心情：勾選或補充

可搭配短線、勾選、關鍵詞，不做長篇問答。

### B2. 語文 Bonus 工具箱

Bonus 的核心：**可選，不要求全部使用。**

可依本課放入：

1. 依 Output Profile 設定數量的可入文課文重要語詞／生字相關詞語（Bee 老師目前預設 8 個）
2. 四字語詞／成語
3. 句型
4. 修辭／寫作手法
5. 其他本課高價值語文工具

頁面要明示：

> 不用全部用，挑你喜歡、用得自然的就好。

學生可勾選實際想使用的工具。目前採用八個語詞時不要求全部使用，頁面明示「選二至三個試試看」。

若工具太多導致字級低於 12 pt，必須減少工具數量，不得縮字硬塞。

### B3. 正式創作區

- 佔整頁最大面積。
- 標題可採半開放形式，如「我是＿＿＿＿小高手」。
- 任務說明一句即可，避免長說明吃掉書寫區。
- 可允許短文、童詩或教師指定形式；不因範本自動把文體鎖死。
- 書寫線距、字級與留白要適合中年級手寫。

---

## C. Bonus 工具選擇原則

Bonus 不是把 Source Master 所有語文項目全部塞進去。

AI 依 Teacher Intent、Lesson Map、STEP 2.5、STEP 2.6 與本課寫作任務選擇真正能幫學生寫出來的工具。

### C1. 語詞

優先：
- 能描述動作、感受、場景
- 與課文核心意象或主題直接相關
- 學生可自然遷移到自己的句子

### C2. 四字語詞／成語

- 只放已確認適合學生使用的項目。
- 以生活語境與實際句意為主，不要求背典故。
- 若成語不適合本次寫作遷移，即使教材有列，也不必放進 Bonus。
- 需遵守 `core/director/idiom-expression-visualization-policy.md` 已確認的語意與例句方向。

### C3. 句型

句型工具須承接 `core/pedagogy/text-embedded-language-teaching-policy.md`：

- 優先保留課文原句或足以辨認來源的原文片段。
- 再標示可模仿的句型骨架。
- 不只顯示抽離文本的公式。

句型只能當支架，不能讓全班作品變成同一篇填空作文。

### C4. 修辭／寫法

用學生可操作的語言呈現，例如：

- 聯想／譬喻：把一個畫面想到另一個畫面
- 類疊：有節奏地重複詞語或句子

不把艱深術語當成任務本身。

---

## D. 任務設計原則

1. 先有真實經驗／可想像素材，再要求寫作。
2. 寫作任務要與本課真正教過的語文能力相連。
3. Bonus 是加分挑戰，不是檢核表。
4. 不要求每個學生使用相同數量 Bonus。
5. 不因工具箱存在而犧牲正式寫作空間。
6. 鼓勵個人選擇與不同作品，不做制式填空作文。
7. 學生版不放標準答案或示範全文；若需要教師示例，放教師版／備註。
8. **任何學生需要讀的文字不得低於 12 pt；內容過多時刪減或重排，不縮字。**

---

## E. 視覺骨架

推薦結構：

```text
[頂部] 課名＋「聯想短文 Bonus 挑戰單」＋班級／座號／姓名

[左上] ① 我的畫面／素材啟動
[右上] ② 語文 Bonus 工具箱
[下方大區] ③ 正式短文／童詩創作
[頁緣] 少量角色提示／本課主題插圖
[底部] 我今天用了＿＿個 Bonus（可選自我回顧）
```

此為母版 Grammar，可依課文調整比例；正式創作區原則上不得小於整頁約一半的可寫面積。

---

## F. 視覺與角色規則

- 插圖需呼應本課內容或寫作任務，例如運動、自然、人物、場景。
- 不使用與課文無關的裝飾堆疊。
- 角色台詞以一句短提示為限，如「先寫出你的畫面，再挑喜歡的 Bonus」。
- 角色不能替學生完成聯想或提供完整答案。
- 版面要像任務手冊頁，而不是卡通海報。
- 角色台詞只要需要學生閱讀，同樣不得低於 12 pt。

---

## G. 人物、書寫線與正式交付

### G1. 人物與書寫區

- 人物外觀與同課預習單一致，但短文單不受預習單小人物比例限制。
- 頁面有真實留白且缺少故事焦點時，可依版面適度放大人物；逐頁判斷，不整批套用相同比例。
- 人物不得跨入題幹、工具箱或正式書寫線，也不得減少必要書寫空間。
- 正式創作區仍是頁面最大區域；人物與插圖只作引導及畫龍點睛。

### G2. 書寫線

- 四年級散文通常安排約十至十二條長線；實際行距依年級 Output Profile 與本系列核准基準頁決定，不把特定課次寫成通用標準。
- 不以密集格線暗示 150～200 字；版面過密時先減少提示、Bonus 或線數，不縮窄行距。
- 童詩依詩節分組，預設三節、每節三至四行，節與節之間保留明顯段距。

### G3. 圖片、PDF 與命名

- 正式 A4 橫式 300 dpi PNG 為 3508 × 2480；若 Output Profile 指定其他規格，保持實際尺寸與可讀性，不拉伸、不裁切。
- 單課檔名由年級、學期、科目與課次參數產生：`{年級}{學期}_{科目}_第NN課_{課名}_課後短文.png`；童詩使用 `_課後仿作.png`。
- 合併範圍使用兩位數，例如 `{年級}{學期}_{科目}_第07至12課_課後短文_印刷版.pdf` 與對應分享版。
- 每批保留全部單課 PNG，並使用 `單課PNG／合併PDF／印刷版／分享版` 的資料夾結構。
- 印刷版保留 300 dpi；分享版約 180–200 dpi，但八個語詞、句型、檢核文字與書寫線仍須清楚。
- 兩版 PDF 都必須重新渲染全部頁面檢查；分享版若有模糊或鋸齒，即使檔案較小也不得通過。
- PNG 必須完整解碼；轉檔先寫入不同暫存路徑，驗證後才取代正式檔。
- 預習單、短文單、A／B 視覺版、印刷版與分享版皆分開保存，不得互相覆蓋。

### G4. 歸檔安全

學習單技能只保存平台中立規則；固定 Drive 位置僅由 Manifest、Runtime Contract 與 Archive Skill 管理，不在本技能重複維護。

### G5. Render Contract

- 每張正式頁面建立 Render Request，實際生成／合成並重新檢查最終 PNG。
- 語詞、句型、題目與檢核文字使用可控正式繁體中文字層。
- 只有 `RENDER_VERIFIED` 可进入 PDF 与交付；`IMAGE_HANDOFF_READY` 不是成品。

---

## H. 最低輸出資料

```yaml
postlesson_short_writing_worksheet:
  format: A4_LANDSCAPE
  title:
  lesson_id:
  source_lkb_version:
  lesson_master_preflight: LKB_SUFFICIENT_FOR_TASK
  grade:
  semester:
  subject:
  publisher:
  writing_mode: SHORT_PROSE | POETRY | FLEXIBLE
  prompt:
  idea_starters: []
  bonus_toolbox:
    vocabulary_target_count: 8
    vocabulary: []
    idioms_or_four_character_phrases: []
    sentence_patterns: []
    rhetoric_or_writing_moves: []
  bonus_optional: true
  main_writing_area_ratio: ">= 0.50"
  student_visible_model_answer: false
  teacher_guidance_separate: true
  typography:
    min_student_visible_pt: 12
    body_recommended_pt: 12-14+
    section_heading_recommended_pt: 14-18+
    title_recommended_pt: 20+
    shrink_below_minimum: false
  theme_assets: []
```

---

## I. Quality Gate

以下任一情況 FAIL：

- 變成傳統作文紙，沒有寫作啟動鷹架。
- 工具箱比正式書寫區還大。
- Bonus 被寫成「全部都要完成」。
- 語詞／成語／句型只是塞滿清單，與寫作任務無關。
- 成語使用方向與 STEP 2.6 已確認語意不一致。
- 全班被迫套同一句型、同一篇結構。
- **任何學生需閱讀文字在 A4 100% 列印時低於 12 pt。**
- 為塞 Bonus 或提示縮小字體而不是刪減／重排。
- 書寫空間不足。
- 裝飾／角色干擾學生書寫。
- 學生版出現完整示範答案。
- 人物放大後侵入題幹、工具箱或書寫線。
- 散文書寫線過密，或未保留中年級舒適行距。
- 課次未補零、合併 PDF 課次範圍錯誤，或不同用途檔案互相覆蓋。
- 單課 PNG 未保留、PNG 無法完整解碼，或分享版重新渲染後文字模糊。
- 未通過母檔 Coverage Diff、使用未核准 Patch，或沒有 `RENDER_VERIFIED` 實際圖片。

分類：`WRITING_WORKSHEET_LAYOUT_FAIL / BONUS_OVERLOAD / WRITING_SCAFFOLD_FAIL / WRITING_TOOL_DRIFT / ANSWER_LEAK / WORKSHEET_FONT_TOO_SMALL / WRITING_LINE_DENSITY_FAIL / WORKSHEET_FILENAME_FAIL / WORKSHEET_EXPORT_QUALITY_FAIL / LKB_COVERAGE_INSUFFICIENT / RENDER_UNVERIFIED`

---

## 核心金句

> 先幫孩子找到可以寫的畫面，再給他幾個可自由選用的語文工具。

> Bonus 是讓作品更精彩的工具箱，不是全部都要交作業。

> A4 學習單寧可少放一點，也不要把孩子要讀的字縮到 12 pt 以下。
