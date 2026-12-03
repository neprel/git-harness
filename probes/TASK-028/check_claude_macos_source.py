"""Source-only preservation checks; run from works, without a native executable."""

import ast
import json
import subprocess
from pathlib import Path

assert Path.cwd().name == "works"
ROOT = Path.cwd().parent
BASE = "7077c6689d68ee42314d0e77534f32946860ef36"


def old(name):
    return subprocess.check_output(["git", "show", BASE + ":" + name], cwd=ROOT).decode()


def tree(name, before=False):
    return ast.parse(old(name) if before else (ROOT / name).read_text())


def same(a, b):
    assert ast.dump(a) == ast.dump(b)


def method(module, name):
    return next(
        node for node in ast.walk(module) if isinstance(node, ast.FunctionDef) and node.name == name
    )


controls = {}
assert subprocess.check_output(["git", "diff", BASE, "--", "works/src"], cwd=ROOT) == b""
controls["accepted_product_runtime_unchanged"] = True
trace = "works/tests/native/claude/channel_trace.py"
assert old(trace) == (ROOT / trace).read_text()
controls["Linux_syscall_sender_order_proof_byte_identical"] = True
name = "works/tests/native/claude/channel_capsule.py"
before, after = tree(name, True), tree(name)
blocks = []
for node in ast.walk(before):
    body = getattr(node, "body", [])
    if not isinstance(body, list):
        continue
    for index, statement in enumerate(body):
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "raw_trace"
            for target in statement.targets
        ):
            blocks.append(body[index : index + 2])
assert len(blocks) == 1
same(
    ast.Module(body=blocks[0], type_ignores=[]),
    ast.Module(body=method(after, "linux_lifecycle").body, type_ignores=[]),
)
controls["Linux_lifecycle_and_failure_observation_extraction_AST_identical"] = True
name = "works/tests/native/claude/channel_controller.py"
before, after = tree(name, True), tree(name)
names = (
    "selected",
    "action",
    "select_this_mcp",
    "onboard",
    "transcript",
    "canonical",
    "core",
    "sample_hooks",
    "history",
    "wait",
    "reply_rendered",
    "validate_automatic",
)
for name in names:
    same(method(before, name), method(after, name))
controls["Channels_input_owner_history_refusal_CLI_and_hook_observation_AST_unchanged"] = list(
    names
)
name = "works/tests/native/claude/controller.py"
before, after = tree(name, True), tree(name)
names = (
    "track",
    "capture_metadata",
    "startup_pending",
    "native_command",
    "start_timer",
    "verify_timer_stopped",
    "cleanup",
    "release_client",
    "close_attached_client",
)
for name in names:
    same(method(before, name), method(after, name))
controls["ordinary_original_receipt_timer_negative_cleanup_AST_unchanged"] = list(names)
name = "works/tests/support/acceptance.py"
before, after = tree(name, True), tree(name)
for name in (
    "antigravity_timing",
    "opencode_timing",
    "pi_timing",
    "codex_timing",
    "acceptance_nodes",
    "integration_nodes",
):
    same(method(before, name), method(after, name))
controls["other_timing_helpers_and_selection_algorithm_AST_unchanged"] = True
name = "works/scripts/run_native.py"
before, after = tree(name, True), tree(name)
removed = []
for node in ast.walk(after):
    body = getattr(node, "body", [])
    if not isinstance(body, list):
        continue
    for statement in body[:]:
        if isinstance(statement, ast.If) and any(
            isinstance(value, ast.Constant) and value.value == "claude"
            for value in ast.walk(statement.test)
        ):
            body.remove(statement)
            removed.append(statement)
assert len(removed) == 1
same(before, after)
controls["whole_runner_reverses_by_removing_ONLY_Claude_budget_alias"] = True
name = ".github/workflows/_native-acceptance.yml"
before, after = json.loads(old(name)), json.loads((ROOT / name).read_text())
assert before["on"] == after["on"] and before["permissions"] == after["permissions"]
assert before["jobs"]["native-acceptance"]["timeout-minutes"] == 20
assert after["jobs"]["native-acceptance"]["timeout-minutes"] == 90
after["jobs"]["native-acceptance"]["timeout-minutes"] = 20
assert before["jobs"]["native-acceptance"] == after["jobs"]["native-acceptance"]
controls["reused_Linux_job_ONLY_watchdog20_to90_dispatch_schema_unchanged"] = True
name = "works/tests/native/acceptance.json"
before, after = json.loads(old(name)), json.loads((ROOT / name).read_text())
assert (
    after["clients"]["claude"]["cases"]["run_resume"]
    == "tests/native/test_claude.py::test_imported_core_context"
)
after["clients"]["claude"]["cases"]["run_resume"] = before["clients"]["claude"]["cases"][
    "run_resume"
]
assert after == before
controls["selection_map_ONLY_authorized_preexisting_Claude_import_case"] = True
print(json.dumps(controls, indent=2))
