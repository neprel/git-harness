"""Control startup/consent/fixture boundaries without invoking Native programs."""

import os
import shlex
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest, ConfigureResult
from tests.native.cycle_controller import Cycle, claude_consent
from tests.native.cycle_profiles import prepare


def ended_cycle(tmp_path, *, status=4, output=b"SYNTHETIC_PRIVATE_CORE_REASON"):
    case = object.__new__(Cycle)
    case.out = tmp_path / "evidence"
    case.out.mkdir()
    case.server = SimpleNamespace(rejections=[])
    case.view = SimpleNamespace(status=status, output=bytearray(output))
    case.frame = lambda *_: ""
    case.report = {
        "phases": [{"stage": "starting", "harness": "antigravity"}],
        "last_frame": {
            "harness": "antigravity",
            "sha256": "a" * 64,
            "rows": [output.decode(errors="replace")],
            "consent_actions": [],
            "known_labels": [],
        },
    }
    return case


def test_premature_core_bytes_survive_cleanup_privately_and_not_public(tmp_path):
    import json
    import stat
    import tempfile

    from scripts.run_native import retain_private_evidence
    from tests.native.test_cross_harness_cycle import record_cycle_failure

    token = b"SYNTHETIC_PRIVATE_CORE_REASON"
    retained = tmp_path / "retained.private"
    with tempfile.TemporaryDirectory(dir=tmp_path) as directory:
        root = Path(directory)
        case = ended_cycle(root, output=token)
        with pytest.raises(AssertionError, match="Core/native exited before required evidence"):
            case.wait("antigravity", [], {}, lambda _: False)
        private = case.out / "premature-core.private.txt"
        assert private.read_bytes() == token and stat.S_IMODE(private.stat().st_mode) == 0o600
        import hashlib

        assert case.report["premature_output_sha256"] == hashlib.sha256(token).hexdigest()
        retain_private_evidence(root, retained)
        public = tmp_path / "public"
        public.mkdir()
        report = {}
        record_cycle_failure(public, report, case.report)
        assert report["failure_facts"]["cycle_details"]["premature_foreground_exit"] == 4
        assert token.decode() not in json.dumps(report)
        assert token not in (tmp_path / "native-failure.json").read_bytes()
    assert (retained / "evidence/premature-core.private.txt").read_bytes() == token


@pytest.mark.parametrize("status", [None, 0])
def test_successful_wait_does_not_capture_core_output(tmp_path, status):
    case = ended_cycle(tmp_path, status=status)
    assert case.wait("antigravity", [], {}, lambda _: True)
    assert not (case.out / "premature-core.private.txt").exists()


def test_core_capture_error_preserves_primary_failure(tmp_path, monkeypatch):
    case = ended_cycle(tmp_path)
    original = os.open

    def failed(path, *args, **kwargs):
        if str(path).endswith("premature-core.private.txt"):
            raise PermissionError("synthetic observer failure")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(os, "open", failed)
    with pytest.raises(AssertionError, match="Core/native exited before required evidence"):
        case.wait("antigravity", [], {}, lambda _: False)
    assert not (case.out / "premature-core.private.txt").exists()
    assert "premature_output_sha256" not in case.report


def test_core_capture_refuses_oversize_and_existing_destination(tmp_path):
    from tests.native.claude.controller import DIAGNOSTIC_LIMIT

    case = ended_cycle(tmp_path, output=b"x" * (DIAGNOSTIC_LIMIT + 1))
    with pytest.raises(AssertionError):
        case.wait("antigravity", [], {}, lambda _: False)
    destination = case.out / "premature-core.private.txt"
    assert not destination.exists() and "premature_output_sha256" not in case.report
    case.view.output = bytearray(b"bounded screen must not hide an oversized stream")
    case.view.client = SimpleNamespace(output=bytearray(b"x" * (DIAGNOSTIC_LIMIT + 1)))
    with pytest.raises(AssertionError):
        case.wait("antigravity", [], {}, lambda _: False)
    assert not destination.exists() and "premature_output_sha256" not in case.report
    del case.view.client
    destination.write_bytes(b"existing private evidence")
    case.view.output = bytearray(b"replacement must not overwrite")
    with pytest.raises(AssertionError):
        case.wait("antigravity", [], {}, lambda _: False)
    assert destination.read_bytes() == b"existing private evidence"


def test_ring_uses_existing_core_verbose_not_native_override(tmp_path):
    import ast

    from git_harness.cli import build_parser

    path = Path(__file__).parents[1] / "native/cycle_controller.py"
    tree = ast.parse(path.read_text())
    method = next(
        node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "run"
    )
    statement = next(
        node
        for node in ast.walk(method)
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "self.view"
    )
    calls = []
    namespace = {
        "self": SimpleNamespace(cwd=tmp_path, env={}),
        "name": "antigravity",
        "sys": SimpleNamespace(executable="synthetic-python"),
        "View": lambda *args: calls.append(args),
    }
    exec(compile(ast.Module(body=[statement], type_ignores=[]), str(path), "exec"), namespace)
    ((argv, environment, cwd),) = calls
    assert argv == [
        "synthetic-python",
        "-I",
        "-B",
        "-m",
        "git_harness",
        "run",
        "--verbose",
        "--target",
        str(tmp_path),
        "--harness",
        "antigravity",
    ]
    parsed = build_parser().parse_args(argv[5:])
    assert parsed.verbose is True and parsed.harness == "antigravity"
    assert cwd == tmp_path and environment == {}


