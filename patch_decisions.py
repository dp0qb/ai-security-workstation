"""Render a Traditional Chinese patch decision sample for a fixed synthetic inventory."""
import hashlib
import re
import subprocess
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


TARGET = "CVE-2026-136716"
FACTS = Path(__file__).resolve().parent / "docs/a8-comparator/evidence-prototype/approved-facts.json"
FACTS_SHA = "959c8302f30cef413755d54db79eda74e1ccec086c12cbf1741494d97eab06b9"
# Only identities with explicit mappings in this synthetic exercise can exclude a match.
IDENTITIES = {("drupal", "core"): "composer:drupal/core",
              ("example fixture", "paper ledger"): "fixture:paper-ledger"}
TRIPLET = re.compile(r"(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})")


def frozen_fact():
    raw = offline(FACTS)
    if hashlib.sha256(raw).hexdigest() != FACTS_SHA:
        raise Invalid("approved_fact_digest_mismatch")
    return decode(raw)["advisories"][TARGET]


def source_id(record):
    value = record.get("record")
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value)


def historical_row(asset, fact):
    component = fact["component"]
    identity = IDENTITIES.get(product_key(asset["vendor"], asset["product"]))
    scope = asset.get("scope")
    if identity != component:
        if isinstance(scope, dict) and source_id(scope) and scope.get("verified_complete") is True:
            items = scope.get("canonical_components_including_bundled")
            if (asset.get("inventory_complete", True) is True
                    and asset.get("bundled_components", []) == []
                    and identity and isinstance(items, list) and identity in items
                    and all(isinstance(i, str) and i in IDENTITIES.values() for i in items)
                    and component not in items):
                return f"不適用於受檢範圍（完整組件清冊 {scope['record']}）"
        return "待核實：核對含內嵌組件及正式套件識別碼的完整清冊。"
    observation = asset.get("installed")
    if not isinstance(observation, dict) or not source_id(observation):
        return "待核實：核對有記錄編號的現行安裝版本清單。"
    version = observation.get("version")
    match = TRIPLET.fullmatch(version) if isinstance(version, str) else None
    if (not match or observation.get("component") != component
            or asset.get("upstream_version", version) != version):
        return "待核實：核對現行套件識別碼及完整正式版本記錄。"
    line = ".".join(match.groups()[:2])
    floor = fact["release_lines"].get(line)
    if not floor or observation.get("line") != line or observation.get("channel") != "upstream" or asset.get("upstream_channel", "upstream") != "upstream":
        return "待核實：核對此發行通道與發布線的廠商公告或回移修補記錄。"
    basis = f"{version}，上游 {line} 下限 {floor}，安裝記錄 {observation['record']}"
    if tuple(map(int, match.groups())) < tuple(map(int, floor.split("."))):
        return f"低於此公告修補下限，列為修補候選（{basis}）。"
    completion = asset.get("completion")
    expected = dict(advisory=TARGET, component=component, version=version,
                    installation=observation["record"], step=fact["completion"])
    if (not isinstance(completion, dict) or not source_id(completion)
            or asset.get("update_completed", True) is not True or completion.get("completed") is not True
            or any(completion.get(k) != v for k, v in expected.items())):
        return f"待核實：核對對應本次安裝及廠商必要更新步驟的完成記錄（{basis}）。"
    result = f"受檢安裝已達此歷史公告下限（{basis}，完成記錄 {completion['record']}）。"
    if asset.get("inventory_complete") is not True:
        result += "清冊完整性未證實，其他安裝待核實。"
    return result


def ubuntu_8678_rows(inventory):
    floor = "3.5.5-1ubuntu3.5"
    if not isinstance(inventory, list):
        raise Invalid("invalid_ubuntu_inventory")
    lines = ["", "## Ubuntu 26.04｜CVE-2026-75803 歷史套件判讀", "",
             "[Canonical 更正公告 USN-8678-3](https://lists.ubuntu.com/archives/ubuntu-security-announce/2026-August/011102.html)",
             "每列僅涵蓋所列虛構安裝。其他套件、執行中狀態與整機覆蓋仍待核實。", "",
             "| 合成安裝 | 套件 | 安裝版本 | 判讀 |", "| --- | --- | --- | --- |"]
    seen = set()
    for row in inventory:
        if not isinstance(row, dict) or not source_id(row) or row["record"] in seen:
            raise Invalid("invalid_ubuntu_installation")
        seen.add(row["record"])
        package = row.get("package")
        obs = row.get("installed")
        version = obs.get("version") if isinstance(obs, dict) else None
        valid_version = isinstance(version, str) and re.fullmatch(r"[0-9][0-9A-Za-z.+:~-]{0,127}", version)
        label = package if isinstance(package, str) and re.fullmatch(r"[a-z0-9][a-z0-9+.-]{0,79}", package) else "未知"
        status = "未知：需核對發行版、官方套件及對應安裝記錄。"
        if (row.get("release") == "26.04" and package in ("openssl", "libssl3t64")
                and valid_version and obs.get("installation") == row["record"]
                and obs.get("package") == package and obs.get("release") == "26.04"
                and obs.get("origin") == "Ubuntu" and obs.get("state") == "installed"):
            def dpkg(*args):
                return subprocess.run(["/usr/bin/dpkg", *args], capture_output=True).returncode

            if dpkg("--validate-version", version) == 0:
                comparison = dpkg("--compare-versions", version, "ge", floor)
                if comparison == 1:
                    status = f"低於更正下限 {floor}，需更新此安裝。"
                elif comparison == 0:
                    status = f"此套件已達更正下限 {floor}；更新後重啟待證，部署完成待核實。"
        lines.append(f"| {row['record']} | {label} | {version if valid_version else '未知'} | {status} |")
    return lines


