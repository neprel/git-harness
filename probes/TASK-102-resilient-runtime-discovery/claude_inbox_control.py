"""One dispositioned inbox observation; no product transport implementation."""

import json
import os
import shlex
import socket
import stat
import sys
import tempfile
import time
from pathlib import Path

PROBE = "TASK102_INBOX_SOCKET_PROBE"
REPLY = "TASK102_INBOX_FIXED_REPLY"
SID = "42000000-0000-4000-8000-000000000102"
PRODUCT = Path("/workspace/works")


def private_json(path, value):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        json.dump(value, stream)


def candidate():
    return (
        json.dumps(
            {"type": "user", "message": {"role": "user", "content": PROBE}},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n"
    ).encode()


def hook_capture(path, raw, environment):
    if len(raw) > 65536:
        raise ValueError("hook input exceeds bound")
    value = json.loads(raw)
    capture = {
        "session_id": value["session_id"],
        "cwd": value["cwd"],
        "socket": environment["CLAUDE_CODE_MESSAGING_SOCKET"],
    }
    if any(type(v) is not str or not v for v in capture.values()):
        raise ValueError("hook capture is incomplete")
    # Publish this one observation whole; no token or full hook/environment copy.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(json.dumps(capture).encode())
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink()


def selected_capture(value, sid, cwd):
    if (
        set(value) != {"session_id", "cwd", "socket"}
        or value["session_id"] != sid
        or value["cwd"] != str(cwd)
    ):
        raise ValueError("capture differs from selected Native session")
    address = value["socket"]
    if type(address) is not str or not address.startswith("/") or "\0" in address:
        raise ValueError("Native socket address is invalid")
    return address


def one_submission(address, guard, output, connect=socket.socket):
    facts = {"attempted": False, "write_complete": False, "response_end": "unavailable"}
    response = bytearray()
    primary = None
    try:
        guard()
        with connect(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(5)
            client.connect(address)
            guard()
            facts["attempted"] = True
            client.sendall(candidate())
            facts["write_complete"] = True
            client.shutdown(socket.SHUT_WR)
            try:
                while len(response) <= 4096:
                    raw = client.recv(4097 - len(response))
                    if not raw:
                        facts["response_end"] = "eof"
                        break
                    response.extend(raw)
                else:
                    facts["response_end"] = "overbound"
            except TimeoutError:
                facts["response_end"] = "timeout"
            facts["response_bytes"] = len(response)
    except Exception as error:
        primary = error
        raise
    finally:
        try:
            fd = os.open(
                output / "socket-response.private.bin", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600
            )
            with os.fdopen(fd, "wb") as stream:
                stream.write(response)
            private_json(output / "socket-result.private.json", facts)
        except Exception:
            if primary is None:
                raise
    return facts  # Transport observation only, never a model-completion receipt.


def classify(request, wire):
    from tests.native.claude.capsule import (
        TITLE_TOOLS_PREFIX,
        complete_system_reminder,
        title_reply,
    )

    if request.get("model") != wire["model"]:
        raise ValueError("wrong fixed model")
    messages = request.get("messages")
    if not isinstance(messages, list) or len(messages) != 1 or messages[0].get("role") != "user":
        raise ValueError("unknown inbox request roles")
    blocks = messages[0].get("content")
    if (
        not isinstance(blocks, list)
        or not blocks
        or any(
            not isinstance(b, dict) or b.get("type") != "text" or type(b.get("text")) is not str
            for b in blocks
        )
    ):
        raise ValueError("unknown inbox content")
    title = TITLE_TOOLS_PREFIX + "\n" + wire["title_template"].format(payload=PROBE)
    if blocks == [{"type": "text", "text": title}]:
        title_reply(request)
        return "title"
    context, payload = blocks[:-1], blocks[-1]
    prefixes = wire["main_context_prefixes"]
    if payload != {"type": "text", "text": PROBE} or not any(
        len(context) == len(indices)
        and all(
            complete_system_reminder(b["text"]) and b["text"].startswith(prefixes[i])
            for b, i in zip(context, indices, strict=True)
        )
        for indices in (tuple(range(8)), (6, 7))
    ):
        raise ValueError("unknown inbox context")
    return "main"


def flags_off(environment):
    # startup() removes these for Channels; restore them BEFORE this observation.
    environment.update(DISABLE_TELEMETRY="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")


def child(binary, output):
    import psutil

    from git_harness.harnesses.claude import metadata, storage
    from git_harness.session import Target
    from tests.native.claude import controller
    from tests.native.claude.capsule import merge_fixture_settings
    from tests.native.claude.channel_controller import Scenario, View, process_alive
    from tests.support.native_isolation import verify_isolation

    verify_isolation()
    assert os.environ.get("DISABLE_TELEMETRY") == "1"
    assert os.environ.get("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC") == "1"
    assert "UDS_INBOX" not in os.environ
    output = Path(output)
    home, cwd = storage.native_home(os.environ), Path.cwd()
    target = Target(cwd / "inbox-observation.json", cwd)
    prep_sid, decision = controller.prepare_native_project(target, home, output / "preparation")
    assert prep_sid != SID
    capture = output / "address.private.json"
    command = shlex.join(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "hook", str(capture)]
    )
    merge_fixture_settings(
        home / "settings.json",
        {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": command}]}]}},
    )
    assert controller.native_project_config(home, os.environ).read_bytes() == decision
    case = Scenario(output, str(binary))
    case.target = target
    deadline = time.monotonic() + controller.DEFAULT_TIMEOUT
    original_remaining = case.remaining

    def remaining(*args):
        if time.monotonic() >= deadline:
            raise TimeoutError("bounded inbox observation expired")
        return original_remaining(*args)

    case.remaining = remaining
    try:
        case.view = View([str(binary), "--session-id", SID], dict(os.environ), cwd)
        assert case.onboard(ordinary=True) is True

        def idle():
            process = psutil.Process(case.view.pid)
            assert process.create_time() == case.view.birth and process.cwd() == str(cwd)
            assert Path(process.exe()).resolve() == Path(binary).resolve()
            assert process.uids().real == os.geteuid()
            assert process.environ().get("CLAUDE_CONFIG_DIR") == str(home)
            try:
                observed = metadata.observe(home, case.view.pid, SID, cwd)
            except metadata.MetadataUnknown:
                return False
            return observed.created_at == case.view.birth and observed.status == "idle"

        case.wait(lambda: capture.is_file() and idle())
        assert all(p.pid != case.view.pid for p in psutil.Process().parents())
        raw_capture = capture.read_bytes()
        address = selected_capture(json.loads(raw_capture), SID, cwd)
        path = Path(address)
        stamp = path.stat()
        assert (
            path.resolve() == path and stat.S_ISSOCK(stamp.st_mode) and stamp.st_uid == os.geteuid()
        )

        def guard():
            assert capture.read_bytes() == raw_capture and idle()
            current = path.stat()
            assert (current.st_dev, current.st_ino, current.st_uid) == (
                stamp.st_dev,
                stamp.st_ino,
                stamp.st_uid,
            )
            assert case.view.status is None

        facts = one_submission(address, guard, output)
        case.report["socket_observation"] = facts
        assert facts["write_complete"] and facts["response_end"] != "overbound"
        case.wait(lambda: (output / "response-sent").is_file())
        case.wait(lambda: REPLY in case.view.screen() and idle())
        case.action("type-normal-exit", b"/exit")
        case.wait(lambda: "❯/exit" in "".join(case.view.screen().split()))
        assert idle()
        case.action("submit-normal-exit", b"\r")
        while case.view.status is None:
            remaining()
            case.view.pump()
        assert case.view.status == 0 and not process_alive(case.view.pid, case.view.birth)
        assert not target.path.exists() and not (cwd / ".mcp.json").exists()
        case.report["native_exit"] = 0
        selected = home / storage._relative({}, cwd, SID)
        assert selected.is_file() and not selected.is_symlink()
        before = selected.stat()
        with selected.open("rb") as stream:
            raw = stream.read(4 * 1024**2 + 1)
        after = selected.stat()
        assert 0 < len(raw) <= 4 * 1024**2
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
            after.st_dev,
            after.st_ino,
            after.st_size,
            after.st_mtime_ns,
        )
        fd = os.open(output / "native.private.jsonl", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
        from git_harness.harnesses.claude.history import decode

        snapshot = decode(raw, SID)
        assert [(e.role.value, e.content.text) for e in snapshot.events] == [
            ("user", PROBE),
            ("assistant", REPLY),
        ]
        case.report.update(result="inbox-observation", persisted_pair=True)
    finally:
        if case.view is not None:
            case.report["forced_cleanup"] = case.view.close()
        case.save()


def parent(output):
    import platform

    import pytest

    from tests.native.claude import channel_fixture
    from tests.native.claude.capsule import merge_fixture_settings, title_reply
    from tests.support.native_isolation import enable_loopback, run_audited_client, verify_isolation
    from tests.support.offline_provider import Handler, Step, offline_provider
    from tests.support.provisioning import verify_client, verify_node
    from tests.support.workspace import Workspace

    assert (
        sys.platform == "linux" and platform.machine() == "aarch64" and Path("/.dockerenv").exists()
    )
    enable_loopback()
    verify_isolation()
    manifest = json.loads(Path("/opt/native/manifest.json").read_text())
    verify_node(manifest["node"], sys.platform, platform.machine())
    client = manifest["clients"]["claude"]
    assert client["version"] == "2.1.358"
    verify_client(client)
    output = Path(output)
    output.mkdir(mode=0o700)
    classes = []
    original_messages = Handler._messages
    wire = json.loads((PRODUCT / "tests/native/claude/wire.json").read_text())

    def messages(handler, request, step, sequence):
        private_json(output / f"request-{sequence}.private.json", request)
        try:
            with handler.server.lock:
                kind = classify(request, wire)
                if kind in classes:
                    raise ValueError("duplicate request")
                classes.append(kind)
        except (ValueError, TypeError, KeyError, AttributeError):
            (output / "unexpected-request").touch()
            return handler.reject(400, "unknown_fixed_request_shape")
        original_messages(
            handler,
            request,
            Step(text=title_reply(request) if kind == "title" else REPLY),
            sequence,
        )
        if kind == "main":
            (output / "response-sent").touch()

    def head(handler):
        if handler.path != "/":
            return handler.reject(404, "unknown_head_path")
        handler.body(b"", "application/json", 200)

    with tempfile.TemporaryDirectory(prefix="task102-inbox-", dir="/tmp") as directory:
        root = Path(directory)
        workspace = Workspace(root)
        (workspace.bin / "claude").symlink_to(client["executable"])
        home = root / "custom-native-claude"
        home.mkdir(mode=0o700)
        environment = workspace.environment
        environment.update(
            CLAUDE_CONFIG_DIR=str(home),
            PATH=str(workspace.bin)
            + ":"
            + str(Path(sys.executable).parent)
            + ":"
            + manifest["node"]["directory"]
            + "/bin:/usr/local/bin:/usr/bin:/bin",
            ANTHROPIC_API_KEY="local-dummy",
            ANTHROPIC_MODEL=wire["model"],
            TERM="xterm-256color",
            LANG="C.UTF-8",
            LC_ALL="C.UTF-8",
            DISABLE_AUTOUPDATER="1",
            CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
            HTTP_PROXY="http://127.0.0.1:9",
            HTTPS_PROXY="http://127.0.0.1:9",
            ALL_PROXY="http://127.0.0.1:9",
        )
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(Handler, "_messages", messages)
            patch.setattr(Handler, "do_HEAD", head, raising=False)
            with offline_provider(steps=(Step(),) * 2, max_requests=2) as provider:
                environment["ANTHROPIC_BASE_URL"] = provider.url
                merge_fixture_settings(
                    home / "settings.json",
                    {"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider.url},
                )
                with channel_fixture.startup(output, root, environment, patch, mac_confined=False):
                    flags_off(environment)
                    result = run_audited_client(
                        [
                            sys.executable,
                            "-I",
                            "-B",
                            str(Path(__file__).resolve()),
                            "child",
                            client["executable"],
                            str(output),
                        ],
                        environment=environment,
                        cwd=workspace.work,
                        timeout=900,
                    )
                    (output / "child.stdout").write_bytes(result.stdout)
                    (output / "child.stderr").write_bytes(result.stderr)
                private_json(
                    output / "provider.private.json",
                    {
                        "classes": classes,
                        "requests": len(provider.requests),
                        "rejections": provider.rejections,
                    },
                )
                provider.assert_clean()
        state = json.loads((output / "controller.json").read_text())
        assert (
            result.returncode == 0
            and state["native_exit"] == 0
            and state["forced_cleanup"] is False
        )
        assert (
            classes.count("main") == 1
            and classes.count("title") <= 1
            and len(classes) == len(provider.requests) <= 2
        )
        print(
            json.dumps(
                {
                    "native_exit": 0,
                    "receiving_turn": True,
                    "submission_complete": state["socket_observation"]["write_complete"],
                }
            )
        )


if __name__ == "__main__":
    if PRODUCT.is_dir():
        sys.path.insert(0, str(PRODUCT))
    if sys.argv[1] == "hook":
        hook_capture(Path(sys.argv[2]), sys.stdin.buffer.read(65537), os.environ)
    elif sys.argv[1] == "child":
        child(sys.argv[2], Path(sys.argv[3]))
    elif sys.argv[1] == "parent":
        parent(Path(sys.argv[2]))
    else:
        raise ValueError("unknown research operation")
