"""Private one-operation capture; original full Claude selection stays intact."""

import hashlib
import json
import runpy
import sys
from pathlib import Path

from git_harness.harnesses.claude import supervisor

HELPERS = r'''
def _task044_emit(value):
    try:
        value = {"helper_pid": os.getpid(), "outer_core_pid": os.getppid(),
                 "time_ns": time.monotonic_ns(), **value}
        with Path("/tmp/task044-claude-events.jsonl").open("a") as stream:
            stream.write(json.dumps(value, sort_keys=True) + "\n")
    except Exception:
        pass  # Missing diagnostics never change original behavior or authority.


def _task044_receipt(receipt):
    import hashlib as _hash
    return {
        "receipt_present": receipt is not None,
        "original_owner_pid": receipt.owner.process.pid if receipt else None,
        "original_owner_birth": receipt.owner.process.created_at if receipt else None,
        "original_agent_hash": _hash.sha256(receipt.owner.agent_id.encode()).hexdigest() if receipt else None,
        "original_source_hash": _hash.sha256(receipt.session_id.encode()).hexdigest() if receipt else None,
    }


def _task044_error(error, phase, receipt):
    import traceback as _trace
    _task044_emit({
        "event": "finalizer_error", "phase": phase,
        "error_class": type(error).__name__,
        "error_code": error.code if isinstance(error, GitHarnessError) else None,
        "sites": [{"file": Path(f.filename).name, "line": f.lineno, "function": f.name}
                  for f in _trace.extract_tb(error.__traceback__)[-8:]],
        **_task044_receipt(receipt),
    })


'''

p = Path(supervisor.__file__)
original = p.read_text()
modified = original.replace("def finalize(", HELPERS + "def finalize(", 1)
needle = "    except (OSError, ValueError, GitHarnessError):\n        clean = False"
assert modified.count(needle) == 1
modified = modified.replace(
    needle,
    '    except (OSError, ValueError, GitHarnessError) as _task044_failure:\n'
    '        _task044_error(_task044_failure, "sync", receipt)\n        clean = False',
)
needle = "        except (OSError, ValueError, GitHarnessError):\n            clean = False"
assert modified.count(needle) == 1
modified = modified.replace(
    needle,
    '        except (OSError, ValueError, GitHarnessError) as _task044_failure:\n'
    '            _task044_error(_task044_failure, "stop", receipt)\n            clean = False',
)
needle = "    return code if code else (0 if clean else 1)"
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
    _task044_result = code if code else (0 if clean else 1)
    _task044_emit({
        "event": "helper_exit", "mode": "resume" if resumed else "fresh",
        "helper_birth": helper.created_at, "native_pid": child.pid,
        "native_birth": identity.created_at if identity is not None else None,
        "native_raw_code": child.returncode, "helper_code": _task044_result,
        "clean": clean, **_task044_receipt(receipt),
    })
    return _task044_result
''')
needle = "        clean = finalize(receipt, adapters, environment) if receipt is not None else False"
assert modified.count(needle) == 1
modified = modified.replace(needle, r'''
        _task044_emit({
            "event": "native_exit_observed", "mode": "resume" if resumed else "fresh",
            "helper_birth": helper.created_at, "native_pid": child.pid,
            "native_birth": identity.created_at if identity is not None else None,
            "native_raw_code": child.returncode, **_task044_receipt(receipt),
        })
