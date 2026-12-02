"""Synthetic native-owned Pi bridge; no Pi CLI, SDK or inference is executed."""

import copy
import json
import os
import socket
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

import psutil
import pytest

from git_harness.activation import Budget
from git_harness.errors import GitHarnessError
from git_harness.harnesses.pi import native, protocol, registration
from git_harness.harnesses.pi.adapter import Adapter
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, read_registration, registered_owner

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def runtime(workspace, monkeypatch):
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    profile = workspace.root / "pi-profile"
    folder = profile / "sessions/known"
    folder.mkdir(parents=True)
    context = {
        "client_version": "0.80.6",
        "client_entry": "/synthetic/cli.js",
        "explicit_extension": False,
        "mode": "tui",
        "pid": process.pid,
        "session_id": SID,
        "launch_directory": str(workspace.work),
        "agent_directory": str(profile),
        "session_directory": str(folder),
        "session_file": str(folder / "native.jsonl"),
        "leaf_id": None,
        "idle": True,
        "pending": False,
        "closing": False,
    }
    environment = {**workspace.environment, native.REGISTRATION: str(workspace.work / "agent.json")}
    monkeypatch.setattr(native, "verify", lambda *_: (process, environment))
    if sys.platform != "linux":
        # This fixture tests Core receipt behavior, not Mac kernel Pi peer proof.
        monkeypatch.setattr(protocol, "peer_identity", lambda _: (process.pid, os.geteuid()))
    return context, process, environment


def register_scope(runtime, tmp_path, endpoint_name):
    context, _, environment = runtime
    with tempfile.TemporaryDirectory(prefix="gh-pi-", dir="/tmp") as short_root:
        directory = Path(short_root).resolve() / endpoint_name
        directory.mkdir(mode=0o700)
        path = directory / "native.sock"
        # Keep AF_UNIX path below the native 108-byte limit, including test roots.
        assert len(os.fsencode(path)) < 108
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(path))
            path.chmod(0o600)
            server.listen(4)
            return registration.handle(
                "register",
                {
                    "extension": "/synthetic/extension.ts",
                    "native": context,
                    "socket": str(path),
                    "target": environment[native.REGISTRATION],
                },
                Budget(1),
                {"pi": Adapter()},
            )


def test_same_sid_reload_keeps_core_label_and_captured_origin(runtime, tmp_path):
    first = register_scope(runtime, tmp_path, "first")
    second = register_scope(runtime, tmp_path, "second")
    context, identity, environment = runtime
    assert first["owner"] == second["owner"]
    assert first["owner"]["process"] == asdict(identity)
    target = Target(
        registration.selected_file(environment[native.REGISTRATION]),
        registration.read_context.path(context["launch_directory"]),
    )
    assert read_registration(target)["pi"]["socket"].endswith("second/native.sock")
    assert (
        registered_owner(target, read_registration(target))[0].agent_id
        == first["owner"]["agent_id"]
    )
    assert not registration.read_context.path(context["session_file"]).exists()


def test_different_sid_live_replacement_remains_refused(runtime, tmp_path):
    first = register_scope(runtime, tmp_path, "first")
    context, identity, environment = runtime
    changed = {**context, "session_id": "20000000-0000-4000-8000-000000000000"}
    with pytest.raises(GitHarnessError, match="another live runtime"):
        register_scope((changed, identity, environment), tmp_path, "second")
    assert (
        json.loads(registration.selected_file(first["target"]).read_text())["agent_id"]
        == first["owner"]["agent_id"]
    )


def test_finalization_uses_original_owner_and_stops_even_after_failed_sync(
    runtime, tmp_path, monkeypatch
):
    receipt = register_scope(runtime, tmp_path, "first")
    context, identity, environment = runtime
    seen = []

    def sync(store, adapters, env, request):
        assert store.environment.history_max_size > 0
        seen.append(("sync", request))
        raise ValueError("synthetic read failure")

    def stop(target, timeout, **options):
        seen.append(("stop", options))

    monkeypatch.setattr(registration, "synchronize", sync)
    monkeypatch.setattr(registration, "stop_workers", stop)
    result = registration.handle(
        "finalize",
        {"extension": "/synthetic/extension.ts", "native": None, "receipt": receipt},
        Budget(1),
        {"pi": Adapter()},
    )
    assert result == {"clean": False} and [item[0] for item in seen] == ["sync", "stop"]
    assert seen[0][1].require_owner is True
    assert seen[0][1].expected_owner == seen[1][1]["expected_owner"]
    assert seen[1][1]["agent_id"] == receipt["owner"]["agent_id"]
    assert seen[1][1]["session_id"] == context["session_id"]
    assert seen[1][1]["expected_owner"].process == identity
    assert registration.original_receipt(receipt, identity, environment)[1] == SID