def render(raw, checkpoint, inventory, *, evidence=False, ubuntu_inventory=None):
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
    if not isinstance(inventory, list) or any(
        not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip()
                                        for k in ("asset", "vendor", "product")) for row in inventory
    ):
        raise Invalid("invalid_inventory")
    if evidence:
        if TARGET not in by_product.get(("drupal", "core"), set()):
            raise Invalid("target_advisory_catalog_mismatch")
        if len({row["asset"] for row in inventory}) != len(inventory):
            raise Invalid("ambiguous_asset_evidence")
        fact = frozen_fact()
    matches = []
    unmatched = []
    for asset in inventory:
        key = product_key(asset["vendor"], asset["product"])
        ids = by_product.get(key)
        if ids:
            matches.extend((cve, asset) for cve in ids)
        else:
            unmatched.append(asset)
    matches.sort(key=lambda match: (
        entries[match[0]]["ransomware"] != "Known", entries[match[0]]["due"], match[0], match[1]["asset"],
    ))
    for cve, asset in matches:
        entry = entries[cve]
        priority = "優先確認" if entry["ransomware"] == "Known" else "排入確認"
        status = "未評估／未評估／未評估"
        action = "資產負責人核對安裝版本與供應商公告，確認後交變更窗口排程。"
        if evidence and cve == TARGET:
            status = historical_row(asset, fact)
            action = f"[凍結廠商公告]({fact['source']})"
        lines.append(
            f"| {priority} | {asset['asset']} | [{cve}]({CISA}?search_api_fulltext={cve}) | "
            f"{entry['added']}／{entry['due']} | {status} | {action} |"
        )
    lines.extend(["", "## 無精確名稱匹配", ""])
    for asset in unmatched:
        if evidence:
            lines.append(f"- {asset['asset']}（{asset['vendor']}／{asset['product']}）未命中目錄正式名稱。")
            continue
        lines.append(f"- {asset['asset']}（{asset['vendor']}／{asset['product']}）"
                     "待資產負責人確認正式名稱。版本、適用性與修補均未評估。")
    if evidence:
        for asset in inventory:
            if product_key(asset["vendor"], asset["product"]) != ("drupal", "core"):
                lines.append(f"- {asset['asset']} · [{TARGET}]({fact['source']}) · {historical_row(asset, fact)}")
    if ubuntu_inventory is not None:
        lines.extend(ubuntu_8678_rows(ubuntu_inventory))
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
    parser.add_argument("--evidence-inventory", help="啟用單一歷史公告的離線合成庫存判讀")
    parser.add_argument("--ubuntu-8678-inventory", help="附加 Ubuntu 26.04 歷史公告的虛構安裝清冊")
    args = parser.parse_args()
    try:
        if Path(args.output).resolve() in {Path(p).resolve() for p in (args.catalog, args.checkpoint, FIXTURE, FACTS, args.evidence_inventory or FIXTURE, args.ubuntu_8678_inventory or FIXTURE)}:
            raise Invalid("output_is_input")
        report = render(offline(args.catalog), decode(offline(args.checkpoint)), decode(offline(args.evidence_inventory or FIXTURE)),
                        evidence=args.evidence_inventory is not None,
                        ubuntu_inventory=decode(offline(args.ubuntu_8678_inventory)) if args.ubuntu_8678_inventory else None)
        write_output(args.output, report)
    except Invalid as exc:
        parser.exit(1, f"{exc}\n")
    except OSError:
        parser.exit(1, "local_operation_failed\n")


if __name__ == "__main__":
    main()
