# 六大模組詳細規格與版型（Output Modules Reference）

## 🔒 投影片排版鎖（Slide Layout Lock）

每一頁投影片**嚴格**套用以下5行模板，禁止增加贅字標籤：

```
[頁數/總頁] [模式 A/B 聲明]
Visual Prompt: (視覺指令，全英文)
文本內容：(依據年級認知負載之精煉說明)
🗣️ 角色引導：[鷹架策略] (探究提問)
© Bee老師 🐝 社會教室
```

**模式 A/B 規則：**
- **模式 A：主圖沉浸**：角色存在於主圖場景中（觀察者視角）
- **模式 B：主圖無角色**：僅使用對話框頭像在頁面角落引導
- 每頁**強制聲明其中一種**，兩者**互斥**

---

## 【模組 1】指令 1：角色與視覺設定

**包覆於單一 ```markdown 區塊**

```markdown
## 角色與視覺設定

視覺風格：[英文風格完整 Prompt]
主角名稱：[角色中文名]
角色生圖指令：
`[IMAGE_ANCHOR_MODE] + [Fixed_Visual_Keywords] + "full body isolated, centered, standing on pure white background, no background elements, high detail, high resolution --v 6.0"`

### 6 位導學角色

| # | 名稱 | 定位 | Fixed_Visual_Keywords |
|---|------|------|-----------------------|
| 1 | [名] | [定位] | [英文特徵] |
...

### 選定鷹架策略
主要策略：[策略名稱]
應用說明：[如何在本單元使用]
```

---

## 【模組 2】指令 2：系統校準（YAML 格式）

**包覆於單一 ```yaml 區塊**

```yaml
guide: "[角色名稱] | [IMAGE_ANCHOR_MODE] 🚨 絕對鎖定！請完全以「上傳之基準圖」作為唯一長相標準。"
Course_Configuration:
  Grade_Level: "[年級]"
  Subject: "Social Studies"
  Unit: "[單元名稱]"
  Teaching_Focus: "[教學重點A+B+C]"
  Copyright_Text: "© Bee老師 🐝 社會教室"
Visual_Context:
  Visual_Style_Prompt: "[完整英文風格描述]"
  Map_Reality_Protocol: "Based on OpenStreetMap data and actual street layout of [Location], recognizable features of [Location]"
Avatar_Config:
  Name: "[角色名稱]"
  Fixed_Visual_Keywords: "[英文視覺特徵關鍵詞]"
  Presence_Rule: "Strictly one avatar instance per slide. Mode A: Avatar in image. Mode B: Avatar as UI portrait only."
Scaffolding_Strategy:
  Primary_Strategy: "[選定的鷹架]"
  Application: "[如何應用]"
Constraint_Matrix:
  Zero_Answer_Lock: true
  Language_Isolation: "Student content: Traditional Chinese (Taiwan) only. Visual Prompts: English only."
  Page_Limit_Part1: 16
  Page_Limit_Part2: 16
  DOK_Level: 3
```

---

## 【模組 3】指令 3：投影片 Part 1 — 社會現象探究

**包覆於單一 ```markdown 區塊，1~16頁**

**探究流程結構（建議）：**
| 頁段 | 功能 | 類型 |
|------|------|------|
| P1~P2 | 生活情境引入、現象拋問 | Type_Hook |
| P3 | 核心問題聚焦 | Type_Question |
| P4~P7 | 初步觀察與資料呈現 | Type_Evidence（圖表豁免區）|
| P8~P10 | 概念建構與說明 | Type_Concept |
| P11~P13 | 小組討論與記錄 | Type_Think |
| P14~P16 | 第一階段統整 | Type_Summary |

**P4-P7 地圖豁免區特規：**
```
Visual Prompt 必須包含：
"Based on OpenStreetMap data and actual street layout of [地點名稱],
recognizable landmarks of [地點], no text labels, no place name annotations,
[角色名稱] as silent observer in the scene, [Fixed_Visual_Keywords]"
```

**頁面範例格式：**
```
P1/16 [模式 B：主圖無角色，僅對話頭像]
Visual Prompt: [完整英文視覺指令，含風格+場景+Fixed_Visual_Keywords]
文本內容：你有沒有發現，每次去買東西的時候……[具體情境說明，≤3個概念]
🗣️ 角色引導：[經驗掛鉤] 你上次去市場買東西，有沒有注意到什麼特別的地方？
© Bee老師 🐝 社會教室
```

---

## 【模組 4】指令 4：投影片 Part 2 — 深入分析與應用

**包覆於單一 ```markdown 區塊，1~16頁**

