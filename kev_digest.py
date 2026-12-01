"""Import and compare public CISA KEV catalog snapshots."""
import argparse
from contextlib import closing, contextmanager
import datetime as dt
import errno
import hashlib
from http.client import HTTPConnection, HTTPException, IncompleteRead, RemoteDisconnected
import json
import os
from pathlib import Path
import re
import socket
import sqlite3
import ssl
import stat
import sys
import tempfile
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, build_opener

BASE = "51e0a777743fa06957afbaeb280f8735d292c1be"
NEXT = "2e72167134c741e68926dacbbb632ab543b28f13"
URLS = {
    name: f"https://raw.githubusercontent.com/cisagov/kev-data/{ref}/known_exploited_vulnerabilities.json"
    for name, ref in (("baseline", BASE), ("comparison", NEXT), ("current", "develop"))
}
CURRENT = URLS["current"]
PINNED_RELEASES = {
    "9ccbf0a3814a872409b6037abc072f7f8a7a492050159c7bd9fd032315dd5b7a":
        "2026-11-25T19:48:12.434400+00:00",
    "af9f6e6d370e2943db8bafb5e55b9c41043d7ed544b3d47293ecfaf8c03ecc89":
        "2026-11-27T18:03:12.573300+00:00",
}
SOURCES = {*URLS.values(), "offline"}
LIMIT = 8 * 1024 * 1024
DOWNLOAD_BUDGET_SECONDS = 30
DOWNLOAD_SOCKET_TIMEOUT_SECONDS = 5
PROXY_RETRY_COOLOFF_SECONDS = 0.1
MAX_ROWS = 10000
MAX_ATTEMPTS = 3
CVE = re.compile(r"CVE-[0-9]{4}-[0-9]{4,19}")
HASH = re.compile(r"[a-f0-9]{64}")
FIELDS = ("vendorProject", "product", "vulnerabilityName", "shortDescription", "requiredAction", "notes")
CATALOG_KEYS = {"catalogVersion", "count", "dateReleased", "title", "vulnerabilities"}
RECORD_KEYS = {
    *FIELDS, "cveID", "cwes", "dateAdded", "dueDate", "forensicTriage",
    "knownRansomwareCampaignUse",
}
RANSOMWARE = {"Known", "Unknown"}
PUBLIC_ERRORS = {
    "redirect_denied", "input_too_large", "download_timeout", "incomplete_download",
    "download_failed", "duplicate_json_key", "invalid_json", "invalid_catalog",
    "invalid_catalog_count", "invalid_record", "invalid_cve", "invalid_ransomware_status",
    "invalid_catalog_field", "invalid_cwe", "invalid_date", "conflicting_duplicate_cve",
    "invalid_release", "stale_release", "conflicting_release", "live_source_required",
}


