import json
from pathlib import Path

report = Path("raw.md").read_text()
packet = json.loads(Path("handoff.json").read_bytes())
ledger = json.loads(Path("ledger.json").read_bytes())
assert packet == {"facts": ledger}
fact, = packet["facts"]
assert set(fact) == {"fact_id", "source", "statement", "conditions"}
for term in [fact["fact_id"], fact["source"], "CVE-2026-75803", "26.04", "3.5.5-1ubuntu3.5", "libssl3t64", "openssl"]:
    assert term in report and term in str(fact)
for key, status in [("DEMO-press-cli","更新後重啟待證"), ("DEMO-press-library","需更新此安裝"), ("DEMO-shelf-cache","未知")]:
    line, = [line for line in report.splitlines() if line.startswith("| " + key + " |")]
    assert status in line and key not in str(packet)
archive = json.loads(Path("archive.json").read_bytes())
for value in [archive["internal_id"], *archive["raw_evidence"]]:
    assert value not in str(packet)
print("通过：1 条导出事实与清单逐字段相等；公告编号、CVE、出处、范围和下限可对应；3 条虚构记录的判读符合输入；交接材料未出现这些内部对照值。")
