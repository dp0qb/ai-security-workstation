from contextlib import closing
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import kev_digest as kev
import ops_runner as runner


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((Path(__file__).parent / "fixtures/baseline.json").read_bytes())
        self.document.update(catalogVersion="2020.01.02", dateReleased="2020-01-02T00:00:00Z")
        self.raw = kev.canonical(self.document).encode()
        with closing(kev.connect(":memory:")) as db:
            db.execute("INSERT INTO queue(source) VALUES (?)", (kev.CURRENT,))
            kev.process(db, current_bytes=self.raw)
            self.previous = kev.checkpoint(db)

    def render(self, raw):
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        with patch.object(kev, "download", side_effect=AssertionError):
            return runner.render(raw, self.previous, blob, hashlib.sha256(raw).hexdigest())

    def test_progress_and_replay(self):
        self.assertEqual(json.loads(self.render(self.raw)["checkpoint.json"]), self.previous)
        with self.assertRaisesRegex(kev.Invalid, "conflicting_release"):
            self.render(self.raw + b" ")
        self.document.update(catalogVersion="2020.01.01", dateReleased="2020-01-01T00:00:00Z")
        with self.assertRaisesRegex(kev.Invalid, "stale_release"):
            self.render(kev.canonical(self.document).encode())
        self.document.update(catalogVersion="2020.01.03", dateReleased="2020-01-03T00:00:00Z")
        raw = kev.canonical(self.document).encode()
        outputs = self.render(raw)
        self.previous = json.loads(outputs["checkpoint.json"])
        self.assertEqual(self.previous["queue_cursor"], 2)
        self.assertEqual(self.render(raw), outputs)
        with closing(kev.connect(":memory:")) as db:
            kev.restore(db, self.previous)
            self.assertEqual(kev.report(db, 2), outputs["latest.zh-TW.md"])
            self.assertEqual(kev.canonical(kev.checkpoint(db)) + "\n", outputs["checkpoint.json"])

    def test_hashes_and_queue(self):
        blob = hashlib.sha1(f"blob {len(self.raw)}\0".encode() + self.raw).hexdigest()
        sha = hashlib.sha256(self.raw).hexdigest()
        for identifiers in ((blob, "0"*64), ("0"*40, sha)):
            with self.assertRaisesRegex(kev.Invalid, "catalog_hash_mismatch"):
                runner.render(self.raw, self.previous, *identifiers)
        self.previous.update(queue_cursor=2, jobs=[
            {"id": 2, "source": kev.CURRENT, "status": "pending", "errors": []}])
        with self.assertRaisesRegex(kev.Invalid, "requires_clean_v3"):
            self.render(self.raw)


