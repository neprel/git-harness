"""One imported native view; canonical fixture seed is explicit, never runtime ownership."""

import hashlib
import importlib.util
import json
import os
import sys
import time
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest, WriteHistoryResult
from git_harness.harnesses.claude import read_context, storage
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    event_record,
)
from git_harness.session import _bytes, atomic_json

_spec = importlib.util.spec_from_file_location(
    "task012_ordinary_controller", Path(__file__).with_name("controller.py")
)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

from tests.native.claude.failure_projection import (  # noqa: E402
    IMPORTED_STAGES,
    IMPORTED_STATE_LIMIT,
)

PRIOR_USER = "TASK012_IMPORTED_CONTEXT_世界"
PRIOR_REPLY = "TASK012_IMPORTED_PRIOR_REPLY"
PAYLOAD = "TASK012_IMPORTED_NEW_世界\nexact new line"
FIXED = "TASK012_IMPORTED_FIXED_REPLY"


def seed_pending_import(target, environment, timeout):
    """Leave one real Core candidate for the next invocation's owning readback."""
    import copy

    from git_harness.errors import GitHarnessError
    from git_harness.history import SyncRequest, canonical_event_id, synchronize
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    source = SourceIdentity("fixture", "canonical-seed")
    events = []
    for index, (text, role) in enumerate(((PRIOR_USER, Role.USER), (PRIOR_REPLY, Role.ASSISTANT))):
        provenance = Provenance(source.harness, source.session_id, index)
        events.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent(text),
                role,
                "2026-11-29T00:00:00Z",
            )
        )
    store = HistoryStore(target)
    with store.writer(create=True, timeout=timeout) as writer:
        snapshot = writer.collect(source, tuple(events))

    adapter = copy.copy(HARNESSES["claude"])
    write = adapter.write_history
    created = []

    def interrupted_readback(request):
        written = write(request)
        if not isinstance(written, WriteHistoryResult):
            return written  # Preserve Core's definite/unknown failure classification.
        assert written.verified and written.session.owner is None
        created.append(written)
        # The actual Native identity is known, but this invocation cannot claim
        # successful verification. Core persists the ordinary candidate outcome.
        return replace(written, verified=False)

    adapter.write_history = interrupted_readback
    try:
        synchronize(store, {"claude": adapter}, environment, SyncRequest(timeout, harness="claude"))
    except GitHarnessError as error:
        if error.code != "native_import_uncertain" or len(created) != 1:
            raise
    else:
        raise AssertionError("unverified import unexpectedly completed")
    written = created[0]
    pending = import_metadata(read_registration(target)["claude"])["unresolved"]
    assert pending["candidate"] == written.session.session_id
    assert pending["canonical"] == [event.event_id for event in snapshot.events]
    return source, written, snapshot


