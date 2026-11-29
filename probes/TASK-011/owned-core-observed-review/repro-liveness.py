"""Exact fixture constructor with synthetic helper liveness; never spawns processes."""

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


folder = Path(__file__).parent.parent
tree = ast.parse((folder / "owned-core-observed-controller.py").read_text())
view = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "View")
results = []
for alive in (False, None):
    with tempfile.TemporaryDirectory(prefix="observed-liveness-review-") as temporary:
        root = Path(temporary)
        runtime = root / "runtime"
        runtime.mkdir()
        intent = {"parent": {"pid": 111, "created_at": 1.0}, "child": {"pid": 222, "created_at": 2.0}}
        (runtime / "launch.json").write_text(json.dumps(intent))
        clock = [0.0]
        scope = {
            "active": None, "report": {"views": []}, "http_count": lambda: 0,
            "CLI": ["fake"], "pty": SimpleNamespace(fork=lambda: (111, 0)),
            "identity": lambda pid: Identity(pid, 1.0), "asdict": asdict,
            "fcntl": SimpleNamespace(ioctl=lambda *args: None),
            "termios": SimpleNamespace(TIOCSWINSZ=1),
            "struct": SimpleNamespace(pack=lambda *args: b""),
            "time": SimpleNamespace(monotonic=lambda: clock[0]),
            "remaining": lambda cap: min(cap, 95 - clock[0]), "json": json,
            "ProcessIdentity": Identity,
            "psutil": SimpleNamespace(Process=lambda pid: SimpleNamespace(ppid=lambda: 111), NoSuchProcess=psutil.NoSuchProcess),
            "process_alive": lambda process: alive,
            "os": SimpleNamespace(environ={}, waitstatus_to_exitcode=lambda status: status >> 8),
        }
        exec(compile(ast.Module(body=[view], type_ignores=[]), "<exact View>", "exec"), scope)

        def pump(self):
            clock[0] += 0.5
            if clock[0] >= 25:
                self.status = 5 << 8

        scope["View"].pump = pump
        instance = scope["View"].__new__(scope["View"])
        try:
            instance.__init__(SimpleNamespace(path=root / "selected.json", launch_directory=root, runtime_directory=runtime), "synthetic")
        except AssertionError as error:
            results.append({"process_alive": alive, "elapsed": clock[0], "message": str(error), "Core_exit_observed": instance.status is not None})
        else:
            raise AssertionError("failed startup accepted")
print(json.dumps({"native_Docker_Core_invocations": 0, "results": results}, indent=2))
