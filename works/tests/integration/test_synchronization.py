"""Generic synchronization with isolated synthetic native histories, no inference."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Capability, Unsupported
from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    HistoryStore,
    Image,
    LossCounter,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    synchronize,
)
from git_harness.history_origins import import_metadata
from git_harness.session import Target, atomic_json, read_registration, retained_native_sessions
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


def message(text="identical 世界", index=0, *, images=()):
    return PortableEvent(
        "incoming",
        Provenance("fixture", "source", index),
        EventKind.MESSAGE,
        MessageContent(text, images),
        Role.USER,
    )


def tree(root):
    return {
        path: (
            path.is_dir(),
            path.stat().st_mtime_ns,
            path.read_bytes() if path.is_file() else None,
        )
        for path in root.rglob("*")
    }


@pytest.fixture
def context(workspace, fake_clock):
    root = workspace.root / "native"
    a, b = HistoryHarness("alpha", root), HistoryHarness("beta", root)
    for adapter in (a, b):
        adapter.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only history fixture")
    a.create("A", [message(), message(index=1)])
    target = Target(workspace.work / "agent.json", workspace.work)
    # Restored offline source descriptor; no process receipt is fabricated.
    atomic_json(
        target.path, {"agent_id": "fixture-source", "harness": a.name, a.name: {"session_id": "A"}}
    )
    store = HistoryStore(target, clock=fake_clock.now)
    return store, {a.name: a, b.name: b}, workspace.environment


def sync(context, **options):
    store, adapters, environment = context
    return synchronize(store, adapters, environment, SyncRequest(1, **options))


@pytest.mark.parametrize("selected", ["alpha", "beta"])
@pytest.mark.parametrize("descriptor", [False, True])
@pytest.mark.parametrize("failure", ["none", "known-candidate", "unknown"])
def test_receiving_run_plan_imports_shared_copy_then_reuses_local_context(
    context, tmp_path, selected, descriptor, failure
):
    from git_harness.harnesses.base import LaunchPlan
    from git_harness.launch import prepare

    original_store, _, _ = context
    sync(context)
    original = original_store.snapshot()
    receiving_cwd = tmp_path / "receiving-work"
    receiving_cwd.mkdir()
    target = Target(receiving_cwd / "custom-state/record.json", receiving_cwd)
    target.path.parent.mkdir()
    if descriptor:
        target.path.write_bytes(original_store.target.path.read_bytes())
    store = HistoryStore(target)
    store.root.mkdir()
    for path in (
        original_store.index_path,
        *(original_store.root / s.name for s in original.segments),
    ):
        (store.root / path.name).write_bytes(path.read_bytes())
    adapters = {
        name: HistoryHarness(name, tmp_path / "receiving-native") for name in ("alpha", "beta")
    }
    environments = []
    for adapter in adapters.values():
        adapter.discover = lambda _: Unsupported(Capability.DISCOVER, "no receiving Native process")
        read = adapter.read_history

        def local_read(request, read=read):
            assert request.session.session_id != "A", "remote source must not be read"
            return read(request)

        adapter.read_history = local_read
        adapter.launch = lambda request: LaunchPlan(
            ("synthetic-native", "--resume", request.session_id),
            request.launch_directory,
            request.environment,
        )
    destination = adapters[selected]
    write = destination.write_history

    def capture(request):
        environments.append(dict(request.environment))
        return write(request)

    destination.write_history = capture
    environment = {"HOME": str(tmp_path / "receiving-home"), "FIXTURE_MODEL": "receiving-model"}
    before = tree(tmp_path)
    _, preview = prepare(
        target,
        store,
        adapters,
        environment,
        selected,
        1,
        preview=True,
        warning=lambda message: None,
    )
    assert preview.migration and preview.session_id is None
    assert tree(tmp_path) == before and not environments
    if failure != "none":
        if failure == "known-candidate":
            destination.fail_readback = True
        else:
            destination.write_error = OSError("synthetic unknown native outcome")
        with pytest.raises(GitHarnessError):
            prepare(
                target,
                store,
                adapters,
                environment,
                selected,
                1,
                preview=False,
                warning=lambda message: None,
            )
        receipt = import_metadata(read_registration(target)[selected])["unresolved"]
        assert store.snapshot().events == original.events
        if failure == "unknown":
            with pytest.raises(HistoryConflict, match="outcome is unresolved"):
                prepare(
                    target,
                    store,
                    adapters,
                    environment,
                    selected,
                    1,
                    preview=False,
                    warning=lambda message: None,
                )
            assert import_metadata(read_registration(target)[selected])["unresolved"] == receipt
            assert not destination.writes and len(environments) == 1
            return
        assert len(destination.writes) == 1
        destination.fail_readback = False
        destination.fail_reads.clear()
    _, prepared = prepare(
        target,
        store,
        adapters,
        environment,
        selected,
        1,
        preview=False,
        warning=lambda message: None,
    )
    receiving_id = prepared.session_id
    assert receiving_id and receiving_id != "A"
    assert prepared.plan.cwd == receiving_cwd
    assert prepared.plan.environment["FIXTURE_MODEL"] == "receiving-model"
    if descriptor:
        (prior,) = retained_native_sessions(target, "alpha", "A")
        assert prior.launch_directory == original_store.target.launch_directory
        assert prior.owner is None and prior.runtime_context is None
    assert environments == [environment]
    assert store.snapshot().events == original.events
    copied = import_metadata(read_registration(target)[selected])["imports"][receiving_id]
    assert copied["canonical"] == [event.event_id for event in original.events]
    assert not store.runtime.exists() and not target.runtime_directory.exists()
    _, repeated = prepare(
        target,
        store,
        adapters,
        environment,
        selected,
        1,
        preview=False,
        warning=lambda message: None,
    )
    assert repeated.session_id == receiving_id and len(destination.writes) == 1
    assert store.snapshot().events == original.events
    destination.active.add(receiving_id)
    # Read-only preparation is not a duplicate live-runtime admission gate.
    # Actual run's advisory and the Native writer/session coordinator remain separate.
    _, open_plan = prepare(
        target,
        store,
        adapters,
        environment,
        selected,
        1,
        preview=False,
        warning=lambda message: None,
    )
    assert open_plan.session_id == receiving_id and len(destination.writes) == 1
    assert store.snapshot().events == original.events
    destination.active.remove(receiving_id)
    destination.append(receiving_id, message("receiving continuation"))
    continued = synchronize(store, adapters, environment, SyncRequest(1, harness=selected))
    assert continued.added_count == 1 and continued.target_session_id == receiving_id
    assert store.snapshot().events[: len(original.events)] == original.events
    assert store.snapshot().events[-1].provenance.session_id == receiving_id


@pytest.mark.parametrize("operation", ["sync", "run-plan"])
@pytest.mark.parametrize("activity", ["active", "unknown"])
def test_common_materialization_preserves_unrelated_older_native_writer(
    context, operation, activity
):
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.launch import prepare

    store, adapters, environment = context
    gamma = HistoryHarness("gamma", adapters["alpha"].root.parent)
    adapters[gamma.name] = gamma
    older = sync(context, harness=gamma.name)
    adapters["alpha"].append("A", message("new source suffix", 2))
    sync(context, harness="alpha")
    reference = SourceIdentity(gamma.name, older.target_session_id)
    assert (
        len(
            import_metadata(read_registration(store.target)[gamma.name])["imports"][
                reference.session_id
            ]["canonical"]
        )
        == 2
    )
    assert len(store.snapshot().events) == 3
    if activity == "active":
        gamma.active.add(older.target_session_id)
    else:
        gamma.probe = lambda request: ProbeResult(None, Activity.UNKNOWN, "local writer unknown")
    native_before = gamma.path(older.target_session_id).read_bytes()
    canonical_before = store.snapshot().events
    if operation == "sync":
        result = sync(context, harness="beta")
        assert result.target_session_id is not None
    else:
        _, prepared = prepare(
            store.target,
            store,
            adapters,
            environment,
            "beta",
            1,
            preview=False,
            warning=lambda message: None,
        )
        assert prepared.session_id is not None
    assert len(adapters["beta"].writes) == 1 and not store.import_path.exists()
    assert gamma.path(older.target_session_id).read_bytes() == native_before
    assert store.snapshot().events == canonical_before


@pytest.mark.parametrize("wrong", [None, "context", "relative-cwd", "projection", "active"])
def test_saved_import_context_recovers_from_alias_without_repeating_write(
    context, monkeypatch, wrong
):
    store, adapters, environment = context
    beta = adapters["beta"]
    original_write, original_read, original_probe = (
        beta.write_history,
        beta.read_history,
        beta.probe,
    )
    captured = store.target.launch_directory
    opaque = json.dumps({"fixture-directory": str(captured)})

    def write(request):
        result = original_write(request)
        return replace(result, session=replace(result.session, history_context=opaque))

    reads, probes = [], []

    def read(request):
        assert request.session.history_context == opaque
        result = original_read(request)
        reads.append(request.session)
        return replace(
            result,
            session=replace(
                result.session,
                launch_directory=Path("relative") if wrong == "relative-cwd" else captured,
                history_context="changed" if wrong == "context" else opaque,
            ),
            projection=None if wrong == "projection" else result.projection,
        )

    def probe(request):
        probes.append(request.session)
        assert (
            request.session.launch_directory == captured
            and request.session.history_context == opaque
        )
        return original_probe(request)

    monkeypatch.setattr(beta, "write_history", write)
    monkeypatch.setattr(beta, "read_history", read)
    monkeypatch.setattr(beta, "probe", probe)
    beta.fail_readback = True
    with pytest.raises(GitHarnessError):
        sync(context, harness="beta")
    pending = import_metadata(read_registration(store.target)["beta"])["unresolved"]
    assert pending["location"]["context"] == opaque and len(beta.writes) == 1
    beta.fail_reads.clear()
    if wrong == "active":
        beta.active.add(beta.writes[0])
    alias = HistoryStore(Target(store.target.path, captured.parent))
    before = (tree(store.root), store.target.path.read_bytes())
    if wrong in {"context", "relative-cwd"}:
        with pytest.raises(HistoryConflict):
            synchronize(alias, adapters, environment, SyncRequest(1, harness="beta"))
        assert before == (tree(store.root), store.target.path.read_bytes())
    else:
        result = synchronize(alias, adapters, environment, SyncRequest(1, harness="beta"))
        assert result.direction == "reuse"
        (native,) = retained_native_sessions(alias.target, "beta", beta.writes[0])
        assert native.history_context == opaque and native.launch_directory == captured
        assert probes == []  # No Core post-write inactivity veto or receipt lookup.
        assert import_metadata(read_registration(store.target)["beta"])["unresolved"] is None
        index = store.index_path.read_bytes()
        repeated = synchronize(alias, adapters, environment, SyncRequest(1, harness="beta"))
        assert repeated.direction == "reuse" and store.index_path.read_bytes() == index
    assert len(beta.writes) == 1


def test_selected_source_keeps_exact_directory_when_context_is_present(context, monkeypatch):
    alpha = context[1]["alpha"]
    original = alpha.read_history
    changed = [False]

    def read(request):
        result = original(request)
        return replace(
            result,
            session=replace(
                result.session,
                history_context="opaque-selected",
                launch_directory=request.session.launch_directory.parent
                if changed[0]
                else request.session.launch_directory,
            ),
        )

    monkeypatch.setattr(alpha, "read_history", read)
    sync(context)
    before = context[0].index_path.read_bytes()
    changed[0] = True
    with pytest.raises(HistoryConflict, match="another source or launch target"):
        sync(context)
    assert context[0].index_path.read_bytes() == before


def test_new_import_result_keeps_requested_directory_even_with_context(context, monkeypatch):
    beta = context[1]["beta"]
    original = beta.write_history

    def wrong_directory(request):
        result = original(request)
        return replace(
            result,
            session=replace(
                result.session,
                launch_directory=request.launch_directory.parent,
                history_context="opaque-origin",
            ),
        )

    monkeypatch.setattr(beta, "write_history", wrong_directory)
    with pytest.raises(HistoryConflict, match="different destination"):
        sync(context, harness="beta")
    assert import_metadata(read_registration(context[0].target)["beta"])["unresolved"]
    assert len(beta.writes) == 1


def test_first_export_and_repeated_checkpoint_preserve_identical_messages(context):
    result = sync(context)
    store = context[0]
    assert result.direction == "checkpoint" and result.added_count == 2 and result.changed
    assert result.history_status == "enabled" and result.target_session_id == "A"
    assert len({event.event_id for event in store.snapshot().events}) == 2
    before = store.index_path.read_bytes()
    repeat = sync(context)
    assert repeat.added_count == 0 and not repeat.changed
    assert store.index_path.read_bytes() == before
    public = json.dumps(result.public(), ensure_ascii=False)
    assert "identical 世界" not in public


def test_cross_harness_new_session_preserves_originals_and_reuses_verified_projection(context):
    store, adapters, _ = context
    a, b = adapters["alpha"], adapters["beta"]
    old = a.path("A").read_bytes()
    descriptor = read_registration(store.target)
    result = sync(context, harness="beta")
    assert result.direction == "materialize" and len(b.writes) == 1
    assert result.target_session_id == b.writes[0]
    assert a.path("A").read_bytes() == old
    current = read_registration(store.target)
    assert (current["agent_id"], current["harness"], current["alpha"]["session_id"]) == (
        descriptor["agent_id"],
        descriptor["harness"],
        descriptor["alpha"]["session_id"],
    )
    assert import_metadata(current["beta"])["imports"][result.target_session_id]["native"]
    before = store.index_path.read_bytes()
    repeat = sync(context, harness="beta")
    assert repeat.direction == "reuse" and repeat.target_session_id == result.target_session_id
    assert len(b.writes) == 1 and store.index_path.read_bytes() == before
    assert store.snapshot().source == SourceIdentity("alpha", "A")


def test_imported_native_prefix_does_not_duplicate_after_new_turn(context):
    store, adapters, _ = context
    result = sync(context, harness="beta")
    adapters["beta"].append(result.target_session_id, message())
    updated = sync(context, harness="beta")
    assert updated.added_count == 1 and updated.target_session_id == result.target_session_id
    assert len(store.snapshot().events) == 3 and len(adapters["beta"].writes) == 1
    assert [event.content.text for event in store.snapshot().events] == ["identical 世界"] * 3
    # An unchanged older A can be validated without moving authority backward.
    repeat = sync(context, harness="beta")
    assert repeat.added_count == 0 and len(store.snapshot().events) == 3


def test_independent_native_extensions_collect_without_overwriting_either_branch(context):
    store, adapters, _ = context
    result = sync(context, harness="beta")
    adapters["alpha"].append("A", message("A extended", 2))
    adapters["beta"].append(result.target_session_id, message("B independently extended", 2))
    original_b = adapters["beta"].path(result.target_session_id).read_bytes()
    original_a = adapters["alpha"].path("A").read_bytes()
    collected = sync(context)
    assert collected.added_count == 2
    assert [event.content.text for event in store.snapshot().events] == [
        "identical 世界",
        "identical 世界",
        "A extended",
        "B independently extended",
    ]
    assert sync(context).added_count == 0
    assert adapters["alpha"].path("A").read_bytes() == original_a
    assert adapters["beta"].path(result.target_session_id).read_bytes() == original_b
    assert len(adapters["beta"].writes) == 1
    assert read_registration(store.target)["harness"] == "alpha"


def test_dry_run_is_memory_only_and_does_not_invoke_native_writer(context, workspace):
    before = tree(workspace.root)
    result = sync(context, harness="beta", dry_run=True)
    assert result.would_materialize and result.target_session_id is None
    assert result.projection_losses is None and result.history_status == "would_enable"
    assert result.added_count == 2 and context[1]["beta"].writes == []
    assert tree(workspace.root) == before and context[0].snapshot() is None


def test_lossy_projection_retains_canonical_images_compaction_and_accounts_omissions(context):
    store, adapters, _ = context
    a, b = adapters["alpha"], adapters["beta"]
    image = Image("image/png", "aW1hZ2U=")
    summary = PortableEvent(
        "summary",
        Provenance("fixture", "source", 1),
        EventKind.COMPACTION,
        CompactionContent("completed summary"),
        Role.ASSISTANT,
    )
    a.create("A", [message(images=(image,)), summary, "private_reasoning"])
    b.images, b.compaction = False, False
    result = sync(context, harness="beta")
    assert result.source_losses == (LossCounter("private_reasoning", 1),)
    assert set(result.projection_losses) == {
        LossCounter("unsupported_image", 1),
        LossCounter("unsupported_compaction", 1),
    }
    assert store.snapshot().events[0].content.images == (image,)
    assert store.snapshot().events[1].kind == EventKind.COMPACTION
    adapters["beta"].append(result.target_session_id, message())
    updated = sync(context, harness="beta")
    assert updated.added_count == 1 and len(store.snapshot().events) == 3


def test_missing_native_source_restores_only_validated_canonical_copy(context):
    store, adapters, _ = context
    sync(context)
    adapters["alpha"].path("A").unlink()
    result = sync(context, harness="alpha")
    assert result.direction == "materialize" and result.target_session_id != "A"
    assert result.added_count == 0 and len(store.snapshot().events) == 2
    assert len(adapters["alpha"].writes) == 1


def test_missing_native_and_empty_canonical_reports_no_history_without_invention(context):
    store, adapters, _ = context
    adapters["alpha"].path("A").unlink()
    result = sync(context, harness="beta")
    assert result.direction == "no_history" and result.target_session_id is None
    assert result.source_missing and store.snapshot().events == ()
    assert not adapters["beta"].writes


def test_deliberate_empty_a_to_existing_b_first_source_preserves_old_losses(context):
    store, adapters, _ = context
    a, b = adapters["alpha"], adapters["beta"]
    a.create("A", ["private_reasoning"])
    assert sync(context).direction == "no_history"
    b.create("B", [message("B first real event")])
    result = sync(context, harness="beta", session_id="B")
    assert result.target_session_id == "B" and len(b.writes) == 0
    snapshot = store.snapshot()
    assert len(snapshot.events) == 1 and snapshot.events[0].content.text == "B first real event"
    assert snapshot.losses == (LossCounter("private_reasoning", 1),)
    index = json.loads(store.index_path.read_bytes())
    assert index["losses"] == [{"reason": "private_reasoning", "count": 1}]
    assert sync(context, harness="beta", session_id="B").source_losses == snapshot.losses


def test_explicit_unrelated_nonempty_history_joins_by_identity(context):
    store, adapters, _ = context
    sync(context)
    adapters["beta"].create("unrelated", [message("unrelated")])
    native = adapters["beta"].path("unrelated").read_bytes()
    result = sync(context, harness="beta", session_id="unrelated")
    assert result.direction == "reuse" and result.added_count == 1
    assert len(store.snapshot().events) == 3 and not adapters["beta"].writes
    assert adapters["beta"].path("unrelated").read_bytes() == native
    assert sync(context, harness="beta", session_id="unrelated").added_count == 0


def test_readback_transport_failure_retains_known_candidate_and_retry_only_reads(context):
    store, adapters, _ = context
    b = adapters["beta"]
    b.fail_readback = True
    with pytest.raises(GitHarnessError) as error:
        sync(context, harness="beta")
    assert error.value.exit_code == 5 and len(b.writes) == 1
    pending = import_metadata(read_registration(store.target)["beta"])["unresolved"]
    known = pending["candidate"]
    b.fail_reads.clear()
    result = sync(context, harness="beta")
    assert result.direction == "reuse" and result.target_session_id == known
    assert len(b.writes) == 1
    assert import_metadata(read_registration(store.target)["beta"])["unresolved"] is None


def test_unknown_write_outcome_is_not_repeated_without_explicit_projection_proof(context):
    store, adapters, _ = context
    b = adapters["beta"]
    original = b.write_history

    def interrupted(request):
        original(request)
        raise OSError("unknown outcome with sensitive marker")

    b.write_history = interrupted
    with pytest.raises(GitHarnessError) as error:
        sync(context, harness="beta")
    assert error.value.exit_code == 5 and "sensitive marker" not in str(error.value)
    assert len(b.writes) == 1
    with pytest.raises(HistoryConflict):
        sync(context, harness="beta")
    assert len(b.writes) == 1
    held = import_metadata(read_registration(store.target)["beta"])
    assert held["unresolved"]["candidate"] is None
    assert sync(context).added_count == 0 and len(b.writes) == 1
    assert import_metadata(read_registration(store.target)["beta"]) == held


def test_corrupt_projection_readback_conflicts_and_keeps_native_result_for_investigation(context):
    store, adapters, _ = context
    adapters["beta"].corrupt_readback = True
    with pytest.raises(HistoryConflict):
        sync(context, harness="beta")
    assert import_metadata(read_registration(store.target)["beta"])["unresolved"]
    assert len(adapters["beta"].writes) == 1
    assert adapters["beta"].path(adapters["beta"].writes[0]).exists()
    assert len(store.snapshot().events) == 2


def test_unsupported_native_write_is_definite_nonoperation_and_does_not_leave_intent(context):
    store, adapters, _ = context
    adapters["beta"].write_history = lambda _: Unsupported(
        Capability.WRITE_HISTORY, "synthetic unsupported"
    )
    with pytest.raises(GitHarnessError) as error:
        sync(context, harness="beta")
    assert error.value.exit_code == 4 and not store.import_path.exists()
    assert len(store.snapshot().events) == 2


def test_native_prefix_replacement_conflicts_instead_of_text_deduplication(context):
    store, adapters, _ = context
    sync(context)
    value = adapters["alpha"].data("A")
    value["records"][0]["content"]["text"] = "changed native prefix"
    adapters["alpha"].save("A", value)
    before = store.index_path.read_bytes()
    with pytest.raises(HistoryConflict):
        sync(context)
    assert store.index_path.read_bytes() == before


def test_disabled_automatic_sync_does_not_opt_in_or_read_native_history(context, workspace):
    before = tree(workspace.root)
    result = sync(context, enable=False)
    assert result.direction == "disabled" and not context[1]["alpha"].reads
    assert tree(workspace.root) == before


def test_privacy_warning_precedes_native_materialization_and_has_no_contents(context):
    store, adapters, environment = context
    events = []
    original = adapters["beta"].write_history

    def write(request):
        events.append("write")
        return original(request)

    adapters["beta"].write_history = write
    result = synchronize(
        store,
        adapters,
        environment,
        SyncRequest(1, harness="beta"),
        warning=lambda _: events.append("warning"),
    )
    assert events.index("warning") < events.index("write")
    assert "identical 世界" not in json.dumps(result.public(), ensure_ascii=False)


def test_dry_run_recovers_known_candidate_only_in_memory(context, workspace):
    store, adapters, _ = context
    b = adapters["beta"]
    b.fail_readback = True
    with pytest.raises(GitHarnessError):
        sync(context, harness="beta")
    b.fail_reads.clear()
    before = tree(workspace.root)
    candidate = b.writes[0]
    result = sync(context, harness="beta", dry_run=True)
    assert result.direction == "reuse" and result.target_session_id == candidate
    assert len(b.writes) == 1 and tree(workspace.root) == before
    assert import_metadata(read_registration(store.target)["beta"])["unresolved"]


def test_claimed_lossless_projection_still_requires_ordered_portable_readback(context):
    store, adapters, _ = context
    b = adapters["beta"]
    original = b.write_history
    originals = {}

    def corrupted(request):
        result = original(request)
        value = b.data(result.session.session_id)
        originals[result.session.session_id] = json.loads(json.dumps(value))
        value["records"][0]["content"]["text"] = "wrong despite claimed projection"
        # Deliberately dishonest fixture claims the requested projection anyway.
        value["projected_digest"] = b.digest(value["records"])
        b.save(result.session.session_id, value)
        return result

    b.write_history = corrupted
    with pytest.raises(HistoryConflict):
        sync(context, harness="beta")
    assert len(b.writes) == 1
    assert import_metadata(read_registration(store.target)["beta"])["unresolved"]
    for identity, data in originals.items():
        b.save(identity, data)
    result = sync(context, harness="beta")
    assert result.direction == "reuse" and len(b.writes) == 1


@pytest.mark.parametrize("mode", ["identity", "cursor", "provenance", "shape"])
def test_invalid_native_history_is_rejected_before_portable_checkpoint(context, mode):
    from dataclasses import replace

    from git_harness.history import NativeCursor

    store, adapters, _ = context
    a = adapters["alpha"]
    original = a.read_history

    def read(request):
        result = original(request)
        if mode == "identity":
            return replace(result, session=replace(result.session, session_id="different"))
        if mode == "cwd":
            return replace(
                result,
                session=replace(
                    result.session, launch_directory=store.target.launch_directory.parent
                ),
            )
        if mode == "cursor":
            return replace(result, cursor=NativeCursor("other", "A", "v1", 2, "a" * 64))
        if mode == "provenance":
            event = replace(result.events[0], provenance=Provenance("other", "A", 0))
            return replace(result, events=(event, result.events[1]))
        if mode == "order":
            return replace(result, events=tuple(reversed(result.events)))
        return object()

    a.read_history = read
    with pytest.raises(HistoryConflict):
        sync(context)
    snapshot = store.snapshot()
    assert snapshot is None or snapshot.events == ()


def test_source_and_import_native_omissions_are_incremental_and_preserved(context):
    store, adapters, _ = context
    a, b = adapters["alpha"], adapters["beta"]
    a.create("A", [message(), "private_reasoning"])
    result = sync(context, harness="beta")
    b.append(result.target_session_id, message("new portable turn"))
    updated = sync(context, harness="beta")
    assert updated.source_losses == (LossCounter("private_reasoning", 1),)
    assert sync(context, harness="beta").source_losses == updated.source_losses
    assert len(store.snapshot().events) == 2


def test_native_read_failure_and_unsupported_are_distinct_from_missing(context):
    store, adapters, _ = context
    a = adapters["alpha"]
    a.fail_reads.add("A")
    with pytest.raises(GitHarnessError) as error:
        sync(context, harness="beta")
    assert error.value.exit_code == 5 and not adapters["beta"].writes
    a.read_history = lambda _: Unsupported(Capability.READ_HISTORY, "not implemented")
    with pytest.raises(GitHarnessError) as error:
        sync(context, harness="beta")
    assert error.value.exit_code == 4 and not adapters["beta"].writes
    snapshot = store.snapshot()
    assert snapshot is None or not snapshot.events
