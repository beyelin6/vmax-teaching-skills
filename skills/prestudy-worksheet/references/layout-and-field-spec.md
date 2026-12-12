# Prestudy Worksheet — 功能架構、欄位與 Fixed A4 Layout 詳細規格

## B. 功能架構

預習單預設由「左側／上方短任務 + 右側大理解區 + 下方開放思考區」組成。

不是每課固定六格；區塊數依課文自然調整，通常 5–7 個任務區。

### B1. 短任務候選

可依本課選用：

- 形近字偵探
- 多音字小站
- 文體辨識
- 部件識字
- 語詞預測／重點語詞
- 句型小高手
- 修辭發現
- 朗讀提示
- 看圖聯想

### B2. 大理解區

依課文難度選擇：

- 從課文找答案
- 找證據
- 段落大意
- 結構表格
- 因果／人物／事件整理
- 推論題
- 關鍵句判讀

複雜文本優先使用表格、段意填空、證據定位，不強迫全部改成長篇問答。

### B3. 開放思考區

至少保留一個低門檻開放任務，例如：

- 我最有畫面的一句
- 我彷彿看見……
- 我預測……
- 如果我是……
- 這課讓我想到……

目的不是先教完答案，而是讓學生帶著一點自己的理解進教室。

---
## C. 三、四年級語文配置

正式生字仍完整保留在本課資料層；預習單不平均處理所有生字。

三、四年級預設聚焦：

1. `SHAPE_NEAR`｜高價值形近字辨析
2. `POLYPHONIC`｜多音字讀音 × 語意 × 語境

來源與選擇必須讀取：

- `core/director/knowledge-lab-ordering-policy.md`
- `core/worksheet/prestudy-language-selection-policy.md`
- `core/director/character-deep-teaching-focus-policy.md`
- `core/director/polyphonic-source-policy.md`

AI 不因易錯、複雜或字源有趣自行增加單一生字詳解；單字額外教學只有教師指定時才進入。

形近字＋多音字主要練習區約 3–5 組為軟性容量，不是硬上限；本課實際只值得 2 組時不得硬湊。

同冊已正式出現的字群／多音辨析預設不重複占主要預習區，除非有新關係或教師指定。

---
## F. 視覺骨架

推薦結構：

```text
[頂部] 課名＋「課前探險單」＋班級／座號／姓名

[左上] 形近字／語文短任務
[中上] 多音字／文體／句型短任務
[右側] 課文偵探／閱讀理解大區
[左下或下方] 聯想／畫面／開放思考區
```

此為 Layout Grammar，不是固定模板。若課文更適合時間線、比較表或段落結構，可改骨架。

---
## H. 形近字書寫比例與正式交付

### H1. 直式注音與造詞空間

- 形近字與多音字的注音採直式書寫。
- 注音括號只保留一個完整直式注音欄所需的短寬度。
- 「詞：」後方造詞線必須明顯長於注音欄，並以可寫二至三個國字為基準。
- 不得把注音欄與造詞線做成近似等長，也不得用縮小字體解決擁擠。
- 同組形近字不得拆散；同欄本字、括號、「詞：」與造詞線起點須自然對齊。
- 正式輸出前逐組清點來源與成品，確認無漏字、重複、錯置或空白括號內的 AI 雜訊。

### H2. 人物與版面

- 預習單人物以小型半身、探頭或局部角色為優先，先保留題目與作答空間。
- 人物不得遮住題幹、注音欄、造詞線或答案線。
- 插圖只服務課文主題與閱讀動線，不因追求可愛而增加無關角色焦點。

### H3. 圖片、PDF 與命名

- 正式 A4 橫式 300 dpi PNG 為 3508 × 2480；若 Output Profile 指定其他紙張或 dpi，須保持實際尺寸與可讀性，不拉伸、不裁切。
- 四邊實際非白內容至少保留 4.5 mm 安全白邊；不足時整頁等比例內縮並置中。
- 單課檔名由 `grade / semester / subject / lesson_number / lesson_title` 產生，課次固定補零為兩位數：`{年級}{學期}_{科目}_第NN課_{課名}_預習單.png`。
- 合併範圍同樣使用兩位數，例如 `{年級}{學期}_{科目}_第07至12課_課前預習單_印刷版.pdf` 與對應分享版。
- 每批保留全部單課 PNG，並使用 `單課PNG／合併PDF／印刷版／分享版` 的資料夾結構。
- 印刷版保留 300 dpi 高品質；分享版約 180–200 dpi，但文字、注音、細框與書寫線仍須清楚。
- 分享版壓縮後必須重新渲染全部頁面檢查；若出現模糊或鋸齒，即使檔案較小也不得通過。
- PNG 必須完整解碼；轉檔先寫入不同暫存路徑，驗證後才取代正式檔。
- A／B 視覺版、印刷版與分享版皆為獨立檔案，不得互相覆蓋。

### H4. 線性校對

正式輸出前固定依序比對：課名與文體 → 形近字各組 → 多音字 → 句型 → 核心題與 Bonus → 角色與學生可見文字。局部錯字優先原位局部修正，不得因修一字而重生整頁；修正後重新核對字形、基線、括號、造詞線、背景接縫與全頁關鍵文字。

### H5. Render Contract

- 每張正式頁面建立 Render Request。
- 必須實際生成／合成並重新檢查最終 PNG；prompt 或版面描述不是成品。
- 教學關鍵繁體中文、注音、題幹與作答欄使用可控正式文字層。
- 只有 `RENDER_VERIFIED` 可進入 PDF 與交付；無圖片工具時標記 `IMAGE_HANDOFF_READY`，不得宣稱完成。

