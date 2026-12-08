"""Capture only literal product history error reasons and frames in r5 replay."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
client = sys.argv[1]
assert client in {"pi", "claude"}
argv = json.loads((ROOT / ("linux-r5-result-" + client + ".json")).read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-history-" + client
index = argv.index("git-harness-task044-latest:r5")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/history-entry.py"]
injection = '''
        if exc.code == "history_conflict":
            import ast, json, traceback
            from pathlib import Path as DiagnosticPath
            root = DiagnosticPath(__file__).parent
            literals = {n.value for p in root.rglob("*.py") for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
            facts = {"code": exc.code, "reason": str(exc) if str(exc) in literals else None, "command": sys.argv[1] if sys.argv[1] in {"sync", "run", "message", "check"} else None, "frames": [{"file": DiagnosticPath(f.filename).name, "line": f.lineno, "function": f.name} for f in traceback.extract_tb(exc.__traceback__)[-8:]]}
            with DiagnosticPath("/tmp/history-errors.jsonl").open("a") as stream:
                stream.write(json.dumps(facts) + "\\n")
'''
entry = ROOT / ("history-" + client + "-entry.py")
entry.write_text('''import os
from pathlib import Path
from git_harness import cli
p = Path(cli.__file__)
s = p.read_text()
needle = "    except GitHarnessError as exc:"
assert s.count(needle) == 1
p.write_text(s.replace(needle, needle + "\\n" + INJECTION.rstrip("\\n")))
'''.replace("INJECTION", repr(injection)) + '\nos.execv("/usr/local/bin/uv", ' + repr(["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", client, "--suite", "acceptance", "--report", "/tmp/history-report.json"]) + ')\n')
container = subprocess.check_output(argv, text=True).strip()
try:
    subprocess.run(["docker", "cp", str(entry), container + ":/tmp/history-entry.py"], check=True)
    with (ROOT / ("history-" + client + ".log")).open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for remote in ["history-errors.jsonl", "history-report.json"]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + remote, str(ROOT / (client + "-" + remote))], capture_output=True)
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    (ROOT / ("history-" + client + "-result.json")).write_text(json.dumps({"source": "linux-r5-source.json", "container": container, "argv": argv, "diagnostic_only": True}, indent=2) + "\n")
