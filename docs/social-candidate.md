# 社會科候選版移轉與驗收

未收到指定附件。SOC-01～SOC-12 全數待對照，不以本機舊版取代 Phase 2 驗收標準。下列雜湊依序為本機 SOC Master v13.9、Gemini、ChatGPT 參考手冊及已安裝 edu-song-mv-studio。僅第一份及其 references 作為技能移植基礎。MV 原文可讀，附件版本待核對。

SKILL.md E44C57E8E46E5C66B077FCA73BBF2F7A27D12A71472D22969B907EF3BD9F877C
vmax-soc-gemini.md 5CB864B3600E16F03757130587DBE8AB089B544C8F1F141C9D8383BD46C0877E
chatgpt_social_studies_knowledge.md 2AF2E275A50C3D91B7185EC083B3C4CE182154242C0BE23925E3D733DAB7AE74
SKILL.md 2E67F4B04E5450BAFA1A4454BA4DE380E57909163C464ABA8D47C6DD20644FC8

## 試遷移

1. 兩庫同時切到 feat/social-integration-2027 的隔離副本，保留原安裝及 RC1。從 OS 執行 python test_social.py ../teaching，以實際讀取的新入口驗證，不需安裝。缺少標記時仍採 RC1 行為。
2. 逐課複製至新工作區，保留原始檔與核准版本。依 skills/vmax-social-teaching/references/handoff.md 建母體。在 JSON 的 facts 以識別碼索引分層資料，parts 每部分一個頁面陣列。完整欄位見 tests/test_social_export.py 的 setUp。每頁確認文字與來源對應、地圖、視覺及答案隔離，再設定核准旗標。
3. 執行 python -X utf8 scripts/social_export.py 課程.json，標準輸出為學生 Markdown。人工比對內容與署名，將結果另存新版。程式只檢查欄位、明示答案及頁面限制，不能判讀圖片或證實內容忠實。各平台只交接核准稿，尚未實機試放。
4. 遇到差異停止移轉，改讀原工作區與 RC1，保留候選稿供比對。附件核對及 ChatGPT 獨立驗收前不部署。

## Windows 本機證據

- python scripts/validate_repository.py 通過。python -m unittest discover -s tests -p "test_*.py" 既有 87 項通過。另跑 test_social_export.py 兩項通過。
- python tests/sync_isolated.py 隔離同步 9 項通過。
- OS 執行 python test.py 結束碼 0，符號連結使用模擬測試。python test_social.py 共 7 個情境通過。
