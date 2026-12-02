#!/usr/bin/env python3
import json
import platform
import sqlite3
from contextlib import closing
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import anyio


JOBS = ["sample-01", "sample-02", "sample-03"]


async def worker(receiver, db, ready, release, picked, replies):
    with receiver:
        async for job in receiver:
            picked.append(job)
            if job == JOBS[1]:
                ready.set()
                await release.wait()
            with db:
                db.execute("INSERT INTO processed VALUES (?)", (job,))
            replies.append(job)  # No cooperative checkpoint after commit.


async def scenario(directory, cancel):
    path = directory / ("cancel.db" if cancel else "drain.db")
    send, receive = anyio.create_memory_object_stream[str](3)
    ready, release = anyio.Event(), anyio.Event()
    accepted, picked, replies = [], [], []
    with closing(sqlite3.connect(path)) as writer:
        writer.execute("CREATE TABLE processed (id TEXT PRIMARY KEY)")
        with anyio.fail_after(10):
            async with anyio.create_task_group() as tasks:
                tasks.start_soon(worker, receive, writer, ready, release, picked, replies)
                with send:
                    for job in JOBS:
                        await send.send(job)
                        accepted.append(job)
                await ready.wait()
                if receive.statistics().current_buffer_used != 1:
                    raise AssertionError("expected third job queued behind paused worker")
                if cancel:
                    tasks.cancel_scope.cancel()
                else:
                    release.set()

    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as reader:
        rows = [row[0] for row in reader.execute("SELECT id FROM processed ORDER BY id")]
    pending = [job for job in accepted if job not in replies]
    observation = dict(case="cancel" if cancel else "drain", accepted=accepted,
                       picked=picked, receipts=replies, readback=rows, unresolved=pending)
    print(json.dumps(observation), flush=True)
    finished = JOBS[:1] if cancel else JOBS
    expected = (JOBS, JOBS[:2] if cancel else JOBS, finished, finished, JOBS[1:] if cancel else [])
    if (accepted, picked, replies, rows, pending) != expected:
        raise AssertionError("worker accounting mismatch")


async def main():
    print(f"Python {platform.python_version()} AnyIO {version('anyio')} SQLite {sqlite3.sqlite_version} asyncio")
    with TemporaryDirectory() as directory:
        for cancel in (False, True):
            await scenario(Path(directory), cancel)
    print("PASS")


if __name__ == "__main__":
    anyio.run(main, backend="asyncio")
