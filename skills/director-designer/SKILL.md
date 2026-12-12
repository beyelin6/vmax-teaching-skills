---
name: director-designer
description: 將已核准的教材 DNA、Lesson Intent、Learning Profile 與 Teacher Intent 轉成 Director Map、Shot Map、觀看路徑、節奏與視覺敘事。當要在 Visual Grammar、Slide Architecture 或 Renderer 之前做導演與視覺敘事設計時使用。不直接產生圖片，也不改寫教材知識。
---

# Director Designer

版本：2.3.2

## 詳細規格與版型參考（按需載入）

規劃觀看路徑、角色關係、導演圖或分鏡，或核對欄位與範例前，先讀取 `references/director-and-shot-map-spec.md`。

## 目的

Director Designer 是 V-MAX 的導演技能。它把 Text DNA、Knowledge Network、Lesson Intent、Learning Profile 與 Teacher Intent 轉譯成可執行的 `Director Map` 與 `Shot Map`。

Director outputs are design recommendations or approved companion objects, not Source Master content. They must reference the locked Source Master and approved teaching selection versions, and must not lock a new role, style, wrapper, or page architecture without the required teacher confirmation.

完整規則以：

- `core/director/director-engine.md`
- `core/visual/visual-grammar.md`
- `core/visual/visual-sequence.md`
- `core/visual/style-recipe-families.md`
- `core/visual/scenario-wrapper-family-model.md`
- `core/visual/scenario-wrapper-language-arts-selector.md`
- `core/visual/scenario-wrapper-archaeology-index.md`
- `core/visual/lesson-visual-map.md`
- `core/character/character-registry.md`
- `core/character/scenario-character-bridge.md`

為準。

核心問題：

> 孩子應該怎麼一路看懂這一課？

而不是：

> 這一頁要畫什麼？

---

## 必讀輸入

- Text DNA：文體、段落功能、作者觀看／敘事順序
- Knowledge Network：字詞、句型、修辭、成語、概念關係
- Lesson Intent：本課學習目標
- Teacher Intent：教師指定焦點、節奏、保留／刪除項目
- Learning Profile：班級目前需要的支架程度
- Scenario Wrapper Registry / Family Model：若本課需要情境包裝
- Lesson Visual Map：判斷是否需要整課圖像理解地圖
- Character Registry：若本課需要引導角色或學習代理
- Bee Visual Language / Style Recipe：若已選定

選配：

- 既有課堂版本與 Patch
- Bee Quality Benchmark
- 公開課／平板 Classroom Variant

---

## 決策順序

1. 先判斷整課的理解旅程與真正轉折。
2. 依自然段／意義段形成 Learning Acts；`3–7` 只作常見軟參考，不是硬限制，不先算投影片頁數。
3. 每幕只設定一個主要 `act_goal`。
4. 為每幕決定 ENTER / NOTICE / DISCOVER / PAUSE / REVEAL / TRANSFER 等節奏動作。
5. 決定 Reveal Policy：open / guided / delayed / progressive / hold。
6. 判斷本課是否需要 `Scenario Wrapper`：若包裝不能改變學生的學習行動，只是變漂亮，預設 `OFF`；若需要，先選 Wrapper Family，再選 Variant；只向教師提出最多 1–3 個候選，包含「不包裝」方案。
7. 依已確認的文本需求與 Wrapper 決定 `Character Topology`，先定角色功能與關係，再查 Character Registry；不得從現成角色反推 Wrapper。
8. 從 Character Registry／課文人物／本課新角色／Fallback 中提出最多 1–3 個真正不同的卡司候選，並附 `why_fit / role / risk / recent_use`。
9. 依認知關係呼叫完整 Visual Grammar；不得從固定 Layout、Wrapper 或角色反推。
10. 判斷是否需要 Visual Sequence。
11. 判斷是否需要 `Lesson Visual Map`：模式為 `OPEN / CLOSE / BOTH / OFF`。它用來建立或收束整課理解，不得因為「每課都要一張心智圖」而固定生成；開課版不得提前揭露應由學生發現的主旨或答案。
12. 最後才生成 Shot Map、估算頁數，交給 Layout / Style / Renderer。

不得先從「喜歡哪種畫風」、「今天想玩哪個節目」、「哪個角色已經畫好了」或「NotebookLM 一次能做幾頁」反推課程。

---

## 三個尺度

### Lesson Arc
整課觀看與理解弧線。

### Act
一段完整的理解任務，不綁固定頁數。

### Shot
單頁／單畫面注意單位；每頁必須說得出學生多懂了什麼。

---

## Knowledge Chunk 原則

不得把「一個教材項目」機械地當成「一頁」。

一個 Chunk = 一個學生需要建立的認知關係。

- 形近字：同一比較關係優先同場。
- 多音字：讀音 × 語意 × 情境對照。
- 成語：先判斷是否需要事件序列；不一律漫畫化。
- 句型／修辭：先從原句發現，再命名。
- 主旨／結構：若需推論，先累積證據，再 Reveal。

---

## 角色規則

預設 `OFF`，只有角色能改變注意、理解、策略或情緒時才出場。

合法功能：HOST / NOTICE / COACH / INTERVIEW / TRANSITION / REFLECT / MISSION / OFF。

禁止每頁固定 guideTalk，禁止角色代替學生說出應自行發現的答案。

Scenario Wrapper 不得自動綁定固定角色；先決定這課需要什麼角色關係，再從 Character Registry 撈候選。

---

## Regression Gate

若出現任一情況，必須重排：
- 為平台批次限制改變課程弧線
- 所有段落使用相同頁型
- 過早揭露學生應自行發現的結論
- 角色高頻但沒有教學功能
- 整課沒有節奏差異
- 語文知識被抽離文本脈絡
- 新版理解路徑比舊版更碎
- 因為包裝很有趣而改變教材重點
- Wrapper 只是 UI 換皮，學生行動沒有改變
- 同一課同時存在多個互相競爭的節目世界
- 因角色現成或受歡迎，反向硬套 Wrapper
- 同一角色無理由連續多課高頻出場
- Lesson Visual Map 退化成固定樹狀心智圖
- 開課版 Visual Map 提前爆雷
- 為了塞內容而縮小字體或堆滿小卡

---

## Teacher Sovereignty

AI 可以推薦、補充、提醒；不能擅自改變教師的教學意圖。

教師明確指定的核心焦點、保留內容、課堂策略、角色、情境包裝、Lesson Visual Map 與評量需求，優先於 Director Engine 的自動建議。
