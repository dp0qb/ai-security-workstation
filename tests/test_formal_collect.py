import contextlib
import json
from pathlib import Path
import ssl
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

import formal_collect
import kev_digest as kev
from test_proxy_connect_retry import connect_timeout, response


def socket_guard(event, _):
    if event.startswith("socket."):
        raise AssertionError("network forbidden during offline verification")


sys.addaudithook(socket_guard)


class FormalCollectTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.input = self.root / "last-good.json"
        self.output = self.root / "out"
        row = dict.fromkeys(kev.FIELDS, "fixture")
        row.update(cveID="CVE-2000-0001", knownRansomwareCampaignUse="Unknown",
                   dateAdded="2000-01-01", dueDate="2000-01-02")
        self.raw = json.dumps(dict(count=1, vulnerabilities=[row], catalogVersion="2000.01.01",
                                   dateReleased="2000-01-01T00:00:00Z")).encode()
        with contextlib.closing(kev.connect(":memory:")) as db, patch.object(kev, "build_opener") as factory:
            factory.return_value.open.return_value = response([self.raw, b""], length=len(self.raw))
            db.execute("INSERT INTO queue(source,path) VALUES (?,NULL)", (kev.CURRENT,))
            self.assertEqual(kev.process(db)["outcome"], "imported")
            self.original = kev.canonical(kev.checkpoint(db))
            self.input.write_text(self.original, encoding="utf8")

    def verify_failed(self, effect, opens):
        with patch.object(kev, "build_opener") as factory, patch.object(kev.time, "sleep"):
            op = factory.return_value.open
            op.side_effect = effect
            outcome = formal_collect.collect(self.input, self.output)
        self.assertEqual(outcome["outcome"], "failed")
        self.assertEqual(outcome["attempt"], 1)
        self.assertEqual(op.call_count, opens)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.input.read_text(), self.original)

    def test_connect_failure_no_outer_retry(self):
        self.verify_failed(lambda *_a, **_kw: connect_timeout(), 2)

    def test_tls_failure_not_retried(self):
        self.verify_failed(URLError(ssl.SSLCertVerificationError(1, "fixture")), 1)

    def test_success_materializes_verified_package(self):
        with patch.object(kev, "build_opener") as factory:
            op = factory.return_value.open
            op.return_value = response([self.raw, b""], length=len(self.raw))
            result = formal_collect.collect(self.input, self.output)
        self.assertEqual(op.call_count, 1)
        self.assertEqual(result["outcome"], "unchanged")
        self.assertEqual(json.loads((self.output / "result.json").read_text()), result)
        self.assertEqual({p.name for p in self.output.iterdir()}, {"checkpoint.json", "result.json", "report.md"})
        self.assertEqual(self.input.read_text(), self.original)

    def test_reject_existing_output_before_network(self):
        self.output.mkdir()
        with patch.object(kev, "build_opener") as factory:
            with self.assertRaisesRegex(kev.Invalid, "formal_output_exists"):
                formal_collect.collect(self.input, self.output)
            factory.assert_not_called()

    def test_reject_pending_work_before_network(self):
        with contextlib.closing(kev.connect(":memory:")) as db:
            kev.restore(db, json.loads(self.original))
            db.execute("INSERT INTO queue(source,path) VALUES (?, NULL)", (kev.CURRENT,))
            self.input.write_text(kev.canonical(kev.checkpoint(db)))
        with patch.object(kev, "build_opener") as factory:
            with self.assertRaisesRegex(kev.Invalid, "formal_pending_conflict"):
                formal_collect.collect(self.input, self.output)
            factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
