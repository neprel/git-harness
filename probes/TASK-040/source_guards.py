"""Exact AST scope checks against accepted pre-change test support; no clients."""

import ast
import copy
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "96405390"


def trees(relative):
    path = "works/" + relative
    old = subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT)
    return ast.parse(old), ast.parse((ROOT / path).read_text())


def dump(node):
    return ast.dump(node, include_attributes=False)


def function(tree, name):
    return next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)


old, new = trees("tests/native/claude/channel_controller.py")
observed = [
    n
    for n in ast.walk(new)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "observed"
]
assert len(observed) == 1
assert len(observed[0].keywords) == 1
assert observed[0].keywords[0].arg == "controlled_end"
assert observed[0].keywords[0].value.value is True
observed[0].keywords.clear()
assert dump(old) == dump(new)  # native0/order/history/cleanup/waits unchanged

old, new = trees("tests/native/opencode/family_controller.py")
markers = [
    n
    for n in new.body
    if isinstance(n, ast.Expr)
    and isinstance(n.value, ast.Call)
    and isinstance(n.value.func, ast.Name)
    and n.value.func.id == "write_incomplete_report"
]
assert len(markers) == 1
assert dump(markers[0]) == dump(
    ast.parse(
        'write_incomplete_report(progress_report,"opencode-family","controller-return",controller=report)'
    ).body[0]
)
new.body[new.body.index(markers[0])] = ast.parse('progress("controller-return")').body[0]
assert dump(old) == dump(new)  # full cleanup, print/SystemExit and all waits intact

old, new = trees("scripts/run_native.py")
projection = function(new, "write_incomplete_report")
assert projection.args.kwonlyargs[0].arg == "controller"
projection.args.kwonlyargs.clear()
projection.args.kw_defaults.clear()
projection.body = [
    n
    for n in projection.body
    if not (
        isinstance(n, ast.If)
        and any(isinstance(c, ast.Name) and c.id == "controller" for c in ast.walk(n.test))
    )
]
assert dump(old) == dump(new)  # existing atomic write/runner/tracer/report overwrite unchanged

old, new = trees("tests/native/claude/channel_darwin.py")
for name in ("__init__", "close"):
    assert dump(function(old, name)) == dump(function(new, name))
before, after = function(old, "observed"), function(new, "observed")
after.args.kwonlyargs.clear()
after.args.kw_defaults.clear()
before_assert = next(
    n
    for n in before.body
    if isinstance(n, ast.Assert)
    and isinstance(n.test, ast.Compare)
    and isinstance(n.test.left, ast.Name)
    and n.test.left.id == "status"
)
after_assert = next(
    n
    for n in after.body
    if isinstance(n, ast.Assert)
    and isinstance(n.test, ast.BoolOp)
    and any(isinstance(c, ast.Name) and c.id == "controlled_end" for c in ast.walk(n.test))
)
after.body[after.body.index(after_assert)] = copy.deepcopy(before_assert)
assert dump(before) == dump(after)  # PID/filter/flags/decode/signed observation/blocking wait
before, after = function(old, "functional_lifecycle"), function(new, "functional_lifecycle")


def history_tail(node):
    index = next(
        i
        for i, n in enumerate(node.body)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and n.value.func.id == "validate_automatic"
    )
    return ast.Module(body=node.body[index:-1], type_ignores=[])


assert dump(history_tail(before)) == dump(history_tail(after))
subprocess.run(
    [
        "git",
        "diff",
        "--exit-code",
        BASE,
        "--",
        "works/src",
        ".github/workflows",
        "works/uv.lock",
        "works/pyproject.toml",
        "works/tests/support/native_isolation.py",
    ],
    cwd=ROOT,
    check=True,
    stdout=subprocess.DEVNULL,
)
paths = [
    "scripts/run_native.py",
    "tests/native/claude/channel_darwin.py",
    "tests/native/claude/channel_controller.py",
    "tests/native/test_claude.py",
    "tests/native/opencode/family_controller.py",
    "tests/unit/test_claude_darwin_native_fixture.py",
    "tests/unit/test_native_incomplete_report.py",
]
print(
    json.dumps(
        {
            "baseline": BASE,
            "all_guards_passed": True,
            "source_sha256": {
                p: hashlib.sha256((ROOT / "works" / p).read_bytes()).hexdigest() for p in paths
            },
        },
        indent=2,
    )
)