class ImportedScenario(base.Scenario):
    case = "imported"

    def __init__(self):
        super().__init__()
        self.progress("entry")

    def capture_report(self):
        if len(_bytes(self.state)) > IMPORTED_STATE_LIMIT:
            raise ValueError("bounded imported Claude report exceeded")
        atomic_json(self.output / "owned-controller.json", self.state)

    def progress(self, stage=None):
        if stage is not None:
            if stage not in IMPORTED_STAGES:
                raise ValueError("unknown imported Claude stage")
            self.state["stage"] = stage
        with suppress(Exception):
            self.capture_report()

    def expected_launch_sid(self):
        sid = getattr(self, "import_sid", None)
        if not isinstance(sid, str) or not sid:
            raise RuntimeError("import fixture lacks an exact first-launch candidate")
        if self.previous is not None and (
            not isinstance(self.previous, dict)
            or self.previous.get("harness") != "claude"
            or not isinstance(self.previous.get("claude"), dict)
            or self.previous["claude"].get("session_id") != sid
        ):
            raise RuntimeError("import fixture selection differs from the verified candidate")
        return sid

    def run(self):
        self.state["scope"] = "one imported TUI, common pending import admission/reuse and one turn"
        from tests.native.claude.import_capsule import configure_imported_project

        assert "CLAUDE_CONFIG_DIR" not in os.environ
        self.progress("native preparation")
        preparation_sid, decision = base.prepare_native_project(
            self.target, self.home, self.output / "native-preparation"
        )
        self.progress("project configuration")
        self.state["configuration_preserved_user_entries"] = configure_imported_project(
            self.target.launch_directory, dict(os.environ)
        )
        assert base.native_project_config(self.home, os.environ).read_bytes() == decision
        self.state["native_preparation"] = {
            "normal_exit": 0,
            "forced_cleanup": False,
            "descriptor_absent": True,
        }
        self.progress("import seed")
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
            "method": "canonical fixture union; Core known-candidate readback recovery",
        }
        self.progress("candidate probe")
        activity = self.adapter.probe(ProbeRequest(native, self.remaining(base.DEFAULT_TIMEOUT)))
        self.state["candidate_before_launch"] = {
            "available": activity.available,
            "status": activity.status,
            "reason": activity.reason,
        }
        assert activity.available is None and not activity.safe_queue
        self.progress("import admission")
        admitted = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert admitted["target_session_id"] == native.session_id
        store = HistoryStore(self.target)
        from git_harness.history_origins import import_metadata
        from git_harness.session import read_registration

        assert import_metadata(read_registration(self.target)["claude"])["unresolved"] is None
        before_files = sorted((self.home / "projects").glob("*/*.jsonl"))
        self.progress("import reuse")
        reused = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert reused["target_session_id"] == native.session_id
        assert sorted((self.home / "projects").glob("*/*.jsonl")) == before_files
        assert native.history_path.read_bytes() == original
        self.state["import_admitted_and_reused"] = True
        self.import_sid = native.session_id
        # This existing import case verifies genuine default-profile delivery.
        # Wrong ambient routing remains in the owned custom-profile resume case.
        assert "CLAUDE_CONFIG_DIR" not in os.environ
        self.progress("launch")
        owned = self.launch("import")
        assert owned.session_id == native.session_id and owned.owner is not None
        assert owned.session_id != preparation_sid
        self.state["native_preparation"]["managed_sid_distinct"] = True
        assert read_context.home(owned) == self.home == storage.native_home(os.environ)
        assert "CLAUDE_CONFIG_DIR" not in base.psutil.Process(owned.owner.process.pid).environ()
        self.state["imported_default_selector_unset"] = True
        self.progress("receiving probe")
        activity = self.adapter.probe(ProbeRequest(native, self.remaining(base.DEFAULT_TIMEOUT)))
        self.state["candidate_during_native"] = {
            "available": activity.available,
            "status": activity.status,
            "reason": activity.reason,
        }
        assert activity.available is not False
        self.state["import_owner_label"] = owned.owner.agent_id
        self.progress("inbox delivery")
        self.message_when_ready(owned, PAYLOAD)
        (self.output / "allow-response").touch()
        self.progress("reply wait")
        while FIXED not in self.screen()["text"]:
            self.remaining(1)
            time.sleep(0.1)
        assert FIXED in self.screen()["text"]
        self.progress("idle")
        self.wait_empty()
        self.progress("history sync")
        self.cli("sync", "--json")
        self.progress("native exit")
        self.exit()
        self.progress("history check")
        after = self.closed_channel_history(owned, PAYLOAD, FIXED, baseline=initial)
        assert native.history_path.read_bytes().startswith(original)
        self.state["canonical_identities_preserved_with_two_new_events"] = True
        self.state["native_prefix_preserved"] = True
        final = store.snapshot()
        assert final.events == after.events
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
        self.progress("reuse check")
        again = json.loads(self.cli("sync", "--harness", "claude", "--json").stdout)
        assert again["target_session_id"] == native.session_id
        assert sorted((self.home / "projects").glob("*/*.jsonl")) == before_files
        self.state["reuse_after_normal_finalization"] = True
        self.state["result"] = "passed"
        self.progress("complete")


def main():
    scenario = ImportedScenario()
    primary = None
    try:
        scenario.run()
    except Exception as error:
        primary = error
        site = base.traceback.extract_tb(error.__traceback__)[-1]
        scenario.state.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_file=Path(site.filename).name,
            error_line=site.lineno,
        )
        for observe in (
            lambda: scenario.progress(),  # Attempt the primary snapshot BEFORE other observers.
            lambda error=error: base.observe_timeout(scenario.state, error),
            lambda: scenario.project_failed_metadata(),
        ):
            try:
                observe()
            except BaseException as observer:
                error.add_note(
                    "Optional failure observation also raised " + type(observer).__name__
                )
    finally:
        active = primary or sys.exception()
        scenario.state["cleanup_started"] = True
        snapshot_interrupt = None
        try:
            with suppress(Exception):
                scenario.progress()  # Keep semantic stage; never skip cleanup for an observer.
        except BaseException as observer:
            if active is None:
                snapshot_interrupt = observer
            else:
                active.add_note("Cleanup snapshot also raised " + type(observer).__name__)
        try:
            scenario.cleanup()
        except BaseException as cleanup:
            first = active or snapshot_interrupt
            if first is None:
                raise
            first.add_note("Cleanup also raised " + type(cleanup).__name__)
        if snapshot_interrupt is not None:
            raise snapshot_interrupt from snapshot_interrupt.__cause__
    print(json.dumps(scenario.state, indent=2))
    return 0 if scenario.state.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
