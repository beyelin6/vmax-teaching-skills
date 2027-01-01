---
name: vmax-image-renderer
description: 將核准的 Render Request 實際渲染為教學圖片或成品：先偵測本次環境的圖片能力，採 Object Composition First、Verified Text 與 glyph-anchored 語詞標記；沒有圖片工具時輸出 handoff。當國語簡報或教材進入實際圖片生成、修改、合成與重檢階段時使用。
---

# V-MAX Image Renderer

版本：2.11.2

形近字、多音字強制直式注音，生字教學頁優先直式注音，依 `core/ui/text-ui-system-2.md` 第 F 節 執行本階段的字音核對、排版或成圖檢查。

## Request Contract Gate

國語簡報 VP4 角色候選圖使用角色探索授權，不要求尚未完成的代表頁。VP3 的 content_approved 稿不能送入本技能生成投影片；代表頁／批次仍要求 status: approved、完整角色資產與全部既有驗證。代表頁可整組產出後一次送審，逐類保存結果。

國語視覺簡報預設 `CHINESE_VISUAL_PRESENTATION`，必讀 `core/governance/chinese-visual-presentation-workflow.md`。本模式按五個大階段集中審核；本檔的細部內容檢查保留，小步 HOLD、先後與停等只適用 `DETAILED_LESSON`。內部分析與候選準備不等於正式選教核准。

### 圖片式簡報／文件的原生預覽與續編

出圖前依 `core/presentation/text-layer-construction-policy.md` 第 2.0a 節自行核對當頁實際工具輸入；不能只有上游文件寫過規則，卻未將核准文字、角色原圖與構圖送入生成／編輯請求。

在 ChatGPT／Codex 製作圖片式簡報或文件時，預設使用可用的 ChatGPT 原生圖像生成／影像編輯工具，直接呈現工具回傳的圖片，保留平台提供的原生編輯入口與後續影像引用。不得只交付 PNG 下載卡片或檔案路徑。修改時引用原圖／該頁最新核准版本，只修改指定範圍。PNG／PDF 可另作下載與歸檔。

正式文字與來源仍依既有 QA 規則處理；需要文字合成時保留原生視覺來源，並直接顯示合成後預覽，不得為取得編輯入口而重生已核准內容。內嵌 PNG 預覽不等同原生編輯功能。若平台沒有原生生成或編輯入口，先說明實際限制，提供可行的直接預覽與引用原圖續編方式，不得假稱保留「編輯」按鈕。

直接呼叫本技能也必須先讀取 `references/render-request-schema.md`、`core/schemas/vmax/render-request.schema.json` 與 Quality Gate。正式施工前執行：

```sh
python "<目前 Renderer 技能絕對路徑>/scripts/validate_presentation.py" "<request.json 絕對路徑>" --kind render-request --require-ready
```

收到完整 Slide Script 時以預設 kind 驗證並加 `--require-ready`，同時檢查上下游 Plan 相等。腳本可執行時必須執行，非零退出碼即 `PRE_RENDER_RULE_BLOCKED`，不得施工。只有腳本因環境限制無法執行時，才依 `core/governance/presentation-preconstruction-policy.md` 第 9 節完成等價檢查，標記 `MANUAL_EQUIVALENT_CHECK` 並列出證據；不得宣稱自動驗證通過。等價檢查也無法完成時，標記具體 blocker 並停在原 stage。PRE_LAYOUT 只可進排版準備。

批次製作另必須先執行 `scripts/validate_batch_lock.py`，同時提供 Slide Script、已核准 PAGE_DETAIL_CONFIRMATION 與已確認 Style Selection Profile：

```sh
python "<Renderer 技能絕對路徑>/scripts/validate_batch_lock.py" --slide-script "<Slide Script 絕對路徑>" --page-detail "<PAGE_DETAIL_CONFIRMATION 絕對路徑>" --style-selection "<Style Selection Profile 絕對路徑>" --role-selection "<Role Selection Profile 絕對路徑>"
```

這個檢查會驗證整份母檔 hash、每頁 page hash、頁序、page family、來源回指、風格核心、已確認的 `style_variant_id`／`layout_id`／`layout_contract`、角色與 Registry writeback、課文完整性、相鄰語詞與教室投影字級證據、Render Request 綁定；非零退出碼 → `BATCH_CONSTRUCTION_LOCK_FAIL`，不得啟動任何批次 Renderer。缺欄位不得套用上一頁、平台預設或通用模板。

