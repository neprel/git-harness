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
        value = {"helper_pid": os.getpid(), "time_ns": time.monotonic_ns(), **value}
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
                try:
                    _exit = int(row["fields"][2])
                    _native = getattr(self, "_failure_native", None)
                    _facts = {
                        "phase": self.phase if self.phase in {"fresh", "resume", "import"} else None,
                        "pane_exit": _exit if -255 <= _exit <= 255 else None,
                        "time_ns": time.monotonic_ns(),
                        "original_pid": _native[1] if isinstance(_native, tuple) and len(_native) > 1 else None,
                        "final_sync_warning": "git-harness: Claude original-owner final sync failed" in row["text"],
                        "worker_stop_warning": "git-harness: Claude original-owner worker stop failed" in row["text"],
                    }
                    with Path("/tmp/task044-claude-pane.jsonl").open("a") as _stream:
                        _stream.write(json.dumps(_facts, sort_keys=True) + "\n")
                except Exception:
                    pass
'''
modified = original
for needle in (
    '                assert row["fields"][2] == "0", "native/helper/Core did not exit cleanly"',
    '                assert row["fields"][2] == "0"\n',
):
    assert modified.count(needle) == 1
    modified = modified.replace(needle, FACTS + needle)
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
