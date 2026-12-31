---
name: vmax-social-teaching
version: 2027.3.1
description: 國小社會科備課、教材知識、教學設計、學習單及多成品分流。
---

<!-- social-integration-2027 -->
# 國小社會科備課、教材知識、教學設計、學習單及多成品分流。

讀取同一版本 core/governance/social-studies-workflow.md，依來源和核准狀態接續，不重問已確認事項。
新課執行 S1、S2。需要詳細探究才讀 references/inquiry.md。簡報施工交 vmax-social-slides。題庫僅使用 scripts/create_kahoot_xlsx.py。

題庫匯出才需要 openpyxl 3.1，預設十題，可用 --count 指定題數；匯出前驗證四個不同選項、唯一正解索引、時限與解析。知識來源及題答正確性須先由教師或共用知識母體核對；以新檔名輸出，不宣稱已通過平台匯入。
