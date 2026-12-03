"""Owner-approved absent-token generation rule; no actual Native process or file."""

import json
import os
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.claude import metadata

SID = "10000000-0000-4000-8000-000000000000"
TOKEN = "Thu Jan  1 00:01:40 1970"


@pytest.fixture
def publication(tmp_path, monkeypatch):
    home = tmp_path / "profile"
    folder = home / "sessions"
    folder.mkdir(parents=True, mode=0o700)
    state = SimpleNamespace(
        home=home,
        cwd=tmp_path,
        path=folder / "42.json",
        birth=100.000123456,
        record=dict(
            pid=42,
            version=metadata.VERSION,
            kind="interactive",
            entrypoint="cli",
            sessionId=SID,
            pidDomain="darwin",
            cwd=str(tmp_path),
            status="idle",
            startedAt=100001,
        ),
        calls=[],
    )

    def write(mtime_ns=100002000000):
        state.path.write_text(json.dumps(state.record))
        os.utime(state.path, ns=(mtime_ns, mtime_ns))

    def process(pid, deadline):
        state.calls.append(pid)
        return TOKEN, "darwin", "unit-only-pin", tmp_path, state.birth

    state.write = write
    write()
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(metadata, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(metadata, "_process", process)
    return state


def observed(state):
    return metadata.observe(state.home, 42, SID, state.cwd)


def test_current_native_generation_uses_existing_stamps_and_birth_without_writes(publication):
    state = publication
    before = state.path.read_bytes(), state.path.stat()
    result = observed(state)
    after = state.path.read_bytes(), state.path.stat()
    assert (result.pid, result.proc_start, result.pid_domain, result.status) == (
        42,
        TOKEN,
        "darwin",
        "idle",
    )
    assert before == after and state.calls == [42, 42]
    assert "procStart" not in json.loads(state.path.read_bytes())


@pytest.mark.parametrize(
    "generation",
    [
        None,
        True,
        False,
        "100001",
        100001.0,
        -1,
        0,
        [],
        {},
        float("nan"),
        float("inf"),
        100000,
        100003,
        10**100,
    ],
)
def test_invalid_coarse_stale_or_after_write_generation_is_unknown(publication, generation):
    state = publication
    state.record["startedAt"] = generation
    state.write()
    with pytest.raises(metadata.MetadataUnknown):
        observed(state)


def test_missing_generation_stays_unknown(publication):
    del publication.record["startedAt"]
    publication.write()
    with pytest.raises(metadata.MetadataUnknown):
        observed(publication)


@pytest.mark.parametrize("value", [None, 1, True, "bad", "Thu Jan  1 00:01:39 1970"])
def test_present_invalid_or_mismatched_token_never_falls_back(publication, value):
    publication.record["procStart"] = value
    publication.write()
    with pytest.raises(metadata.MetadataUnknown):
        observed(publication)


def test_present_matching_token_keeps_prior_path_without_generation(publication):
    publication.record["procStart"] = TOKEN
    del publication.record["startedAt"]
    publication.write(mtime_ns=1)
    assert observed(publication).proc_start == TOKEN


def test_new_same_pid_cannot_use_old_generation_even_if_file_touched(publication):
    publication.birth = 200.654321
    publication.record["startedAt"] = 150000
    publication.write(mtime_ns=202000000000)
    with pytest.raises(metadata.MetadataUnknown):
        observed(publication)


def test_owner_accepted_clock_rollback_PID_reuse_limitation_is_explicit(publication):
    # These SAME observations can describe fresh current or old pre-rollback data.
    # Owner approved the weaker Darwin absent-token guarantee in CHANGE-011.
    publication.birth = 200.2
    publication.record["startedAt"] = 210000
    publication.write(mtime_ns=212000000000)
    assert observed(publication).pid == 42


@pytest.mark.parametrize("change", ["bytes", "write-stamps", "fractional-birth", "directory"])
def test_snapshot_or_process_change_stays_unknown(publication, monkeypatch, change):
    state = publication
    count = 0

    def process(pid, deadline):
        nonlocal count
        count += 1
        if count == 1:
            if change == "bytes":
                state.record["status"] = "busy"
                state.write()
            elif change == "write-stamps":
                os.utime(state.path, ns=(100004000000, 100004000000))
            elif change == "directory":
                original = state.path.parent
                original.rename(state.home / "previous")
                original.mkdir(mode=0o700)
                state.write()
        birth = state.birth + (0.000001 if count == 2 and change == "fractional-birth" else 0)
        return TOKEN, "darwin", "unit-only-pin", state.cwd, birth

    monkeypatch.setattr(metadata, "_process", process)
    with pytest.raises(metadata.MetadataUnknown):
        observed(state)


@pytest.mark.parametrize(
    "field,value",
    [
        ("pid", 43),
        ("version", "wrong"),
        ("kind", "sdk"),
        ("entrypoint", "sdk"),
        ("sessionId", "20000000-0000-4000-8000-000000000000"),
        ("pidDomain", "wrong"),
        ("cwd", "/wrong"),
        ("status", "waiting"),
    ],
)
def test_absent_token_does_not_relax_other_record_guards(publication, field, value):
    publication.record[field] = value
    publication.write()
    with pytest.raises(metadata.MetadataUnknown):
        observed(publication)


@pytest.mark.parametrize("system", ["linux", "darwin"])
@pytest.mark.parametrize(
    "token,present", [(None, False), (None, True), (TOKEN, True), ("other", True)]
)
def test_only_Darwin_absent_key_changes_behavior(monkeypatch, system, token, present):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform=system))
    record = {"startedAt": 100001}
    if present:
        record["procStart"] = token
    process = TOKEN, "domain", "pin", "/cwd", 100.000123456
    stamp = (1, 2, 3, 100002000000, 100002000000)
    assert metadata._matches_start(record, process, stamp) is (
        (present and token == TOKEN) or (system == "darwin" and not present)
    )


