"""Execute proposed own-source delta ONLY in memory; never modify product files."""

import ast
import contextlib
import inspect
import io
import json
import runpy
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace
import threading

from git_harness.harnesses.claude import channel_server

with contextlib.redirect_stdout(io.StringIO()):
    original = runpy.run_path(str(Path(__file__).with_name("check_claude_channel_startup_budget.py")))

tree = ast.parse(inspect.getsource(channel_server.serve))
function = tree.body[0]
assert ast.unparse(function.body[2]) == "budget = Budget(timeout)"
function.body[2] = ast.parse("budget = Budget(2 * timeout)").body[0]
guarded = function.body[3]
assert isinstance(guarded, ast.Try)
assert isinstance(guarded.body[0], ast.While)
assert isinstance(guarded.body[1], ast.ImportFrom)
guarded.body[1:1] = ast.parse("if stopped.is_set():\n    return\nbudget = Budget(timeout)").body
ast.fix_missing_locations(tree)
function.name = "_task028_proposed_serve"
namespace = channel_server.__dict__
exec(compile(tree, "<TASK028-proposed-serve-only>", "exec"), namespace)

deny = Mock(side_effect=AssertionError("unexpected real process/socket ingress"))


def cancellation_case(ready):
    stopped = threading.Event()
    if ready:
        stopped.set()  # EOF raced with readiness before ingress construction.

    class Ready:
        def wait(self, timeout):
            stopped.set()  # EOF/cancel wakes the finite ready wait.
            return ready

    wire = SimpleNamespace(ready=Ready(), failed=False)
    channel_server.serve(wire, stopped)
    assert stopped.is_set() and not wire.failed
    return dict(stopped=True, failed=False, ingress_calls=0)


with (
    patch.object(channel_server, "serve", namespace[function.name]),
    patch.object(channel_server.psutil, "Process", deny),
    patch.object(channel_server.HTTPServer, "__init__", deny),
):
    results = dict(
        ready14_publication2=original["serve_case"](14, 2),
        ready20_publication2=original["serve_case"](20, 2),
        ready31_never_captured=original["serve_case"](31, 0),
        ready29_publication16=original["serve_case"](29, 16),
        cancel_before_ready=cancellation_case(False),
        eof_already_ready=cancellation_case(True),
    )
del namespace[function.name]
deny.assert_not_called()
for key in ("ready14_publication2", "ready20_publication2"):
    assert not results[key]["failed"] and results[key]["publish"] == 1
assert results["ready31_never_captured"]["ended_at"] == 30
assert results["ready31_never_captured"]["capture"] == 0
assert results["ready31_never_captured"]["ingress"] == 0
assert results["ready29_publication16"]["ended_at"] == 44
assert results["ready29_publication16"]["failed"]
assert results["ready29_publication16"]["publish"] == 0
print(json.dumps(dict(proposal_only=True, product_edited=False,
                     original_five_counters_reproduced=True, results=results), indent=2))
