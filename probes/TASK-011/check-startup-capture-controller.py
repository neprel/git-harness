"""Exact controller fake exit/disappearance/outcome checks; native/Docker0."""

import ast
import json
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from types import SimpleNamespace

import psutil

parsed = ast.parse(Path(__file__).with_name("startup-capture-controller.py").read_text())
pump = next(
    node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == "pump"
)


@dataclass
class Identity:
    pid: int
    created_at: float


def gone(pid):
    raise psutil.NoSuchProcess(pid)


with tempfile.TemporaryDirectory(prefix="task011-startup-pump-") as temporary:
    root = Path(temporary)
    core = Identity(111, 1.0)
    intent = {"parent": asdict(core), "child": {"pid": 222, "created_at": 2.0}}
    (root / "launch.json").write_text(json.dumps(intent))
    scope = {
        "status": None,
        "proof": None,
        "trust_seen": None,
        "trust_selected": None,
        "trust_confirmed": False,
        "select": SimpleNamespace(select=lambda *args: ([], [], [])),
        "os": SimpleNamespace(waitpid=lambda pid, flags: (pid, 5 << 8), WNOHANG=1),
        "psutil": SimpleNamespace(Process=gone, NoSuchProcess=psutil.NoSuchProcess),
        "ProcessIdentity": Identity,
        "process_alive": lambda process: True,
        "report": {"notes": [], "known_native": []},
        "core": core,
        "master": 0,
        "target": SimpleNamespace(runtime_directory=root),
        "time": time,
        "json": json,
        "asdict": asdict,
    }
    exec(compile(ast.Module(body=[pump], type_ignores=[]), "<exact startup pump>", "exec"), scope)
    scope["pump"]()
    assert (
        scope["status"] == 5 << 8
        and scope["proof"] == intent
        and len(scope["report"]["notes"]) == 1
    )
outcome = next(
    node
    for node in ast.walk(parsed)
    if isinstance(node, ast.If)
    and isinstance(node.test, ast.Compare)
    and isinstance(node.test.left, ast.Subscript)
    and isinstance(node.test.left.value, ast.Name)
    and node.test.left.value.id == "report"
    and isinstance(node.test.left.slice, ast.Constant)
    and node.test.left.slice.value == "Core_exit"
    and isinstance(node.test.comparators[0], ast.Constant)
    and node.test.comparators[0].value == 0
)
for exit_code, initialized, records, expected in [
    (0, True, [], "startup_succeeded_not_reproduced"),
    (5, False, [{"message": "synthetic primary"}], "startup_refusal_captured"),
    (5, True, [{"message": "synthetic primary"}], "startup_refusal_captured"),
]:
    scope = {"report": {"Core_exit": exit_code}, "initialized": initialized, "records": records}
    exec(
        compile(ast.Module(body=[outcome], type_ignores=[]), "<exact startup outcome>", "exec"),
        scope,
    )
    assert scope["report"]["outcome"] == expected
try:
    exec(
        compile(ast.Module(body=[outcome], type_ignores=[]), "<missing refusal record>", "exec"),
        {"report": {"Core_exit": 5}, "initialized": False, "records": []},
    )
except AssertionError:
    pass
else:
    raise AssertionError("uncaptured refusal accepted")
bootstrap = ast.parse(Path(__file__).with_name("startup-capture-bootstrap.py").read_text())
assert not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "run_audited_client"
    for node in ast.walk(bootstrap)
)
print(
    json.dumps(
        {
            "result": "passed",
            "native_invocations": 0,
            "Docker_invocations": 0,
            "exact_pump_preserves_Core5_with_helper_disappearance": True,
            "refusal_requires_original_exception_capture": True,
            "success_means_not_reproduced": True,
            "bootstrap_has_no_native_launch_call": True,
        },
        indent=2,
    )
)
