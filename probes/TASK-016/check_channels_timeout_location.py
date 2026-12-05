"""Known timeout fields from actual ordinary roots and actual Channels handlers."""

import ast
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path.insert(0, str(Path.cwd()))
from tests.native.claude import channel_capsule, channel_controller, failure_projection
from tests.support.native_isolation import record_failure
from tests.support.workspace import Processes, Workspace
from tests.unit.test_claude_failure_stdout import emit

records = []
with tempfile.TemporaryDirectory(prefix="task016-channel-timeout-") as temporary:
    root = Path(temporary).resolve()
    actor = root / "channel_controller.py"
    actor.write_text(
        "import os,time\n"
        "if os.environ['COUNTER_MODE']=='stall':time.sleep(5)\n"
        "if os.environ['COUNTER_MODE']=='nonzero':raise SystemExit(7)\n"
        "print('controlled frame')\n"
    )
    stub = root / "tmux"
    stub.write_text("#!" + sys.executable + "\n" + actor.read_text())
    stub.chmod(0o700)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            failure_projection, "sys", SimpleNamespace(platform="darwin", executable=sys.executable)
        )
        for kind in ("renderer", "controller-root"):
            for mode in ("normal", "nonzero", "stall"):
                environment = dict(
                    os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"], COUNTER_MODE=mode
                )
                state = {}
                caught = None
                try:
                    if kind == "renderer":
                        renderer = SimpleNamespace(
                            environment=environment, socket=root / "PRIVATE_SOCKET"
                        )
                        output = channel_controller.Renderer.tmux(renderer, "capture-pane", "-p")
                        assert output == "controlled frame\n"
                    else:
                        space = root / (kind + "-" + mode)
                        space.mkdir()
                        workspace = Workspace(space)
                        workspace.environment = environment
                        owned = Processes(workspace)
                        wrapper = compile(
                            "result=owned.capture(command, timeout=1)",
                            str(root / "channel_capsule.py"),
                            "exec",
                        )
                        scope = {
                            "owned": owned,
                            "command": [
                                sys.executable,
                                "-I",
                                "-B",
                                str(actor),
                                "PRIVATE_OUTPUT",
                                "PRIVATE_CLIENT",
                            ],
                        }
                        exec(wrapper, scope)
                        assert scope["result"].returncode == (7 if mode == "nonzero" else 0)
                except (RuntimeError, subprocess.TimeoutExpired) as error:
                    caught = error
                    before = (
                        copy.deepcopy(getattr(error, "cmd", None)),
                        getattr(error, "timeout", None),
                        error.__traceback__,
                    )
                    failure_projection.observe_timeout(state, error)
                    assert before == (
                        getattr(error, "cmd", None),
                        getattr(error, "timeout", None),
                        error.__traceback__,
                    )
                if mode == "stall":
                    assert isinstance(caught, subprocess.TimeoutExpired)
                    facts = state["failure_observation"]
                    assert facts["timeout_command_kind"] == (1 if kind == "renderer" else 3)
                    assert facts["timeout_operation"] == (2 if kind == "renderer" else 3)
                    assert facts["timeout_limit_ms"] == (2000 if kind == "renderer" else 1000)
                    assert facts["timeout_caller_file"] == (3 if kind == "renderer" else 4)
                    row = record_failure(
                        root / "closed",
                        "claude-channels",
                        {"controller": dict(state, error_type="TimeoutExpired", result="failed")},
                    )
                    with pytest.MonkeyPatch.context() as output_patch:
                        public = json.loads(emit(output_patch, [row]))["native_failure_facts"][0]
                    assert all(public["observation"][k] == v for k, v in facts.items())
                    assert "PRIVATE" not in json.dumps(public)
                    # Execute the unchanged structural handlers at their real scope.
                    module = channel_controller if kind == "renderer" else channel_capsule
                    tree = ast.parse(Path(module.__file__).read_bytes())
                    if kind == "renderer":
                        cls = next(
                            n
                            for n in tree.body
                            if isinstance(n, ast.ClassDef) and n.name == "Scenario"
                        )
                        method = next(
                            n
                            for n in cls.body
                            if isinstance(n, ast.FunctionDef) and n.name == "run"
                        )
                    else:
                        method = next(
                            n
                            for n in tree.body
                            if isinstance(n, ast.FunctionDef) and n.name == "exercise"
                        )
                    actual = next(n for n in method.body if isinstance(n, ast.Try))
                    controlled = ast.Try(
                        body=ast.parse("raise original").body,
                        handlers=actual.handlers,
                        orelse=[],
                        finalbody=ast.parse('events.append("cleanup")').body,
                    )
                    for observer_fails in (False, True):
                        report = {}
                        events = []

                        def save(events=events):
                            events.append("save")

                        def observer(value, error, events=events, observer_fails=observer_fails):
                            events.append("observer")
                            if observer_fails:
                                raise OSError("controlled optional observer failure")
                            failure_projection.observe_timeout(value, error)

                        scope = dict(
                            vars(module),
                            original=caught,
                            events=events,
                            report=report,
                            self=SimpleNamespace(report=report, save=save),
                            observe_timeout=observer,
                        )
                        rethrown = None
                        try:
                            exec(
                                compile(
                                    ast.fix_missing_locations(
                                        ast.Module(body=[controlled], type_ignores=[])
                                    ),
                                    "actual-Channels-handler",
                                    "exec",
                                ),
                                scope,
                            )
                        except subprocess.TimeoutExpired as error:
                            rethrown = error
                        assert (
                            report["result"] == "failed"
                            and report["error_type"] == "TimeoutExpired"
                        )
                        assert events == (
                            ["observer", "save", "cleanup"]
                            if kind == "renderer"
                            else ["observer", "cleanup"]
                        )
                        assert (rethrown is caught) if kind == "renderer" else (rethrown is None)
                else:
                    assert "failure_observation" not in state
                    assert (caught is not None) == (kind == "renderer" and mode == "nonzero")
                assert not psutil.Process().children(recursive=True)
                records.append(
                    {
                        "kind": kind,
                        "mode": mode,
                        "exception_type": type(caught).__name__ if caught else None,
                        "timeout_facts": state.get("failure_observation"),
                        "all_owned_children_reaped": True,
                        "nonpositive_timeout_never_acceptance": True,
                    }
                )
print(
    json.dumps(
        {
            "cases": records,
            "actual_handlers_checked_with_optional_observer_failure": 4,
            "Native_invocations": 0,
            "new_subprocesses_only_ordinary_controlled_actors": True,
            "historical_CI_cause_proved": False,
        },
        indent=2,
    )
)
