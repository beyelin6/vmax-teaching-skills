---
name: presentation-engine
description: 將核准教材與教學策略轉成 Slide Script 與 Render Request：以場景物件優先構圖（Object Composition First），語詞標記對位最終 Verified Text 的 glyph anchor，成語頁由例句應用情境驅動構圖。當國語簡報進入頁面規劃、逐頁稿、代表頁或 Render Request 階段時使用。
---

# Presentation Engine

版本：0.13.6

形近字、多音字強制直式注音，生字教學頁優先直式注音，依 `core/ui/text-ui-system-2.md` 第 F 節 執行本階段的字音核對、排版或成圖檢查。

規劃童詩／新詩課文頁時，依 `core/pedagogy/genre-comprehension-illustration-policy.md` 的「詩意插圖」執行。

`SLIDE_SCRIPT` 是逐頁簡報唯一內容主檔。教材、教學策略、角色與視覺只使用已核准來源。

## SLIDE_ARCHITECTURE_LOCK

Slide Script 頂層必須保存 `SLIDE_ARCHITECTURE_LOCK` 與 `architecture_mapping`。Baseline 順序依 `schemas/lesson-architecture-profile.md` 的十一項流程：封面 → 讀前引導 → 學習地圖 → 課文閱讀與隨文教學交錯 → 正式生字總覽 → 形近字 → 多音字 → 成語教學頁 → 語文活動 → 統整遷移。語文活動須集中成獨立區段，排在最後一張成語教學頁之後、全課統整之前；活動內容可連結前段教學焦點，但活動頁不得插入前段。頁數上限、模板或 Renderer 不得自行重排；外加變體只能透過明確 mapping 改變教學呈現。

驗證必須拒絕：缺少任一必修區段、未核准的區段重排或內容遺漏、活動頁早於最後一張成語教學頁或晚於統整區段、`architecture_mapping` 未回指學習結果，或將外加模板內容冒充 Baseline。段內可依適用焦點彈性安排，不強制每段同一套活動。語文活動必須逐項回指 VP1 核准的 `activity_id`，並在簡報頁、課堂任務或經核准的省略理由中完成去向映射；不可只以某一個「語文活動頁」代表全課活動覆蓋。

## PAGE_PLAN

組裝當頁施工輸入時，必須執行 `core/presentation/text-layer-construction-policy.md` 第 2.0a 節：自動帶入當課已核准要求，區分內容規劃核准與逐字施工文字核准；不要讓教師逐頁重述風格、角色及圖片式製作要求。

國語簡報 VP3 只建立詳細 PAGE_DETAIL 候選及 content_approved 稿，可保留 planned_character_refs；不得因此派生正式 Slide Script。VP4 綁定真實核准資產後才使用下列正式施工契約。

PAGE_DETAIL_CONFIRMATION 必須附 `language_activity_coverage`，逐項列出核准的 `activity_id`、活動來源、source／knowledge refs、VP1/VP2 核准路徑、最終 `page_ids`／`section_id`／task refs，或 `OMIT_WITH_REASON` 的理由與 approval ref。`DEDICATED_TEACHING_PAGE` 頁面須保留來源活動與可見學生任務；`INTEGRATED_FOCUS` 須說明活動如何支持核准的當課加強重點；`STUDENT_PRACTICE` 須標明課堂承載方式及投影片是否需要任務提示。AI 活動必須標示 `AI_RECOMMENDED`、連結已核准的本課焦點／知識節點並取得教師核准，不得混入教材原活動。活動清單有缺項、無來源／知識錨點、未核准 AI 建議或去向不明時，標記 `LANGUAGE_ACTIVITY_COVERAGE_INCOMPLETE`，不得將 PAGE_DETAIL 標為 content_approved。

國語視覺簡報預設 `CHINESE_VISUAL_PRESENTATION`，必讀 `core/governance/chinese-visual-presentation-workflow.md`。本模式按五個大階段集中審核；本檔的細部內容檢查保留，小步 HOLD、先後與停等只適用 `DETAILED_LESSON`。內部分析與候選準備不等於正式選教核准。

