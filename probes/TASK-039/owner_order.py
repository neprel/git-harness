"""Ordinary owner + actual worker/TimerRuntime tick; controlled ordering only."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

PRODUCT = Path(__file__).resolve().parents[2] / "works"
sys.path.insert(0, str(PRODUCT))

import psutil  # noqa: E402

from git_harness.cli import main  # noqa: E402
from git_harness.defaults import DEFAULTS  # noqa: E402
from git_harness.errors import GitHarnessError  # noqa: E402
from git_harness.harnesses import HARNESSES  # noqa: E402
from git_harness.processes import ProcessIdentity, read_workers, stop_workers  # noqa: E402
from git_harness.session import (  # noqa: E402
    NativeSession,
    RuntimeOwner,
    Target,
    read_registration,
    register,
    registered_owner,
)
from git_harness.timers import TimerRuntime  # noqa: E402
from git_harness.validation import duration  # noqa: E402
from tests.support.timer_program import TimerHarness  # noqa: E402
from tests.support.workspace import Workspace  # noqa: E402


def worker():
    # Only scheduling of tick is replaced. CLI, initialization, receipt capture,
    # lease/publication, SIGTERM handling, actual tick/check_owner and finish run.
    def controlled_run(self, record):
        print("GATED_READY", flush=True)
        assert sys.stdin.buffer.readline() == b"check\n"
        self.tick()
        raise AssertionError("changed owner unexpectedly passed actual timer tick")

    TimerRuntime.run = controlled_run
    HARNESSES["fake"] = TimerHarness()
    del sys.argv[1]
    return main()


def exercise(case):
    children = []
    saved_environment = dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="task039-owner-") as temporary:
        workspace = Workspace(Path(temporary))
        os.environ.clear()
        os.environ.update(workspace.environment)
        events = []

        def spawn(argv):
            child = subprocess.Popen(
                argv,
                cwd=workspace.work,
                env=workspace.environment,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )
            children.append(child)
            return child

        def owner():
            child = spawn(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-c",
                    "import sys;print('OWNER_READY',flush=True);"
                    "assert sys.stdin.buffer.readline()==b'end\\n'",
                ]
            )
            assert child.stdout.readline() == b"OWNER_READY\n"
            return child

        def publish(child, label):
            process = psutil.Process(child.pid)
            identity = ProcessIdentity(child.pid, process.create_time())
            register(
                target,
                NativeSession(
                    "fake",
                    str(workspace.root),
                    workspace.work,
                    owner=RuntimeOwner("", identity, label),
                ),
                adapter,
                15,
            )
            return registered_owner(target, read_registration(target))[0]

        def end_original():
            output, errors = original.communicate(b"end\n")
            assert original.returncode == 0 and not output and not errors
            events.append("original_owner_exit0_observed")

        try:
            original = owner()
            target = Target(workspace.work / ".harness/agent.json", workspace.work)
            adapter = TimerHarness()
            (workspace.root / "timer-state.json").write_text('{"available":true,"activity":"idle"}')
            captured = publish(original, "original")
            events.append("original_owner_registered")
            process = spawn(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(Path(__file__).resolve()),
                    "worker",
                    "timer",
                    "--target",
                    str(target.path),
                    "--every",
                    "1h",
                    "--check-interval",
                    "1h",
                ]
            )
            while True:
                line = process.stdout.readline()
                assert line, "actual worker exited before initialization/publication"
                if line == b"GATED_READY\n":
                    break
            records = read_workers(target, "timers")
            assert len(records) == 1 and records[0]["pid"] == process.pid
            assert records[0]["status"] == "running"
            assert records[0]["created_at"] == psutil.Process(process.pid).create_time()
            assert records[0]["agent_id"] == captured.agent_id
            events.append("worker_initialized_receipt_captured_published_tick_gated")
            stop_refusal = None
            replacement = None
            if case != "clean-stop":
                if case != "unverified-proof":
                    end_original()
                if case == "replacement":
                    successor = owner()
                    replacement = publish(successor, "successor")
                    assert replacement != captured
                    events.append("different_live_owner_registered")
                elif case == "unverified-proof":
                    (target.runtime_directory / "owners.json").unlink()
                    assert original.poll() is None
                    assert registered_owner(target, read_registration(target)) == (None, None)
                    events.append("local_owner_proof_removed_original_still_alive")
            before = target.path.read_bytes()
            if case in {"clean-stop", "owner-exit-stop-first"}:
                events.append("captured_owner_stop_before_tick")
                assert stop_workers(
                    target,
                    duration(DEFAULTS.stop_timeout),
                    expected_owner=captured,
                    adapters={"fake": adapter},
                ) == [records[0]["id"]]
            else:
                if case in {"replacement", "unverified-proof"}:
                    try:
                        stop_workers(
                            target,
                            duration(DEFAULTS.stop_timeout),
                            expected_owner=captured,
                            adapters={"fake": adapter},
                        )
                    except GitHarnessError as error:
                        stop_refusal = {"exit": int(error.exit_code), "category": error.code}
                    else:
                        raise AssertionError(
                            "captured callback did not refuse changed/unknown owner"
                        )
                    assert stop_refusal == {"exit": 6, "category": "owner_changed"}
                    assert process.poll() is None
                    events.append("captured_owner_stop_refused6_worker_still_alive")
                events.append("release_actual_tick_after_owner_change")
                process.stdin.write(b"check\n")
                process.stdin.flush()
            output, errors = process.communicate()
            expected = 0 if case in {"clean-stop", "owner-exit-stop-first"} else 6
            assert process.returncode == expected
            category = errors.decode().split(":", 1)[0] if errors else None
            assert category == (None if expected == 0 else "owner_changed")
            assert not output
            events.append("worker_exit_observed")
            assert read_workers(target, "timers") == []
            assert target.path.read_bytes() == before
            assert not (workspace.root / "timer-admissions.jsonl").exists()
            if case in {"clean-stop", "unverified-proof"}:
                assert original.poll() is None
            if replacement:
                assert registered_owner(target, read_registration(target)) == (replacement, True)
                assert successor.poll() is None
            return {
                "case": case,
                "events": events,
                "worker_exit": process.returncode,
                "worker_error_category": category,
                "captured_stop_refusal": stop_refusal,
                "worker_records_after_exit": 0,
                "registration_preserved": True,
                "no_delivery": True,
                "replacement_preserved": bool(replacement),
            }
        finally:
            for child in reversed(children):
                if child.poll() is None:
                    child.terminate()
                child.communicate()
            assert all(child.poll() is not None for child in children)
            os.environ.clear()
            os.environ.update(saved_environment)


if __name__ == "__main__":
    if sys.argv[1:2] == ["worker"]:
        raise SystemExit(worker())
    for case in (
        "clean-stop",
        "owner-exit-stop-first",
        "owner-exit-check-first",
        "replacement",
        "unverified-proof",
    ):
        print(json.dumps(exercise(case), separators=(",", ":")), flush=True)
