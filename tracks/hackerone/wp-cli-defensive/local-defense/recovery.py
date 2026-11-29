#!/usr/bin/env python3
"""Disposable owned WordPress SQLite + upload recovery exercise. Not a production backup tool."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time

from regression import ensure, routes

def sqlite_copy(src, dst):
    with contextlib.closing(sqlite3.connect(src.resolve().as_uri() + "?mode=ro", uri=True)) as inp, contextlib.closing(sqlite3.connect(dst)) as out:
        inp.backup(out)
        ensure(out.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Bad SQLite backup")

def payload(path):
    result = {}
    for file in sorted(path.rglob("*")):
        ensure(not file.is_symlink(), "Unexpected symbolic link in fixture payload")
        if file.is_file():
            with file.open("rb") as inp:
                result[file.relative_to(path).as_posix()] = hashlib.file_digest(inp, "sha256").hexdigest()
    return result

class SnapshotMismatch(ValueError):
    pass

def restore_verified(snapshot, manifest, dest_db, dest_uploads):
    if payload(snapshot) != json.loads(manifest.read_text()):
        raise SnapshotMismatch("Snapshot files differ from the trusted local manifest")
    ensure(not dest_db.exists() and not dest_uploads.exists(), "Restore destination is not empty")
    sqlite_copy(snapshot/"site.sqlite",dest_db)
    shutil.copytree(snapshot/"uploads",dest_uploads)

def run(app, prefix):
    started = time.monotonic()
    os.umask(0o077)
    isolation = routes()
    source = app / "site-input/wordpress"
    original_database = app / "db-state/site.sqlite"
    database = lambda area: area / "db-state/site.sqlite"
    docroot = lambda area: area / "site-input/wordpress"
    uploads = lambda site: site / "wp-content/uploads"
    php = [str(prefix/"usr/bin/php8.4"), "-n", "-d", f"extension_dir={app/'ext/usr/lib/php/20240924'}"]
    for extension in ("phar","iconv","pdo","pdo_sqlite","sqlite3"):
        php.extend(("-d",f"extension={extension}"))
    php.extend(("-d","allow_url_fopen=0","-d","display_errors=stderr","-d","memory_limit=192M"))
    tool = str(Path(__file__).with_name("recovery.php").resolve())
    with tempfile.TemporaryDirectory(prefix="wp-restore-") as temp:
        root = Path(temp).resolve()
        private_env = {"PATH":"/usr/bin:/bin","HOME":temp,"LD_LIBRARY_PATH":str(prefix/"usr/lib/x86_64-linux-gnu"),"LC_ALL":"C"}
        def wp(site, mode, *args):
            p = subprocess.run(php + [tool,str(site),mode,*args],env=private_env,capture_output=True,text=True,timeout=25)
            ensure(p.returncode==0 and not p.stderr,f"PHP {mode} failed; exit={p.returncode}; stderr bytes={len(p.stderr)}")
            return json.loads(p.stdout)
        live, restored, snapshot = [root / name for name in ("owned-live","empty-destination","local-snapshot")]
        for area in (live,restored):
            area.mkdir(mode=0o700)
            shutil.copytree(source,docroot(area))
            live_uploads = uploads(docroot(area))
            if live_uploads.exists():
                shutil.rmtree(live_uploads)
            database(area).parent.mkdir(mode=0o700)
        sqlite_copy(original_database,database(live))
        ids = wp(docroot(live),"seed")
        idfile = root/"test-oracle.json"
        idfile.write_text(json.dumps(ids))
        snapshot.mkdir(mode=0o700)
        # The PHP fixture has exited before gathering both components. This is a quiesced snapshot.
        sqlite_copy(database(live),snapshot/"site.sqlite")
        shutil.copytree(uploads(docroot(live)),snapshot/"uploads")
        expected = payload(snapshot)
        ensure(len(expected)==2 and "site.sqlite" in expected, "Snapshot must contain only the database and one upload")
        manifest = root/"sha256-manifest.json"
        manifest.write_text(json.dumps(expected,sort_keys=True))
        correct = payload(snapshot)==json.loads(manifest.read_text())
        ensure(correct, "Original snapshot integrity mismatch")
        invalid = root/"integrity-test-copy"
        shutil.copytree(snapshot,invalid)
        upload_name = next(k for k in expected if k.startswith("uploads/"))
        (invalid/upload_name).write_text("Synthetic altered fixture for integrity control.\n")
        try:
            restore_verified(invalid,manifest,database(restored),uploads(docroot(restored)))
        except SnapshotMismatch:
            before = not database(restored).exists() and not uploads(docroot(restored)).exists()
            ensure(before, "Rejected snapshot wrote into the destination")
        else:
            raise RuntimeError("Failed to reject changed fixture before restore")
        # Drop the working instance before reconstructing from the verified snapshot only.
        shutil.rmtree(live)
        ensure(not live.exists(), "Disposable source still present")
        start_restore = time.monotonic()
        restore_verified(snapshot,manifest,database(restored),uploads(docroot(restored)))
        proof = wp(docroot(restored),"verify",str(idfile))
        restore_seconds = round(time.monotonic()-start_restore,3)
        ensure(all(proof.values()),"WordPress application-level recovery failed")
        actual = payload(uploads(docroot(restored)))
        ensure(actual == {upload_name.removeprefix("uploads/"):expected[upload_name]}, "Restored upload digest mismatch")
        mode = oct(database(restored).stat().st_mode & 0o777)
        ensure(mode=="0o600" and routes()==isolation, "Restore containment mismatch")
        size = sum((snapshot / file).stat().st_size for file in expected)
    return dict(elapsed_seconds=round(time.monotonic()-started,3), restore_and_app_check_seconds=restore_seconds,
                clean_destination=before, disposable_source_removed_before_restore=True, snapshot_files=len(expected),
                snapshot_bytes=size, verified_snapshot=True, changed_copy_rejected_before_restore=True,
                sqlite_quick_check="ok", restored_database_mode=mode, wp_readback=proof,
                temporary_fixture_removed=not root.exists())
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("Usage: recovery.py NATIVE_APP VERIFIED_PHP_PREFIX")
    print(json.dumps(run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()),indent=2))