每頁至少包含 page purpose、student visible text、source refs、page family/style、`page_family_contract_id`、`page_specific_plan`、`style_variant_id`、`layout_id`、`layout_contract_sha256`、character policy、`OBJECT_COMPOSITION_PLAN`、`CHARACTER_PLAN`、`KEY_LINE_PLAN`、canvas lock、density；有語詞標記時另含 `VOCAB_MARK_PLAN`；`page_family = IDIOM` 時另含 `IDIOM_APPLICATION_PLAN`。整課另須鎖定 `page_number_system`、`section_marker_system` 與各自 hash；每頁只引用同一套課級系統，不得自行換位置、格式、字體或色彩。頁型契約以 `core/presentation/page-family-construction-contracts.md` 為唯一登錄表；不得以通用模板或上一頁內容補齊缺少的頁型細節。

正式 Slide Script 只能由已核准的 `PAGE_DETAIL_CONFIRMATION` 產生。每頁必須逐項帶入核准的學生可見文字、來源、圖片目的與細節、人物／物件／動作、禁止誤畫、閱讀順序、文字區、圖片區、留白與 protected zones。若有角色，還必須逐頁帶入相同的 `base_character_id`、`core_dna_ref`、`approved_asset_id` 與 `asset_version`；姿勢、表情、鏡位與道具只能使用母檔列出的允許變化。若頁面資料與母檔不一致，或角色識別資料缺失，標記 `PAGE_DETAIL_SOURCE_CONFLICT` 或 `CHARACTER_ANCHOR_MISSING`，不得送 Renderer。

批次 Slide Script 必須建立 `BATCH_CONSTRUCTION_LOCK`，帶入整份 PAGE_DETAIL_CONFIRMATION hash、Style Selection Profile hash、選定 `style_core_id` 與每頁 `page_spec_sha256`；每頁和 Render Request 都要回指相同 hash。缺少或不一致時標記 `BATCH_CONSTRUCTION_LOCK_FAIL`，不得以模板、上一頁或平台預設補齊。

版型不是只讀取 `style_core_id`。每頁必須從已確認 Style Selection Profile 的 `page_variants` 選出對應 `style_variant_id`，逐頁帶入 `layout_id`、完整 `layout_contract` 與 `layout_contract_sha256`；PAGE_DETAIL_CONFIRMATION、Slide Script、Render Request 三層不一致時標記 `LAYOUT_SPEC_DRIFT`，不得施工。

一般頁預設 `OBJECT_SCENE`，禁止簡化成文字區＋一張底圖。完整場景吃滿畫布、文字只能搬移 → `MONOLITHIC_BACKGROUND_REGRESSION`。

課文區規劃、新製、重跑與續作必讀 `core/presentation/paragraph-text-page-policy.md`，依「一段一循環」逐段展開課文、理解題、答案講解及適用的核准語文／AI 補充，保存段落循環表並檢查完整性與頁序。預設一頁一個自然段＋緊跟在旁的該段語詞解釋；語詞解釋不得脫離課文另成清單頁。單段過長才可依完整句子拆成連續頁。PAGE_DETAIL_CONFIRMATION 必須帶 `text_coverage`，確認完整原文、段落來源、拆頁理由、相鄰語詞版位與該段全部核准語詞覆蓋；不能用代表句、摘要或改寫代替。

每個含段落語詞的頁面還必須帶 `paragraph_ref`、`vocab_refs` 與 `language_placement`，並將三欄原樣傳入 Render Request。`IN_PARAGRAPH` 與 `ADJACENT_ON_SAME_PAGE` 是預設；重跑、換模型、換 Renderer 或只修改圖片時沿用已鎖定 placement，不得自行產生獨立語詞頁。拆頁必須有 `reason`、`approval_ref` 與 PAGE_DETAIL_CONFIRMATION 回指。

### 課文頁文字層與段落語詞施工契約

