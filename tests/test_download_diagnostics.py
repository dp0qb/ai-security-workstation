"""Offline controls: no socket or external endpoint is contacted."""
import contextlib
import errno
from http.client import HTTPConnection, IncompleteRead
from io import StringIO
import json
import socket
import ssl
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
from pathlib import Path
from urllib.error import HTTPError, URLError

import kev_digest as kev


class DownloadDiagnostics(unittest.TestCase):
    def test_safe_transport_classifications(self):
        cert = ssl.SSLCertVerificationError(1, "fixture-secret")
        cert.verify_code = 62
        cases = (
            (URLError(socket.gaierror(socket.EAI_NONAME, "fixture-secret")),
             "dns", "resolution", socket.EAI_NONAME),
            (URLError(cert), "tls", "certificate", 62),
            (URLError(ssl.SSLCertVerificationError(1, "fixture-secret")),
             "tls", "certificate", None),
            (URLError(ssl.SSLError(1, "fixture-secret")), "tls", "ssl", 1),
            (ConnectionResetError(errno.ECONNRESET, "fixture-secret"),
             "request_open", "connection_reset", errno.ECONNRESET),
            (TimeoutError(errno.ETIMEDOUT, "fixture-secret"),
             "request_open", "timeout", errno.ETIMEDOUT),
            (URLError("fixture-secret"), "request_open", "url_transport", None),
        )
        for raised, phase, category, code in cases:
            with self.subTest(category=category), patch.object(kev, "build_opener") as opener:
                opener.return_value.open.side_effect = raised
                with self.assertRaisesRegex(kev.Invalid, "^download_failed$") as got:
                    kev.download(kev.CURRENT)
                obj = got.exception.download_diagnostic
                self.assertEqual(obj["stage"], phase)
                self.assertEqual(obj["category"], category)
                self.assertEqual(obj.get("code"), code)
                self.assertGreaterEqual(obj["elapsed_ms"], 0)
                self.assertNotIn("fixture-secret", json.dumps(obj))
                self.assertIsInstance(opener.call_args.args[0], kev.NoRedirect)
                opener.return_value.open.assert_called_once_with(kev.CURRENT, timeout=5)

    def test_proxy_connect_timeout_from_stdlib_frames_only(self):
        c = HTTPConnection("proxy.example.invalid")
        c.set_tunnel("origin.example.invalid")
        c.sock = MagicMock()
        c.sock.makefile.side_effect = TimeoutError("fixture-secret")

        def no_network(*args, **kwargs):
            try:
                c._tunnel()
            except TimeoutError as exc:
                raise URLError(exc) from exc

        with patch.object(kev, "build_opener") as opener:
            opener.return_value.open.side_effect = no_network
            with self.assertRaisesRegex(kev.Invalid, "^download_failed$") as got:
                kev.download(kev.CURRENT)
        diag = got.exception.download_diagnostic
        self.assertEqual((diag["stage"], diag["category"]), ("proxy_connect", "timeout"))
        self.assertEqual(set(diag), {"stage", "category", "elapsed_ms"})

    def test_http_error_close_and_code_without_message_or_headers(self):
        with patch.object(kev, "build_opener") as opener:
            response = MagicMock()
            exc = HTTPError(kev.CURRENT, 503, "fixture-secret",
                            {"X-Secret": "fixture-secret"}, response)
            opener.return_value.open.side_effect = exc
            with self.assertRaisesRegex(kev.Invalid, "^http_503$") as got:
                kev.download(kev.CURRENT)
            diag = got.exception.download_diagnostic
            self.assertEqual((diag["stage"], diag["category"], diag["code"]),
                             ("response_headers", "http_status", 503))
            self.assertNotIn("fixture-secret", json.dumps(diag))
            response.close.assert_called_once()

    def fake_response(self, length, reads):
        response = MagicMock(status=200, length=length)
        response.read1.side_effect = reads
        opener = patch.object(kev, "build_opener")
        mock = self.enterContext(opener)
        mock.return_value.open.return_value.__enter__.return_value = response
        return response

    def test_short_body_or_protocol_incomplete(self):
        for reads, public in (([b"ab", b""], "incomplete_download"),
                              ([IncompleteRead(b"fixture-secret", 4)], "download_failed")):
            with self.subTest(public=public):
                self.fake_response(6, reads)
                with self.assertRaisesRegex(kev.Invalid, "^"+public+"$") as got:
                    kev.download(kev.CURRENT)
                diag = got.exception.download_diagnostic
                self.assertEqual((diag["stage"], diag["category"]), ("response_body", "incomplete"))
                self.assertNotIn("fixture-secret", json.dumps(diag))

    def test_body_reset_classified_at_read(self):
        self.fake_response(2, [ConnectionResetError(errno.ECONNRESET, "secret")])
        with self.assertRaisesRegex(kev.Invalid, "^download_failed$") as got:
            kev.download(kev.CURRENT)
        self.assertEqual(got.exception.download_diagnostic["stage"], "response_body")
        self.assertEqual(got.exception.download_diagnostic["code"], errno.ECONNRESET)

    def test_body_deadline_and_size_unchanged(self):
        self.fake_response(2, [b"ab", b""])
        with patch.object(kev.time, "monotonic", side_effect=[100, 101, 130, 130]):
            with self.assertRaisesRegex(kev.Invalid, "^download_timeout$") as got:
                kev.download(kev.CURRENT)
        self.assertEqual(got.exception.download_diagnostic["category"], "timeout")
        response = self.fake_response(kev.LIMIT + 1, [])
        with self.assertRaisesRegex(kev.Invalid, "^input_too_large$") as got:
            kev.download(kev.CURRENT)
        self.assertEqual(got.exception.download_diagnostic["category"], "size_limit")
        response.read1.assert_not_called()

    def test_source_and_default_no_diagnostics(self):
        with patch.object(kev, "build_opener") as opener:
            with self.assertRaisesRegex(kev.Invalid, "^source_denied$"):
                kev.download(kev.CURRENT+"?changed=1")
            opener.assert_not_called()
        results = []
        with TemporaryDirectory() as d:
            for args in ([], ["--download-diagnostics"]):
                opts = ["kev_digest.py", "--db", str(Path(d) / ("db"+str(len(args))))]
                with patch.object(sys, "argv", opts+["enqueue", "--public", "current"]), contextlib.redirect_stdout(StringIO()):
                    self.assertEqual(kev.main(), 0)
                out, err = StringIO(), StringIO()
                cause = URLError(socket.gaierror(socket.EAI_NONAME, "fixture-secret"))
                with patch.object(sys, "argv", opts+["run"]+args), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), patch.object(kev,"build_opener") as op:
                    op.return_value.open.side_effect=cause
                    self.assertEqual(kev.main(), 1)
                results.append(json.loads(out.getvalue()))
                if args:
                    self.assertEqual(json.loads(err.getvalue())["category"], "resolution")
                    self.assertNotIn("fixture-secret",err.getvalue())
                else:
                    self.assertEqual(err.getvalue(), "")
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0]["error"], "download_failed")


if __name__ == "__main__":
    unittest.main()
