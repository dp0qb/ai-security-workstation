# 中文修補決策包｜合成資產試閱

適用對象為小型 IT 與 MSP 團隊。資產名稱均為合成資料，供值班人員演練分派及變更排程。

- CISA KEV 版本 2026.11.27，發布於 2026-11-27T18:03:12.573300+00:00，擷取於 2026-11-28T11:04:51.639578+00:00（UTC）。
- 來源共 1808 個 CVE。[CISA 目錄](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · [本次來源 JSON](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json)
- 來源檔案 SHA-256 `05be4bfcfd70004c57756f02231e308e4273cd0c0ae513695c91bf45de483b3d`。

## 值班處理順序

先確認標記「優先確認」的項目。排序依 CISA 是否已知勒索軟體活動使用、目錄期限、CVE 編號。已知勒索軟體活動使用僅為 CISA 標記。目錄期限供排程參考，由團隊另訂內部期限。

| 處理順序 | 合成資產 | 公告證據 | 加入日／目錄期限 | 版本／適用性／修補 | 接手人與下一步 |
| --- | --- | --- | --- | --- | --- |
| 優先確認 | LAB-纸鹤 | [CVE-2018-7602](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2018-7602) | 2022-04-13／2022-05-04 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | LAB-纸鹤 | [CVE-2019-6340](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2019-6340) | 2022-03-25／2022-04-15 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | LAB-纸鹤 | [CVE-2026-9082](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2026-9082) | 2026-05-22／2026-05-27 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | LAB-纸鹤 | [CVE-2026-132165](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2026-132165) | 2026-11-24／2026-11-27 | 未評估／未評估／未評估 | 資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |
| 排入確認 | LAB-纸鹤 | [CVE-2026-136716](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2026-136716) | 2026-11-27／2026-11-30 | 已達此歷史公告下限（10.6.23，上游 10.6 下限 10.6.23，安裝記錄 LAB-install-1，完成記錄 LAB-update-1）。 | [凍結廠商公告](https://www.drupal.org/sa-core-2026-019) |

## 無精確名稱匹配


## 交接與結案

1. 資產負責人記錄實際產品、版本及供應商公告，將候選項標為適用、不適用或待釐清。
2. 變更負責人對適用項填寫目標版本或緩解方案、預定窗口、驗證方式與回復條件。
3. 執行後附上版本或設定驗證證據再結案。尚無證據的項目保留待辦。

本次包含 5 筆資產與 CVE 候選配對及 0 筆無匹配資產。同廠牌的其他產品、產品別名及合併列名需要人工確認。
