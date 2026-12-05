"""CHANGE-008 exact committed proof locators, without native clients or inference."""

import sys
from dataclasses import asdict, replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import history, launch, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capabilities, ProbeResult
from git_harness.history import HistoryConflict, SourceIdentity
from git_harness.processes import ProcessIdentity, stop_workers
from git_harness.session import NativeSession, RuntimeOwner, Target
from tests.unit.test_activation import activation as activation

pytestmark = [pytest.mark.unit, pytest.mark.usefixtures("codex_import_provider")]


class Adapter:
    capabilities = Capabilities()

    def __init__(self, name):
        self.name = name

    def probe(self, request):
        return ProbeResult(False, Activity.OFFLINE, "synthetic ended source")


@pytest.fixture
def sources(workspace, processes):
    target = Target(workspace.work / "agent.json", workspace.work)
    adapters = {}
    children = []

    def register(name="alpha", sid="SID-A", context="opaque-origin-A", *, cwd=None):
        child = processes.spawn(
            [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
        )
        children.append(child)
        identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        adapter = adapters.setdefault(name, Adapter(name))
        native = NativeSession(
            name,
            sid,
            cwd or workspace.work,
            {"socket": str(workspace.work / (name + ".sock"))},
            owner=RuntimeOwner("", identity, "runtime-" + name),
            history_context=context,
        )
        data = session.register(target, native, adapter, 2, adapters=adapters)
        return data, child, native

    def end(child):
        child.terminate()
        child.wait()

    return SimpleNamespace(
        target=target, adapters=adapters, register=register, end=end, children=children
    )


def proof(target, data):
    return session._proofs(target)[session._digest(data)]


def route(target, data, source, *, context=None):
    service = object.__new__(history._Synchronization)
    service.store = SimpleNamespace(target=target)
    entries = {} if context is None else {source.key: SimpleNamespace(history_context=context)}
    service.writer = SimpleNamespace(snapshot=SimpleNamespace(sessions=entries))
    service.data = data
    service.current = SourceIdentity(data["harness"], data[data["harness"]]["session_id"])
    return service.native(source)


def test_exact_six_keys_and_actual_cwd_without_history_index(sources, workspace):
    actual = workspace.work / "agents/developer/1"
    actual.mkdir(parents=True)
    data, child, native = sources.register(cwd=actual)
    captured = proof(sources.target, data)["native_contexts"]["alpha"]
    assert set(captured) == {
        "target",
        "descriptor",
        "boot",
        "owner",
        "launch_directory",
        "history_context",
    }
    assert captured["descriptor"] == data
    assert captured["target"] == str(sources.target.path)
    assert captured["launch_directory"] == str(actual)
    hinted = Target(sources.target.path, sources.target.path.parent)
    restored = session.native_session(hinted, data)
    assert restored.launch_directory == actual
    assert restored.history_context == native.history_context
    assert restored.owner.process == native.owner.process
    assert not (sources.target.path.parent / "history/index.json").exists()
    sources.end(child)
    assert session.native_session(hinted, data).history_context == native.history_context


def test_three_switches_preserve_former_cwd_home_and_cleared_socket(sources, workspace):
    actual = workspace.work / "actual-native-cwd"
    actual.mkdir()
    original, child, native = sources.register(cwd=actual)
    sources.end(child)
    for name in ("beta", "gamma", "delta"):
        data, child, _ = sources.register(name, name + "-SID", None)
        sources.end(child)
    assert data["alpha"] == {"session_id": "SID-A"}
    restored = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert len(restored) == 1 and restored[0].enrollment is None
    assert restored[0].history_context == native.history_context
    assert restored[0].launch_directory == actual
    assert restored[0].endpoints == native.endpoints
    assert restored[0].owner.agent_id == original["agent_id"]
    selected = SourceIdentity("alpha", "SID-A")
    assert route(sources.target, data, selected).history_context == native.history_context
    assert not (sources.target.path.parent / "history/index.json").exists()


def test_absent_checkpoint_context_keeps_proof_and_known_disagreement_refuses(sources):
    data, _, native = sources.register()
    key = SourceIdentity(native.harness, native.session_id)
    # Existing checkpoint with history_context=None must not erase the proof.
    service = object.__new__(history._Synchronization)
    service.store = SimpleNamespace(target=sources.target)
    service.writer = SimpleNamespace(
        snapshot=SimpleNamespace(sessions={key.key: SimpleNamespace(history_context=None)})
    )
    service.data = data
    service.current = key
    assert service.native(key).history_context == native.history_context
    service.writer.snapshot.sessions[key.key].history_context = "contradictory-origin"
    with pytest.raises(HistoryConflict, match="contexts disagree"):
        service.native(key)


def test_failed_descriptor_publication_never_promotes_staged_origin(sources, monkeypatch):
    original, child, native = sources.register()
    sources.end(child)
    atomic = session.atomic_json

    def fail_descriptor(path, value):
        if path == sources.target.path:
            raise OSError("synthetic publication failure")
        atomic(path, value)

    monkeypatch.setattr(session, "atomic_json", fail_descriptor)
    with pytest.raises(OSError):
        sources.register(context="unpublished-origin")
    assert session.read_registration(sources.target) == original
    assert (
        session.native_session(sources.target, original).history_context == native.history_context
    )
    monkeypatch.setattr(session, "atomic_json", atomic)
    current, _, _ = sources.register("beta", "SID-B", None)
    saved = proof(sources.target, current)["native_contexts"]["alpha"]
    assert saved["history_context"] == native.history_context
    assert saved["descriptor"] == original


def test_new_saved_sid_prunes_only_its_former_locator(sources):
    _, child, _ = sources.register()
    sources.end(child)
    _, child, _ = sources.register("beta", "SID-B", "origin-B")
    sources.end(child)
    data, _, native = sources.register("alpha", "SID-NEW", "origin-new")
    contexts = proof(sources.target, data)["native_contexts"]
    assert set(contexts) == {"alpha", "beta"}
    assert contexts["alpha"]["descriptor"]["alpha"]["session_id"] == "SID-NEW"
    assert contexts["alpha"]["history_context"] == native.history_context
    assert session.retained_native_sessions(sources.target, "alpha", "SID-A") == ()


@pytest.mark.parametrize(
    "field,value",
    [
        ("target", "/other/agent.json"),
        ("launch_directory", "relative"),
        ("history_context", ""),
        ("history_context", None),
        ("owner", {}),
        ("boot", "not-a-valid-boot-proof"),
    ],
)
def test_corrupt_locator_never_repairs_history_or_changes_user_cleanup(sources, field, value):
    data, _, _ = sources.register()
    owner = session.registered_owner(sources.target, data)[0]
    proofs = session._proofs(sources.target)
    proofs[session._digest(data)]["native_contexts"]["alpha"][field] = value
    session.atomic_json(sources.target.runtime_directory / "owners.json", proofs)
    assert session.registered_owner(sources.target, data)[0] == owner
    with pytest.raises(GitHarnessError, match="captured native context"):
        session.native_session(sources.target, data)
    # Both explicit and captured-original cleanup remain independent of origin.
    assert stop_workers(sources.target, 1) == []
    assert stop_workers(sources.target, 1, expected_owner=owner) == []


def test_old_proof_without_context_keeps_existing_behavior(sources):
    data, _, native = sources.register(context=None)
    assert "native_contexts" not in proof(sources.target, data)
    restored = session.native_session(sources.target, data)
    assert restored.history_context is None and restored.owner is None
    assert session.retained_native_sessions(sources.target, "alpha", "SID-A") == ()
    assert restored.launch_directory == sources.target.launch_directory


def test_opaque_context_cannot_supply_foreign_selected_owner(sources):
    data, _, _ = sources.register()
    owner = session.registered_owner(sources.target, data)[0]
    with pytest.raises(GitHarnessError, match="selected owner"):
        session.native_session(sources.target, data, replace(owner, agent_id="foreign"))


def test_enrolled_other_harness_carries_only_committed_context(sources, activation):
    target, adapter, new_native = activation
    assert target == sources.target
    first, child, native = sources.register()
    sources.end(child)
    data = session.register(
        target, new_native(), adapter, 2, adapters={**sources.adapters, adapter.name: adapter}
    )
    entry = proof(target, data)
    assert "activation" in entry and entry["native_contexts"]["alpha"]["descriptor"] == first
    restored = session.retained_native_sessions(target, "alpha", "SID-A")
    assert restored[0].history_context == native.history_context
    assert not (target.runtime_directory / "registration-intent.json").exists()


def test_launch_candidates_use_former_locator_instead_of_alias_hint(
    sources, workspace, monkeypatch
):
    actual = workspace.work / "native-cwd"
    actual.mkdir()
    _, child, native = sources.register(cwd=actual)
    sources.end(child)
    data, child, _ = sources.register("beta", "SID-B", None)
    sources.end(child)
    observed = []

    def observe(native, *args, registration_path):
        assert registration_path == sources.target.path
        observed.append(native)

    monkeypatch.setattr(launch, "inactive", observe)
    launch.guard(sources.target, data, sources.adapters, 2, ("alpha", "SID-A"))
    contexts = [n for n in observed if n.harness == "alpha"]
    assert len(contexts) == 1
    assert contexts[0].launch_directory == actual
    assert contexts[0].history_context == native.history_context


def test_real_codec_cold_home_survives_no_checkpoint_and_three_switches(sources, workspace):
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.harnesses.codex import read_context, storage
    from tests.unit.test_codex_storage import request

    actual = workspace.work / "native-cwd"
    actual.mkdir()
    writing = replace(request(workspace.root), launch_directory=actual)
    imported = storage.materialize(writing)
    first, child, _ = sources.register(
        "codex", imported.session.session_id, imported.session.history_context, cwd=actual
    )
    sources.end(child)
    for name in ("beta", "gamma", "delta"):
        data, child, _ = sources.register(name, name + "-SID", None)
        sources.end(child)
    assert "socket" not in data["codex"]
    restored = route(sources.target, data, SourceIdentity("codex", imported.session.session_id))
    assert read_context.home(restored) == storage.native_home(writing.environment)
    read = storage.read(ReadHistoryRequest(restored, 2), {"CODEX_HOME": "unrelated-relative-home"})
    assert read.projection == writing.projection and read.session.launch_directory == actual
    assert restored.owner.agent_id == first["agent_id"]
    assert not (workspace.work / "history/index.json").exists()


def test_staged_descriptor_is_not_a_current_context_source(sources, monkeypatch):
    first, child, _ = sources.register()
    sources.end(child)
    atomic = session.atomic_json

    def failed(path, value):
        if path == sources.target.path:
            raise OSError("prepublication fault")
        atomic(path, value)

    monkeypatch.setattr(session, "atomic_json", failed)
    with pytest.raises(OSError):
        sources.register(context="not-published")
    entries = session._proofs(sources.target)
    staged = [
        entry["native_contexts"]["alpha"]["descriptor"]
        for key, entry in entries.items()
        if key != session._digest(first)
    ][0]
    with pytest.raises(GitHarnessError, match="not the selected descriptor"):
        session.native_session(sources.target, staged)


def test_context_capacity_refuses_before_descriptor_publication(sources):
    with pytest.raises(GitHarnessError, match="capacity"):
        sources.register(context="x" * (1024 * 1024))
    assert not sources.target.path.exists()
    assert not (sources.target.runtime_directory / "owners.json").exists()


def test_optional_intent_seals_context_and_stop_does_not_validate_it(sources, activation):
    from git_harness import activation as binding

    target, adapter, new_native = activation
    first, child, _ = sources.register()
    sources.end(child)
    candidate = new_native()
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        session.register(
            target, candidate, adapter, 2, adapters={**sources.adapters, adapter.name: adapter}
        )
    intent = binding._read_intent(target)
    assert intent["proof"]["native_contexts"]["alpha"]["descriptor"] == first
    # The existing original proof still owns the selected descriptor.
    assert (
        session.native_session(target, first, enrollment=None).history_context == "opaque-origin-A"
    )
    adapter.bad_ack = False
    adapter.before_enroll = None
    data = session.register(
        target, candidate, adapter, 2, adapters={**sources.adapters, adapter.name: adapter}
    )
    enrolled = binding.binding(target, data)
    raw = session._proofs(target)
    raw[session._digest(data)]["native_contexts"] = {"corrupt": "origin"}
    payload = {
        "version": 1,
        "entries": raw,
        "enrollments": [asdict(e) for e in binding.known_enrollments(target)],
    }
    session.atomic_json(target.runtime_directory / "owners.json", payload)
    assert (
        stop_workers(target, 1, expected_enrollment=enrolled, adapters={adapter.name: adapter})
        == []
    )
    assert stop_workers(target, 1) == []


def test_missing_current_entry_does_not_borrow_old_or_orphan_context(sources):
    first, child, _ = sources.register()
    sources.end(child)
    current, _, _ = sources.register("beta", "SID-B", None)
    entries = session._proofs(sources.target)
    del entries[session._digest(current)]
    session.atomic_json(sources.target.runtime_directory / "owners.json", entries)
    assert session.native_session(sources.target, current).history_context is None
    assert session.retained_native_sessions(sources.target, "alpha", "SID-A") == ()
    assert session._digest(first) in entries


@pytest.mark.parametrize("mutation", ["sid", "label", "extra-field"])
def test_locator_binding_is_exact_and_has_no_reserved_fields(sources, mutation):
    data, _, _ = sources.register()
    entries = session._proofs(sources.target)
    context = entries[session._digest(data)]["native_contexts"]["alpha"]
    if mutation == "sid":
        context["descriptor"]["alpha"]["session_id"] = "other"
    elif mutation == "label":
        context["descriptor"]["agent_id"] = "foreign"
    else:
        context["future_profile"] = "not-approved"
    session.atomic_json(sources.target.runtime_directory / "owners.json", entries)
    with pytest.raises(GitHarnessError, match="captured native context"):
        session.native_session(sources.target, data)


def test_optional_intent_context_cannot_change_after_digest_seal(sources, activation):
    import json

    from git_harness import activation as binding

    target, adapter, new_native = activation
    first, child, _ = sources.register()
    sources.end(child)
    candidate = new_native()
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        session.register(
            target, candidate, adapter, 2, adapters={**sources.adapters, adapter.name: adapter}
        )
    path = binding.intent_path(target)
    intent = json.loads(path.read_text())
    intent["proof"]["native_contexts"]["alpha"]["history_context"] = "tampered-after-seal"
    session.atomic_json(path, intent)
    with pytest.raises(GitHarnessError):
        binding._read_intent(target)
    assert session.read_registration(target) == first


def test_enrolled_context_uses_its_exact_owner_and_cwd(sources, activation):
    from git_harness import activation as binding

    target, adapter, new_native = activation
    first, child, _ = sources.register()
    sources.end(child)
    native = replace(new_native(), history_context="opaque-enrolled-origin")
    data = session.register(
        target, native, adapter, 2, adapters={**sources.adapters, adapter.name: adapter}
    )
    restored = session.retained_native_sessions(target, adapter.name, native.session_id)
    assert len(restored) == 1 and restored[0].history_context == "opaque-enrolled-origin"
    assert restored[0].enrollment == binding.binding(target, data)
    assert session.native_session(target, data).history_context == "opaque-enrolled-origin"


def test_retained_enrollment_refuses_context_from_another_valid_boot(activation, processes):
    from git_harness import activation as binding

    target, adapter, make_native = activation
    native = replace(make_native(), history_context="original-enrolled-origin")
    session.register(target, native, adapter, 2)
    process = psutil.Process(native.owner.process.pid)
    process.terminate()
    process.wait()
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    other = Adapter("other")
    current = session.register(
        target,
        NativeSession(
            "other",
            "OTHER",
            target.launch_directory,
            owner=RuntimeOwner("", identity, "other-runtime"),
        ),
        other,
        2,
        adapters={adapter.name: adapter, other.name: other},
    )
    entries = session._proofs(target)
    slot = entries[session._digest(current)]["native_contexts"][adapter.name]
    assert slot["boot"] == native.invocation.key.boot
    slot["boot"] = "os-boot-v1:" + (
        "0" * 64 if native.invocation.key.boot[-64:] != "0" * 64 else "1" * 64
    )
    assert session.valid_boot_proof(slot["boot"])
    session.atomic_json(
        target.runtime_directory / "owners.json",
        {
            "version": 1,
            "entries": entries,
            "enrollments": [asdict(e) for e in binding.known_enrollments(target)],
        },
    )
    with pytest.raises(GitHarnessError, match="boot differs"):
        session.retained_native_sessions(target, adapter.name, native.session_id)
    assert stop_workers(target, 1) == []
    assert (
        stop_workers(target, 1, expected_owner=session.registered_owner(target, current)[0]) == []
    )
