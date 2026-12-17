"""Read-only-source diagnostic controls: all data/processes are ordinary fixtures."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest
from git_harness.harnesses.claude import import_activity, launch, managed, read_context, supervisor
from git_harness.harnesses.claude.metadata import MetadataUnknown
from git_harness.harnesses.claude.storage import native_home
from git_harness.history import HistoryConflict
from git_harness.launch import inactive
from git_harness.session import NativeSession
from tests.unit.test_claude_import_activity import imported
from tests.unit.test_claude_launch import SID, launch_request
from tests.unit.test_claude_supervisor import owned, run

FACTS = []


@pytest.mark.parametrize("selector", ["unset-default", "explicit-default", "explicit-custom"])
def test_actual_resume_route_profile_selector(launch_request, monkeypatch, selector):
    environment = dict(launch_request.environment)
    environment.pop("CLAUDE_CONFIG_DIR", None)
    if selector == "explicit-default":
        environment["CLAUDE_CONFIG_DIR"] = str(Path(environment["HOME"]) / ".claude")
    elif selector == "explicit-custom":
        environment["CLAUDE_CONFIG_DIR"] = str(launch_request.launch_directory / "profile")
    home = native_home(environment)
    native = NativeSession("claude", SID, launch_request.launch_directory)
    native = replace(native, history_context=read_context.encode(native, home))
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *args: [native])
    monkeypatch.setattr(launch.HistoryStore, "snapshot", lambda _: None)
    plan = launch.plan(replace(launch_request, environment=environment, session_id=SID))
    assert plan.environment["CLAUDE_CONFIG_DIR"] == str(home)
    assert native_home(plan.environment) == home
    assert plan.argv[-2:] == (SID, "resume")
    FACTS.append(
        {
            "case": selector,
            "input_selector_present": "CLAUDE_CONFIG_DIR" in environment,
            "planned_selector_present": "CLAUDE_CONFIG_DIR" in plan.environment,
            "transcript_home_preserved": True,
            "default_profile_selector_changed": selector == "unset-default",
            "Native_executed": False,
        }
    )


def test_missing_metadata_retains_prior_descriptor_and_never_finalizes(owned, monkeypatch, capsys):
    old = {"agent_id": "old-owner", "harness": "codex", "codex": {"session_id": SID}}
    owned.target.path.write_text(json.dumps(old))
    before = owned.target.path.read_bytes()

    def absent(*args):
        raise MetadataUnknown("controlled unconfirmed metadata, not owner-cause assertion")

    monkeypatch.setattr(supervisor.metadata, "observe", absent)
    assert run(owned, resumed=True) == 1
    assert owned.target.path.read_bytes() == before
    assert [entry[0] for entry in owned.calls] == ["spawn"]
    assert "owned startup did not confirm init" in capsys.readouterr().err
    FACTS.append(
        {
            "case": "unconfirmed startup",
            "prior_descriptor_preserved": True,
            "registration_calls": 0,
            "final_sync_or_stop_calls": 0,
            "helper_exit": 1,
            "Native_executed": False,
        }
    )


def test_metadata_only_extension_causes_actual_retry_guard_unknown(imported):
    assert managed.probe(imported.request).available is False
    path = imported.native.history_path
    prefix = path.read_bytes()
    # Valid native bookkeeping, no new user/assistant message or inference.
    with path.open("a") as stream:
        stream.write(json.dumps({"type": "file-history-snapshot", "messageId": "metadata"}) + "\n")
    assert path.read_bytes().startswith(prefix)
    with pytest.raises(HistoryConflict, match="extended or changed"):
        import_activity.active(ReadHistoryRequest(imported.native, 2))
    assert managed.probe(imported.request).available is None
    adapter = SimpleNamespace(name="claude", probe=managed.probe)
    with pytest.raises(Exception) as caught:
        inactive(imported.native, {"claude": adapter}, 2)
    assert caught.value.code == "uncertain_owner"
    assert not (imported.home / "sessions").exists()
    FACTS.append(
        {
            "case": "metadata-only native extension",
            "initially_inactive": True,
            "no_published_writer_directory": True,
            "original_prefix_preserved": True,
            "new_user_or_assistant_messages": 0,
            "probe_available": None,
            "Core_guard_code": "uncertain_owner",
            "Native_executed": False,
        }
    )


def teardown_module():
    Path(__file__).with_name("actual-results.json").write_text(json.dumps(FACTS, indent=2) + "\n")
