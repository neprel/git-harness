"""Current-runtime imported Claude Core gate; installed provenance is separate."""

import hashlib
import json
import os
import platform
import stat
import subprocess
import sys
import threading
import time
import traceback
from contextlib import nullcontext, suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tests.native.claude.channel_fixture import startup
from tests.native.claude.failure_projection import IMPORTED_STATE_LIMIT
from tests.support.provisioning import verify_client, verify_node

PAYLOAD = "TASK012_IMPORTED_NEW_世界\nexact new line"
FIXED = "TASK012_IMPORTED_FIXED_REPLY"
PRIOR_USER = "TASK012_IMPORTED_CONTEXT_世界"
PRIOR_REPLY = "TASK012_IMPORTED_PRIOR_REPLY"


def controller_report(path, returncode):
    """Existing child evidence is optional on nonzero exit, never a success substitute."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_uid != os.getuid():
                raise ValueError("unsafe imported Claude report")
            if before.st_size > IMPORTED_STATE_LIMIT:
                raise ValueError("bounded imported Claude report exceeded")
            raw = stream.read(IMPORTED_STATE_LIMIT + 1)
            after = os.fstat(stream.fileno())
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError("imported Claude report changed while reading")
        if len(raw) > IMPORTED_STATE_LIMIT:
            raise ValueError("bounded imported Claude report exceeded")
        state = json.loads(raw)
        if not isinstance(state, dict):
            raise ValueError("controller report must be an object")
        return state
    except (OSError, ValueError):
        if returncode == 0:
            raise
        return None


def classify(request, fixture):
    from tests.native.claude.capsule import (
        TITLE_TOOLS_PREFIX,
        complete_system_reminder,
        deferred_tools_reminder,
        inbox_user,
        without_channel_context,
        without_project_instructions,
    )

    if request.get("model") != fixture["model"]:
        raise ValueError("unrecognized fixture model")
    messages = request.get("messages")
    if not isinstance(messages, list):
        raise ValueError("unrecognized imported messages")
    titles = (
        fixture["title_template"].format(payload=PAYLOAD),
        TITLE_TOOLS_PREFIX
        + "\n"
        + fixture["title_template"].format(payload=PAYLOAD.replace("\n", " ")),
    )
    title = [
        {
            "role": "user",
            "content": [{"type": "text", "text": titles[0]}],
        }
    ]
    current_title = [{"role": "user", "content": [{"type": "text", "text": titles[1]}]}]
    if messages in (title, current_title):
        return "title"
    if (
        len(messages) != 3
        or messages[:2]
        != [
            {"role": "user", "content": PRIOR_USER},
            {"role": "assistant", "content": [{"type": "text", "text": PRIOR_REPLY}]},
        ]
        or messages[-1].get("role") != "user"
    ):
        raise ValueError("ordered imported context differs")
    content = messages[-1].get("content")
    context = (
        without_channel_context(without_project_instructions(content[:-1], fixture), fixture)
        if isinstance(content, list)
        else []
    )
    full = tuple(range(8))
    context_matches = any(
        len(context) == len(indices)
        and all(
            isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
            and complete_system_reminder(block["text"])
            and block["text"].startswith(fixture["main_context_prefixes"][index])
            for block, index in zip(context, indices, strict=True)
        )
        and (indices != full or deferred_tools_reminder(context[2], fixture))
        for indices in (full, (6, 7))
    )
    if (
        not isinstance(content, list)
        or not content
        or not context_matches
        or any(not isinstance(block, dict) or block.get("type") != "text" for block in content)
        or not inbox_user(content[-1].get("text"), PAYLOAD)
    ):
        raise ValueError("unrecognized imported new-turn shape")
    return "main"


def admit(request, fixture, classes):
    kind = classify(request, fixture)
    if kind in classes:
        raise ValueError("duplicate request class")
    classes.append(kind)
    return kind


def configure_imported_project(directory, environment):
    """Keep the original imported user-entry merge after Native-owned preparation."""
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation

    project = directory / ".claude"
    project.mkdir()
    project.joinpath("settings.json").write_text(
        json.dumps(
            {
                "disabledMcpjsonServers": ["git-harness-tools"],
                "enabledMcpjsonServers": ["git-harness"],
                "env": {"TASK012_USER_SETTING": "preserve"},
                "hooks": {
                    "SessionStart": [{"hooks": [{"type": "command", "command": "/usr/bin/true"}]}]
                },
            }
        )
    )
    HARNESSES["claude"].configure(
        ConfigureRequest(
            directory,
            directory,
            environment,
            installed_invocation(module="git_harness"),
        )
    )
    configured = json.loads(project.joinpath("settings.json").read_text())
    assert configured["disabledMcpjsonServers"] == ["git-harness-tools"]
    assert configured["enabledMcpjsonServers"] == ["git-harness"]
    assert configured["env"]["TASK012_USER_SETTING"] == "preserve"
    assert configured["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "/usr/bin/true"
    return True


def exercise(request, monkeypatch, output, root):
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), "Claude native acceptance requires private Linux ARM Docker or macOS before client lookup"
    import git_harness
    from git_harness.harnesses.claude.storage import native_home
    from tests.support.native_isolation import (
        enable_loopback,
        run_audited_client,
        verify_isolation,
    )
    from tests.support.offline_provider import Handler, Step, offline_provider
    from tests.support.workspace import Workspace

    output = Path(output).resolve()
    output.mkdir()
    report = {
        "scope": (
            "actual installed public Core; imported context and one user turn/optional title, "
            "common admission/reuse and normal finalization"
        ),
        "audited_root_invocations": 0,
        "native_foreground_limit": 2,
    }
    proxy = proxy_thread = None
    primary = None
    proxy_requests = []
    support = Path(__file__).resolve().parent
    fixture = json.loads((support / "import_wire.json").read_text())
    classes = []
    all_http = []

    def project_controller(state):
        if state is not None:
            from scripts.run_native import write_incomplete_report

            write_incomplete_report(
                request.config.getoption("--native-progress-report", default=None),
                "claude-imported",
                "call",
                controller=state,
            )

    def capture_progress(stage, _pid=None, _code=None):
        if stage == "cleanup-started":
            # The capsule finally can be later than the outer owner's cleanup window.
            project_controller(controller_report(output / "owned-controller.json", None))

    try:
        package = Path(git_harness.__file__).resolve().parent
        report["current_runtime_origin"] = str(package)
        report["current_runtime_hashes"] = {
            str(path.relative_to(package)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(package.rglob("*"))
            if path.suffix in {".py", ".ts"}
        }
        report["installed_provenance"] = "separate distribution gate; no frozen package loaded"
        enable_loopback()
        report["isolation"] = verify_isolation()
        manifest_path = request.config.getoption("--native-manifest")
        assert request.config.getoption("--native-client") == "claude" and manifest_path
        manifest = json.loads(manifest_path.read_text())
        assert manifest["schema_version"] == 1
        record = manifest["clients"]["claude"]
        client = Path(record["executable"])
        verify_client(record)
        assert manifest["node"]["version"] == "22.19.0"
        verify_node(manifest["node"], sys.platform, platform.machine())
        report["client"] = {
            k: record[k]
            for k in (
                ("version", "sha256", "lock_sha256")
                if mac
                else ("version", "sha256", "lock_sha256", "architecture", "elf_machine")
            )
        }
        root = Path(root).resolve() if mac else Path(root)
        root.mkdir()
        workspace = Workspace(root)
        (workspace.bin / "claude").symlink_to(client)
        environment = workspace.environment
        environment.pop("CLAUDE_CONFIG_DIR")
        environment.update(
            PATH=str(workspace.bin)
            + ":"
            + str(Path(sys.executable).parent)
            + ":"
            + manifest["node"]["directory"]
            + "/bin:/usr/local/bin:/usr/bin:/bin",
            ANTHROPIC_API_KEY="local-dummy",
            ANTHROPIC_MODEL=fixture["model"],
            DISABLE_TELEMETRY="1",
            DISABLE_ERROR_REPORTING="1",
            DISABLE_AUTOUPDATER="1",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
        )

        class RejectProxy(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reject_local(self):
                proxy_requests.append(
                    {
                        "method": self.command,
                        "destination": self.path,
                        "status": 503,
                        "action": "no_resolution_forwarding_or_tunnel",
                    }
                )
                self.send_error(503, "private offline rejecting proxy")

            do_CONNECT = do_GET = do_POST = do_HEAD = reject_local

        proxy = ThreadingHTTPServer(("127.0.0.1", 0), RejectProxy)
        proxy_thread = threading.Thread(target=proxy.serve_forever, daemon=True)
        proxy_thread.start()
        proxy_url = f"http://127.0.0.1:{proxy.server_port}"
        environment.update(
            HTTP_PROXY=proxy_url,
            HTTPS_PROXY=proxy_url,
            ALL_PROXY=proxy_url,
            http_proxy=proxy_url,
            https_proxy=proxy_url,
            all_proxy=proxy_url,
            NO_PROXY="127.0.0.1,localhost,::1",
            no_proxy="127.0.0.1,localhost,::1",
        )
        original_parse = Handler.parse_request
        original_messages = Handler._messages
        original_reject = Handler.reject

        def reject(self, status, code):
            report.setdefault("first_rejection", {"status": status, "code": code})
            (output / "unexpected-request").touch()
            return original_reject(self, status, code)

        def parse(self):
            valid = original_parse(self)
            if valid and type(self) is Handler:
                # Normal's canonical-host routes keep their own finite validation.
                all_http.append({"method": self.command, "path": self.path})
                (output / "all-http.json").write_text(json.dumps(all_http, indent=2) + "\n")
                if (self.command, self.path) not in {("HEAD", "/"), ("POST", fixture["path"])}:
                    (output / "unexpected-request").touch()
            return valid

        def head(self):
            if self.path != "/":
                return reject(self, 404, "unknown_head_path")
            self.body(b"", "application/json", 200)

        def messages(self, request, step, sequence):
            from tests.native.claude.capsule import capture_request

            capture_request(output, sequence, request)
            try:
                with self.server.lock:
                    kind = admit(request, fixture, classes)
                (output / "classified-requests.json").write_text(json.dumps(classes) + "\n")
            except (ValueError, TypeError, KeyError, AttributeError) as error:
                reasons = {
                    "unrecognized fixture model",
                    "unrecognized imported messages",
                    "ordered imported context differs",
                    "unrecognized imported new-turn shape",
                    "duplicate request class",
                }
                messages = request.get("messages")
                report.setdefault(
                    "first_rejected_classification",
                    {
                        "reason": str(error) if str(error) in reasons else None,
                        "message_count": len(messages) if isinstance(messages, list) else None,
                        "prior_user_string_matches": (
                            isinstance(messages, list)
                            and len(messages) >= 1
                            and isinstance(messages[0], dict)
                            and messages[0].get("content") == PRIOR_USER
                        ),
                        "prior_user_blocks_match": (
                            isinstance(messages, list)
                            and len(messages) >= 1
                            and isinstance(messages[0], dict)
                            and messages[0].get("content") == [{"type": "text", "text": PRIOR_USER}]
                        ),
                        "prior_assistant_blocks_match": (
                            isinstance(messages, list)
                            and len(messages) >= 2
                            and isinstance(messages[1], dict)
                            and messages[1].get("content")
                            == [{"type": "text", "text": PRIOR_REPLY}]
                        ),
                        "roles": [
                            row.get("role") if row.get("role") in {"user", "assistant"} else None
                            for row in messages[:8]
                            if isinstance(row, dict)
                        ]
                        if isinstance(messages, list)
                        else None,
                    },
                )
                return reject(self, 400, "unknown_fixed_request_shape")
            if kind == "main":
                (output / "main-seen").touch()
                while not (output / "allow-response").exists():
                    time.sleep(0.05)
                if not (output / "allow-response").exists():
                    return reject(self, 504, "finite_busy_check_gate_expired")
            return original_messages(
                self, request, Step(text="Owned fixture" if kind == "title" else FIXED), sequence
            )

        monkeypatch.setattr(Handler, "reject", reject)
        monkeypatch.setattr(Handler, "parse_request", parse)
        monkeypatch.setattr(Handler, "do_HEAD", head, raising=False)
        monkeypatch.setattr(Handler, "_messages", messages)
        with (
            offline_provider(steps=(Step(), Step()), max_requests=2) as provider,
            startup(output, root, environment, monkeypatch, mac_confined=mac),
        ):
            try:
                environment["DISABLE_TELEMETRY"] = "1"
                environment["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
                environment["ANTHROPIC_BASE_URL"] = provider.url
                home = native_home(environment)
                home.joinpath("settings.json").write_text(
                    json.dumps(
                        {"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider.url}
                    )
                )
                result = state = None
                try:
                    report["audited_root_invocations"] += 1
                    try:
                        result = run_audited_client(
                            [
                                sys.executable,
                                "-I",
                                "-B",
                                str(support / "import_controller.py"),
                                str(output),
                            ],
                            environment=environment,
                            cwd=workspace.work,
                            progress=capture_progress,
                        )
                    except subprocess.TimeoutExpired as error:
                        report["audited_timed_out"] = True
                        for suffix, value in (("stdout", error.output), ("stderr", error.stderr)):
                            raw = value if isinstance(value, bytes) else (value or "").encode()
                            (output / ("owned." + suffix)).write_bytes(raw)
                        raise
                    (output / "owned.stdout").write_bytes(result.stdout)
                    (output / "owned.stderr").write_bytes(result.stderr)
                    report["audited_exit"] = result.returncode
                finally:
                    primary = sys.exception()
                    with suppress(Exception) if primary is not None else nullcontext():
                        (output / "allow-response").touch()
                    failed = primary is not None or result is not None and result.returncode != 0
                    # Read the SAME existing state before provider/proxy teardown.
                    with suppress(Exception) if failed else nullcontext():
                        state = controller_report(
                            output / "owned-controller.json", result.returncode if result else None
                        )
                        if state is not None:
                            from tests.support.native_isolation import record_failure

                            report["controller"] = state
                            if failed:
                                record_failure(output, "claude-imported", report)
                            project_controller(state)
                    with suppress(Exception) if primary is not None else nullcontext():
                        (output / "provider-requests.json").write_text(
                            json.dumps(provider.requests, indent=2) + "\n"
                        )
                        report["provider_requests"] = len(provider.requests)
                        report["provider_rejections"] = provider.rejections
                        report["classified_requests"] = classes
                        provider.assert_clean()
                assert result.returncode == 0
                assert state["configuration_preserved_user_entries"] is True
                report["configuration_preserved_user_entries"] = True
                assert (
                    state["result"] == "passed"
                    and not state["forced_cleanup"]
                    and state["known_remaining"] == []
                )
                assert state["normal_core_exit"] == {"import": 0}
                assert state["import_admitted_and_reused"] is True
                assert state["canonical_identities_preserved_with_two_new_events"] is True
                assert state["native_prefix_preserved"] is True
                assert state["reuse_after_normal_finalization"] is True
                assert classes.count("main") == 1 and classes.count("title") <= 1
                assert 1 <= len(provider.requests) <= 2
                assert not (output / "unexpected-request").exists()
            except BaseException as error:
                if primary is None:
                    primary = error
                elif error is not primary:
                    primary.add_note("Body cleanup also raised " + type(error).__name__)
                    raise primary from primary.__cause__
                raise
        report["result"] = "passed"
    except Exception as error:
        if primary is not None:
            if error is not primary:
                primary.add_note("Cleanup also raised " + type(error).__name__)
            if not isinstance(primary, Exception):
                raise primary from primary.__cause__
            error = primary
        else:
            primary = error
        site = traceback.extract_tb(error.__traceback__)[-1]
        report.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_file=Path(site.filename).name,
            error_line=site.lineno,
        )
    finally:
        report["all_http"] = all_http
        report["proxy_requests"] = proxy_requests
        active = primary or sys.exception()
        if proxy is not None:
            for close in (proxy.shutdown, proxy.server_close, proxy_thread.join):
                try:
                    close()
                except Exception as cleanup:
                    if active is None:
                        raise
                    active.add_note("Proxy cleanup also raised " + type(cleanup).__name__)
            report["proxy_thread_stopped"] = not proxy_thread.is_alive()
        from tests.support.native_isolation import record_failure

        rejected = report.get("first_rejected_classification")
        if rejected is not None:
            report.setdefault("controller", {}).setdefault("failure_observation", {}).update(
                mock_rejected_request=True,
                mock_message_count=rejected["message_count"],
                mock_model_differs=rejected["reason"] == "unrecognized fixture model",
                mock_ordered_context_differs=rejected["reason"]
                == "ordered imported context differs",
                mock_new_turn_shape_differs=rejected["reason"]
                == "unrecognized imported new-turn shape",
                mock_duplicate_class=rejected["reason"] == "duplicate request class",
                mock_prior_user_string_matches=rejected["prior_user_string_matches"],
                mock_prior_user_blocks_match=rejected["prior_user_blocks_match"],
                mock_prior_assistant_blocks_match=rejected["prior_assistant_blocks_match"],
            )
        with suppress(Exception) if active is not None else nullcontext():
            report["failure_facts"] = record_failure(output, "claude-imported", report)
            (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
