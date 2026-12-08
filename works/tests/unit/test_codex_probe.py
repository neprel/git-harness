"""Owned snapshot composition, mocked tmux only; no user/native terminal access."""

import json
import os
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeRequest
from git_harness.harnesses.codex import probe, registration
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from git_harness.tmux import TmuxTransport

pytestmark = pytest.mark.unit
FIXTURES = Path(__file__).parents[1] / "fixtures/codex/terminal"
CAPTURE = json.loads((FIXTURES / "capture.json").read_text())


@pytest.fixture
def owned(workspace, monkeypatch):
    process = psutil.Process()
    identity = ProcessIdentity(process.pid, process.create_time())
    executable = workspace.work / "synthetic-native"
    executable.write_bytes(b"synthetic identity, never executed")
    monkeypatch.setattr(registration, "_supported_platform", lambda: True)
    facts = (
        identity,
        os.getuid(),
        executable,
        (str(executable), "--no-daemon", "--no-alt-screen", "synthetic prompt"),
        workspace.work.resolve(),
        {"HOME": str(workspace.root)},
    )
    monkeypatch.setattr(registration, "_snapshot", lambda process: facts)
    monkeypatch.setattr(
        probe, "_process", lambda pid: SimpleNamespace(terminal=lambda: "/dev/tty-test")
    )
    native = NativeSession(
        "codex",
        CAPTURE["session_id"],
        workspace.work,
        {"tmux_pane_id": "%7", "tmux_socket": str(workspace.work / "tmux.sock")},
        owner=RuntimeOwner("registered-label", identity, "codex:" + CAPTURE["session_id"]),
    )
    frame = CAPTURE["snapshots"]["wide-empty"]
    metadata = {
        "pane_id": "%7",
        "pane_pid": str(process.pid),
        "pane_tty": "/dev/tty-test",
        "socket_path": native.endpoints["tmux_socket"],
        "bracket_paste_flag": "1",
        **frame,
    }
    metadata["pane_pid"] = str(process.pid)
    metadata["pane_tty"] = "/dev/tty-test"
    transport = TmuxTransport()
    calls = []
    texts = {
        "plain": (FIXTURES / "wide-empty.txt").read_text(),
        "styled": (FIXTURES / "wide-empty-styled.txt").read_text(),
    }
    common = [
        "%7",
        str(process.pid),
        "0",
        "0",
        "0",
        "/dev/tty-test",
        native.endpoints["tmux_socket"],
    ]

    def run(socket, args, timeout, data=None, environment=None):
        calls.append((socket, list(args), timeout, data))
        assert timeout > 0
        if args[0] == "display-message":
            if args[-1] == probe._FORMAT:
                return "\t".join(metadata[key] for key in probe._FIELDS) + "\n"
            return "\t".join(common) + "\n"
        if args[0] == "capture-pane":
            return texts["styled" if "-e" in args else "plain"]
        raise AssertionError("read-only candidate issued terminal input")

    monkeypatch.setattr(transport, "_run", run)
    monkeypatch.setattr(transport, "_foreground", lambda *args: True)
    return SimpleNamespace(
        request=ProbeRequest(native, 2),
        transport=transport,
        metadata=metadata,
        calls=calls,
        texts=texts,
        facts=facts,
        common=common,
        run=run,
    )


def test_retained_frame_composes_owner_foreground_and_coherent_capture(owned):
    result = probe.capture_owned(owned.request, owned.transport)
    assert result is not None
    assert result.visible.session_id == CAPTURE["session_id"]
    assert result.visible.text == ""
    assert result.owner == owned.request.session.owner
    assert result.pane_id == "%7"
    assert len([c for c in owned.calls if c[1][0] == "capture-pane"]) == 4
    assert all(c[0] == owned.request.session.endpoints["tmux_socket"] for c in owned.calls)
    assert all(c[2] <= owned.request.timeout for c in owned.calls)


def test_owned_line_is_still_unknown_and_never_enables_shared_send(owned):
    result = probe.probe(owned.request, owned.transport)
    assert result.available is None and result.status == Activity.UNKNOWN
    assert not result.safe_terminal and not result.safe_queue
    assert "complete Codex composer/modality" in result.reason
    sent = owned.transport.send(
        owned.request.session,
        "hello",
        2,
        lambda expected: probe.probe(
            replace(owned.request, expected_input=expected), owned.transport
        ),
    )
    assert sent.status == DeliveryStatus.DEFERRED
    assert not any(c[1][0] in {"load-buffer", "paste-buffer", "send-keys"} for c in owned.calls)


