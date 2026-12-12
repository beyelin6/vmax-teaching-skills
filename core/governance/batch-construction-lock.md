# V-MAX Batch Construction Lock 1.6

本規格把「已確認的逐頁細節」變成批次施工時可驗證的輸入契約。目的不是再增加一份說明文件，而是讓批次 Renderer 沒有自行補頁、換版型、改文字或套用上一頁資料的空間。

## 1. 唯一允許的輸入鏈

```text
核准 PAGE_DETAIL_CONFIRMATION
→ page-detail sha256 與每頁 page_spec_sha256
→ BATCH_CONSTRUCTION_LOCK
→ Slide Script
→ 每頁 Render Request
→ 小批次 Renderer
→ 批次回讀與 drift check
```

批次製作不得只提供「一個風格 prompt」、一張代表頁或一個通用模板。每頁都必須回指同一份已核准的 `PAGE_DETAIL_CONFIRMATION`，並保留對應頁的 hash。

## 2. BATCH_CONSTRUCTION_LOCK

Slide Script 的頂層必須包含：

```yaml
batch_lock:
  status: LOCKED
  mode: EXACT_PAGE_DETAIL
  page_detail_confirmation_ref: "..."
  page_detail_confirmation_sha256: "..."
  style_selection_ref: "..."
  style_selection_sha256: "..."
  selected_style_id: "..."
  role_selection_ref: "..."
  role_selection_sha256: "..."
  pages:
    - slide_id: S001
      page_detail_page_id: S001
      page_spec_sha256: "..."
```

規則：

- `status` 不是 `LOCKED`、`mode` 不是 `EXACT_PAGE_DETAIL`，不得進入批次施工。
- `page_detail_confirmation_sha256` 必須等於實際讀取的 PAGE_DETAIL_CONFIRMATION 檔案 SHA-256；檔案任何修改都會使舊鎖失效。
- `style_selection_ref`、`style_selection_sha256` 與 `selected_style_id` 必須指向教師已確認的 Style Selection Profile；風格庫候選不能直接當成已選風格。
- `role_selection_ref` 與 `role_selection_sha256` 必須指向教師已確認的 Role Selection Profile；若 `character_origin: NEW_CHARACTER`，其 `registry_writeback.status` 必須為 `COMPLETE`，且 `registry_ref`、registry hash、DNA 與核准資產都必須存在。
- `pages` 必須與 Slide Script 的頁面一對一對應，數量、`slide_id`、`sequence` 與 `page_detail_page_id` 不得缺漏或重排。
- `page_spec_sha256` 是該頁 PAGE_DETAIL_CONFIRMATION page object 移除自身 `page_spec_sha256` 欄位後的 canonical JSON SHA-256。內容、圖片需求、角色錨點、排版、留白或禁止誤畫任一欄位改變，都必須重新產生 hash 並重新取得教師確認。
- Renderer 只能讀取鎖定欄位；缺欄位時標記失敗，不可套用平台預設、上一頁版型或 AI 自行推測。每頁必須帶入相同的 `style_core_id`，頁型變體只能使用已核准 Style Selection Profile 的 `page_variants`。
- 每頁還必須帶入 `style_variant_id`、`layout_id`、`layout_contract` 與 `layout_contract_sha256`；版型契約必須與 Style Selection Profile 的對應 `page_variant` 完全一致。只帶 `style_core_id` 不算版型已套用。

每個頁面的 Render Request 也必須帶入：

```yaml
page_detail_confirmation_sha256: "..."
page_detail_page_sha256: "..."
```

兩個值必須與批次鎖完全一致。Render Request 若只含 prompt、圖片路徑或模糊的 visual direction，視為不完整。

## 3. 批次前驗證

正式批次前，使用 Renderer 目錄中的 `skills/vmax-image-renderer/scripts/validate_batch_lock.py`：

```sh
python "skills/vmax-image-renderer/scripts/validate_batch_lock.py" \
  --slide-script "<Slide Script 絕對路徑>" \
  --page-detail "<PAGE_DETAIL_CONFIRMATION 絕對路徑>" \
  --style-selection "<Style Selection Profile 絕對路徑>" \
  --role-selection "<Role Selection Profile 絕對路徑>"
```

