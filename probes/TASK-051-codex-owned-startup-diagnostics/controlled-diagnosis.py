"""Ordinary source/stub diagnosis; no Native executable, socket or owner input."""

import ast
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
import signal
import sys
import tempfile
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from git_harness import activation
from git_harness.activation import Budget
from git_harness.defaults import DEFAULTS
from git_harness.errors import GitHarnessError
from git_harness.harnesses.codex import api, launch, owned, registration
from git_harness.invocation import GUARD
from git_harness.validation import duration
from tests.support.clock import FakeClock


ROOT = Path(__file__).resolve().parents[2]
PROBE = Path(__file__).resolve().parent
assert Path(launch.__file__).resolve() == ROOT / "works/src/git_harness/harnesses/codex/launch.py"
facts = {"scope": "synthetic source and ordinary Python/stubs only", "main": []}


def forbidden(*args, **kwargs):
    raise AssertionError("Native/process/socket action forbidden in diagnosis")


with tempfile.TemporaryDirectory(prefix="gh-task051-") as temporary:
    root = Path(temporary).resolve()
    selected = root / "selected.json"
    previous = signal.getsignal(signal.SIGTERM)
    cases = [
        ("backend-exited", api.APIError("Codex owned server exited during startup"), 5),
        ("root-unavailable", api.APIError("Codex owned endpoint has no available direct root"), 5),
        ("shared-budget", GitHarnessError("uncertain_owner", "activation operation exceeded its total time budget"), 5),
        ("rpc-budget", api.APIError("Codex RPC operation exceeded its time budget"), 5),
        ("socket-timeout", TimeoutError("synthetic private exception detail"), 5),
        ("os-error", OSError("synthetic private exception detail"), 5),
        ("value-error", ValueError("synthetic private exception detail"), 5),
        ("runtime-error", RuntimeError("synthetic private exception detail"), 5),
        ("interrupt", KeyboardInterrupt(), 130),
        ("terminate", launch._Termination(), 143),
    ]
    for label, error, expected in cases:
        def fail(*args):
            print("synthetic pre-failure warning", file=sys.stderr)
            raise error

        err, out = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {registration.REGISTRATION: str(selected)}, clear=True), patch.object(launch, "run", fail), patch.object(launch.subprocess, "Popen", forbidden), redirect_stderr(err), redirect_stdout(out):
            code = launch.main([str(selected), str(root), ""])
        assert code == expected and not out.getvalue()
        assert signal.getsignal(signal.SIGTERM) == previous
        if expected == 5:
            assert err.getvalue() == "git-harness: Codex owned launch refused or failed\n"
        else:
            assert not err.getvalue()
        diagnostic = selected.parent / ".selected.json.runtime/diagnostics.log"
        assert set(diagnostic.read_text().splitlines()) == {"synthetic pre-failure warning"}
        assert not selected.exists()
        facts["main"].append({"case": label, "raised_type": type(error).__name__, "exit": code, "terminal_stderr": err.getvalue(), "reason_retained_in_diagnostics": False, "signal_restored": True, "registration_absent": True})

    with patch.dict(os.environ, {registration.REGISTRATION: str(selected)}, clear=True), patch.object(launch, "run", lambda *args: 37), patch.object(launch.subprocess, "Popen", forbidden):
        assert launch.main([str(selected), str(root), ""]) == 37
    facts["nonzero_child_status_preserved"] = 37

    package = root / "synthetic-package"
    package.mkdir()
    origin = package / "__init__.py"
    origin.write_text("# ordinary synthetic guard fixture\n")
    records = [("__init__.py", hashlib.sha256(origin.read_bytes()).hexdigest())]
    digest = hashlib.sha256(json.dumps(records, separators=(",", ":")).encode()).hexdigest()
    dispatch = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"
    assert GUARD.count(dispatch) == 1
    guard = GUARD.replace(dispatch, "raise SystemExit(91)")
    facts["guard"] = []
    for label, configured, installed, expected_origin, expected_digest, expected_code in [
        ("old-binding-new-install", "1.0.2", "1.0.3", str(origin), digest, 4),
        ("old-binding-old-install-still-present", "1.0.2", "1.0.2", str(origin), digest, 91),
        ("current-binding-current-install", "1.0.3", "1.0.3", str(origin), digest, 91),
        ("origin-changed", "1.0.2", "1.0.2", str(package / "other.py"), digest, 4),
        ("resource-changed", "1.0.2", "1.0.2", str(origin), "0" * 64, 4),
    ]:
        err, out = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["-c", configured, expected_origin, expected_digest]), patch.object(importlib.metadata, "version", lambda name: installed), patch.object(importlib.util, "find_spec", lambda name: SimpleNamespace(origin=str(origin))), redirect_stderr(err), redirect_stdout(out):
            try:
                exec(compile(guard, "<existing-GUARD-with-dispatch-sentinel>", "exec"), {})
            except SystemExit as result:
                code = result.code
            else:
                raise AssertionError("guard must exit")
        assert code == expected_code and not out.getvalue()
        assert ("installation_changed" in err.getvalue()) is (code == 4)
        facts["guard"].append({"case": label, "configured": configured, "synthetic_installed": installed, "exit": code, "dispatch_sentinel_reached": code == 91, "stderr": err.getvalue()})