def test_retained_exact_draft_is_owned_but_not_empty_or_safe(owned):
    for kind, suffix in (("plain", ""), ("styled", "-styled")):
        owned.texts[kind] = (FIXTURES / ("wide-unsent-draft" + suffix + ".txt")).read_text()
    owned.metadata.update(CAPTURE["snapshots"]["wide-unsent-draft"])
    owned.metadata.update(pane_pid=str(owned.facts[0].pid), pane_tty="/dev/tty-test")
    assert probe.capture_owned(owned.request, owned.transport) is None
    request = replace(owned.request, expected_input=CAPTURE["expected_draft"])
    result = probe.capture_owned(request, owned.transport)
    assert result.visible.text == CAPTURE["expected_draft"]
    assert not probe.probe(request, owned.transport).safe_terminal


@pytest.mark.parametrize(
    "field,value",
    [
        ("pane_id", "%8"),
        ("pane_pid", "999999"),
        ("pane_tty", "/dev/other"),
        ("socket_path", "relative"),
        ("socket_path", "/other/socket"),
        ("pane_dead", "1"),
        ("pane_in_mode", "1"),
        ("pane_input_off", "1"),
        ("bracket_paste_flag", "0"),
        ("cursor_flag", "0"),
        ("alternate_on", "1"),
        ("pane_width", "not-int"),
    ],
)
def test_wrong_pane_or_unsafe_metadata_refuses(owned, field, value):
    owned.metadata[field] = value
    assert probe.capture_owned(owned.request, owned.transport) is None


@pytest.mark.parametrize(
    "change", ["cursor", "geometry", "plain", "styled", "process", "foreground"]
)
def test_capture_changes_refuse_instead_of_retrying_or_touching_input(owned, monkeypatch, change):
    count = 0

    def run(socket, args, timeout, **kwargs):
        nonlocal count
        if args[0] == "capture-pane":
            count += 1
            if count == 2:
                if change == "cursor":
                    owned.metadata["cursor_x"] = "3"
                elif change == "geometry":
                    owned.metadata["pane_width"] = "121"
                elif change == "plain":
                    owned.texts["plain"] += "changed\n"
                elif change == "styled":
                    owned.texts["styled"] += "changed\n"
                elif change == "process":
                    monkeypatch.setattr(
                        registration,
                        "_snapshot",
                        lambda process: (*owned.facts[:-1], {"HOME": "/different"}),
                    )
                else:
                    monkeypatch.setattr(owned.transport, "_foreground", lambda *args: False)
        return owned.run(socket, args, timeout, **kwargs)

    monkeypatch.setattr(owned.transport, "_run", run)
    assert probe.capture_owned(owned.request, owned.transport) is None
    assert count == 4


@pytest.mark.parametrize(
    "surface",
    ["[Image #1]", "[Pasted Content 2000 chars]", "[Pasted Content 2000 chars #2]", "╭ Approval ╮"],
)
def test_visible_atomic_input_or_dialog_shaped_surface_refuses(owned, surface):
    for key in ("plain", "styled"):
        rows = owned.texts[key].splitlines()
        rows[15] = surface
        owned.texts[key] = "\n".join(rows) + "\n"
    assert probe.capture_owned(owned.request, owned.transport) is None


@pytest.mark.parametrize(
    "change", ["owner", "runtime", "birth", "executable", "uid", "cwd", "mode", "platform"]
)
def test_native_owner_is_not_inferred_from_footer_or_pane(owned, monkeypatch, change):
    native = owned.request.session
    if change == "owner":
        native = replace(native, owner=None)
    elif change == "runtime":
        native = replace(native, owner=replace(native.owner, runtime_id="other"))
    elif change == "birth":
        native = replace(
            native, owner=replace(native.owner, process=replace(native.owner.process, created_at=1))
        )
    elif change == "executable":
        owned.facts[2].unlink()
    elif change == "platform":
        monkeypatch.setattr(registration, "_supported_platform", lambda: False)
    else:
        facts = list(owned.facts)
        if change == "uid":
            facts[1] += 1
        elif change == "cwd":
            facts[4] = Path("/different")
        else:
            facts[3] = ("codex", "app-server")
        monkeypatch.setattr(registration, "_snapshot", lambda process: tuple(facts))
    assert probe.capture_owned(replace(owned.request, session=native), owned.transport) is None
    assert not owned.calls


