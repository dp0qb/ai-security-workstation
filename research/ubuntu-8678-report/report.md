# 中文修補決策包｜合成資產試閱

適用對象為小型 IT 與 MSP 團隊。資產名稱均為合成資料，供值班人員演練分派及變更排程。

- CISA KEV 版本 2026.12.02，發布於 2026-12-02T00:00:00.000000+00:00，擷取於 2026-12-02T00:00:00.000000+00:00（UTC）。
- 來源共 1 個 CVE。[CISA 目錄](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) · [本次來源 JSON](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json)
- 來源檔案 SHA-256 `d86b0d5dbd4d54beb1c151c7c93fab4dd7079974fc28bdefc39cdacb3ff566db`。

## 值班處理順序

先確認標記「優先確認」的項目。排序依 CISA 是否已知勒索軟體活動使用、目錄期限、CVE 編號。已知勒索軟體活動使用僅為 CISA 標記。目錄期限供排程參考，由團隊另訂內部期限。

| 處理順序 | 合成資產 | 公告證據 | 加入日／目錄期限 | 版本／適用性／修補 | 接手人與下一步 |
| --- | --- | --- | --- | --- | --- |

## 無精確名稱匹配

- DEMO-郵件閘道（Fortinet／FortiMail）待資產負責人確認正式名稱。版本、適用性與修補均未評估。
- DEMO-內部資料庫（Microsoft／SQL Server）待資產負責人確認正式名稱。版本、適用性與修補均未評估。
- DEMO-虛擬化主機（VMware／ESXi）待資產負責人確認正式名稱。版本、適用性與修補均未評估。
- DEMO-工單系統（Example Fixture／Synthetic Ticketing）待資產負責人確認正式名稱。版本、適用性與修補均未評估。

## Ubuntu 26.04｜CVE-2026-75803 歷史套件判讀

[Canonical 更正公告 USN-8678-3](https://lists.ubuntu.com/archives/ubuntu-security-announce/2026-August/011102.html)
每列僅涵蓋所列虛構安裝。其他套件、執行中狀態與整機覆蓋仍待核實。

| 合成安裝 | 套件 | 安裝版本 | 判讀 |
| --- | --- | --- | --- |
| LAB-old | openssl | 3.5.5-1ubuntu3.4 | 低於更正下限 3.5.5-1ubuntu3.5，需更新此安裝。 |
| LAB-corrected | openssl | 3.5.5-1ubuntu3.5 | 此套件已達更正下限 3.5.5-1ubuntu3.5；更新後重啟待證，部署完成待核實。 |
| LAB-library | libssl3t64 | 3.5.5-1ubuntu3.5 | 此套件已達更正下限 3.5.5-1ubuntu3.5；更新後重啟待證，部署完成待核實。 |
| LAB-firmware | edk2 | 3.5.5-1ubuntu3.5 | 未知：需核對發行版、官方套件及對應安裝記錄。 |
| LAB-release | openssl | 3.5.5-1ubuntu3.5 | 未知：需核對發行版、官方套件及對應安裝記錄。 |
| LAB-wrong-install | openssl | 3.5.5-1ubuntu3.5 | 未知：需核對發行版、官方套件及對應安裝記錄。 |
| LAB-wrong-package | openssl | 3.5.5-1ubuntu3.5 | 未知：需核對發行版、官方套件及對應安裝記錄。 |

## 交接與結案

1. 資產負責人記錄實際產品、版本及供應商公告，將候選項標為適用、不適用或待釐清。
2. 變更負責人對適用項填寫目標版本或緩解方案、預定窗口、驗證方式與回復條件。
3. 執行後附上版本或設定驗證證據再結案。尚無證據的項目保留待辦。

本次包含 0 筆資產與 CVE 候選配對及 4 筆無匹配資產。同廠牌的其他產品、產品別名及合併列名需要人工確認。
