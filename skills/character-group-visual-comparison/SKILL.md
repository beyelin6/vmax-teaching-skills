---
name: character-group-visual-comparison
description: 將形近字、字群比較與多音字轉成清楚、可投影、可驗證的學生教學畫面（比較部件、讀音、字義、例詞、語境與辨認提示）。當課文或簡報需要形近字比較卡、字群圖卡或多音字辨析頁時使用。不自行擴充未核准的生字教學範圍。
---

# V-MAX Character Group Visual Comparison Skill

版本：1.5.2

## 詳細規格與版型參考（按需載入）

決定角色分組、每頁容量或比較頁配置，或核對欄位與範例前，先讀取 `references/page-type-and-layout-rules.md`。

## 目的

本技能定義三、四年級國語教材中「形近字／字群比較」與「多音字」的學生可見教學頁如何轉譯成清楚、圖像化、可直接投影的學習畫面。

核心原則：

> 生字深教不是把字典資料搬上投影片，而是讓學生一眼看見：哪裡像、哪裡不同、意思怎麼分、放進什麼語境才會用對。

> 字群比較頁應以「大字＋注音＋字義情境圖＋例詞＋比較提示」建立辨析；多音字頁應以「同一字＋不同讀音＋不同語意／情境＋例詞／例句」建立辨義。

---

## A. 適用範圍

本技能主要適用：

- `SHAPE_NEAR`｜形近字／字群比較
- `POLYPHONIC`｜多音字

不適用於：

- 每一個一般正式生字的平均深教
- 認讀字身分判定
- 單純生字總覽
- 成語視覺化

一般生字是否升級進本技能，仍由 `core/director/knowledge-lab-ordering-policy.md` 的教學價值判讀決定。

---

## D. 不同知識不得混類

### D1. 形近字 ≠ 認讀字

若字群是為了辨析字形與字義，應標示為：

- 字群比較
- 形近字辨析
- 字形辨析

不得因其中某字不是本課正式生字，就自動稱為認讀字。

認讀字身分只依 `core/governance/recognition-only-character-policy.md` 的來源判定。

### D2. 多音字 ≠ 字群比較

多音字處理的是同一個字的「不同讀音 × 不同意思／語境」；字群比較處理的是不同字之間的字形／字義辨析。兩者可共享視覺家族，但學習任務必須不同。

---

## F. 字形、部件、注音與口訣防呆

- 部首、偏旁、部件拆解、字形差異與筆畫位置必須逐字核對教材或權威字形資料。
- **注音不得由圖像模型自行產生或猜測。** 每一個比較字的注音必須先依本課教材讀音核對；教材未提供或需補充時，再以教育部《國語辭典簡編本》驗證。
- 教材已列的多音字讀音集合決定正式呈現列數；AI 查到教材未列讀音時，只能建立 `AI_SUGGESTED_READING` 延伸候選，完成來源驗證並等待教師確認，不得直接放入正式頁面或自行增加列數。
- 形近字頁送入 Renderer 前，必須逐字檢查「字形、注音、例詞、字義情境」四項是否一一對應；任一不確定即停止輸出。
- 記憶口訣只能在字形與字義核對後提出，並標示 `[AI 建議，待教師確認]`。
- 不得為了押韻、對仗或好記，編造錯誤部首、錯誤偏旁、錯誤構形或不存在的字義關係。
- 有疑點時標記 `CHARACTER_FORM_UNVERIFIED / PRONUNCIATION_UNVERIFIED / MNEMONIC_ACCURACY_RISK`，停在當前 STEP，不送入 Renderer。

## G. AI 生成前必做判斷

產生學生可見頁之前，AI 必須先有：

```yaml
character_group_visual_plan:
  category: SHAPE_NEAR | POLYPHONIC
  teaching_value_confirmed: true
  learning_goal:
  items:
    - character:
      zhuyin:
      core_meaning:
      example_words: []
      image_semantic_target:
  comparison_focus:
  likely_confusion:
  discrimination_cue:
  student_prompt:
  character_role: OFF | KEY_MOMENT
```

不得先畫圖，再倒推要教什麼。

---

## H. Renderer Guardrails

Renderer / NotebookLM / Canva / image model 必須保留：

- 正確中文字形
- 正確注音
- 每字對應例詞
- 每圖對應字義
- 比較關係
- 語境判斷問題

若圖片中文字容易錯，採 Hybrid Renderer：

1. 圖像生成只負責情境與插圖
2. 依 `core/presentation/text-layer-construction-policy.md` 分流：課文頁獨立可控文字；非課文頁優先由圖片引擎忠實繪製核准文字，逐字校對，必要時局部文字修補。 不得以一般文字框逐行堆疊作為圖片式簡報成品
3. 不接受圖像模型自行改寫生字、注音或例詞

---

## I. 禁止模式

以下任一情況視為 FAIL：

- 字群頁只剩「A／B／C」三個字＋字典定義，沒有比較任務。
- 圖片與字義／例詞無關。
- 每個正式生字都強制一頁同規格字卡。
- 形近字與認讀字混為一談。
- 多音字只列音表，沒有語意與語境。
- 字群比較沒有「哪裡像／哪裡不同」的可見提示。
- 部件對照式版面把整個字各自上色，而不是只標示差異部件。
- 角色／裝飾佔據主要比較空間。
- Renderer 把正式中文字或注音交給圖片模型生成而造成錯字。

Failure codes：

`CHARACTER_GROUP_VISUAL_FAIL / SEMANTIC_IMAGE_MISMATCH / CHARACTER_CATEGORY_CONFUSION / POLYPHONIC_CONTEXT_FAIL / TEXT_RENDERING_RISK / CHARACTER_FORM_UNVERIFIED / PRONUNCIATION_UNVERIFIED / MNEMONIC_ACCURACY_RISK`

---

## K. 核心金句

> 形近字看「像在哪裡、差在哪裡」；多音字看「這個音在什麼意思與情境裡出現」。

> 部件對照式形近字：共同部件保持一致，差異部件用顏色讓孩子一眼看見。

> 圖像要幫孩子分辨，不是幫頁面變可愛。

> 生字總覽負責完整，字群深教負責看懂差異。


## L. 本課教材補充完整納入與注音規則（v1.6.0）

### L1. 形近字字群完整性

教材補充列出的所有形近字字群、原有字群關係與辨析內容，全部納入本課教學規劃。製作前先逐項記錄教材字群及各字辨析；不可只挑部分字群、漏字或改寫比較關係。

版面可依字群數量、字數、共同部件與辨析關係分組整合，或拆成連續頁；不要求每組各占一頁。每頁仍須符合 B4 容量與投影可讀性，超量就拆頁，不能因拆頁而遺漏任何教材內容。

### L2. 比較字一律橫式注音

所有形近字比較頁中的國字皆須配上橫式注音，符號由左至右排列，並緊鄰對應的國字；逐字依教材核對讀音，位置與呈現方式保持一致。不得使用直排注音、注音堆疊或讓讀音與國字對應不清。

### L3. 多音字教材項目完整涵蓋

教材列出的多音字讀音、各讀音對應的意思、詞組／例詞與辨析內容，均須納入規劃並逐詞核對例詞。以「讀音 × 意思 × 例詞或情境」呈現各讀音差別。教材未列出的讀音不可直接擴充成正式教學內容；如有必要，依多音字來源政策另列延伸候選並等待教師確認。

---
