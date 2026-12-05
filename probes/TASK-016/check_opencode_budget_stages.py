"""Exact ordinary test functions; controlled latency, real CLI/HTTP/SQLite I/O."""

import ast
import hashlib
import json
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from contextlib import contextmanager, suppress
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path.insert(0, str(Path.cwd()))
from tests.support.workspace import Workspace
from tests.unit import test_opencode_cold as cold_tests
from tests.unit import test_opencode_missing as missing_tests
from tests.unit.test_opencode_api import VERSION

paths = ["works/tests/unit/test_opencode_cold.py", "works/tests/unit/test_opencode_missing.py"]
baselines = (
    [Path(p).read_bytes() for p in sys.argv[1:3]]
    if len(sys.argv) > 2
    else [subprocess.check_output(["git", "show", "07864aff:" + p]) for p in paths]
)
current = [Path(p.removeprefix("works/")).read_bytes() for p in paths]
profiles = [
    (
        "positive-WAL",
        cold_tests,
        "test_metadata_reads_committed_wal_without_writing_database_or_wal",
        0,
    ),
    (
        "remaining-lock",
        cold_tests,
        "test_cold_read_passes_remaining_budget_to_real_exclusive_wal_lock",
        0,
    ),
    (
        "expiry-recheck",
        missing_tests,
        "test_adapter_attests_only_after_backend_origin_and_deadline_recheck",
        1,
    ),
]
records = []
for stage, sources in [("baseline", baselines), ("current", current)]:
    for profile, module, function_name, index in profiles:
        node = next(
            n
            for n in ast.parse(sources[index]).body
            if isinstance(n, ast.FunctionDef) and n.name == function_name
        )
        node.decorator_list = []
        namespace = dict(vars(module))
        exec(
            compile(ast.Module(body=[node], type_ignores=[]), "exact-stage-counter-test", "exec"),
            namespace,
        )
        observed = {"target_recheck_calls": 0}
        threads = []
        with (
            tempfile.TemporaryDirectory(prefix="task016-budget-stage-") as temporary,
            pytest.MonkeyPatch.context() as patch,
        ):
            workspace = Workspace(Path(temporary).resolve())
            for key in (
                tuple(module.os.environ) if module is cold_tests else tuple(cold_tests.os.environ)
            ):
                patch.delenv(key)
            for key, value in workspace.environment.items():
                patch.setenv(key, value)
            patch.chdir(workspace.work)
            if profile == "positive-WAL":
                original = cold_tests.cold.metadata

                def delayed_metadata(*args, original=original, **kwargs):
                    time.sleep(0.6)
                    return original(*args, **kwargs)

                patch.setattr(cold_tests.cold, "metadata", delayed_metadata)
            elif profile == "remaining-lock":
                original_call = cold_tests.cold._call
                original_read = cold_tests.read.read
                active = [False]

                def delayed_call(
                    cli,
                    arguments,
                    environment,
                    cwd,
                    path,
                    budget,
                    original_call=original_call,
                    active=active,
                ):
                    if active[0] and arguments == ["--version"]:
                        time.sleep(0.6)
                    return original_call(cli, arguments, environment, cwd, path, budget)

                def observed_read(request, active=active, original_read=original_read):
                    active[0] = True
                    try:
                        return original_read(request)
                    finally:
                        active[0] = False

                patch.setattr(cold_tests.cold, "_call", delayed_call)
                patch.setattr(cold_tests.read, "read", observed_read)
            else:
                server = namespace["server"]

                @contextmanager
                def delayed_server(server=server, threads=threads):
                    with server() as (state, client):

                        def health(handler):
                            threads.append(threading.current_thread())
                            state["info_count"] += 1
                            if state["info_count"] == 1:
                                time.sleep(0.04)
                            raw = json.dumps({"version": VERSION, "pid": 5151}).encode()
                            with suppress(OSError):
                                handler.send_response(200)
                                handler.send_header("Content-Length", str(len(raw)))
                                handler.end_headers()
                                handler.wfile.write(raw)

                        state["overrides"]["GET", "/api/info"] = health
                        try:
                            yield state, client
                        finally:
                            for thread in threads:
                                thread.join(5)

                namespace["server"] = delayed_server

            def trace(frame, event, arg, observed=observed):
                if (
                    event == "call"
                    and frame.f_code.co_filename == "exact-stage-counter-test"
                    and frame.f_code.co_name == "recheck"
                ):
                    observed["target_recheck_calls"] += 1

            error = None
            started = time.monotonic()
            sys.setprofile(trace)
            try:
                if index == 0:
                    native = cold_tests.native.__wrapped__(
                        SimpleNamespace(param="linux"), workspace, patch
                    )
                    kwargs = {"native": native}
                    if profile == "remaining-lock":
                        kwargs["monkeypatch"] = patch
                    namespace[function_name](**kwargs)
                else:
                    namespace[function_name](patch, "deadline")
            except (AssertionError, cold_tests.GitHarnessError) as exc:
                error = type(exc).__name__
                if stage == "current" and profile == "remaining-lock":
                    observed["controlled_assertion"] = str(exc)
                observed["error_frames"] = [
                    {"line": f.lineno, "function": f.name}
                    for f in traceback.extract_tb(exc.__traceback__)
                ]
            finally:
                sys.setprofile(None)
            assert all(not t.is_alive() for t in threads)
            assert not psutil.Process().children(recursive=True), "ordinary child still alive"
        if stage == "baseline":
            if profile == "positive-WAL":
                assert error == "GitHarnessError"
            elif profile == "remaining-lock":
                assert error == "AssertionError" and time.monotonic() - started >= 0.6
            else:
                assert error is None and observed["target_recheck_calls"] == 0
        elif sources != baselines:
            assert error is None, (profile, error, observed)
            if profile == "expiry-recheck":
                assert observed["target_recheck_calls"] == 1
        records.append(
            {
                "stage": stage,
                "profile": profile,
                "error_type": error,
                **observed,
                "elapsed_seconds": time.monotonic() - started,
                "all_handler_threads_ended": True,
                "all_owned_children_reaped": True,
            }
        )
print(
    json.dumps(
        {
            "cases": records,
            "source_sha256": {
                "baseline": [hashlib.sha256(v).hexdigest() for v in baselines],
                "current": [hashlib.sha256(v).hexdigest() for v in current],
            },
            "Native_invocations": 0,
            "historical_CI_cause_proved": False,
        },
        indent=2,
    )
)