@pytest.fixture
def git_cycle(tmp_path, monkeypatch):
    import json
    import shutil
    from dataclasses import replace

    from git_harness.history import (
        EventKind,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SourceIdentity,
    )
    from tests.native.cycle_protocol import REPLIES, USERS
    from tests.support.workspace import Workspace

    git = shutil.which("git", path=os.defpath)
    assert git is not None, "Git is required for the existing handoff fixture"
    source, receiving = (Workspace(tmp_path.resolve() / name) for name in ("source", "receiving"))
    for workspace in (source, receiving):
        workspace.work = workspace.work / "agents/developer/1"
        workspace.work.mkdir(parents=True)
        workspace.environment["PATH"] += ":" + str(Path(git).parent) + os.pathsep + os.defpath
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(os, "environ", dict(os.environ))
    case = object.__new__(Cycle)
    case.view = None
    case.report = {
        "phases": [{"stage": "closed", "known_original_owner_gone": True, "foreground_exit": 0}]
    }
    case.select_workspace(source)
    case.target.path.parent.mkdir()
    case.target.path.write_text(
        json.dumps(
            {
                "agent_id": "source",
                "harness": "codex",
                "codex": {"session_id": "source-SID"},
            }
        )
    )
    native = Path(source.environment["HOME"]) / ".codex/native.jsonl"
    native.write_bytes(b"source native bytes must remain private and preserved\n")
    case.target.runtime_directory.mkdir()
    (case.target.runtime_directory / "owner-private.json").write_text("private source owner")
    (source.work / "AGENTS.md").write_text("source instructions, not shared")
    local_config = Path(receiving.environment["HOME"]) / ".codex/config.toml"
    local_config.write_text('model = "receiving-only"\n')
    case.store.enable()
    events = tuple(
        PortableEvent(
            str(index),
            Provenance("codex", "source-SID", index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
        )
        for index, (text, role) in enumerate(((USERS[0], Role.USER), (REPLIES[0], Role.ASSISTANT)))
    )
    from git_harness.history import canonical_event_id

    events = tuple(
        replace(event, event_id=canonical_event_id(event.provenance)) for event in events
    )
    with case.store.writer() as writer:
        writer.collect(SourceIdentity("codex", "source-SID"), events)
    return case, source, receiving, native, local_config


@pytest.mark.parametrize("generated_ignores", [False, True])
def test_actual_git_handoff_whitelists_shared_files_and_archives_closed_source(
    git_cycle, monkeypatch, generated_ignores
):

    case, source, receiving, native, local_config = git_cycle
    if generated_ignores:
        from git_harness.commands.config import artifact_ignores
        from git_harness.defaults import Environment

        settings = Environment.from_environ(
            {"GIT_HARNESS_DIR": ".sessions", "GIT_HARNESS_FILE": "cycle.json"}
        )
        (case.cwd / ".gitignore").write_text(artifact_ignores(settings))
    old_native = native.read_bytes()
    inode = native.stat().st_ino
    configured = local_config.read_bytes()
    events = case.store.snapshot().events
    original = subprocess.Popen
    calls = []

    def git_only(argv, *args, **kwargs):
        assert Path(argv[0]).name == "git", "no Native process is allowed in this ordinary control"
        calls.append(argv)
        return original(argv, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", git_only)
    case.git_handoff(receiving)
    handoff = case.report["git_handoff"]
    assert calls and handoff["source_commit"] == handoff["receiving_commit"]
    assert set(handoff["tracked_files"]) == {
        ".sessions/cycle.json",
        ".sessions/history/index.json",
        *{f".sessions/history/{segment.name}" for segment in case.store.snapshot().segments},
    }
    assert case.workspace is receiving and Path.cwd() == receiving.work
    assert os.environ["HOME"] == receiving.environment["HOME"]
    assert case.store.snapshot().events == events and not case.store.snapshot().sessions
    assert {event.provenance.session_id for event in case.store.snapshot().events} == {"source-SID"}
    assert not case.target.runtime_directory.exists() and not case.store.runtime.exists()
    assert local_config.read_bytes() == configured and not (case.cwd / "AGENTS.md").exists()
    assert not (Path(case.env["HOME"]) / ".codex/native.jsonl").exists()
    archived = source.root.with_name(source.root.name + "-source-archive")
    saved = archived / native.relative_to(source.root)
    assert not source.root.exists() and saved.read_bytes() == old_native
    assert saved.stat().st_ino == inode
    assert (archived / "work/agents/developer/1/.git").is_dir()
    assert handoff["origin_free_index"] and handoff["receiving_runtime_absent"]


@pytest.mark.parametrize("defect", ["owner-not-ended", "nonzero-exit", "receiving-history"])
def test_git_handoff_refuses_unclosed_source_or_dirty_receiving_state(
    git_cycle, monkeypatch, defect
):
    from git_harness.history import HistoryStore
    from git_harness.session import Target

    case, source, receiving, native, _ = git_cycle
    if defect == "owner-not-ended":
        case.report["phases"][0]["known_original_owner_gone"] = False
    elif defect == "nonzero-exit":
        case.report["phases"][0]["foreground_exit"] = 1
    else:
        store = HistoryStore(Target(receiving.work / ".sessions/cycle.json", receiving.work))
        store.root.mkdir(parents=True)
        (store.root / "keep-private-state").write_text("do not overwrite")
    before = native.read_bytes()
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("unexpected Git/Native")
    )
    with pytest.raises(AssertionError):
        case.git_handoff(receiving)
    assert source.root.exists() and native.read_bytes() == before
    assert not (source.work / ".git").exists()


@pytest.mark.parametrize("large_prefix", [False, True])
def test_registration_wait_observes_permanent_claude_failure_with_live_tui(tmp_path, large_prefix):
    from git_harness.session import Target
    from tests.native.cycle_controller import DIAGNOSTIC_LIMIT

    target = Target(tmp_path / "cycle.json", tmp_path)
    target.runtime_directory.mkdir()
    prefix = b"earlier controlled diagnostics\n"
    if large_prefix:
        prefix += b"x\n" * (DIAGNOSTIC_LIMIT // 2)
    (target.path.parent / "diagnostics.log").write_bytes(
        prefix + b"git-harness: Claude owned startup did not confirm init: private reason\n"
    )
    case = object.__new__(Cycle)
    case.target, case.report = target, {"phases": [{"stage": "starting"}]}
    case.server = SimpleNamespace(rejections=[])
    case.view = SimpleNamespace(status=None, output=b"live TUI")
    case.frame = lambda *args: "live TUI"
    with pytest.raises(AssertionError, match="owning helper permanently refused init") as error:
        case.wait("claude", [], {}, lambda frame: None)
    assert case.view.status is None and "private reason" not in str(error.value)
    assert case.report["owned_startup_failure"] == "claude"


@pytest.mark.parametrize(
    "name,stage,content",
    [
        ("claude", "starting", None),
        ("claude", "starting", b"warning: optional field\n"),
        ("claude", "registered", b"git-harness: Claude owned startup did not confirm init\n"),
        ("pi", "starting", b"git-harness: Claude owned startup did not confirm init\n"),
    ],
)
def test_registration_wait_does_not_promote_other_diagnostics_to_failure(
    tmp_path, name, stage, content
):
    from git_harness.session import Target

    target = Target(tmp_path / "cycle.json", tmp_path)
    if content is not None:
        target.runtime_directory.mkdir()
        (target.path.parent / "diagnostics.log").write_bytes(content)
    case = object.__new__(Cycle)
    case.target, case.report = target, {"phases": [{"stage": stage}]}
    case.server = SimpleNamespace(rejections=[])
    case.view = SimpleNamespace(status=None, output=b"live TUI")
    case.frame = lambda *args: "live TUI"
    observations = iter((None, "verified registration"))
    assert case.wait(name, [], {}, lambda frame: next(observations)) == "verified registration"
    assert "owned_startup_failure" not in case.report


@pytest.mark.parametrize("result", ["passed", "failed"])
@pytest.mark.parametrize("content", [b"", b"warning: Codex read_history: extra field\n"])
def test_cycle_exports_actual_single_target_log_without_private_siblings(tmp_path, result, content):
    import hashlib
    import json

    from git_harness.session import Target
    from tests.native.cycle_controller import export_diagnostics

    target = Target(tmp_path / "custom/registration.json", tmp_path)
    target.runtime_directory.mkdir(parents=True)
    (target.path.parent / "diagnostics.log").write_bytes(content)
    (target.runtime_directory / "private.json").write_text("PRIVATE_HISTORY")
    case = SimpleNamespace(target=target, env={}, report={"result": result})
    export_diagnostics(case, tmp_path)
    value = json.loads((tmp_path / "diagnostics.json").read_text())
    assert value == {
        "status": "captured" if result == "passed" else "incomplete",
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "text": content.decode(),
        "text_bytes": len(content),
        "text_sha256": hashlib.sha256(content).hexdigest(),
        "redacted": False,
    }
    assert "PRIVATE_HISTORY" not in json.dumps(value)


@pytest.mark.parametrize(
    "kind,status",
    [
        ("absent", "missing"),
        ("directory", "unavailable"),
        ("symlink", "unavailable"),
        ("fifo", "unavailable"),
        ("invalid-utf8", "unavailable"),
        ("overbound", "overbound"),
    ],
)
def test_cycle_diagnostic_unavailable_boundaries_do_not_raise(tmp_path, kind, status):
    import json

    from git_harness.session import Target
    from tests.native.cycle_controller import DIAGNOSTIC_LIMIT, export_diagnostics

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    path = target.path.parent / "diagnostics.log"
    if kind == "directory":
        path.mkdir()
    elif kind == "symlink":
        private = tmp_path / "private"
        private.write_text("PRIVATE_CREDENTIAL")
        path.symlink_to(private)
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "invalid-utf8":
        path.write_bytes(b"\xff")
    elif kind == "overbound":
        path.write_bytes(b"x" * (DIAGNOSTIC_LIMIT + 1))
    export_diagnostics(SimpleNamespace(target=target, env={}, report={}), tmp_path)
    assert json.loads((tmp_path / "diagnostics.json").read_text()) == {"status": status}


def test_cycle_diagnostics_fixture_secret_redaction_is_explicit_and_hashes_are_distinct(tmp_path):
    import hashlib
    import json

    from git_harness.session import Target
    from tests.native.cycle_controller import export_diagnostics

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    raw = b"warning: controlled fixture SECRET\n"
    (target.path.parent / "diagnostics.log").write_bytes(raw)
    export_diagnostics(
        SimpleNamespace(
            target=target,
            env={"FIXTURE_API_KEY": "SECRET", "EMPTY_TOKEN": ""},
            report={"result": "passed", "forced_cleanup": True},
        ),
        tmp_path,
    )
    value = json.loads((tmp_path / "diagnostics.json").read_text())
    assert value["status"] == "incomplete" and value["redacted"] is True
    assert value["bytes"] == len(raw) and value["sha256"] == hashlib.sha256(raw).hexdigest()
    assert value["text"] == "warning: controlled fixture [fixture credential]\n"
    assert value["text_bytes"] == len(value["text"].encode())
    assert value["text_sha256"] == hashlib.sha256(value["text"].encode()).hexdigest()
    assert "SECRET" not in json.dumps(value)


def test_cycle_diagnostic_export_write_failure_does_not_replace_original_error(
    tmp_path, monkeypatch
):
    from pathlib import Path

    from tests.native.cycle_controller import export_diagnostics

    def fail_write(*args, **kwargs):
        raise OSError("controlled export failure")

    monkeypatch.setattr(Path, "write_text", fail_write)
    with pytest.raises(RuntimeError, match="original failure"):
        try:
            raise RuntimeError("original failure")
        finally:
            export_diagnostics(None, tmp_path)


@pytest.mark.parametrize(
    "outcome",
    [
        "passed",
        "run-failure",
        "cleanup-failure",
        "init-failure",
        "run-cleanup-failure",
        "run-provider-failure",
    ],
)
def test_actual_cycle_main_finally_exports_log_and_preserves_original_outcome(
    tmp_path, monkeypatch, outcome
):
    import json
    from contextlib import contextmanager, nullcontext

    from git_harness.session import Target
    from tests.native import cycle_controller as controller

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    (target.path.parent / "diagnostics.log").write_text("warning: fixture\n")
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}")
    out = tmp_path / "controlled"
    case = SimpleNamespace(target=target, env={}, report={}, view=None, out=out)
    actual_cycle = controller.Cycle
    case.capture_report = lambda: actual_cycle.capture_report(case)
    case.progress = lambda phase: actual_cycle.progress(case, phase)
    primary = RuntimeError("original-run")

    def run():
        case.progress("completion-wait")
        case.report["result"] = "passed"
        if outcome in {"run-failure", "run-cleanup-failure", "run-provider-failure"}:
            raise primary

    def close():
        raise RuntimeError("original-cleanup")

    def construct(*args):
        if outcome == "init-failure":
            raise RuntimeError("original-init")
        if outcome in {"cleanup-failure", "run-cleanup-failure"}:
            case.view = SimpleNamespace(close=close)
        return case

    case.run = run
    server = SimpleNamespace(
        state=SimpleNamespace(main=[], aux=[], facts=[]),
        rejections=[],
        refusal_facts=[],
        discoveries=0,
        requests=[],
    )
    monkeypatch.setattr(controller.sys, "platform", "darwin")
    monkeypatch.setattr(controller.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(controller.git_harness, "__file__", "/fixture/site-packages/git_harness.py")
    monkeypatch.setattr(
        controller.sys, "argv", ["controller", str(tmp_path), str(out), str(manifest)]
    )
    monkeypatch.setattr(controller, "Cycle", construct)

    @contextmanager
    def provider():
        try:
            yield server
        finally:
            if outcome == "run-provider-failure":
                raise RuntimeError("secondary-provider")

    monkeypatch.setattr(
        controller,
        "provider",
        provider if outcome == "run-provider-failure" else lambda: nullcontext(server),
    )
    if outcome == "passed":
        controller.main()
    else:
        with pytest.raises(RuntimeError, match="original-" + outcome.split("-")[0]) as caught:
            controller.main()
        if outcome.startswith("run-"):
            assert caught.value is primary
    value = json.loads((out / "diagnostics.json").read_text())
    if outcome == "init-failure":
        assert value == {"status": "unavailable"}
    else:
        assert value["text"] == "warning: fixture\n"
    if outcome in {"run-failure", "cleanup-failure", "run-cleanup-failure", "run-provider-failure"}:
        assert value["status"] == "incomplete"
    if outcome != "init-failure":
        report = json.loads((out / "controller.json").read_bytes())
        assert report["stage"] == "completion-wait"
        assert (out / "controller.json").stat().st_mode & 0o777 == 0o600


def test_failed_cycle_exports_primary_site_without_private_child_data(tmp_path):
    import json

    from tests.native.test_cross_harness_cycle import record_cycle_failure

    out = tmp_path / "case"
    out.mkdir()
    private = "PRIVATE_CYCLE_BODY_TOKEN"
    report = {"result": "incomplete", "controller_exit": 1}
    record_cycle_failure(
        out,
        report,
        {
            "error_type": "TimeoutError",
            "error_file": "cycle_controller.py",
            "error_line": 330,
            "phases": [{"stage": "closed"}, {"stage": "starting", "harness": "claude"}],
            "main": [0, 0, 0, 0, 0, 0],
            "aux": [0, 1, 0, 0, 0, 0],
            "provider_rejections": [private],
            "forced_cleanup": True,
            "private_frame": private,
        },
    )
    encoded = (tmp_path / "native-failure.json").read_text()
    assert private not in encoded and len(encoded.encode()) < 2048
    facts = json.loads(encoded)
    assert facts["error_line"] == 330 and facts["error_file"] == "cycle_controller.py"
    assert facts["error_type"] == "TimeoutError" and facts["stage"] == "starting"
    assert facts["observation"] == {
        "cycle_phases": 2,
        "wait_call_line": None,
        "provider_rejections": 1,
        "forced_cleanup": True,
        "provider_main": 0,
        "provider_aux": 1,
    }


@pytest.mark.parametrize("prior_turns", [1, 5])
@pytest.mark.parametrize("timeout", [10, 15])
def test_controlled_codex_seed_round_trips_actual_codec_and_core(
    tmp_path, monkeypatch, prior_turns, timeout, codex_import_provider
):
    from git_harness.harnesses.codex import adapter as codex_adapter
    from git_harness.history import HistoryStore
    from git_harness.session import Target
    from tests.native.cycle_controller import neutral, pairs
    from tests.native.cycle_profiles import seed_source
    from tests.support.workspace import Workspace

    workspace = Workspace(tmp_path / "private")
    # Only platform availability is modeled; no Native support claim on macOS.
    monkeypatch.setattr(codex_adapter, "supported_platform", lambda: True)
    target = Target(workspace.work / ".sessions/cycle.json", workspace.work)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: pytest.fail("Native process"))
    sid = seed_source(target, workspace.environment, prior_turns=prior_turns, timeout=timeout)
    snapshot = HistoryStore(target).snapshot()
    assert neutral(snapshot.events) == pairs(prior_turns - 1)
    assert len(snapshot.events) == 2 * prior_turns
    assert {event.provenance.session_id for event in snapshot.events} == {sid}
    assert snapshot.sessions == {} and "cursor" not in HistoryStore(target).index_path.read_text()


def test_completion_diagnostic_launches_only_codex_with_ten_fixture_messages(tmp_path, monkeypatch):
    from tests.native import cycle_controller as controller

    case = object.__new__(Cycle)
    case.cwd, case.env, case.target = tmp_path, {}, object()
    case.report, case.server = {}, SimpleNamespace(requests=[])
    seeds, launches = [], []
    monkeypatch.setattr(controller, "seed_source", lambda *a, **k: seeds.append(k))

    class BeforeNative(Exception):
        pass

    def launch(argv, environment, cwd):
        launches.append(argv)
        raise BeforeNative

    monkeypatch.setattr(controller, "View", launch)
    with pytest.raises(BeforeNative):
        case.observe_codex_completion()
    assert seeds == [{"prior_turns": 5}]
    assert len(launches) == 1 and launches[0][-2:] == ["--harness", "codex"]
    assert "prior10 fixture; no cycle" in case.report["scope"]
    assert case.server.max_requests == 3  # Main, existing known title, rejected diagnostic.


def test_profile_fixture_is_private_and_does_not_copy_host_secrets(tmp_path, monkeypatch):
    secret = "FORBIDDEN_HOST_CREDENTIAL"
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *a, **k: pytest.fail("unexpected Native process")
    )
    configured = []
    configure_claude = HARNESSES["claude"].configure
    for adapter in HARNESSES.values():

        def configure(request, name=adapter.name):
            assert name != "claude", "ordinary cycle must not install unused MCP"
            configured.append(name)
            return ConfigureResult(())

        monkeypatch.setattr(adapter, "configure", configure)
    clients = {}
    for name in HARNESSES:
        path = tmp_path / ("never-execute-" + name)
        path.write_text("data only")
        clients[name] = {"executable": str(path)}
    manifest = {"clients": clients, "node": {"directory": str(tmp_path / "node")}}
    workspace = prepare(tmp_path / "private", manifest, "http://127.0.0.1:12345")
    assert workspace.work.relative_to(workspace.root).as_posix() == "work/agents/developer/1"
    import json

    from git_harness.harnesses.claude.configuration import ENTRY
    from git_harness.invocation import installed_invocation

    assert configured == [name for name in HARNESSES if name != "claude"]
    assert not (workspace.work / ".mcp.json").exists()
    assert not (workspace.work / ".mcp.json").is_symlink()
    settings_path = workspace.work / ".claude/settings.json"
    settings = json.loads(settings_path.read_text())
    assert "disabledMcpjsonServers" not in settings
    hooks = settings["hooks"]
    for event in ("SessionStart", "SessionEnd"):
        assert shlex.split(hooks[event][-1]["hooks"][0]["command"])[-4:] == [
            "-I",
            "-B",
            "-m",
            ENTRY,
        ]
    native_config = json.loads((workspace.work / "opencode.json").read_text())
    assert native_config["warming"] is False
    agy_settings = json.loads(
        (Path(workspace.environment["HOME"]) / ".gemini/antigravity-cli/settings.json").read_text()
    )
    assert agy_settings["model"] == "Gemini 3.1 Pro (Low)"
    assert agy_settings["modelProvider"] == "gemini"
    assert agy_settings["statusLine"]["stack_with_default"] is True
    assert native_config["providers"]["fixture"]["settings"] == {
        "apiKey": "local-dummy",
        "baseURL": "http://127.0.0.1:12345/v1",
    }
    assert "options" not in native_config["providers"]["fixture"]
    assert secret not in str(workspace.environment)
    assert all(
        key not in workspace.environment
        for key in (
            "CODEX_HOME",
            "CLAUDE_CONFIG_DIR",
            "PI_CODING_AGENT_DIR",
            "XDG_CONFIG_HOME",
            "XDG_DATA_HOME",
            "XDG_STATE_HOME",
            "XDG_CACHE_HOME",
        )
    )
    home = Path(workspace.environment["HOME"])
    assert (home / ".codex/config.toml").is_file()
    assert (home / ".claude/settings.json").is_file()
    assert (home / ".pi/agent/models.json").is_file()
    assert workspace.environment["ANTHROPIC_API_KEY"] == "local-dummy"
    assert "OPENAI_API_KEY" not in workspace.environment
    assert os.environ["OPENAI_API_KEY"] == secret
    assert all(
        secret.encode() not in path.read_bytes()
        for path in workspace.root.rglob("*")
        if path.is_file()
    )
    profile = workspace.root / "home/.gemini/antigravity-cli"
    assert (profile / "settings.json").is_file()
    assert not (profile / "conversations").exists()
    assert not (profile / "conversation_summaries.db").exists()
    assert not (workspace.root / "home/.gemini/config/projects").exists()
    # Only functional run declares the unused MCP server disabled in both
    # independent profiles. Explicit menu diagnostics still use plain prepare.
    value = Cycle.__new__(Cycle)
    value.workspace, value.manifest = workspace, manifest
    value.server = SimpleNamespace(url="http://127.0.0.1:12345")
    selected = []
    value.select_workspace = selected.append

    class BeforeNative(Exception):
        pass

    def stop():
        raise BeforeNative

    value.initialize_antigravity = stop
    with pytest.raises(BeforeNative):
        value.run()
    assert len(selected) == 1 and selected[0] is not workspace
    for prepared in (workspace, selected[0]):
        settings_path = prepared.work / ".claude/settings.json"
        declared = json.loads(settings_path.read_text())
        assert declared == {
            "disabledMcpjsonServers": ["git-harness", "git-harness-tools"],
            "hooks": hooks,
        }
        # Core's actual auto-configure preserves that declaration and hooks.
        configure_claude(
            ConfigureRequest(
                prepared.work,
                prepared.work,
                prepared.environment,
                installed_invocation(module="git_harness"),
            )
        )
        assert (prepared.work / ".mcp.json").is_file()
        assert json.loads(settings_path.read_text()) == declared
        assert (
            secret.encode()
            not in settings_path.read_bytes() + (prepared.work / ".mcp.json").read_bytes()
        )


