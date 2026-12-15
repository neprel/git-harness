"""Current-runtime port of the reviewed finite Codex mock composition; no frozen product."""

import hashlib
import json
import platform
import runpy
import shlex
import subprocess
import sys
import threading
import time
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import git_harness
from tests.support.codex_progress import checkpoint
from tests.support.native_isolation import (
    closed_codex_hook_commands,
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_audit,
    verify_isolation,
)
from tests.support.offline_provider import Handler, Step, offline_provider
from tests.support.provisioning import verify_client
from tests.support.workspace import Workspace

ROOT = Path(__file__).resolve().parents[3]
SUPPORT = Path(__file__).resolve().parent


def exercise(request, monkeypatch, out, workspace_root):
    mac = sys.platform == "darwin" and platform.machine() == "x86_64"
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), (
        "Codex native acceptance requires private Linux ARM Docker or macOS Intel "
        "before client lookup"
    )
    out = Path(out)
    out.mkdir()
    report = {
        "package": str(Path(git_harness.__file__).resolve()),
        "runtime_environment": (
            "current Python package; installed-wheel provenance is a separate package gate"
        ),
        "audited_root_invocations": 0,
        "native_views_limit": 5,
        "main_requests_limit": 6,
        "auxiliary_title_limit": 6,
        "HTTP_requests_limit": 12,
        "private_exception_capture": "not installed; controller/PTY diagnostics retained",
    }
    proxy = None
    proxy_thread = None
    proxy_requests = []
    workspace = None
    provider = None
    exporter = runpy.run_path(str(SUPPORT / "exporter.py"))
    protocol = runpy.run_path(str(SUPPORT / "protocol.py"))
    state = {"main": [], "title": [], "unknown": []}
    state_lock = threading.Lock()
    http_attempts = []
    try:
        checkpoint(out, "capsule", "setup")
        enable_loopback()
        report["isolation"] = verify_isolation()
        foundation = ROOT / "tests/support/native_isolation.py"
        report["foundation_sha256"] = hashlib.sha256(foundation.read_bytes()).hexdigest()
        manifest_path = request.config.getoption("--native-manifest")
        assert request.config.getoption("--native-client") == "codex" and manifest_path, (
            "explicit Codex manifest/client required"
        )
        manifest = json.loads(manifest_path.read_text())
        assert manifest["schema_version"] == 1
        pin = manifest["clients"]["codex"]
        client = pin["executable"]
        verify_client(pin)
        report["client"] = {k: pin[k] for k in ["version", "sha256", "lock_sha256"]}
        node = manifest["node"]
        assert node["version"] == "22.19.0"
        assert (
            hashlib.sha256((Path(node["directory"]) / "bin/node").read_bytes()).hexdigest()
            == node["sha256"]
            == (
                "8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133"
                if mac
                else "79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f"
            )
        )
        workspace = Workspace(workspace_root)
        env = workspace.environment
        (workspace.bin / "codex").symlink_to(client)
        env.update(
            PATH=str(workspace.bin)
            + ":"
            + str(Path(sys.executable).parent)
            + ":"
            + node["directory"]
            + "/bin:/usr/local/bin:/usr/bin:/bin",
            FIXTURE_API_KEY="local-dummy",
            TERM="xterm-256color",
            RUST_LOG="off,codex_hooks::engine::command_runner=trace",
            LOG_FORMAT="json",
            GIT_HARNESS_DIR="unused-configured",
            GIT_HARNESS_FILE="unused-agent.json",
            GIT_HARNESS_NATIVE_MANIFEST=str(manifest_path.resolve()),
            GIT_HARNESS_NATIVE_PACKAGE=str(Path(git_harness.__file__).resolve()),
            GIT_HARNESS_NATIVE_EVIDENCE=str(out.resolve()),
            GIT_HARNESS_NATIVE_SUPPORT=str(SUPPORT),
        )
        report["audit_control"] = (
            {"network_observation": "inherited macOS confinement verified"}
            if mac
            else verify_audit(environment=env, cwd=workspace.work, strace="/usr/bin/strace")
        )

        class RejectProxy(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_CONNECT(self):
                proxy_requests.append(
                    {"destination": self.path, "action": "rejected_without_tunnel"}
                )
                self.send_error(503, "offline fixture: no upstream route")

        proxy = ThreadingHTTPServer(("127.0.0.1", 0), RejectProxy)
        proxy_thread = threading.Thread(target=proxy.serve_forever)
        proxy_thread.start()
        env.update(
            HTTPS_PROXY=f"http://127.0.0.1:{proxy.server_port}",
            HTTP_PROXY=f"http://127.0.0.1:{proxy.server_port}",
            NO_PROXY="127.0.0.1,localhost,::1",
        )
        original_parse = Handler.parse_request

        def parse_request(self):
            ok = original_parse(self)
            if ok:
                with state_lock:
                    http_attempts.append({"method": self.command, "path": self.path})
                    pending = out / "provider-http.pending"
                    pending.write_text(json.dumps(http_attempts, indent=2) + "\n")
                    pending.replace(out / "provider-http.json")
            return ok

        monkeypatch.setattr(Handler, "parse_request", parse_request)
        (out / "provider-http.json").write_text("[]\n")
        original_responses = Handler._responses

        def response(self, request, step, sequence):
            destination = out / "provider-live"
            destination.mkdir(exist_ok=True)
            raw = json.dumps(request, ensure_ascii=False, indent=2) + "\n"
            (destination / f"{sequence:02d}.json").write_text(raw)
            try:
                active_root = json.loads((out / "selected-root.json").read_text())
                recognized = protocol["recognize"](request, active_root)
                with state_lock:
                    kind = recognized["kind"]
                    if kind == "main":
                        assert len(state["main"]) < 6 and not any(
                            item["marker"] == recognized["marker"] for item in state["main"]
                        ), "duplicate or excess main request"
                    else:
                        assert len(state["title"]) < 6, "excess auxiliary title request"
                    recognized.update(
                        sequence=sequence,
                        http_path=self.path,
                        raw_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                    )
                    state[kind].append(recognized)
                    temporary = out / "provider-state.pending"
                    temporary.write_text(json.dumps(state))
                    temporary.replace(out / "provider-state.json")
                if kind == "main" and recognized["marker"] == "TASK011_CORE_BUSY":
                    busy_pending = out / "busy-provider-entered.pending"
                    busy_pending.write_text(json.dumps(recognized))
                    busy_pending.replace(out / "busy-provider-entered.json")
                    while not (out / "release-busy-provider").exists():
                        time.sleep(0.02)
                    assert (out / "release-busy-provider").exists(), (
                        "fixture semantic busy hold exceeded finite allowance"
                    )
                return original_responses(
                    self, request, replace(step, text=recognized["reply"]), sequence
                )
            except Exception as error:
                with state_lock:
                    state["unknown"].append(
                        {
                            "sequence": sequence,
                            "http_path": self.path,
                            "error": repr(error),
                            "raw_file": f"{sequence:02d}.json",
                        }
                    )
                    temporary = out / "provider-state.pending"
                    temporary.write_text(json.dumps(state))
                    temporary.replace(out / "provider-state.json")
                self.reject(422, "unrecognized_or_excess_fixture_request")

        monkeypatch.setattr(Handler, "_responses", response)
        checkpoint(out, "capsule", "provider_start")
        with offline_provider(steps=(Step(),) * 12, max_requests=12) as provider:
            try:
                checkpoint(out, "capsule", "configuration")
                config = Path(env["CODEX_HOME"]) / "config.toml"
                config.write_text(
                    'model = "fixture-model"\nmodel_provider = "fixture"\n'
                    "check_for_update_on_startup = false\n"
                    "[analytics]\nenabled = false\n[feedback]\nenabled = false\n"
                    '[otel]\nexporter = "none"\ntrace_exporter = "none"\n'
                    'metrics_exporter = "none"\n'
                    "[features]\nhooks = true\nremote_models = false\nplugins = false\n"
                    "remote_plugin = false\nrecommended_plugins = false\n"
                    '[model_providers.fixture]\nname = "TASK011 loopback"\n'
                    + f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
                    'wire_api = "responses"\nrequires_openai_auth = false\n'
                )
                hooks = {
                    "description": "controlled fixture user hooks",
                    "hooks": {
                        event: [
                            {"hooks": [{"type": "command", "command": "/bin/true", "timeout": 3}]}
                        ]
                        for event in ["SessionStart", "SessionEnd"]
                    },
                }
                hook_path = Path(env["CODEX_HOME"]) / "hooks.json"
                hook_path.write_text(json.dumps(hooks))
                before = config.read_bytes()
                config_args = [
                    sys.executable,
                    "-I",
                    "-m",
                    "git_harness",
                    "config",
                    "--harness",
                    "codex",
                    "--config-dir",
                    env["HOME"],
                ]
                setup = subprocess.run(
                    config_args,
                    env=env,
                    cwd=workspace.work,
                    capture_output=True,
                    text=True,
                )
                report["public_configuration"] = {
                    "argv": config_args,
                    "exit": setup.returncode,
                    "stdout": setup.stdout,
                    "stderr": setup.stderr,
                }
                assert setup.returncode == 0 and config.read_bytes() == before
                merged = json.loads(hook_path.read_text())
                assert merged["description"] == hooks["description"]
                for event in ["SessionStart", "SessionEnd"]:
                    assert merged["hooks"][event][0] == hooks["hooks"][event][0]
                    assert len(merged["hooks"][event]) == 2
                assert set(merged["hooks"]) == {"SessionStart", "SessionEnd"}
                report["whole_configuration_preserved_by_Core_config"] = True
                (out / "executed-hooks.json").write_text(
                    json.dumps({"completed_hook_events": {}}) + "\n"
                )
                # Observe actual main() exits in the existing evidence file, retaining
                # the exec/Native parent and installed guard; never record hook input.
                for event in ("SessionStart", "SessionEnd"):
                    managed = merged["hooks"][event][-1]["hooks"][0]
                    argv = shlex.split(managed["command"])
                    assert argv.pop(0) == "exec"
                    observer = (
                        "_hook_exit = main()\ntry:\n    import fcntl,os\n"
                        "    with (Path(os.environ['GIT_HARNESS_NATIVE_EVIDENCE']) / "
                        "'executed-hooks.json').open('r+', encoding='utf-8') as _file:\n"
                        "        fcntl.flock(_file, fcntl.LOCK_EX)\n"
                        "        _value = json.load(_file)\n"
                        "        _events = _value.setdefault('completed_hook_events', {})\n"
                        f"        _events[{event!r}] = _events.get({event!r}, 0) or _hook_exit\n"
                        "        _file.seek(0)\n        json.dump(_value, _file)\n"
                        "        _file.truncate()\n"
                        "except Exception:\n    pass\n"
                        "raise SystemExit(_hook_exit)"
                    )
                    assert argv[4].count("raise SystemExit(main())") == 1
                    argv[4] = argv[4].replace("raise SystemExit(main())", observer)
                    managed["command"] = "exec " + shlex.join(argv)
                hook_path.write_text(json.dumps(merged))
                report["private_hook_exit_observer_preserves_guard_and_parent"] = True
                try:
                    report["audited_root_invocations"] += 1
                    checkpoint(out, "capsule", "controller_wait")
                    result = run_audited_client(
                        [sys.executable, "-I", str(SUPPORT / "controller.py"), client],
                        environment=env,
                        cwd=workspace.work,
                        trace=out / "owned-core.trace",
                        strace=None if mac else "/usr/bin/strace",
                    )
                    (out / "owned-core.stdout").write_bytes(result.stdout)
                    (out / "owned-core.stderr").write_bytes(result.stderr)
                finally:
                    (out / "release-busy-provider").touch()
                    report["provider_requests"] = len(provider.requests)
                    report["provider_rejections"] = provider.rejections
                    provider.assert_clean()
                checkpoint(out, "capsule", "oracles")
                report["controller"] = json.loads((out / "controller.json").read_text())
                observed = json.loads((out / "executed-hooks.json").read_text())
                assert observed.get("completed_hook_events") == {"SessionStart": 0, "SessionEnd": 0}
                report["completed_hook_events"] = observed["completed_hook_events"]
                assert result.returncode == 0 and report["controller"]["result"] == "passed"
                assert (
                    len(report["controller"]["views"]) == 5
                    and not report["controller"]["forced_cleanup"]
                    and not report["controller"]["remaining_known_native"]
                )
                assert [row["exit"] for row in report["controller"]["views"]] == [0, 0, 5, 0, 0]
                assert len(state["main"]) == 6 and len(state["title"]) <= 6 and not state["unknown"]
                assert report["provider_requests"] == len(state["main"]) + len(state["title"]) <= 12
                assert len(http_attempts) <= 12
                report["recognized_requests"] = state

                def has_text(body, role, text):
                    return any(
                        item.get("role") == role
                        and any(
                            block.get("text") == text
                            for block in item.get("content", [])
                            if isinstance(block, dict)
                        )
                        for item in body["input"]
                        if isinstance(item, dict)
                    )

                for marker in ["TASK011_CORE_RESUME", "TASK011_CORE_IMPORTED"]:
                    entry = next(item for item in state["main"] if item["marker"] == marker)
                    body = json.loads(
                        (out / "provider-live" / f"{entry['sequence']:02d}.json").read_text()
                    )
                    for previous in [
                        "TASK011_CORE_IDLE",
                        "TASK011_CORE_BUSY",
                        "TASK011_CORE_QUEUED",
                        "TASK011_CORE_UNCERTAIN",
                    ]:
                        assert has_text(body, "user", previous) and has_text(
                            body, "assistant", protocol["REPLIES"][previous]
                        ), ("missing prior main context", marker, previous)
                    if marker == "TASK011_CORE_IMPORTED":
                        assert has_text(body, "user", "TASK011_CORE_RESUME") and has_text(
                            body, "assistant", protocol["REPLIES"]["TASK011_CORE_RESUME"]
                        )
                if not mac:
                    assert "127.0.0.1" in (out / "owned-core.trace").read_text()
            finally:
                checkpoint(out, "capsule", "provider_teardown")
        assert all(
            item["destination"] == "raw.githubusercontent.com:443" for item in proxy_requests
        )
        report["result"] = "passed"
    except Exception as error:
        import traceback

        report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
    finally:
        (out / "release-busy-provider").touch()
        report["recognized_requests"] = state
        report["native_provider_HTTP_attempts"] = http_attempts
        checkpoint(out, "capsule", "final_exports")
        try:
            if provider is not None:
                report["provider_final_export"] = exporter["export_provider_requests"](
                    provider.requests, out / "provider-final"
                )
            if workspace is not None:
                report["final_state_export"] = exporter["export_roots"](
                    {"core": workspace.work, "native": Path(workspace.environment["CODEX_HOME"])},
                    out / "capsule-final",
                )
                assert report["final_state_export"]["complete_regular_files"]
        except Exception as error:
            report["final_export_error"] = repr(error)
            report["result"] = "failed"
        for exported in ("capsule-final", "after-cleanup"):
            rows, observed_file = [], False
            for relative in (
                ".core-a.json.runtime/diagnostics.log",
                "failed-sync/.core-b.json.runtime/diagnostics.log",
                ".core-c.json.runtime/diagnostics.log",
            ):
                outcomes = exporter["hook_command_outcomes"](out / exported / "core" / relative)
                if outcomes is not None:
                    observed_file = True
                    rows.extend(outcomes)
            if observed_file:
                hook_commands = closed_codex_hook_commands(rows)
                if hook_commands is not None:
                    report["hook_commands"] = hook_commands
                break
        checkpoint(out, "capsule", "proxy_teardown")
        if proxy:
            proxy.shutdown()
            proxy.server_close()
            proxy_thread.join()
        report["proxy_requests"] = proxy_requests
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    facts = record_failure(out, "codex", report)
    assert report["result"] == "passed", json.dumps(facts)
    if report.get("result") == "passed":
        reopen = report["controller"]["zero_turn_same_target_reopen"]
        observation = {
            key: reopen[key]
            for key in (
                "source_absent",
                "fresh_sid",
                "new_owner",
                "same_registration",
                "no_inference",
                "warning_recorded",
            )
        }
        assert all(type(value) is bool for value in observation.values())
        (out.parent / "native-observation.json").write_text(json.dumps(observation) + "\n")
    return report
