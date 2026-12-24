"""ONE explicitly authorized Native-owned trust setup control; Linux Docker only.

No product configuration, guessed trust field, model turn, Channels message or
Native override flag. This is research, not a managed fresh/resume qualification.
"""

import json
import os
import sys
from pathlib import Path

PRODUCT = Path("/workspace/works")
sys.path.insert(0, str(PRODUCT))


def child(binary, cwd, output):
    import psutil

    from git_harness.harnesses.claude import metadata
    from git_harness.session import Target
    from tests.native.claude.channel_controller import Scenario, View, process_alive
    from tests.support.native_isolation import verify_isolation
    from tests.support.provisioning import verify_client

    assert sys.platform == "linux" and Path("/.dockerenv").is_file()
    verify_isolation()
    root = output.parent
    assert cwd == root / "work"
    assert Path(os.environ["HOME"]).is_relative_to(root)
    assert Path(os.environ["CLAUDE_CONFIG_DIR"]).is_relative_to(root)
    record = json.loads(Path("/opt/native/manifest.json").read_text())["clients"]["claude"]
    assert record["version"] == "2.1.358" and Path(record["executable"]).resolve() == binary
    verify_client(record)

    case = Scenario(output, str(binary))
    case.target = Target(cwd / "owned-recipient.json", cwd)
    assert not case.target.path.exists()
    assert not (cwd / ".mcp.json").exists() and not (cwd / ".claude/settings.json").exists()

    class ExistingFrameStop(View):
        def screen(self):
            frame = super().screen()
            previous = output / "screen-select-only-generated-workspace.txt"
            if (
                "trust" in getattr(case, "onboard_steps", set())
                and previous.is_file()
                and frame
                and frame == previous.read_text()
            ):
                raise RuntimeError("same trust state after one confirmation; STOP")
            return frame

    try:
        case.view = ExistingFrameStop([str(binary)], dict(os.environ), cwd)
        case.report["native_tuis"] = 1
        assert case.onboard(ordinary=True) is True
        assert "trust" in case.onboard_steps
        home = Path(os.environ["CLAUDE_CONFIG_DIR"])
        observed = None
        while observed is None:
            case.view.pump()
            assert case.view.status is None
            try:
                home_fd = metadata._directory(home)
                try:
                    sessions_fd = metadata._directory("sessions", parent=home_fd)
                    try:
                        raw, _ = metadata._read_snapshot(sessions_fd, f"{case.view.pid}.json")
                    finally:
                        os.close(sessions_fd)
                finally:
                    os.close(home_fd)
                sid = json.loads(raw)["sessionId"]
                observed = metadata.observe(home, case.view.pid, sid, cwd)
            except (OSError, ValueError, KeyError, metadata.MetadataUnknown):
                continue
        process = psutil.Process(case.view.pid)
        assert process.create_time() == case.view.birth
        assert Path(process.exe()).resolve() == binary
        assert process.cwd() == str(cwd) and process.uids().real == os.geteuid()
        assert observed.status == "idle"
        case.report.update(normal_ready=True, native_sid=sid, product_descriptor_created=False)
        case.action("type-native-exit", b"/exit")
        case.wait(lambda: "❯/exit" in "".join(case.view.screen().split()))
        case.action("submit-native-exit", b"\r")
        while case.view.status is None:
            case.view.pump()
        assert case.view.status == 0 and not process_alive(case.view.pid, case.view.birth)
        assert not case.target.path.exists()
        case.report.update(result="normal-control", native_exit=0, product_descriptor_created=False)
    except Exception as error:
        case.report.update(result="failed-control", error_type=type(error).__name__)
        raise
    finally:
        if case.view is not None:
            case.report["forced_cleanup"] = case.view.close()
        case.save()


def selected_decisions(root, cwd, folders):
    """Only the Native-created exact-project map; no auth/history contents copied."""
    findings = []
    for folder in set(folders):
        for path in folder.glob("*.json"):
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 2 * 1024**2:
                continue
            value = json.loads(path.read_text())
            pending = [(value, [])]
            while pending:
                current, keys = pending.pop()
                if not isinstance(current, dict) or len(keys) > 8:
                    continue
                for key, entry in current.items():
                    if key == str(cwd) and isinstance(entry, dict):
                        findings.append(
                            {
                                "file": str(path.relative_to(root)),
                                "map": [*keys, "<exact-selected-cwd>"],
                                "boolean_fields": {
                                    k: v for k, v in entry.items() if type(v) is bool
                                },
                            }
                        )
                    elif isinstance(entry, dict):
                        pending.append((entry, [*keys, key]))
    return findings


def parent(manifest, root):
    import platform

    import pytest

    from tests.native.claude import channel_fixture
    from tests.support.native_isolation import enable_loopback, run_audited_client, verify_isolation
    from tests.support.provisioning import verify_client, verify_node
    from tests.support.workspace import Workspace

    assert (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    )
    assert Path.cwd() == PRODUCT and not root.exists()
    enable_loopback()
    isolation = verify_isolation()
    record = json.loads(manifest.read_text())
    verify_node(record["node"], sys.platform, platform.machine())
    client = record["clients"]["claude"]
    assert client["version"] == "2.1.358"
    verify_client(client)
    root.mkdir(mode=0o700)
    workspace = Workspace(root)
    custom = root / "custom-native-claude"
    custom.mkdir(mode=0o700)
    output = root / "evidence"
    output.mkdir(mode=0o700)
    environment = workspace.environment
    environment.update(
        CLAUDE_CONFIG_DIR=str(custom),
        PATH=str(Path(sys.executable).parent)
        + ":"
        + record["node"]["directory"]
        + "/bin:/usr/local/bin:/usr/bin:/bin",
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        ANTHROPIC_API_KEY="local-dummy",
        DISABLE_AUTOUPDATER="1",
        CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
    )
    folders = (Path(environment["HOME"]), custom, custom.parent)
    assert selected_decisions(root, workspace.work, folders) == []
    with (
        pytest.MonkeyPatch.context() as patch,
        channel_fixture.startup(output, root, environment, patch, mac_confined=False) as server,
    ):
        result = run_audited_client(
            [
                sys.executable,
                "-I",
                "-B",
                str(Path(__file__).resolve()),
                "child",
                client["executable"],
                str(workspace.work),
                str(output),
            ],
            environment=environment,
            cwd=workspace.work,
            timeout=900,
        )
        (output / "control.stdout").write_bytes(result.stdout)
        (output / "control.stderr").write_bytes(result.stderr)
        assert server.counts["main"] == server.counts["title"] == 0
    decision = selected_decisions(root, workspace.work, folders)
    state = json.loads((output / "controller.json").read_text())
    summary = {
        "result": state["result"],
        "child_exit": result.returncode,
        "normal_ready": state.get("normal_ready", False),
        "native_exit": state.get("native_exit"),
        "forced_cleanup": state["forced_cleanup"],
        "native_sid_present": bool(state.get("native_sid")),
        "product_descriptor_created": (workspace.work / "owned-recipient.json").exists(),
        "native_produced_exact_project_structure": decision,
        "isolation": isolation,
        "model_turns": 0,
        "channel_messages": 0,
    }
    (root / "control-summary.json").write_text(json.dumps(summary))
    print(json.dumps(summary))
    assert result.returncode == 0 and not state["forced_cleanup"]
    assert state.get("normal_ready") and not summary["product_descriptor_created"]
    assert decision, (
        "normal Native readiness observed, but exact persisted project decision unverified"
    )
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "child":
        child(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        raise SystemExit(parent(Path(sys.argv[1]), Path(sys.argv[2])))