def test_claude_consent_requires_the_generated_workspace(tmp_path):
    frame = "Accessing workspace:\n/unrelated\n❯ Yes, I trust this folder"
    with pytest.raises(AssertionError):
        claude_consent(frame, [], tmp_path)
    frame = f"Accessing workspace:\n{tmp_path}\n❯ 2. No\n1. Yes, I trust this folder"
    assert claude_consent(frame, [], tmp_path) == ("trust-select", b"\x1b[A")


@pytest.mark.parametrize("outcome", ["ready", "missing-project", "model", "history", "cancel"])
def test_native_project_preparation_requires_inactive_zero_turn_profile(
    tmp_path, monkeypatch, outcome
):
    from unittest.mock import Mock

    from git_harness.session import Target
    from tests.native import cycle_controller as controller

    tmp_path = tmp_path / "initialization"
    tmp_path.mkdir()
    case = object.__new__(Cycle)
    case.cwd = tmp_path / "work"
    case.cwd.mkdir()
    case.env = {"HOME": str(tmp_path / "home"), "GIT_HARNESS_FILE": "cycle.json"}
    case.target = Target(case.cwd / ".sessions/cycle.json", case.cwd)
    case.store = SimpleNamespace(index_path=case.cwd / "history.json")
    case.workspace = SimpleNamespace(bin=tmp_path / "bin")
    case.workspace.bin.mkdir()
    binary = case.workspace.bin / "agy"
    binary.write_bytes(b"ordinary data only; never execute")
    case.server = SimpleNamespace(
        requests=[], discoveries=0, state=SimpleNamespace(main=[0] * 6, aux=[0] * 6)
    )
    case.report = {}
    view = SimpleNamespace(pid=101, birth=3.5)
    launch = Mock(return_value=view)
    monkeypatch.setattr(controller, "View", launch)
    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            create_time=lambda: 3.5, exe=lambda: str(binary), cwd=lambda: str(case.cwd)
        ),
    )
    monkeypatch.setattr(controller, "process_alive", lambda identity: False)
    monkeypatch.setattr(controller, "input_equals", lambda v, f, text: v is view and text == "")

    def wait(name, actions, seen, predicate):
        if outcome == "cancel":
            raise KeyboardInterrupt
        assert name == "antigravity" and predicate("ordinary fixture frame")

    def close(name, actions, seen):
        home = tmp_path / "home/.gemini"
        for path in (
            home / "config/projects/default-cli-project.json",
            home / "antigravity-cli/conversation_summaries.db",
        ):
            if outcome == "missing-project" and path.suffix == ".json":
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"ordinary fixture receipt")
        case.view = None
        if outcome == "model":
            case.server.requests.append("unexpected request")
        if outcome == "history":
            case.store.index_path.write_bytes(b"unexpected history")

    monkeypatch.setattr(case, "wait", wait)
    monkeypatch.setattr(case, "close_normally", close)
    if outcome == "cancel":
        with pytest.raises(KeyboardInterrupt):
            case.initialize_antigravity()
        assert case.view is view  # Original outer finally still owns cleanup.
    elif outcome != "ready":
        with pytest.raises(AssertionError):
            case.initialize_antigravity()
        assert case.report["antigravity_initialization"]["stage"] != "closed"
    else:
        case.initialize_antigravity()
        setup = case.report["antigravity_initialization"]
        assert setup["stage"] == "closed" and setup["owner_gone"] is True
        assert set(setup["files"]) == {"project", "summary"}
        assert not case.store.index_path.exists() and not case.target.path.exists()
        assert case.server.requests == [] and case.server.state.main == [0] * 6
    argv, env, cwd = launch.call_args.args
    assert argv[0] == str(binary) and "--conversation" not in argv
    assert env["GIT_HARNESS_FILE"] == "initialize.json"
    assert case.env["GIT_HARNESS_FILE"] == "cycle.json" and cwd == case.cwd


