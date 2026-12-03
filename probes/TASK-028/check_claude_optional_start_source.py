"""Owner-approved minimal source boundaries against last accepted implementation."""

import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "2915f41a"


def old(path):
    return ast.parse(subprocess.check_output(["git", "show", f"{BASELINE}:works/{path}"], cwd=ROOT))


def new(path):
    return ast.parse((ROOT / "works" / path).read_text())


def dump(node):
    return ast.dump(node, include_attributes=False)


def same(a, b):
    assert dump(a) == dump(b)


def expression(text):
    return ast.parse(text, mode="eval").body


def function(tree, name):
    return next(
        node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name
    )


def main():
    checks = {}
    path = "src/git_harness/harnesses/claude/metadata.py"
    before, after = old(path), new(path)
    reader = function(after, "_read_snapshot")
    reader.name = "_read"
    returns = [
        node
        for node in ast.walk(reader)
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Tuple)
    ]
    assert len(returns) == 2  # Existing stat identity tuple, plus newly exposed raw/stamp.
    returned = next(node for node in returns if isinstance(node.value.elts[0], ast.Name))
    same(returned.value, expression("(raw, identity(after))"))
    returned.value = expression("raw")
    same(reader, function(before, "_read"))
    same(function(after, "_read").body[0].value, expression("_read_snapshot(directory, name)[0]"))
    checks["read_primitive_whole_AST_unchanged_IO_only_existing_stat_returned"] = True
    darwin_old, darwin_new = function(before, "_darwin_process"), function(after, "_darwin_process")
    ob, nb = darwin_old.body[2].body, darwin_new.body[2].body
    start_old = next(
        i for i, n in enumerate(ob) if isinstance(n, ast.Assign) and n.targets[0].id == "result"
    )
    start_new = next(
        i for i, n in enumerate(nb) if isinstance(n, ast.Assign) and n.targets[0].id == "value"
    )
    end_new = next(
        i
        for i, n in enumerate(nb)
        if isinstance(n, ast.If) and "valid_proc_start" in ast.unparse(n.test)
    )
    nb[start_new:end_new] = copy.deepcopy(ob[start_old : start_old + 3])
    returned = next(n for n in ast.walk(darwin_new) if isinstance(n, ast.Return))
    assert len(returned.value.elts) == 5
    same(returned.value.elts.pop(), expression("identity.created_at"))
    darwin_new.body[2].handlers[0].type = copy.deepcopy(darwin_old.body[2].handlers[0].type)
    same(darwin_old, darwin_new)
    checks["Darwin_whole_function_reversed_only_CUTC_and_retained_full_birth"] = True

    class ObserveReverse(ast.NodeTransformer):
        def visit_If(self, node):
            if (
                node.body
                and isinstance(node.body[0], ast.Assign)
                and isinstance(node.body[0].targets[0], ast.Tuple)
            ):
                names = [item.id for item in node.body[0].targets[0].elts]
                if names == ["raw", "stamp"]:
                    return ast.parse("raw = _read(sessions_fd, name)").body[0]
                if names == ["current_raw", "current_stamp"]:
                    return ast.parse(
                        "if _read(sessions_fd, name) != raw or "
                        "_process(pid, deadline) != process:\n"
                        "    raise _unknown()"
                    ).body[0]
            if dump(node.test) == dump(expression("_process(pid, deadline) != process")):
                return None
            return self.generic_visit(node)

        def visit_UnaryOp(self, node):
            if (
                isinstance(node.op, ast.Not)
                and isinstance(node.operand, ast.Call)
                and isinstance(node.operand.func, ast.Name)
                and node.operand.func.id == "_matches_start"
            ):
                return expression('record.get("procStart") != process[0]')
            return self.generic_visit(node)

    ObserveReverse().visit(function(after, "observe"))
    same(function(before, "observe"), function(after, "observe"))
    checks["observe_whole_function_reversed_only_start_guard_Mac_stamp_snapshot"] = True
    for name in ("_process", "_directory", "valid_proc_start", "executable_hashes", "pid_domain"):
        same(function(before, name), function(after, name))
    checks["Linux_process_directories_pin_domain_token_grammar_AST_exact"] = True
    same(
        next(n for n in before.body if isinstance(n, ast.ClassDef) and n.name == "Observation"),
        next(n for n in after.body if isinstance(n, ast.ClassDef) and n.name == "Observation"),
    )
    checks["Observation_schema_exact"] = True
    matches = function(after, "_matches_start")
    attrs = {
        n.func.attr
        for n in ast.walk(matches)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
    }
    assert attrs == {"get", "isfinite", "as_integer_ratio"}
    checks["missing_token_predicate_has_zero_clock_PID_filesystem_client_queries"] = True

    path = "src/git_harness/harnesses/claude/channel_binding.py"
    before, after = old(path), new(path)
    assignments = [
        n
        for n in ast.walk(after)
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "observed_cwd"
    ]
    assert len(assignments) == 1
    node = assignments[0]
    same(node.value, expression("metadata._process(identity.pid, budget.deadline)[3]"))
    original = next(
        n
        for n in ast.walk(before)
        if isinstance(n, ast.Assign)
        and isinstance(n.targets[0], ast.Tuple)
        and any(isinstance(t, ast.Name) and t.id == "observed_cwd" for t in n.targets[0].elts)
    )
    node.targets, node.value = copy.deepcopy(original.targets), copy.deepcopy(original.value)
    same(before, after)
    checks["channel_binding_whole_module_only_private_tuple_cwd_index"] = True

    path = "src/git_harness/harnesses/claude/import_activity.py"
    before, after = old(path), new(path)

    class LinuxFold(ast.NodeTransformer):
        def visit_If(self, node):
            if dump(node.test) == dump(expression('sys.platform == "darwin"')):
                return [self.visit(n) for n in node.orelse]
            if isinstance(node.test, ast.Name) and node.test.id == "missing_start":
                return None
            return self.generic_visit(node)

        def visit_IfExp(self, node):
            if dump(node.test) == dump(expression('sys.platform == "darwin"')):
                return self.visit(node.orelse)
            return self.generic_visit(node)

        def visit_UnaryOp(self, node):
            if (
                isinstance(node.op, ast.Not)
                and isinstance(node.operand, ast.Call)
                and isinstance(node.operand.func, ast.Attribute)
                and node.operand.func.attr == "_matches_start"
            ):
                return expression('process[0] != record["procStart"]')
            return self.generic_visit(node)

        def visit_BoolOp(self, node):
            if (
                isinstance(node.op, ast.And)
                and isinstance(node.values[0], ast.UnaryOp)
                and isinstance(node.values[0].operand, ast.Name)
                and node.values[0].operand.id == "missing_start"
            ):
                return node.values[1]
            return self.generic_visit(node)

    LinuxFold().visit(after)
    after.body = [
        n for n in after.body if not (isinstance(n, ast.Import) and n.names[0].name == "sys")
    ]
    writers = function(after, "_writers")
    loop = next(n for n in writers.body if isinstance(n, ast.For))
    loop.target = ast.Tuple(
        elts=[ast.Name(id="name", ctx=ast.Store()), ast.Name(id="raw", ctx=ast.Store())],
        ctx=ast.Store(),
    )
    loop.body = [
        n
        for n in loop.body
        if not (
            isinstance(n, ast.Assign)
            and (
                isinstance(n.targets[0], ast.Tuple)
                or (
                    isinstance(n.targets[0], ast.Name)
                    and n.targets[0].id in {"stamp", "missing_start"}
                )
            )
        )
    ]
    same(before, after)
    checks["import_activity_whole_Linux_module_AST_exact_after_Mac_branch_elision"] = True
    assert (
        subprocess.check_output(
            [
                "git",
                "diff",
                BASELINE,
                "--",
                ".github",
                "works/scripts",
                "works/tests/native",
                "works/tests/support",
            ],
            cwd=ROOT,
        )
        == b""
    )
    assert not any(
        (ROOT / "works" / p).exists()
        for p in (
            "tests/native/claude/ps_helper.py",
            "tests/native/claude/ps_compat.py",
            "tests/unit/test_claude_ps_compat.py",
        )
    )
    checks["no_rejected_helper_integration_workflow_fixture_profile_pin_budget_changes"] = True
    print(
        json.dumps(
            {"baseline": BASELINE, "checks": checks, "Native_client_invocations": 0}, indent=2
        )
    )


if __name__ == "__main__":
    main()
