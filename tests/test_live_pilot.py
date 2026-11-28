from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import kev_digest as kev
import patch_decisions as decisions

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "tests" / "fixtures" / "baseline.json"


class LivePilot(unittest.TestCase):
    def test_release_guard_survives_restore_and_preserves_last_good(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.sqlite"
            restored = Path(directory) / "restored.sqlite"
            document = json.loads(BASE.read_bytes())
            document.update(catalogVersion="2020.01.02", dateReleased="2020-01-02T00:00:00Z")
            raw = kev.canonical(document).encode("ascii")

            def queue(db, payload):
                db.execute("INSERT INTO queue(source) VALUES (?)", (kev.CURRENT,))
                with patch.object(kev, "download", return_value=payload):
                    return kev.process(db)

            with closing(kev.connect(original)) as db:
                first = queue(db, raw)
                self.assertEqual(first["outcome"], "imported")
                first_report = kev.report(db, 1)
                self.assertEqual(queue(db, raw)["outcome"], "unchanged")
                self.assertEqual(kev.report(db, 1), first_report)
                saved = kev.checkpoint(db)
                self.assertEqual(saved["version"], 3)

            with closing(kev.connect(restored)) as db:
                kev.restore(db, saved)
                saved_report = kev.report(db, saved["run"]["queue_id"])
                self.assertEqual(queue(db, raw + b" ")["error"], "conflicting_release")
                for release, field, expected in (
                    ("2020-01-01T00:00:00Z", "Demo", "stale_release"),
                    ("2020-01-02T00:00:00Z", "Different", "conflicting_release"),
                    ("invalid", "Demo", "invalid_release"),
                ):
                    document["dateReleased"] = release
                    document["vulnerabilities"][0]["product"] = field
                    self.assertEqual(queue(db, kev.canonical(document).encode("ascii"))["error"], expected)
                    self.assertEqual(kev.live_evidence(db), saved["provenance"])
                    self.assertEqual(db.execute("SELECT snapshot FROM current").fetchone(), (first["snapshot"],))
                db.execute("INSERT INTO queue(source) VALUES (?)", (kev.URLS["baseline"],))
                with patch.object(kev, "download", return_value=raw):
                    self.assertEqual(kev.process(db)["error"], "live_source_required")
                document["dateReleased"] = "2020-01-02T01:00:00Z"
                document["vulnerabilities"][0]["product"] = "New release"
                for version, product, expected in (
                    ("2020.01.02", "Demo", "conflicting_release"),
                    ("2020.01.02", "New release", "conflicting_release"),
                    ("2019.12.31", "New release", "stale_release"),
                    ("2020.02.30", "New release", "invalid_release"),
                    ("2020.1.3", "New release", "invalid_release"),
                ):
                    document.update(catalogVersion=version)
                    document["vulnerabilities"][0]["product"] = product
                    result = queue(db, kev.canonical(document).encode("ascii"))
                    self.assertEqual(result["error"], expected)
                    checked = kev.checkpoint(db)
                    self.assertEqual(checked["jobs"][-1]["errors"], [expected])
                    for field in ("run", "provenance", "snapshots"):
                        self.assertEqual(checked[field], saved[field])
                    self.assertEqual(kev.report(db, saved["run"]["queue_id"]), saved_report)
                self.assertEqual(queue(db, raw)["outcome"], "unchanged")
                document.update(catalogVersion="2020.02.01", dateReleased="2020-02-01T00:00:00Z")
                self.assertEqual(queue(db, kev.canonical(document).encode("ascii"))["outcome"], "imported")

    def test_new_release_matching_and_tampered_bytes(self):
        document = json.loads(BASE.read_bytes())
        document.update(catalogVersion="2020.01.02", dateReleased="2020-01-02T00:00:00Z")
        raw = kev.canonical(document).encode("ascii")
        matches = [
            {"asset": "DEMO-match", "vendor": " ＳＹＮＴＨＥＴＩＣ ", "product": "DEMO"},
            {"asset": "DEMO-nonmatch", "vendor": "Synthetic", "product": "Demo Extended"},
        ]
        with closing(kev.connect(":memory:")) as db:
            db.execute("INSERT INTO queue(source) VALUES (?)", (kev.CURRENT,))
            with patch.object(kev, "download", return_value=raw):
                kev.process(db)
            saved = kev.checkpoint(db)
        output = decisions.render(raw, saved, matches)
        self.assertIn("| DEMO-match |", output)
        self.assertIn("- DEMO-nonmatch", output)
        self.assertNotIn("| DEMO-nonmatch |", output)
        self.assertIn("未評估／未評估／未評估", output)
        self.assertEqual(output, decisions.render(raw, saved, matches))
        with self.assertRaisesRegex(kev.Invalid, "catalog_hash_mismatch"):
            decisions.render(raw + b" ", saved, matches)

    def test_empty_file_argument_fails_without_queueing(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "digest.sqlite"
            result = subprocess.run(
                [sys.executable, str(ROOT / "kev_digest.py"), "--db", str(db), "enqueue", "--file", ""],
                capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["error"], "offline_read_failed")
            self.assertEqual(result.stderr, b"")
            with closing(kev.connect(db)) as conn:
                self.assertIsNone(conn.execute("SELECT id FROM queue").fetchone())
