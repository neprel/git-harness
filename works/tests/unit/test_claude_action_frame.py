"""An unstable read delays one finite action; it never retries a terminal write."""

from types import SimpleNamespace

import pytest

from tests.native.claude import channel_controller as module


@pytest.mark.parametrize("mode", ["ready", "wrong", "ended", "changed", "unknown", "timeout"])
def test_action_waits_only_empty_then_checks_echo_and_exact_native(tmp_path, monkeypatch, mode):
    writes, pumps, budgets = [], [], []
    frames = iter(["", "", "❯ /exit" if mode != "wrong" else "permission modal"])
    view = SimpleNamespace(
        pid=42,
        birth=1,
        status=None,
        screen=lambda: next(frames),
        write=lambda raw: writes.append(raw),
    )
    case = module.Scenario(tmp_path, "/unused-native")
    case.view = view
    case.save = lambda: None

    def pump():
        pumps.append(1)
        if mode == "ended":
            view.status = 0
        if mode == "changed":
            view.birth = 2

    def remaining():
        budgets.append(1)
        if mode == "timeout":
            raise TimeoutError("existing fixture budget exhausted")

    view.pump = pump
    case.remaining = remaining
    monkeypatch.setattr(module, "process_alive", lambda *a: None if mode == "unknown" else True)

    def predicate(frame):
        return "❯/exit" in "".join(frame.split())

    if mode == "ready":
        case.action("submit-native-exit", b"\r", expected=predicate)
        assert writes == [b"\r"] and len(pumps) == len(budgets) == 2
        assert len(case.report["actions"]) == 1
        assert (tmp_path / "screen-submit-native-exit.txt").read_text() == "❯ /exit"
    else:
        with pytest.raises((RuntimeError, TimeoutError)):
            case.action("submit-native-exit", b"\r", expected=predicate)
        assert not writes and not case.report["actions"]
        assert not (tmp_path / "screen-submit-native-exit.txt").exists()