def test_different_actual_executable_cannot_use_original_probe_entry(owned, monkeypatch):
    original = owned.facts
    other = original[2].with_name("different-actual-executable")
    other.write_bytes(b"different regular executable")
    other.chmod(0o700)
    monkeypatch.setattr(
        registration, "_snapshot", lambda process: (*original[:2], other, *original[3:])
    )
    assert probe.capture_owned(owned.request, owned.transport) is None
    assert not owned.calls


@pytest.mark.parametrize("mode", ["absolute_alias", "relative_alias", "path_alias"])
def test_canonical_native_entry_aliases_preserve_private_probe(owned, monkeypatch, mode):
    original = owned.facts
    alias = original[4] / "native-alias"
    alias.symlink_to(original[2])
    original[2].chmod(0o700)
    entry = (
        str(alias)
        if mode == "absolute_alias"
        else "./native-alias"
        if mode == "relative_alias"
        else "native-alias"
    )
    environment = {**original[5], "PATH": "."}
    changed = (*original[:3], (entry, *original[3][1:]), original[4], environment)
    monkeypatch.setattr(registration, "_snapshot", lambda process: changed)
    assert probe.capture_owned(owned.request, owned.transport) is not None


def test_private_probe_cannot_fill_missing_native_path_from_observer(owned, monkeypatch):
    original = owned.facts
    alias = original[4] / "native-alias"
    alias.symlink_to(original[2])
    original[2].chmod(0o700)
    environment = {key: value for key, value in original[5].items() if key != "PATH"}
    changed = (*original[:3], ("native-alias", *original[3][1:]), original[4], environment)
    monkeypatch.setattr(registration, "_snapshot", lambda process: changed)
    monkeypatch.setenv("PATH", str(alias.parent))
    assert probe.capture_owned(owned.request, owned.transport) is None


def test_unknown_snapshot_is_unknown_probe(owned):
    owned.metadata["cursor_flag"] = "0"
    result = probe.probe(owned.request, owned.transport)
    assert result.available is None and not result.safe_terminal
    assert "foreground input is unverified" in result.reason


def test_total_deadline_and_subprocess_failures_refuse(owned, monkeypatch):
    assert probe.capture_owned(replace(owned.request, timeout=0), owned.transport) is None
    assert owned.calls == []

    def failed(*args, **kwargs):
        raise subprocess.TimeoutExpired("tmux", 1)

    monkeypatch.setattr(owned.transport, "_run", failed)
    assert probe.capture_owned(owned.request, owned.transport) is None


def test_unsafe_shared_pane_and_malformed_combined_metadata_refuse(owned, monkeypatch):
    owned.common[0] = "%8"
    assert probe.capture_owned(owned.request, owned.transport) is None
    owned.common[0] = "%7"

    def malformed(socket, args, timeout, **kwargs):
        if args[-1] == probe._FORMAT:
            return "too few fields\n"
        return owned.run(socket, args, timeout, **kwargs)

    monkeypatch.setattr(owned.transport, "_run", malformed)
    assert probe.capture_owned(owned.request, owned.transport) is None


def test_known_history_origin_must_match_actual_process_profile(owned):
    from git_harness.harnesses.codex import read_context
    from git_harness.harnesses.codex.storage import native_home

    native = owned.request.session
    same = replace(
        native, history_context=read_context.encode(native, native_home(owned.facts[-1]))
    )
    assert probe.capture_owned(replace(owned.request, session=same), owned.transport) is not None
    wrong = replace(native, history_context=read_context.encode(native, Path("/other-native-home")))
    assert probe.capture_owned(replace(owned.request, session=wrong), owned.transport) is None


def test_native_snapshot_birth_mismatch_refuses_before_tmux(owned, monkeypatch):
    changed = (replace(owned.facts[0], created_at=1), *owned.facts[1:])
    monkeypatch.setattr(registration, "_snapshot", lambda process: changed)
    assert probe.capture_owned(owned.request, owned.transport) is None
    assert owned.calls == []


def test_restored_native_capture_with_incoherent_cursor_refuses(owned):
    for kind, suffix in (("plain", ""), ("styled", "-styled")):
        owned.texts[kind] = (FIXTURES / ("wide-restored" + suffix + ".txt")).read_text()
    owned.metadata.update(CAPTURE["snapshots"]["wide-restored"])
    owned.metadata.update(pane_pid=str(owned.facts[0].pid), pane_tty="/dev/tty-test")
    assert probe.capture_owned(owned.request, owned.transport) is None