def test_history_cycle_declines_mcp_on_actual_observed_default_only(tmp_path):
    import json
    from pathlib import Path

    value = json.loads((Path(__file__).parents[1] / "fixtures/claude/mcp-menu.json").read_text())
    frame = "\n".join(value["region"])
    assert claude_consent(frame, [], tmp_path) == ("mcp-decline", b"\r")
    assert claude_consent(frame, ["mcp-decline"], tmp_path) is None
    future = frame.replace("  ❯ Continue", "    Continue").replace(
        "    Use this and all future", "  ❯ Use this and all future"
    )
    assert claude_consent(future, [], tmp_path) is None
    first = frame.replace("  ❯ Continue", "    Continue").replace(
        "    Use this MCP server", "  ❯ Use this MCP server"
    )
    assert claude_consent(first, [], tmp_path) is None
    assert claude_consent(frame.replace("git-harness", "unrelated"), [], tmp_path) is None
    assert claude_consent(frame.replace("Use this MCP server", "unknown"), [], tmp_path) is None
    # Retained diagnostic still reproduces only its original one-arrow observation.
    assert claude_consent(frame, [], tmp_path, observe=True) == ("mcp-select", b"\x1b[A")
    assert claude_consent(frame, ["mcp-select"], tmp_path, observe=True) is None


def test_consumed_but_still_visible_modal_cannot_be_treated_as_editor(tmp_path):
    frame = f"Accessing workspace:\n{tmp_path}\n❯ Yes, I trust this folder"
    written = []
    case = object.__new__(Cycle)
    case.cwd, case.responses = tmp_path, set()
    case.report = {}
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: frame,
        renderer=SimpleNamespace(capture=lambda: frame),
        write=written.append,
    )
    assert case.frame("claude", ["trust"], {}) == ""
    assert not written


def test_changed_consent_frame_gets_no_key_until_freshly_revalidated(tmp_path):
    old = "Choose your color scheme\ninitial render"
    fresh = "Choose your color scheme\ncompleted render"
    frames = iter((old, fresh, fresh, fresh, "editor"))
    writes, actions = [], []
    case = object.__new__(Cycle)
    case.cwd, case.env, case.responses, case.report = tmp_path, {}, set(), {}
    case.view = SimpleNamespace(
        pump=lambda: None, output=b"", screen=lambda: next(frames), write=writes.append
    )
    assert case.frame("antigravity", actions, {}) == ""
    assert not writes and not actions
    assert case.frame("antigravity", actions, {}) == ""
    assert writes == [b"\r"] and actions == ["theme"]
    assert case.frame("antigravity", actions, {}) == "editor"
    assert writes == [b"\r"]


def test_continuously_changed_consent_gets_no_input(tmp_path, monkeypatch):
    from tests.native import cycle_controller as controller

    ticks = iter(i / 100 for i in range(105))
    monkeypatch.setattr(controller.time, "monotonic", lambda: next(ticks))
    frames = iter("Choose your color scheme\nrender" + str(i) for i in range(300))
    writes, actions = [], []
    case = object.__new__(Cycle)
    case.cwd, case.env, case.responses, case.report = tmp_path, {}, set(), {}
    case.deadline, case.server = 1, SimpleNamespace(rejections=[])
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: next(frames),
        write=writes.append,
        status=None,
    )
    monkeypatch.setattr(controller.time, "sleep", lambda delay: None)
    with pytest.raises(StopIteration):
        case.wait("antigravity", actions, {}, lambda frame: False)
    assert not writes and not actions


@pytest.mark.parametrize("frame", ["", "stable startup"])
def test_public_run_keeps_nested_launch_cwd_separate_from_registration_parent(
    tmp_path, monkeypatch, frame
):
    import json

    from git_harness.defaults import Environment
    from git_harness.session import Target, resolve_target
    from tests.native import cycle_controller as controller

    cwd = tmp_path.resolve() / "work/agents/developer/1"
    cwd.mkdir(parents=True)
    (cwd / ".sessions").mkdir()
    case = object.__new__(Cycle)
    case.cwd, case.env = cwd, {"GIT_HARNESS_DIR": ".sessions", "GIT_HARNESS_FILE": "cycle.json"}
    case.target = Target(cwd / ".sessions/cycle.json", cwd)
    case.store = SimpleNamespace(snapshot=lambda: None)
    case.workspace = SimpleNamespace(root=tmp_path / "source", work=cwd)
    case.manifest = {}
    case.report, case.deadline = {"phases": []}, float("inf")
    case.server = SimpleNamespace(requests=[], rejections=[], url="http://127.0.0.1:1")
    receiving, selections = SimpleNamespace(work=tmp_path / "receiving"), []
    for workspace in (case.workspace, receiving):
        settings = workspace.work / ".claude/settings.json"
        settings.parent.mkdir(parents=True)
        settings.write_text(json.dumps({"hooks": {}}))
    monkeypatch.setattr(controller, "prepare", lambda *args: receiving)
    monkeypatch.setattr(case, "select_workspace", selections.append)
    monkeypatch.setattr(controller, "seed_source", lambda *args, **kwargs: pytest.fail("preseed"))
    monkeypatch.setattr(case, "initialize_antigravity", lambda: None)
    observed = []

    class BeforeNative(Exception):
        pass

    def launch(argv, environment, launch_directory):
        observed.append((argv, environment, launch_directory))
        return SimpleNamespace(status=None)

    native = object()
    current = []

    def registration(name):
        current.append(name)
        return native if len(current) == 2 else None

    pumped = []

    def next_frame(*args):
        pumped.append(True)
        return frame

    def wait(name, actions, seen, predicate):
        # The actual run registration callback needs independent owner/idle
        # proof, even when the pumped read-only renderer frame is empty.
        assert Cycle.wait(case, name, actions, seen, predicate) is native
        raise BeforeNative

    monkeypatch.setattr(controller, "View", launch)
    monkeypatch.setattr(case, "current", registration)
    monkeypatch.setattr(case, "frame", next_frame)
    monkeypatch.setattr(case, "wait", wait)
    monkeypatch.setattr(case, "enter", lambda *a: pytest.fail("unexpected input"))
    with pytest.raises(BeforeNative):
        case.run()
    assert selections == [receiving, case.workspace]
    assert current == [controller.ORDER[0]] * 2 and len(pumped) == 2
    argv, environment, actual_cwd = observed[0]
    option = argv[argv.index("--target") + 1]
    env = Environment.from_environ(environment)
    assert actual_cwd == cwd
    assert resolve_target(option, cwd, env, create=True) == case.target
    assert resolve_target(str(case.target.path), cwd, env, create=True).launch_directory != cwd


