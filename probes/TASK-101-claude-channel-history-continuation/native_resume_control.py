"""One authorized disposable Native consumer observation; no product changes.

The mounted input is generated fixture data, never an owner profile. Original
bytes stay read-only; Native may write only its disposable copied session.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

PRODUCT = Path("/workspace/works")
if PRODUCT.is_dir():
    sys.path.insert(0, str(PRODUCT))

PROBE = "TASK101_NATIVE_RESUME_CONTEXT_PROBE"
REPLY = "TASK101_NATIVE_RESUME_CONTEXT_REPLY"


def reference_view_type():
    from tests.native.claude.channel_controller import View

    class ReferenceView(View):
        """Only this authorized USER probe; ordinary consent/quit stays upstream."""

        def write(self, raw):
            if raw != PROBE.encode():
                return super().write(raw)
            if (
                self.status is not None
                or getattr(self, "probe_sent", False)
                or not self.probe_ready()
            ):
                raise ValueError("probe is not an exact live one-shot observation")
            self.probe_sent = True  # No repeat after a partial/failed write.
            if os.write(self.master, raw) != len(raw):
                raise OSError("incomplete finite probe write")

    return ReferenceView


def classify(request, wire):
    from tests.native.claude.capsule import (
        FIXED,
        PAYLOAD,
        RESUME_FIXED,
        RESUME_PAYLOAD,
        TITLE_TOOLS_PREFIX,
        channel_payload,
        complete_system_reminder,
        title_reply,
        without_channel_context,
        without_project_instructions,
    )

    if request.get("model") != wire["model"]:
        raise ValueError("wrong fixed model")
    messages = request.get("messages")
    if isinstance(messages, list) and len(messages) == 1:
        expected = TITLE_TOOLS_PREFIX + "\n" + wire["title_template"].format(payload=PROBE)
        if messages[0] == {"role": "user", "content": [{"type": "text", "text": expected}]}:
            title_reply(request)  # Existing strict output schema validation.
            return "aux-title"
    if not isinstance(messages, list) or len(messages) not in (3, 5):
        raise ValueError("unknown context length")
    actual = []
    for message in messages:
        content = message.get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        if not isinstance(content, list) or not content:
            raise ValueError("unknown content")
        if any(
            not isinstance(block, dict)
            or block.get("type") != "text"
            or not isinstance(block.get("text"), str)
            for block in content
        ):
            raise ValueError("nontext context")
        context = without_channel_context(without_project_instructions(content[:-1], wire), wire)
        if message.get("role") != "user" and content[:-1]:
            raise ValueError("unexpected assistant context")
        prefixes = wire["main_context_prefixes"]
        if context and not any(
            len(context) == len(variant)
            and all(
                complete_system_reminder(block["text"])
                and block["text"].startswith(prefixes[index])
                for block, index in zip(context, variant, strict=True)
            )
            for variant in (tuple(range(8)), (6, 7))
        ):
            raise ValueError("unknown bounded context")
        actual.append((message.get("role"), content[-1]["text"]))
    old = [("user", channel_payload(PAYLOAD)), ("assistant", FIXED)]
    latest = [*old, ("user", channel_payload(RESUME_PAYLOAD)), ("assistant", RESUME_FIXED)]
    for name, prefix in (("old2", old), ("new4", latest)):
        if actual == [*prefix, ("user", PROBE)]:
            return name
    raise ValueError("unknown or mixed prior conversation")


def admit(request, wire, classes):
    kind = classify(request, wire)
    if kind in classes or kind in {"old2", "new4"} and {"old2", "new4"}.intersection(classes):
        raise ValueError("duplicate context or auxiliary title")
    classes.append(kind)
    return kind


def child(binary, basis_path, output):
    import psutil

    from git_harness.harnesses.claude import metadata
    from git_harness.session import Target
    from tests.native.claude.channel_controller import Scenario, process_alive
    from tests.support.native_isolation import verify_isolation

    verify_isolation()
    basis = json.loads(basis_path.read_text())
    cwd = Path(basis["launch_directory"])
    home = Path(json.loads(basis["history_context"])["home"])
    sid = basis["native_source"]["session_id"]
    assert Path.cwd() == cwd and Path(os.environ["CLAUDE_CONFIG_DIR"]) == home
    case = Scenario(output, str(binary))
    case.target = Target(cwd / "reference-only.json", cwd)
    assert not case.target.path.exists() and not (cwd / ".mcp.json").exists()
    try:
        case.view = reference_view_type()([str(binary), "--resume", sid], dict(os.environ), cwd)
        assert case.onboard(ordinary=True) is True

        def idle():
            process = psutil.Process(case.view.pid)
            assert process.create_time() == case.view.birth
            assert Path(process.exe()).resolve() == binary
            assert process.cwd() == str(cwd) and process.uids().real == os.geteuid()
            actual_environment = process.environ()
            assert actual_environment.get("CLAUDE_CONFIG_DIR") == str(home)
            assert actual_environment.get("HOME") == os.environ["HOME"]
            try:
                observed = metadata.observe(home, case.view.pid, sid, cwd)
            except metadata.MetadataUnknown:
                return False
            assert observed.created_at == case.view.birth
            return observed.status == "idle"

        case.wait(idle)
        case.view.probe_ready = idle
        case.action("type-fixed-context-probe", PROBE.encode())
        case.wait(lambda: ("❯" + PROBE) in "".join(case.view.screen().split()))
        assert idle()
        case.action("submit-fixed-context-probe", b"\r")
        case.wait(lambda: (output / "response-sent").is_file())
        case.wait(lambda: REPLY in case.view.screen() and idle())
        case.action("type-normal-exit", b"/exit")
        case.wait(lambda: "❯/exit" in "".join(case.view.screen().split()))
        assert idle()
        case.action("submit-normal-exit", b"\r")
        while case.view.status is None:
            case.remaining()
            case.view.pump()
        assert case.view.status == 0 and not process_alive(case.view.pid, case.view.birth)
        assert not case.target.path.exists()
        case.report.update(result="normal-context-observation", native_exit=0)
    finally:
        if case.view is not None:
            case.report["forced_cleanup"] = case.view.close()
        case.save()


def parent(input_dir, output):
    import platform

    import pytest

    from git_harness.harnesses.claude import storage
    from tests.native.claude import channel_fixture
    from tests.native.claude.capsule import merge_fixture_settings, title_reply
    from tests.support.native_isolation import enable_loopback, run_audited_client, verify_isolation
    from tests.support.offline_provider import Handler, Step, offline_provider
    from tests.support.provisioning import verify_client, verify_node
    from tests.support.workspace import Workspace

    assert sys.platform == "linux" and platform.machine() == "aarch64"
    assert Path("/.dockerenv").is_file() and Path.cwd() == PRODUCT
    enable_loopback()
    verify_isolation()
    manifest = json.loads(Path("/opt/native/manifest.json").read_text())
    verify_node(manifest["node"], sys.platform, platform.machine())
    client = manifest["clients"]["claude"]
    assert client["version"] == "2.1.358"
    verify_client(client)
    basis_path = input_dir / "basis.json"
    basis = json.loads(basis_path.read_text())
    raw = (input_dir / "native.jsonl").read_bytes()
    original_hash = hashlib.sha256(raw).digest()
    cwd = Path(basis["launch_directory"])
    home = Path(json.loads(basis["history_context"])["home"])
    sid = basis["native_source"]["session_id"]
    root = cwd.parent
    assert cwd == root / "work" and home == root / "custom-native-claude"
    assert root.is_relative_to(Path("/tmp")) and not root.exists()
    root.mkdir(parents=True, mode=0o700)
    workspace = Workspace(root)
    home.mkdir(mode=0o700)
    output.mkdir(mode=0o700)
    selected = home / storage._relative({}, cwd, sid)
    assert selected == Path(basis["selected_native_path"])
    selected.parent.mkdir(parents=True, mode=0o700)
    with selected.open("xb") as stream:
        stream.write(raw)
    selected.chmod(0o600)
    assert selected.read_bytes() == raw and os.geteuid() == 0
    environment = workspace.environment
    wire = json.loads((PRODUCT / "tests/native/claude/wire.json").read_text())
    environment.update(
        CLAUDE_CONFIG_DIR=str(home),
        PATH=str(Path(sys.executable).parent)
        + ":"
        + manifest["node"]["directory"]
        + "/bin:/usr/local/bin:/usr/bin:/bin",
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        ANTHROPIC_API_KEY="local-dummy",
        ANTHROPIC_MODEL=wire["model"],
        DISABLE_AUTOUPDATER="1",
        CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
        HTTP_PROXY="http://127.0.0.1:9",
        HTTPS_PROXY="http://127.0.0.1:9",
        ALL_PROXY="http://127.0.0.1:9",
    )
    classes = []
    original_messages = Handler._messages

    def messages(handler, request, step, sequence):
        # Persist BEFORE classification, including a refused novel request.
        with (output / f"request-{sequence}.private.json").open("x") as stream:
            json.dump(request, stream)
        try:
            with handler.server.lock:
                kind = admit(request, wire, classes)
        except (ValueError, TypeError, KeyError, AttributeError):
            (output / "unexpected-request").touch()
            return handler.reject(400, "unknown_fixed_request_shape")
        original_messages(
            handler,
            request,
            Step(text=title_reply(request) if kind == "aux-title" else REPLY),
            sequence,
        )
        if kind != "aux-title":
            (output / "response-sent").touch()

    def head(handler):
        if handler.path != "/":
            return handler.reject(404, "unknown_head_path")
        handler.body(b"", "application/json", 200)

    result = None
    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(Handler, "_messages", messages)
            patch.setattr(Handler, "do_HEAD", head, raising=False)
            with offline_provider(steps=(Step(),) * 2, max_requests=2) as provider:
                environment["ANTHROPIC_BASE_URL"] = provider.url
                merge_fixture_settings(
                    home / "settings.json",
                    {
                        "forceLoginMethod": "gateway",
                        "forceLoginGatewayUrl": provider.url,
                    },
                )
                with channel_fixture.startup(output, root, environment, patch, mac_confined=False):
                    result = run_audited_client(
                        [
                            sys.executable,
                            "-I",
                            "-B",
                            str(Path(__file__).resolve()),
                            "child",
                            client["executable"],
                            str(basis_path),
                            str(output),
                        ],
                        environment=environment,
                        cwd=cwd,
                        timeout=900,
                    )
                    (output / "child.stdout").write_bytes(result.stdout)
                    (output / "child.stderr").write_bytes(result.stderr)
                provider.assert_clean()
        state = json.loads((output / "controller.json").read_text())
        assert result.returncode == 0 and state["native_exit"] == 0
        context_classes = [kind for kind in classes if kind in {"old2", "new4"}]
        assert state["forced_cleanup"] is False and len(context_classes) == 1
        assert len(provider.requests) == len(classes) <= 2 and classes.count("aux-title") <= 1
        print(
            json.dumps(
                {
                    "observed_prior_context": context_classes[0],
                    "native_exit": 0,
                    "new_profile_reference_only": True,
                }
            )
        )
    finally:
        assert hashlib.sha256((input_dir / "native.jsonl").read_bytes()).digest() == original_hash
        (output / "classification.json").write_text(json.dumps(classes))


if __name__ == "__main__":
    if sys.argv[1] == "child":
        child(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        parent(Path(sys.argv[1]), Path(sys.argv[2]))