''' + needle)
compile(modified, str(p), "exec")
p.write_text(modified)
changes = {str(p): {"before": hashlib.sha256(original.encode()).hexdigest(), "after": hashlib.sha256(modified.encode()).hexdigest()}}

p = Path("tests/native/claude/controller.py")
original = p.read_text()
FACTS = r'''
                _facts = {"phase": getattr(self, "phase", None), "available": True}
                def _task044_number(fields, index):
                    if not isinstance(fields, (list, tuple)) or len(fields) <= index:
                        return {"kind": "unavailable", "value": None}
                    raw = fields[index]
                    if not isinstance(raw, str):
                        return {"kind": "unavailable", "value": None}
                    if raw == "":
                        return {"kind": "blank", "value": None}
                    if len(raw) <= 4 and raw.isascii() and (raw.isdigit() or raw.startswith("-") and raw[1:].isdigit()):
                        value = int(raw)
                        if -255 <= value <= 255:
                            return {"kind": "numeric", "value": value}
                    return {"kind": "non_numeric", "value": None}
                try:
                    _fields = row.get("fields")
                    _status = _task044_number(_fields, 2)
                    _signal = _task044_number(_fields, 8)
                    if _signal["kind"] == "non_numeric" and re.fullmatch(r"(?:SIG)?[A-Z][A-Z0-9]{0,15}", _fields[8]):
                        _signal = {"kind": "named", "value": _fields[8]}
                    _native = getattr(self, "_failure_native", None)
                    _core = int(_fields[0]) if isinstance(_fields, list) and _fields and _fields[0].isdigit() else None
                    _facts.update({
                        "phase": self.phase if self.phase in {"fresh", "resume", "import"} else None,
                        "pane_exit": _status, "pane_signal": _signal,
                        "outer_core_pid": _core,
                        "outer_core_birth": getattr(self, "known", {}).get(_core),
                        "time_ns": time.monotonic_ns(),
                        "original_pid": _native[1] if isinstance(_native, tuple) and len(_native) > 1 else None,
                        "final_sync_warning": "git-harness: Claude original-owner final sync failed" in row["text"],
                        "worker_stop_warning": "git-harness: Claude original-owner worker stop failed" in row["text"],
                        "query_stdout": row.get("query_stdout") if isinstance(row.get("query_stdout"), str) and len(row["query_stdout"]) <= 512 else None,
                    })
                except Exception:
                    _facts = {"available": False, "reason": "parse_failed"}
                self.state["task044_exit_capture"] = _facts
                try:
                    _key = json.dumps({k: _facts.get(k) for k in ("phase", "outer_core_pid", "pane_exit", "pane_signal")}, sort_keys=True)
                    _seen = getattr(self, "_task044_exit_seen", set())
                    if _key not in _seen:
                        with Path("/tmp/task044-claude-pane.jsonl").open("a") as _stream:
                            _stream.write(json.dumps(_facts, sort_keys=True) + "\n")
                        _seen.add(_key)
                        self._task044_exit_seen = _seen
                except Exception:
                    self.state["task044_exit_capture"] = {"available": False, "reason": "write_failed"}
'''
modified = original
needle = '            if normal_exit_ready(row["fields"]):'
assert modified.count(needle) == 2
modified = modified.replace(needle, '            if row["fields"][1] == "1":\n' + FACTS + needle)
CORE_ENTRY = r'''import json, os, runpy, sys, time, traceback
from pathlib import Path
from contextlib import redirect_stderr
import psutil
_identity = {"outer_core_pid": os.getpid(), "outer_core_birth": psutil.Process().create_time()}
def _emit(event, **facts):
    record = {"event": event, "time_ns": time.monotonic_ns(), **_identity, **facts}
    try:
        with Path("/tmp/task044-claude-core.jsonl").open("a") as output:
            output.write(json.dumps(record, sort_keys=True) + "\n")
    except Exception:
        print("TASK044_CORE_CAPTURE_UNAVAILABLE", file=sys.stderr)
_emit("outer_start")
with open(sys.argv.pop(1), 'a', encoding='utf-8', buffering=1) as errors:
    with redirect_stderr(errors):
        try:
            runpy._run_module_as_main('git_harness')
        except BaseException as error:
            code = error.code if isinstance(error, SystemExit) else None
            kind = "numeric" if isinstance(code, int) and not isinstance(code, bool) and -255 <= code <= 255 else "blank" if isinstance(error, SystemExit) and code is None else "unavailable"
            _emit("outer_exit", exit_kind=kind, exit_code=code if kind == "numeric" else None,
                  error_class=type(error).__name__,
                  sites=[{"file": Path(f.filename).name, "line": f.lineno, "function": f.name}
                         for f in traceback.extract_tb(error.__traceback__)[-8:]])
            raise
        else:
            _emit("outer_exit", exit_kind="numeric", exit_code=0, error_class=None, sites=[])
'''
needle = '_CORE_STDERR_ENTRY = """'
start = modified.index(needle)
end = modified.index('"""', start + len(needle)) + 3
modified = modified[:start] + '_CORE_STDERR_ENTRY = ' + repr(CORE_ENTRY) + modified[end:]
needle = '        if sys.platform == "darwin":\n            args = _core_launch_capture(args, self.output / (phase + "-core.stderr"))'
assert modified.count(needle) == 1
modified = modified.replace(needle, '        args = _core_launch_capture(args, self.output / (phase + "-core.stderr"))')
compile(modified, str(p), "exec")
p.write_text(modified)
changes[str(p)] = {"before": hashlib.sha256(original.encode()).hexdigest(), "after": hashlib.sha256(modified.encode()).hexdigest()}
Path("/tmp/task044-claude-instrumentation.json").write_text(json.dumps(changes, indent=2) + "\n")

if "--prepare-only" in sys.argv:
    import importlib
    module = importlib.reload(supervisor)
    module._task044_emit({"event": "prepare_validation"})
    records = [json.loads(line) for line in Path("/tmp/task044-claude-events.jsonl").read_text().splitlines()]
    assert records[-1]["event"] == "prepare_validation"
    Path("/tmp/task044-claude-validation.json").write_text(json.dumps({"native_calls": 0, "compiled": True, "jsonl_roundtrip": True}) + "\n")
else:
    sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "claude", "--suite", "acceptance", "--report", "/tmp/task044-claude-report.json"]
    runpy.run_path("scripts/run_native.py", run_name="__main__")
