"""Run from the repository root. All URLs printed in reports are fixture metadata."""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
import kev_digest as kev
import patch_decisions as decisions

instant = dt.datetime.fromisoformat("2099-01-03T01:00:00+00:00")


class Clock(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls.fromtimestamp(instant.timestamp(), tz)


def invoke(module, *args):
    with patch.object(sys, "argv", [module.__name__ + ".py", *args]):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = module.main()
        print(json.dumps(dict(argv=sys.argv, stdout=stdout.getvalue(), stderr=stderr.getvalue(),
                              exit=code or 0), ensure_ascii=False))
        assert not code


def run():
    global instant
    document = json.loads((root / "tests/fixtures/baseline.json").read_bytes())
    document.update(catalogVersion="2099.01.02", dateReleased="2099-01-02T18:00:00Z")
    # Match the fixed inventory's fictional ticketing system. Preserve the fixture dates.
    for row in document["vulnerabilities"]:
        row.update(vendorProject="Example Fixture", product="Synthetic Ticketing")
    raw = kev.canonical(document).encode()
    Path("catalog.json").write_bytes(raw)
    print("Synthetic fixture; all source links simulated. No network access.")
    with patch.object(kev, "download", return_value=raw):
        invoke(kev, "--db", "sample.db", "enqueue", "--public", "current")
        invoke(kev, "--db", "sample.db", "run")
    invoke(kev, "--db", "sample.db", "checkpoint", "--output", "proof.json")
    results = []
    for day, zone in [(19, "UTC0"), (20, "UTC0"), (21, "UTC0"), (19, "UTC-8")]:
        instant = Clock(2099, 1, day, 18, tzinfo=dt.timezone.utc)
        os.environ["TZ"] = zone
        time.tzset()
        print("UTC", instant.isoformat(), "local", Clock.now().astimezone().isoformat())
        invoke(kev, "--db", "sample.db", "report", "1", "--output", "digest.md")
        invoke(decisions, "--catalog", "catalog.json", "--checkpoint", "proof.json",
               "--output", "decisions.md")
        pair = []
        for filename in ["digest.md", "decisions.md"]:
            data = Path(filename).read_bytes()
            print(filename, hashlib.sha256(data).hexdigest())
            print(data.decode(), end="")
            assert data.count(b"2099-01-20") == 2
            pair.append(data)
        results.append(pair)
    assert all(pair == results[0] for pair in results)
    print("PASS: both complete report files identical across four runs")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp, patch.object(dt, "datetime", Clock):
        os.chdir(temp)
        run()
