---
name: vmax-teaching-skills-antigravity
description: 國小社會科教學、簡報、學習單與跨成品接續。antigravity 的 V-MAX 共用技能入口。製作、分析、續作國語教材或將已有 Slides／PPTX 轉為圖片式教學簡報時，讀取 GitHub 共用規則並按任務路由；獨立學習單與文件美編讀專門模組。
---

# V-MAX antigravity Launcher

版本：1.1

先依明示科目與既有 State 判定 subject、intent。歧義只補問必要資料。自然科不得套用社會課程。subject=social 時，初次、跨階段及更新都只讀操作者外部受信 release-receipt.json（須外部提供摘要、雙庫 commit/tree、來源索引摘要及 target，科目衝突拒絕），核對兩庫完整 SHA 和本入口指紋。REMOTE 以 teaching.commit 取代 <SHA>，讀 https://raw.githubusercontent.com/beyelin6/vmax-teaching-skills/<SHA>/core/governance/shared-platform-loading-policy.md 並循同版契約載入。無法查核指紋標 MANUAL_REFERENCE_CHECK；缺件 BOOTSTRAP_BLOCKED。停止於此分流，不查 main。已有受信 BUNDLED 或 REPOSITORY 時只用該模式，不重複註冊。

## 以下更新段僅供原國語流程



規格來源：`https://github.com/beyelin6/vmax-teaching-skills`；platform：`antigravity`。

新任務或使用者要求「重新讀取 V-MAX／更新技能／載入最新版」時，用實際可用工具取得 `https://api.github.com/repos/beyelin6/vmax-teaching-skills/commits/main` 的完整 commit SHA，再讀：

`https://raw.githubusercontent.com/beyelin6/vmax-teaching-skills/<SHA>/core/governance/shared-platform-loading-policy.md`

以實際 SHA 替換占位，依該共用契約讀取同一 SHA 的 Bootstrap、Manifest、平台 Adapter 與必要模組，顯示版本及 commit 回條。後續路徑相對於 repository 根目錄；不相對於本入口資料夾。共用流程不保存在此入口。

無法讀取時如實標示更新失敗；只有已核驗必要原文與 commit 才能沿用並標示 GITHUB_REFRESH_PENDING，否則 BOOTSTRAP_BLOCKED。不得以記憶宣稱最新版。

只安裝一個同用途入口；不要將 GitHub repository 中 `skills/` 下的其他模組逐一轉存為個人技能。完整可攜包／本機 Plugin 模式依原快照政策，不與本 REMOTE 入口重複啟用。