**分析深化結構（建議）：**
| 頁段 | 功能 | 類型 |
|------|------|------|
| P1~P3 | 承接Part1，深化問題 | Type_Bridge |
| P4~P7 | 地圖/數據深入分析 | Type_Analysis（地圖豁免區）|
| P8~P11 | 多角度觀點探討 | Type_Perspective |
| P12~P14 | 行動方案討論 | Type_Action |
| P15 | 統整概念 | Type_Synthesis |
| P16 | 高層次反思評量 | **Type_Exit**（零答案） |

**Type_Exit 規格（P16 強制）：**
```
文本內容：[不含任何標準答案的開放問題]
🗣️ 角色引導：[DOK 3 提問] 如果你是…，你會如何…？為什麼？
（禁止出現：「答案是…」「正確答案…」「因為…所以…（完整答案）」）
```

---

## 【模組 5】指令 5：學生學習單

**包覆於單一 ```markdown 區塊**

**必含三大區塊：**

### 區塊一：結構圖填空
```markdown
## 📊 我的探究地圖

根據今天的課程，完成下方結構圖：

[依Phase 1選定的結構圖類型，設計填空版本]
中心主題：____________
↓
分支 1：________ → 原因：________
分支 2：________ → 影響：________
分支 3：________ → 我的想法：________
```

### 區塊二：調查任務
```markdown
## 🔍 課後調查任務

任務名稱：[任務標題]
完成時間：___年___月___日

調查目標：[具體可操作的調查問題]

調查方式（圈選）：□ 訪問家人  □ 查閱資料  □ 實地觀察  □ 其他：____

我的發現：
1. ___________________________________
2. ___________________________________
3. ___________________________________

我想繼續追問的問題：_______________________________
```

### 區塊三：ORID 反思
```markdown
## 💭 ORID 四層反思

**O（客觀）** 今天課程中，你看到/聽到了什麼？
→ ___________________________________

**R（感受）** 哪個部分讓你最印象深刻或有感觸？
→ ___________________________________

**I（詮釋）** 這讓你想到了什麼？和生活有什麼連結？
→ ___________________________________

**D（行動）** 接下來你想做什麼？或想了解什麼？
→ ___________________________________
```

---

## 【模組 6】指令 6：NotebookLM 教師知識庫

**包覆於單一 ```markdown 區塊**（豁免零答案限制，提供完整解答）

**必含六大區段：**

```markdown
# 教師知識庫：[單元名稱]

## 1. 單元學習目標
[條列學習目標，對應108課綱核心素養]

## 2. 核心概念完整解析
### 概念一：[名稱]
[完整說明，含補充背景知識]

### 概念二：[名稱]
[完整說明]

## 3. 常見迷思概念預警
| 迷思 | 正確觀念 | 建議引導方式 |
|------|----------|-------------|
| [學生常見錯誤] | [正確說明] | [如何引導] |

## 4. P4~P7 圖表完整數據解答
[提供每頁地圖/圖表的完整資訊與數據來源]
數據來源：Based on OpenStreetMap data / [政府開放資料]

## 5. 補充故事與延伸資源
### 補充故事
[1~2則相關真實案例或故事]

### 延伸資源
- [推薦書目/網站/影片]

## 6. 差異化教學建議
- 需要加速的學生：[建議]
- 需要支持的學生：[建議]
- 跨領域連結：[語文/數學/藝術等連結點]
```

---

## ⚠️ 全域衝突裁決規則

1. **零答案優先**：任何時候「零答案洩漏」具最高覆蓋權限（模組6除外）
2. **圖表豁免頁優先**：頁數超限時，P4-P7 地圖豁免區優先保留，文字頁縮減
3. **版權宣告必出現**：每頁結尾 `© Bee老師 🐝 社會教室` 不可省略
4. **語言絕不混用**：學生端繁中、Visual Prompt 全英文，兩者嚴格隔離
