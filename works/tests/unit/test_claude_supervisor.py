"""One native child is simulated; no client, inference or user state is used."""

import json
import os
import subprocess
from types import SimpleNamespace

import psutil
import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.claude import read_context, supervisor
from git_harness.harnesses.claude.metadata import MetadataUnknown, Observation
from git_harness.session import NativeSession, Target

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def owned(workspace, monkeypatch):
    client = workspace.work / "claude"
    client.write_bytes(b"fixture executable bytes; never executed")
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr("git_harness.session.local_boot", lambda: pytest.fail("old boot admission"))
    client.chmod(0o700)
    helper = SimpleNamespace(pid=41, create_time=lambda: 100)
    process = SimpleNamespace(
        pid=42,
        create_time=lambda: 101,
        ppid=lambda: 41,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    monkeypatch.setattr(supervisor, "_process", lambda pid=None: helper if pid is None else process)
    calls = []
    env = dict(workspace.environment)
    target = Target((workspace.work / "agent.json").resolve(), workspace.work.resolve())
    descriptor = {"agent_id": "original", "harness": "claude", "claude": {"session_id": SID}}

    class Child:
        pid = 42
        returncode = None
        steps = 2
        native_code = 0

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            if timeout is not None:
                self.steps -= 1
                # A later publication does not change the captured original label.
                descriptor["agent_id"] = "newer"
            else:
                descriptor["agent_id"] = "newer"
                self.steps = 0
            if self.steps <= 0:
                self.returncode = self.native_code
                return self.returncode
            raise subprocess.TimeoutExpired("simulated native child", timeout)

    child = Child()

    def popen(args, **kwargs):
        calls.append(("spawn", args, kwargs))
        assert kwargs["env"] == env and kwargs["env"] is not env
        return child

    monkeypatch.setattr(supervisor.subprocess, "Popen", popen)
    metadata = Observation(
        42, 101.0, "linux::fixture", "fixture", workspace.work.resolve(), SID, "idle"
    )
    monkeypatch.setattr(supervisor.metadata, "observe", lambda *args: metadata)
    monkeypatch.setattr(supervisor.TmuxTransport, "discover_current", lambda *args: {})

    def register(target, native, adapter, timeout, **kwargs):
        calls.append(("register", native))
        assert "return_receipt" not in kwargs and timeout > 0
        assert read_context.home(native) == supervisor.native_home(env)
        return dict(descriptor)

    monkeypatch.setattr(supervisor, "register", register)
    checkpoint = SimpleNamespace(value=None)
    monkeypatch.setattr(
        supervisor,
        "HistoryStore",
        lambda target, environment: SimpleNamespace(snapshot=lambda: checkpoint.value),
    )

    def sync(store, adapters, environment, request):
        assert child.poll() is not None
        calls.append(("sync", request, dict(environment)))

    def stop(target, timeout, **kwargs):
        assert child.poll() is not None and timeout > 0
        calls.append(("stop", kwargs))

    monkeypatch.setattr(supervisor, "synchronize", sync)
    monkeypatch.setattr("git_harness.processes.stop_workers", stop)
    adapter = SimpleNamespace(name="claude")
    return SimpleNamespace(
        client=client,
        target=target,
        env=env,
        calls=calls,
        child=child,
        process=process,
        descriptor=descriptor,
        adapter=adapter,
        adapters={"claude": adapter},
        checkpoint=checkpoint,
    )


def run(owned, resumed=False):
    return supervisor.supervise(
        owned.target,
        owned.target.launch_directory,
        owned.env,
        owned.client,
        SID,
        resumed,
        owned.adapter,
        owned.adapters,
    )


def test_unverified_custom_project_layout_refuses_before_spawning(owned):
    owned.env["CLAUDE_CODE_PROJECT_DIR_NAME"] = "custom"
    with pytest.raises(supervisor.OwnedUnknown, match="project layouts"):
        run(owned)
    assert owned.calls == []


@pytest.mark.parametrize("resumed,option", [(False, "--session-id"), (True, "--resume")])
def test_one_child_original_receipt_only_at_child_exit(owned, resumed, option):
    assert run(owned, resumed) == 0
    assert [call[0] for call in owned.calls] == ["spawn", "register", "sync"]
    assert owned.calls[0][1] == [
        str(owned.client),
        option,
        SID,
    ]
    assert not any("channels" in arg for arg in owned.calls[0][1])
    assert owned.calls[0][2]["close_fds"] is True and "shell" not in owned.calls[0][2]
    request = owned.calls[2][1]
    assert request.expected_owner.agent_id == "original"
    assert request.expected_source.session_id == SID
    assert owned.descriptor["agent_id"] == "newer"


def checkpoint_context(owned):
    native = NativeSession("claude", SID, owned.target.launch_directory)
    return read_context.encode(native, supervisor.native_home(owned.env))


def set_checkpoint(owned, context):
    owned.checkpoint.value = SimpleNamespace(
        sessions={
            supervisor.SourceIdentity("claude", SID).key: SimpleNamespace(history_context=context)
        }
    )


def test_resume_keeps_exact_checkpoint_origin_with_new_release_observation(owned):
    context = checkpoint_context(owned)
    set_checkpoint(owned, context)
    assert run(owned, resumed=True) == 0
    native = next(call[1] for call in owned.calls if call[0] == "register")
    assert native.history_context == context
    assert json.loads(context)["client_version"] is None
    assert native.owner.process.pid == owned.child.pid
    assert owned.calls[-1][1].expected_owner.agent_id == "original"


@pytest.mark.parametrize("change", ["session_id", "launch_directory", "home", "malformed"])
def test_resume_checkpoint_origin_mismatch_never_registers_fresh_context(owned, change):
    value = json.loads(checkpoint_context(owned))
    if change == "session_id":
        value[change] = "20000000-0000-4000-8000-000000000000"
    elif change in {"launch_directory", "home"}:
        value[change] += "/other"
    else:
        value.pop("version")
    set_checkpoint(owned, json.dumps(value))
    assert run(owned, resumed=True) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]


