"""Offline fixture checks only. Never invoke main, Docker, tmux or native clients."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

ROOT = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


probe = load("owned_probe_source", "owned-native-probe.py")
controller = load("owned_controller_source", "owned-native-controller.py")
fixture = json.loads((ROOT / "owned-native-wire-fixture.json").read_text())


@pytest.fixture
def requests():
    path = ROOT / fixture["source"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == fixture["source_sha256"]
    records = json.loads(path.read_text())
    title = copy.deepcopy(records[fixture["title_index"]][1])
    title["messages"][0]["content"][0]["text"] = fixture["title_template"].format(
        payload=probe.PAYLOAD
    )
    main = copy.deepcopy(records[fixture["main_index"]][1])
    main["messages"][0]["content"][-1]["text"] = probe.PAYLOAD
    assert records[0][0] == records[1][0] == fixture["path"]
    return title, main


def test_retained_provenance_and_two_known_shapes_admit_in_either_order(requests):
    title, main = requests
    for ordered in ((title, main), (main, title)):
        classes = []
        assert {probe.admit(body, fixture, classes) for body in ordered} == {"title", "main"}
        assert sorted(classes) == ["main", "title"]
        with pytest.raises(ValueError, match="duplicate"):
            probe.admit(title, fixture, classes)
        assert len(classes) == 2


@pytest.mark.parametrize(
    "change", ["model", "payload", "title", "extra-message", "image", "extra-content"]
)
def test_unknown_requests_fail_before_fixed_response_budget_is_consumed(requests, change):
    title, main = requests
    body = title if change == "title" else main
    if change == "model":
        body["model"] = "unexpected-model"
    elif change == "payload":
        body["messages"][0]["content"][-1]["text"] += "extra"
    elif change == "title":
        body["messages"][0]["content"][0]["text"] = "unknown auxiliary call"
    elif change == "extra-message":
        body["messages"].append(copy.deepcopy(body["messages"][0]))
    elif change == "image":
        body["messages"][0]["content"][0]["type"] = "image"
    else:
        body["messages"][0]["content"].append({"type": "text", "text": "extra"})
    classes = []
    with pytest.raises(ValueError):
        probe.admit(body, fixture, classes)
    assert classes == []


def test_actual_cli_failure_is_recorded_and_stops_the_scenario(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(returncode=5, stdout="", stderr="native input unknown")

    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="actual common CLI"):
        scenario.cli("message", controller.PAYLOAD)
    assert len(calls) == 1 and scenario.state["cli"][0]["exit"] == 5
    assert calls[0][0][1:5] == ["-I", "-B", "-m", "git_harness"]
    assert calls[0][1]["input"] == ""
    assert not (tmp_path / "allow-response").exists()


def test_unknown_onboarding_never_gets_blind_enter(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.phase = "fake"
    actions = []
    monkeypatch.setattr(
        scenario, "screen", lambda: {"text": "Unrecognized question?", "fields": ["0", "1"]}
    )
    monkeypatch.setattr(scenario, "keys", lambda *args: actions.append(args))
    with pytest.raises(RuntimeError, match="before ordinary startup"):
        scenario.onboard()
    assert actions == []


@pytest.mark.parametrize("status", ["missing", "reused", "unknown", "same"])
def test_cleanup_identity_distinguishes_absence_reuse_and_unknown(monkeypatch, status):
    def process(pid):
        if status == "missing":
            raise psutil.NoSuchProcess(pid)
        if status == "unknown":
            raise psutil.AccessDenied(pid)
        return SimpleNamespace(create_time=lambda: 100 if status == "same" else 101)

    monkeypatch.setattr(controller.psutil, "Process", process)
    result = controller.same_process(500, 100)
    assert result is ({"missing": False, "reused": False, "unknown": None, "same": True}[status])


def test_only_intentional_server_creation_can_start_tmux(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        lambda argv, **kwargs: calls.append(argv) or SimpleNamespace(returncode=0, stdout=""),
    )
    monkeypatch.setattr(scenario, "onboard", lambda: "fake startup")
    assert scenario.launch("fresh") == "fake startup"
    assert "new-session" in calls[0] and "-N" not in calls[0]
    assert all("-N" in args for args in calls[1:])


@pytest.mark.parametrize("count,expired", [(3, True), (128, False)])
def test_cleanup_stays_inside_original_absolute_budget_without_per_pid_waits(
    tmp_path, monkeypatch, count, expired
):
    clock = [0.0]
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.known = {500 + i: 100 for i in range(count)}
    scenario.state["result"] = "passed"
    clock[0] = 90 if expired else 85
    killed = set()
    actions = []
    monkeypatch.setattr(controller, "same_process", lambda pid, birth: pid not in killed)

    class Process:
        def __init__(self, pid):
            self.pid = pid

        def create_time(self):
            return 100

        def terminate(self):
            actions.append(("term", self.pid))

        def kill(self):
            actions.append(("kill", self.pid))
            killed.add(self.pid)

        def wait(self, **kwargs):
            raise AssertionError("per-PID wait is forbidden")

    monkeypatch.setattr(controller.psutil, "Process", Process)
    scenario.cleanup()
    assert clock[0] <= 90 and scenario.state["result"] == "failed"
    if expired:
        assert actions == [] and scenario.state["cleanup_budget_exhausted"]
        assert len(scenario.state["known_remaining"]) == count
    else:
        assert len(actions) == 2 * count and scenario.state["forced_cleanup"]
        assert scenario.state["known_remaining"] == []


def test_expired_cleanup_server_timeout_cannot_extend_budget(tmp_path, monkeypatch):
    clock = [0.0]
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    scenario = controller.Scenario()
    scenario.output = tmp_path
    scenario.socket = "/tmp/owned-fake-socket"
    clock[0] = 89.8

    def run(argv, **kwargs):
        if argv[-1] != "kill-server":
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        clock[0] += kwargs["timeout"]
        raise controller.subprocess.TimeoutExpired(argv, kwargs["timeout"])

    monkeypatch.setattr(controller.subprocess, "run", run)
    scenario.cleanup()
    assert clock[0] <= 90 and scenario.state["forced_cleanup"]
    assert scenario.state["cleanup_tmux_error"] == "TimeoutExpired"
    assert json.loads((tmp_path / "owned-controller.json").read_text())["result"] == "failed"


def test_public_timer_requires_original_owner_and_never_adds_second_timer(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    calls = []
    monkeypatch.setattr(scenario, "cli", lambda *args, **kwargs: calls.append(args))
    monkeypatch.setattr(
        controller, "read_workers", lambda *args: [{"status": "running", "agent_id": "newer"}]
    )
    with pytest.raises(AssertionError):
        scenario.start_timer(SimpleNamespace(owner=SimpleNamespace(agent_id="original")))
    assert len(calls) == 1 and calls[0][:3] == ("timer", "--every", "1h")
    assert "--check-interval" in calls[0] and "--background" in calls[0]
    assert "fresh_timer" not in scenario.state


def test_a_live_timer_cannot_be_reported_as_stopped(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.output = tmp_path
    clock = [scenario.started]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    monkeypatch.setattr(controller, "same_process", lambda *args: True)
    with pytest.raises(AssertionError):
        scenario.verify_timer_stopped({"pid": 500, "created_at": 100})
    assert "fresh_timer_stopped_by_normal_finalizer" not in scenario.state


@pytest.fixture
def publication(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "native-home"))
    scenario = controller.Scenario()
    scenario.target = controller.Target(tmp_path / "agent.json", tmp_path)
    scenario.output = tmp_path
    scenario.pane = 500
    scenario.known = {500: 100}
    scenario.phase = "synthetic"
    scenario.previous = None
    path = scenario.target.runtime_directory / "launch.json"
    path.parent.mkdir(parents=True)
    intent = {
        "version": 1,
        "boot": controller.local_boot(),
        "parent": {"pid": 500, "created_at": 100},
        "child": {"pid": 600, "created_at": 200},
        "previous": None,
        "harness": "claude",
        "session_id": None,
    }
    path.write_text(json.dumps(intent))
    monkeypatch.setattr(controller, "process_alive", lambda identity: True)
    monkeypatch.setattr(controller, "process_descends", lambda *args: True)
    tracked = []
    monkeypatch.setattr(scenario, "track", lambda *args: tracked.append(args))
    return scenario, path, intent, tracked


def test_real_missing_registration_waits_only_with_verified_live_own_helper(publication):
    scenario, path, intent, tracked = publication
    assert scenario.startup_pending() is True
    assert tracked == [(600, 200)] and scenario.state["views"] == []
    assert not scenario.target.path.exists()  # No init or fabricated publication.


@pytest.mark.parametrize(
    "change",
    [
        "dead-helper",
        "unknown-helper",
        "foreign-parent",
        "foreign-boot",
        "foreign-previous",
        "malformed-child",
        "unpublished-child",
        "version-bool",
    ],
)
def test_pending_wait_never_masks_dead_unknown_foreign_or_malformed_proof(
    publication, monkeypatch, change
):
    scenario, path, intent, tracked = publication
    if change in {"dead-helper", "unknown-helper"}:
        monkeypatch.setattr(
            controller, "process_alive", lambda identity: False if change == "dead-helper" else None
        )
    elif change == "foreign-parent":
        intent["parent"]["pid"] = 501
    elif change == "foreign-boot":
        intent["boot"] = "foreign-boot"
    elif change == "foreign-previous":
        intent["previous"] = "a" * 64
    elif change == "malformed-child":
        intent["child"]["pid"] = True
    elif change == "unpublished-child":
        intent["child"] = None
    else:
        intent["version"] = True
    path.write_text(json.dumps(intent))
    with pytest.raises(RuntimeError):
        scenario.startup_pending()
    assert tracked == [] and scenario.state["actions"] == []


def test_cold_start_waits_for_dead_exact_predecessor_not_other_owner(publication, monkeypatch):
    scenario, path, intent, tracked = publication
    previous = {
        "agent_id": "original",
        "harness": "claude",
        "claude": {"session_id": "10000000-0000-4000-8000-000000000000"},
    }
    scenario.previous = previous
    scenario.previous_owner = SimpleNamespace(agent_id="original")
    scenario.target.path.write_text(json.dumps(previous))
    intent["previous"] = controller._digest(previous)
    intent["session_id"] = previous["claude"]["session_id"]
    path.write_text(json.dumps(intent))
    monkeypatch.setattr(
        controller, "registered_owner", lambda *args: (scenario.previous_owner, False)
    )
    assert scenario.startup_pending() is True and tracked == [(600, 200)]
    scenario.target.path.write_text(json.dumps({**previous, "agent_id": "foreign"}))
    with pytest.raises(RuntimeError, match="owner is unverified"):
        scenario.startup_pending()


def test_corrupt_registration_is_not_treated_as_missing(publication):
    scenario, path, intent, tracked = publication
    scenario.target.path.write_text("{")
    with pytest.raises(controller.GitHarnessError):
        scenario.startup_pending()
    assert tracked == []


def test_core_death_stops_wait_before_probe_or_timer(publication, monkeypatch):
    scenario, path, intent, tracked = publication
    monkeypatch.setattr(scenario, "screen", lambda: {"fields": ["500", "1", "1"]})
    with pytest.raises(RuntimeError, match="Core/helper exited"):
        scenario.wait_empty(startup=True)
    assert tracked == [] and scenario.state["cli"] == []


def test_selected_snapshot_preserves_raw_metadata_and_excludes_auth_stores(
    publication, monkeypatch
):
    scenario, path, intent, tracked = publication
    scenario.home.mkdir()
    (scenario.home / ".credentials.json").write_text("UNREAD_AUTH_SENTINEL")
    sessions = scenario.home / "sessions"
    sessions.mkdir()
    raw = b'{"pid":500,"sessionId":"synthetic","procStart":"fixture"}'
    (sessions / "500.json").write_bytes(raw)
    monkeypatch.setattr(controller, "same_process", lambda *args: True)
    scenario.capture_metadata(controller.time.monotonic() + 1)
    text = (scenario.output / "owned-metadata.jsonl").read_text()
    assert "UNREAD_AUTH_SENTINEL" not in text and ".credentials.json" not in text
    row = json.loads(text)
    item = next(x for x in row["files"] if x["kind"] == "native-pid-500")
    assert controller.base64.b64decode(item["raw_base64"]) == raw
    assert item["sha256"] == hashlib.sha256(raw).hexdigest()
    assert row["processes"] == [{"pid": 500, "created_at": 100, "same_birth": True}]
    assert scenario.state["views"] == []  # Snapshot supplies no probe or authority.


def test_snapshot_refuses_symlink_without_reading_its_contents(publication, monkeypatch):
    scenario, path, intent, tracked = publication
    secret = scenario.output / "not-selected"
    secret.write_text("UNREAD_AUTH_SENTINEL")
    scenario.target.path.symlink_to(secret)
    monkeypatch.setattr(controller, "same_process", lambda *args: False)
    with pytest.raises(RuntimeError, match="capture is incomplete"):
        scenario.capture_metadata(controller.time.monotonic() + 1)
    assert "UNREAD_AUTH_SENTINEL" not in (scenario.output / "owned-metadata.jsonl").read_text()


def test_early_failure_cleanup_reserves_at_most_five_seconds(publication, monkeypatch):
    scenario, path, intent, tracked = publication
    clock = [scenario.started + 3]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds)
    )
    monkeypatch.setattr(controller, "same_process", lambda *args: None)

    def inaccessible(pid):
        raise psutil.AccessDenied(pid)

    monkeypatch.setattr(controller.psutil, "Process", inaccessible)
    scenario.cleanup()
    assert clock[0] <= scenario.started + 8 and scenario.state["cleanup_elapsed_seconds"] <= 5
    assert scenario.state["result"] == "failed" and scenario.state["known_remaining"] == [500]


@pytest.mark.parametrize("created_at", [400, None])
def test_view_cannot_adopt_an_unobserved_helper_pid_from_runtime_text(
    publication, monkeypatch, created_at
):
    scenario, path, intent, tracked = publication
    scenario.socket = "/tmp/own-socket"
    scenario.target.path.write_text(
        '{"agent_id":"original","harness":"claude","claude":{"session_id":"synthetic"}}'
    )
    (scenario.target.runtime_directory / "owners.json").write_text("{}")
    owner = SimpleNamespace(
        agent_id="original",
        process=controller.ProcessIdentity(700, 300),
        runtime_id="claude-owned-v1:"
        + json.dumps({"helper": {"pid": 9000, "created_at": created_at}}),
    )
    native = SimpleNamespace(
        session_id="synthetic", endpoints={"tmux_socket": scenario.socket, "tmux_pane_id": "%0"}
    )
    monkeypatch.setattr(controller, "registered_owner", lambda *args: (owner, True))
    monkeypatch.setattr(controller, "native_session", lambda *args: native)
    scenario.adapter = SimpleNamespace(
        probe=lambda request: SimpleNamespace(
            available=None, status="unknown", safe_terminal=False, reason="foreign helper"
        )
    )
    with pytest.raises(AssertionError, match="helper is outside"):
        scenario.view()
    assert all(pid != 9000 for pid, *_ in tracked)


@pytest.fixture
def actual_resumed_screen():
    bundle = ROOT / "native-owned-core295-cursor"
    raw = (bundle / "owned-controller.json").read_bytes()
    manifest = json.loads((bundle / "sha256.json").read_text())
    assert hashlib.sha256(raw).hexdigest() == manifest["owned-controller.json"]
    return json.loads(raw)["cleanup_observation"]["text"]["stdout"]


def test_actual_resumed_native_rendering_preserves_exact_payload(actual_resumed_screen):
    assert controller.PAYLOAD not in actual_resumed_screen
    assert controller.resumed_content_visible(actual_resumed_screen)
    assert controller.PAYLOAD == "TASK012_CORE_世界\nexact second line"


@pytest.mark.parametrize(
    "before,after",
    [
        ("\n  exact second line\n", "\nexact second line\n"),
        ("\n  exact second line\n", "\n   exact second line\n"),
        ("TASK012_CORE_世界", "TASK012_CORE_世 界"),
        ("exact second line", "exact second line "),
        ("● TASK012_FIXED_REPLY", ""),
        ("● TASK012_FIXED_REPLY", "● TASK012_FIXED_REPLY extra"),
    ],
)
def test_resumed_history_oracle_does_not_normalize_or_accept_substrings(
    actual_resumed_screen, before, after
):
    assert before in actual_resumed_screen
    assert not controller.resumed_content_visible(actual_resumed_screen.replace(before, after))
