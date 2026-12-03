"""Source preservation for the socket/failure-data correction; no Native execution."""

import ast
import copy
import json
import subprocess
from pathlib import Path

assert Path.cwd().name == "works"
ROOT = Path.cwd().parent
BASE = "f461f30fe2d19df250c950e171823712864234fb"


def old(path):
    return ast.parse(subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT))


def current(path):
    return ast.parse((ROOT / path).read_text())


def same(a, b):
    assert ast.dump(a) == ast.dump(b)


def function(tree, name):
    return next(
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name
    )


def replace_body_block(tree, predicate, old_block, length):
    matches = 0
    for node in ast.walk(tree):
        body = getattr(node, "body", [])
        if not isinstance(body, list):
            continue
        for index, value in enumerate(body):
            if predicate(value):
                body[index : index + length] = copy.deepcopy(old_block)
                matches += 1
                break
    assert matches == 1


controls = {}
name = "works/tests/native/claude/controller.py"
a, b = old(name), current(name)
before, after = function(a, "launch"), function(b, "launch")
assignment = next(
    node
    for node in before.body
    if isinstance(node, ast.Assign)
    and any(
        isinstance(target, ast.Attribute) and target.attr == "socket" for target in node.targets
    )
)
index = next(
    i
    for i, node in enumerate(after.body)
    if isinstance(node, ast.Assign)
    and any(isinstance(target, ast.Name) and target.id == "socket_root" for target in node.targets)
)
after.body[index : index + 2] = [assignment]
same(a, b)
controls["whole_ordinary_controller_only_socket_assignment_changed"] = True

name = "works/tests/native/claude/import_controller.py"
a, b = old(name), current(name)
before = next(node for node in function(a, "main").body if isinstance(node, ast.Try))
after = next(node for node in function(b, "main").body if isinstance(node, ast.Try))
assert len(before.handlers) == len(after.handlers) == 1
after.handlers[0].body = copy.deepcopy(before.handlers[0].body)
same(a, b)
controls["whole_import_controller_only_existing_exception_fields_added"] = True

name = "works/tests/native/claude/channel_controller.py"
a, b = old(name), current(name)
b.body = [
    node
    for node in b.body
    if not isinstance(node, ast.FunctionDef) or node.name != "onboarding_observation"
]
onboard = function(b, "onboard")
onboard.body = [
    node
    for node in onboard.body
    if not (
        isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Attribute) and target.attr == "onboard_steps"
            for target in node.targets
        )
    )
]
removed = 0
for node in ast.walk(function(b, "run")):
    body = getattr(node, "body", [])
    if not isinstance(body, list):
        continue
    for statement in body[:]:
        if isinstance(statement, ast.Expr) and any(
            isinstance(value, ast.Call)
            and isinstance(value.func, ast.Name)
            and value.func.id == "onboarding_observation"
            for value in ast.walk(statement)
        ):
            body.remove(statement)
            removed += 1
assert removed == 1
same(a, b)
controls["whole_Channels_only_existing_state_alias_and_final_frame_predicates_added"] = True

name = "works/tests/native/claude/import_capsule.py"
a, b = old(name), current(name)
b.body = [
    node
    for node in b.body
    if not (isinstance(node, ast.Import) and any(alias.name == "traceback" for alias in node.names))
    and not (isinstance(node, ast.FunctionDef) and node.name == "controller_report")
]
before = next(node for node in function(a, "exercise").body if isinstance(node, ast.Try))
after = next(node for node in function(b, "exercise").body if isinstance(node, ast.Try))
after.handlers[0].body = copy.deepcopy(before.handlers[0].body)
after.finalbody = [
    node
    for node in after.finalbody
    if not (isinstance(node, ast.ImportFrom) and node.module == "tests.support.native_isolation")
    and not (
        isinstance(node, ast.Assign)
        and any(
            isinstance(value, ast.Call)
            and isinstance(value.func, ast.Name)
            and value.func.id == "record_failure"
            for value in ast.walk(node)
        )
    )
]
old_block = None
for node in ast.walk(a):
    body = getattr(node, "body", [])
    if not isinstance(body, list):
        continue
    for index, statement in enumerate(body):
        if (
            isinstance(statement, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "state"
                for target in statement.targets
            )
            and any(
                isinstance(value, ast.Constant) and value.value == "owned-controller.json"
                for value in ast.walk(statement)
            )
        ):
            old_block = body[index - 1 : index + 2]
assert old_block and len(old_block) == 3
replace_body_block(
    b,
    lambda node: (
        isinstance(node, ast.Assign)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "controller_report"
    ),
    old_block,
    3,
)
same(a, b)
controls["whole_import_capsule_only_existing_child_error_data_and_recorder_added"] = True

name = "works/scripts/run_native.py"
a, b = old(name), current(name)
before = next(
    node
    for node in ast.walk(a)
    if isinstance(node, ast.Assign)
    and any(isinstance(target, ast.Name) and target.id == "paths" for target in node.targets)
)
replace_body_block(
    b,
    lambda node: (
        isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "paths" for target in node.targets)
    ),
    [before],
    1,
)
same(a, b)
controls["whole_runner_only_failure_path_alias_dedup_changed"] = True

assert (
    subprocess.check_output(
        [
            "git",
            "diff",
            BASE,
            "--",
            "works/src",
            ".github",
            "works/tests/support",
            "works/tests/native/acceptance.json",
        ],
        cwd=ROOT,
    )
    == b""
)
controls["runtime_workflow_support_all_budgets_quotas_selection_unchanged"] = True
print(json.dumps(controls, indent=2))