- 課文頁插圖的最高原則是「幫助理解課文」；每個角色、場景、道具或裝飾都必須回指當頁段落、句子或關鍵詞，不能只因畫面漂亮而加入。
- 課文插圖可使用單一靜態主畫面，也可使用分格漫畫、日式漫畫風、連續鏡格或前後對照；採分格時，PAGE_DETAIL_CONFIRMATION 必須列出每格對應內容、閱讀順序與理解功能。
- 課文原文必須逐字完整呈現，保留標點、語氣詞、引號與段落順序；不得自行增加「第一段」等解釋性標題、摘要或教師講解。必要的 `①`、`②` 只作段落導覽記號。
- 課文、插圖、語詞標記與投影片序號必須是分開的可調整物件；課文不得烘焙在圖片，`image_spec.text_in_image` 必須為 `false`。
- 原文中的指定語詞在實際 occurrence 直接用淡色 `PALE_BRUSH_BEHIND_TEXT` 標示，筆刷位於文字後方、略微超出詞語、不遮字；不得以單純底線取代筆刷。解釋區只呈現簡潔的「詞語：解釋」，並與所屬段落相鄰。
- 投影片頁碼使用實際簡報順序（例如 `P04`）並置於角落，通常右下角；教材來源頁碼只留在施工資料或備註。段落記號可有設計感，但必須回指 `sequence_index` 與 `section_id`。

## IDIOM_APPLICATION_PLAN

成語頁必須記錄：`visual_semantic_mode`（`EXTENDED_MEANING_EXAMPLE` 或 `CONTEXTUAL_APPLICATION`）、`literal_image_prohibited=true`、`idiom`、`student_friendly_meaning`、`example_sentence`、`example_scene_subject`、`example_scene_action`、`semantic_relation`、`literal_image_risk`、`source_refs`。配圖必須對應例句的人物、動作與引申義；缺少任一欄位即不得施工。

固定推導順序：

`核准成語語意 → 四年級可懂短解釋 → 自然且正確的生活例句 → 例句人物／動作／情境 → primary visual → supporting objects / character interaction`。

禁止反向流程：不得先想漂亮圖片，再扭曲例句配圖。圖跟著正確例句走，不是例句跟著圖走。

例句必須同時通過：語法通順、成語使用正確、符合四年級可理解的生活語境 → `IDIOM_EXAMPLE_NATURALNESS_PASS`。不自然、為了畫面硬湊、語意牽強不得進 Render Request。

成語頁預設層級：`大成語 → 短解釋 → 大字例句＋情境圖`。不得固定做成三個同等卡片或三欄表。一頁兩成語只有在同一故事線、前後事件、對照或共享場景有可見關係時成立，否則拆頁。

## VOCAB_MARK_PLAN

每個指定語詞記錄 `term_text`、來源、顏色、occurrence、char indices、glyph bbox、baseline、mark bbox、text layout revision 等 anchor metadata。PAGE_PLAN 不得猜最終底線 x/y；必須等 Verified Text 最終排版後建立。

任何字型、字級、字距、行距、欄寬、換行、文字位置或內容變更，都使舊 anchor 失效。找不到唯一 occurrence → `VOCAB_ANCHOR_FAIL`；reflow 後沿用舊 anchor → `STALE_VOCAB_MARK_ANCHOR`。

## Vocabulary Visual Grammar

語詞定位 → `UNDERLINE_HIGHLIGHT`（相容 mark mode，課文頁 visual style 必須為 `PALE_BRUSH_BEHIND_TEXT`）；整句／金句 → `BACKGROUND_HIGHLIGHT`。淡色筆刷位於主要字框後方，與字高接近、左右只略微超出、不遮字，不得以單純底線取代筆刷；只涵蓋指定語詞，標點預設排除，文字層在上，不侵入注音。

## CHARACTER / KEY LINE / OBJECT COMPOSITION

角色有教學或敘事功能，可依核准 overlap 融入場景。金句來源須區分教材、教師補充、AI 過場。正式文字／注音在視覺生成前先取得安全區，小插圖與角色盡量維持獨立物件。成語頁角色若參與例句，應成為例句情境互動者，不作角落裝飾。

## Representative Construction

代表頁只能從已核准 `PAGE_DETAIL_CONFIRMATION` 的 `pages` 挑選，不得另開一份只寫 prompt 的代表頁規畫。每個代表頁必須帶 `representative_id`、`page_detail_page_id`、PAGE_DETAIL 檔案 hash、該頁 `page_spec_sha256` 與 `verification_scope`；先執行 `validate_representative_selection.py`，通過後才可渲染。代表頁必須先實測並確認全課 `page_number_system` 與 `section_marker_system` 的位置、格式、字體、色彩、裝飾符號與特殊頁 visibility；教師確認後才鎖定系統 hash，後續所有頁只能沿用。有課文語詞標記時至少實測一次正確 anchor 與 reflow 重算；有成語頁時至少實測一次：成語語意、例句自然度、例句情境圖三者一致。代表頁若需要任何內容或版面修改，先回寫 PAGE_DETAIL_CONFIRMATION、更新 hash 並重新取得教師確認。

