"""Run with Python 3 and OpenSSL 3.5. JSON evidence goes to stdout."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


def run(*args):
    result = subprocess.run(["openssl", *args], capture_output=True, text=True,
                            env={**os.environ, "LC_ALL": "C"})
    return dict(argv=result.args, exit=result.returncode, stdout=result.stdout, stderr=result.stderr)


def setup(*args):
    record = run(*args)
    if record["exit"]:
        raise RuntimeError(record)
    return record


def make_request(name, common_name, *extra):
    setup("req", "-new", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
          "-noenc", "-keyout", name + ".key", "-subj", "/CN=" + common_name,
          "-out", name + ".pem", *extra)


def study():
    for root in ("issuer", "other"):
        make_request(root, root + " fixture CA", "-x509", "-days", "30",
                     "-addext", "basicConstraints=critical,CA:TRUE",
                     "-addext", "keyUsage=critical,keyCertSign")
    metadata = []
    for service in ("alpha", "beta"):
        make_request(service + "-request", "service fixture")
        Path("extensions").write_text("basicConstraints=critical,CA:FALSE\n"
            "keyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n"
            f"subjectAltName=DNS:{service}.test\n")
        setup("x509", "-req", "-in", service + "-request.pem", "-CA", "issuer.pem",
              "-CAkey", "issuer.key", "-days", "2", "-extfile", "extensions",
              "-out", service + ".pem")
        metadata.append(setup("x509", "-in", service + ".pem", "-noout", "-dates",
                              "-issuer", "-ext", "subjectAltName", "-fingerprint", "-sha256"))
    t = int(time.time()) + 1
    cases = [
        ("alpha baseline", "alpha", "alpha", "issuer", t, 0, ""),
        ("beta baseline", "beta", "beta", "issuer", t, 0, ""),
        ("beta chain and purpose", "beta", None, "issuer", t, 0, ""),
        ("alpha configured with beta certificate", "beta", "alpha", "issuer", t, 2, "error 62 at 0 depth"),
        ("alpha with unrelated trust anchor", "alpha", "alpha", "other", t, 2, "error 20 at 0 depth"),
        ("alpha after leaf expiry", "alpha", "alpha", "issuer", t + 3*86400, 2, "error 10 at 0 depth"),
    ]
    checks = []
    for label, leaf, host, root, observation, code, diagnostic in cases:
        args = ["verify", "-trusted", root + ".pem", "-purpose", "sslserver", "-attime", str(observation)]
        if host:
            args.extend(["-verify_hostname", host + ".test"])
        record = run(*args, leaf + ".pem")
        checks.append(dict(label=label, **record))
        if record["exit"] != code or diagnostic not in record["stderr"]:
            raise RuntimeError(checks)
    return dict(version=setup("version"), certificates=metadata, checks=checks)


if __name__ == "__main__":
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        evidence = study()
    print(json.dumps(evidence, indent=2))
