import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

import formal_admission as gate
import kev_digest as digest

COMMIT = "3" * 40
DAY = "2026-12-02"
REF = f"refs/heads/cisa-admission/v1/{DAY}"
RESULT = {"ref": REF, "object": {"type": "commit", "sha": COMMIT}}


class AdmissionTest(unittest.TestCase):
    def test_only_exact_http_201_authorizes_collection(self):
        for status, body, expected in [
            (201, RESULT, True), (200, RESULT, False), (201, [], False),
            (201, {"ref": REF, "object": {"type": "commit", "sha": "4"*40}}, False),
            (201, {"ref": REF, "object": []}, False), (201, b"x"*16385, False),
        ]:
            with self.subTest(status=status, expected=expected), patch.object(gate, "build_opener") as build:
                opener = build.return_value
                response = MagicMock()
                response.status = status
                response.read.return_value = body if isinstance(body, bytes) else json.dumps(body).encode()
                opener.open.return_value.__enter__.return_value = response
                self.assertEqual(gate.create_date_ref(DAY, COMMIT, "fake"), expected)
                req = opener.open.call_args.args[0]
                self.assertEqual((req.get_method(), req.full_url), ("POST", gate.REF_API))
                self.assertEqual(json.loads(req.data), {"ref": REF, "sha": COMMIT})
                self.assertIsInstance(build.call_args.args[0], digest.NoRedirect)
                opener.open.assert_called_once()

    def test_distinct_rejections_never_retry_or_accept(self):
        for err in (TimeoutError(), HTTPError(gate.REF_API, 422, "duplicate", {}, None),
                    HTTPError(gate.REF_API, 403, "forbidden", {}, None), digest.Invalid("redirect_denied")):
            with self.subTest(error=type(err)), patch.object(gate, "build_opener") as build:
                build.return_value.open.side_effect = err
                self.assertFalse(gate.create_date_ref(DAY, COMMIT, "fake"))
                build.return_value.open.assert_called_once()

    def test_one_call_after_confirmed_admission_only(self):
        for claim, dates, expected, count in [
            (False, [DAY], "not_admitted", 0),
            (True, [DAY, "2026-12-03"], "claimed_day_elapsed", 0),
            (True, [DAY,DAY], "unchanged", 1),
        ]:
            with self.subTest(expected=expected), TemporaryDirectory() as tmp:
                source = Path(tmp) / "known-good.json"
                source.touch()
                with patch.dict(os.environ, {"KEV_GITHUB_REF_TOKEN": "fake"}), \
                        patch.object(gate, "local_day", side_effect=dates), \
                        patch.object(gate, "create_date_ref", return_value=claim) as writes, \
                        patch.object(gate.formal_collect, "collect", return_value={"outcome":"unchanged"}) as fetch:
                    outcome = gate.run(source, Path(tmp) / "result", COMMIT)
                    self.assertEqual(outcome, {"day": DAY, "outcome": expected})
                    self.assertEqual(fetch.call_count, count)
                    writes.assert_called_once_with(DAY, COMMIT, "fake")
                    self.assertNotIn("KEV_GITHUB_REF_TOKEN", os.environ)


if __name__ == "__main__":
    unittest.main()
