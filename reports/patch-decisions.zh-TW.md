# 中文修補決策包｜合成資產試閱

適用對象為小型 IT 與 MSP 團隊。資產名稱均為合成資料，供值班人員演練分派及變更排程。

- CISA KEV 版本 2026.11.27，發布於 2026-11-27T18:03:12.573300+00:00，擷取於 2026-11-28T11:04:51.639578+00:00（UTC）。
- 來源共 1808 個 CVE。[CISA 目錄](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · [本次來源 JSON](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json)
- 來源檔案 SHA-256 `05be4bfcfd70004c57756f02231e308e4273cd0c0ae513695c91bf45de483b3d`。

## 值班處理順序

先確認標記「優先確認」的項目。排序依 CISA 是否已知勒索軟體活動使用、目錄期限、CVE 編號。已知勒索軟體活動使用僅為 CISA 標記。目錄期限供排程參考，由團隊另訂內部期限。

| 處理順序 | 合成資產 | 公告證據 | 加入日／目錄期限 | 版本／適用性／修補 | 接手人與下一步 |
| --- | --- | --- | --- | --- | --- |
| 優先確認 | DEMO-虛擬化主機 | [CVE-2020-3992](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2020-3992) | 2021-11-03／2022-05-03 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 優先確認 | DEMO-虛擬化主機 | [CVE-2024-37085](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2024-37085) | 2024-07-30／2024-08-20 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 優先確認 | DEMO-內部資料庫 | [CVE-2020-0618](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2020-0618) | 2024-09-18／2024-10-09 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 優先確認 | DEMO-虛擬化主機 | [CVE-2025-22225](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2025-22225) | 2025-03-04／2025-03-25 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | DEMO-內部資料庫 | [CVE-2019-1068](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2019-1068) | 2026-08-26／2026-08-29 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | DEMO-郵件閘道 | [CVE-2026-104286](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2026-104286) | 2026-10-01／2026-10-04 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |

## 無精確名稱匹配

- DEMO-工單系統（Example Fixture／Synthetic Ticketing）待資產負責人確認正式名稱。版本、適用性與修補均未評估。

## 交接與結案

1. 資產負責人記錄實際產品、版本及供應商公告，將候選項標為適用、不適用或待釐清。
2. 變更負責人對適用項填寫目標版本或緩解方案、預定窗口、驗證方式與回復條件。
3. 執行後附上版本或設定驗證證據再結案。尚無證據的項目保留待辦。

本次包含 6 筆資產與 CVE 候選配對及 1 筆無匹配資產。同廠牌的其他產品、產品別名及合併列名需要人工確認。
