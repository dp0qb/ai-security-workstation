"""离线合成练习。所有可持久化输入均为受限类型或枚举。"""
from controls import exercise

import argparse
from datetime import datetime, timedelta, timezone, date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
RULES = json.loads((ROOT / "rules.json").read_text())
FIXTURE = ROOT / "fixture.json"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def evidence():
    raw = FIXTURE.read_bytes()
    data = json.loads(raw)
    expected = data["expected"]
    checks = {
        "access_policy": data["before"]["guest_write"] and data["after"]["guest_write"] is False,
        "redaction": set(data["log"]) == {"actor_alias"} and data["after"]["log_fields"] == ["actor_alias"],
        "audit": data["after"]["audit"] is True,
        "repair": data["before"] != expected and data["after"] == expected,
    }
    report = json.loads((ROOT / "report.json").read_text())
    checks["report_facts"] = report == {
        "basis": FIXTURE.name, "observation": data["after"],
        "impact": "仅合成配置", "limitation": "未观察实际运行效果",
    }
    digest = hashlib.sha256(raw).hexdigest()
    return dict(report_sha256=hashlib.sha256((ROOT / "report.json").read_bytes()).hexdigest(), id="SYN-" + digest[:16], sha256=digest, bytes=len(raw), checks=checks)


def run(db, args, now):
    day = now.date()
    stamp = now.isoformat()
    case = args.case
    rule = RULES[case]
    db.execute("CREATE TABLE IF NOT EXISTS queue (id TEXT PRIMARY KEY, expiry TEXT, stage TEXT, digest TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS ledger (id TEXT, stage TEXT, amount TEXT, currency TEXT, time TEXT, proof TEXT, PRIMARY KEY(id, stage))")
    db.execute("INSERT OR IGNORE INTO queue VALUES (?, NULL, 'hypothesis', NULL)", (case,))
    expiry, stage, digest = db.execute("SELECT expiry,stage,digest FROM queue WHERE id=?", (case,)).fetchone()
    current = rule["consulted"] <= day.isoformat() <= rule["valid_until"]
    days = (date.fromisoformat(expiry) - day).days if expiry else None
    approved = current and days is not None and days >= 0 and case == "fictional-A"
    action = args.action
    if action == "status":
        return dict(case=case, stage=stage, live_testing=False, rules_current=current,
                    review_until=expiry, days_left=days, review_due=not approved or days <= 3,
                    ledger=db.execute("SELECT stage,amount,currency,time,proof FROM ledger WHERE id=? ORDER BY rowid", (case,)).fetchall())
    if action == "evidence":
        return evidence()
    if action == "review":
        require(args.human and current and rule["scope"] != "未明" and rule["automation"] == "禁止自动实测", "缺少人工确认、规则过期或范围未明")
        until = min((day + timedelta(days=7)).isoformat(), rule["valid_until"])
        db.execute("UPDATE queue SET expiry=? WHERE id=?", (until, case))
        return dict(offline_review_until=until, live_testing=False)
    if action in ("check-controls", "controls-zh", "controls-en"):
        require(approved and stage == "pending", "offline_review_required")
        require(rule["automation"] == "禁止自动实测" and rule["scope"] == "仅附带配置与日志夹具", "offline_scope_required")
        return exercise(db, action)
    if action in ("pending", "verify", "record-submitted"):
        require(approved, "离线复核缺失或过期")
        previous, following = {"pending": ("hypothesis", "pending"), "verify": ("pending", "verified"),
                               "record-submitted": ("verified", "submission_recorded")}[action]
        require(stage == previous, "阶段顺序错误")
        if action == "verify":
            fact = evidence()
            require(args.human and all(fact["checks"].values()), "缺少人工事实复核或夹具不符合预期")
            digest = fact["sha256"] + fact["report_sha256"]
        if action == "record-submitted":
            fact = evidence()
            require(args.user_already_submitted and digest == fact["sha256"] + fact["report_sha256"], "需要用户自行提交后的声明，且夹具须与复核版本一致")
        db.execute("UPDATE queue SET stage=?,digest=? WHERE id=?", (following, digest, case))
        return dict(stage=following)
    require(case == "fictional-A", "此练习无奖励条款")
    require(re.fullmatch(r"(0|[1-9][0-9]{0,8})(\.[0-9]{1,2})?", args.amount) and Decimal(args.amount) > 0, "金额格式错误")
    required = {"estimated": None, "confirmed": "SYN-AWARD", "received": "SYN-RECEIPT"}[args.stage]
    require(args.proof == required, "缺少对应合成凭证或凭证类型错误")
    if args.stage == "received":
        require(db.execute("SELECT 1 FROM ledger WHERE id=? AND stage='confirmed'", (case,)).fetchone(), "须先登记正式确认")
    db.execute("INSERT INTO ledger VALUES (?,?,?,?,?,?)", (case, args.stage, args.amount, args.currency, stamp, args.proof))
    return dict(recorded=args.stage)


class FixedArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "invalid_arguments\n")


def main():
    parser = FixedArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--db", required=True, help="仓库外的练习 SQLite 文件")
    parser.add_argument("--case", choices=RULES, default="fictional-A")
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("status", "pending", "evidence", "check-controls", "controls-zh", "controls-en"):
        commands.add_parser(name)
    for name in ("review", "verify"):
        commands.add_parser(name, allow_abbrev=False).add_argument("--human", action="store_true")
    commands.add_parser("record-submitted", allow_abbrev=False).add_argument("--user-already-submitted", action="store_true")
    ledger = commands.add_parser("ledger", allow_abbrev=False)
    ledger.add_argument("stage", choices=("estimated", "confirmed", "received"))
    ledger.add_argument("amount")
    ledger.add_argument("currency", choices=("USD", "EUR"))
    ledger.add_argument("--proof", choices=("SYN-AWARD", "SYN-RECEIPT"))
    args = parser.parse_args()
    try:
        require(not Path(args.db).resolve().is_relative_to(ROOT.parents[1]), "数据库应在仓库外")
        with sqlite3.connect(args.db) as db:
            db.execute("BEGIN IMMEDIATE")
            result = run(db, args, datetime.now(timezone.utc))
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False))
    except (ValueError, sqlite3.Error) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
