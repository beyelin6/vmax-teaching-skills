# 社會科共用工作流 2027.3

只在 subject=social 時按需載入。每次記錄 intent、source_state、approvals、lesson_id、兩庫完整 SHA、載入檔與能力。沿用 teacher-intent-lock、continuation-state-gate、batch-construction-lock、continuous-batch-repair-policy 和 cloud-checkpoint-policy。來源或版本衝突先停在受影響項。短句確認只對已呈現的同版本審核包有效，不能擴張批次、媒介或上傳權限。

## 三次集中確認
1. S1 COURSE_REVIEW。新課、未核准 PPT 作來源。按正文、圖片、圖說、地圖、圖表、任務逐項登錄 evidence_index，對照原頁逐項勾稽。課本核心與核實延伸分軌，待驗不可出版。汐止、北北基只在切題且有可追溯來源時使用。一次確認完整知識及重點。
2. S2 DESIGN_REVIEW。整合目標、情境、結構圖、探究模式、鷹架、角色、內容分組、逐頁文字及畫面。沿用 skills/role-recommender 和 skills/style-recommender，既有角色不變，新角色待確認。style_id 穩定綁定核准參照圖版本與雜湊，允許功能圖解混搭。詳細模式才讀 vmax-social-teaching/references/inquiry.md，依序選焦點與圖、情境與模式、角色與鷹架，不重複集中確認。保留選用紀錄 ID。
3. S3 REPRESENTATIVE_REVIEW。核准逐頁稿或有核准證據的 PPT 直接接續。教師明確授權直接轉圖可鎖定指定 PPT 版本和範圍試作，不追認來源為核准稿。依需要取常規頁、最難地圖或圖解、提問母頁與對應解答子頁。實讀後確認代表頁、批次頁 ID、產品和版本。
4. S4 BATCH。只施工已核准範圍，逐頁檢查、指定頁局修、複驗。沿用 skills/vmax-image-renderer，改媒介另取授權。無生圖只交可用稿並列缺口，無 Drive 保存本地 checkpoint。上傳依 skills/google-drive-lesson-archive 與當次授權。既有版型依有效核准直接接續。

## 共用資料與成品
依 core/schemas/vmax 四個既有物件的 social 欄位與 scripts/social_export.py 驗證。知識 ID 跨頁、學習單題、歌詞行與鏡頭穩定。先對原件核實盤點，未涵蓋必須有逐項教師豁免。逐頁稿單向派生。學習單、歌曲可從同一選用版平行分支，不強迫建立簡報。只交指定品，整套圖片簡報交逐頁 PNG 和清晰 PDF，另選 NotebookLM、Canva、Slides、PPTX 或題庫。學生材料與教師提示、答案分檔，核對原題 ID 和解答，檢查圖面、選項、註記及檔名均不暗示答案。

MV 正式移植 PENDING_SOURCE。只交接已核准歌詞及版本、音檔版本、00_Cover、D 無字動態底圖、S 核准靜態標籤、逐句教學功能、鏡頭運動、提示詞、素材 ID、重用標記、後製字幕起訖。避免真實學生面孔。無實際音軌核對證據一律 ESTIMATED。不得由範例推定 SYNC_VERIFIED。

## 視覺驗收
沿用 RC1 QUALITY-RUBRIC、VISUAL-QA 的 G1–G7、雙欄原權重及交付證據。社會另列知識覆蓋、地圖／史料、圖解語意、原生畫面、在地查證的首稿、修後證據及缺陷，不抵銷原門檻。每頁實讀臺灣繁中、數字單位、標籤、角色、字級、密度、頁序、投影可讀及美感，OCR 僅初篩。依需要分頁。以原生圖像自由構圖解釋因果與關係，裝飾不得搶重點。PPT 截圖、固定卡片堆字、僅換背景均退回重構。不得宣稱 PNG 可分層。
地圖逐項核對地名、方向、相對位置、比例、圖例、來源，圖表核對資料、單位與軸線。示意明標。歷史核對年代、地點、族群、物件與史料，區分史料與創作。
