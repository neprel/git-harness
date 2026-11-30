"""Synthetic HTTP/current-frame/PTY-boundary checks; no Native or renderer process."""

import http.client
import importlib
import json
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no subprocess"))
    return tuple(importlib.import_module("ready_" + x) for x in ("fixture", "probe"))


def request(server, fixture, *, path=None, body=None, key=None, method="POST", host=None):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    try:
        headers = {"x-goog-api-key": key or fixture.KEY, "Content-Type": "application/json"}
        if host:
            headers["Host"] = host
        connection.request(
            method,
            path or fixture.PREFIX + ":streamGenerateContent?alt=sse",
            json.dumps(
                body
                if body is not None
                else {"contents": [{"role": "user", "parts": [{"text": fixture.SEED}]}]}
            ),
            headers,
        )
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def screen(fixture, expected=""):
    return "Gemini API key\n" + fixture.LABEL + "\n❯ " + expected + "\n"


def view_for(fixture):
    return SimpleNamespace(pid=123, birth=5, status=None, master=99, output=b"\x1b[?2004h")


def test_normal_settings_argv_source_and_guard(modules, monkeypatch):
    _, probe = modules
    assert probe.settings() == {"modelProvider": "gemini"}
    source = Path(probe.__file__).read_text()
    assert '[str(CLIENT), "--model", SELECTOR]' in source
    assert "--prompt-interactive" not in source and "customModelsConfig" not in source
    monkeypatch.setattr(probe.sys, "platform", "darwin")
    with pytest.raises(AssertionError):
        probe.controller()


def test_main_needs_submission_and_exact_single_reply(modules):
    fixture, _ = modules
    with fixture.fixture() as server:
        assert request(server, fixture)[0] == 400
        assert server.main == 0 and server.refused.is_set()
    with fixture.fixture() as server:
        server.main_ready.set()
        status, raw = request(server, fixture)
        assert status == 200 and fixture.REPLY.encode() in raw
        assert server.main == 1 and request(server, fixture)[0] == 400
        assert fixture.SEED not in json.dumps(server.requests)
        assert server.requests[0]["structure"]["has_seed"]


@pytest.mark.parametrize("change", ["path", "query", "key", "seed", "role", "host", "method"])
def test_unknown_never_positive(modules, change):
    fixture, _ = modules
    args = {
        "path": {"path": "/v1beta/models/gemini-3.8-flash-low:generateContent"},
        "query": {"path": fixture.PREFIX + ":streamGenerateContent?key=secret"},
        "key": {"key": "wrong"},
        "seed": {"body": {"contents": []}},
        "role": {"body": {"contents": [{"role": "model", "parts": [{"text": fixture.SEED}]}]}},
        "host": {"host": "external.invalid"},
        "method": {"method": "PUT"},
    }[change]
    with fixture.fixture() as server:
        server.main_ready.set()
        assert request(server, fixture, **args)[0] == 400
        assert server.main == 0 and not server.requests and server.refused.is_set()


@pytest.mark.parametrize("seed", [False, True])
def test_known_negative_structural_privacy_not_model_reply(modules, seed):
    fixture, _ = modules
    body = {
        "contents": [
            {"role": "user", "parts": [{"text": fixture.SEED if seed else "private native text"}]}
        ],
        "systemInstruction": {"parts": [{"text": "private system text"}]},
        "private key text": {"text": "private unknown text"},
    }
    with fixture.fixture() as server:
        status, raw = request(server, fixture, path=fixture.AUX + "?alt=sse", body=body)
        assert status == 400 and b"candidates" not in raw
        assert server.main == 0 and server.auxiliary == 1 and not server.refused.is_set()
        record = server.negative[0]
        assert record["structure"]["has_seed"] is seed
        assert record["purpose"] == "unknown" and record["query_keys"] == ["alt"]
        assert "private" not in json.dumps(server.negative) and fixture.KEY not in json.dumps(
            server.negative
        )
        server.main_ready.set()
        assert request(server, fixture)[0] == 200
        assert request(server, fixture, path=fixture.AUX)[0] == 400 and server.refused.is_set()
        assert server.auxiliary == 1 and server.main == 1


@pytest.mark.parametrize("extra", ["?alt=json", "?alt=sse&alt=sse", "?key=secret"])
def test_unknown_auxiliary_query_aborts_without_classification(modules, extra):
    fixture, _ = modules
    with fixture.fixture() as server:
        assert request(server, fixture, path=fixture.AUX + extra)[0] == 400
        assert server.refused.is_set() and not server.negative and server.auxiliary == 0
        assert "secret" not in json.dumps(server.rejected)


