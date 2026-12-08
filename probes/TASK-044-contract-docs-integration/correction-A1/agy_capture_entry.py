"""Private full-selection capture; no new terminal queries, waits or oracle."""

import hashlib
import json
import runpy
import sys
from pathlib import Path

HELPERS = r'''
_task044_enabled = "--delivery-only" in sys.argv
_task044_views = []


def _task044_record(view, kind, **facts):
    if not _task044_enabled:
        return
    try:
        if len(view._task044_events) >= 8192:
            view._task044_overflow = True
            return  # Diagnostic overflow never changes original control flow.
        view._task044_events.append({"kind": kind, "time_ns": time.monotonic_ns(),
                                     "offset": len(view.output), **facts})
    except Exception:
        pass


def _task044_export():
    import hashlib as _hash
    directory = Path("/tmp/task044-agy-capture")
    directory.mkdir(mode=0o700, exist_ok=True)
    index = []
    for number, view in enumerate(_task044_views):
        raw = bytes(view.output[:2 * 1024 * 1024])
        stem = "view-" + str(number)
        directory.joinpath(stem + ".bin").write_bytes(raw)
        directory.joinpath(stem + "-events.json").write_text(json.dumps(view._task044_events, indent=2) + "\n")
        directory.joinpath(stem + "-frames.json").write_text(json.dumps(view._task044_marker_frames, indent=2) + "\n")
        index.append({"stem": stem, "pid": view.pid, "birth": view.birth,
                      "bytes": len(raw), "sha256": _hash.sha256(raw).hexdigest(),
                      "stream_complete": len(view.output) <= 2 * 1024 * 1024,
                      "diagnostic_record_overflow": view._task044_overflow})
    directory.joinpath("index.json").write_text(json.dumps(index, indent=2) + "\n")


'''

changes = {}
p = Path("tests/native/claude/channel_controller.py")
original = p.read_text()
modified = original.replace("class View:", HELPERS + "class View:", 1)
needle = "        self.renderer = Renderer(environment)"
assert modified.count(needle) == 1
modified = modified.replace(needle, needle + r'''
        self._task044_events, self._task044_marker_frames = [], {}
        self._task044_overflow = False
        self.renderer._task044_view = self
        if _task044_enabled:
            _task044_views.append(self)
''')
needle = "            self.output.extend(raw)"
assert modified.count(needle) == 1
modified = modified.replace(needle, needle + r'''
            if raw:
                _task044_record(self, "chunk", start=len(self.output) - len(raw), length=len(raw))
''')
needle = "            self.renderer.feed(raw)"
assert modified.count(needle) == 1
modified = modified.replace(needle, needle + r'''
            if raw:
                _task044_record(self, "feed_return")
''')
needle = r'                os.write(self.master, f"\x1b[{y + 1};{x + 1}R".encode())'
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
                _task044_reply = f"\x1b[{y + 1};{x + 1}R".encode()
                _task044_written = os.write(self.master, _task044_reply)
                _task044_record(self, "dsr_reply", query_index=self.answered_dsr,
                                cursor=[x, y], reply_hex=_task044_reply.hex(), written=_task044_written)
''')
needle = "        return x, y"
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
        _task044_view = getattr(self, "_task044_view", None)
        if _task044_view is not None:
            _task044_record(_task044_view, "cursor_return", cursor=[x, y])
''' + needle)
compile(modified, str(p), "exec")
p.write_text(modified)
changes[str(p)] = {"before": hashlib.sha256(original.encode()).hexdigest(), "after": hashlib.sha256(modified.encode()).hexdigest()}

p = Path("tests/native/antigravity/controller.py")
original = p.read_text()
needle = "        rendered = rendered_trigger_reply(marker, frame)"
assert original.count(needle) == 1
modified = original.replace(needle, needle + r'''
        try:
            _task044_key = "watch" if marker == wire.WATCH_REPLY else "timer" if marker == wire.TIMER_REPLY else None
            if _task044_key is not None:
                self.view._task044_marker_frames[_task044_key] = {
                    "stream_offset": len(self.view.output), "frame": frame,
                    "rendered": rendered, "time_ns": time.monotonic_ns(),
                    "answered_dsr": self.view.answered_dsr,
                }
        except Exception:
            pass
''')
needle = "                assert os.write(self.view.master, reply) == len(reply)"
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
                _task044_written = os.write(self.view.master, reply)
                assert _task044_written == len(reply)
                from tests.native.claude.channel_controller import _task044_record
                _task044_record(self.view, "mode_reply", query_hex=query.hex(),
                                reply_hex=reply.hex(), written=_task044_written)
''')
needle = '    (root / "evidence/controller.json").write_text(json.dumps(report, indent=2))'
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
    if delivery_only:
        try:
            from tests.native.claude.channel_controller import _task044_export
            _task044_export()
        except Exception:
            report["task044_capture_missing"] = True
''' + needle)
compile(modified, str(p), "exec")
p.write_text(modified)
changes[str(p)] = {"before": hashlib.sha256(original.encode()).hexdigest(), "after": hashlib.sha256(modified.encode()).hexdigest()}
Path("/tmp/task044-agy-instrumentation.json").write_text(json.dumps(changes, indent=2) + "\n")

if "--prepare-only" in sys.argv:
    import importlib
    from types import SimpleNamespace
    sys.path.insert(0, str(Path.cwd()))
    module = importlib.import_module("tests.native.claude.channel_controller")
    module._task044_enabled = True
    view = SimpleNamespace(output=bytearray(b"ordinary-data"), _task044_events=[], _task044_marker_frames={}, _task044_overflow=False, pid=0, birth=0)
    module._task044_record(view, "chunk", start=0, length=len(view.output))
    module._task044_views.append(view)
    module._task044_export()
    records = json.loads(Path("/tmp/task044-agy-capture/index.json").read_text())
    assert records[0]["bytes"] == len(view.output) and records[0]["stream_complete"]
    Path("/tmp/task044-agy-validation.json").write_text(json.dumps({"native_calls": 0, "compiled": True, "data_roundtrip": True}) + "\n")
else:
    sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "antigravity", "--suite", "acceptance", "--report", "/tmp/task044-agy-report.json"]
    runpy.run_path("scripts/run_native.py", run_name="__main__")
