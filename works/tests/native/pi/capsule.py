"""Current-package port of accepted Pi oracles; no historical product or pass fixture."""

import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

import git_harness
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.invocation import installed_invocation
from tests.support.native_isolation import (
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_isolation,
)
from tests.support.offline_provider import Handler, Step, offline_provider
from tests.support.provisioning import verify_client, verify_node
from tests.support.workspace import Workspace

SUPPORT = Path(__file__).resolve().parent
ROOT = SUPPORT.parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def conversation(body):
    assert isinstance(body, dict) and body.get("model") == "test" and body.get("stream") is True
    assert isinstance(body.get("messages"), list)
    result = []
    for message in body["messages"]:
        assert isinstance(message, dict)
        role = message.get("role")
        if role == "system":
            continue
        assert role in {"user", "assistant"}
        content = message.get("content")
        if isinstance(content, list):
            assert content and all(
                isinstance(part, dict)
                and part.get("type") == "text"
                and isinstance(part.get("text"), str)
                for part in content
            )
            content = "".join(part["text"] for part in content)
        assert isinstance(content, str)
        result.append((role, content))
    return result


def verify_main(body, sequence):
    expected = [
        ("user", "TASK014_INSTALLED_SEED 世界\nsecond line"),
        ("assistant", "TASK014_INSTALLED_REPLY_1"),
        ("user", "/gh-literal TASK014_INSTALLED_FOLLOWUP"),
        ("assistant", "TASK014_INSTALLED_REPLY_2"),
        ("user", "TASK014_RESTORED_NEW_TURN"),
    ]
    assert sequence in {1, 2, 3}
    assert conversation(body) == expected[: 2 * sequence - 1], (
        "unexpected ordered MAIN conversation"
    )


def current_runtime():
    package = Path(git_harness.__file__).resolve()
    files = {
        str(p.relative_to(package.parent)): digest(p)
        for p in sorted(package.parent.rglob("*"))
        if p.suffix in {".py", ".ts"}
    }
    assert {"__init__.py", "cli.py", "session.py", "runtime.py"} <= files.keys()
    return {"package": str(package), "files": files}


def managed_layout(workspace, record, entry, node):
    """Use the actual provisioned package tree beneath the supported private wrapper."""
    prefix = Path(record["lock_file"]).parent.resolve()
    assert entry.is_relative_to(prefix / "node_modules")
    agent = Path(workspace.environment["PI_CODING_AGENT_DIR"])
    release = agent / "install/releases" / record["version"]
    release.mkdir(parents=True)
    shutil.copytree(prefix / "node_modules", release / "node_modules", symlinks=True)
    selected = release / entry.relative_to(prefix)
    assert digest(selected) == record["sha256"]
    wrapper = agent / "bin/pi"
    wrapper.parent.mkdir()
    wrapper.write_bytes((ROOT / "tests/fixtures/pi-managed-launcher.sh").read_bytes())
    wrapper.chmod(0o700)
    (agent / "install/current-version").write_text(record["version"] + "\n")
    managed_node = Path(workspace.environment["XDG_DATA_HOME"]) / "pi-node/current/bin/node"
    managed_node.parent.mkdir(parents=True)
    managed_node.symlink_to(node)
    (workspace.bin / "pi").symlink_to(wrapper)
    return selected