def test_cycle_view_writes_only_fixed_inputs_to_the_real_pipe():
    from tests.native.cycle_controller import View
    from tests.native.cycle_protocol import USERS

    read, write = os.pipe()
    view = object.__new__(View)
    view.master, view.status = write, None
    try:
        for value in (
            b"\x1b[?2026;0$y",
            b"2",
            b"/quit",
            b"\x04",
            b"\x1b[200~" + USERS[1].encode() + b"\x1b[201~",
        ):
            view.write(value)
            assert os.read(read, len(value)) == value
        with pytest.raises(ValueError):
            view.write(b"UNAPPROVED_INPUT")
        view.status = 0
        with pytest.raises(ValueError):
            view.write(b"\r")
    finally:
        os.close(read)
        os.close(write)


def test_failed_cycle_cleanup_includes_native_child_in_separate_session(monkeypatch):
    import signal
    import sys
    import time

    import psutil

    from git_harness.processes import ProcessIdentity
    from git_harness.session import process_alive
    from tests.native.cycle_controller import ClaudeView, View

    program = (
        "import subprocess,sys,time;"
        "p=subprocess.Popen([sys.executable,'-c',"
        "'import threading;threading.Event().wait()'],"
        "start_new_session=True);"
        "print(p.pid,flush=True);import threading;threading.Event().wait()"
    )
    parent = subprocess.Popen([sys.executable, "-c", program], stdout=subprocess.PIPE, text=True)
    child = None
    try:
        child_pid = int(parent.stdout.readline())
        child = ProcessIdentity(child_pid, psutil.Process(child_pid).create_time())
        view = object.__new__(View)
        view.pid, view.birth, view.status = (
            parent.pid,
            psutil.Process(parent.pid).create_time(),
            None,
        )

        def close_core(self):
            parent.kill()
            parent.wait()
            return True

        monkeypatch.setattr(ClaudeView, "close", close_core)
        assert view.close() is True
        while process_alive(child) is True:
            time.sleep(0.01)
        assert process_alive(child) is False
    finally:
        if parent.poll() is None:
            parent.kill()
            parent.wait()
        parent.stdout.close()
        if child and process_alive(child) is True:
            os.kill(child.pid, signal.SIGKILL)


@pytest.mark.parametrize("checkbox", ["x", "X", " "])
def test_cycle_view_accepts_actual_known_gemini_consent_outputs(tmp_path, checkbox):
    from tests.native.antigravity.oracle import DATA, consent
    from tests.native.cycle_controller import View

    terms = "Terms of Service & Data Use\n"
    frames = [
        terms + f"❯ [{checkbox}] " + DATA + "\nenter Toggle",
        terms + f"[{checkbox}] " + DATA + "\n❯ Previous [ Done ]\nenter Confirm",
        terms + f"[{checkbox}] " + DATA + "\nPrevious ❯ Done\nenter Confirm",
        "Choose your color scheme",
        str(tmp_path) + "\nTrust folder\n❯ Yes",
    ]
    read, write = os.pipe()
    view = object.__new__(View)
    view.master, view.status = write, None
    actions, observed = [], []
    try:
        for frame in frames:
            choice = consent(frame, actions, tmp_path)
            assert choice is not None
            label, raw = choice
            actions.append(label)
            view.write(raw)
            assert os.read(read, len(raw)) == raw
            observed.append((label, raw))
        assert observed == [
            ("terms_focus", b"\x1b[B"),
            ("terms_right", b"\x1b[C"),
            ("terms", b"\r"),
            ("theme", b"\r"),
            ("trust", b"\r"),
        ]
    finally:
        os.close(read)
        os.close(write)


@pytest.mark.parametrize("status", ["idle", "busy"])
def test_claude_receiving_oracle_uses_native_metadata_without_public_idle_claim(
    tmp_path, monkeypatch, status
):
    from tests.native import cycle_controller as controller

    owner = SimpleNamespace(process=SimpleNamespace(pid=123))
    native = SimpleNamespace(
        harness="claude", session_id="selected", owner=owner, launch_directory=tmp_path
    )
    data = {"harness": "claude", "claude": {"session_id": "selected"}}
    case = object.__new__(Cycle)
    case.target, case.report = object(), {}
    case.view = SimpleNamespace(pid=100, birth=1.0)
    monkeypatch.setattr(controller, "read_registration", lambda target: data)
    monkeypatch.setattr(controller, "current_session", lambda *args, **kwargs: native)
    monkeypatch.setattr(controller.claude_context, "home", lambda value: tmp_path)
    monkeypatch.setattr(controller, "process_descends", lambda *args: True)
    monkeypatch.setattr(
        HARNESSES["claude"], "probe", lambda *args: pytest.fail("public idle claim")
    )
    observed = []

    def metadata(*args):
        observed.append(args)
        return SimpleNamespace(status=status)

    monkeypatch.setattr(controller.claude_metadata, "observe", metadata)
    assert case.receiving_idle(native) is (status == "idle")
    assert observed == [(tmp_path, 123, "selected", tmp_path, 15)]
    assert "last_probe" not in case.report
    assert case.report["claude_receiving_state"]["status"] == status


@pytest.mark.parametrize("change", ["sid", "owner", "live", "replacement"])
def test_claude_native_observation_does_not_override_current_owner_binding(
    tmp_path, monkeypatch, change
):
    from tests.native import cycle_controller as controller

    owner = SimpleNamespace(process=SimpleNamespace(pid=123))
    native = SimpleNamespace(
        harness="claude", session_id="selected", owner=owner, launch_directory=tmp_path
    )
    data = {
        "harness": "claude",
        "claude": {"session_id": "wrong" if change == "sid" else "selected"},
    }
    case = object.__new__(Cycle)
    case.target, case.report = object(), {}
    monkeypatch.setattr(controller, "read_registration", lambda target: data)
    case.view = SimpleNamespace(pid=100, birth=1.0)
    calls = []

    def current(*args, **kwargs):
        calls.append(True)
        if change == "sid":
            return SimpleNamespace(**{**vars(native), "session_id": "wrong"})
        if change == "owner" or (change == "replacement" and len(calls) > 1):
            return SimpleNamespace(**{**vars(native), "owner": None})
        return native

    monkeypatch.setattr(controller, "current_session", current)
    monkeypatch.setattr(controller, "process_descends", lambda *args: change != "live")
    monkeypatch.setattr(controller.claude_context, "home", lambda value: tmp_path)
    monkeypatch.setattr(
        controller.claude_metadata, "observe", lambda *args: SimpleNamespace(status="idle")
    )
    assert case.receiving_idle(native) is False
    assert "claude_receiving_state" not in case.report


def test_claude_operator_empty_input_uses_retained_native_composer_and_actual_cursor():
    import json
    from pathlib import Path

    records = json.loads(
        (Path(__file__).parents[1] / "fixtures/claude/composer/observations.json").read_text()
    )["records"]
    record = next(row for row in records if row["visible"] and not row["expected"])
    case = object.__new__(Cycle)
    case.view = SimpleNamespace(
        renderer=SimpleNamespace(cursor=lambda: (record["cursor_x"], record["cursor_y"]))
    )
    assert case.claude_empty_input(record["text"])
    assert not case.claude_empty_input(record["text"].replace("❯\u00a0", "❯\u00a0draft"))
    case.view.renderer.cursor = lambda: (3, record["cursor_y"])
    assert not case.claude_empty_input(record["text"])


def test_failed_frame_facts_do_not_export_terminal_contents(tmp_path):
    import json

    secret = "FORBIDDEN_PRIVATE_TERMINAL_TEXT"
    case = object.__new__(Cycle)
    case.cwd, case.responses, case.report = tmp_path, set(), {}
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: secret,
        renderer=SimpleNamespace(capture=lambda: secret),
    )
    assert case.frame("claude", [], {}) == secret
    assert secret not in json.dumps(case.report)
    assert case.report["last_frame"]["known_labels"] == []


@pytest.mark.parametrize("empty", [False, True])
def test_codex_frame_rows_reuse_existing_stable_read_without_terminal_actions(tmp_path, empty):
    import hashlib
    import json
    from unittest.mock import Mock

    from tests.native.cycle_protocol import USERS

    home, cwd = tmp_path / "home", tmp_path / "work"
    token = "CONTROLLED_CODEX_API_CREDENTIAL"
    sid = "11111111-1111-4111-8111-111111111111"
    frame = (
        ""
        if empty
        else f"{cwd} {home} {sid} pid=123 {token}\n{USERS[0]}\n" + "\n".join(["x" * 200] * 45)
    )
    screen, pump = Mock(return_value=frame), Mock()
    case = object.__new__(Cycle)
    case.cwd, case.env = cwd, {"HOME": str(home), "CODEX_API_KEY": token}
    case.responses, case.report = set(), {"phases": [{"stage": "registered"}]}
    case.view = SimpleNamespace(
        pump=pump,
        output=b"",
        screen=screen,
        write=Mock(side_effect=AssertionError("evidence capture must not send a key")),
        renderer=SimpleNamespace(
            capture=Mock(side_effect=AssertionError("no additional renderer capture"))
        ),
    )
    actions, seen = [], {}
    assert case.frame("codex", actions, seen) == frame
    screen.assert_called_once_with()
    pump.assert_called_once_with()
    case.view.write.assert_not_called()
    case.view.renderer.capture.assert_not_called()
    assert not actions and not seen
    last = case.report["last_frame"]
    assert last["sha256"] == hashlib.sha256(frame.encode()).hexdigest()
    if empty:
        assert last["rows"] == []
    else:
        assert len(last["rows"]) == 40 and all(len(row) <= 120 for row in last["rows"])
        assert last["rows"][0] == (
            "[fixture project] [fixture home] [fixture session] PID [fixture] [fixture credential]"
        )
        assert last["rows"][1:3] == USERS[0].splitlines()
        encoded = json.dumps(last["rows"])
        assert all(value not in encoded for value in (str(cwd), str(home), sid, token, "pid=123"))


