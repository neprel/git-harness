"""Ordinary loopback counter; no Native process and no historical-cause claim."""

import ast
import hashlib
import inspect
import json
import subprocess
import sys
import threading
import time
from contextlib import contextmanager, suppress
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.cwd()))
from git_harness.defaults import DEFAULTS
from git_harness.validation import duration
from tests.unit import test_opencode_missing as target
from tests.unit.test_opencode_api import VERSION

function = target.test_absent_row_never_bypasses_busy_or_existing_view_rules
current_source = inspect.getsource(function)
baseline = (
    Path(sys.argv[1]).read_bytes()
    if len(sys.argv) > 1
    else subprocess.check_output(
        ["git", "show", "23258c86:works/tests/unit/test_opencode_missing.py"]
    )
)
assert (
    hashlib.sha256(baseline).hexdigest()
    == "2298583d4f94140775192f5aed4689dffad24cac80718e2d3bd3d80c2b8a6840"
)
node = next(
    n
    for n in ast.parse(baseline).body
    if isinstance(n, ast.FunctionDef) and n.name == function.__name__
)
source = ast.get_source_segment(baseline.decode(), node)
default = duration(DEFAULTS.timeout)
assert default == 15 and 1 < 1.2 < default
original_server = target.server
original_probe = target.witness.WitnessAdapter.probe
records = []
for name, delay, allowance in [
    ("original-fast", 0, 1),
    ("original-delayed", 1.2, 1),
    ("default-delayed", 1.2, default),
]:
    seen_threads = []
    observations = {}

    @contextmanager
    def delayed_server(seen_threads=seen_threads, delay=delay, observations=observations):
        with original_server() as (state, client):

            def info(handler):
                seen_threads.append(threading.current_thread())
                state["info_count"] += 1
                if state["info_count"] == 1:
                    time.sleep(delay)
                raw = json.dumps({"version": VERSION, "pid": 5151}).encode()
                with suppress(OSError):
                    handler.send_response(200)
                    handler.send_header("Content-Length", str(len(raw)))
                    handler.end_headers()
                    handler.wfile.write(raw)

            state["overrides"]["GET", "/api/info"] = info
            try:
                yield state, client
            finally:
                for thread in seen_threads:
                    thread.join(5)
                observations["requests"] = [path for _, path, *_ in state["requests"]]
                observations["all_handler_threads_ended"] = all(
                    not t.is_alive() for t in seen_threads
                )

    def observed_probe(self, request, observations=observations):
        observations["request_timeout"] = request.timeout
        started = time.monotonic()
        result = original_probe(self, request)
        observations.update(
            elapsed=time.monotonic() - started,
            available=result.available,
            status=result.status.value,
            known_unverified_reason=result.reason == "native backend or binding is unverified",
        )
        return result

    tree = ast.parse(source)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
    node.decorator_list = []
    changes = 0
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "ProbeRequest":
            assert len(n.args) == 2 and isinstance(n.args[1], ast.Constant) and n.args[1].value == 1
            n.args[1] = ast.Constant(allowance)
            changes += 1
    assert changes == 1
    namespace = dict(function.__globals__)
    namespace["server"] = delayed_server
    exec(
        compile(ast.fix_missing_locations(tree), "exact-unit-function-budget-counter", "exec"),
        namespace,
    )
    success = True
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(target.witness.WitnessAdapter, "probe", observed_probe)
        try:
            namespace[function.__name__](patch, "current", False)
        except AssertionError:
            success = False
    assert observations["all_handler_threads_ended"]
    assert observations["request_timeout"] == allowance
    if name == "original-delayed":
        assert (
            not success
            and observations["available"] is None
            and observations["status"] == "unknown"
            and observations["known_unverified_reason"]
        )
    else:
        assert success and observations["available"] is True and observations["status"] == "idle"
    records.append(
        {
            "case": name,
            "first_health_delay_seconds": delay,
            "test_assertions_pass": success,
            **observations,
        }
    )
result = {
    "source_function_sha256": hashlib.sha256(source.encode()).hexdigest(),
    "current_function_sha256": hashlib.sha256(current_source.encode()).hexdigest(),
    "default_timeout": DEFAULTS.timeout,
    "function_assertions_unchanged": True,
    "only_AST_request_budget_varies": True,
    "runtime_changed": False,
    "Native_invocations": 0,
    "historical_CI_cause_proved": False,
    "cases": records,
}
print(json.dumps(result, indent=2))
