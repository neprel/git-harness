import gc
import sqlite3
import time
from pathlib import Path
from git_harness.harnesses.opencode import cold
from git_harness.harnesses.opencode.api import APIError
from tests.unit.test_opencode_cold import native


def test_wal_metadata_sidecars(native):
    selected, request, _, _ = native
    p=Path(selected['database'])
    with sqlite3.connect(p) as db:
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('INSERT INTO session_v2 VALUES(?,?,?)', ('ses_probe', str(request.launch_directory), '2.0.23'))
    db.close()
    gc.collect()
    print('BEFORE', Path(str(p)+'-wal').exists())
    cold.metadata(selected,'ses_probe',request.launch_directory)
    print('AFTER_METADATA',Path(str(p)+'-wal').exists())
    gc.collect()
    print('AFTER_GC',Path(str(p)+'-wal').exists())
    assert not Path(str(p)+'-wal').exists()


def test_metadata_lock_wait(native):
    selected, request, _, _ = native
    p=Path(selected['database'])
    db=sqlite3.connect(p)
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA locking_mode=EXCLUSIVE')
    db.execute('BEGIN EXCLUSIVE')
    db.execute('INSERT INTO session_v2 VALUES(?,?,?)', ('ses_probe', str(request.launch_directory),'2.0.23'))
    start=time.monotonic()
    try:
        try: cold.metadata(selected,'ses_probe',request.launch_directory)
        except APIError: pass
        print('LOCK_WAIT',time.monotonic()-start)
    finally: db.rollback(); db.close()

def test_wal_public_candidate_then_launch(native,workspace,monkeypatch,capsys):
    from tests.unit.test_opencode_cold import test_public_cli_cold_candidate_preview_refuses_then_actual_recovers_once
    selected, _, _, _=native
    db=sqlite3.connect(selected['database'])
    db.execute('PRAGMA journal_mode=WAL')
    db.close()
    test_public_cli_cold_candidate_preview_refuses_then_actual_recovers_once(native,workspace,monkeypatch,capsys)

def test_cold_read_total_timeout(native):
    from git_harness.harnesses.opencode import adapter, read
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.errors import GitHarnessError
    selected, request, _, _=native
    written=adapter.Adapter().write_history(request)
    gc.collect()
    db=sqlite3.connect(selected['database'])
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA locking_mode=EXCLUSIVE')
    db.execute('BEGIN EXCLUSIVE')
    start=time.monotonic()
    try:
        try: read.read(ReadHistoryRequest(written.session, .5))
        except GitHarnessError as error: print('READ_RESULT',int(error.exit_code))
        elapsed=time.monotonic()-start
        print('READ_ELAPSED',elapsed,'REQUEST_TIMEOUT',.5)
        assert elapsed < .85
    finally: db.rollback(); db.close()
