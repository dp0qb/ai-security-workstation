"""Render a Traditional Chinese patch decision sample for a fixed synthetic inventory."""
import hashlib
from pathlib import Path
import unicodedata

from kev_digest import (
    DigestParser, Invalid, decode, digest, normalize, offline, validate_checkpoint, write_output,
)

FIXTURE = Path(__file__).resolve().parent / "tests" / "fixtures" / "synthetic-inventory.json"
CISA = "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"


def canonical_label(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def product_key(vendor, product):
    return canonical_label(vendor), canonical_label(product)


def render(raw, checkpoint, inventory):
    validate_checkpoint(checkpoint)
    proof = checkpoint.get("provenance")
    if not proof or hashlib.sha256(raw).hexdigest() != proof["raw_sha256"]:
        raise Invalid("catalog_hash_mismatch")
    document = decode(raw)
    entries = normalize(document)
    if digest(entries) != proof["snapshot"] or document["count"] != proof["source_count"]:
        raise Invalid("catalog_snapshot_mismatch")

    by_product = {}
    for entry in document["vulnerabilities"]:
        key = product_key(entry["vendorProject"], entry["product"])
        by_product.setdefault(key, set()).add(entry["cveID"])

    lines = [
        "# 中文修補決策包｜合成資產試閱", "",
        "適用對象為小型 IT 與 MSP 團隊。資產名稱均為合成資料，供值班人員演練分派及變更排程。", "",
        f"- CISA KEV 版本 {proof['catalog_version']}，發布於 {proof['released_utc']}，"
        f"擷取於 {proof['fetched_utc']}（UTC）。",
        f"- 來源共 {len(entries)} 個 CVE。[CISA 目錄]({CISA}) · [本次來源 JSON]({proof['source']})",
        f"- 來源檔案 SHA-256 `{proof['raw_sha256']}`。", "",
        "## 值班處理順序", "",
        "先確認標記「優先確認」的項目。排序依 CISA 是否已知勒索軟體活動使用、目錄期限、CVE 編號。"
        "已知勒索軟體活動使用僅為 CISA 標記。目錄期限供排程參考，由團隊另訂內部期限。", "",
        "| 處理順序 | 合成資產 | 公告證據 | 加入日／目錄期限 | 版本／適用性／修補 | 接手人與下一步 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    matches = []
    unmatched = []
    for asset in inventory:
        key = product_key(asset["vendor"], asset["product"])
        ids = by_product.get(key)
        if ids:
            matches.extend((cve, asset["asset"]) for cve in ids)
        else:
            unmatched.append(asset)
    matches.sort(key=lambda match: (
        entries[match[0]]["ransomware"] != "Known", entries[match[0]]["due"], match[0], match[1],
    ))
    for cve, asset in matches:
        entry = entries[cve]
        priority = "優先確認" if entry["ransomware"] == "Known" else "排入確認"
        lines.append(
            f"| {priority} | {asset} | [{cve}]({CISA}?search_api_fulltext={cve}) | "
            f"{entry['added']}／{entry['due']} | 未評估／未評估／未評估 | "
            "資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。 |"
        )
    lines.extend(["", "## 無精確名稱匹配", ""])
    for asset in unmatched:
        lines.append(f"- {asset['asset']}（{asset['vendor']}／{asset['product']}）"
                     "待資產負責人確認正式名稱。版本、適用性與修補均未評估。")
    lines.extend([
        "", "## 交接與結案", "",
        "1. 資產負責人記錄實際產品、版本及供應商公告，將候選項標為適用、不適用或待釐清。",
        "2. 變更負責人對適用項填寫目標版本或緩解方案、預定窗口、驗證方式與回復條件。",
        "3. 執行後附上版本或設定驗證證據再結案。尚無證據的項目保留待辦。", "",
        f"本次包含 {len(matches)} 筆資產與 CVE 候選配對及 {len(unmatched)} 筆無匹配資產。"
        "同廠牌的其他產品、產品別名及合併列名需要人工確認。", "",
    ])
    return "\n".join(lines)


def main():
    parser = DigestParser(description=__doc__)
    parser.add_argument("--catalog", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        if Path(args.output).resolve() in {Path(p).resolve() for p in (args.catalog, args.checkpoint, FIXTURE)}:
            raise Invalid("output_is_input")
        report = render(offline(args.catalog), decode(offline(args.checkpoint)), decode(offline(FIXTURE)))
        write_output(args.output, report)
    except Invalid as exc:
        parser.exit(1, f"{exc}\n")
    except OSError:
        parser.exit(1, "local_operation_failed\n")


if __name__ == "__main__":
    main()