def test_old_receipt_cannot_stop_newer_core_label(runtime, tmp_path):
    receipt = register_scope(runtime, tmp_path, "first")
    _, identity, environment = runtime
    forged = copy.deepcopy(receipt)
    forged["owner"]["agent_id"] = "different-original-label"
    # Parsing retains the captured label. Core's expected-owner CAS rejects it;
    # the helper never substitutes the descriptor's current label.
    assert (
        registration.original_receipt(forged, identity, environment)[2].agent_id
        == "different-original-label"
    )
    assert registration.finalize(forged, identity, environment, Budget(1), {"pi": Adapter()}) == {
        "clean": False
    }


@pytest.mark.parametrize("change", ["target", "session_id", "pid", "birth", "runtime", "extra"])
def test_receipt_identity_changes_are_refused_before_cleanup(runtime, tmp_path, change):
    receipt = register_scope(runtime, tmp_path, "first")
    _, identity, environment = runtime
    if change == "target":
        receipt["target"] += ".other"
    elif change == "session_id":
        receipt["session_id"] = "20000000-0000-4000-8000-000000000000"
    elif change == "pid":
        receipt["owner"]["process"]["pid"] += 1
    elif change == "birth":
        receipt["owner"]["process"]["created_at"] += 1
    elif change == "runtime":
        receipt["owner"]["runtime_id"] += "-other"
    else:
        receipt["extra"] = True
    with pytest.raises(ValueError):
        registration.original_receipt(receipt, identity, environment)


def test_prepare_has_no_registration_side_effect(runtime):
    context, _, environment = runtime
    result = registration.handle(
        "prepare",
        {"extension": "/synthetic/extension.ts", "native": context},
        Budget(1),
        {},
    )
    assert result["target"] == environment[native.REGISTRATION]
    assert not registration.selected_file(result["target"]).exists()


def test_unknown_fields_and_closing_registration_are_refused(runtime):
    context, _, environment = runtime
    with pytest.raises(ValueError):
        registration.handle(
            "prepare", {"extension": "/synthetic", "native": context, "extra": True}, Budget(1), {}
        )
    with pytest.raises(ValueError, match="state changed"):
        registration.handle(
            "register",
            {
                "extension": "/synthetic",
                "native": {**context, "closing": True},
                "target": environment[native.REGISTRATION],
                "socket": "/unused",
            },
            Budget(1),
            {},
        )


@pytest.mark.parametrize("raw", [b'{"value":1}\n', b"{}\n{}\n", b'{"a":1,"a":2}\n', b"{}"])
def test_owned_pipe_requires_one_unambiguous_complete_frame(raw):
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    try:
        os.write(writer, raw)
        os.close(writer)
        writer = None
        if raw == b'{"value":1}\n':
            assert registration.read_pipe(Budget(1), incoming, outgoing) == {"value": 1}
        else:
            with pytest.raises((ValueError, GitHarnessError)):
                registration.read_pipe(Budget(1), incoming, outgoing)
    finally:
        for fd in (incoming, writer, reader, outgoing):
            if fd is not None:
                os.close(fd)


def test_owned_pipe_deadline_does_not_wait_for_open_writer():
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    try:
        os.write(writer, b"{}\n")
        with pytest.raises((ValueError, GitHarnessError)):
            registration.read_pipe(Budget(0.02), incoming, outgoing)
    finally:
        for fd in (incoming, writer, reader, outgoing):
            os.close(fd)


@pytest.mark.parametrize(
    "message,code",
    [
        ("Pi native parent command differs", "native_command"),
        ("Pi native interactive mode differs", "native_mode"),
        ("/private/secret-api-key/value", "native_operation"),
    ],
)
def test_helper_rejection_diagnostic_is_bounded_and_content_free(
    monkeypatch, capsys, message, code
):
    def reject(*args):
        raise ValueError(message)

    monkeypatch.setattr(registration, "read_pipe", lambda *args: {})
    monkeypatch.setattr(registration, "handle", reject)
    assert registration.main(["prepare"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "git-harness Pi helper unverified: " + code + "\n"
    assert "secret-api-key" not in captured.err
