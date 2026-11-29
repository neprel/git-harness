"""Finite installed/Core native fixture. Execution requires separate exact approval."""

import hashlib
import json
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAYLOAD = "TASK012_IMPORTED_NEW_世界\nexact new line"
FIXED = "TASK012_IMPORTED_FIXED_REPLY"
PRIOR_USER = "TASK012_IMPORTED_CONTEXT_世界"
PRIOR_REPLY = "TASK012_IMPORTED_PRIOR_REPLY"


def classify(request, fixture):
    if request.get("model") != fixture["model"]:
        raise ValueError("unrecognized fixture model")
    messages = request.get("messages")
    if not isinstance(messages, list):
        raise ValueError("unrecognized imported messages")
    title = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": fixture["title_template"].format(payload=PAYLOAD)}
            ],
        }
    ]
    if messages == title:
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
    if (
        not isinstance(content, list)
        or len(content) != len(fixture["main_context_prefixes"]) + 1
        or any(not isinstance(block, dict) or block.get("type") != "text" for block in content)
        or not all(
            block.get("text", "").startswith(prefix)
            for block, prefix in zip(content[:-1], fixture["main_context_prefixes"], strict=True)
        )
        or content[-1].get("text") != PAYLOAD
    ):
        raise ValueError("unrecognized imported new-turn shape")
    return "main"


def admit(request, fixture, classes):
    kind = classify(request, fixture)
    if kind in classes:
        raise ValueError("duplicate request class")
    classes.append(kind)
    return kind


def main():
    sys.path.insert(0, "/tmp/native-support")
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation
    from tests.support.native_isolation import (
        enable_loopback,
        run_audited_client,
        verify_audit,
        verify_isolation,
    )
    from tests.support.offline_provider import Handler, Step, offline_provider
    from tests.support.workspace import Workspace

    output = Path("/evidence")
    output.mkdir()
    report = {
        "scope": (
            "actual installed public Core; imported context and one user turn/optional title, "
            "common admission/reuse and normal finalization"
        ),
        "audited_root_invocations": 0,
        "native_foreground_limit": 1,
    }
    proxy = proxy_thread = None
    proxy_requests = []
    fixture = json.loads(Path("/tmp/import-native-wire-fixture.json").read_text())
    classes = []
    all_http = []
    try:
        assert "site-packages" in git_harness.__file__
        report["installed_origin"] = git_harness.__file__
        package = Path(git_harness.__file__).parent
        hashes = json.loads(Path("/tmp/owned-runtime-hashes.json").read_text())
        assert len(hashes) == 82
        assert {
            str(p.relative_to(package)) for p in package.rglob("*") if p.suffix in {".py", ".ts"}
        } == set(hashes)
        assert all(
            hashlib.sha256((package / name).read_bytes()).hexdigest() == digest
            for name, digest in hashes.items()
        )
        report["runtime_files_match_exact_wheel"] = 82
        assert not HARNESSES["claude"].capabilities.supported
        enable_loopback()
        report["isolation"] = verify_isolation()
        manifest = json.loads(Path("/opt/native/manifest.json").read_text())
        record = manifest["clients"]["claude"]
        client = Path(record["executable"])
        assert record["version"] == "2.1.295"
        assert (
            hashlib.sha256(client.read_bytes()).hexdigest()
            == "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
        )
        report["client"] = {
            k: record[k]
            for k in ("version", "sha256", "lock_sha256", "architecture", "elf_machine")
        }
        root = Path("/tmp/task012-owned")
        root.mkdir()
        workspace = Workspace(root)
        (workspace.bin / "claude").symlink_to(client)
        environment = workspace.environment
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
        report["audit_control"] = verify_audit(
            environment=environment, cwd=workspace.work, strace="/usr/bin/strace"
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
            (output / "unexpected-request").touch()
            return original_reject(self, status, code)

        def parse(self):
            valid = original_parse(self)
            if valid:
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
            try:
                with self.server.lock:
                    kind = admit(request, fixture, classes)
                (output / "classified-requests.json").write_text(json.dumps(classes) + "\n")
            except (ValueError, TypeError, KeyError, AttributeError):
                return reject(self, 400, "unknown_fixed_request_shape")
            if kind == "main":
                (output / "main-seen").touch()
                end = time.monotonic() + 9
                while not (output / "allow-response").exists() and time.monotonic() < end:
                    time.sleep(0.05)
                if not (output / "allow-response").exists():
                    return reject(self, 504, "finite_busy_check_gate_expired")
            return original_messages(
                self, request, Step(text="Owned fixture" if kind == "title" else FIXED), sequence
            )

        Handler.reject = reject
        Handler.parse_request = parse
        Handler.do_HEAD = head
        Handler._messages = messages
        with offline_provider(steps=(Step(), Step()), max_requests=2) as provider:
            environment["ANTHROPIC_BASE_URL"] = provider.url
            home = Path(environment["CLAUDE_CONFIG_DIR"])
            home.joinpath("settings.json").write_text(
                json.dumps({"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider.url})
            )
            project = workspace.work / ".claude"
            project.mkdir()
            project.joinpath("settings.json").write_text(
                json.dumps(
                    {
                        "env": {"TASK012_USER_SETTING": "preserve"},
                        "hooks": {
                            "SessionStart": [
                                {"hooks": [{"type": "command", "command": "/usr/bin/true"}]}
                            ]
                        },
                    }
                )
            )
            HARNESSES["claude"].configure(
                ConfigureRequest(
                    workspace.work, workspace.work, environment, installed_invocation()
                )
            )
            configured = json.loads(project.joinpath("settings.json").read_text())
            assert configured["env"]["TASK012_USER_SETTING"] == "preserve"
            assert configured["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "/usr/bin/true"
            report["configuration_preserved_user_entries"] = True
            try:
                report["audited_root_invocations"] += 1
                try:
                    result = run_audited_client(
                        [sys.executable, "-I", "-B", "/tmp/import-native-controller.py"],
                        environment=environment,
                        cwd=workspace.work,
                        trace=output / "owned.trace",
                        strace="/usr/bin/strace",
                        timeout=103,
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
                (output / "provider-requests.json").write_text(
                    json.dumps(provider.requests, indent=2) + "\n"
                )
                report["provider_requests"] = len(provider.requests)
                report["provider_rejections"] = provider.rejections
                report["classified_requests"] = classes
                provider.assert_clean()
            assert result.returncode == 0
            state = json.loads((output / "owned-controller.json").read_text())
            report["controller"] = state
            assert (
                state["result"] == "passed"
                and not state["forced_cleanup"]
                and state["known_remaining"] == []
            )
            assert state["normal_core_exit"] == {"import": 0}
            assert state["import_admitted_and_reused"] is True
            assert state["canonical_prefix_preserved_with_two_new_events"] is True
            assert state["native_prefix_preserved"] is True
            assert state["reuse_after_normal_finalization"] is True
            assert classes.count("main") == 1 and classes.count("title") <= 1
            assert 1 <= len(provider.requests) <= 2
            assert not (output / "unexpected-request").exists()
        report["result"] = "passed"
    except Exception as error:
        report.update(result="failed", error=repr(error))
    finally:
        report["all_http"] = all_http
        report["proxy_requests"] = proxy_requests
        if proxy is not None:
            proxy.shutdown()
            proxy.server_close()
            proxy_thread.join(3)
            report["proxy_thread_stopped"] = not proxy_thread.is_alive()
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if report.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
