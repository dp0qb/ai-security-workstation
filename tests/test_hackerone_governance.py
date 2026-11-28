import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta


class OfflineGovernance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.app = self.root / "repo/tracks/hackerone"
        shutil.copytree(Path(__file__).resolve().parents[1] / "tracks/hackerone", self.app)
        self.db = self.root / "practice.db"
        self.dates(10)

    def dates(self, remaining):
        path = self.app / "rules.json"
        rules = json.loads(path.read_text())
        today = date.fromisoformat(self.utc_day())
        rules["fictional-A"].update(consulted=(today - timedelta(days=2)).isoformat(),
                                    valid_until=(today + timedelta(days=remaining)).isoformat())
        path.write_text(json.dumps(rules))

    @staticmethod
    def utc_day():
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).date().isoformat()

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(self.app / "governance.py"), "--db",
                                 str(self.db), *args], text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return json.loads(result.stdout) if ok else result.stderr

    def test_sequence_and_recovery(self):
        self.assertFalse(self.cli("status")["live_testing"])
        self.cli("pending", ok=False)
        self.cli("review", ok=False)
        self.cli("review", "--human")
        self.cli("verify", "--human", ok=False)
        self.cli("pending")
        self.cli("verify", ok=False)
        self.cli("verify", "--human")
        self.cli("record-submitted", ok=False)
        self.cli("record-submitted", "--user-already-submitted")
        self.assertEqual(self.cli("status")["stage"], "submission_recorded")

    def test_control_history_and_handoff(self):
        # Only this temporary test database simulates the operator's review.
        self.assertIn("offline_review_required", self.cli("check-controls", ok=False))
        self.cli("review", "--human")
        self.cli("pending")
        self.assertIn("history_mismatch", self.cli("controls-zh", ok=False))
        self.assertEqual(self.cli("check-controls"), {"samples": 3, "handoff": "pending"})
        self.cli("check-controls")
        def report():
            return subprocess.check_output([sys.executable, str(self.app / "governance.py"),
                                            "--db", str(self.db), "controls-en"])
        original = report()
        self.assertEqual(original, (self.app / "sample.en.md").read_bytes())
        chinese = subprocess.check_output([sys.executable, str(self.app / "governance.py"),
                                           "--db", str(self.db), "controls-zh"])
        self.assertEqual(chinese, (self.app / "sample.zh.md").read_bytes())
        self.assertEqual(self.cli("check-controls", "arbitrary", ok=False), "invalid_arguments\n")
        for outcome in (b"satisfied", b"deviation", b"not_applicable"):
            self.assertIn(outcome, original)
        checkpoint = self.root / "checkpoint.sqlite"
        with sqlite3.connect(self.db) as source, sqlite3.connect(checkpoint) as dest:
            source.backup(dest)
        self.db = self.root / "empty" / "restored.sqlite"
        self.db.parent.mkdir()
        with sqlite3.connect(checkpoint) as source, sqlite3.connect(self.db) as dest:
            source.backup(dest)
        self.assertEqual(report(), original)
        self.assertEqual(self.cli("status")["stage"], "pending")
        self.assertEqual(self.cli("status")["ledger"], [])
        path = self.app / "controls.json"
        data = path.read_bytes()
        path.unlink()
        self.assertIn("evidence_missing", self.cli("check-controls", ok=False))
        path.write_bytes(data + b" ")
        self.assertIn("evidence_changed", self.cli("controls-en", ok=False))
        path.write_bytes(data)
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE control_history SET outcome='invalid'")
        self.assertIn("history_mismatch", self.cli("check-controls", ok=False))
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE queue SET expiry='2000-01-01'")
        self.assertIn("offline_review_required", self.cli("controls-en", ok=False))

    def test_expiry(self):
        self.cli("review", "--human")
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE queue SET expiry='2000-01-01'")
        self.assertTrue(self.cli("status")["review_due"])
        self.cli("pending", ok=False)
        self.dates(-1)
        self.cli("review", "--human", ok=False)
        self.cli("--case", "fictional-B", "review", "--human", ok=False)

    def test_bad_claim(self):
        self.cli("review", "--human")
        self.cli("pending")
        path = self.app / "report.json"
        report = json.loads(path.read_text())
        report["observation"]["guest_write"] = True
        path.write_text(json.dumps(report))
        self.assertFalse(self.cli("evidence")["checks"]["report_facts"])
        self.cli("verify", "--human", ok=False)

    def test_money_and_sensitive_fields(self):
        self.cli("ledger", "estimated", "12", "USD")
        self.cli("ledger", "received", "9", "EUR", "--proof", "SYN-RECEIPT", ok=False)
        self.cli("ledger", "confirmed", "10", "USD", "--proof", "SYN-AWARD")
        self.cli("ledger", "received", "9", "EUR", ok=False)
        self.cli("ledger", "received", "9", "EUR", "--account", "fictional", ok=False)
        self.cli("ledger", "received", "9", "EUR", "--proof", "SYN-RECEIPT")
        rows = self.cli("status")["ledger"]
        self.assertEqual([(r[0], r[2]) for r in rows],
                         [("estimated", "USD"), ("confirmed", "USD"), ("received", "EUR")])