@pytest.mark.parametrize(
    "birth,stamp",
    [
        (100.001, (1, 2, 3, 100002000000, 100002000000)),
        (100.000123456, (1, 2, 3, 100000000000, 100002000000)),
        (100.000123456, (1, 2, 3, 100002000000, 100000000000)),
        (100.000123456, None),
    ],
)
def test_exact_units_and_both_protected_write_stamps(monkeypatch, birth, stamp):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    assert not metadata._matches_start(
        {"startedAt": 100001}, (TOKEN, "darwin", "pin", "/cwd", birth), stamp
    )


def test_no_new_clock_process_or_file_query_in_generation_predicate(monkeypatch):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    deny = Mock(side_effect=AssertionError("generation predicate must use captured data only"))
    monkeypatch.setattr(metadata.psutil, "Process", deny)
    monkeypatch.setattr(metadata.os, "stat", deny)
    monkeypatch.setattr(metadata.time, "time", deny)
    assert metadata._matches_start(
        {"startedAt": 100001},
        (TOKEN, "darwin", "pin", "/cwd", 100.000123456),
        (1, 2, 3, 100002000000, 100002000000),
    )
    deny.assert_not_called()


@pytest.mark.parametrize("milliseconds", [100001, 100002, 1796295600001, 1796295600002])
def test_equal_observed_millisecond_boundary_is_unknown_without_identity_rounding(
    monkeypatch, milliseconds
):
    monkeypatch.setattr(metadata, "sys", SimpleNamespace(platform="darwin"))
    birth = milliseconds / 1000
    process = TOKEN, "darwin", "pin", "/cwd", birth
    stamp = 1, 2, 3, (milliseconds + 2) * 1_000_000, (milliseconds + 2) * 1_000_000
    assert not metadata._matches_start({"startedAt": milliseconds}, process, stamp)
    assert process[4] is birth
