"""Observed trimmed > input and complete-audit counterexample; no Native."""

import importlib
import subprocess
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    module = importlib.import_module("prompt_probe")
    for name in ("composer", "consent", "terms_controls"):
        monkeypatch.setattr(module.prior.case, name, getattr(module.prior.case, name))
    module.install()
    return module


def frame(text=""):
    return "Gemini API key\nGemini 3.8 Flash (Low)\n" + "> " + text + "\nGemini 3.8 Flash · low\n"


def test_actual_trimmed_public_marker_and_cursor(probe):
    current = frame().replace("> \n", ">\n")
    assert probe.composer(current, (2, 2), b"\x1b[?2004h")
    for changed, cursor, mode in [
        (current, (1, 2), b"\x1b[?2004h"),
        (current, (3, 2), b"\x1b[?2004h"),
        (frame("partial"), (2, 2), b"\x1b[?2004h"),
        (current.replace(">\n", "❯\n"), (2, 2), b"\x1b[?2004h"),
        (current + "> other", (2, 2), b"\x1b[?2004h"),
        (current + "Approve command?", (2, 2), b"\x1b[?2004h"),
        (current, (2, 2), b"\x1b[?2004h\x1b[?2004l"),
    ]:
        assert not probe.composer(changed, cursor, mode)


def test_real_submit_helper_uses_observed_marker_paste_readback_then_enter(probe, monkeypatch):
    seed = importlib.import_module("ready_fixture").SEED
    monkeypatch.setattr(
        probe.prior.case.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5)
    )
    view = SimpleNamespace(pid=123, birth=5, status=None, master=99, output=b"\x1b[?2004h")
    provider, state, writes = SimpleNamespace(main_ready=threading.Event()), {}, []

    def write(fd, raw):
        writes.append(raw)
        return len(raw)

    assert probe.prior.case.submit_step(view, frame(), (2, 2), provider, state, write) == "paste"
    assert not provider.main_ready.is_set()
    assert probe.prior.case.submit_step(view, frame(), (2, 2), provider, state, write) is None
    assert (
        probe.prior.case.submit_step(view, frame(seed), (2 + len(seed), 2), provider, state, write)
        == "submit"
    )
    assert writes == [b"\x1b[200~" + seed.encode() + b"\x1b[201~", b"\r"]
    assert provider.main_ready.is_set()
    assert (
        probe.prior.case.submit_step(view, frame(seed), (2 + len(seed), 2), provider, state, write)
        is None
    )


@pytest.mark.parametrize("status", [-25, 231, -9, 2])
def test_abnormal_tracer_status_cannot_be_complete(probe, status):
    assert not probe.complete_trace(b"123 connect(AF_UNIX) = 0\n", status, True)


def test_actual_prefix_counterexample_and_finite_separate_bound(probe):
    from tests.support.native_isolation import audit_network

    prefix = b"123 sendmsg(3, {msg_name={sa_family=AF_UNIX}, msg_iov=["
    audit_network(prefix.decode())  # the existing address-only parser accepts this prefix
    assert not probe.complete_trace(prefix, -25, True)
    assert not probe.complete_trace(prefix, 1, True)
    assert probe.TRACE_LIMIT == 16 * 1024 * 1024 and probe.CONTROLLER_LIMIT == 2 * 1024 * 1024
    assert not probe.complete_trace(b"x" * (probe.TRACE_LIMIT - 1) + b"\n", 0, True)
    assert probe.complete_trace(b"123 connect(AF_UNIX) = 0\n", 0, True)
    assert probe.complete_trace(
        b"123 connect(AF_UNIX) = 0\n", 1, True
    )  # UI failure, completed audit
    assert not probe.complete_trace(b"\n", 0, False)
    assert not probe.complete_trace(b"", 0, True)


def test_external_destination_still_rejected(probe):
    from tests.support.native_isolation import IsolationUnavailable, audit_network

    with pytest.raises(IsolationUnavailable):
        audit_network(
            '123 connect(3, {sa_family=AF_INET, sin_addr=inet_addr("192.0.2.1")}, 16) = -1\n'
        )


def test_host_guard_before_resource_or_native_work(probe, monkeypatch):
    monkeypatch.setattr(probe.sys, "platform", "darwin")
    with pytest.raises(AssertionError):
        probe.capsule()


@pytest.mark.parametrize(
    "status,intact,report_written,expected",
    [
        (0, True, True, "passed"),
        (1, True, True, "passed"),
        (-25, False, True, "incomplete"),
        (0, True, False, "incomplete"),
    ],
)
def test_actual_capsule_qualifies_completion_with_fake_tracer(
    probe, monkeypatch, tmp_path, status, intact, report_written, expected
):
    import json

    from tests.support import native_isolation

    output = tmp_path / "evidence"
    manifest_script = tmp_path / "prompt_probe.py"
    (tmp_path / "prompt-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(probe, "__file__", str(manifest_script))
    monkeypatch.setattr(probe.prior.case, "OUTPUT", output)
    monkeypatch.setattr(probe.prior.case, "guard", lambda: None)
    limits = []
    monkeypatch.setattr(probe.resource, "setrlimit", lambda key, value: limits.append(value))
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)

    def fake_tracer(argv, **kwargs):
        assert argv[-1] == "--controller"
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0" + (b"\n" if intact else b""))
        if report_written:
            (output / "terms.json").write_text(json.dumps({"acceptance": False}))
        return SimpleNamespace(returncode=status, stdout=b"", stderr=b"")

    monkeypatch.setattr(native_isolation, "run_audited_client", fake_tracer)
    code = probe.capsule()
    result = json.loads((output / "capsule.json").read_text())
    assert limits == [(probe.TRACE_LIMIT, probe.TRACE_LIMIT)]
    assert result["audit_status"] == expected and result["trace_complete"] is (expected == "passed")
    assert code == (status if expected == "passed" else 1)


def test_unchanged_real_controller_lowers_child_file_limit_before_native(probe, monkeypatch):
    class CapturedLimit(Exception):
        pass

    monkeypatch.setattr(probe.prior, "guard", lambda: None)
    monkeypatch.setitem(
        probe.sys.modules,
        "tests.native.claude.channel_controller",
        SimpleNamespace(View=lambda *a: pytest.fail("no Native view")),
    )

    def capture(key, value):
        assert value == (probe.CONTROLLER_LIMIT, probe.CONTROLLER_LIMIT)
        raise CapturedLimit

    monkeypatch.setattr(probe.resource, "setrlimit", capture)
    with pytest.raises(CapturedLimit):
        probe.prior.controller()