@pytest.fixture
def codex_multiline_composer():
    from unittest.mock import Mock

    from tests.native.cycle_protocol import USERS

    first, second = USERS[0].split("\n")
    rows = [""] * 40
    rows[35:37] = ["› " + first, "  " + second]
    rows[38:40] = ["  fixture model", "  fixture status"]
    case = object.__new__(Cycle)
    case.report = {}
    case.view = SimpleNamespace(
        # Synthetic end coordinate from the fixed text's display columns,
        # not an assertion that the interrupted Native run recorded a cursor.
        renderer=SimpleNamespace(cursor=Mock(return_value=(14, 36))),
        screen=Mock(side_effect=AssertionError("no extra screen read")),
        write=Mock(),
    )
    return case, rows, USERS[0]


def test_codex_multiline_observed_padding_needs_exact_active_composer(codex_multiline_composer):
    case, rows, value = codex_multiline_composer
    frame = "\n".join(rows)
    assert value not in frame
    assert case.codex_multiline_input(frame, value)
    case.view.renderer.cursor.assert_called_once_with()
    case.view.screen.assert_not_called()
    case.view.write.assert_not_called()
    assert case.report["codex_multiline_input"] == {
        "cursor_known": True,
        "cursor_x": 14,
        "cursor_y": 36,
        "rows_match": True,
        "boundaries_match": True,
        "cursor_at_end": True,
        "exact_match": True,
    }


@pytest.mark.parametrize(
    "change",
    [
        "cursor-row",
        "cursor-end",
        "cursor-unknown",
        "cursor-unavailable",
        "cursor-malformed",
        "history-only",
        "reversed",
        "missing",
        "duplicated",
        "unicode",
        "prompt",
        "continuation",
        "upper-boundary",
        "lower-boundary",
        "empty",
        "geometry",
        "foreign-value",
    ],
)
def test_codex_multiline_refuses_noncurrent_or_changed_input(codex_multiline_composer, change):
    case, rows, value = codex_multiline_composer
    if change == "cursor-row":
        case.view.renderer.cursor.return_value = (14, 35)
    elif change == "cursor-end":
        case.view.renderer.cursor.return_value = (13, 36)
    elif change == "cursor-unknown":
        case.view.renderer.cursor.side_effect = ValueError("unknown cursor")
    elif change == "cursor-unavailable":
        case.view.renderer = SimpleNamespace()
    elif change == "cursor-malformed":
        case.view.renderer.cursor.return_value = (True, 36)
    elif change == "history-only":
        rows[5:7], rows[35:37] = rows[35:37], ["› ", ""]
        case.view.renderer.cursor.return_value = (2, 35)
    elif change == "reversed":
        first, second = value.split("\n")
        rows[35:37] = ["› " + second, "  " + first]
    elif change == "missing":
        rows[36] = "  "
    elif change == "duplicated":
        rows[35] += value.split("\n")[0]
    elif change == "unicode":
        rows[36] = rows[36].replace("λ", "l")
    elif change == "prompt":
        rows[35] = "> " + value.split("\n")[0]
    elif change == "continuation":
        rows[36] = rows[36][1:]
    elif change == "upper-boundary":
        rows[34] = "earlier conversation"
    elif change == "lower-boundary":
        rows[37] = "not a composer boundary"
    elif change == "empty":
        rows = []
    elif change == "geometry":
        rows = rows[:-1]
    elif change == "foreign-value":
        value += "changed"
    assert not case.codex_multiline_input("\n".join(rows), value)
    case.view.screen.assert_not_called()
    case.view.write.assert_not_called()
    assert not case.report["codex_multiline_input"]["exact_match"]


@pytest.mark.parametrize("ready", [False, True])
def test_actual_enter_preserves_original_multiline_paste_and_gates_one_enter(
    codex_multiline_composer, ready
):
    case, rows, value = codex_multiline_composer
    pasted = b"\x1b[200~" + value.encode() + b"\x1b[201~"

    class NotReady(Exception):
        pass

    def wait(name, actions, seen, predicate):
        assert name == "codex" and actions == [] and seen == {}
        assert case.view.write.call_args_list == [((pasted,),)]
        assert not predicate("")
        assert case.view.write.call_args_list == [((pasted,),)]
        if not ready:
            raise NotReady
        assert predicate("\n".join(rows))

    case.wait = wait
    if ready:
        case.enter("codex", [], {}, value)
        assert case.view.write.call_args_list == [((pasted,),), ((b"\r",),)]
    else:
        with pytest.raises(NotReady):
            case.enter("codex", [], {}, value)
        case.view.write.assert_called_once_with(pasted)
    case.view.screen.assert_not_called()


@pytest.mark.parametrize(
    ("name", "value", "paste"),
    [("codex", "one line", True), ("codex", "/quit", False), ("pi", "two\nlines", True)],
)
def test_other_enter_echo_predicates_remain_literal(name, value, paste):
    from unittest.mock import Mock

    case = object.__new__(Cycle)
    case.report, case.env = {}, {}
    case.view = SimpleNamespace(screen=Mock(return_value=value), write=Mock())
    case.codex_multiline_input = Mock(side_effect=AssertionError("wrong predicate"))
    case.wait = lambda name, actions, seen, predicate: predicate(value)
    case.enter(name, [], {}, value, paste=paste)
    raw = b"\x1b[200~" + value.encode() + b"\x1b[201~" if paste else value.encode()
    assert case.view.write.call_args_list == [((raw,),), ((b"\r",),)]
    case.codex_multiline_input.assert_not_called()


def test_startup_observation_retains_only_bounded_public_menu_region():
    from tests.native.cycle_controller import mcp_region

    private = "FORBIDDEN_PRIVATE_TRANSCRIPT"
    public = [
        "  New MCP server found in this project: git-harness",
        "",
        "  ❯ Use this MCP server",
        "    Use this and all future MCP servers in this project",
        "    Continue without using this MCP server",
        "",
        "  Enter to confirm · Esc to cancel",
    ]
    assert mcp_region(private + "\n" + "\n".join(public) + "\n" + private) == public
    assert mcp_region("\n".join(public).replace("git-harness", "unknown-server")) == []
    assert mcp_region("\n".join(public[:-1])) == public[:-2]
    assert len(mcp_region("\n".join(public[:-1] + ["public menu row"] * 30))) == 16


def test_startup_observation_launches_only_claude_without_cycle_user_input(tmp_path, monkeypatch):
    import json

    from git_harness.harnesses.claude.configuration import ENTRY
    from tests.native import cycle_controller as controller

    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: pytest.fail("Native process"))
    case = object.__new__(Cycle)
    case.cwd, case.env, case.target = tmp_path, {}, object()
    case.report, case.server = {}, SimpleNamespace(requests=[])
    monkeypatch.setattr(controller, "seed_source", lambda *args: None)
    observed = []

    class BeforeNative(Exception):
        pass

    def launch(argv, environment, cwd):
        # Full real configuration must be present before the diagnostic's TUI.
        servers = json.loads((cwd / ".mcp.json").read_text())["mcpServers"]
        assert "git-harness" not in servers
        from git_harness.mcp_configuration import owns

        server = servers["git-harness-tools"]
        assert owns([server["command"], *server["args"]])
        assert Path(server["args"][-1]).is_relative_to(cwd)
        hooks = json.loads((cwd / ".claude/settings.json").read_text())["hooks"]
        for event in ("SessionStart", "SessionEnd"):
            assert shlex.split(hooks[event][-1]["hooks"][0]["command"])[-4:] == [
                "-I",
                "-B",
                "-m",
                ENTRY,
            ]
        observed.append(argv)
        raise BeforeNative

    monkeypatch.setattr(controller, "View", launch)
    with pytest.raises(BeforeNative):
        case.observe_claude_startup()
    assert len(observed) == 1
    assert observed[0][-2:] == ["--harness", "claude"]
    assert case.report["startup_actions"] == []
    assert "zero Main; no cycle" in case.report["scope"]


@pytest.mark.parametrize("name", ["opencode", "antigravity"])
def test_controlled_startup_view_is_bounded_and_redacts_fixture_credentials(tmp_path, name):
    import json

    token = "PRIVATE_FIXTURE_TOKEN"
    frame = "public startup error " + token + "\n" + "\n".join(["x" * 200] * 45)
    case = object.__new__(Cycle)
    case.cwd, case.responses = tmp_path, set()
    case.env = {"ANTIGRAVITY_CSRF_TOKEN": token}
    case.report = {"phases": [{"stage": "starting"}]}
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: frame,
        renderer=SimpleNamespace(capture=lambda: frame),
    )
    assert case.frame(name, [], {}) == frame
    public = case.report[name + "_startup_view"]
    assert token not in json.dumps(case.report)
    assert len(public) == 40 and all(len(row) <= 120 for row in public)
    assert public[0] == "public startup error [fixture credential]"
    case.report["phases"][-1]["stage"] = "registered"
    del case.report[name + "_startup_view"]
    case.frame(name, [], {})
    assert name + "_startup_view" not in case.report


