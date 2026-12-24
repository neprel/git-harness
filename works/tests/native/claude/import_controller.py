"""One imported native view; canonical fixture seed is explicit, never runtime ownership."""

import hashlib
import importlib.util
import json
import os
import time
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest, WriteHistoryRequest
from git_harness.harnesses.claude import read_context, storage
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
    SourceIdentity,
    event_record,
)

_spec = importlib.util.spec_from_file_location(
    "task012_ordinary_controller", Path(__file__).with_name("controller.py")
)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

PRIOR_USER = "TASK012_IMPORTED_CONTEXT_世界"
PRIOR_REPLY = "TASK012_IMPORTED_PRIOR_REPLY"
PAYLOAD = "TASK012_IMPORTED_NEW_世界\nexact new line"
FIXED = "TASK012_IMPORTED_FIXED_REPLY"


def seed_pending_import(target, environment, timeout):
    """Seed canonical source through fixture APIs; import candidate uses public adapter."""
    adapter = HARNESSES["claude"]
    events = tuple(
        PortableEvent(
            f"fixture-{index}",
            Provenance("fixture", "canonical-seed", index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
            "2026-11-29T00:00:00Z",
        )
        for index, (text, role) in enumerate(
            ((PRIOR_USER, Role.USER), (PRIOR_REPLY, Role.ASSISTANT))
        )
    )
    # This file-only source is fixture data, not a launched/native owned source.
    seed = storage.materialize(
        WriteHistoryRequest(
            target.launch_directory,
            environment,
            events,
            ProjectionBoundary(0, 2, "fixture-1"),
            timeout,
        )
    ).session
    seed = replace(
        seed, history_context=read_context.encode(seed, storage.native_home(environment))
    )
    decoded = adapter.read_history(ReadHistoryRequest(seed, timeout))
    store = HistoryStore(target)
    with store.writer(create=True, timeout=timeout) as writer:
        snapshot = writer.checkpoint(
            SourceIdentity("claude", seed.session_id),
            decoded.events,
            decoded.cursor,
            initialize_source=True,
            history_context=seed.history_context,
        )
        intent = writer.begin_import("claude")
        written = adapter.write_history(
            WriteHistoryRequest(
                target.launch_directory, environment, snapshot.events, snapshot.boundary, timeout
            )
        )
        assert written.verified and written.session.owner is None
        writer.record_import_result(
            intent["id"],
            SourceIdentity("claude", written.session.session_id),
            verified=written.verified,
            losses=written.losses,
            history_context=written.session.history_context,
        )
    return seed, written, snapshot


class ImportedScenario(base.Scenario):
    case = "imported"

    def expected_launch_sid(self):
        if self.previous is not None or not getattr(self, "import_sid", None):
            raise RuntimeError("import fixture lacks an exact first-launch candidate")
        return self.import_sid

    def run(self):
        self.state["scope"] = "one imported TUI, common pending import admission/reuse and one turn"
        from tests.native.claude.import_capsule import configure_imported_project

        assert "CLAUDE_CONFIG_DIR" not in os.environ
        preparation_sid, decision = base.prepare_native_project(
            self.target, self.home, self.output / "native-preparation"
        )
        self.state["configuration_preserved_user_entries"] = configure_imported_project(
            self.target.launch_directory, dict(os.environ)
        )
        assert base.native_project_config(self.home, os.environ).read_bytes() == decision
        self.state["native_preparation"] = {
            "normal_exit": 0,
            "forced_cleanup": False,
            "descriptor_absent": True,
        }
        seed, written, initial = seed_pending_import(
            self.target, dict(os.environ), self.remaining(base.DEFAULT_TIMEOUT)
        )
        native = written.session
        assert seed.session_id != preparation_sid and native.session_id != preparation_sid
        self.state["native_preparation"]["import_sid_distinct"] = True
        original = native.history_path.read_bytes()
        assert len(original) <= 1024**2
        (self.output / "imported-before.jsonl").write_bytes(original)
        (self.output / "canonical-before.json").write_text(
            json.dumps([event_record(event) for event in initial.events]) + "\n"
        )
        self.state["fixture_seed"] = {
            "source_sid": seed.session_id,
            "source_owned": False,
            "canonical_events": len(initial.events),
            "pending_sid": native.session_id,
            "method": "file-only source/checkpoint; public write_history pending candidate",
        }
        activity = self.adapter.probe(ProbeRequest(native, self.remaining(base.DEFAULT_TIMEOUT)))
        self.state["candidate_before_launch"] = {
            "available": activity.available,
            "status": activity.status,
            "reason": activity.reason,
        }
        assert activity.available is False
        admitted = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert admitted["target_session_id"] == native.session_id
        store = HistoryStore(self.target)
        assert not store.import_path.exists() and not store.snapshot().pending_import
        before_files = sorted((self.home / "projects").glob("*/*.jsonl"))
        reused = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert reused["target_session_id"] == native.session_id
        assert sorted((self.home / "projects").glob("*/*.jsonl")) == before_files
        assert native.history_path.read_bytes() == original
        self.state["import_admitted_and_reused"] = True
        self.import_sid = native.session_id
        # This existing import case verifies genuine default-profile delivery.
        # Wrong ambient routing remains in the owned custom-profile resume case.
        assert "CLAUDE_CONFIG_DIR" not in os.environ
        owned = self.launch("import")
        assert owned.session_id == native.session_id and owned.owner is not None
        assert owned.session_id != preparation_sid
        self.state["native_preparation"]["managed_sid_distinct"] = True
        assert read_context.home(owned) == self.home == storage.native_home(os.environ)
        assert "CLAUDE_CONFIG_DIR" not in base.psutil.Process(owned.owner.process.pid).environ()
        self.state["imported_default_selector_unset"] = True
        activity = self.adapter.probe(ProbeRequest(native, self.remaining(base.DEFAULT_TIMEOUT)))
        self.state["candidate_during_native"] = {
            "available": activity.available,
            "status": activity.status,
            "reason": activity.reason,
        }
        assert activity.available is not False
        self.state["import_owner_label"] = owned.owner.agent_id
        self.message_when_ready(owned, PAYLOAD)
        (self.output / "allow-response").touch()
        while FIXED not in self.screen()["text"]:
            self.remaining(1)
            time.sleep(0.1)
        assert FIXED in self.screen()["text"]
        self.wait_empty()
        self.cli("sync", "--json")
        self.exit()
        after = self.closed_channel_history(owned, PAYLOAD, FIXED, baseline=initial)
        assert native.history_path.read_bytes().startswith(original)
        self.state["canonical_prefix_preserved_with_two_new_events"] = True
        self.state["native_prefix_preserved"] = True
        final = store.snapshot()
        assert final.events == after.events and final.source.session_id == native.session_id
        with native.history_path.open("rb") as stream:
            completed = stream.read(1024**2 + 1)
        assert len(completed) <= 1024**2 and completed.startswith(original)
        (self.output / "imported-after.jsonl").write_bytes(completed)
        (self.output / "canonical-after.json").write_text(
            json.dumps([event_record(event) for event in final.events]) + "\n"
        )
        self.state["native_import_prefix"] = {
            "bytes": len(original),
            "sha256": hashlib.sha256(original).hexdigest(),
            "after_bytes": len(completed),
            "after_sha256": hashlib.sha256(completed).hexdigest(),
        }
        again = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert again["target_session_id"] == native.session_id
        assert sorted((self.home / "projects").glob("*/*.jsonl")) == before_files
        self.state["reuse_after_normal_finalization"] = True
        self.state["result"] = "passed"


def main():
    scenario = ImportedScenario()
    try:
        scenario.run()
    except Exception as error:
        site = base.traceback.extract_tb(error.__traceback__)[-1]
        scenario.state.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_file=Path(site.filename).name,
            error_line=site.lineno,
        )
        with suppress(Exception):
            base.observe_timeout(scenario.state, error)
        with suppress(Exception):
            scenario.project_failed_metadata()
    finally:
        scenario.cleanup()
    print(json.dumps(scenario.state, indent=2))
    return 0 if scenario.state.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
