"""Whole-module reversals against accepted pre-implementation source."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "2915f41a"


def previous(path):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASELINE}:works/{path}"], cwd=ROOT))


def current(path):
    return ast.parse((ROOT / "works" / path).read_text())


def same(a, b):
    assert ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)


def source_name(node, name):
    return (
        isinstance(node, ast.ImportFrom)
        and node.module == "tests.native.claude.ps_compat"
        and ([item.name for item in node.names] == [name])
    )


def main():
    checks = {}
    path = "src/git_harness/harnesses/claude/metadata.py"
    old, new = previous(path), current(path)
    before = next(
        node
        for node in old.body
        if isinstance(node, ast.FunctionDef) and node.name == "_darwin_process"
    )
    after = next(
        node
        for node in new.body
        if isinstance(node, ast.FunctionDef) and node.name == "_darwin_process"
    )
    ob, nb = before.body[2].body, after.body[2].body
    start_old = next(
        i
        for i, node in enumerate(ob)
        if isinstance(node, ast.Assign) and node.targets[0].id == "result"
    )
    start_new = next(
        i
        for i, node in enumerate(nb)
        if isinstance(node, ast.Assign) and node.targets[0].id == "value"
    )
    end_new = next(
        i
        for i, node in enumerate(nb)
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.BoolOp)
        and "valid_proc_start" in ast.unparse(node.test)
    )
    nb[start_new:end_new] = copy.deepcopy(ob[start_old : start_old + 3])
    after.body[2].handlers[0].type = copy.deepcopy(before.body[2].handlers[0].type)
    for node in new.body:
        if isinstance(node, ast.Import) and node.names[0].name == "datetime":
            node.names[0].name = "subprocess"
    # Import order is editorial; restore its exact original position too.
    new.body = [
        node
        for node in new.body
        if not (isinstance(node, ast.Import) and node.names[0].name == "subprocess")
    ]
    index = next(
        i
        for i, node in enumerate(old.body)
        if isinstance(node, ast.Import) and node.names[0].name == "subprocess"
    )
    new.body.insert(index, copy.deepcopy(old.body[index]))
    same(old, new)
    checks["reader_whole_module_reversed_only_kernel_token_block_import_exception_mapping"] = True
    for path in (
        "tests/native/claude/capsule.py",
        "tests/native/claude/import_capsule.py",
        "tests/native/claude/channel_capsule.py",
    ):
        old, new = previous(path), current(path)
        function = next(
            node
            for node in new.body
            if isinstance(node, ast.FunctionDef) and node.name == "exercise"
        )
        block = next(node for node in function.body if isinstance(node, ast.Try))
        matches = [
            node
            for node in block.body
            if isinstance(node, ast.If)
            and len(node.body) == 2
            and source_name(node.body[0], "install")
        ]
        assert len(matches) == 1 and ast.unparse(matches[0].test) == "mac"
        block.body.remove(matches[0])
        if "channel_capsule" in path:
            update = next(
                node
                for node in ast.walk(new)
                if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "update"
                and any(k.arg == "PATH" for k in node.keywords)
            )
            keyword = next(k for k in update.keywords if k.arg == "PATH")
            assert isinstance(keyword.value.left.left, ast.IfExp)
            same(
                keyword.value.left.left,
                ast.parse('(str(workspace.bin) + ":" if mac else "")', mode="eval").body,
            )
            keyword.value.left = keyword.value.left.right
        same(old, new)
        checks[path + "_whole_module_reversed_only_Mac_private_install_PATH"] = True
    path = "scripts/run_native.py"
    old, new = previous(path), current(path)
    matches = []
    for node in ast.walk(new):
        if (
            isinstance(node, ast.If)
            and len(node.body) == 2
            and source_name(node.body[0], "preflight")
        ):
            matches.append(node)
    assert len(matches) == 1
    selected = matches[0]
    same(
        selected.test,
        ast.parse(
            'sys.platform == "darwin" and args.client == "claude" '
            'and args.suite in {"acceptance", "adapter"}',
            mode="eval",
        ).body,
    )
    for node in ast.walk(new):
        for _, value in ast.iter_fields(node):
            if isinstance(value, list) and selected in value:
                value.remove(selected)
    same(old, new)
    checks["runner_whole_module_reversed_only_one_Mac_Claude_gate_before_pytest"] = True
    helper = current("tests/native/claude/ps_helper.py")
    candidate = ast.parse((ROOT / "probes/TASK-028/claude_ps_compat_candidate.py").read_text())
    same(
        ast.Module(body=helper.body[1:], type_ignores=[]),
        ast.Module(body=candidate.body[1:], type_ignores=[]),
    )
    checks["actual_helper_matches_independently_real_ps_checked_candidate_except_docstring"] = True
    attributes = [
        node.func.attr
        for node in ast.walk(helper)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    ]
    assert (
        attributes.count("Process")
        == attributes.count("create_time")
        == attributes.count("uids")
        == 2
    )
    assert not set(attributes) & {
        "children",
        "process_iter",
        "run",
        "Popen",
        "write_text",
        "write_bytes",
    }
    checks["helper_max_two_known_PID_UID_birth_reads_no_census_process_or_file_writes"] = True
    preflight = current("tests/native/claude/ps_compat.py")
    function = next(
        node
        for node in preflight.body
        if isinstance(node, ast.FunctionDef) and node.name == "preflight"
    )
    assert not any(isinstance(node, (ast.For, ast.While)) for node in ast.walk(function))
    runs = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "run"
    ]
    assert (
        len(runs) == 1 and next(k.value.value for k in runs[0].keywords if k.arg == "timeout") == 1
    )
    checks["one_preflight_call_no_loop_original_one_second_bound"] = True
    assert (
        subprocess.check_output(
            [
                "git",
                "diff",
                BASELINE,
                "--",
                ".github",
                "works/tests/support/acceptance.py",
                "works/tests/support/native_isolation.py",
                "works/tests/native/acceptance.json",
                "works/tests/native/locks",
            ],
            cwd=ROOT,
        )
        == b""
    )
    checks["workflow_pins_profile_budgets_acceptance_map_unchanged"] = True
    print(
        json.dumps(
            {"baseline": BASELINE, "checks": checks, "native_client_invocations": 0}, indent=2
        )
    )


if __name__ == "__main__":
    main()
