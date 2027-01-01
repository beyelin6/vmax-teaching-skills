# 共用平台入口與重新載入契約

社會科試行優先分流：核對兩庫固定 SHA，依 subject、intent、source_state、approvals 讀 core/governance/social-studies-workflow.md。新課進 vmax-social-teaching，核准逐頁稿、PPT 接續或局修進 vmax-social-slides。兩者共用同一工作流。國語沿用原流程。社會科不可回退讀 main。


版本：1.1

## 單一維護來源

教學方法、任務路由、階段、核准、文字與品質規則只在 canonical Core／skills 維護。Launcher 只保存 repository 位址、平台識別與本契約的固定讀取位置；Adapter 只處理工具與媒介差異。平台文件中重述的流程不是第二份權威；有差異時依 Manifest 指定的共用規則執行。

## 社會試行載入（含重新讀取）

明示科目與有效 State 衝突時 BLOCKED。自然科不進社會流程。孤立確認不可授權。先驗外部摘要、雙庫 commit/tree、來源索引及指定 target；無可信配對禁止讀取。subject=social 只用受信 release-receipt.json 的 teaching.commit 與 os.commit，禁止 main 回退。依 intent、source_state、approvals 與 lesson_id 選教學或施工入口。以同一 ref 實讀下節第 2 項的必要檔、社會工作流與所需模組，對照來源指紋。更新只讀新受信回條，保留原知識 ID、State、角色、風格、代表頁與 Drive binding。離線包用 mapping 定位章節。REPOSITORY 用完整雙庫執行 strict，禁止用 MODULE.md 代替原檔。
回條記 platform、runtime_variant、load_mode、repo_version、manifest_version、social_version、雙 SHA 或受信包指紋、loaded_paths、mapping、hash_scope、subject、intent、source_state、approvals、lesson_id、capabilities 與實證、missing_dependencies、status、next。LOADED 不代表 EXECUTED。不能驗指紋標 MANUAL_REFERENCE_CHECK，無圖像能力標 IMAGE_HANDOFF_READY，Drive 不可寫標 PENDING_SYNC。題庫只在受信執行環境按需使用 openpyxl 3.1.x，缺件交接 JSON，不宣稱產生 XLSX。MV 為 PENDING_SOURCE，不阻擋其他產品。

## REMOTE 啟動與更新（國語沿用，社會略過 main 查詢）

1. 以實際 GitHub connector、HTTP／瀏覽讀取或 git 取得 `https://api.github.com/repos/beyelin6/vmax-teaching-skills/commits/main` 的完整 SHA。
2. 以 `https://raw.githubusercontent.com/beyelin6/vmax-teaching-skills/<SHA>/<path>` 讀本契約、VERSION、V-MAX_MANIFEST.md、V-MAX_BOOTSTRAP.md、core/governance/portable-runtime-policy.md 及對應 adapters/<platform>.md。所有後續文件固定使用同一 SHA；預設以 repository 根目錄解析完整路徑（如 `core/…`、`skills/…`）。技能內以 `references/` 起頭的引用，以該技能檔所在目錄解析，不能以入口或 repository 根目錄直接拼接。例如 `director-designer` 的 `references/director-and-shot-map-spec.md` 在 REMOTE 使用同一 SHA 的 `skills/director-designer/references/director-and-shot-map-spec.md`。LOCAL 以該技能的 SKILL.md、BUNDLED 以該模組的 MODULE.md 所在目錄套用同一規則。
3. 按 Bootstrap／Portable Runtime Policy 判定 standalone 或課程任務，再按目前 stage 載入；不在入口複製階段表。已完成 Slides／PPTX 的圖片式轉譯依 `core/governance/visual-teaching-presentation-workflow.md`；國語整課簡報依 `core/governance/chinese-visual-presentation-workflow.md`。
4. 新任務、跨大階段、使用者要求「重新讀取 V-MAX／更新技能／載入最新版」時，重新查 main SHA。SHA 未變可重用已讀原文；變更時按可攜政策整體切換快照，保存有效核准與原課進度。不得由更新規格推定重做課程。
5. 更新失敗但有可信完整必要原文與已知 commit 時，標記 GITHUB_REFRESH_PENDING 並顯示實際舊 commit。沒有必要規則原文則 BOOTSTRAP_BLOCKED；不得以搜尋摘要、提示詞中的網址或模型記憶冒稱已載入。

Bootstrap 的五欄 `V-MAX LOAD` 回條另附 `Source REMOTE｜Commit <完整 SHA>｜Platform <platform>`。未能確認最新時明示「未確認遠端最新版」。課程 stage 取正式 State；standalone 如實標示。將 commit、實讀文件與能力限制保存於載入紀錄，不要求教師閱讀 raw payload。

## 平台與能力

| platform | 入口／工具差異 |
| --- | --- |
| antigravity | 安裝 Launcher 至產品可發現的技能位置；使用實際 HTTP、git 或 connector 讀取。 |
| gemini | Gemini App 上傳技能只保存入口副本；驗證當次是否可取得 GitHub 原文。Gemini CLI 可用獲准的檔案／網路工具。不可假設 App 能執行網路腳本。 |
| chatgpt | 由可用 GitHub connector／瀏覽工具讀取；上傳入口不等於連接器已授權。 |
| codex | 輕量入口使用 REMOTE；已有 Plugin／同步技能時依原安裝模式，避免重複註冊。 |
| claude | Claude 網頁與 Claude Code 各自安裝入口；依實際網路／connector 能力讀取，安裝不代表兩者同步。 |

讀來源、讀寫 State、生圖、局部編圖、引用原圖、預覽、匯出與腳本執行依可攜政策逐項確認。缺少某工具只限制依賴它的操作，不改教材與教師核准規則。指令一致不承諾模型輸出逐字或圖片一致。

## 快照與維護

明確選擇完整包／checkout 時保留 BUNDLED／REPOSITORY 模式，不因入口文件參考本契約就切換 REMOTE。離線包需重新建包才更新；本契約不宣稱上傳副本自動同步。

日常規則只改 Core／skills 及需要的 Manifest 版本；平台專屬工具變更才改 Adapter。只有來源位址、入口協定或技能觸發範圍改變時才替換已安裝 Launcher。舊版厚入口需一次性更新為薄入口，之後入口重新讀取即可取得共用規則。
