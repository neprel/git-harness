"""Private Linux entry for the ONE reviewed installed/Core Pi objective."""

import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, "/workspace/works")
from git_harness import __version__
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.pi import native
from git_harness.invocation import installed_invocation
from tests.support.native_isolation import enable_loopback, run_audited_client, verify_isolation
from tests.support.offline_provider import Handler, Step, offline_provider
from tests.support.workspace import Workspace

OUT = Path("/evidence")
OUT.mkdir()
report = {
    "scope": "installed/Core two sequential TUIs, at most3 MAIN/zero AUX",
    "native_roots_bound": 2,
}
provider = None


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


try:
    assert __version__ == "1.0.0"
    enable_loopback()
    report["isolation"] = verify_isolation()
    manifest = json.loads(Path("/opt/native/manifest.json").read_text())
    record = manifest["clients"]["pi"]
    node = Path(manifest["node"]["directory"]) / "bin/node"
    entry = Path(record["executable"]).resolve()
    assert manifest["node"]["version"] == "22.19.0"
    assert record["version"] == "0.80.6" and record["architecture"] == "aarch64"
    native.client_files(node, entry)
    addon = record["optional_arm_addon"]
    assert digest(Path(addon["path"])) == addon["sha256"] and addon["elf_machine"] == 183
    workspace = Workspace(Path("/tmp/task014-installed"))
    env = workspace.environment
    (workspace.bin / "pi").symlink_to(entry)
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
    configure = ConfigureRequest(workspace.work, workspace.work, env, installed_invocation())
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
    report["invocation"] = installed_invocation()

    original_chat = Handler._chat

    def fixed_chat(handler, request, step, sequence):
        # Test provider transport gate only: no native extension instrumentation.
        (OUT / "provider-count").write_text(str(sequence))
        if sequence == 1:
            (OUT / "provider-held").write_text("first fixed MAIN request held")
            until = time.monotonic() + 15
            while not (OUT / "release-main-1").exists() and time.monotonic() < until:
                time.sleep(0.02)
            assert (OUT / "release-main-1").exists(), "fixed provider release deadline"
        return original_chat(handler, request, step, sequence)

    Handler._chat = fixed_chat
    with offline_provider(
        steps=tuple(Step(text=f"TASK014_INSTALLED_REPLY_{i}") for i in (1, 2, 3)), max_requests=3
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
                [sys.executable, "/tmp/installed-core-controller.py", str(node), str(entry)],
                environment=env,
                cwd=workspace.work,
                trace=OUT / "installed-core.trace",
                strace="/usr/bin/strace",
                timeout=160,
            )
            (OUT / "controller.stdout").write_bytes(result.stdout)
            (OUT / "controller.stderr").write_bytes(result.stderr)
            assert result.returncode == 0
            controller = json.loads((OUT / "controller.json").read_text())
            assert controller["result"] == "passed" and not controller["forced_kill"]
            assert len(controller["views"]) == 2 and all(
                v["normal_exit"] for v in controller["views"]
            )
            assert len(provider.requests) == 3
            assert all(path == "/v1/chat/completions" for path, _ in provider.requests)
            request2 = json.dumps(provider.requests[1][1], ensure_ascii=False)
            request3 = json.dumps(provider.requests[2][1], ensure_ascii=False)
            assert "/gh-literal TASK014_INSTALLED_FOLLOWUP" in request2
            for text in (
                "TASK014_INSTALLED_SEED 世界",
                "/gh-literal TASK014_INSTALLED_FOLLOWUP",
                "TASK014_INSTALLED_REPLY_1",
                "TASK014_INSTALLED_REPLY_2",
                "TASK014_RESTORED_NEW_TURN",
            ):
                assert text in request3
            provider.assert_clean()
            trace = (OUT / "installed-core.trace").read_text()
            assert "127.0.0.1" in trace and f"htons({provider.server_port})" in trace
            ports = re.findall(r"sin6?_port=htons\((\d+)\)", trace)
            assert ports and set(ports) == {str(provider.server_port)}
            native.client_files(node, entry)
            report.update(
                result="passed",
                provider_port=provider.server_port,
                provider_requests=len(provider.requests),
                auxiliary_requests=0,
            )
        finally:
            (OUT / "provider-requests.json").write_text(
                json.dumps(provider.requests, ensure_ascii=False, indent=2)
            )
            (OUT / "provider-rejections.json").write_text(json.dumps(provider.rejections, indent=2))
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    Handler._chat = original_chat if "original_chat" in globals() else Handler._chat
    if "workspace" in globals():
        # Generated project only: canonical/runtime/worker state, no HOME/auth
        # store. Native session artifacts are copied only from this private
        # fixture profile, never from a host or user profile.
        try:
            shutil.copytree(workspace.work, OUT / "project-final", dirs_exist_ok=True)
            sessions = Path(env["PI_CODING_AGENT_DIR"]) / "sessions"
            if sessions.is_dir():
                shutil.copytree(sessions, OUT / "native-sessions-final", dirs_exist_ok=True)
        except Exception as error:
            report.update(result="failed", evidence_export_error=repr(error))
    (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
raise SystemExit(0 if report.get("result") == "passed" else 1)