---
## I. 最低輸出資料

```yaml
prestudy_worksheet:
  format: A4_LANDSCAPE
  use: PREVIEW_PLUS_REVIEW
  title:
  lesson_id:
  source_lkb_version:
  lesson_master_preflight: LKB_SUFFICIENT_FOR_TASK
  grade:
  semester:
  subject:
  publisher:
  module_selection: []
  language_items:
    shape_near: []
    polyphonic: []
  reading_tasks: []
  open_thinking_task:
  student_visible_answers: false
  teacher_key_separate: true
  writing_space_priority: HIGH
  visual_density: LOW_TO_MEDIUM
  typography:
    min_student_visible_pt: 12
    body_recommended_pt: 12-14+
    section_heading_recommended_pt: 14-18+
    title_recommended_pt: 20+
    shrink_below_minimum: false
  theme_assets: []
```

---
## Fixed A4 Layout Contract v1.0

The default worksheet uses a locked A4 landscape layout: 3508 x 2480 px at 300 dpi, with a 4.5 mm safe margin. The page is divided into four locked zones: header 12%, main task area 48%, writing/reflection area 28%, and footer 12%.

- The main task area contains at most three cards; each card has only a title, task, and response area.
- Reserve writing space before placing illustrations or decoration.
- Illustrations stay inside declared slots and never cross text, phonetic notation, writing lines, or safe margins.
- A layout manifest is required before rendering and must include zone coordinates, dimensions, font sizes, and line limits.
- Overflow, collision, zone drift, or writing-space compression is a hard failure. Never shrink student-visible text below 12 pt.
- Alternative layouts require explicit teacher approval and the same A4 100% print validation.

### Character-Group Layout Contract

Shape-near characters are grouped teaching units, not a flat list of individual characters.

- Each normalized character group must remain a single visual card; never split its members across unrelated cards or page regions.
- A group may contain two or three characters according to the approved lesson source. The layout must support both group sizes without changing the teaching meaning.
- Choose horizontal or vertical arrangement per card according to available width, height, and writing-space requirements. The chosen direction must be consistent within the card and keep all characters visibly comparable.
- Every character in the group receives its own pronunciation field and word-making line, while the shared group frame and label make the comparison relationship explicit.
- A three-character group must not be squeezed into a two-character template. If the card cannot fit at the minimum readable size, reflow the card or move the whole group; do not shrink or split it.
- Group order follows the approved source order. Deduplication may remove repeated groups, but may not reorder or silently merge distinct groups.
- The shared frame itself communicates the group relationship; do not add a duplicate group label above the card. Each character is shown once, directly beside or above its own pronunciation and word-making fields. For example, a two-character group is displayed as `即（　）詞：＿＿＿＿　／　既（　）詞：＿＿＿＿`, not as a heading `即／既` followed by repeated character rows.

### Illustration Placement and Provenance Contract

Illustrations are instructional anchors, not mandatory decoration for every question.

- Use illustrations only when they support the approved lesson theme, scenario, vocabulary, text structure, or student task. Do not add one illustration per question or fill empty space with unrelated characters.
- Every illustration must be assigned a declared slot and purpose before rendering: `lesson_anchor`, `section_anchor`, `task_cue`, or `character_anchor`.
- Writing areas, answer lines, phonetic fields, word-making fields, and student-information fields are protected no-illustration zones. An illustration may not overlap, cover, squeeze, or visually compete with them.
- Illustration placement must preserve the full usable width and height of the associated writing area. If a picture cannot fit without reducing writing space, remove it or move it to a declared decorative margin slot.
- Illustration source and visual direction must follow the teacher-approved lesson settings and visual DNA. Generic stock-like substitutions, invented narrative elements, or illustrations that contradict the lesson are not allowed.
- A worksheet may contain zero illustrations in a section when no illustration materially improves comprehension. The absence of an illustration is preferable to decorative overload.
- Place illustrations after the text and writing layout is complete. The default placement target is a safe visual gap beside or between content blocks, not the top or bottom edge by habit. Header/footer placement is allowed only when it is the best available thematic anchor and does not crowd the page.
- The renderer must first identify unused visual whitespace, then rank candidate slots by: no collision with text, no loss of writing space, proximity to the related lesson content, and consistency with the teacher-approved visual DNA. Illustration placement is a secondary composition decision, never a primary grid constraint.
- The preflight record must list each illustration's source role, intended teaching function, slot, and protected zones; missing provenance is `ILLUSTRATION_PROVENANCE_FAIL`.

### Adaptive Page Composition Contract

The worksheet locks instructional order and minimum usability, not a single rigid column split.

- Do not force every lesson into a full-width title bar or a centered 50/50 page division. The title may be compact, left-weighted, or offset toward an open area when the lesson's content distribution requires it.
- Use the available A4 canvas as an adaptive layout field. Section positions may change between lessons, but reading order must remain clear: title/student information → language work → text exploration → reflection or Bonus.
- When content is short, compatible sections such as `轉轉多音字` and `課文身分證` may sit side by side. When content is long, they may stack. The layout engine must choose based on measured content height, not a fixed template assumption.
- Unequal left/right columns are allowed. The text-exploration area may be wider than the language area, or vice versa, provided all student-visible text and writing space meet the minimum requirements.
- Section frames may use different heights and widths, but each frame must have a stable internal hierarchy: section label → prompt/content → student response area.
- Adaptive reflow may move a whole section, but may not split a character group, separate a prompt from its response lines, or place an illustration inside a protected writing zone.
- Record the selected composition in a layout manifest with `composition_mode: ADAPTIVE`, section bounding boxes, reading order, and the reason for major reflows.
