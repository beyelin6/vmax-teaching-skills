# 社會科 Phase 3 遷移及回滾

本版取代先前候選規則。Phase 2 來源包逐檔指紋見 social-source-sha256.txt。原包留在下載區，歷史 Gemini、ChatGPT 及 deprecated/social-candidate 僅作比對。依附件 current-chatgpt 兩模組與 Phase 2 裁決，保留同名入口，題庫腳本單一化。MV 正式版 PENDING_SOURCE，本機同名檔無版本對照，不替代。

|裁決|實作與核對|
|---|---|
|SOC-01、02、03|兩個社會技能，Bootstrap、Manifest、shared-platform-loading-policy、五家入口與 OS routing.social_plan。核准文字只表意圖，續作讀 RC1 證據。|
|SOC-04、05、06|social-studies-workflow、references/inquiry.md、21 頁及地圖歷史缺項測試。|
|SOC-07、08|依指定成品分流，答案隔離、單一題庫腳本。|
|SOC-09、10|slide-script.social 的 style_id、anchor_sha256，原生畫面及局修規則。|
|SOC-11|四份既有 schema 的選用 social 投影。python scripts/social_export.py tests/fixtures/social-trace.json 只查跨產物關係。|
|SOC-12|沿用原版 RC1 驗收與測試，不以 TRACE_ONLY 或人工勾選代替交付證據。|

試行先依外部驗收回條固定雙 SHA，在乾淨隔離 checkout 或同版 bundle 實讀，遠端未發布則標待驗，不回退 main。以舊課唯讀副本核對來源版本與既有教師決策，建立 knowledge_id、evidence_index 及逐項選用對照。逐件先跑既有完整 schema 及授權驗證，再取投影比對。fixture 為投影，非完整課程。verified_exemptions 僅由已查驗教師事件提供，依產品及知識 ID 索引。獨立非簡報成品只交接追蹤資料，不冒充投影片 manifest。衝突保留兩版。

Phase 4 核對現場能力與回條，Phase 5 實課跨模型讀圖驗收，Phase 6 另經批准才部署。回滾時停用隔離試行包，切回原課程和已驗證可靠性快照；保留所有事件、修稿及測試紀錄，不重設 main 或正式安裝。

## 可攜包差異

Claude 將測試參考頁合併為可定位章節，保留 workflow-hold 原路徑。Gemini 包省略來源指紋清單與兩份非執行範例（角色選用及狀態轉換），保留驗證器、規格及教學模組。可攜入口保留原有註冊名稱。試行機器缺乏圖像工具、Drive、音檔或授權時，不得宣稱製作、歸檔或對音已完成。部署回條至少記錄平台、實讀模式、雙版本、能力、缺件與實際讀取檔案。RC1 既有入口與本版分開使用。
