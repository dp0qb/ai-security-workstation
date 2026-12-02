"""Run with python3 run.py. All TLS records travel between local MemoryBIOs."""
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile

REQUEST = b"GET fixture-42\n"
RECEIPT = b"RECEIPT fixture-42\n"


def openssl(*args):
    p = subprocess.run(["openssl", *args], capture_output=True, text=True)
    print(json.dumps(dict(command=list(args), exit=p.returncode,
                          stdout=p.stdout, stderr=p.stderr)), flush=True)
    p.check_returncode()


def fixtures():
    for name in ("issuer", "other", "service"):
        args = ["req", "-new", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
                "-noenc", "-keyout", name + ".key", "-subj", "/CN=" + name + ".test",
                "-out", name + ".pem"]
        if name != "service":
            args += ["-x509", "-days", "2", "-addext", "basicConstraints=critical,CA:TRUE",
                     "-addext", "keyUsage=critical,keyCertSign"]
        openssl(*args)
    Path("extensions").write_text("basicConstraints=critical,CA:FALSE\n"
        "keyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n"
        "subjectAltName=DNS:service.test\n")
    openssl("x509", "-req", "-in", "service.pem", "-CA", "issuer.pem", "-CAkey",
            "issuer.key", "-days", "1", "-extfile", "extensions", "-out", "leaf.pem")


def transfer(source, dest):
    if source.pending:
        dest.write(source.read())


def case(host, root, request):
    client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    client.load_verify_locations(root + ".pem")
    assert client.check_hostname and client.verify_mode == ssl.CERT_REQUIRED
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain("leaf.pem", "service.key")
    ci, co, si, so = [ssl.MemoryBIO() for _ in range(4)]
    c = client.wrap_bio(ci, co, server_hostname=host)
    s = server.wrap_bio(si, so, server_side=True)
    done = [False, False]
    row = dict(host=host, trust=root, request=request.decode().strip(),
               handshake=done, received_requests=0, receipts_sent=0, receipts_delivered=0)
    for _ in range(20):
        for i, (peer, outgoing, dest) in enumerate(((c, co, si), (s, so, ci))):
            if not done[i]:
                try:
                    peer.do_handshake()
                    done[i] = True
                except ssl.SSLWantReadError:
                    pass
                except ssl.SSLCertVerificationError as e:
                    row.update(error=type(e).__name__, side=i, verify_code=e.verify_code,
                               verify_message=e.verify_message)
                    return row
            transfer(outgoing, dest)
        if all(done):
            break
    else:
        raise RuntimeError("handshake iteration limit")
    row["protocol"] = c.version()
    assert c.write(request) == len(request)
    transfer(co, si)
    received = s.read()
    assert received == request
    row["received_requests"] += 1
    if received == REQUEST:
        response = RECEIPT
        row["receipts_sent"] += 1
    else:
        response = b"UNKNOWN fixture\n"
    assert s.write(response) == len(response)
    transfer(so, ci)
    reply = c.read()
    row["reply"] = reply.decode().strip()
    row["receipts_delivered"] += int(reply == RECEIPT)
    return row


def main():
    if not __debug__:
        raise RuntimeError("run without -O")
    os.umask(0o077)
    prev = Path.cwd()
    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        try:
            print(json.dumps(dict(python=sys.version, ssl=ssl.OPENSSL_VERSION)))
            openssl("version")
            fixtures()
            for host, root, request, error, delivered in (
                ("service.test", "issuer", REQUEST, None, 1),
                ("service.test", "issuer", b"GET fixture-99\n", None, 0),
                ("wrong.test", "issuer", REQUEST, 62, 0),
                ("service.test", "other", REQUEST, 20, 0),
            ):
                row = case(host, root, request)
                print(json.dumps(row), flush=True)
                assert row.get("verify_code") == error
                assert row["handshake"] == [error is None] * 2
                assert row["received_requests"] == int(error is None)
                assert row["receipts_sent"] == row["receipts_delivered"] == delivered
                if error:
                    assert row["side"] == 0
                elif not delivered:
                    assert row["reply"] == "UNKNOWN fixture"
        finally:
            os.chdir(prev)
    assert not Path(folder).exists()
    print(json.dumps(dict(temporary_directory_removed=True)))


if __name__ == "__main__":
    main()