國語候選整合：若 workflow_mode 為 CHINESE_VISUAL_PRESENTATION，依 `core/governance/chinese-visual-reliability-candidate.md` 選擇原生保留、精確文字層、授權局修或問答同構證據；既有 Renderer gate、PAGE_DETAIL 與 QA 仍必須執行。

### 代表頁／批次檢查的原生圖像交付

代表頁與每一批批次頁送教師檢查時，優先使用 ChatGPT 原生圖像生成／影像編輯工具直接呈現圖片，保留工作區的「編輯」入口與原圖引用，讓教師可以在同一頁指出局部修改。不得只交付 PNG 卡片、下載連結或檔案路徑作為檢查結果。正式文字、頁碼與來源仍須依 PAGE_DETAIL 與 QA 驗證；若平台當下沒有原生生成／編輯入口，必須明確標記 `NATIVE_IMAGE_REVIEW_UNAVAILABLE`，再提供可直接預覽的替代結果，不得宣稱具備不存在的編輯功能。

交付前以 `scripts/validate_native_image_review_receipt.py` 驗證 `schemas/native-image-review-receipt.md` 定義的回條；回條必須保存 provider、原圖／輸出圖引用、頁面 ID、頁面 hash、revision 與可編輯入口狀態。

成語頁必須傳入完整 idiom_application_plan；`visual_semantic_mode` 必須是 `EXTENDED_MEANING_EXAMPLE` 或 `CONTEXTUAL_APPLICATION`，且 `literal_image_prohibited=true`。施工前取得例句語法、用法、適齡生活語境審閱結果與 review_ref。證據不可由預設 true 代填；Schema 通過不代表語意審閱通過。沿用核准例句，圖跟例句人物與動作走，不得把成語字面當作配圖主題。來源未提供時標示缺口或使用已核准補充，不得冒充教材原文。

交付前逐頁執行六項成語 gates（文字、層級、例句可讀性、自然度、圖文匹配、物件構圖），保留實際成品檢查證據；任一失敗不得 RENDER_VERIFIED。

施工前不要求尚未產生的圖文匹配結果；成品階段必須以 `--kind render-request --result RESULT` 驗證綁定請求 hash 與實際檔案 hash 的結果回條。正式文字以 layer_id/text/source_ref 原樣傳遞；空文字只允許明確 textless 的無字頁。資料格式、環境與草稿→排版→施工→QA 命令以 `references/render-request-schema.md` 為唯一詳細操作說明。

## PRE_RENDER_RULE_COMPLIANCE_CHECK

核對 Runtime State、Execution Rules、Layout Brief、Slide Script、Source/assets、Object/Character/Key Line plans，以及適用時的 `VOCAB_MARK_PLAN`、`text_layout_revision`、anchor metadata。檢查大底圖退化、Vocabulary collision/anchor/reflow、閱讀安全區、角色、答案與密度。任一 blocker → `PRE_RENDER_RULE_BLOCKED`。

## Object Composition First

正式文字／注音先占位，再配置場景、小插圖、角色、道具、標記與金句。不得使用無字大底圖→找空位→搬字流程。核准的場景交疊不是碰撞。

課文頁可採單一主畫面或 `COMIC_PANELS` 分格漫畫（包含日式漫畫風、連續鏡格與前後對照）。使用分格時，Renderer 必須依核准的 `panel_order` 與 `panel_semantics` 施工；每格都要服務課文理解，不能自行增加無關格數、對話或劇情。

## Glyph-anchored Vocabulary Marking

每個語詞標記是獨立 annotation layer。**禁止以人工估算座標或上一次 render 的底線位置直接重用。**

執行流程：
1. 完成 Verified Text 最終排版並取得 `text_layout_revision`。
2. 以 `term_text + occurrence_index` 精確定位指定 occurrence。
3. 取得 `line_id`、`start_char_index`、`end_char_index`。
4. 從實際文字層量測 `glyph_bbox` 與 `baseline_y`。
5. 由 glyph bbox 計算 `mark_bbox`。
6. 生成 `UNDERLINE_HIGHLIGHT`。
7. 執行 anchor/reflow/alignment/span/layer/color QA。

若 occurrence 不唯一或找不到 → `VOCAB_ANCHOR_FAIL`，不得猜。

### Reflow Invalidation

