"""Exact full constructor: dead helper and delayed existing teardown. Native/Docker0."""

import ast
import json
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from types import SimpleNamespace

import psutil


@dataclass
class Identity:
    pid: int
    created_at: float


source = Path(__file__).with_name("owned-core-observed-controller.py").read_text()
parsed = ast.parse(source)
view = next(node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == "View")
results = []
for end_time, liveness in [
    (when, state) for when in (1.0, 25.0) for state in ("gone", False, None)
]:
    with tempfile.TemporaryDirectory(prefix="task011-observed-constructor-") as temporary:
        root = Path(temporary)
        runtime = root / "runtime"
        runtime.mkdir()
        intent = {
            "parent": {"pid": 111, "created_at": 1.0},
            "child": {"pid": 222, "created_at": 2.0},
        }
        (runtime / "launch.json").write_text(json.dumps(intent))
        clock = [0.0]

        def gone(pid):
            raise psutil.NoSuchProcess(pid)

        scope = {
            "active": None,
            "report": {"views": []},
            "http_count": lambda: 0,
            "CLI": ["fake-python", "-I", "-m", "git_harness"],
            "pty": SimpleNamespace(fork=lambda: (111, 0)),
            "identity": lambda pid: Identity(pid, 1.0),
            "asdict": asdict,
            "fcntl": SimpleNamespace(ioctl=lambda *args: None),
            "termios": SimpleNamespace(TIOCSWINSZ=1),
            "struct": SimpleNamespace(pack=lambda *args: b""),
            "time": SimpleNamespace(monotonic=lambda clock=clock: clock[0]),
            "remaining": lambda cap, clock=clock: min(cap, 95 - clock[0]),
            "json": json,
            "ProcessIdentity": Identity,
            "psutil": SimpleNamespace(
                Process=gone
                if liveness == "gone"
                else lambda pid: SimpleNamespace(ppid=lambda: 111),
                NoSuchProcess=psutil.NoSuchProcess,
            ),
            "process_alive": lambda process, liveness=liveness: (
                True if liveness == "gone" else liveness
            ),
            "os": SimpleNamespace(environ={}, waitstatus_to_exitcode=lambda status: status >> 8),
        }
        exec(
            compile(ast.Module(body=[view], type_ignores=[]), "<exact full constructor>", "exec"),
            scope,
        )

        def pump(self, end_time=end_time, clock=clock):
            clock[0] += 0.5
            if clock[0] >= end_time:
                self.status = 5 << 8

        actual_pump = scope["View"].pump
        scope["View"].pump = pump
        instance = scope["View"].__new__(scope["View"])
        try:
            instance.__init__(
                SimpleNamespace(
                    path=root / "selected.json", launch_directory=root, runtime_directory=runtime
                ),
                "synthetic",
            )
        except AssertionError as error:
            assert "Core exited 5 before registration" in str(error), str(error)
        else:
            raise AssertionError("failed startup accepted")
        assert instance.proof is None, "nonpositive helper must never grant a proof"
        if liveness == "gone":
            assert instance.state["helper_disappeared_during_observation"] == intent
        else:
            assert instance.state["helper_liveness_unverified"] == {
                "intent": intent,
                "alive": liveness,
            }
        assert clock[0] == end_time and clock[0] < 27 and 95 - clock[0] > 0
        # Same disappearance between process_alive and the read-only child inventory.
        instance.proof = intent
        instance.status = None
        scope["select"] = SimpleNamespace(select=lambda *args: ([], [], []))
        scope["os"].WNOHANG = 1
        scope["os"].waitpid = lambda pid, flags: (pid, 5 << 8)
        actual_pump(instance)
        assert instance.status == 5 << 8
        if liveness == "gone":
            assert instance.state["helper_disappeared_in_inventory"] == intent["child"]
        results.append(
            {
                "existing_cleanup_completed_at": end_time,
                "observed_Core_exit": 5,
                "secondary_NoSuchProcess_escaped": False,
                "helper_liveness": liveness,
                "positive_proof_accepted": False,
            }
        )
print(
    json.dumps(
        {
            "result": "passed",
            "native_invocations": 0,
            "Docker_invocations": 0,
            "actual_constructor_cases": results,
            "startup_observation": 27,
            "unchanged_controller_total": 95,
        },
        indent=2,
    )
)
