"""Reviewer ordinary-data prefix control; no native client or shared source edit."""

import json
from dataclasses import replace

import pytest

from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.harnesses.codex import read_context, runtime, storage
from git_harness.history import HistoryConflict
from tests.unit.test_codex_owned_runtime import imported, live, native

pytestmark = pytest.mark.usefixtures("codex_import_provider")


def test_live_path_resolution_preserves_existing_raw_prefix_cursor(native, live):
    home = read_context.home(native)
    storage._sidecar_path(home, native.session_id).unlink()
    assert not (home / "state_5.sqlite").exists()
    before = storage.read(ReadHistoryRequest(native, 1), {})
    records = [json.loads(line) for line in native.history_path.read_bytes().splitlines()]
    records[0]["payload"]["cli_version"] = "changed-observed-release"
    native.history_path.write_bytes(
        b"\n".join(json.dumps(row, separators=(",", ":")).encode() for row in records) + b"\n"
    )
    # Control: storage must reject mutation of the previously sealed raw prefix.
    with pytest.raises(HistoryConflict):
        storage.read(ReadHistoryRequest(native, 1, before.cursor), {})
    # Locating the same live path through its verified peer must retain that guard.
    with pytest.raises(HistoryConflict):
        runtime.OwnedAdapter().read_history(
            ReadHistoryRequest(replace(native, history_path=None), 1, before.cursor)
        )
