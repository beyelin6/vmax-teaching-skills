# Director Designer — Scenario Wrapper、Visual Map 與欄位詳細規格

## Scenario Wrapper｜情境包裝規則

### 定位
Scenario Wrapper 回答：
> 孩子今天要用什麼身分、進入哪一個學習世界，才能更自然地完成這一課的理解任務？

它不等於 Style Recipe，也不等於 Character。

```text
Text DNA / Teacher Intent
→ Learning Task / Director Intent
→ Scenario Wrapper（可 OFF）
→ Character Topology
→ Character Registry Retrieval
→ Visual Grammar
→ Style Recipe
→ Renderer
```

### 選擇原則
1. 文體只是訊號之一，不採「某文體固定某包裝」。
2. 優先看學生真正要做的認知行動：觀察、推論、比較、取景、報導、整理、說服、創作等。
3. 先選 Family，再選 Variant。
4. 新想法若只是既有教學世界的主題變形，新增 Variant，不新增 Family。
5. 同一 Family 可跨課重用；同一 Variant 與同一角色連續出現時提高 recent-use penalty。
6. 主包裝可搭一個局部 accent，但不得每個 Act 換一套世界。
7. 包裝不得改寫教材事實、作者語氣或 Teacher Intent。

### 國語課常用母型
- `WF-01 LIVE_REPORTING`：現場報導／特派記者
- `WF-02 INVESTIGATION`：偵探／調查
- `WF-03 QUEST`：冒險／任務
- `WF-04 STORY_SERIAL`：故事／說書／連載
- `WF-05 FILM_PRODUCTION`：導演／影像製作
- `WF-06 FIELD_EXPLORATION`：探索／野外觀察
- `WF-07 CURATION`：博物館／展覽／策展
- `WF-08 ANALYSIS_LAB`：研究室／專家分析
- `WF-09 EDITORIAL`：編輯部／媒體製作
- `WF-10 SHOW_HOSTING`：節目／主持／直播
- `WF-11 ARGUMENT_PITCH`：提案／辯論／宣言
- `WF-12 QUIET_STUDY`：陪伴閱讀／私人學習空間

其中：
- 運動播報中心 = `WF-01` 的運動變體，不是獨立母型。
- 大導演拍片現場 = `WF-05` 的高價值變體。
- 美食節目製作室 = `WF-10` 的生活／五感變體。
- 偵探辦案所 = `WF-02` 的高價值變體。

---
## Scenario Wrapper × Character｜情境與角色橋接

核心原則：
> 情境先決定「需要什麼角色功能」，角色庫再回答「誰最適合來演」。

Wrapper 不綁固定角色，角色也不綁固定 Wrapper。

選角順序：
1. 先判斷是否需要角色；若不需要，`NO_GUIDE / OFF` 合法。
2. 先決定 Character Topology，不先決定角色名字。
3. 再根據 Wrapper Variant 找角色功能需求。
4. 候選來源依序：課文人物 → 高匹配 Registry 角色 → 本課新角色 → FALLBACK_GUIDE。
5. Bee 老師屬 `FALLBACK_GUIDE`，只有缺乏更自然方案且教師型引導確有價值時才進候選。
6. 角色最近使用懲罰高於 Family；同一角色連續出現需有充分理由。
7. 不允許「同一角色換衣服」冒充多個候選。

---
## Lesson Visual Map｜圖像式課文心智圖

### 定位
Lesson Visual Map 是整課層級的圖像理解地圖，用一張主要視覺與少量關鍵文字，幫學生快速建立或回收「這課在教什麼、怎麼走、重點如何彼此相連」。

它不是第 15 種 Visual Grammar，也不是固定樹狀心智圖。

### 模式
- `OPEN`：開課版，建立全貌與觀看路徑，不爆雷。
- `CLOSE`：收束版，整理主旨、結構、語文焦點與遷移。
- `BOTH`：兩者皆有，但功能與資訊密度必須不同。
- `OFF`：本課不需要。

