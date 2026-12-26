"""Core current actions use fresh adapter observations, never legacy receipts."""

import os
from dataclasses import replace

import psutil
import pytest

from git_harness import history_origins, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Capability, DiscoverResult, Unsupported
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.unit


@pytest.fixture
def current(tmp_path, monkeypatch):
    from types import SimpleNamespace

    target = session.Target(tmp_path.resolve() / "chosen.json", tmp_path.resolve())
    data = {
        "agent_id": "logical",
        "harness": "fixture",
        "fixture": {
            "session_id": "source-A",
            "socket": "/selected/native.sock",
        },
    }
    session.atomic_json(target.path, data)
    native = session.NativeSession(
        "fixture",
        "source-A",
        target.launch_directory,
        endpoints={"socket": "/selected/native.sock"},
        history_context='{"opaque":"actual location"}',
    )
    with session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    calls = []

    class Adapter:
        name = "fixture"

        def discover(self, request):
            calls.append(request)
            if request.history_context is None:
                return Unsupported(Capability.DISCOVER, "copied endpoint has no Native match")
            return DiscoverResult(
                replace(
                    native,
                    history_context=request.history_context,
                    owner=session.RuntimeOwner("", identity),
                ),
                ("fresh native association",),
            )

    for name in ("registered_owner", "_proofs", "owner_from_entry"):
        monkeypatch.setattr(
            session,
            name,
            lambda *a: pytest.fail("legacy owner lookup"),
            raising=False,
        )
    return SimpleNamespace(
        target=target,
        data=data,
        native=native,
        calls=calls,
        adapter=Adapter(),
        identity=identity,
    )


def test_selected_action_uses_opaque_location_exact_target_and_ephemeral_native_identity(current):
    result = session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert result.owner.process == current.identity
    assert result.owner.agent_id == "logical"
    (request,) = current.calls
    assert request.session_id == "source-A"
    assert request.history_context == current.native.history_context
    assert request.endpoints == {"socket": "/selected/native.sock"}
    assert request.registration_path == current.target.path
    assert 0 < request.timeout <= 1


