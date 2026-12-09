"""Task-only ordinary controls of exact injection and preserved original behavior."""
import ast
import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

MODULE = runpy.run_path(str(Path(__file__).with_name("observer.py")))
SOURCE = Path(__file__).parents[3] / "works/tests/native/codex/controller.py"
pytestmark = pytest.mark.unit


def namespace(tmp_path, failure=None):
    class View:
        name = "new-a"
        status = None
        state = {"quit_echo_observed": False, "quit_enter_sent": False}

        def __init__(self):
            self.transcript = bytearray()

        def pump(self):
            self.transcript.extend(b"warning: Codex thread/read: missing optional native field sessionId\r\n")
            if failure:
                raise failure
            return marker

        def message(self, value):
            return value

        def finish(self):
            return marker

    marker = object()
    view = View()
    ns = {"OUT": tmp_path, "View": View, "active": view,
          "checkpoint": lambda *a, **kw: marker, "completed": lambda value: value}
    observer = MODULE["install"](ns)
    return ns, observer, view, marker


def test_exact_actual_controller_insertion_changes_only_one_call():
    raw = SOURCE.read_text()
    modified = MODULE["instrument"](raw)
    compile(modified, str(SOURCE), "exec")
    assert modified.replace(MODULE["PREFIX"], "", 1) == raw
    before, after = ast.parse(raw), ast.parse(modified)
    added = [n for n in after.body if isinstance(n, ast.Expr) and "task045-observer" in ast.unparse(n)]
    assert len(added) == 1
    after.body.remove(added[0])
    assert ast.dump(after) == ast.dump(before)
    # Execute the ACTUAL inserted statement, with a harmless ordinary namespace.
    calls = []
    fake = SimpleNamespace(run_path=lambda path: {"install": lambda value, root: calls.append((path, value, root))})
    ns = {"runpy": fake, "Path": Path}
    exec(MODULE["PREFIX"], ns)
    assert calls == [("/opt/task045-observer.py", ns, Path("/reports/task045-codex-observation"))]
    with pytest.raises(ValueError):
        MODULE["instrument"](modified)


def test_actual_wrapper_preserves_return_and_original_input(tmp_path):
    ns, observer, view, marker = namespace(tmp_path)
    assert view.pump() is marker
    assert view.message(marker) is marker
    assert view.finish() is marker
    assert ns["completed"](marker) is marker
    root = tmp_path / "bootstrap-observation"
    assert (root / "new-a-latest.bin").read_bytes() == bytes(view.transcript)
    events = [json.loads(v) for v in (root / "events.jsonl").read_text().splitlines()]
    assert sum(bool(v["warning_lines"]) for v in events) == 1
    assert observer.events <= 256


def test_actual_wrapper_reraises_same_error_after_current_capture(tmp_path):
    failure = RuntimeError("PRIVATE_DIAGNOSTIC")
    ns, observer, view, _ = namespace(tmp_path, failure)
    with pytest.raises(RuntimeError) as error:
        view.pump()
    assert error.value is failure
    row = json.loads((tmp_path / "bootstrap-observation/current.json").read_text())
    assert row["error_class"] == "RuntimeError"
    assert "PRIVATE_DIAGNOSTIC" not in json.dumps(row)


def test_before_cleanup_export_survives_later_cleanup_and_event_bound(tmp_path):
    ns, observer, view, marker = namespace(tmp_path)
    view.pump()
    observer.events = 256
    assert ns["checkpoint"](tmp_path, "controller", "before_cleanup_export", report={}) is marker
    raw = bytes(view.transcript)
    view.transcript.clear()
    ns["checkpoint"](tmp_path, "controller", "cleanup")
    root = tmp_path / "bootstrap-observation"
    assert (root / "phase-before_cleanup_export-new-a.bin").read_bytes() == raw
    assert json.loads((root / "phase-before_cleanup_export.json").read_text())["phase"] == "before_cleanup_export"


def test_external_export_survives_original_temporary_evidence_cleanup(tmp_path):
    import shutil
    ns, _, view, marker = namespace(tmp_path / "temporary")
    ns["OUT"].mkdir()
    observer = MODULE["Observer"](ns, tmp_path / "persisted")
    view.pump()
    observer.phase = "before_cleanup_export"
    observer.snapshot("checkpoint", view)
    shutil.rmtree(ns["OUT"])
    assert (tmp_path / "persisted/phase-before_cleanup_export-new-a.bin").read_bytes() == bytes(view.transcript)


def test_diagnostic_write_failure_cannot_change_return_or_original_error(tmp_path):
    ns, observer, view, marker = namespace(tmp_path / "notdir")
    (tmp_path / "notdir").write_text("blocked")
    assert view.pump() is marker
    original = KeyboardInterrupt()
    def raises():
        raise original
    with pytest.raises(KeyboardInterrupt) as error:
        observer.wrap(raises, "ordinary")()
    assert error.value is original