def exercise(request, monkeypatch, out, workspace_root):
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), "Pi native acceptance requires private Linux ARM Docker or macOS before client lookup"
    out.mkdir()
    report = {"scope": "current runtime; two sequential TUIs/3fixedMAIN/zeroAUX/one3600timer"}
    workspace = provider = None
    try:
        enable_loopback()
        report["isolation"] = verify_isolation()
        manifest_path = request.config.getoption("--native-manifest")
        assert request.config.getoption("--native-client") == "pi" and manifest_path
        manifest = json.loads(manifest_path.read_text())
        assert manifest["schema_version"] == 1
        record = manifest["clients"]["pi"]
        verify_client(record)
        node = Path(manifest["node"]["directory"]) / "bin/node"
        entry = Path(record["executable"]).resolve()
        assert manifest["node"]["version"] == "22.19.0"
        verify_node(manifest["node"], sys.platform, platform.machine())
        assert record["architecture"] == (platform.machine() if mac else "aarch64")
        addon = record.get("optional_darwin_addon" if mac else "optional_arm_addon")
        if addon is not None:
            assert digest(Path(addon["path"])) == addon["sha256"]
            assert addon["mach_o_cpu" if mac else "elf_machine"] == (
                {"arm64": 0x0100000C, "x86_64": 0x01000007}[platform.machine()] if mac else 183
            )
        workspace = Workspace(workspace_root.resolve())
        env = workspace.environment
        custom_profile = workspace.root / "custom-native-pi"
        custom_profile.mkdir()
        env["PI_CODING_AGENT_DIR"] = str(custom_profile)
        entry = managed_layout(workspace, record, entry, node)
        env.update(
            PATH=f"{workspace.bin}:{node.parent}:/usr/local/bin:/usr/bin:/bin",
            PI_OFFLINE="1",
            PI_SKIP_VERSION_CHECK="1",
            TERM="xterm-256color",
            GIT_HARNESS_DIR="selected",
            GIT_HARNESS_FILE="agent.json",
        )
        profile = Path(env["PI_CODING_AGENT_DIR"])
        settings = profile / "settings.json"
        settings.write_text(
            json.dumps(
                {
                    "defaultProvider": "fixture",
                    "defaultModel": "test",
                    "unrelatedFixtureSetting": "preserved",
                }
            )
        )
        configure = ConfigureRequest(
            workspace.work, workspace.work, env, installed_invocation(module="git_harness")
        )
        from dataclasses import replace

        HARNESSES["pi"].configure(replace(configure, dry_run=True))
        assert not (workspace.work / ".pi").exists()
        HARNESSES["pi"].configure(configure)
        extension = workspace.work / ".pi/extensions/git-harness.ts"
        before = extension.read_bytes(), extension.stat().st_mtime_ns
        HARNESSES["pi"].configure(configure)
        assert before == (extension.read_bytes(), extension.stat().st_mtime_ns)
        assert json.loads(settings.read_text())["unrelatedFixtureSetting"] == "preserved"
        report["extension_sha256"] = digest(extension)
        report["invocation"] = installed_invocation(module="git_harness")

        runtime = current_runtime()
        runtime_file = out / "runtime.json"
        runtime_file.write_text(json.dumps(runtime["files"], indent=2))
        env.update(
            GIT_HARNESS_PI_PACKAGE=runtime["package"],
            GIT_HARNESS_PI_RUNTIME=str(runtime_file),
            GIT_HARNESS_PI_EVIDENCE=str(out),
        )
        report["current_runtime"] = runtime
        original_chat = Handler._chat

        def fixed_chat(handler, request, step, sequence):
            try:
                assert handler.path == "/v1/chat/completions"
                verify_main(request, sequence)
            except (AssertionError, KeyError, TypeError) as error:
                handler.reject(400, "unexpected_MAIN_or_AUX")
                report["request_oracle_error"] = repr(error)
                return
            # Test provider transport gate only: no native extension instrumentation.
            (out / "provider-count").write_text(str(sequence))
            if sequence == 1:
                (out / "provider-held").write_text("first fixed MAIN request held")
                while not (out / "release-main-1").exists():
                    time.sleep(0.02)
                assert (out / "release-main-1").exists(), "fixed provider release deadline"
            return original_chat(handler, request, step, sequence)

        monkeypatch.setattr(Handler, "_chat", fixed_chat)
        with offline_provider(
            steps=tuple(Step(text=f"TASK014_INSTALLED_REPLY_{i}") for i in (1, 2, 3)),
            max_requests=3,
        ) as provider:
            model = {
                "providers": {
                    "fixture": {
                        "baseUrl": provider.url + "/v1",
                        "api": "openai-completions",
                        "apiKey": "local-dummy",
                        "models": [
                            {
                                "id": "test",
                                "name": "Synthetic fixed provider",
                                "reasoning": False,
                                "input": ["text", "image"],
                                "contextWindow": 64000,
                                "maxTokens": 4096,
                                "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0},
                            }
                        ],
                    }
                }
            }
            (profile / "models.json").write_text(json.dumps(model))
            try:
                result = run_audited_client(
                    [sys.executable, "-I", str(SUPPORT / "controller.py"), str(node), str(entry)],
                    environment=env,
                    cwd=workspace.work,
                )
                (out / "controller.stdout").write_bytes(result.stdout)
                (out / "controller.stderr").write_bytes(result.stderr)
                controller = json.loads((out / "controller.json").read_text())
                report["controller"] = controller
                assert result.returncode == 0
                assert controller["result"] == "passed" and not controller["forced_kill"]
                assert all(
                    controller[name]
                    for name in (
                        "managed_wrapper_first_run",
                        "managed_wrapper_resume",
                        "stable_id_new_native_process",
                        "native_sdk_context_edit",
                    )
                )
                assert len(controller["views"]) == 2 and all(
                    v["normal_exit"] for v in controller["views"]
                )
                assert len(provider.requests) == 3
                assert all(path == "/v1/chat/completions" for path, _ in provider.requests)
                for sequence, (_, body) in enumerate(provider.requests, 1):
                    verify_main(body, sequence)
                provider.assert_clean()
                # Actual provider requests above verify loopback I/O under confinement.
                verify_client(record)
                report.update(
                    result="passed",
                    provider_port=provider.server_port,
                    provider_requests=len(provider.requests),
                    auxiliary_requests=0,
                )
            finally:
                (out / "release-main-1").touch()
                (out / "provider-requests.json").write_text(
                    json.dumps(provider.requests, ensure_ascii=False, indent=2)
                )
                (out / "provider-rejections.json").write_text(
                    json.dumps(provider.rejections, indent=2)
                )
    except Exception as error:
        report.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
            error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
        )
        if isinstance(error, subprocess.TimeoutExpired):
            for name, value in (("stdout", error.stdout), ("stderr", error.stderr)):
                if isinstance(value, str):
                    value = value.encode()
                (out / ("timeout." + name)).write_bytes(value or b"")
        raise
    finally:
        try:
            if provider is not None:
                (out / "provider-requests.json").write_text(
                    json.dumps(provider.requests, ensure_ascii=False, indent=2)
                )
                (out / "provider-rejections.json").write_text(json.dumps(provider.rejections))
            if workspace is not None:
                shutil.copytree(workspace.work, out / "project-final", dirs_exist_ok=True)
                sessions = Path(workspace.environment["PI_CODING_AGENT_DIR"]) / "sessions"
                if sessions.exists():
                    shutil.copytree(sessions, out / "native-sessions-final", dirs_exist_ok=True)
        except Exception as error:
            report.update(result="failed", evidence_export_error=repr(error))
        record_failure(out, "pi", report)
        (out / "report.json").write_text(json.dumps(report, indent=2, default=str))
    return report