def test_copied_descriptor_without_a_native_match_is_not_authority(current):
    data = session.read_registration(current.target)
    data["fixture"] = {"session_id": "source-A", "socket": "/selected/native.sock"}
    session.atomic_json(current.target.path, data)
    with pytest.raises(GitHarnessError, match="unavailable"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert len(current.calls) == 1 and current.calls[0].history_context is None


def test_changed_selection_during_native_observation_is_not_adopted(current):
    discover = current.adapter.discover

    def changed(request):
        result = discover(request)
        session.atomic_json(
            current.target.path,
            {
                **current.data,
                "fixture": {"session_id": "source-B"},
            },
        )
        return result

    current.adapter.discover = changed
    with pytest.raises(GitHarnessError, match="conversation changed"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert len(current.calls) == 1


@pytest.mark.parametrize("change", ["sid", "process", "missing"])
def test_foreign_or_unknown_current_result_is_not_authority(current, change):
    discover = current.adapter.discover

    def foreign(request):
        result = discover(request)
        changes = {
            "sid": {"session_id": "source-B"},
            "process": {"owner": session.RuntimeOwner("", ProcessIdentity(-1, 1))},
            "missing": {"owner": None},
        }
        return replace(result, session=replace(result.session, **changes[change]))

    current.adapter.discover = foreign
    with pytest.raises(GitHarnessError, match="association changed"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)


def test_ambiguous_validated_origins_never_choose_last_file_or_view(current):
    with session.mutation_lock(current.target, 1):
        history_origins.preserve(
            current.target,
            replace(current.native, history_context='{"opaque":"other profile"}'),
        )
    with pytest.raises(GitHarnessError, match="ambiguous"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert len(current.calls) == 2


def test_unsupported_current_discovery_is_not_filled_from_old_owner(current):
    current.adapter.discover = lambda _: Unsupported(Capability.DISCOVER, "native is unavailable")
    with pytest.raises(GitHarnessError, match="unavailable"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)


def test_snapshot_context_is_not_borrowed_when_native_lookup_has_no_match(
    current,
    monkeypatch,
):
    from types import SimpleNamespace

    from git_harness import history

    data = session.read_registration(current.target)
    data["fixture"] = {"session_id": "source-A", "socket": "/selected/native.sock"}
    session.atomic_json(current.target.path, data)
    source = history.SourceIdentity("fixture", "source-A")
    snapshot = SimpleNamespace(
        sessions={
            source.key: SimpleNamespace(
                history_context=current.native.history_context,
            )
        }
    )
    monkeypatch.setattr(
        history, "HistoryStore", lambda *a: SimpleNamespace(snapshot=lambda: snapshot)
    )
    with pytest.raises(GitHarnessError, match="unavailable"):
        session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert len(current.calls) == 1 and current.calls[0].history_context is None


def test_native_action_does_not_depend_on_valid_common_history(current):
    from git_harness.history import HistoryStore

    store = HistoryStore(current.target)
    store.root.mkdir()
    store.index_path.write_text("invalid unrelated canonical index")
    before = store.index_path.read_bytes()
    result = session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert result.owner.process == current.identity
    assert store.index_path.read_bytes() == before


def test_current_observation_does_not_replace_durable_read_context(current):
    discover = current.adapter.discover

    def refreshed(request):
        result = discover(request)
        return replace(
            result, session=replace(result.session, history_context="fresh native context")
        )

    current.adapter.discover = refreshed
    result = session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert result.history_context == "fresh native context"
    assert history_origins.load(current.target)[0].history_context == current.native.history_context


def test_read_location_normalization_failure_does_not_veto_actual_native_action(current):
    def broken(*args):
        raise GitHarnessError("invalid_history", "unusable historical metadata")

    current.adapter.prepare_read_origin = broken
    native = session.current_session(current.target, {"fixture": current.adapter}, 1)
    assert native.owner.process == current.identity
    assert native.endpoints == current.native.endpoints


@pytest.mark.parametrize("mode", ["ready", "unknown", "foreign-cwd", "selection"])
def test_unhinted_receiving_lookup_reuses_actual_association_validation(current, mode):
    before = current.target.path.read_bytes()
    calls = []
    receiving = {"HOME": "/receiving/profile"}

    def discover(request):
        calls.append(request)
        assert request.history_context is None
        assert request.launch_directory == current.target.launch_directory
        assert request.environment == receiving and request.registration_path == current.target.path
        if mode == "unknown":
            return Unsupported(Capability.DISCOVER, "no actual receiving association")
        if mode == "selection":
            session.atomic_json(
                current.target.path,
                {
                    **session.read_registration(current.target),
                    "fixture": {"session_id": "B"},
                },
            )
        native = replace(
            current.native,
            owner=session.RuntimeOwner("", current.identity),
            history_context="actual receiving context",
        )
        if mode == "foreign-cwd":
            native = replace(native, launch_directory=current.target.launch_directory.parent)
        return DiscoverResult(native, ("actual owned Python association",))

    current.adapter.discover = discover
    if mode == "ready":
        result = session.current_session(
            current.target,
            {"fixture": current.adapter},
            1,
            environment=receiving,
            _use_saved_origins=False,
        )
        assert result.owner.process == current.identity
        assert result.history_context == "actual receiving context"
    else:
        with pytest.raises(GitHarnessError) as error:
            session.current_session(
                current.target,
                {"fixture": current.adapter},
                1,
                environment=receiving,
                _use_saved_origins=False,
            )
        assert (
            error.value.code
            == {
                "unknown": "native_unavailable",
                "foreign-cwd": "uncertain_owner",
                "selection": "owner_changed",
            }[mode]
        )
    assert len(calls) == 1
    if mode != "selection":
        assert current.target.path.read_bytes() == before
