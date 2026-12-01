"""Candidate retry policy; mock native CONNECT and response I/O, no network."""
from contextlib import contextmanager
import errno
from http.client import HTTPConnection
import socket
import ssl
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import kev_digest as kev


def connect_timeout():
    channel = HTTPConnection("proxy.example.invalid")
    channel.set_tunnel("artifact.example.invalid")
    channel.sock = MagicMock()
    channel.sock.makefile.side_effect = TimeoutError("private fixture")
    try:
        channel._tunnel()
    except TimeoutError as err:
        raise URLError(err) from err


@contextmanager
def response(reads, *, length=2):
    stream = MagicMock(status=200, length=length)
    stream.read1.side_effect = reads
    yield stream


class ProxyRetryCase(unittest.TestCase):
    def test_baseline_uses_single_request_and_candidate_recovers(self):
        clock = [0.]
        for enabled in (False, True):
            clock[0] = 0
            seen = []
            def open_url(*args, **kwargs):
                if len(seen) == 0:
                    seen.append("connect")
                    clock[0] = 5.
                    connect_timeout()
                seen.append("successful fresh request")
                return response([b"ok", b""])
            def cooloff(seconds):
                clock[0] += seconds
            with patch.object(kev.time, "monotonic", side_effect=lambda: clock[0]), patch.object(kev.time, "sleep", side_effect=cooloff) as sleep, patch.object(kev, "build_opener") as make:
                make.return_value.open.side_effect = open_url
                observed = MagicMock()
                if enabled:
                    self.assertEqual(kev.download(kev.CURRENT, proxy_connect_retry=True, retry_observer=observed), b"ok")
                    self.assertEqual(len(seen), 2)
                    sleep.assert_called_once_with(.1)
                    observed.assert_called_once()
                    self.assertEqual(observed.call_args.args[0]["stage"], "proxy_connect")
                else:
                    with self.assertRaisesRegex(kev.Invalid, "^download_failed$"):
                        kev.download(kev.CURRENT, retry_observer=observed)
                    self.assertEqual(len(seen), 1)
                    sleep.assert_not_called()
                    observed.assert_not_called()
                self.assertEqual(make.call_count, len(seen))
                for call in make.call_args_list:
                    self.assertIsInstance(call.args[0], kev.NoRedirect)
                for call in make.return_value.open.call_args_list:
                    self.assertEqual(call.args, (kev.CURRENT,))
                    self.assertEqual(call.kwargs, {"timeout": 5})

    def test_double_connect_timeout_tries_twice_only(self):
        with patch.object(kev, "build_opener") as make, patch.object(kev.time, "sleep") as sleep:
            make.return_value.open.side_effect = lambda *a, **k: connect_timeout()
            with self.assertRaisesRegex(kev.Invalid, "^download_failed$") as got:
                kev.download(kev.CURRENT, proxy_connect_retry=True)
            self.assertEqual(got.exception.download_diagnostic["stage"], "proxy_connect")
            self.assertEqual(make.return_value.open.call_count, 2)
            self.assertEqual(sleep.call_count, 1)

    def test_insufficient_budget_refuses_retry_before_cooloff(self):
        with patch.object(kev.time, "monotonic", side_effect=[0., 25., 25.]), patch.object(kev.time, "sleep") as sleep, patch.object(kev, "build_opener") as make:
            make.return_value.open.side_effect = lambda *a, **k: connect_timeout()
            with self.assertRaisesRegex(kev.Invalid, "^download_failed$"):
                kev.download(kev.CURRENT, proxy_connect_retry=True)
            make.return_value.open.assert_called_once()
            sleep.assert_not_called()

    def test_cooloff_overshoot_refuses_retry_and_does_not_emit_event(self):
        with patch.object(kev.time, "monotonic", side_effect=[0., 24., 24., 25.1]), patch.object(kev.time, "sleep") as sleep, patch.object(kev, "build_opener") as make:
            make.return_value.open.side_effect = lambda *a, **k: connect_timeout()
            observer = MagicMock()
            with self.assertRaisesRegex(kev.Invalid, "^download_failed$"):
                kev.download(kev.CURRENT, proxy_connect_retry=True, retry_observer=observer)
            make.return_value.open.assert_called_once()
            sleep.assert_called_once()
            observer.assert_not_called()

    def test_retry_shares_original_deadline_in_body(self):
        clock = [0.]
        def open_url(*a, **k):
            if clock[0] == 0.:
                clock[0] = 5.
                connect_timeout()
            def next_chunk():
                clock[0] = 30.1
                return b"ok"
            return late_response(next_chunk)
        @contextmanager
        def late_response(next_chunk):
            r = MagicMock(status=200, length=2)
            r.read1.side_effect = lambda _n: next_chunk()
            yield r
        with patch.object(kev.time, "monotonic", side_effect=lambda: clock[0]), patch.object(kev.time, "sleep"), patch.object(kev, "build_opener") as make:
            make.return_value.open.side_effect = open_url
            with self.assertRaisesRegex(kev.Invalid, "^download_timeout$"):
                kev.download(kev.CURRENT, proxy_connect_retry=True)
            self.assertEqual(make.return_value.open.call_count, 2)

    def test_never_retries_other_transport_or_http_failures(self):
        cases = [
            URLError(socket.gaierror(socket.EAI_NONAME, "sanitized")),
            URLError(ssl.SSLCertVerificationError(1, "sanitized")),
            HTTPError(kev.CURRENT, 503, "sanitized", {}, None),
            TimeoutError("unknown request phase"),
            ConnectionResetError(errno.ECONNRESET, "sanitized"),
            URLError("untyped failure")
        ]
        for exc in cases:
            with self.subTest(exc=type(exc)), patch.object(kev, "build_opener") as make, patch.object(kev.time, "sleep") as sleep:
                make.return_value.open.side_effect = exc
                with self.assertRaises(kev.Invalid):
                    kev.download(kev.CURRENT, proxy_connect_retry=True)
                make.return_value.open.assert_called_once()
                sleep.assert_not_called()

    def test_never_retries_at_body_timeout_or_redirect(self):
        for effect in (lambda: response([TimeoutError("body")]), lambda: response([b"a", b""]), lambda: response([],length=kev.LIMIT+1)):
            with patch.object(kev, "build_opener") as make, patch.object(kev.time, "sleep") as sleep:
                make.return_value.open.return_value = effect()
                with self.assertRaises(kev.Invalid):
                    kev.download(kev.CURRENT, proxy_connect_retry=True)
                make.return_value.open.assert_called_once()
                sleep.assert_not_called()
        with patch.object(kev, "build_opener") as make, patch.object(kev.time, "sleep") as sleep:
            make.return_value.open.side_effect = kev.Invalid("redirect_denied")
            with self.assertRaisesRegex(kev.Invalid, "^redirect_denied$"):
                kev.download(kev.CURRENT, proxy_connect_retry=True)
            make.return_value.open.assert_called_once()
            sleep.assert_not_called()

    def test_queue_attempt_already_retried_is_not_eligible(self):
        with kev.connect(":memory:") as db, patch.object(kev, "download") as download:
            db.execute("INSERT INTO queue(source, status, attempts) VALUES (?, 'pending', 1)", (kev.CURRENT,))
            download.side_effect = kev.Invalid("download_failed")
            actual = kev.process(db, proxy_connect_retry=True)
            self.assertEqual(actual["attempt"], 2)
            download.assert_called_once_with(kev.CURRENT)
