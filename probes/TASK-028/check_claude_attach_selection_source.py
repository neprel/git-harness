"""Whole-source preservation for same-tool attach and existing selection diagnostics."""

import ast
import copy
import json
import subprocess
from pathlib import Path

assert Path.cwd().name == "works"
ROOT = Path.cwd().parent
BASE = "b4ca6aa01e87c448c9c7df4e55f79aa782fe1658"


def trees(name):
    return ast.parse(
        subprocess.check_output(["git", "show", BASE + ":" + name], cwd=ROOT)
    ), ast.parse((ROOT / name).read_text())


def same(a, b):
    assert ast.dump(a) == ast.dump(b)


def method(tree, name):
    return next(
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name
    )


controls = {}
name = "works/tests/native/claude/controller.py"
a, b = trees(name)
b.body = [
    node
    for node in b.body
    if not (isinstance(node, ast.Import) and any(alias.name == "shutil" for alias in node.names))
]
before, after = method(a, "attach_client"), method(b, "attach_client")
after.body = [
    node
    for node in after.body
    if not (
        isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id in {"environment", "path", "tmux"}
            for target in node.targets
        )
    )
    and not (
        isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "tmux"
    )
]
old_view = next(
    node.value
    for node in before.body
    if isinstance(node, ast.Assign)
    and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Name)
    and node.value.func.id == "View"
)
new_view = next(
    node.value
    for node in after.body
    if isinstance(node, ast.Assign)
    and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Name)
    and node.value.func.id == "View"
)
assert isinstance(new_view.args[0], ast.List)
same(
    ast.List(elts=new_view.args[0].elts[1:], ctx=ast.Load()),
    ast.List(elts=old_view.args[0].elts[1:], ctx=ast.Load()),
)
assert isinstance(new_view.args[0].elts[0], ast.Name) and new_view.args[0].elts[0].id == "tmux"
assert isinstance(new_view.args[1], ast.Name) and new_view.args[1].id == "environment"
new_view.args[0].elts[0] = copy.deepcopy(old_view.args[0].elts[0])
new_view.args[1] = copy.deepcopy(old_view.args[1])
same(a, b)
controls["whole_ordinary_controller_only_prefork_same_PATH_tool_resolution_changed"] = True
controls["all_remaining_attach_argv_environment_UID_namespace_track_and_loop_guards_unchanged"] = (
    True
)

name = "works/tests/native/claude/channel_controller.py"
a, b = trees(name)
b.body = [
    node
    for node in b.body
    if not (
        isinstance(node, ast.ImportFrom)
        and node.module == "contextlib"
        and [alias.name for alias in node.names] == ["suppress"]
    )
]
before, after = method(a, "selected"), method(b, "selected")
assert len(before.body) == 1 and isinstance(before.body[0], ast.Try)
assert len(after.body) == 4
assert isinstance(after.body[0], ast.FunctionDef) and after.body[0].name == "observe"
assert isinstance(after.body[1], ast.Expr) and isinstance(after.body[1].value, ast.Call)
assert isinstance(after.body[1].value.func, ast.Name) and after.body[1].value.func.id == "observe"
assert not after.body[1].value.args and not after.body[1].value.keywords
assert isinstance(after.body[2], ast.Assign) and after.body[2].value.value == 1
observer_calls = [node for node in ast.walk(after.body[0]) if isinstance(node, ast.Call)]
assert len(observer_calls) == 3  # suppress, dict setdefault and dict update only.
after.body = [node for node in after.body if isinstance(node, ast.Try)]
assert len(after.body) == 1
old_try, new_try = before.body[0], after.body[0]
filtered = []
for node in new_try.body:
    if isinstance(node, ast.Assign) and any(
        isinstance(target, ast.Name) and target.id == "call" for target in node.targets
    ):
        continue
    if (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "observe"
    ):
        continue
    filtered.append(node)
new_try.body = filtered
old_guard = next(node for node in old_try.body if isinstance(node, ast.If))
guards = [node for node in new_try.body if isinstance(node, ast.If)]
assert len(guards) == len(old_guard.test.values) == 7
for guard, predicate in zip(guards, old_guard.test.values, strict=True):
    same(guard.test, predicate)
    same(guard.body[-1], old_guard.body[-1])
index = new_try.body.index(guards[0])
new_try.body[index : index + 7] = [copy.deepcopy(old_guard)]
same(new_try.handlers[0].type, old_try.handlers[0].type)
same(new_try.handlers[0].body[-1], old_try.handlers[0].body[-1])
new_try.handlers[0] = copy.deepcopy(old_try.handlers[0])
same(a, b)
controls["seven_selection_predicates_same_shortcircuit_order_and_None_return"] = True
controls["whole_Channels_controller_only_optional_closed_existing_selection_observation_added"] = (
    True
)
controls["caught_exception_set_and_native_selection_read_call_order_unchanged"] = True

assert (
    subprocess.check_output(
        [
            "git",
            "diff",
            BASE,
            "--",
            "works/src",
            ".github",
            "works/scripts",
            "works/tests/support",
            "works/tests/native/acceptance.json",
        ],
        cwd=ROOT,
    )
    == b""
)
controls["product_workflow_runner_support_budgets_quotas_selection_unchanged"] = True
print(json.dumps(controls, indent=2))
