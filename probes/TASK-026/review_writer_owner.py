"""Read-only product regression reproduction; execute from an exact works snapshot."""
import tempfile
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from pytest import MonkeyPatch
from tests.unit.test_antigravity_write import destination
from git_harness.harnesses.antigravity import runtime, storage
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.session import ProcessIdentity, RuntimeOwner
from git_harness.history import HistoryConflict

with tempfile.TemporaryDirectory() as directory, MonkeyPatch.context() as patch:
    request, profile, client = destination.__wrapped__(Path(directory).resolve(), patch)
    session = Adapter().write_history(request).session
    # Ownerless saved import reads must continue to work.
    assert len(storage.read(ReadHistoryRequest(session, 2)).events) == 2
    selected = replace(session, owner=RuntimeOwner(
        "", ProcessIdentity(123456, 1.0), "lost owner proof"
    ))
    try:
        runtime.context(selected)
    except HistoryConflict as error:
        print("runtime.context rejected:", error)
    else:
        raise AssertionError("expected original-owner proof rejection")
    try:
        result = storage.read(ReadHistoryRequest(selected, 2))
    except HistoryConflict:
        print("PASS: owner-bearing history read rejects absent original proof")
    else:
        print("REGRESSION: owner-bearing read returned", len(result.events),
              "events; projection present:", result.projection is not None)
        raise SystemExit(1)
