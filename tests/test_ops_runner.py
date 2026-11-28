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