class ReceiptCliTest(unittest.TestCase):
    setUp = RunnerTest.setUp
    render = RunnerTest.render

    def cli(self, raw, checkpoint, prior, observed_at, *, mode="rehearsal", proof_overrides=None):
        import subprocess
        import sys
        import tempfile
        import shutil

        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        sha = hashlib.sha256(raw).hexdigest()
        proof = {"source": kev.CURRENT, "observed_utc": observed_at,
                 "git_blob": blob, "raw_sha256": sha}
        proof.update(proof_overrides or {})
        with tempfile.TemporaryDirectory() as temporary:
            staging = Path(temporary)
            (staging / runner.CATALOG).write_bytes(raw)
            (staging / "checkpoint.json").write_bytes(checkpoint)
            (staging / "prior-manifest.json").write_bytes(prior)
            (staging / "collection-proof.json").write_text(kev.canonical(proof) + "\n", encoding="utf-8")
            result = subprocess.run([
                sys.executable, "-B", str(Path(runner.__file__).resolve()), "--git-blob", blob,
                "--raw-sha256", sha, "--receipt-mode", mode, "--code-sha", "a" * 40,
                "--state-base-sha", "b" * 40,
            ], cwd=staging, capture_output=True, text=True)
        if result.returncode:
            return result.returncode, json.loads(result.stdout)
        candidate = Path(result.stdout.strip())
        try:
            return result.returncode, {f.name: f.read_bytes() for f in candidate.iterdir()}
        finally:
            shutil.rmtree(candidate)

    def setup_inputs(self):
        checkpoint = (kev.canonical(self.previous) + "\n").encode()
        prior = self.render(self.raw)
        manifest = json.loads(prior["manifest.json"])
        manifest.update(local_date_utc8="2020-01-02", run_id="legacy-rehearsal")
        prior_bytes = (kev.canonical(manifest) + "\n").encode()
        entry = dict(self.document["vulnerabilities"][0], cveID="CVE-2099-1003")
        self.document["vulnerabilities"].append(entry)
        self.document["count"] += 1
        self.document.update(catalogVersion="2020.01.03", dateReleased="2020-01-03T00:00:00Z")
        return kev.canonical(self.document).encode(), checkpoint, prior_bytes

    def test_daily_receipt_two_days_and_replay(self):
        raw, checkpoint, prior = self.setup_inputs()
        exit_code, first = self.cli(raw, checkpoint, prior, "2020-01-03T00:00:00Z")
        self.assertEqual(exit_code, 0, first)
        first_manifest = json.loads(first["manifest.json"])
        self.assertEqual(first_manifest["run_id"], "rehearsal-kev-2020-01-03")
        self.assertEqual(first_manifest["counts"], {"total": 3, "new": 1, "changed": 0, "removed": 0})
        self.assertFalse(first_manifest["report_reused"])
        exit_code, second = self.cli(raw, first["checkpoint.json"],
                                     first["manifest.json"], "2020-01-03T16:00:00Z")
        self.assertEqual(exit_code, 0, second)
        second_manifest = json.loads(second["manifest.json"])
        self.assertEqual(second_manifest["run_id"], "rehearsal-kev-2020-01-04")
        self.assertEqual(second_manifest["counts"], {"total": 3, "new": 0, "changed": 0, "removed": 0})
        self.assertTrue(second_manifest["report_reused"])
        for filename in ("checkpoint.json", "latest.zh-TW.md"):
            self.assertEqual(first[filename], second[filename])
        self.assertEqual(json.loads(second["checkpoint.json"])["queue_cursor"], 2)
        self.assertNotEqual(first_manifest["collection_proof_sha256"], second_manifest["collection_proof_sha256"])
        for prior_run, proof_timestamp in (
                (first, "2020-01-03T00:01:00Z"), (second, "2020-01-03T16:01:00Z")):
            exit_code, replay = self.cli(raw, prior_run["checkpoint.json"],
                                          prior_run["manifest.json"], proof_timestamp)
            self.assertEqual(exit_code, 0, replay)
            self.assertEqual(replay, prior_run)
        with closing(kev.connect(":memory:")) as db:
            kev.restore(db, json.loads(second["checkpoint.json"]))
            self.assertEqual(kev.report(db, 2).encode(), second["latest.zh-TW.md"])
            self.assertEqual((kev.canonical(kev.checkpoint(db)) + "\n").encode(), second["checkpoint.json"])

    def test_fresh_formal_candidate_is_not_publication(self):
        from datetime import datetime, timezone

        raw, checkpoint, prior = self.setup_inputs()
        now = datetime.now(timezone.utc)
        observed = now.isoformat()
        date = now.astimezone(runner.TAIPEI).date().isoformat()
        exit_code, first = self.cli(raw, checkpoint, prior, observed, mode="formal")
        self.assertEqual(exit_code, 0, first)
        manifest = json.loads(first["manifest.json"])
        self.assertEqual(manifest["run_id"], "kev-" + date)
        self.assertEqual(manifest["status"], "candidate")
        manifest["status"] = "success"
        published = (kev.canonical(manifest) + "\n").encode()
        exit_code, replay = self.cli(raw, first["checkpoint.json"], published, observed, mode="formal")
        self.assertEqual(exit_code, 0, replay)
        self.assertEqual(replay["manifest.json"], published)

    def test_fail_closed_on_stale_proof_and_collisions(self):
        raw, checkpoint, prior = self.setup_inputs()
        observed = "2020-01-03T00:00:00Z"
        self.assertEqual(self.cli(raw, checkpoint, prior, observed, mode="formal"),
                         (1, {"error": "stale_collection_proof"}))
        self.assertEqual(self.cli(raw, checkpoint, prior, observed, proof_overrides={"git_blob": "0" * 40}),
                         (1, {"error": "collection_proof_mismatch"}))
        wrong_prior = json.loads(prior)
        wrong_prior["report_sha256"] = "0" * 64
        self.assertEqual(self.cli(raw, checkpoint, kev.canonical(wrong_prior).encode(), observed),
                         (1, {"error": "prior_outputs_mismatch"}))
        first_status, first = self.cli(raw, checkpoint, prior, observed)
        self.assertEqual(first_status, 0, first)
        self.document.update(catalogVersion="2020.01.04", dateReleased="2020-01-04T00:00:00Z")
        newer_raw = kev.canonical(self.document).encode()
        self.assertEqual(self.cli(newer_raw, first["checkpoint.json"], first["manifest.json"], observed),
                         (1, {"error": "same_day_receipt_conflict"}))
