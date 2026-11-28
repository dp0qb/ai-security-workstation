# 中文修補決策包｜私人可行性備忘錄

## 需求與定位

目標是缺少專職漏洞情報人員的小型中文 IT 團隊與 MSP。規劃按週提供可分派的候選工單、來源與日期、待核對版本、變更窗口及驗證欄位。實際頻率與價格待驗證。

NIST 報告 2020 至 2025 年 CVE 提交量增加 263%。這提供工作量背景，付費意願仍待訪談。台灣 TWCERT/CC 公告與 VulnCheck KEV 有免費資訊，騰訊雲 VIS 提供較廣的付費情報服務。待驗證的差異是能否縮短從公告到工單分派及確認版本的時間。 [NIST](https://www.nist.gov/news-events/news/2026/04/nist-updates-nvd-operations-address-record-cve-growth) · [TWCERT/CC](https://www.twcert.org.tw/tw/lp-132-1-2-60.html) · [VulnCheck](https://docs.vulncheck.com/community/vulncheck-kev/faq) · [騰訊雲 VIS](https://cloud.tencent.com/product/vis)

## 替代路線與規則

- CISA KEV 鏡像目錄採 CC0 1.0。第三方連結仍依各站條款。其他來源先做授權、引用及技術範圍審核。GitHub Advisory 的 CC BY 4.0 是待審核候選，現階段無該資料的匯入。 [CISA 授權](https://github.com/cisagov/kev-data/blob/develop/LICENSE) · [GitHub 條款](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#advisory-database)
- 漏洞獎金市場有實際獎金，金額、資格及驗證難度因計畫而異，且需要專家判斷。此路線限公開政策閱讀與模擬報告品質檢核。 [HackerOne 報告](https://www.hackerone.com/report/hacker-powered-security) · [HackerOne 行為規範](https://www.hackerone.com/policies/code-of-conduct) · [Bugcrowd 獎金](https://docs.bugcrowd.com/researchers/receiving-rewards/getting-rewarded/)
- 通用技能與工具有免費替代品，如 OpenAI Skills、OSV-Scanner。Snyk 定價顯示付費產品類別存在，這項服務的銷售仍無證據。依原研究範圍，OpenAI 外掛目錄排除數位商品銷售，現階段僅保留私有成果。 [OpenAI Skills](https://github.com/openai/skills) · [OSV-Scanner](https://github.com/google/osv-scanner) · [Snyk](https://snyk.io/plans/) · [OpenAI 外掛規則](https://developers.openai.com/plugins/plugin-guidelines)

## 工程、人力與限制

以 Python 標準函式庫及 SQLite 維護來源、快照、還原及報告測試。人工須核對產品名稱、供應商版本範圍、建議修補及變更排程。KEV 只覆蓋目錄收錄項目。精確名稱會漏掉別名、組合列名與版本條件。候選項的版本、適用性及修補均標示未評估。樣本使用合成資料、固定公開來源及既有 Codex Pro 額度。維護需計入工時、額度及失敗復原，達到額度限制即停止。

每期人力試算為擷取與 QA 20 分鐘、覆核 40 分鐘、編輯與交付 30 分鐘，合計 90 分鐘。以每月四期估算為 6 小時。這是待實測的假設，尚未包括每位客戶的支援、銷售、稅費及行政。

## A9 私人驗證計畫

待另行批准，由人員招募五個目標團隊。先固定同一份公開目錄與合成資產。準備 20 個帶標準答案的演練項，涵蓋 1–6 精確匹配與分派、7–9 無匹配與別名、10–12 無版本或版本有歧義、13–15 目錄期限差異與未評估狀態、16–18 來源追溯與驗證、19–20 無變更與來源失敗復原。

將項目配成等難度的兩組交叉測試，對調團隊操作次序，保留工時及錯誤。RSS 組以常用公告流程建立同欄位的行動清單，決策包組從預填清單開始。只記錄合成項目和匿名團隊代號。每個候選項都核對來源、日期與狀態，目標 100% 可追溯。以各團隊正確完成行動清單的工時比較，目標中位數較 RSS 縮短至少 30%，並記錄錯誤或漏項供解讀。成功門檻另含至少兩隊表示願意按一個明示的月價試用。詢問 NT$490 或 NT$990／隊／月的價格意願，兩者皆為假設，意願紀錄屬研究結果。達標後再由擁有人決定是否授權 A10。

## Ledger

| 類別 | 私人記錄 |
| --- | --- |
| 預測 | 假設兩隊付費，NT$490／隊／月為 NT$980 月毛收入，NT$990／隊／月為 NT$1,980。未扣成本，價格及轉換均未驗證。 |
| 待結算 | 無已知訂單或發票。 |
| 已收現金 | 無已知付款或收據。 |
| 新增現金支出 | CISA 公開資料使用授權費 NT$0。本次未執行購買或新增付費服務，帳戶實際結算未查核。 |
| 工時與使用量 | 本次使用既有 Codex Cloud 額度。實際使用量與完整工時未知，按期人力試算另列。 |

新增交易應記錄日期、金額、幣別、狀態及證據。研究意願及預測與實際結算分開記錄。
