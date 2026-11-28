from contextlib import closing
import json
import os
from pathlib import Path
import selectors
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import kev_digest as kev


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


class DigestCLI(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name)
        self.db = self.directory / "digest.sqlite"

    def cli(self, *args, code=0, db=None):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "kev_digest.py"), "--db", str(db or self.db), *map(str, args)],
            capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        if code == 2:
            return proc.stderr
        self.assertFalse(proc.stderr)
        return json.loads(proc.stdout)

    def enqueue(self, name):
        return self.cli("enqueue", "--file", FIXTURES / f"{name}.json")["queue_id"]

    def query(self, sql):
        with sqlite3.connect(self.db) as db:
            return db.execute(sql).fetchall()

    def test_diff_dedup_sanitized_report_checkpoint_and_replay(self):
        self.enqueue("baseline")
        base = self.cli("run")
        self.assertEqual((base["count"], base["new"]), (2, 2))
        self.enqueue("comparison")
        diff = self.cli("run")
        self.assertEqual((diff["new"], diff["changed"], diff["removed"]), (1, 1, 1))
        report = self.directory / "report.md"
        self.cli("report", 2, "--output", report)
        content = report.read_text()
        for suffix in (1001, 1002, 1003):
            self.assertIn(f"CVE-2099-{suffix}", content)
        self.assertIn("實際資產是否受影響", content)
        self.assertNotIn("example.invalid", content)
        saved = self.directory / "checkpoint.json"
        self.cli("checkpoint", "--output", saved)
        self.assertNotIn("example.invalid", saved.read_text())
        self.assertNotIn(str(FIXTURES), saved.read_text())
        fresh = self.directory / "restored.sqlite"
        self.cli("restore", saved, db=fresh)
        reproduced = self.directory / "reproduced.md"
        self.cli("report", 2, "--output", reproduced, db=fresh)
        self.assertEqual(reproduced.read_bytes(), report.read_bytes())
        self.assertEqual(self.cli("enqueue", "--file", FIXTURES / "comparison.json", db=fresh)["queue_id"], 3)
        self.assertEqual(self.cli("run", db=fresh)["outcome"], "unchanged")
        self.enqueue("comparison")
        replay = self.cli("run")
        self.assertEqual((replay["outcome"], replay["new"], replay["changed"], replay["removed"]),
                         ("unchanged", 0, 0, 0))
        self.assertEqual(self.query("SELECT COUNT(*) FROM snapshots"), [(2,)])
        tampered = json.loads(saved.read_text())
        tampered["run"]["changes"]["new"] = []
        saved.write_text(json.dumps(tampered))
        rejected = self.cli("restore", saved, db=self.directory / "rejected.sqlite", code=1)
        self.assertEqual(rejected["error"], "invalid_checkpoint")

    def test_invalid_and_failed_offline_intake_preserve_snapshot_and_retry(self):
        self.enqueue("baseline")
        baseline = self.cli("run")["snapshot"]
        target = self.directory / "sensitive-file-name.json"
        self.cli("enqueue", "--file", target)
        self.assertEqual(self.cli("run", code=1)["error"], "offline_read_failed")
        self.cli("retry", 2)
        target.write_bytes((FIXTURES / "conflict.json").read_bytes())
        self.assertEqual(self.cli("run", code=1)["error"], "conflicting_duplicate_cve")
        status = self.cli("status")
        self.assertNotIn(target.name, json.dumps(status))
        self.assertEqual(self.query("SELECT snapshot FROM current"), [(baseline,)])
        self.assertEqual(self.query("SELECT COUNT(*) FROM snapshots"), [(1,)])
        self.cli("retry", 2)
        self.assertEqual(self.cli("run", code=1)["attempt"], 3)
        self.assertEqual(self.cli("retry", 2, code=1)["error"], "retry_unavailable")

    def test_successful_retry_of_older_job_preserves_high_water_mark(self):
        path = self.directory / "late.json"
        self.cli("enqueue", "--file", path)
        self.cli("run", code=1)
        self.enqueue("baseline")
        self.cli("run")
        path.write_bytes((FIXTURES / "comparison.json").read_bytes())
        self.cli("retry", 1)
        self.assertEqual(self.cli("run")["changed"], 1)
        saved = self.directory / "saved.json"
        self.cli("checkpoint", "--output", saved)
        data = json.loads(saved.read_text())
        self.assertEqual((data["queue_cursor"], data["run"]["queue_id"], data["run"]["attempt"]), (2, 1, 2))
        fresh = self.directory / "restored.sqlite"
        self.cli("restore", saved, db=fresh)
        self.assertEqual(self.cli("enqueue", "--file", path, db=fresh)["queue_id"], 3)

    def test_rejects_unapproved_source_assets_bad_json_and_fifo(self):
        self.assertEqual(self.cli("enqueue", "--public", "https://example.invalid", code=2), "invalid_arguments\n")
        path = self.directory / "bad.json"
        document = json.loads((FIXTURES / "baseline.json").read_bytes())
        document["assets"] = []
        for raw, error in (
            (json.dumps(document).encode(), "invalid_catalog"),
            (b'{"count":0,"count":1}', "duplicate_json_key"),
            (b'not json', "invalid_json"),
        ):
            path.write_bytes(raw)
            self.cli("enqueue", "--file", path)
            self.assertEqual(self.cli("run", code=1)["error"], error)
        fifo = self.directory / "fifo"
        os.mkfifo(fifo)
        self.cli("enqueue", "--file", fifo)
        self.assertEqual(self.cli("run", code=1)["error"], "offline_not_regular")
        with path.open("wb") as stream:
            stream.truncate(kev.LIMIT + 1)
        self.cli("enqueue", "--file", path)
        self.assertEqual(self.cli("run", code=1)["error"], "input_too_large")

    def test_failed_download_preserves_latest_snapshot(self):
        self.enqueue("baseline")
        baseline = self.cli("run")["snapshot"]
        self.cli("enqueue", "--public", "comparison")
        with closing(kev.connect(self.db)) as db, patch.object(kev, "build_opener") as opener:
            opener.return_value.open.side_effect = HTTPError(kev.URLS["comparison"], 503, "hidden", {}, None)
            self.assertEqual(kev.process(db)["error"], "http_503")
            opener.return_value.open.assert_called_once_with(kev.URLS["comparison"], timeout=5)
        self.assertEqual(self.query("SELECT snapshot FROM current"), [(baseline,)])
        with patch.object(kev, "build_opener") as opener:
            with self.assertRaisesRegex(kev.Invalid, "source_denied"):
                kev.download(kev.URLS["comparison"] + "?override=1")
            opener.assert_not_called()
        with self.assertRaisesRegex(kev.Invalid, "redirect_denied"):
            kev.NoRedirect().redirect_request(None, None, None, None, None, "https://example.invalid")

    def run_public(self, *, fail=False, db=None):
        with patch.object(sys, "argv", ["kev_digest.py", "--db", str(db or self.db), "run"]):
            with patch.object(kev, "build_opener") as opener, patch("builtins.print") as output:
                connection = opener.return_value.open
                if fail:
                    connection.side_effect = HTTPError(
                        kev.URLS["comparison"], 503, "secret raw error", {}, None
                    )
                else:
                    raw = (FIXTURES / "comparison.json").read_bytes()
                    response = connection.return_value.__enter__.return_value
                    response.status = 200
                    response.length = len(raw)
                    response.read1.side_effect = [raw, b""]
                self.assertEqual(kev.main(), int(fail))
                connection.assert_called_once_with(kev.URLS["comparison"], timeout=5)
                return json.loads(output.call_args.args[0])

    def test_unfinished_round_trip_retry_limits_and_latest_report(self):
        self.enqueue("comparison")
        snapshot = self.cli("run")["snapshot"]
        self.cli("enqueue", "--public", "comparison")
        self.assertEqual(self.run_public(fail=True)["error"], "http_503")
        self.cli("enqueue", "--public", "comparison")
        self.run_public(fail=True)
        self.cli("retry", 3)
        saved = self.directory / "unfinished.json"
        self.cli("checkpoint", "--output", saved)
        self.assertNotIn("secret raw error", saved.read_text())
        restored = self.directory / "restored.sqlite"
        self.cli("restore", saved, db=restored)
        self.assertEqual(self.cli("status", db=restored), self.cli("status"))
        self.cli("retry", 2, db=restored)
        self.assertEqual(self.run_public(fail=True, db=restored)["attempt"], 2)
        self.assertEqual(self.run_public(db=restored), {
            "queue_id": 3, "attempt": 2, "outcome": "unchanged", "snapshot": snapshot,
            "count": 2, "new": 0, "changed": 0, "removed": 0,
        })
        self.cli("retry", 2, db=restored)
        self.assertEqual(self.run_public(fail=True, db=restored)["attempt"], 3)
        self.assertEqual(self.cli("retry", 2, db=restored, code=1)["error"], "retry_unavailable")
        self.cli("checkpoint", "--output", saved, db=restored)
        next_db = self.directory / "next.sqlite"
        self.cli("restore", saved, db=next_db)
        self.assertEqual(self.cli("status", db=next_db)["queue"], [[2, "failed", 3], [3, "done", 2]])
        self.assertEqual(self.cli("retry", 2, db=next_db, code=1)["error"], "retry_unavailable")
        self.assertEqual(self.cli("enqueue", "--public", "comparison", db=next_db)["queue_id"], 4)
        before, after = self.directory / "before.md", self.directory / "after.md"
        self.cli("report", 3, "--output", before, db=restored)
        self.cli("report", 3, "--output", after, db=next_db)
        self.assertEqual(before.read_bytes(), after.read_bytes())
        with closing(sqlite3.connect(restored)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM snapshots").fetchone(), (1,))

    def test_active_offline_blocks_export_and_unsafe_restore_leaves_database_empty(self):
        self.cli("enqueue", "--file", self.directory / "private.json")
        saved = self.directory / "checkpoint.json"
        saved.write_text("existing output")
        for status in ("pending", "failed"):
            with self.subTest(status=status):
                self.assertEqual(self.cli("checkpoint", "--output", saved, code=1)["error"],
                                 "active_offline_job")
                self.assertEqual(saved.read_text(), "existing output")
            if status == "pending":
                self.cli("run", code=1)

        fresh = self.directory / "fresh.sqlite"
        self.cli("enqueue", "--public", "comparison", db=fresh)
        self.cli("checkpoint", "--output", saved, db=fresh)
        original = saved.read_text()
        rejected = self.directory / "rejected.sqlite"
        for changes in (
            {"id": 2}, {"id": True}, {"source": kev.URLS["comparison"] + "?secret=1"},
            {"source": "offline"}, {"path": "/private.json"}, {"errors": ["raw error"]},
            {"errors": ["http_503"] * 3}, {"status": "failed"},
        ):
            with self.subTest(changes=changes):
                data = json.loads(original)
                data["jobs"][0].update(changes)
                saved.write_text(json.dumps(data))
                self.assertEqual(self.cli("restore", saved, db=rejected, code=1)["error"],
                                 "invalid_checkpoint")
                self.assertEqual(self.cli("status", db=rejected), {"queue": [], "history": []})
        saved.write_text(original)
        self.cli("restore", saved, db=rejected)
        self.assertEqual(self.cli("status", db=rejected)["queue"], [[1, "pending", 0]])
        self.assertEqual(self.cli("restore", saved, db=rejected, code=1)["error"], "database_not_empty")

    def test_committed_public_handoff_matches_legacy_report(self):
        legacy = ROOT / "checkpoints" / "public.json"
        acceptance = ROOT / "checkpoints" / "public-unfinished.json"
        self.cli("restore", legacy)
        self.assertEqual(self.cli("enqueue", "--public", "comparison")["queue_id"], 3)
        self.run_public(fail=True)
        self.assertEqual(self.cli("enqueue", "--public", "comparison")["queue_id"], 4)
        saved = self.directory / "checkpoint.json"
        self.cli("checkpoint", "--output", saved)
        self.assertEqual(saved.read_bytes(), acceptance.read_bytes())
        fresh = self.directory / "restored.sqlite"
        self.cli("restore", acceptance, db=fresh)
        self.assertEqual(self.cli("status", db=fresh), self.cli("status"))
        report = self.directory / "report.md"
        self.cli("report", 2, "--output", report, db=fresh)
        self.assertEqual(report.read_bytes(), (ROOT / "reports" / "public-kev-diff.zh-TW.md").read_bytes())
        data = json.loads(saved.read_text())
        self.assertEqual(len(data["snapshots"][data["run"]["snapshot"]]), 1808)

    def test_killed_worker_rolls_back_and_restarts(self):
        self.enqueue("baseline")
        baseline = self.cli("run")["snapshot"]
        self.enqueue("comparison")
        script = """
import sys
import time
import kev_digest as kev
original = kev.connect
def connect(path):
    db = original(path)
    def pause(sql):
        if sql.startswith("UPDATE queue SET status = 'done'"):
            print("before commit", flush=True)
            time.sleep(60)
    db.set_trace_callback(pause)
    return db
kev.connect = connect
sys.argv = ["kev_digest.py", "--db", sys.argv[1], "run"]
raise SystemExit(kev.main())
"""
        with subprocess.Popen([sys.executable, "-c", script, str(self.db)], cwd=ROOT,
                              stdout=subprocess.PIPE, text=True) as worker:
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(worker.stdout, selectors.EVENT_READ)
                    self.assertTrue(selector.select(timeout=10), "worker did not reach the transaction")
                self.assertEqual(worker.stdout.readline().strip(), "before commit")
            finally:
                worker.kill()
                worker.wait(timeout=5)
        self.assertEqual(self.query("SELECT snapshot FROM current"), [(baseline,)])
        self.assertEqual(self.cli("status")["queue"][1], [2, "pending", 0])
        self.assertEqual(self.cli("run")["attempt"], 1)
        self.assertEqual(self.cli("run")["outcome"], "idle")