@pytest.mark.parametrize("with_observer", [False, True])
def test_opencode_startup_observation_reuses_readonly_fixture_without_other_tui(
    tmp_path, monkeypatch, with_observer
):
    from pathlib import Path

    from tests.native import cycle_controller as controller

    case = object.__new__(Cycle)
    case.cwd, case.env, case.target = tmp_path / "work", {}, object()
    case.cwd.mkdir(exist_ok=True)
    case.workspace = SimpleNamespace(root=tmp_path)
    case.report, case.server = {}, SimpleNamespace(requests=[])
    monkeypatch.setattr(controller, "seed_source", lambda *args: None)
    observed = []

    class BeforeNative(Exception):
        pass

    def launch(argv, environment, cwd):
        observed.append(argv)
        raise BeforeNative

    monkeypatch.setattr(controller, "View", launch)
    with pytest.raises(BeforeNative):
        case.observe_opencode_startup(with_observer=with_observer)
    assert len(observed) == 1 and observed[0][-2:] == ["--harness", "opencode"]
    assert "zero Main; no cycle" in case.report["scope"]
    source = Path(controller.__file__).with_name("opencode") / "cases_fixture.ts"
    observer = case.cwd / ".opencode/plugins/aaa-launch-cases/tui.ts"
    assert case.report["opencode_observer_installed"] is with_observer
    if with_observer:
        assert observer.read_bytes() == source.read_bytes()
        assert case.env["TASK013_EVIDENCE"] == str(tmp_path / "opencode-observation")
    else:
        assert not observer.exists()
        assert "TASK013_EVIDENCE" not in case.env


@pytest.mark.parametrize("current", [False, True])
@pytest.mark.parametrize("numbered", [False, True])
def test_cycle_trust_headers_preserve_selection_confirmation_and_no_replay(
    tmp_path, current, numbered
):
    header = "Trust this folder?" if current else "Accessing workspace:"
    no = "1. No, exit" if current and numbered else "2. No, exit" if numbered else "No, exit"
    yes = (
        "2. Yes, I trust this folder"
        if current and numbered
        else "1. Yes, I trust this folder"
        if numbered
        else "Yes, I trust this folder"
    )
    declined = f"{header}\n{tmp_path}\n❯ {no}\n  {yes}"
    selected = f"{header}\n{tmp_path}\n  {no}\n❯ {yes}"
    arrow = b"\x1b[B" if current else b"\x1b[A"
    assert claude_consent(declined, [], tmp_path) == ("trust-select", arrow)
    assert claude_consent(declined, ["trust-select"], tmp_path) is None
    assert claude_consent(selected, ["trust-select"], tmp_path) == ("trust", b"\r")
    assert claude_consent(selected, ["trust-select", "trust"], tmp_path) is None
    with pytest.raises(AssertionError):
        claude_consent(selected.replace(str(tmp_path), "/unrelated"), [], tmp_path)


@pytest.mark.parametrize("header", ["Trust this folder?", "Accessing workspace:"])
def test_cycle_trust_modal_stays_closed_after_consumed_action(tmp_path, header):
    frame = [f"{header}\n{tmp_path}\n❯ No, exit\n  Yes, I trust this folder"]
    writes, actions = [], []
    case = object.__new__(Cycle)
    case.cwd, case.env, case.responses, case.report = tmp_path, {}, set(), {}
    case.view = SimpleNamespace(
        pump=lambda: None, output=b"", screen=lambda: frame[0], write=writes.append
    )
    assert case.frame("claude", actions, {}) == ""
    expected = b"\x1b[B" if header.startswith("Trust") else b"\x1b[A"
    assert writes == [expected] and actions == ["trust-select"]
    assert case.frame("claude", actions, {}) == ""
    assert writes == [expected]
    frame[0] = f"{header}\n{tmp_path}\n  No, exit\n❯ Yes, I trust this folder"
    assert case.frame("claude", actions, {}) == ""
    assert writes == [expected, b"\r"] and actions == ["trust-select", "trust"]
    assert case.frame("claude", actions, {}) == "" and writes == [expected, b"\r"]
    assert "".join(header.split()) in case.report["last_frame"]["known_labels"]


@pytest.mark.parametrize(
    "frame",
    [
        "Unknown folder approval\n❯ Yes, I trust this folder",
        "Trust this folder?\n❯ No, exit",
    ],
)
def test_cycle_unknown_or_incomplete_workspace_consent_receives_no_key(tmp_path, frame):
    assert claude_consent(frame, [], tmp_path) is None


@pytest.fixture
def returned_cycle_union(workspace, fake_clock):
    """Real Core import→new source→return; earlier clocks change display order."""
    import json

    from git_harness.harnesses.base import Capability, ReadHistoryRequest, Unsupported
    from git_harness.history import (
        EventKind,
        HistoryStore,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SyncRequest,
        synchronize,
    )
    from git_harness.history_origins import import_metadata
    from git_harness.session import NativeSession, Target, atomic_json, read_registration
    from tests.native.cycle_controller import pairs
    from tests.support.history_harness import HistoryHarness

    a = HistoryHarness("codex", workspace.root / "native")
    b = HistoryHarness("claude", workspace.root / "native")
    adapters = {a.name: a, b.name: b}
    for adapter in adapters.values():
        adapter.discover = lambda _: Unsupported(Capability.DISCOVER, "file-only source")

    def event(role, text, clock="2026-12-01T12:00:00Z"):
        return PortableEvent(
            "incoming",
            Provenance("fixture", "seed", 0),
            EventKind.MESSAGE,
            MessageContent(text),
            Role(role),
            clock,
        )

    a.create("initial", [event(role, text) for role, text in pairs(1)] + ["original_metadata"])
    target = Target(workspace.work / "agent.json", workspace.work)
    atomic_json(
        target.path,
        {"agent_id": "cycle-union", "harness": a.name, a.name: {"session_id": "initial"}},
    )
    store = HistoryStore(target, clock=fake_clock.now)
    to_b = synchronize(store, adapters, workspace.environment, SyncRequest(5, harness=b.name))
    for role, text in pairs(4)[4:]:
        b.append(to_b.target_session_id, event(role, text))
    returned = synchronize(store, adapters, workspace.environment, SyncRequest(5, harness=a.name))
    sid = returned.target_session_id
    assert sid != "initial" and len(a.writes) == len(b.writes) == 1
    native = NativeSession(a.name, sid, workspace.work)
    prior = store.snapshot().events
    identity = import_metadata(read_registration(target)[a.name])["imports"][sid]
    before_losses = json.loads(store.index_path.read_text())
    for role, text in pairs(5)[-2:]:
        a.append(sid, event(role, text, "2025-12-01T12:00:00Z"))
    data = a.data(sid)
    data["records"].append({"omitted": "new_metadata"})
    a.save(sid, data)
    readback = a.read_history(ReadHistoryRequest(native, 5))
    synchronize(
        store, adapters, workspace.environment, SyncRequest(5, harness=a.name, session_id=sid)
    )
    after = store.snapshot().events
    assert len(after) == len(prior) + 2 and after[: len(prior)] != prior
    assert [(e.role, e.content.text) for e in after[:2]] == pairs(5)[-2:]
    repeated = synchronize(
        store, adapters, workspace.environment, SyncRequest(5, harness=a.name, session_id=sid)
    )
    assert repeated.changed is False and len(a.writes) == len(b.writes) == 1
    return SimpleNamespace(
        prior=prior,
        after=after,
        readback=readback.events,
        native=native,
        identity=identity,
        before_losses=before_losses,
        after_losses=json.loads(store.index_path.read_text()),
        store=store,
        target=target,
        read_result=readback,
    )


def test_actual_core_return_union_retains_events_and_accounts_for_loss_growth(returned_cycle_union):
    from tests.native.cycle_controller import verify_common_losses

    value = returned_cycle_union
    case = object.__new__(Cycle)
    case.out = value.store.root.parent / "private-evidence"
    case.out.mkdir()
    case.store, case.target = value.store, value.target
    new = case.verify_saved_union(
        5,
        value.prior,
        value.store.snapshot(),
        value.read_result,
        value.native,
        value.identity,
        value.before_losses,
    )
    assert not tuple(case.out.iterdir())
    assert value.after[:2] == new and len(value.prior) == 10
    verify_common_losses(value.before_losses, value.after_losses, value.native)


@pytest.mark.parametrize(
    "damage", ["missing", "mutation", "duplicate", "order", "copied_payload", "provenance"]
)
def test_cycle_union_refuses_changed_identity_or_order(returned_cycle_union, damage):
    from dataclasses import replace

    from git_harness.history import MessageContent
    from tests.native.cycle_controller import verify_common_events

    value = returned_cycle_union
    after, readback = value.after, value.readback
    if damage == "missing":
        after = after[:-1]
    elif damage == "mutation":
        after = (*after[:-1], replace(after[-1], content=MessageContent("mutated")))
    elif damage == "duplicate":
        after = (*after, after[-1])
    elif damage == "order":
        after = tuple(reversed(after))
    elif damage == "copied_payload":
        readback = (replace(readback[0], content=MessageContent("mutated copy")), *readback[1:])
    else:
        event = readback[-1]
        readback = (
            *readback[:-1],
            replace(event, provenance=replace(event.provenance, session_id="foreign")),
        )
    with pytest.raises(AssertionError):
        verify_common_events(value.prior, after, readback, value.native, value.identity, 5)


