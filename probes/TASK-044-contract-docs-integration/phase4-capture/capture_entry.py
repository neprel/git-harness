"""Private phase4 observation only; original prefix, no product checkout edit."""

import hashlib
import importlib.util
import json
import runpy
import sys
from pathlib import Path

import git_harness.harnesses.antigravity.foreground as foreground

source = json.loads(Path("/tmp/task044-source.json").read_text())
for name, digest in source["product_files"].items():
    assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
for name, digest in source["installed_files"].items():
    path = Path(foreground.__file__).parents[3] / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
Path("/tmp/task044-phase4-candidate.json").write_text(
    json.dumps(
        {
            "source_matches": len(source["product_files"]),
            "installed_matches_before_private_observer": len(source["installed_files"]),
            "source_manifest_sha256": hashlib.sha256(
                Path("/tmp/task044-source.json").read_bytes()
            ).hexdigest(),
        }
    )
    + "\n"
)

SCRIPT = "/tmp/task044-selection-capture.py"
LOADER = """import importlib.util as _task044_import
_task044_spec = _task044_import.spec_from_file_location(
    "task044_selection_capture", "/tmp/task044-selection-capture.py")
_task044_capture = _task044_import.module_from_spec(_task044_spec)
_task044_spec.loader.exec_module(_task044_capture)
"""
changes = {}
p = Path(foreground.__file__)
original = p.read_text()
needle = "    child = subprocess.Popen(\n"
assert original.count(needle) == 1
hook = """    # Task-only observer: no change to selected child arguments or result.
    try:
        import importlib.util as _task044_import
        _task044_spec = _task044_import.spec_from_file_location(
            "task044_selection_capture", "/tmp/task044-selection-capture.py")
        _task044_capture = _task044_import.module_from_spec(_task044_spec)
        _task044_spec.loader.exec_module(_task044_capture)
        _task044_result = _task044_capture.before_native(target, environment, client, sid, settings)
        if not _task044_result["available"]:
            print("TASK044_PHASE4_CAPTURE_UNAVAILABLE", file=sys.stderr)
    except Exception:
        print("TASK044_PHASE4_CAPTURE_UNAVAILABLE", file=sys.stderr)
"""
modified = original.replace(needle, hook + needle)
compile(modified, str(p), "exec")
p.write_text(modified)
changes[str(p)] = {
    "before": hashlib.sha256(original.encode()).hexdigest(),
    "after": hashlib.sha256(modified.encode()).hexdigest(),
}

p = Path("tests/native/cycle_controller.py")
original = p.read_text()
needle = "class Cycle:\n"
assert original.count(needle) == 1
modified = original.replace(needle, LOADER + "\n" + needle)
needle = "        self.responses = set()\n"
assert modified.count(needle) == 1
modified = modified.replace(
    needle,
    needle
    + """        _task044_scope = {
            "root": str(root), "home": self.env["HOME"], "cwd": str(self.cwd),
            "target": str(self.target.path),
            "client": manifest["clients"]["antigravity"]["executable"],
            "settings": str(self.cwd / ".agents/git-harness-antigravity-settings.json"),
            "expected": [[role, text] for role, text in pairs(3)],
        }
        Path("/tmp/task044-phase4-scope.json").write_text(json.dumps(_task044_scope) + "\\n")
""",
)
needle = '        frame = self.view.screen()\n        phases = self.report.get("phases", [])'
assert modified.count(needle) == 1
modified = modified.replace(
    needle,
    "        frame = self.view.screen()\n"
    "        _task044_capture.frame_observed(\n"
    "            self, name, frame, controlled_view(frame, self.env))\n"
    '        phases = self.report.get("phases", [])',
)
needle = "            row.update(\n                sid=native.session_id,"
assert modified.count(needle) == 1
modified = modified.replace(
    needle, "            _task044_capture.registered(self, name, native)\n" + needle
)
needle = "                if case.view is not None:\n"
assert modified.count(needle) == 1
modified = modified.replace(
    needle, '                _task044_capture.observed(case, "cleanup")\n' + needle
)
needle = '                (out / "controller.json").write_text(json.dumps(case.report, indent=2))'
assert modified.count(needle) == 1
modified = modified.replace(
    needle, needle + "\n                _task044_capture.export_report(case, out)"
)
compile(modified, str(p), "exec")
p.write_text(modified)
changes[str(p)] = {
    "before": hashlib.sha256(original.encode()).hexdigest(),
    "after": hashlib.sha256(modified.encode()).hexdigest(),
}
Path("/tmp/task044-phase4-instrumentation.json").write_text(json.dumps(changes, indent=2) + "\n")

if "--prepare-only" in sys.argv:
    spec = importlib.util.spec_from_file_location("task044_selection_capture", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert {
        "before-native",
        "first-not-found",
        "init-unconfirmed",
        "registered",
        "cleanup",
    } == module.STAGES
    Path("/tmp/task044-phase4-validation.json").write_text(
        json.dumps({"native_calls": 0, "compiled": True, "module_import": True}) + "\n"
    )
else:
    sys.argv = [
        "scripts/run_native.py",
        "--inside",
        "--manifest",
        "/opt/native/manifest.json",
        "--client",
        "codex",
        "--suite",
        "cycle",
        "--report",
        "/tmp/task044-phase4-report.json",
    ]
    runpy.run_path("scripts/run_native.py", run_name="__main__")
