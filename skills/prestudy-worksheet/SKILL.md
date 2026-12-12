---
name: prestudy-worksheet
description: 將教材鎖定主檔或已確認的預習題目製成國小國語課前預習學習單規格（A4 橫式）。當教師要預習單、課前任務，或要產生預習單的視覺渲染輸入時使用。
---

# V-MAX Pre-study Worksheet Skill

版本：1.6.2

## 詳細規格與版型參考（按需載入）

核對教材來源、選擇預習內容、設計題型或配置版面，或核對欄位與範例前，先讀取 `references/layout-and-field-spec.md`。

## 目的

本技能定義 V-MAX 國語課前預習單的內容選擇、版面骨架與輸出規格。

核心定位：

> 預習單不是縮小版講義，也不是小考；它是一張 A4 橫式的「課前探索單」，讓學生先看見本課的重要語文線索、進入文本、留下可供課堂再利用的理解痕跡，並可在學後作為複習材料。

## 必讀與前置閘門

由國語簡報分支製作時依 `core/governance/chinese-visual-presentation-workflow.md`「預習單與短文單」節：課程內容已核准且教師已要求該產物，即可讀共享課程主檔／LKB 做本任務 Coverage Diff；不等待簡報逐頁稿、角色圖或代表頁。整份產物集中審核，引用 source_artifact_refs 並保存分支 resume_stage；不覆寫簡報進度。必要的課程調整尚未核准時，只等待依賴該變更的題目。

1. 先執行 `core/governance/lesson-master-preflight.md`。
2. 依 `core/governance/task-knowledge-requirement-registry.md` 的 Pre-study Worksheet 最低需求執行 Coverage Diff。
3. 只有 `LKB_SUFFICIENT_FOR_TASK` 才進入內容選擇；`LKB_ENRICHMENT_REQUIRED` 時先建立並核准 LKB Patch。
4. 讀取 `references/worksheet-production-rules.md` 的雙版本、印刷安全與線性校對細則。
5. 需要實際 PNG／PDF 時使用 `skills/vmax-image-renderer/SKILL.md`，並遵守 `skills/vmax-typography-bridge/SKILL.md`。

沒有核准母檔、必要知識缺漏或 Patch 尚未核准時，不得直接憑上傳附件或聊天記憶製作預習單。

---

## A. 預設版型

- 尺寸：A4 橫式。
- 風格：圖像化、任務式、清楚分區；可愛但不幼稚。
- 主體：白／米白書寫底，手繪框線、少量主題插圖、明確編號。
- 文字：適合三、四年級列印閱讀，不以縮小字塞滿版面。
- **學生可見、需要閱讀或作答的任何文字，列印於 A4、100% 尺寸時不得小於 12 pt。**
- 建議層級：正文／題幹 12–14 pt 以上；區塊標題 14–18 pt 以上；主標題 20 pt 以上。可依版面放大，不得為塞內容而低於最低值。
- 班級／座號／姓名、勾選項、Bonus 標籤、提示語、圖說等只要需要學生辨讀，也受 12 pt 下限約束。
- 純裝飾符號、不承載閱讀資訊的圖形不受字級規範。
- 角色：只在提示、鼓勵或任務入口出現，不搶學生書寫區。
- 裝飾：依本課主題替換，不能遮線、壓縮書寫空間或變成純裝飾海報。

### A1. 字級不足時的處理順序

若內容放不下，依序：

`刪除低價值內容 → 縮短題幹／提示 → 重組區塊 → 增加頁數（若教師允許）`

**不得以縮小到 12 pt 以下解決版面問題。**

若輸出為圖片或 PDF，需以 A4 實際列印尺寸檢查等效字級；不得因整張縮圖、畫布縮放或輸出 DPI 造成實際閱讀尺寸低於 12 pt。

---

## D. 預習單的雙用途

每一題都應至少服務其中一項：

- 課前降低進入文本的認知負荷
- 課中可被教師拿來追問／比較
- 學後可作考前複習線索

若題目只能當一次性作業、沒有教學連接價值，AI 應降低優先。

---

## E. 題目設計原則