下列任何變更均視為 text reflow：字型、字級、字距、行距、欄寬、換行、文字 x/y、文字內容。

發生 reflow：
- 更新 `text_layout_revision`。
- invalid 所有舊 `glyph_bbox`、`baseline_y`、`mark_bbox`。
- 強制重新 locate、measure、calculate、render。

若 revision 已改變但 anchor 未重算 → `STALE_VOCAB_MARK_ANCHOR` → FAIL。

### Vocabulary Brush Geometry

課文頁 `visual_style` 必須為 `PALE_BRUSH_BEHIND_TEXT`；淡色筆刷位於文字後方，高度接近字高、左右只略微超出詞語，不形成大色塊。資料層可保留 `MARK_BELOW_TEXT` 表示文字覆蓋在標記之上，但不得把它渲染成單純線條；span 只含指定語詞，標點預設排除，不得遮注音。同一 term color ID 跨原文／詞義一致。手繪感只能作用於筆刷邊緣，不能改變 anchor/span 的準確性。

整句／金句才可用核准 `BACKGROUND_HIGHLIGHT`。

## Vocabulary Completion Gate

逐詞必須通過：
- `VOCAB_ANCHOR_PASS`
- `VOCAB_REFLOW_PASS`
- `VOCAB_MARK_ALIGNMENT_PASS`
- `VOCAB_MARK_SPAN_PASS`
- `VOCAB_MARK_LAYER_PASS`
- `TERM_COLOR_CONSISTENCY_PASS`

`VOCAB_HIGHLIGHT_COLLISION`、`VOCAB_ANCHOR_FAIL`、`STALE_VOCAB_MARK_ANCHOR` 任一存在，不得 `RENDER_VERIFIED`。

修復標記：先重新定位 occurrence，再重算 bbox，最後調 clearance/stroke。文字正確時禁止搬文字追底線。

## Verified Text / Provider

依 `core/presentation/text-layer-construction-policy.md` 第 2.0–2.1 節分流：課文閱讀頁保留獨立可控文字；非課文頁優先由圖片引擎依核准 exact_text 同時生成文字、插圖與版面，逐字校對後才可交付。不得新增、改寫或省略核准文字。只有當頁含語詞標記或其他精準文字 anchor 時，才要求最終文字 glyph bbox 量測與安全重算能力；若缺少，標記 `RENDERER_CAPABILITY_BLOCKED`，不得以肉眼猜座標代替。無此類 anchor 的頁面不因缺少量測 API 而阻擋，仍須通過文字、字型與其他適用 QA。

每次選擇 provider 或施工正式文字前，必須載入 `references/provider-routing.md` 與 `references/verified-text-overlay.md`。圖片生成可與文字 renderer 分工；平台只匯入既有合成資產時，依 provider routing 的 reflow 規則保留或重算 anchor。

## Monolithic Background Regression

完整場景吃滿畫布、文字只能搬移或物件全烘焙成單一底圖 → `MONOLITHIC_BACKGROUND_REGRESSION`。回 Object Composition 重構。

## Representative / Batch

代表頁製作前必須執行：

```bash
python "<Renderer 技能絕對路徑>/scripts/validate_representative_selection.py" --selection "<Representative Page Selection Profile 絕對路徑>" --page-detail "<PAGE_DETAIL_CONFIRMATION 絕對路徑>"
```

代表頁只能使用選擇檔中的 `page_detail_page_id`，並回指相同的 PAGE_DETAIL 檔案 hash 與 `page_spec_sha256`。不得在代表頁 prompt、Render Request 或圖片中自行補寫 PAGE_DETAIL 沒有的學生文字、角色、物件、動作或版面規則；需變更時先回寫母檔並重新確認。驗證非零退出碼時標記 `REPRESENTATIVE_PAGE_SELECTION_FAIL`，不得啟動代表頁 Renderer。

批次大小依 `core/governance/presentation-preconstruction-policy.md` 第 5 節；依授權選用全課或逐批模式。開始前執行 `scripts/validate_batch_size.py`（全課用 --full-course，逐批用 --count）與 `validate_batch_lock.py`，每頁完成後回讀 page_id、sequence、文字層、Object Composition、角色、來源、風格與產物 hash。發現 `PAGE_DETAIL_HASH_MISMATCH`、`PAGE_SPEC_HASH_MISMATCH`、`PAGE_ORDER_DRIFT`、`PAGE_FAMILY_DRIFT`、`STYLE_DRIFT`、`LAYOUT_SPEC_DRIFT`、`RENDER_REQUEST_UNBOUND` 或角色／風格漂移，立即暫停受影響頁／批，依 `core/governance/continuous-batch-repair-policy.md` 修復並重驗通過才續做，不得帶錯量產或繞過 hash 檢查。

