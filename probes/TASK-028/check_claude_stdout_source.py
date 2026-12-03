"""Whole runner reversal and exact previously accepted Claude job selection."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = "b6cdf24e"
JOB_BASE = "e1d8e444003dad9e889afee82cdf2c03d17b196e"


def source(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)


def dump(node):
    return ast.dump(node, include_attributes=False)


class Runner(ast.NodeTransformer):
    def visit_Import(self, node):
        if len(node.names) == 1 and node.names[0].name == "os":
            return None
        return node

    def visit_FunctionDef(self, node):
        if node.name == "emit_claude_failure_facts":
            return None
        return self.generic_visit(node)

    def visit_If(self, node):
        if (
            len(node.body) == 1
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Call)
            and isinstance(node.body[0].value.func, ast.Name)
            and node.body[0].value.func.id == "emit_claude_failure_facts"
        ):
            expected = ast.parse(
                "sys.platform == 'darwin' and args.client == 'claude' "
                "and args.suite in {'acceptance', 'adapter'} and result != 0",
                mode="eval",
            ).body
            assert dump(node.test) == dump(expected)
            assert ast.unparse(node.body[0].value.args[0]) == "report['failure_facts']"
            assert not node.orelse
            return None
        return self.generic_visit(node)


path = "works/scripts/run_native.py"
before = ast.parse(source(BASE, path))
after = ast.parse((ROOT / path).read_text())
restored = Runner().visit(copy.deepcopy(after))
assert dump(before) == dump(restored)
helper = next(
    n
    for n in after.body
    if isinstance(n, ast.FunctionDef) and n.name == "emit_claude_failure_facts"
)
calls = sorted({ast.unparse(n.func) for n in ast.walk(helper) if isinstance(n, ast.Call)})
assert set(calls) == {
    "suppress",
    "len",
    "type",
    "fact.get",
    "frame.get",
    "observation.get",
    "json.dumps",
    "selected.values",
    "('\\n' + json.dumps({'native_failure_facts': list(selected.values())}, "
    "separators=(',', ':')) + '\\n').encode",
    "list",
    "os.write",
    "sys.stdout.fileno",
    "OSError",
}
assert (
    sum(isinstance(n, ast.Call) and ast.unparse(n.func) == "os.write" for n in ast.walk(helper))
    == 1
)

path = ".github/workflows/_native-acceptance.yml"
current = json.loads((ROOT / path).read_text())
expected = json.loads(source(BASE, path))
expected["jobs"].pop("macos-codex")
expected["jobs"]["macos-claude"] = json.loads(source(JOB_BASE, path))["jobs"]["macos-claude"]
assert current == expected and current["jobs"]["native-acceptance"]["timeout-minutes"] == 110

path = "works/tests/unit/test_ci_release.py"
before = ast.parse(source(BASE, path))
after = ast.parse((ROOT / path).read_text())
old = ast.parse(source("2ee6a7fe", path))
name = "test_mac_claude_candidate_preserves_reused_linux_native_gate"
selected = next(n for n in after.body if isinstance(n, ast.FunctionDef) and n.name == name)
reference = next(n for n in old.body if isinstance(n, ast.FunctionDef) and n.name == name)
normalized = copy.deepcopy(selected)
for node in ast.walk(normalized):
    if isinstance(node, ast.Constant) and node.value == 110:
        node.value = 90
assert dump(normalized) == dump(reference)
after.body.remove(selected)
before.body = [
    n
    for n in before.body
    if not (
        isinstance(n, ast.FunctionDef)
        and n.name == "test_mac_codex_candidate_preserves_reused_linux_native_gate"
    )
]
assert dump(before) == dump(after)
for path in [
    "works/src",
    "works/tests/support",
    "works/tests/native",
    "works/scripts/provision_native.py",
    "works/tests/native/acceptance.json",
]:
    subprocess.run(
        ["git", "diff", "--exit-code", BASE, "--", path], cwd=ROOT, check=True, capture_output=True
    )
print(
    json.dumps(
        {
            "base": BASE,
            "whole_runner_AST_reversal": True,
            "optional_helper_calls": calls,
            "only_IO_call": "one os.write to existing stdout descriptor",
            "no_new_Native_query_read_process_clock_budget_or_artifact": True,
            "whole_Mac_Claude_job_exact": JOB_BASE,
            "rest_entire_workflow_exact_base": True,
            "Linux110_schema_actions_oracles_unchanged": True,
            "CI_only_candidate_function_replaced": True,
            "runtime_native_cases_support_provisioning_unchanged": True,
        },
        indent=2,
    )
)
