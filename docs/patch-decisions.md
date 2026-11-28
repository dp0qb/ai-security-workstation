# 中文修補決策包｜離線產出

[試閱行動清單](../reports/patch-decisions.zh-TW.md)使用固定合成資產與已驗證的
CISA KEV。它將候選項排入分派、版本確認、變更排程及結案驗證流程。產品匹配採
Unicode NFKC、大小寫摺疊及空白正規化後的廠商與產品雙鍵精確相等。別名、產品
組合名稱、版本範圍及環境適用性需人工確認。未匹配項保留在清單中。

本次目錄與既有比較版位元組相同。重現時可使用以下固定上游版本。下載只供
取得已核准的公開資料，決策包程式從本機檔案產出。來源前進後，使用新的 A4
輸出與完整相符的本機目錄。比對 SHA-256、目錄筆數及正規化摘要，以維持資料
與出處的一致性。原始檔請保留在忽略的 `work/` 中。

```sh
mkdir -p work
curl --fail --silent --show-error --max-time 30 \
  https://raw.githubusercontent.com/cisagov/kev-data/2e72167134c741e68926dacbbb632ab543b28f13/known_exploited_vulnerabilities.json \
  -o work/sample-catalog.json
python3 patch_decisions.py --catalog work/sample-catalog.json \
  --checkpoint checkpoints/live-pilot.json --output work/patch-decisions.zh-TW.md
cmp reports/patch-decisions.zh-TW.md work/patch-decisions.zh-TW.md
```

輸入固定使用[合成資產清單](../tests/fixtures/synthetic-inventory.json)。維護時只修改
合成資料。變更後先執行離線測試，再比對來源連結、狀態標示、未匹配項及預期順序。