clock = FakeClock()
running = SimpleNamespace(poll=lambda: None)
calls = []
token = object()


def client(*args):
    calls.append(args[-1])
    if len(calls) == 1:
        clock.advance(2)
        raise FileNotFoundError
    clock.advance(3)
    return token


with patch.object(activation, "time", SimpleNamespace(monotonic=clock.monotonic)), patch.object(launch, "time", SimpleNamespace(monotonic=clock.monotonic, sleep=clock.sleep)), patch.object(launch.api, "Client", client):
    budget = Budget(duration(DEFAULTS.timeout))
    assert launch._wait_ready(running, None, Path("/synthetic/control.sock"), Path("/synthetic/home"), budget) is token
    remaining_after_ready = budget.remaining()

    def unavailable_root(*args):
        clock.advance(remaining_after_ready + 0.001)
        return None

    with patch.object(owned, "root", unavailable_root):
        try:
            launch._bootstrap(token, running, running, Path("/synthetic"), None, budget)
        except GitHarnessError as error:
            exhausted = {"code": error.code, "reason": str(error), "exit": int(error.exit_code)}
        else:
            raise AssertionError("shared budget must expire")
facts["budget"] = {"default_seconds": duration(DEFAULTS.timeout), "ready_attempt_remaining_seconds": calls, "remaining_after_ready": remaining_after_ready, "bootstrap_same_budget_exhaustion": exhausted, "clock_elapsed": clock.elapsed, "no_real_sleep": True}

clock = FakeClock()
timeout_calls = []


def socket_timeout(*args):
    timeout_calls.append(args[-1])
    raise TimeoutError("synthetic private socket detail")


with patch.object(activation, "time", SimpleNamespace(monotonic=clock.monotonic)), patch.object(launch.api, "Client", socket_timeout):
    try:
        launch._wait_ready(running, None, Path("/synthetic/control.sock"), Path("/synthetic/home"), Budget(15))
    except TimeoutError:
        assert len(timeout_calls) == 1
    else:
        raise AssertionError("socket timeout must propagate without retry")
facts["socket_timeout_attempt_count"] = len(timeout_calls)

# Actual RPC error conversion, with no connection or Native process.
rpc = object.__new__(api.Client)
rpc.sequence = 0
rpc._send = lambda value: None
rpc._receive = lambda: {"id": 1, "error": {"message": "synthetic-private-payload-token"}}
try:
    rpc._request("initialize", {})
except api.APIError as error:
    assert str(error) == "Codex RPC request was not verified"
    facts["rpc_error_conversion"] = {"message": str(error), "synthetic_payload_not_echoed": True, "no_connection": True}
else:
    raise AssertionError("native error must refuse")

old_wheel = ROOT / "works/dist/task050-prior-artifacts/git_harness-1.0.2-py3-none-any.whl"
with zipfile.ZipFile(old_wheel) as archive:
    source = archive.read("git_harness/harnesses/codex/registration.py").decode()
tree = ast.parse(source)
mode = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "_mode")
namespace = {"SUBCOMMANDS": set()}
exec(compile(ast.fix_missing_locations(ast.Module(body=[mode], type_ignores=[])), "<retained-1.0.2-mode>", "exec"), namespace)
old_forms = {}
for label, argv in {"app-server": ["/synthetic/codex", "app-server", "--listen", "unix:///synthetic/socket"], "remote": ["/synthetic/codex", "--remote", "unix:///synthetic/socket"], "embedded": ["/synthetic/codex", "--no-daemon"]}.items():
    old_forms[label] = namespace["_mode"](argv, "synthetic-sid", "startup")
assert old_forms == {"app-server": False, "remote": False, "embedded": True}
facts["retained_1.0.2"] = {"wheel_sha256": hashlib.sha256(old_wheel.read_bytes()).hexdigest(), "registration_sha256": hashlib.sha256(source.encode()).hexdigest(), "owned_callback_present": any(isinstance(n, ast.FunctionDef) and n.name == "_owned_callback" for n in tree.body), "mode_control": old_forms, "not_owner_invocation_attestation": True}

observation = json.loads((PROBE / "owner-observation.json").read_text())
times = [datetime.fromisoformat(t.replace("Z", "+00:00")) for t in observation["native_error_utc"]]
facts["retained_timestamp_deltas_seconds"] = [(b - a).total_seconds() for a, b in zip(times, times[1:])]
facts["retained_timestamp_span_seconds"] = (times[-1] - times[0]).total_seconds()
facts["timestamp_limit"] = "No helper start, phase, exception or exit timestamp; cannot prove budget causality or map each timestamp to a specific native message."
(PROBE / "controlled-facts.json").write_text(json.dumps(facts, indent=2) + "\n")
print(json.dumps({"main_cases": len(facts["main"]), "guard_cases": len(facts["guard"]), "budget": facts["budget"], "old_forms": old_forms, "no_Native_owner_action": True}, indent=2))