def test_shared_atomic_main_and_negative_budgets(modules):
    fixture, _ = modules
    with fixture.fixture() as server, ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda _: request(server, fixture, path=fixture.AUX), range(2)))
        assert server.auxiliary == 1 and len(server.negative) == 1 and server.refused.is_set()
    with fixture.fixture() as server, ThreadPoolExecutor(max_workers=2) as pool:
        server.main_ready.set()
        statuses = list(pool.map(lambda _: request(server, fixture)[0], range(2)))
        assert sorted(statuses) == [200, 400] and server.main == 1


def test_composer_exact_current_cursor_mode_and_safe_state(modules):
    fixture, probe = modules
    frame = screen(fixture)
    assert probe.composer(frame, (2, 2), b"\x1b[?2004h")
    for changed, cursor, output in [
        (frame, (1, 2), b"\x1b[?2004h"),
        (frame, (2, 1), b"\x1b[?2004h"),
        (frame, (2, 2), b"\x1b[?2004h\x1b[?2004l"),
        (frame.replace(fixture.LABEL, "Gemini other"), (2, 2), b"\x1b[?2004h"),
        (frame + "❯ other", (2, 2), b"\x1b[?2004h"),
        (frame.replace("❯ ", "❯ existing input"), (2, 2), b"\x1b[?2004h"),
        (frame + "Approve command?", (2, 2), b"\x1b[?2004h"),
        (frame + "Choose your color scheme", (2, 2), b"\x1b[?2004h"),
    ]:
        assert not probe.composer(changed, cursor, output)


def test_one_paste_readback_separate_enter_no_hook_prerequisite(modules, monkeypatch):
    fixture, probe = modules
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    view, state, writes = view_for(fixture), {}, []
    provider = SimpleNamespace(main_ready=threading.Event())

    def write(fd, raw):
        writes.append((fd, raw))
        return len(raw)

    assert probe.submit_step(view, screen(fixture), (2, 2), provider, state, write) == "paste"
    assert writes == [(99, b"\x1b[200~" + fixture.SEED.encode() + b"\x1b[201~")]
    assert not provider.main_ready.is_set()
    assert probe.submit_step(view, screen(fixture), (2, 2), provider, state, write) is None
    frame = screen(fixture, fixture.SEED)
    cursor = (2 + len(fixture.SEED), 2)
    assert probe.submit_step(view, frame, cursor, provider, state, write) == "submit"
    assert writes[-1] == (99, b"\r") and len(writes) == 2 and provider.main_ready.is_set()
    assert probe.submit_step(view, frame, cursor, provider, state, write) is None
    assert len(state["observations"]) == 2 and fixture.SEED not in json.dumps(state)


def test_no_seed_for_unknown_frame_or_changed_parent(modules, monkeypatch):
    fixture, probe = modules
    view, state = view_for(fixture), {}
    provider = SimpleNamespace(main_ready=threading.Event())

    def write(*args):
        pytest.fail("unexpected input")

    assert probe.submit_step(view, "unknown", (0, 0), provider, state, write) is None
    assert not state
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 6))
    with pytest.raises(ValueError):
        probe.submit_step(view, screen(fixture), (2, 2), provider, state, write)
    assert not state and not provider.main_ready.is_set()


def test_partial_paste_is_recorded_before_failure_no_submit(modules, monkeypatch):
    fixture, probe = modules
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    provider, state = SimpleNamespace(main_ready=threading.Event()), {}
    with pytest.raises(OSError):
        probe.submit_step(view_for(fixture), screen(fixture), (2, 2), provider, state, lambda *a: 1)
    assert state["pasted"] and "submitted" not in state and not provider.main_ready.is_set()


def test_partial_paste_never_retried_even_if_later_frame_matches(modules, monkeypatch):
    fixture, probe = modules
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    provider, state, view = SimpleNamespace(main_ready=threading.Event()), {}, view_for(fixture)
    with pytest.raises(OSError):
        probe.submit_step(view, screen(fixture), (2, 2), provider, state, lambda *a: 1)

    def forbidden(*args):
        pytest.fail("no retry after partial input")

    assert (
        probe.submit_step(
            view,
            screen(fixture, fixture.SEED),
            (2 + len(fixture.SEED), 2),
            provider,
            state,
            forbidden,
        )
        is None
    )
    assert not provider.main_ready.is_set()