### 生成原則
1. 先問整課是否存在值得「一眼掌握」的結構、旅程、意象、事件、關係或觀點。
2. 圖像先行，文字只放關鍵詞與必要標籤。
3. 不得把完整生字、成語、題目、答案全部塞入同一張圖。
4. 不同文體使用不同結構：童詩可用意象旅程；記敘文可用事件／情緒路徑；寫景文可用視點移動；說明文可用整體—部分或分類；說理文可用觀點—證據結構。
5. 開課版不得提前公布學生應透過課文推論出的主旨、人物特質或答案。
6. 收束版可加入已學過的主旨、語文焦點與遷移，但仍維持「一眼能回想」而非縮小版講義。
7. 若拿掉圖像只剩資訊卡堆疊，代表設計失敗。

### Director Map 欄位
```yaml
lesson_visual_map:
  mode: OPEN | CLOSE | BOTH | OFF
  purpose:
  cognitive_structure:
  primary_visual_grammar:
  supporting_visual_grammars: []
  key_text_labels: []
  protected_unknowns: []
  renderer_must_preserve: []
```

---
## Director Map 必備欄位

```yaml
director_map:
  lesson_id:
  central_learning_journey:
  opening_hook:
  final_takeaway:

  scenario_wrapper:
    status: OFF | SUGGESTED | TEACHER_SELECTED | REUSABLE_CONFIRMED
    family:
    variant:
    rationale:

  character_cast:
    topology:
    selected_characters: []
    rationale:
    reveal_strategy:

  lesson_visual_map:
    mode: OPEN | CLOSE | BOTH | OFF
    purpose:
    cognitive_structure:
    primary_visual_grammar:
    supporting_visual_grammars: []
    key_text_labels: []
    protected_unknowns: []

  acts:
    - act_id:
      title:
      act_goal:
      text_evidence: []
      entry_mode:
      primary_pacing:
      reveal_policy:
      primary_visual_grammar:
      secondary_visual_grammar: []
      sequence_mode:
      guide_role:
      emotional_target:
      closure:
      handoff:

  rhythm_curve: []
  protected_moments: []
  do_not_do: []
```

---
## Shot Map 必備欄位

```yaml
shot:
  id:
  act_id:
  function:
  learning_gain:
  first_focus:
  attention_path: []
  text_evidence:
  reveal_policy:
  pacing:
  visual_grammar:
    primary:
    secondary: []
  sequence:
    mode:
    panel_count:
  character:
    id:
    role:
    purpose:
    presence: OFF | KEY_MOMENT | ACTIVE
  scenario_wrapper_use:
    mode: OFF | WORLD | ACCENT
    purpose:
  layout_intent:
  renderer_must_preserve: []
```

---
## 文體提示

### 童詩
保留節奏、意象與留白；優先感官進場、意象變形、重複節奏、內在情緒、語言工具與仿作。Lesson Visual Map 可優先使用意象旅程、雙軌結構、重複節奏或情緒路徑，不得硬拆逐段摘要。

### 故事／記敘文
保留因果、轉折、高潮與資訊揭露順序。Lesson Visual Map 可使用事件路徑、人物關係或情緒轉變；開課版不得暴露高潮與結局。

### 寫景文
保留遠近、上下、移步換景、時間推移等觀看路徑。Lesson Visual Map 優先使用視點／路線／景深結構。

### 說明文
先建結構模型，再進細節；Lesson Visual Map 可使用整體—部分、分類、流程或系統關係。

### 人物文
從行動／語言／事件證據推論人物特質，不先公布標籤。收束版才可將特質與證據整合成圖。

### 議論／說理
優先以觀點—理由—證據呈現；開課版只呈現問題與論證路徑，不提前宣布結論。

### 古文／文化文本
可使用展卷、時空、人物／事件關係或文化脈絡型 Visual Map。

---
