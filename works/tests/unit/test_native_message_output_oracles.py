"""Native fixture output assertions consume the real default CLI presentation."""

import ast
import io
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.cli import main
from git_harness.delivery import DeliveryResult, DeliveryStatus

pytestmark = pytest.mark.unit


def assertion(site):
    root = Path(__file__).parents[1] / "native"
    if site == "pi":
        source = root / "pi/controller.py"
        tree = ast.parse(source.read_text())
        node = next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Assert) and "result.returncode == 5" in ast.unparse(node.test)
        )
    else:
        source = root / "codex/controller.py"
        tree = ast.parse(source.read_text())
        function = next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef)
            and node.name == ("message" if site == "codex-managed" else "turn")
        )
        scope = function
        if site == "codex-ordinary":
            scope = next(
                node
                for node in ast.walk(function)
                if isinstance(node, ast.If)
                and isinstance(node.test, ast.Name)
                and node.test.id == "queue"
            )
        node = next(node for node in scope.body if isinstance(node, ast.Assert))
    return compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec")


@pytest.mark.parametrize("site", ["codex-managed", "codex-ordinary", "pi"])
def test_fixture_accepts_current_cli_result_and_refuses_other_outcome(
    workspace, monkeypatch, capsys, site
):
    import git_harness.commands.message as message_module

    status = DeliveryStatus.UNCERTAIN if site == "pi" else DeliveryStatus.ACCEPTED
    result = DeliveryResult(status, "bounded native detail", "native")
    calls = []

    def deliver(*args):
        calls.append(args)
        return result

    monkeypatch.setattr(message_module, "deliver", deliver)
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    code = main(["message", "--target", str(workspace.work / "selected.json"), "synthetic"])
    captured = capsys.readouterr()
    assert len(calls) == 1 and code == (5 if site == "pi" else 0)
    actual = SimpleNamespace(returncode=code, stdout=captured.out, stderr=captured.err)
    exec(assertion(site), {"result": actual})
    wrong = SimpleNamespace(
        returncode=0 if site == "pi" else 5,
        stdout="" if site != "pi" else "Message sent.\n",
        stderr="",
    )
    with pytest.raises(AssertionError):
        exec(assertion(site), {"result": wrong})
    legacy = SimpleNamespace(
        returncode=code,
        stdout="native accepted\n" if site != "pi" else "",
        stderr="uncertain\n" if site == "pi" else "",
    )
    with pytest.raises(AssertionError):
        exec(assertion(site), {"result": legacy})
    if site == "pi":
        wrong_exit = SimpleNamespace(returncode=0, stdout="", stderr=captured.err)
        with pytest.raises(AssertionError):
            exec(assertion(site), {"result": wrong_exit})
