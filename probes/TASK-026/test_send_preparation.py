"""Existing-TUI native send fixture/controller proofs, no Native execution."""

import importlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    return importlib.import_module("send_fixture"), importlib.import_module("send_probe")


def body(f, second=False):
    content = [{"role": "user", "parts": [{"text": f.SEED}]}]
    if second:
        content.extend(
            [
                {"role": "model", "parts": [{"text": f.REPLY}]},
                {"role": "user", "parts": [{"text": f.SECOND}]},
            ]
        )
    return {"contents": content}


def test_second_turn_requires_original_context_and_unique_new_user(modules):
    f, _ = modules
    f.validate_seed(body(f), 0)
    f.validate_seed(body(f, True), 1)
    for value in (
        body(f),
        {"contents": body(f, True)["contents"][1:]},
        {"contents": body(f, True)["contents"] + [{"role": "user", "parts": [{"text": f.SECOND}]}]},
    ):
        with pytest.raises(ValueError):
            f.validate_seed(value, 1)
    assert f.candidate(f.SECOND_REPLY)["candidates"][0]["content"]["parts"] == [
        {"text": f.SECOND_REPLY}
    ]


def test_real_mock_two_main_and_finite_negative_budget(modules):
    import urllib.error
    import urllib.request

    f, _ = modules

    def post(server, path, value):
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + path,
            data=json.dumps(value).encode(),
            headers={"x-goog-api-key": f.KEY, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=2) as result:
                return result.status, json.load(result)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    with f.fixture() as server:
        server.main_ready.set()
        assert post(server, f.PREFIX + ":generateContent", body(f))[0] == 200
        server.send_ready.set()
        status, value = post(server, f.PREFIX + ":generateContent", body(f, True))
        assert (
            status == 200
            and value["candidates"][0]["content"]["parts"][0]["text"] == f.SECOND_REPLY
        )
        for marker in (f.SEED, f.SEED, f.SECOND, f.SECOND):
            assert (
                post(server, f.AUX, {"contents": [{"role": "user", "parts": [{"text": marker}]}]})[
                    0
                ]
                == 400
            )
        assert server.auxiliary == 4 and server.auxiliary_turns == [2, 2]
        assert not server.refused.is_set() and all(
            row["purpose"] == "unknown" for row in server.negative
        )
        assert post(server, f.AUX, body(f))[0] == 400 and server.refused.is_set()


def test_second_main_not_ready_before_owned_send(modules):
    import urllib.error
    import urllib.request

    f, _ = modules
    with f.fixture() as server:
        server.main_ready.set()
        for second in (False, True):
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + f.PREFIX + ":generateContent",
                data=json.dumps(body(f, second)).encode(),
                headers={"x-goog-api-key": f.KEY, "Content-Type": "application/json"},
            )
            if not second:
                with urllib.request.urlopen(request, timeout=2) as response:
                    assert response.status == 200
            else:
                with pytest.raises(urllib.error.HTTPError) as caught:
                    urllib.request.urlopen(request, timeout=2)
                assert caught.value.code == 400
        assert server.main == 1 and server.refused.is_set()


def test_actual_controller_sends_once_after_first_stop_then_requires_second_tui_and_history(
    modules, monkeypatch, tmp_path
):
    from contextlib import contextmanager

    from git_harness.harnesses.antigravity import native

    f, probe = modules
    sid = "11111111-2222-4333-8444-555555555555"
    root = tmp_path / "profile"
    output = tmp_path / "out"
    output.mkdir()
    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    calls = []
    sent = []

    def history():
        return {
            "steps": [
                {"idx": i, "synthetic": [row]}
                for i, row in enumerate(probe.expected_turns()[: 4 if sent else 2])
            ]
        }

    monkeypatch.setattr(importlib.import_module("send_history"), "snapshot", lambda path: history())

    def event(name, num):
        (output / f"hook-{name}-{num}.json").write_text(
            json.dumps(
                {
                    "event": name,
                    "origin_verified": True,
                    "conversation_id": sid,
                    "fully_idle": True,
                    "execution_num": num,
                }
            )
        )

    class Renderer:
        def capture(self):
            return "> \n" + f.SECOND + "\n" + f.SECOND_REPLY if sent else "> "

    class View:
        status, pid, birth = None, 100, 5
        output = bytearray()
        renderer = Renderer()

        def __init__(self, argv, env, cwd):
            assert env["ANTIGRAVITY_SERVER_CSRF_TOKEN"] == env["ANTIGRAVITY_CSRF_TOKEN"]
            event("SessionStart", 1)
            event("Stop", 1)

        def pump(self):
            pass

        def screen(self):
            return self.renderer.capture()

        def close(self):
            self.status = -9
            return True

    server = SimpleNamespace(
        server_port=1,
        main=1,
        discovery=0,
        requests=[],
        rejected=[],
        negative=[],
        send_ready=SimpleNamespace(set=lambda: None),
        refused=SimpleNamespace(is_set=lambda: False),
    )

    @contextmanager
    def fixture():
        yield server

    monkeypatch.setitem(
        probe.sys.modules,
        "ready_fixture",
        SimpleNamespace(KEY="dummy", REPLY=f.REPLY, SELECTOR=f.SELECTOR, fixture=fixture),
    )
    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )
    monkeypatch.setattr(probe, "consent", lambda *a: None)
    monkeypatch.setattr(probe, "composer_candidate", lambda *a: True)
    monkeypatch.setattr(probe, "read_cursor", lambda *a: (2, 0))
    monkeypatch.setattr(probe, "submit_step", lambda *a: None)

    def invoke(target, command, timeout, **kwargs):
        calls.append(command)
        assert target.session_id == sid and target.owner == kwargs["expected_owner"]
        assert command == "send-message" and kwargs["message"] == f.SECOND and timeout == 1.5
        sent.append(True)
        server.main = 2
        event("Stop", 2)
        return native.Result(True, True, 0, {})

    monkeypatch.setattr(native, "invoke", invoke)
    assert probe.controller() == 0 and calls == ["send-message"]
    result = json.loads((output / "terms.json").read_text())
    assert result["completed_send_turn"] and result["saw_api_user"] and result["saw_api_reply"]
    assert result["native_prefix_same"] and result["forced"] and result["exit"] == -9


@pytest.mark.parametrize("missing", [None, "api", "history", "ui", "identity"])
def test_capsule_does_not_confuse_native_ack_with_completed_existing_tui_turn(
    modules, monkeypatch, tmp_path, missing
):
    from tests.support import native_isolation

    f, probe = modules
    output = tmp_path / "out"
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "send_probe.py"))
    (tmp_path / "send-r1-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    observation = {
        "native_send": {
            "attempted": True,
            "result": {"ok": missing != "api"},
            "stop": {"fully_idle": True},
        },
        "completed_send_turn": True,
        "saw_api_user": missing != "ui",
        "saw_api_reply": True,
        "verified_ids": ["current"] if missing != "identity" else ["current", "other"],
        "history": {
            "steps": [
                {"synthetic": [row]}
                for row in probe.expected_turns()[: 2 if missing == "history" else 4]
            ]
        },
    }

    def audited(argv, **kwargs):
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(json.dumps(observation))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    assert probe.capsule() == (0 if missing is None else 1)
    result = json.loads((output / "capsule.json").read_text())
    assert result["acceptance"] is False and result["audit_status"] == "passed"
