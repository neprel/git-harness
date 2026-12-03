"""Ordinary before/after: existing pending observations survive bounded stdout."""

import contextlib
import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path
from types import MethodType, SimpleNamespace
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from git_harness.errors import ExitCode, GitHarnessError  # noqa: E402
from git_harness.session import Target  # noqa: E402
from scripts import run_native  # noqa: E402
from tests.native.claude import controller, failure_projection  # noqa: E402

BASE = "e4e1a673f231d657b592ca58fd3a1724266f727d"


def frozen(relative):
    module = types.ModuleType("own_frozen_" + relative.replace("/", "_"))
    module.__file__ = str(Path(relative).resolve())
    raw = subprocess.check_output(["git", "show", f"{BASE}:works/{relative}"])
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


old_controller = frozen("tests/native/claude/controller.py")
old_runner = frozen("scripts/run_native.py")
reports = []
calls = []
with tempfile.TemporaryDirectory(prefix="gh-targeted-", dir="/tmp") as directory:
    home = Path(directory)
    for module in (old_controller, controller):
        sequence = []
        case = SimpleNamespace(
            state={},
            target=Target(home / "target.json", home),
            pane=10,
            known={10: 1.0},
            previous=None,
            previous_owner=None,
            expected_launch_sid=lambda: None,
        )
        case.track = lambda *args, sequence=sequence: sequence.append("track")
        case.pending_launch = MethodType(module.Scenario.pending_launch, case)
        error = GitHarnessError("invalid", "synthetic missing", ExitCode.INVALID)
        error.__cause__ = FileNotFoundError("synthetic missing")

        def registration(_target, error=error, sequence=sequence):
            sequence.append("registration")
            raise error

        def intent(_path, sequence=sequence):
            sequence.append("intent")
            return {
                "version": 1,
                "boot": "boot",
                "parent": {"pid": 10, "created_at": 1.0},
                "child": {"pid": 11, "created_at": 2.0},
                "previous": None,
                "harness": "claude",
                "session_id": None,
            }

        def alive(_identity, sequence=sequence):
            sequence.append("alive")
            return True

        def ancestry(*args, sequence=sequence):
            sequence.append("ancestry")
            return True

        with (
            patch.object(module, "read_registration", registration),
            patch.object(module, "_read_json", intent),
            patch.object(module, "local_boot", lambda: "boot"),
            patch.object(module, "process_alive", alive),
            patch.object(module, "process_descends", ancestry),
        ):
            assert module.Scenario.startup_pending(case) is True
        reports.append(case.state)
        calls.append(sequence)
    assert calls[0] == calls[1] == ["registration", "intent", "alive", "ancestry", "track"]
    assert "failure_observation" not in reports[0]
    observation = reports[1]["failure_observation"]
    assert observation["owned_startup_pending"] and observation["owned_pending_validated"]
    assert (
        observation["owned_registration_error_group"] == 4
        and observation["owned_registration_missing_cause"]
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("no guessed Native identity/file/process")

    with patch.object(failure_projection.os, "open", forbidden):
        unknown = failure_projection.metadata_facts(home, None, None, home)
    assert unknown["native_metadata_read"] is False and unknown["native_metadata_present"] is None
    observation.update(unknown)
    observation["arbitrary_private_counter"] = 424242
    encoded = []
    fact = {
        "case": "claude-ordinary",
        "error_type": "TimeoutError",
        "error_file": "controller.py",
        "error_line": 572,
        "frames": [],
        "observation": observation,
        "private": "PRIVATE_TOKEN_CONTEXT",
    }
    for module in (old_runner, run_native):
        with tempfile.TemporaryFile(mode="w+b") as output, contextlib.redirect_stdout(output):
            module.emit_claude_failure_facts([fact])
            output.seek(0)
            encoded.append(output.read())
    before = json.loads(encoded[0])["native_failure_facts"][0]["observation"]
    after = json.loads(encoded[1])["native_failure_facts"][0]["observation"]
    assert "owned_startup_pending" not in before and after["owned_startup_pending"] is True
    assert after["native_metadata_read"] is False and after["native_metadata_present"] is None
    assert all(
        value not in encoded[1]
        for value in (b"424242", b"PRIVATE_TOKEN_CONTEXT", str(home).encode())
    )
print(
    json.dumps(
        {
            "ordinary_control_only": True,
            "before_after_existing_call_sequence_identical": True,
            "pending_and_helper_validation_result_preserved": True,
            "before_new_closed_facts_retained": False,
            "after_new_closed_facts_retained": True,
            "owned_prepublication_metadata_file_reads": 0,
            "unknown_metadata_present_remains_null": True,
            "private_values_absent": True,
            "Native_client_invocations": 0,
            "terminal_inputs": 0,
            "host_configuration_changes": 0,
            "actual_hosted_cause_proven": False,
        },
        indent=2,
    )
)