@pytest.mark.parametrize(
    "damage", ["other_source", "aggregate", "projection", "decrease", "foreign_source"]
)
def test_cycle_loss_guard_preserves_authoritative_rows(returned_cycle_union, damage):
    import copy

    from git_harness.history import SourceIdentity
    from tests.native.cycle_controller import verify_common_losses

    value = returned_cycle_union
    after = copy.deepcopy(value.after_losses)
    key = SourceIdentity(value.native.harness, value.native.session_id).key
    if damage == "other_source":
        other = next(k for k in value.before_losses["sessions"] if k != key)
        after["sessions"][other]["source_losses"] = []
    elif damage == "aggregate":
        after["losses"] = []
    elif damage == "projection":
        after["sessions"][key]["projection_losses"] = [{"reason": "invented", "count": 1}]
    elif damage == "decrease":
        before = copy.deepcopy(value.before_losses)
        before["sessions"][key] = copy.deepcopy(after["sessions"][key])
        before["sessions"][key]["source_losses"][0]["count"] += 1
        value = SimpleNamespace(**{**vars(value), "before_losses": before})
    else:
        after["sessions"]["foreign"] = copy.deepcopy(after["sessions"][key])
    with pytest.raises(AssertionError):
        verify_common_losses(value.before_losses, after, value.native)


def test_failed_cycle_guard_retains_same_computed_inputs_privately(
    returned_cycle_union, monkeypatch
):
    import json
    import stat

    from tests.native import cycle_controller
    from tests.native.test_cross_harness_cycle import record_cycle_failure

    value = returned_cycle_union
    case = object.__new__(Cycle)
    case.out = value.store.root.parent / "failure-evidence"
    case.out.mkdir()
    case.store, case.target = value.store, value.target
    after = SimpleNamespace(events=value.after[:-1])
    with pytest.raises(AssertionError, match="common event identity changed"):
        case.verify_saved_union(
            5,
            value.prior,
            after,
            value.read_result,
            value.native,
            value.identity,
            value.before_losses,
        )
    for name, events in (("canonical", after.events), ("native", value.readback)):
        path = case.out / f"{name}-5.private.json"
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert json.loads(path.read_text()) == [
            cycle_controller.event_record(event) for event in events
        ]
        assert not (case.out / f"{name}-5.json").exists()
    report = {}
    record_cycle_failure(case.out, report, {"result": "failed", "phases": []})
    assert "events" not in json.dumps(report)

    def observer_error(*args, **kwargs):
        raise OSError("private observer failed")

    monkeypatch.setattr(cycle_controller.os, "open", observer_error)
    with pytest.raises(AssertionError, match="common event identity changed"):
        case.verify_saved_union(
            5,
            value.prior,
            after,
            value.read_result,
            value.native,
            value.identity,
            value.before_losses,
        )


def test_cycle_private_atomic_bound_and_observer_failure_preserve_original(tmp_path, monkeypatch):
    from tests.native import cycle_controller

    case = Cycle.__new__(Cycle)
    case.out, case.report = tmp_path, {"stage": "completion-wait"}
    case.capture_report()
    path = tmp_path / "controller.json"
    before = path.read_bytes()
    assert path.stat().st_mode & 0o777 == 0o600
    case.report["private"] = "X" * cycle_controller.DIAGNOSTIC_LIMIT
    with pytest.raises(ValueError, match="bounded private cycle report exceeded"):
        case.capture_report()
    assert path.read_bytes() == before
    case.report = {"stage": "completion-wait"}
    primary = RuntimeError("original objective failure")

    def unavailable(*args):
        raise OSError("private observer unavailable")

    monkeypatch.setattr(cycle_controller, "atomic_json", unavailable)
    with pytest.raises(RuntimeError) as caught:
        try:
            raise primary
        finally:
            case.progress("normal-close")
    assert caught.value is primary and path.read_bytes() == before


@pytest.mark.parametrize(
    "mode",
    [
        "success",
        "observed",
        "success-copy-error",
        "primary",
        "primary-copy-error",
        "primary-malformed",
    ],
)
def test_actual_cycle_capsule_finally_copy_and_projection_preserve_primary(tmp_path, mode):
    import ast
    import copy
    import json
    import shutil
    import sys
    import tempfile
    from contextlib import suppress

    from tests.native import test_cross_harness_cycle as capsule

    tree = ast.parse(Path(capsule.__file__).read_text())
    wrapper = copy.deepcopy(
        next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Try)
            and any(
                isinstance(item, ast.Constant) and item.value == "workspace-teardown"
                for statement in node.finalbody
                for item in ast.walk(statement)
            )
        )
    )
    wrapper.body = ast.parse("operation()").body
    program = compile(
        ast.fix_missing_locations(ast.Module(body=[wrapper], type_ignores=[])),
        capsule.__file__,
        "exec",
    )
    primary, copy_error = RuntimeError("original objective"), OSError("copy unavailable")
    out = tmp_path / "out"
    out.mkdir()
    with tempfile.TemporaryDirectory(dir=tmp_path) as temporary:
        private = Path(temporary)
        evidence = private / "controlled"
        evidence.mkdir()
        case = Cycle.__new__(Cycle)
        case.out = evidence
        case.report = {"stage": "completion-wait", "private": "SECRET", "phases": []}
        case.capture_report()
        if mode == "primary-malformed":
            (evidence / "controller.json").write_text("invalid SECRET JSON")
        report = {
            "result": "observed"
            if mode == "observed"
            else "passed"
            if mode.startswith("success")
            else "incomplete"
        }

        def operation():
            if not (mode.startswith("success") or mode == "observed"):
                raise primary

        def retain(source, destination):
            if mode.endswith("copy-error"):
                raise copy_error
            return shutil.copytree(source, destination)

        phases = []
        namespace = dict(
            operation=operation,
            sys=sys,
            suppress=suppress,
            checkpoint=phases.append,
            evidence=evidence,
            out=out,
            shutil=SimpleNamespace(copytree=retain),
            report=report,
            current_runtime=lambda: {"unchanged": True},
            before={"unchanged": True},
            json=json,
            record_cycle_failure=capsule.record_cycle_failure,
        )
        if mode in {"success", "observed"}:
            exec(program, namespace)
            assert report["result"] == ("observed" if mode == "observed" else "passed")
            assert report["runtime_unchanged"] is True and "failure_facts" not in report
        else:
            expected = copy_error if mode == "success-copy-error" else primary
            with pytest.raises(type(expected)) as caught:
                exec(program, namespace)
            assert caught.value is expected
            assert report["result"] != "passed"
        if mode == "primary":
            assert report["failure_facts"]["stage"] == "completion-wait"
            assert phases == ["workspace-teardown", "completion-wait"]
        if mode.endswith("copy-error"):
            assert not (out / "observations").exists()
        else:
            assert (out / "observations/controller.json").is_file()
        assert "SECRET" not in (out / "report.json").read_text()
    assert not private.exists()


def test_mcp_codex_core_verbose_preserves_same_cli_conflict(
    tmp_path, workspace, monkeypatch, capsys
):
    import ast
    import importlib

    from git_harness.cli import build_parser, main
    from git_harness.errors import ExitCode, GitHarnessError
    from tests.native import mcp_switch

    calls = []
    case = SimpleNamespace(
        cwd=workspace.work, pane=SimpleNamespace(start=lambda *args: calls.append(args))
    )
    tree = ast.parse(Path(mcp_switch.__file__).read_text())
    run = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "run")
    launch = next(
        n
        for n in ast.walk(run)
        if isinstance(n, ast.Expr)
        and isinstance(n.value, ast.Call)
        and ast.unparse(n.value.func) == "self.pane.start"
    )
    exec(
        compile(ast.Module(body=[launch], type_ignores=[]), mcp_switch.__file__, "exec"),
        {"self": case, "sys": __import__("sys"), "client": "codex"},
    )
    ((argv, cwd),) = calls
    assert cwd == workspace.work
    command = importlib.import_module("git_harness.commands.run")
    monkeypatch.chdir(workspace.work)
    for key, value in workspace.environment.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(command, "confirm_running", lambda *args, **kwargs: True)
    monkeypatch.setattr(
        command,
        "configure_selected",
        lambda *args, **kwargs: SimpleNamespace(setup_actions=(), warnings=()),
    )
    observed = []
    conflict = GitHarnessError("owner_changed", "controlled conflict", ExitCode.CONFLICT)

    def refused(target, store, adapters, environment, selected, timeout, **kwargs):
        observed.append((target.path, selected))
        raise conflict

    monkeypatch.setattr(command, "interactive", refused)
    plain = [value for value in argv[5:] if value != "--verbose"]
    assert main(plain) == 6
    ordinary = capsys.readouterr().err
    assert "owner_changed" not in ordinary
    assert main([plain[0], "--verbose", *plain[1:]]) == 6
    verbose = capsys.readouterr().err
    assert "owner_changed: controlled conflict" in verbose
    assert len(observed) == 2 and observed[0] == observed[1]
    assert observed[0][1] == "codex" and not observed[0][0].exists()
    assert build_parser().parse_args(argv[5:]).verbose is True


def test_premature_stream_is_selected_once_and_hashes_the_retained_bytes(tmp_path):
    import hashlib

    case = ended_cycle(tmp_path, output=b"final screen")
    samples = []

    class AttachedClient:
        @property
        def output(self):
            samples.append(True)
            return bytearray(b"PRIVATE_STREAM" if len(samples) == 1 else b"DIFFERENT_STREAM")

    case.view.client = AttachedClient()
    with pytest.raises(AssertionError, match="Core/native exited before required evidence"):
        case.wait("codex", [], {}, lambda _: False)
    raw = (case.out / "premature-core.private.txt").read_bytes()
    assert raw == b"PRIVATE_STREAM" and samples == [True]
    assert case.report["premature_output_sha256"] == hashlib.sha256(raw).hexdigest()
