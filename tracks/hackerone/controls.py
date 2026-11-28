"""Fixed offline exercise. Its only input files are part of this checkout."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PINS = {
    "controls.json": "5262526674d41d929fa4c0858ddc9314cb760ed865fab1b17430d59e88d8d4d8",
    "fixture.json": "cad024edcf0fa5b90c3d2ba134c1b94b4665b703fe44d447389aa34fa9955a51",
}


def observe():
    data = {}
    for name, expected in PINS.items():
        try:
            raw = (ROOT / name).read_bytes()
        except OSError:
            raise ValueError("evidence_missing") from None
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("evidence_changed")
        data[name] = json.loads(raw)
    expected = data["fixture.json"]["expected"]["audit"]
    rows = []
    for item in data["controls.json"]:
        if item["record"] != "audit_setting":
            outcome = "not_applicable"
        elif item["enabled"] == expected:
            outcome = "satisfied"
        else:
            outcome = "deviation"
        rows.append((item["sample"], outcome))
    return rows


def exercise(db, action):
    rows = observe()
    db.execute("""CREATE TABLE IF NOT EXISTS control_history
                  (sample TEXT PRIMARY KEY, outcome TEXT NOT NULL, evidence TEXT NOT NULL,
                   baseline TEXT NOT NULL)""")
    records = [(sample, outcome, *PINS.values()) for sample, outcome in rows]
    stored = db.execute("SELECT sample,outcome,evidence,baseline FROM control_history ORDER BY sample").fetchall()
    if not stored and action == "check-controls":
        db.executemany("INSERT INTO control_history VALUES (?,?,?,?)", records)
    elif stored != sorted(records):
        raise ValueError("history_mismatch")
    if action == "check-controls":
        return {"samples": len(rows), "handoff": "pending"}
    zh = action == "controls-zh"
    lines = (["# 合成配置检查", "范围仅限 fictional-A。以下为文件实读结果。", "",
              "|合成样本|审计开关规则|", "|---|---|"] if zh else
             ["# Synthetic configuration check", "Scope is fictional-A. Observations come from local files.", "",
              "|Synthetic sample|Audit setting control|", "|---|---|"])
    labels = {"satisfied": "符合", "deviation": "人工记录的虚构偏离", "not_applicable": "误报，显示设置不适用"}
    for sample, outcome in rows:
        lines.append(f"|{sample}|{labels[outcome] if zh else outcome}|")
    lines.extend(["", "适用 2 项，偏离 1 项。假设为审计开关应开启。人工核实待办，真实影响及成本未知，未登记漏洞或收入。"
                  if zh else "Two applicable samples, one deviation. The exercise assumes auditing should be enabled. Human review is pending. Real impact and cost are unknown. No vulnerability or income was recorded.", ""])
    lines.extend(f"- {name} SHA-256 `{digest}`" for name, digest in PINS.items())
    return "\n".join(lines)