1. 學生可見區不放答案。
2. 題目語言使用繁體中文，三、四年級可理解。
3. 不以「全部填滿」為目標，避免密集抄寫。
4. 每個區塊只放一個主要認知任務。
5. 寫答案的線、框、格必須夠大。
6. 課文理解題要能回到文本，不做無來源的泛問。
7. 預習不提前揭露應留給課堂發現的核心結論。
8. 教師答案／判準留在教師版或交付備註，不進學生版。
9. **任何學生需要讀的文字不得低於 12 pt；內容過多時刪減或重排，不縮字。**

---

## G. 圖像與角色

- 插圖只服務理解、情境與版面導航。
- 小圖可放在區塊角落、標題旁、頁緣。
- 不生成大量無關吉祥物貼圖。
- 本課角色若啟用，可用一句短提示引導，例如「從課文找線索」。
- 角色不得替學生說出答案。
- 角色對話只要是學生要閱讀的內容，同樣不得低於 12 pt。

---

## J. Quality Gate

以下任一情況 FAIL：

- 做成縮小版講義或考卷。
- **任何學生需閱讀文字在 A4 100% 列印時低於 12 pt。**
- 為塞內容縮小字體而不是刪減／重排。
- 格子太多、沒有足夠書寫空間。
- 所有生字平均塞進預習單。
- 形近字／多音字沒有依 STEP 2.5 的教師確認範圍。
- 同冊重複內容未檢查。
- 閱讀題脫離課文或提前揭露核心答案。
- 裝飾／角色占掉學生操作區。
- 學生版出現答案。
- 注音欄過長、造詞線不足二至三個國字，或兩者近似等長。
- 課次未補零、合併 PDF 課次範圍錯誤，或不同用途檔案互相覆蓋。
- PNG 無法完整解碼，或分享版重新渲染後文字模糊。
- 未通過母檔 Coverage Diff、使用未核准 Patch，或沒有 `RENDER_VERIFIED` 實際圖片。

分類：`PRESTUDY_LAYOUT_FAIL / PRESTUDY_OVERLOAD / PRESTUDY_SCOPE_DRIFT / PRESTUDY_ANSWER_LEAK / WORKSHEET_FONT_TOO_SMALL / ZHUYIN_WORD_SPACE_FAIL / WORKSHEET_FILENAME_FAIL / WORKSHEET_EXPORT_QUALITY_FAIL / LKB_COVERAGE_INSUFFICIENT / RENDER_UNVERIFIED`

---

## 核心金句

> 預習單是孩子進課文前的一張探索地圖，不是老師把整課先講完。

> 先看線索、留下痕跡；上課再把理解長出來。

> A4 學習單寧可少放一點，也不要把孩子要讀的字縮到 12 pt 以下。
## Final Production Contract v1.5

The worksheet renderer must apply these confirmed production decisions:

- Support two output profiles: `STANDARD` for stable restrained production and `FREE_HAND` for lesson-specific hand-drawn variation. Both share the same content, reading order, minimum type size, and writing-space requirements.
- Use adaptive composition. Do not force a full-width title bar, centered title, or 50/50 page split. A compact left-weighted title and unequal columns are valid when they improve page balance.
- Short compatible sections may be placed side by side, such as `轉轉多音字` and `課文身分證`; longer sections may stack according to measured content bounds.
- Shape-near characters are grouped units. Each group uses one shared frame, each character appears exactly once, and no duplicate group heading is printed above the rows. Two-character and three-character groups may use different internal layouts.
- Complete text layout before adding illustrations. Illustrations are optional, must be supported by the approved lesson source and visual DNA, and should occupy safe visual whitespace beside or between content blocks. They must never cover or compress writing areas, answer lines, phonetic fields, word-making fields, or student-information fields.
- Do not require one illustration per question. Repeated characters or generic decorative pictures are prohibited unless the approved lesson setting explicitly calls for continuity.
- AI image generation may be used for hand-drawn frames and lesson illustrations, but all student-facing Chinese text, phonetic notation, prompts, labels, and writing lines must be rendered or corrected as native text overlays. A single wrong character must be repaired locally without regenerating the whole page.
- A page is not deliverable until the final PNG and PDF pass A4 100% inspection for text accuracy, layout collision, safe margins, writing-space preservation, and illustration provenance.