代表頁與批次頁提供教師檢查時，必須優先以 ChatGPT 原生圖像生成／影像編輯方式直接顯示在工作區，保留「編輯」入口與最新核准圖片引用；不得只輸出 PNG 卡片、下載連結或路徑。原生入口不可用時，明確回報 `NATIVE_IMAGE_REVIEW_UNAVAILABLE`，並提供可直接預覽的替代物。

## SLIDE_SCRIPT / Render Request

Slide Script 鎖定正式文字、來源、object/character/key-line plans；有語詞標記時記錄 vocab anchors；成語頁必須傳遞完整 `idiom_application_plan`，不得只傳成語名稱或抽象 visual prompt。

若存在 `LANGUAGE_CANDIDATE_COVERAGE.character_related_idioms`，每個保留項目必須有 `final_idiom_section_refs`，且至少回指一個最終成語頁；重複成語可共用頁面，但不得失去生字 `character_refs` provenance。缺少對應時標記 `IDIOM_CHARACTER_COVERAGE_INCOMPLETE`。

Render Request 有語詞標記時必須帶入六項 Vocabulary checks；成語頁必須帶入：`IDIOM_TEXT_PASS`、`IDIOM_HIERARCHY_PASS`、`IDIOM_EXAMPLE_READABILITY_PASS`、`IDIOM_EXAMPLE_NATURALNESS_PASS`、`IDIOM_EXAMPLE_VISUAL_MATCH_PASS`、`IDIOM_OBJECT_COMPOSITION_PASS`。

正式送 Renderer 前使用目前 Renderer 技能內 launcher 的絕對路徑執行 Slide Script 驗證（`--require-ready`）；參照 Render Request Schema 的完整命令與安裝路徑解析。先以 PRE_LAYOUT 完成文字排版，再量測 anchor，取得自然度審閱證據並轉 RENDER_READY。Slide 與 Render Request 的 page_family、成語／語詞／物件／角色／金句 plans、revision、canvas 必須一致。非零退出碼不得送出。

## Verified Teaching Text

依 `core/presentation/text-layer-construction-policy.md` 第 2.0–2.1 節分流：課文閱讀頁保留獨立可控文字；非課文頁優先由圖片引擎依核准 exact_text 同時生成文字、插圖與版面，逐字校對後才可交付。不得新增、改寫或省略核准文字。文字是構圖物件，先排版再產生依附於它的標記與視覺關係。

## 代表頁與批次

代表頁選擇檔必須覆蓋實際 page families。教師核准後才依 `core/governance/presentation-preconstruction-policy.md` 第 5 節及既有授權範圍批次製作；任何 anchor、文字、成語語意／例句／情境不一致、Object Composition blocker 或代表頁與 PAGE_DETAIL 不一致，立即暫停受影響頁與依賴該問題的頁面，依 `core/governance/continuous-batch-repair-policy.md` 修復、重驗並續作。共同缺陷影響全批時暫停全批，不得帶錯量產。

## 核心金句

> 底線跟著字走，不是字跟著底線走。

> 成語圖跟著正確例句走，不是為了好畫圖而改造句。

## 國語簡報施工前確認（GLOBAL_SKILL_RULE）

國語簡報的階段與集中審核依 `core/governance/chinese-visual-presentation-workflow.md`；施工授權、成語雙軌、既有核准沿用、批次與局部修正依 `core/governance/presentation-preconstruction-policy.md`。按當前工作載入適用章節，不複製另一套流程。

非課文頁的整頁圖文生成與局部修字依 Text Layer Construction Policy 2.1；不可僅因輸出是單張圖片就判定 MONOLITHIC_BACKGROUND_REGRESSION。

## 文體分析與理解插圖

規劃課文頁與寫景鏡頭時，必讀 `core/pedagogy/genre-comprehension-illustration-policy.md` 的適用段落。寫景依原文建立觀看路徑與遠近鏡頭，逐頁保留理解插圖計畫；按本階段工作執行，不提前生圖或增加確認關卡。
