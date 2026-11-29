"""Import fixture source/fakes only: no tmux, Docker or native process."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.harnesses.claude import supervisor
from git_harness.history import HistoryStore
from git_harness.session import Target

ROOT = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Workspace = load("import_fixture_workspace", "../../works/tests/support/workspace.py").Workspace
controller = load("import_controller", "import-native-controller.py")
probe = load("import_probe", "import-native-probe.py")
fixture = json.loads((ROOT / "import-native-wire-fixture.json").read_text())


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    value = Workspace(tmp_path)
    for name in tuple(os.environ):
        monkeypatch.delenv(name)
    for name, item in value.environment.items():
        monkeypatch.setenv(name, item)
    monkeypatch.chdir(value.work)
    return value


def test_seed_is_file_only_then_actual_common_import_admission_and_reuse(
    workspace, monkeypatch, capsys
):
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value))
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    client = workspace.bin / "claude"
    client.write_text("literal fake static executable, never launched")
    client.chmod(0o700)
    target = Target(workspace.work / "selected.json", workspace.work)
    seed, written, prefix = controller.seed_pending_import(target, workspace.environment, 5)
    assert seed.owner is None and written.session.owner is None
    assert not target.path.exists()
    store = HistoryStore(target)
    assert store.import_path.exists() and store.snapshot().pending_import
    args = ["sync", "--target", str(target.path), "--harness", "claude", "--json"]
    assert main(args) == 0
    first = json.loads(capsys.readouterr().out)
    assert first["target_session_id"] == written.session.session_id
    assert not store.import_path.exists() and store.snapshot().events == prefix.events
    files = list((Path(workspace.environment["CLAUDE_CONFIG_DIR"]) / "projects").glob("*/*.jsonl"))
    assert len(files) == 2
    assert main(args) == 0
    second = json.loads(capsys.readouterr().out)
    assert second["target_session_id"] == written.session.session_id
    assert store.snapshot().events == prefix.events
    assert (
        list((Path(workspace.environment["CLAUDE_CONFIG_DIR"]) / "projects").glob("*/*.jsonl"))
        == files
    )


def request():
    return {
        "model": fixture["model"],
        "messages": [
            {"role": "user", "content": probe.PRIOR_USER},
            {"role": "assistant", "content": [{"type": "text", "text": probe.PRIOR_REPLY}]},
            {
                "role": "user",
                "content": [
                    *[
                        {"type": "text", "text": value}
                        for value in fixture["main_context_prefixes"]
                    ],
                    {"type": "text", "text": probe.PAYLOAD},
                ],
            },
        ],
    }


def test_exact_ordered_imported_prior_context_is_required():
    assert probe.admit(request(), fixture, []) == "main"


@pytest.mark.parametrize(
    "change", ["prior-user", "prior-reply", "order", "new-payload", "model", "extra"]
)
def test_other_imported_requests_cannot_consume_fixed_budget(change):
    body = request()
    if change == "prior-user":
        body["messages"][0]["content"] += " changed"
    elif change == "prior-reply":
        body["messages"][1]["content"][0]["text"] += " changed"
    elif change == "order":
        body["messages"][:2] = body["messages"][:2][::-1]
    elif change == "new-payload":
        body["messages"][-1]["content"][-1]["text"] += " changed"
    elif change == "model":
        body["model"] = "other-model"
    else:
        body["messages"].append(body["messages"][-1])
    classes = []
    with pytest.raises(ValueError):
        probe.admit(body, fixture, classes)
    assert classes == []


def test_optional_known_title_and_one_main_only():
    title = {
        "model": fixture["model"],
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": fixture["title_template"].format(payload=probe.PAYLOAD),
                    }
                ],
            }
        ],
    }
    classes = []
    assert probe.admit(title, fixture, classes) == "title"
    assert probe.admit(request(), fixture, classes) == "main"
    with pytest.raises(ValueError, match="duplicate"):
        probe.admit(request(), fixture, classes)