def test_failed_final_sync_never_borrows_parent_workers(owned, monkeypatch):
    def fail(*args):
        owned.calls.append(("sync-failed", args[-1]))
        raise GitHarnessError("fixture", "synthetic sync failure")

    monkeypatch.setattr(supervisor, "synchronize", fail)
    assert run(owned) == 1
    assert owned.calls[-1][0] == "sync-failed"
    assert owned.calls[-1][1].expected_owner.agent_id == "original"


def test_helper_does_not_call_global_worker_cleanup(owned, monkeypatch):
    def fail(*args, **kwargs):
        raise GitHarnessError("fixture", "synthetic stop failure")

    monkeypatch.setattr("git_harness.processes.stop_workers", fail)
    assert run(owned) == 0


@pytest.mark.parametrize("code,expected", [(7, 7), (-15, 143)])
def test_native_failure_status_is_preserved(owned, code, expected):
    owned.child.native_code = code
    assert run(owned) == expected


def test_registration_failure_never_adopts_newest_label(owned, monkeypatch, capsys):
    def fail(*args, **kwargs):
        owned.calls.append(("register-failed",))
        raise GitHarnessError("fixture", "registration conflict")

    monkeypatch.setattr(supervisor, "register", fail)
    assert run(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn", "register-failed"]
    assert capsys.readouterr().err == (
        "git-harness: Claude owned startup did not confirm init: fixture: registration conflict\n"
    )


@pytest.mark.parametrize("error_type", [OSError, ValueError])
def test_unexpected_startup_error_reports_only_class(owned, monkeypatch, capsys, error_type):
    def fail(*args):
        raise error_type("private native payload") from RuntimeError("private cause")

    monkeypatch.setattr(supervisor.metadata, "observe", fail)
    owned.child.native_code = 7
    assert run(owned) == 7
    assert [call[0] for call in owned.calls] == ["spawn"]
    assert capsys.readouterr().err == (
        f"git-harness: Claude owned startup did not confirm init: {error_type.__name__}\n"
    )


def test_retryable_metadata_can_recover_without_warning(owned, monkeypatch, capsys):
    observe = supervisor.metadata.observe
    attempts = []

    def retry(*args):
        attempts.append(True)
        if len(attempts) == 1:
            raise MetadataUnknown("not ready")
        return observe(*args)

    monkeypatch.setattr(supervisor.metadata, "observe", retry)
    assert run(owned) == 0
    assert len(attempts) == 2
    assert [call[0] for call in owned.calls] == ["spawn", "register", "sync"]
    assert capsys.readouterr().err == ""


def test_missing_metadata_never_registers_or_finalizes(owned, monkeypatch, capsys):
    def missing(*args):
        raise MetadataUnknown("not ready")

    monkeypatch.setattr(supervisor.metadata, "observe", missing)
    assert run(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]
    assert "did not confirm init" in capsys.readouterr().err


def test_short_lived_child_keeps_its_native_exit(owned, monkeypatch, capsys):
    owned.child.steps = 0
    owned.child.native_code = 7

    def process(pid=None):
        if pid is not None:
            raise psutil.NoSuchProcess(pid, msg="private process detail")
        return SimpleNamespace(pid=41, create_time=lambda: 100)

    monkeypatch.setattr(supervisor, "_process", process)
    assert run(owned) == 7
    assert [call[0] for call in owned.calls] == ["spawn"]
    assert capsys.readouterr().err == (
        "git-harness: Claude owned startup did not confirm init: NoSuchProcess\n"
    )


def test_wrong_child_parent_cannot_register(owned, capsys):
    owned.process.ppid = lambda: 999
    assert run(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]
    assert capsys.readouterr().err == (
        "git-harness: Claude owned startup did not confirm init: "
        "Claude child association is unverified\n"
    )


def test_unavailable_executable_and_platform_refuse_before_spawn(owned, monkeypatch):
    owned.client.chmod(0o600)
    with pytest.raises(supervisor.OwnedUnknown):
        run(owned)
    assert owned.calls == []
    monkeypatch.setattr(supervisor, "supported_platform", lambda: False)
    with pytest.raises(supervisor.OwnedUnknown):
        run(owned)
    assert owned.calls == []


def test_caller_profile_change_cannot_change_finalization_environment(owned, monkeypatch):
    original_home = owned.env["CLAUDE_CONFIG_DIR"]
    original_wait = owned.child.wait

    def wait(timeout=None):
        owned.env["CLAUDE_CONFIG_DIR"] = "/other-native-profile"
        return original_wait(timeout)

    monkeypatch.setattr(owned.child, "wait", wait)
    assert run(owned) == 0
    sync = next(call for call in owned.calls if call[0] == "sync")
    assert sync[2]["CLAUDE_CONFIG_DIR"] == original_home


def test_ctrl_c_does_not_finalize_a_still_running_child(owned, monkeypatch):
    original_wait = owned.child.wait
    interrupted = []

    def wait(timeout=None):
        if not interrupted:
            interrupted.append(True)
            assert not any(call[0] == "sync" for call in owned.calls)
            raise KeyboardInterrupt
        return original_wait(timeout)

    monkeypatch.setattr(owned.child, "wait", wait)
    assert run(owned) == 0
    assert interrupted == [True]
    assert [call[0] for call in owned.calls] == ["spawn", "register", "sync"]


def test_unrelated_registration_reply_cannot_become_cleanup_receipt(owned, monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "register",
        lambda *args, **kwargs: {
            "agent_id": "newer", "harness": "other", "other": {"session_id": SID}
        },
    )
    assert run(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]


def test_foreign_child_uid_cannot_register(owned):
    owned.process.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    assert run(owned) == 1
    assert [call[0] for call in owned.calls] == ["spawn"]


def test_init_budget_expiry_does_not_end_the_native_child_early(owned, monkeypatch, capsys):
    clock = [0]
    attempts = []
    original_wait = owned.child.wait
    monkeypatch.setattr(supervisor.time, "monotonic", lambda: clock[0])

    def missing(*args):
        attempts.append(True)
        raise MetadataUnknown(f"not ready {len(attempts)}")

    def wait(timeout=None):
        clock[0] += 6
        return original_wait(timeout)

    monkeypatch.setattr(supervisor.metadata, "observe", missing)
    monkeypatch.setattr(owned.child, "wait", wait)
    owned.child.steps = 4
    assert run(owned) == 1
    assert clock[0] == 24 and owned.child.returncode == 0
    assert len(attempts) == 3
    assert [call[0] for call in owned.calls] == ["spawn"]
    assert capsys.readouterr().err == (
        "git-harness: Claude owned startup did not confirm init: not ready 3\n"
    )


def test_actual_metadata_refusal_detail_preserves_init_failure_and_native_exit(
    owned, monkeypatch, capsys
):
    def missing(*args):
        supervisor.metadata._budget(float("-inf"))

    monkeypatch.setattr(supervisor.metadata, "observe", missing)
    assert run(owned) == 1
    assert owned.child.returncode == 0
    assert [call[0] for call in owned.calls] == ["spawn"]
    warning = capsys.readouterr().err
    assert warning.startswith(
        "git-harness: Claude owned startup did not confirm init: "
        "Claude native metadata cannot be verified"
    )
    assert "metadata_site=_budget:" in warning and "metadata_fields=unknown" in warning
    assert str(owned.target.path) not in warning


@pytest.mark.parametrize("prior_refusal", [False, True])
def test_final_budget_refusal_preserves_prior_meaningful_failure_without_extending_init(
    owned, monkeypatch, capsys, prior_refusal
):
    from pathlib import Path

    clock = [0.0]
    attempts = []
    original_wait = owned.child.wait
    monkeypatch.setattr(supervisor.time, "monotonic", lambda: clock[0])
    owned.child.steps = 4

    def observe(*args):
        attempts.append(args[-1])
        if prior_refusal and len(attempts) == 1:
            supervisor.metadata._entry(
                SimpleNamespace(cmdline=lambda: []), Path("/unused"), owned.target.launch_directory
            )
        clock[0] = 1.01
        supervisor.metadata._budget(1.0)

    def wait(timeout=None):
        try:
            return original_wait(timeout)
        finally:
            if timeout is not None:
                clock[0] = 0.99

    monkeypatch.setattr(supervisor.metadata, "observe", observe)
    monkeypatch.setattr(owned.child, "wait", wait)
    result = supervisor.supervise(
        owned.target,
        owned.target.launch_directory,
        owned.env,
        owned.client,
        SID,
        False,
        owned.adapter,
        owned.adapters,
        init_timeout=1.0,
    )
    assert result == 1 and owned.child.returncode == 0 and clock[0] == 1.01
    assert [call[0] for call in owned.calls] == ["spawn"]
    warning = capsys.readouterr().err
    if prior_refusal:
        assert len(attempts) == 2 and 0 < attempts[-1] < 0.02
        assert "metadata_site=_entry:" in warning and "metadata_site=_budget:" not in warning
    else:
        assert len(attempts) == 1 and "metadata_site=_budget:" in warning


@pytest.mark.parametrize("stage", ["metadata", "registration"])
def test_actual_metadata_refusal_records_owning_helper_call_stage(
    owned, monkeypatch, capsys, stage
):
    from pathlib import Path

    def refused(*args, **kwargs):
        supervisor.metadata._entry(
            SimpleNamespace(cmdline=lambda: []), Path("/unused"), owned.target.launch_directory
        )

    monkeypatch.setattr(
        supervisor.metadata if stage == "metadata" else supervisor,
        "observe" if stage == "metadata" else "register",
        refused,
    )
    assert run(owned) == 1 and owned.child.returncode == 0
    assert [call[0] for call in owned.calls] == ["spawn"]
    warning = capsys.readouterr().err
    assert "metadata_site=_entry:" in warning and f"init_stage={stage}" in warning
    assert str(owned.target.path) not in warning


@pytest.mark.parametrize("mode", ["different", "own-hook", "unknown", "changed-during-lookup"])
def test_late_helper_requires_original_or_actual_own_child_selection(owned, monkeypatch, mode):
    from dataclasses import replace

    from git_harness import session
    from git_harness.processes import ProcessIdentity

    own = mode in {"own-hook", "changed-during-lookup"}
    newer_sid = SID if own else "20000000-0000-4000-8000-000000000000"
    newer = NativeSession(
        "claude", newer_sid, owned.target.launch_directory,
        owner=session.RuntimeOwner(
            "", ProcessIdentity(42, 101) if own else ProcessIdentity(99, 102),
        ),
    )
    newer = replace(newer, history_context=read_context.encode(
        newer, supervisor.native_home(owned.env),
    ))
    monkeypatch.setattr(session, "process_alive", lambda _: True)
    observed = supervisor.metadata.observe(None, None, None, None, None)
    published = []

    def metadata(*args):
        session.register(owned.target, newer, owned.adapter, 1)
        published.append(owned.target.path.read_bytes())
        monkeypatch.setattr(supervisor.metadata, "observe", lambda *args: observed)
        return observed

    def current(*args, **kwargs):
        if mode == "unknown":
            return None
        actual = replace(newer, owner=replace(
            newer.owner, agent_id=session.read_registration(owned.target)["agent_id"],
        ))
        if mode == "changed-during-lookup":
            replacement = replace(newer, session_id="30000000-0000-4000-8000-000000000000")
            session.register(owned.target, replacement, owned.adapter, 1)
            published.append(owned.target.path.read_bytes())
        return actual

    monkeypatch.setattr(supervisor.metadata, "observe", metadata)
    monkeypatch.setattr(supervisor, "register", session.register)
    monkeypatch.setattr(session, "current_session", current)
    assert run(owned) == (0 if mode == "own-hook" else 1)
    assert owned.target.path.read_bytes() == published[-1]
    expected_sid = (
        "30000000-0000-4000-8000-000000000000" if mode == "changed-during-lookup" else newer_sid
    )
    assert session.read_registration(owned.target)["claude"]["session_id"] == expected_sid
    assert [item[0] for item in owned.calls] == (
        ["spawn", "sync"] if mode == "own-hook" else ["spawn"]
    )


def test_receipt_keeps_complete_prepared_native_source_and_socket_identity(owned, monkeypatch):
    from dataclasses import replace

    from git_harness.harnesses.claude import inbox

    prepared, receipts = [], []
    def preserve(native, target, timeout):
        selected = replace(native, endpoints={"socket": "/synthetic/native.sock"})
        selected = replace(selected, history_context=read_context.encode(
            selected, supervisor.native_home(owned.env), client_version="prepared-version",
        ))
        prepared.append(selected)
        return selected
    def publish(target, native, adapter, timeout, **options):
        options["_prepare_session"](native)
        return dict(owned.descriptor)
    monkeypatch.setattr(inbox, "preserve_endpoint", preserve)
    monkeypatch.setattr(inbox, "endpoint", lambda value: (value, (1, 2)))
    monkeypatch.setattr(supervisor, "register", publish)
    monkeypatch.setattr(supervisor, "finalize", lambda receipt, *args, **kwargs:
                        receipts.append(receipt) or True)
    assert run(owned) == 0
    assert len(receipts) == len(prepared) == 1
    assert receipts[0].native == replace(prepared[0], owner=receipts[0].owner)
    assert receipts[0].native.owner.process == prepared[0].owner.process
    assert receipts[0].socket_identity == (1, 2)