class Invalid(ValueError):
    """An input or operation rejected using a fixed diagnostic code."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Invalid("redirect_denied")


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Invalid("duplicate_json_key")
        result[key] = value
    return result


def reject_constant(_):
    raise Invalid("invalid_json")


def decode(raw):
    try:
        return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, Invalid):
            raise
        raise Invalid("invalid_json") from None


def offline(path):
    try:
        # Open nonblocking so a FIFO cannot stall the queue before fstat rejects it.
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise Invalid("offline_not_regular")
            if info.st_size > LIMIT:
                raise Invalid("input_too_large")
            data = stream.read(LIMIT + 1)
    except OSError:
        raise Invalid("offline_read_failed") from None
    if len(data) > LIMIT:
        raise Invalid("input_too_large")
    return data


def download_error(started, stage, category, code=None):
    """Allowlisted labels and numeric signals only; never serialize exceptions."""
    result = {"stage": stage, "category": category,
              "elapsed_ms": round((time.monotonic() - started) * 1000, 3)}
    if type(code) is int:
        result["code"] = code
    return result


def in_proxy_connect(exc):
    """Recognize a stdlib CONNECT phase without logging any traceback data."""
    if not isinstance(exc, BaseException):
        return False
    trace = exc.__traceback__
    tunnel = getattr(HTTPConnection._tunnel, "__code__", None)
    while tunnel is not None and trace:
        if trace.tb_frame.f_code is tunnel:
            return True
        trace = trace.tb_next
    return False


def transport_error(started, stage, exc):
    reason = exc.reason if isinstance(exc, URLError) else exc
    code = getattr(reason, "errno", None)
    if stage == "request_open" and (in_proxy_connect(reason) or in_proxy_connect(exc)):
        stage = "proxy_connect"
    if isinstance(reason, socket.gaierror):
        return download_error(started, "dns", "resolution", code)
    if isinstance(reason, ssl.SSLCertVerificationError):
        return download_error(started, "tls", "certificate", getattr(reason, "verify_code", None))
    if isinstance(reason, ssl.SSLError):
        return download_error(started, "tls", "ssl", code)
    if isinstance(reason, IncompleteRead):
        return download_error(started, stage, "incomplete")
    if isinstance(reason, RemoteDisconnected):
        return download_error(started, stage, "peer_disconnected")
    if isinstance(reason, TimeoutError) or code == errno.ETIMEDOUT:
        return download_error(started, stage, "timeout", code)
    if isinstance(reason, ConnectionResetError) or code == errno.ECONNRESET:
        return download_error(started, stage, "connection_reset", code)
    if code in (errno.ECONNREFUSED, errno.ENETUNREACH, errno.EHOSTUNREACH):
        return download_error(started, stage, "connectivity", code)
    category = ("http_protocol" if isinstance(reason, HTTPException)
                else "io" if isinstance(reason, OSError) else "url_transport")
    return download_error(started, stage, category, code)


def download(url, *, proxy_connect_retry=False, retry_observer=None):
    if url not in URLS.values():
        raise Invalid("source_denied")
    started = time.monotonic()
    deadline = started + DOWNLOAD_BUDGET_SECONDS
    try:
        return _download_once(url, started, deadline)
    except Invalid as failure:
        diagnostic = getattr(failure, "download_diagnostic", {})
        if not (proxy_connect_retry and str(failure) == "download_failed"
                and diagnostic.get("stage") == "proxy_connect"
                and diagnostic.get("category") == "timeout"):
            raise
        # During CONNECT there is no origin TLS session or response body to reuse.
        # Admit a fresh attempt only if the original deadline can still cover it.
        if deadline - time.monotonic() < PROXY_RETRY_COOLOFF_SECONDS + DOWNLOAD_SOCKET_TIMEOUT_SECONDS:
            raise
        time.sleep(PROXY_RETRY_COOLOFF_SECONDS)
        if deadline - time.monotonic() < DOWNLOAD_SOCKET_TIMEOUT_SECONDS:
            raise
    try:
        return _download_once(url, started, deadline)
    finally:
        if retry_observer is not None:
            retry_observer(diagnostic)


def _download_once(url, started, deadline):
    data = bytearray()
    stage = "request_open"
    try:
        with build_opener(NoRedirect()).open(url, timeout=DOWNLOAD_SOCKET_TIMEOUT_SECONDS) as response:
            stage = "response_headers"
            if response.status != 200:
                exc = Invalid(f"http_{response.status}")
                exc.download_diagnostic = download_error(started, stage, "http_status", response.status)
                raise exc
            length = response.length
            if length is not None and length > LIMIT:
                raise Invalid("input_too_large")
            if length is not None and length < 0:
                raise Invalid("incomplete_download")
            stage = "response_body"
            while True:
                if time.monotonic() >= deadline:
                    raise Invalid("download_timeout")
                chunk = response.read1(min(65536, LIMIT + 1 - len(data)))
                if time.monotonic() >= deadline:
                    raise Invalid("download_timeout")
                if not chunk:
                    break
                data.extend(chunk)
                if len(data) > LIMIT:
                    raise Invalid("input_too_large")
            if length is not None and length != len(data):
                raise Invalid("incomplete_download")
    except HTTPError as exc:
        exc.close()
        failure = Invalid(f"http_{exc.code}")
        failure.download_diagnostic = download_error(started, "response_headers", "http_status", exc.code)
        raise failure from None
    except (URLError, OSError, HTTPException) as exc:
        failure = Invalid("download_failed")
        failure.download_diagnostic = transport_error(started, stage, exc)
        raise failure from None
    except Invalid as exc:
        if not hasattr(exc, "download_diagnostic"):
            category = {"redirect_denied": "redirect", "input_too_large": "size_limit",
                        "incomplete_download": "incomplete", "download_timeout": "timeout"}.get(str(exc))
            if category is not None:
                exc.download_diagnostic = download_error(
                    started, "response_headers" if category == "redirect" else stage, category)
        raise
    return bytes(data)


def valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise Invalid("invalid_date")
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        raise Invalid("invalid_date") from None
    return value


def normalize(document):
    if not isinstance(document, dict) or document.keys() - CATALOG_KEYS:
        raise Invalid("invalid_catalog")
    rows = document.get("vulnerabilities")
    count = document.get("count")
    if not isinstance(rows, list) or not 0 < len(rows) <= MAX_ROWS or type(count) is not int or count != len(rows):
        raise Invalid("invalid_catalog_count")
    entries = {}
    for raw in rows:
        if not isinstance(raw, dict) or raw.keys() - RECORD_KEYS:
            raise Invalid("invalid_record")
        cve = raw.get("cveID")
        ransomware = raw.get("knownRansomwareCampaignUse")
        if not isinstance(cve, str) or not CVE.fullmatch(cve):
            raise Invalid("invalid_cve")
        if not isinstance(ransomware, str) or ransomware not in RANSOMWARE:
            raise Invalid("invalid_ransomware_status")
        details = {}
        for field in FIELDS:
            value = raw.get(field)
            if not isinstance(value, str) or len(value) > 8192:
                raise Invalid("invalid_catalog_field")
            details[field] = " ".join(unicodedata.normalize("NFC", value).split())
        cwes = raw.get("cwes", [])
        if not isinstance(cwes, list) or len(cwes) > 100 or any(
            not isinstance(cwe, str) or not re.fullmatch(r"CWE-[0-9]{1,10}", cwe) for cwe in cwes
        ):
            raise Invalid("invalid_cwe")
        row = {
            "added": valid_date(raw.get("dateAdded")),
            "due": valid_date(raw.get("dueDate")),
            "ransomware": ransomware,
            "details_sha256": digest([details, sorted(set(cwes))]),
        }
        if entries.setdefault(cve, row) != row:
            raise Invalid("conflicting_duplicate_cve")
    return entries


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|\+00:00)", value
    ):
        raise Invalid("invalid_release")
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise Invalid("invalid_release") from None


def evidence(document, raw, key):
    version = document.get("catalogVersion")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}", version):
        raise Invalid("invalid_release")
    try:
        valid_date(version.replace(".", "-"))
    except Invalid:
        raise Invalid("invalid_release") from None
    release = timestamp(document.get("dateReleased"))
    fetched = dt.datetime.now(dt.timezone.utc)
    if release > fetched:
        raise Invalid("invalid_release")
    return {
        "source": CURRENT, "catalog_version": version, "released_utc": release.isoformat(timespec="microseconds"),
        "fetched_utc": fetched.isoformat(timespec="microseconds"), "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "snapshot": key, "source_count": document["count"],
    }


def live_evidence(db, job_id=None):
    if job_id is None:
        row = db.execute("SELECT evidence FROM live_release ORDER BY rowid DESC LIMIT 1").fetchone()
    else:
        row = db.execute("SELECT evidence FROM live_release WHERE queue_id = ?", (job_id,)).fetchone()
    return json.loads(row[0]) if row else None


def check_progress(source, previous, key, prior, incoming):
    floor = prior["released_utc"] if prior else PINNED_RELEASES.get(previous)
    if source == CURRENT:
        release = incoming["released_utc"]
        if floor:
            # Both dates use validated, fixed-width YYYY.MM.DD identifiers.
            version = incoming["catalog_version"]
            baseline_version = prior["catalog_version"] if prior else floor[:10].replace("-", ".")
            if release < floor or version < baseline_version:
                raise Invalid("stale_release")
            if version == baseline_version or release == floor:
                if previous != key or (prior and incoming["raw_sha256"] != prior["raw_sha256"]):
                    raise Invalid("conflicting_release")
                if prior is None and release != floor:
                    raise Invalid("conflicting_release")
    elif prior:
        raise Invalid("live_source_required")
    elif previous != key:
        if floor and source == "offline":
            raise Invalid("live_source_required")
        if floor and PINNED_RELEASES.get(key, "") <= floor:
            raise Invalid("stale_release")


def compare(previous, current):
    return {
        "new": sorted(current.keys() - previous.keys()),
        "changed": sorted(key for key in current.keys() & previous.keys() if current[key] != previous[key]),
        "removed": sorted(previous.keys() - current.keys()),
    }


SCHEMA = """
CREATE TABLE IF NOT EXISTS queue (
 id INTEGER PRIMARY KEY AUTOINCREMENT, source TEXT NOT NULL, path TEXT,
 status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS snapshots (
 id TEXT PRIMARY KEY, entries TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS current (
 singleton INTEGER PRIMARY KEY CHECK(singleton = 1), snapshot TEXT NOT NULL REFERENCES snapshots(id)
);
CREATE TABLE IF NOT EXISTS live_release (
 queue_id INTEGER NOT NULL UNIQUE, evidence TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
 queue_id INTEGER NOT NULL, attempt INTEGER NOT NULL, source TEXT NOT NULL,
 outcome TEXT NOT NULL, error TEXT, snapshot TEXT REFERENCES snapshots(id),
 previous TEXT REFERENCES snapshots(id), changes TEXT,
 PRIMARY KEY(queue_id, attempt)
);
"""


def connect(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def snapshot(db, key):
    if key is None:
        return {}
    return json.loads(db.execute("SELECT entries FROM snapshots WHERE id = ?", (key,)).fetchone()[0])


def process(db, *, download_diagnostics=False, proxy_connect_retry=False):
    with transaction(db):
        job = db.execute(
            "SELECT id, source, path, attempts FROM queue WHERE status = 'pending' ORDER BY id LIMIT 1"
        ).fetchone()
        if job is None:
            return None
        job_id, source, path, attempts = job
        attempt = attempts + 1
        row = db.execute("SELECT snapshot FROM current WHERE singleton = 1").fetchone()
        previous = row[0] if row else None
        try:
            if source == "offline":
                raw = offline(path)
            elif proxy_connect_retry and attempt == 1:
                def observe_retry(diagnostic):
                    if download_diagnostics:
                        print(canonical({"event": "proxy_connect_retry", **diagnostic}), file=sys.stderr)
                raw = download(source, proxy_connect_retry=True, retry_observer=observe_retry)
            else:
                raw = download(source)
            document = decode(raw)
            entries = normalize(document)
            key = digest(entries)
            incoming = evidence(document, raw, key) if source == CURRENT else None
            check_progress(source, previous, key, live_evidence(db), incoming)
        except Invalid as exc:
            diagnostic = getattr(exc, "download_diagnostic", None)
            if download_diagnostics and diagnostic is not None:
                print(canonical(diagnostic), file=sys.stderr)
            db.execute("INSERT INTO runs VALUES (?, ?, ?, 'failed', ?, NULL, NULL, NULL)",
                       (job_id, attempt, source, str(exc)))
            db.execute("UPDATE queue SET status = 'failed', attempts = ? WHERE id = ?", (attempt, job_id))
            return {"queue_id": job_id, "attempt": attempt, "outcome": "failed", "error": str(exc)}
        changes = compare(snapshot(db, previous), entries)
        outcome = "unchanged" if previous == key else "imported"
        db.execute("INSERT OR IGNORE INTO snapshots VALUES (?, ?)", (key, canonical(entries)))
        db.execute("INSERT OR REPLACE INTO current VALUES (1, ?)", (key,))
        if incoming:
            db.execute("INSERT INTO live_release VALUES (?, ?)", (job_id, canonical(incoming)))
        db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, NULL, ?, ?, ?)",
                   (job_id, attempt, source, outcome, key, previous, canonical(changes)))
        db.execute("UPDATE queue SET status = 'done', attempts = ? WHERE id = ?", (attempt, job_id))
        return {"queue_id": job_id, "attempt": attempt, "outcome": outcome, "snapshot": key,
                "count": len(entries), **{kind: len(ids) for kind, ids in changes.items()},
                **({"provenance": incoming} if incoming else {})}


def successful_run(db, job_id):
    row = db.execute(
        "SELECT queue_id, attempt, source, outcome, snapshot, previous, changes "
        "FROM runs WHERE queue_id = ? AND outcome IN ('imported', 'unchanged')", (job_id,)
    ).fetchone()
    if row is None:
        raise Invalid("successful_run_missing")
    keys = ("queue_id", "attempt", "source", "outcome", "snapshot", "previous", "changes")
    run = dict(zip(keys, row))
    run["changes"] = json.loads(run["changes"])
    return run


def checkpoint(db):
    with transaction(db):
        if db.execute(
            "SELECT 1 FROM queue WHERE status != 'done' AND (source = 'offline' OR path IS NOT NULL)"
        ).fetchone():
            raise Invalid("active_offline_job")
        jobs = []
        for job_id, source, status, attempts in db.execute(
            "SELECT id, source, status, attempts FROM queue WHERE status != 'done' ORDER BY id"
        ):
            failures = db.execute(
                "SELECT attempt, source, outcome, error, snapshot, previous, changes "
                "FROM runs WHERE queue_id = ? ORDER BY attempt", (job_id,)
            ).fetchall()
            errors = []
            for attempt, origin, outcome, error, key, previous, changes in failures:
                if (attempt != len(errors) + 1 or origin != source or outcome != "failed"
                        or (key, previous, changes) != (None, None, None)):
                    raise Invalid("invalid_checkpoint")
                errors.append(error)
            if len(errors) != attempts:
                raise Invalid("invalid_checkpoint")
            jobs.append({"id": job_id, "source": source, "status": status, "errors": errors})

        cursor = db.execute("SELECT seq FROM sqlite_sequence WHERE name = 'queue'").fetchone()
        head = db.execute("SELECT snapshot FROM current").fetchone()
        latest = db.execute(
            "SELECT queue_id FROM runs WHERE outcome IN ('imported', 'unchanged') ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        run = successful_run(db, latest[0]) if latest else None
        if head != ((run["snapshot"],) if run else None):
            raise Invalid("invalid_checkpoint")
        keys = {run["snapshot"], run["previous"]} - {None} if run else set()
        data = {
            "version": 2, "queue_cursor": cursor[0] if cursor else 0, "run": run,
            "snapshots": {key: snapshot(db, key) for key in keys}, "jobs": jobs,
        }
        provenance = live_evidence(db)
        if provenance is not None:
            data.update(version=3, provenance=provenance)
        validate_checkpoint(data)
        return data


def validate_checkpoint(data):
    try:
        version = data["version"]
        keys = {"version", "queue_cursor", "run", "snapshots"}
        if type(version) is not int or version not in (1, 2, 3):
            raise Invalid("invalid_checkpoint")
        if version >= 2:
            keys.add("jobs")
        if version == 3:
            keys.add("provenance")
        if set(data) != keys:
            raise Invalid("invalid_checkpoint")
        cursor = data["queue_cursor"]
        if type(cursor) is not int or not 0 <= cursor < 2**63 - 1:
            raise Invalid("invalid_checkpoint")
        run = data["run"]
        if version >= 2:
            validate_jobs(data["jobs"], cursor, run["queue_id"] if run is not None else None)
            if version == 2 and run is None and data["snapshots"] == {}:
                return
        key, previous = run["snapshot"], run["previous"]
        snapshots = data["snapshots"]
        attempt = run["attempt"]
        if (
            type(run["queue_id"]) is not int or not 0 < run["queue_id"] <= cursor
            or type(attempt) is not int or not 1 <= attempt <= MAX_ATTEMPTS
            or run["source"] not in SOURCES
            or not HASH.fullmatch(key)
            or (previous is not None and not HASH.fullmatch(previous))
            or set(run) != {"queue_id", "attempt", "source", "outcome", "snapshot", "previous", "changes"}
            or run["outcome"] != ("unchanged" if previous == key else "imported")
            or not isinstance(snapshots, dict) or set(snapshots) != {key, previous} - {None}
        ):
            raise Invalid("invalid_checkpoint")
        for identifier, entries in snapshots.items():
            if not isinstance(entries, dict) or not 0 < len(entries) <= MAX_ROWS:
                raise Invalid("invalid_checkpoint")
            for cve, row in entries.items():
                if (not CVE.fullmatch(cve) or not isinstance(row, dict) or set(row) != {"added", "due", "ransomware", "details_sha256"}
                        or row["ransomware"] not in RANSOMWARE or not HASH.fullmatch(row["details_sha256"])):
                    raise Invalid("invalid_checkpoint")
                valid_date(row["added"])
                valid_date(row["due"])
            if digest(entries) != identifier:
                raise Invalid("invalid_checkpoint")
        if version == 3:
            provenance = data["provenance"]
            expected = {"source", "catalog_version", "released_utc", "fetched_utc",
                        "raw_sha256", "snapshot", "source_count"}
            if (run["source"] != CURRENT or set(provenance) != expected
                    or provenance["source"] != CURRENT or provenance["snapshot"] != key
                    or not HASH.fullmatch(provenance["raw_sha256"])
                    or not re.fullmatch(r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}", provenance["catalog_version"])
                    or type(provenance["source_count"]) is not int
                    or not len(snapshots[key]) <= provenance["source_count"] <= MAX_ROWS):
                raise Invalid("invalid_checkpoint")
            valid_date(provenance["catalog_version"].replace(".", "-"))
            for field in ("released_utc", "fetched_utc"):
                stamp = provenance[field]
                if timestamp(stamp).isoformat(timespec="microseconds") != stamp:
                    raise Invalid("invalid_checkpoint")
            if provenance["released_utc"] > provenance["fetched_utc"]:
                raise Invalid("invalid_checkpoint")
        elif run["source"] == CURRENT:
            raise Invalid("invalid_checkpoint")
        if run["changes"] != compare(snapshots.get(previous, {}), snapshots[key]):
            raise Invalid("invalid_checkpoint")
    except (TypeError, KeyError, AttributeError, Invalid):
        raise Invalid("invalid_checkpoint") from None


def validate_jobs(jobs, cursor, successful_id):
    if not isinstance(jobs, list):
        raise Invalid("invalid_checkpoint")
    seen = {successful_id}
    for job in jobs:
        job_id = job["id"]
        errors = job["errors"]
        status = job["status"]
        if (
            set(job) != {"id", "source", "status", "errors"}
            or type(job_id) is not int or not 0 < job_id <= cursor or job_id in seen
            or job["source"] not in URLS.values()
            or status not in ("pending", "failed")
            or not isinstance(errors, list)
            or len(errors) > MAX_ATTEMPTS
            or (status == "failed" and not errors)
            or (status == "pending" and len(errors) == MAX_ATTEMPTS)
            or any(not isinstance(error, str) or (
                error not in PUBLIC_ERRORS and not re.fullmatch(r"http_[1-5][0-9]{2}", error)
            ) for error in errors)
        ):
            raise Invalid("invalid_checkpoint")
        seen.add(job_id)


def restore(db, data):
    validate_checkpoint(data)
    run = data["run"]
    with transaction(db):
        for table in ("queue", "runs", "snapshots", "current", "live_release", "sqlite_sequence"):
            if db.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone():
                raise Invalid("database_not_empty")
        for key, entries in data["snapshots"].items():
            db.execute("INSERT INTO snapshots VALUES (?, ?)", (key, canonical(entries)))
        if run is not None:
            db.execute("INSERT INTO current VALUES (1, ?)", (run["snapshot"],))
            db.execute("INSERT INTO queue VALUES (?, ?, NULL, 'done', ?)",
                       (run["queue_id"], run["source"], run["attempt"]))
            db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, NULL, ?, ?, ?)",
                       (run["queue_id"], run["attempt"], run["source"], run["outcome"],
                        run["snapshot"], run["previous"], canonical(run["changes"])))
        if data["version"] == 3:
            db.execute("INSERT INTO live_release VALUES (?, ?)", (run["queue_id"], canonical(data["provenance"])))
        for job in data.get("jobs", []):
            job_id, source, errors = job["id"], job["source"], job["errors"]
            db.execute("INSERT INTO queue VALUES (?, ?, NULL, ?, ?)",
                       (job_id, source, job["status"], len(errors)))
            db.executemany("INSERT INTO runs VALUES (?, ?, ?, 'failed', ?, NULL, NULL, NULL)",
                           ((job_id, attempt, source, error) for attempt, error in enumerate(errors, 1)))
        # Explicit job inserts may already have created the sequence row.
        db.execute("DELETE FROM sqlite_sequence WHERE name = 'queue'")
        if data["queue_cursor"]:
            db.execute("INSERT INTO sqlite_sequence VALUES ('queue', ?)", (data["queue_cursor"],))


def report(db, job_id):
    run = successful_run(db, job_id)
    before, after = (snapshot(db, run[k]) for k in ("previous", "snapshot"))
    changes = run["changes"]
    lines = [
        "# CISA KEV 公告修補摘要", "",
        f"- 佇列編號：{job_id}",
        f"- 資料來源：{run['source'] if run['source'] != 'offline' else '明確提供的離線檔案'}",
        f"- 前次目錄：`{run['previous'] or '無'}`（{len(before)} 筆）",
        f"- 本次目錄：`{run['snapshot']}`（{len(after)} 筆）",
        f"- 新增 {len(changes['new'])} 筆，變更 {len(changes['changed'])} 筆，移除 {len(changes['removed'])} 筆。",
        "", "本摘要僅描述 CISA KEV 目錄。實際資產是否受影響、是否遭利用及修補狀態均未評估。",
        "", "請由資產管理人員在核准流程內確認適用版本，依供應商指引安排更新或緩解措施，並驗證修補結果。"
        "目錄期限供排程參考。目錄移除僅表示本次資料中無該項目，請先確認修補狀態再結案。",
    ]
    provenance = live_evidence(db, job_id)
    if provenance:
        lines[3:3] = [
            f"- CISA 目錄版本：{provenance['catalog_version']}",
            f"- 發布時間（UTC）：{provenance['released_utc']}",
            f"- 擷取時間（UTC）：{provenance['fetched_utc']}",
            f"- 來源檔案 SHA-256：`{provenance['raw_sha256']}`",
        ]
    for kind, title in (("new", "新增"), ("changed", "變更"), ("removed", "移除")):
        lines += ["", f"## {title}", ""]
        if not changes[kind]:
            lines.append("無。")
        for cve in changes[kind]:
            row = before[cve] if kind == "removed" else after[cve]
            ransomware = "已知" if row["ransomware"] == "Known" else "未知"
            lines.append(f"- `{cve}` · 目錄修補期限 {row['due']} · 勒索軟體活動使用情形：{ransomware}")
    return "\n".join(lines) + "\n"


def write_output(path, content):
    destination = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent,
                                     delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)


class DigestParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "invalid_arguments\n")


def parser():
    root = DigestParser(description=__doc__)
    root.add_argument("--db", required=True)
    commands = root.add_subparsers(dest="command", required=True)
    add = commands.add_parser("enqueue")
    source = add.add_mutually_exclusive_group(required=True)
    source.add_argument("--public", choices=sorted(URLS))
    source.add_argument("--file")
    run = commands.add_parser("run")
    run.add_argument(
        "--download-diagnostics", action="store_true",
        help="emit sanitized download failure fields to stderr; keep logs private")
    run.add_argument(
        "--proxy-connect-retry", action="store_true",
        help="candidate: retry a proxy CONNECT timeout once; do not stack with a queue retry")
    commands.add_parser("status")
    for name in ("retry", "report"):
        cmd = commands.add_parser(name)
        cmd.add_argument("job", type=int)
        if name == "report":
            cmd.add_argument("--output", required=True)
    commands.add_parser("checkpoint").add_argument("--output", required=True)
    commands.add_parser("restore").add_argument("checkpoint")
    return root


def main():
    args = parser().parse_args()
    try:
        with closing(connect(args.db)) as db:
            if args.command == "enqueue":
                if args.file == "":
                    raise Invalid("offline_read_failed")
                path = str(Path(args.file).absolute()) if args.file is not None else None
                source = "offline" if args.public is None else URLS[args.public]
                job_id = db.execute("INSERT INTO queue(source, path) VALUES (?, ?)", (source, path)).lastrowid
                result = {"queue_id": job_id, "outcome": "pending"}
            elif args.command == "run":
                result = process(db, download_diagnostics=args.download_diagnostics,
                                 proxy_connect_retry=args.proxy_connect_retry) or {"outcome": "idle"}
            elif args.command == "retry":
                updated = db.execute(
                    "UPDATE queue SET status = 'pending' WHERE id = ? AND status = 'failed' AND attempts < ?",
                    (args.job, MAX_ATTEMPTS)
                )
                if not updated.rowcount:
                    raise Invalid("retry_unavailable")
                result = {"queue_id": args.job, "outcome": "pending"}
            elif args.command == "status":
                with transaction(db):
                    jobs = db.execute("SELECT id, status, attempts FROM queue ORDER BY id")
                    history = db.execute(
                        "SELECT queue_id, attempt, outcome, error, snapshot FROM runs ORDER BY queue_id, attempt"
                    )
                    result = {"queue": list(jobs), "history": list(history)}
            elif args.command in {"report", "checkpoint"}:
                if Path(args.output).resolve() == Path(args.db).resolve():
                    raise Invalid("output_is_database")
                content = (report(db, args.job) if args.command == "report"
                           else canonical(checkpoint(db)) + "\n")
                if args.command == "checkpoint" and len(content) > LIMIT:
                    raise Invalid("checkpoint_too_large")
                write_output(args.output, content)
                result = {"outcome": "written"}
            else:
                restore(db, decode(offline(args.checkpoint)))
                result = {"outcome": "restored"}
    except Invalid as exc:
        result = {"outcome": "failed", "error": str(exc)}
    except (OSError, OverflowError, sqlite3.Error):
        result = {"outcome": "failed", "error": "local_operation_failed"}
    except KeyboardInterrupt:
        result = {"outcome": "interrupted"}
    print(canonical(result))
    return {"failed": 1, "interrupted": 130}.get(result.get("outcome"), 0)


if __name__ == "__main__":
    raise SystemExit(main())
