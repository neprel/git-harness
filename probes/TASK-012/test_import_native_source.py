"""Import fixture source/fakes only: no tmux, Docker or native process."""

import base64
import hashlib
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


@pytest.fixture
def imported_launch(workspace, monkeypatch):
    bundle = ROOT / "native-imported-core295"
    manifest = json.loads((bundle / "sha256.json").read_text())
    raw = (bundle / "owned-metadata.jsonl").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["owned-metadata.jsonl"]
    launch = next(
        json.loads(base64.b64decode(item["raw_base64"]))
        for row in reversed([json.loads(line) for line in raw.splitlines()])
        for item in row["files"]
        if item["kind"] == "launch" and "raw_base64" in item
    )
    scenario = controller.ImportedScenario()
    scenario.output = workspace.root
    scenario.target = Target(workspace.work / "imported.json", workspace.work)
    scenario.pane = launch["parent"]["pid"]
    scenario.known = {scenario.pane: launch["parent"]["created_at"]}
    scenario.import_sid = launch["session_id"]
    known_boot = launch["boot"]
    monkeypatch.setattr(controller.base, "local_boot", lambda: known_boot)
    monkeypatch.setattr(controller.base, "process_alive", lambda identity: True)
    monkeypatch.setattr(controller.base, "process_descends", lambda *args: True)
    tracked = []
    monkeypatch.setattr(scenario, "track", lambda *args: tracked.append(args))
    path = scenario.target.runtime_directory / "launch.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(launch))
    return scenario, path, launch, tracked


def test_actual_mapped_import_sid_without_previous_descriptor_matches(imported_launch):
    scenario, path, launch, tracked = imported_launch
    assert scenario.previous is None
    assert scenario.pending_launch() is True
    assert tracked == [(launch["child"]["pid"], launch["child"]["created_at"])]
    assert scenario.state["views"] == [] and not scenario.target.path.exists()


@pytest.mark.parametrize(
    "change", ["missing-sid", "wrong-sid", "unset-candidate", "previous", "parent", "boot"]
)
def test_import_launch_cannot_accept_unknown_or_foreign_proof(imported_launch, change):
    scenario, path, launch, tracked = imported_launch
    if change == "missing-sid":
        launch["session_id"] = None
    elif change == "wrong-sid":
        launch["session_id"] = "10000000-0000-4000-8000-000000000000"
    elif change == "unset-candidate":
        scenario.import_sid = None
    elif change == "previous":
        scenario.previous = {"claude": {"session_id": scenario.import_sid}}
    elif change == "parent":
        launch["parent"]["pid"] += 1
    else:
        launch["boot"] = "foreign"
    path.write_text(json.dumps(launch))
    with pytest.raises(RuntimeError):
        scenario.pending_launch()
    assert tracked == [] and scenario.state["views"] == []