有語詞標記時，代表頁必須實測至少一次 reflow（例如字級／欄寬變動）後 anchor 自動失效並重新計算。代表頁通過不代表其他頁通過；每頁仍需依自己的 locked page detail 與產物 QA 驗證。

## Completion

除一般文字／Object Composition／canvas／角色 gates 外，有語詞標記頁必須通過上述六項 Vocabulary gates。只有 `RENDER_VERIFIED` 可交付。

## 核心金句

> 食宿的底線只能從「食宿」兩字的最終字框算出來，不能因為它原本大概在第二行就畫在第二行某個位置。

> 字改了，anchor 就失效；重新算線，不搬字。

## 國語簡報施工前確認（GLOBAL_SKILL_RULE）

國語簡報的階段與集中審核依 `core/governance/chinese-visual-presentation-workflow.md`；施工授權、成語雙軌、既有核准沿用、批次與局部修正依 `core/governance/presentation-preconstruction-policy.md`。按當前工作載入適用章節，不複製另一套流程。

## 視覺授權不得由內容確認推定

實際呼叫圖像生成／編輯前，必讀並執行 `core/governance/presentation-preconstruction-policy.md` 第 7 節，區分角色／風格候選探索、逐頁稿、代表頁與批次的授權。內容骨架或一般「繼續」不能替代當課風格、引導角色、課文角色及畫布的核准證據。完整代表頁須有核准文字與完整版面；背景素材不能算代表頁通過。直接使用原生圖像工具也受同一檢查，不因未經 Renderer CLI 而豁免。缺證據時保持候選、回到最早未完成的適用確認點，不重跑未受影響來源。

## 每頁遵稿交接

每次代表頁、批次或修圖呼叫前，執行 `core/governance/presentation-preconstruction-policy.md` 第 8 節。實際讀回已核准完整 PAGE_DETAIL 的該頁，將文字、插圖、角色、版面與頁碼帶入工具輸入；Runtime 衝突未解或只取得核准摘要時不得施工。圖像完成後對照原頁規格，不一致先修；不得把相同 hash 或工具成功當作視覺符合證據。所有學生投影片皆有可辨識頁碼；课文頁另逐項完成 `core/presentation/paragraph-text-page-policy.md` 的送審清單。

非課文頁的整頁圖文生成與局部修字依 Text Layer Construction Policy 2.1；不可僅因輸出是單張圖片就判定 MONOLITHIC_BACKGROUND_REGRESSION。

## 文體分析與理解插圖

渲染或修改課文插圖時，必讀 `core/pedagogy/genre-comprehension-illustration-policy.md` 的適用段落。寫景依原文建立觀看路徑與遠近鏡頭，逐頁保留理解插圖計畫；按本階段工作執行，不提前生圖或增加確認關卡。

## 連續執行與自動修復

批次續做、錯誤分類、重試上限與 checkpoint 依 `core/governance/continuous-batch-repair-policy.md`。全課授權後不因換批或可修復錯誤重問；修復不得改核准母稿或偽造驗證結果。實際工具／決策阻塞如實保存續作點。

連續製圖時執行上述契約的「全課圖片清單與恢復」與「清單檢查工具」。先核對待找回操作，再處理合法待修與未開始頁；不得以最後頁碼推算全部進度。

### 原生 PNG 的局部文字候選

沿用原生圖像、三段確認與既有批次授權。先對照核准稿檢查高風險字、注音與部件。僅在範圍已明確授權且有可信底圖時，可交由配套 AI OS 的 visual_precision.py 做局部修補。此工具不隨離線包提供，缺工具或無法還原背景時保留原頁、交接待修。不得把整頁轉成固定排版。

回讀候選、遮罩、差異、修訂事件與新 QA。區外差異必須為零。逐字與視覺複核須綁定新檔和摘要，不沿用舊 QA。待驗頁禁止進入已通過清單，依既有 checkpoint 保留其他核准頁。依需要更新對應 approval、output manifest 再驗收交付，不能將候選視為交付。