非零退出碼即 `BATCH_CONSTRUCTION_LOCK_FAIL`，不得生圖、不得進入 Render Request 的 `RENDER_READY`，也不得把結果混入交付包。

驗證器至少檢查：

1. PAGE_DETAIL_CONFIRMATION 狀態為 `approved`。
2. Style Selection Profile 狀態為 `CONFIRMED`，教師確認狀態為 `CONFIRMED`，且檔案 hash 與 `selected_style_id` 相符。
3. Role Selection Profile 狀態為 `CONFIRMED`；新角色已完成 Registry writeback，且 writeback hash 與實檔相符。
4. 頂層 batch lock 完整且 hash 與實檔相符。
5. 每頁 page hash、頁序、頁面 ID 與 Slide Script 完全對應。
6. 每頁的 `page_family`、來源回指、風格核心與角色錨點沒有被下游換掉。
7. 每個嵌入或外部 Render Request 都帶入相同的 page-detail hash 與 style core id。
8. 沒有未被 PAGE_DETAIL_CONFIRMATION 宣告的額外頁面。

## 4. 批次執行與停批

- 批次大小依 `core/governance/presentation-preconstruction-policy.md` 第 5 節：最多 8 頁，通常 4–8 頁；尾批、修正批或教師指定可少於 4 頁。開始每批前執行 `skills/vmax-image-renderer/scripts/validate_batch_size.py`，少於 4 頁須記錄批次類型與原因。
- 每批開始前先驗證鎖；每批結束後重新回讀產物與 `page_id`、頁序、畫布、文字層、角色、物件、版面與來源。
- 發現 `PAGE_DETAIL_SOURCE_CONFLICT`、`PAGE_DETAIL_HASH_MISMATCH`、`PAGE_ORDER_DRIFT`、`PAGE_FAMILY_DRIFT`、`LAYOUT_SPEC_DRIFT`、`CHARACTER_ANCHOR_MISSING`、`UNDECLARED_PAGE` 或任何內容自行補完，立即暫停受影響施工，依 `core/governance/continuous-batch-repair-policy.md` 分類及修復；修回既有核准規格並重驗通過後自動續做，需更改母稿或新決策才停等教師。
- patch 須指定受影響頁、修改欄位、前後 revision／資產 hash 與重新驗證結果；修回既有核准規格引用原核准，改變母稿才需新教師確認。不得在 Renderer 內直接修正並覆寫母檔。
- 代表頁通過不代表其他頁自動通過；每頁都必須有自己的 page hash 與產物 QA。

## 5. 禁止行為

- 用上一頁的 layout／prompt／角色資產填補本頁缺欄位。
- 因頁數、平台限制或圖片模型偏好而自行刪頁、加頁、重排或換成三欄卡片模板。
- 先生成圖片，再回頭修改例句、成語語意、學生可見文字或排版規格來配合圖片。
- 只檢查檔案存在或 schema 通過，就宣稱批次完成；仍需逐頁回讀與 `RENDER_VERIFIED`。

## 6. Failure code

`BATCH_CONSTRUCTION_LOCK_FAIL / STYLE_SELECTION_REQUIRED / STYLE_SELECTION_HASH_MISMATCH / STYLE_DRIFT / PAGE_DETAIL_HASH_MISMATCH / PAGE_SPEC_HASH_MISMATCH / PAGE_ORDER_DRIFT / PAGE_FAMILY_DRIFT / LAYOUT_SPEC_DRIFT / UNDECLARED_PAGE / RENDER_REQUEST_UNBOUND`

> 規格檔是人看的說明；batch lock 與驗證器才是批次能否開始的機械門檻。

## 國語簡報施工前確認（GLOBAL_SKILL_RULE）

國語簡報的階段與集中審核依 `core/governance/chinese-visual-presentation-workflow.md`；施工授權、成語雙軌、既有核准沿用、批次與局部修正依 `core/governance/presentation-preconstruction-policy.md`。按當前工作載入適用章節，不複製另一套流程。

## 連續執行與自動修復

批次續做、錯誤分類、重試上限與 checkpoint 依 `core/governance/continuous-batch-repair-policy.md`。全課授權後不因換批或可修復錯誤重問；修復不得改核准母稿或偽造驗證結果。實際工具／決策阻塞如實保存續作點。
