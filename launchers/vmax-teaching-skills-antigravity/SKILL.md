---
name: vmax-teaching-skills-antigravity
description: 國小社會科教學、簡報、學習單與跨成品接續。antigravity 的 V-MAX 共用技能入口。製作、分析、續作國語教材或將已有 Slides／PPTX 轉為圖片式教學簡報時，讀取 GitHub 共用規則並按任務路由；獨立學習單與文件美編讀專門模組。
---

# V-MAX antigravity Launcher

版本：1.1

社會科試行專用：由驗收回條取得兩庫完整 SHA，依能力用 REMOTE 固定 commit、BUNDLED 受信包或 REPOSITORY 指定 checkout。實讀同版 core/governance/shared-platform-loading-policy.md、Bootstrap、Manifest 與平台 adapter。缺件回報 BOOTSTRAP_BLOCKED。依能力交付原生圖像或明示待施工稿，不能冒報生成。以下 main 更新段僅供原流程。


規格來源：`https://github.com/beyelin6/vmax-teaching-skills`；platform：`antigravity`。

新任務或使用者要求「重新讀取 V-MAX／更新技能／載入最新版」時，用實際可用工具取得 `https://api.github.com/repos/beyelin6/vmax-teaching-skills/commits/main` 的完整 commit SHA，再讀：

`https://raw.githubusercontent.com/beyelin6/vmax-teaching-skills/<SHA>/core/governance/shared-platform-loading-policy.md`

以實際 SHA 替換占位，依該共用契約讀取同一 SHA 的 Bootstrap、Manifest、平台 Adapter 與必要模組，顯示版本及 commit 回條。後續路徑相對於 repository 根目錄；不相對於本入口資料夾。共用流程不保存在此入口。

無法讀取時如實標示更新失敗；只有已核驗必要原文與 commit 才能沿用並標示 GITHUB_REFRESH_PENDING，否則 BOOTSTRAP_BLOCKED。不得以記憶宣稱最新版。

只安裝一個同用途入口；不要將 GitHub repository 中 `skills/` 下的其他模組逐一轉存為個人技能。完整可攜包／本機 Plugin 模式依原快照政策，不與本 REMOTE 入口重複啟用。
