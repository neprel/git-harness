"""One original ordinary case; capture literal finalizer failures and exit status."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
argv = json.loads((ROOT / "linux-r7-result-claude.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-claude-exit"
index = argv.index("git-harness-task044-latest:r7")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/claude-exit-entry.py"]
entry = ROOT / "claude-exit-entry.py"
entry.write_text('''import sys,json,runpy
from pathlib import Path
from git_harness.harnesses.claude import supervisor
p = Path(supervisor.__file__)
s = p.read_text()
helper = \'\'\'
def _task044_failure(error, phase):
    import ast as _ast, traceback as _trace
    _literals = {_n.value for _p in Path(__file__).parents[2].rglob("*.py") for _n in _ast.walk(_ast.parse(_p.read_text())) if isinstance(_n, _ast.Constant) and isinstance(_n.value, str)}
    with Path("/tmp/claude-finalize.jsonl").open("a") as _stream:
        _stream.write(json.dumps({"phase": phase, "type": type(error).__name__, "reason": str(error) if str(error) in _literals else None, "frames": [{"file": Path(_f.filename).name, "line": _f.lineno, "function": _f.name} for _f in _trace.extract_tb(error.__traceback__)[-8:]]}) + "\\\\n")

\'\'\'
s = s.replace("def finalize(", helper + "def finalize(", 1)
needle = "    except (OSError, ValueError, GitHarnessError):\\n        clean = False"
assert s.count(needle) == 1
s = s.replace(needle, '    except (OSError, ValueError, GitHarnessError) as _failure:\\n        _task044_failure(_failure, "sync")\\n        clean = False')
needle = "        except (OSError, ValueError, GitHarnessError):\\n            clean = False"
assert s.count(needle) == 1
s = s.replace(needle, '        except (OSError, ValueError, GitHarnessError) as _failure:\\n            _task044_failure(_failure, "stop")\\n            clean = False')
s = s.replace("    code = child.returncode", '    with Path("/tmp/claude-finalize.jsonl").open("a") as _stream:\\n        _stream.write(json.dumps({"phase": "native_exit", "code": child.returncode, "clean": clean, "receipt": receipt is not None}) + "\\\\n")\\n    code = child.returncode', 1)
compile(s, str(p), "exec")
p.write_text(s)
sys.path.insert(0, str(Path.cwd()))
from tests.support import acceptance
acceptance.acceptance_nodes = lambda client: ["/workspace/works/tests/native/test_claude.py::test_owned_core_ordinary"]
sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "claude", "--suite", "acceptance", "--report", "/tmp/claude-exit-report.json"]
runpy.run_path("scripts/run_native.py", run_name="__main__")
''')
container = subprocess.check_output(argv, text=True).strip()
try:
    subprocess.run(["docker", "cp", str(entry), container + ":/tmp/claude-exit-entry.py"], check=True)
    with (ROOT / "claude-exit-diagnostic.log").open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for remote in ["claude-finalize.jsonl", "claude-exit-report.json"]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + remote, str(ROOT / remote)], capture_output=True)
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    (ROOT / "claude-exit-result.json").write_text(json.dumps({"source": "linux-r7-source.json", "argv": argv, "container": container, "diagnostic_only": True}, indent=2) + "\n")
