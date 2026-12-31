# V-MAX Adapter｜Claude 1.2

共用載入與更新依 `core/governance/shared-platform-loading-policy.md`。本 Adapter 的流程重述僅供工具轉譯參考；階段、核准、standalone 路由與續作以同一快照的 Bootstrap／Core 為準，不另設平台 Gate。

優先使用 `launchers/vmax-teaching-skills-claude/SKILL.md` 的 REMOTE 輕量入口，從 GitHub 同一 commit 讀取共用規則；新任務、跨大階段及教師要求時檢查更新。

明確使用完整可攜包時，以包內 Bootstrap、Manifest 和 `core/governance/portable-runtime-policy.md` 為準。只安裝一個 `vmax-chinese-teaching` 入口；內層 MODULE.md 是按需閱讀文件，不是待安裝技能。

Claude 網頁的技能上傳與 Claude Code 的檔案系統安裝是不同入口；依當前產品實際提供的功能載入資料夾／zip，不把本機安裝視為已同步網頁。安裝來源與版本回讀後才宣稱成功。

逐項確認工具與權限，尤其來源附件、Drive 讀／寫、持久工作區、PDF 影像檢視、生圖及編圖。不能因 Claude 能分析圖片就聲稱能生成圖片；缺生圖能力可完成已授權教材分析、逐頁稿及 IMAGE_HANDOFF_READY，不冒稱成品完成。

課程已有 Drive binding 時保留；無連接器只依可攜政策保存待同步資料。新課無 Drive 可選持久 LOCAL 或 HANDOFF，不以暫時程式沙盒冒充持久工作區。沒有原圖編輯工具就提供精確局部修正交接，不重新生成已核准角色。

所有教師核准、來源忠實、課文／非課文文字分流與批次限制沿用共用規則，不另設 Claude 工作流。

## 社會試行
免費版僅選用精簡審核包。Claude 與 Muse 均非必要。

社會試行回條依 shared-platform-loading-policy。Web 與 Code 分開記錄；缺圖像工具只交接審查意見。未執行記 NOT_RUN。
