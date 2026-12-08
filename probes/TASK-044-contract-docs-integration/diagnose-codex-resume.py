"""Diagnostic-only replay of the first post-correction resume failure."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABEL = sys.argv[1] if len(sys.argv) > 1 else "first"
assert LABEL in {"first", "second"}
PREFIX = "linux-r2-" if LABEL == "first" else "linux-r2-second-"
argv = json.loads((ROOT / "linux-r2-result.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-resume-diagnostic"
argv[-1] = "/tmp/resume-diagnostic-entry.py"
entry = ROOT / "resume-diagnostic-entry.py"
entry.write_text('''import os, subprocess
from pathlib import Path
subprocess.run(["/usr/local/bin/uv", "pip", "install", "--python", ".venv/bin/python", "--offline", "--no-deps", "--reinstall", "/tmp/git_harness-1.0.0-py3-none-any.whl"], check=True)
from git_harness.harnesses.codex import launch
p = Path(launch.__file__)
text = p.read_text()
needle = "    except (GitHarnessError, api.APIError, OSError, ValueError, RuntimeError, psutil.Error):\\n        print("
replacement = "    except (GitHarnessError, api.APIError, OSError, ValueError, RuntimeError, psutil.Error) as error:\\n        import json, traceback\\n        Path('/tmp/codex-resume-exception.json').write_text(json.dumps({'type': type(error).__name__, 'message': str(error)[:500], 'frames': [{'file': Path(f.filename).name, 'line': f.lineno, 'function': f.name} for f in traceback.extract_tb(error.__traceback__)]}, indent=2))\\n        print("
assert text.count(needle) == 1
p.write_text(text.replace(needle, replacement))
p = Path("tests/native/codex/controller.py")
text = p.read_text()
needle = "            assert self.status is None, ("
replacement = "            if self.status is not None:\\n                _text = re.sub(rb'\\\\x1b\\\\[[0-9;?]*[A-Za-z]', b'', bytes(self.transcript)).decode('utf-8', errors='replace')\\n                _lines = [line.strip()[:1000] for line in _text.splitlines() if 'git-harness:' in line or line.strip().startswith('Error:')]\\n                Path('/tmp/codex-resume-exit.json').write_text(json.dumps({'name': self.name, 'exit': observed_exit, 'error_lines': _lines[-10:]}, indent=2))\\n" + needle
assert text.count(needle) == 1
p.write_text(text.replace(needle, replacement))
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "codex", "--suite", "acceptance", "--report", "/tmp/resume-diagnostic.json"])
''')
container = subprocess.check_output(argv, text=True).strip()
try:
    for local, remote in [(entry, "/tmp/resume-diagnostic-entry.py"), (Path('/tmp/task044-codex-r2-wheel/git_harness-1.0.0-py3-none-any.whl'), "/tmp/git_harness-1.0.0-py3-none-any.whl")]:
        subprocess.run(["docker", "cp", str(local), container + ":" + remote], check=True)
    with (ROOT / (PREFIX + "resume-diagnostic.log")).open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for name in ["codex-resume-exception", "codex-resume-exit", "resume-diagnostic"]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + name + ".json", str(ROOT / (PREFIX + name + ".json"))], check=False, capture_output=True)
    (ROOT / (PREFIX + "resume-diagnostic-result.json")).write_text(json.dumps({"argv": argv, "container": container, "exit": result.returncode, "diagnostic_only": True}, indent=2) + "\n")
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
