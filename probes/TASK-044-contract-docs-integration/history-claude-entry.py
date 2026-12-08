import os
from pathlib import Path
from git_harness import cli
p = Path(cli.__file__)
s = p.read_text()
needle = "    except GitHarnessError as exc:"
assert s.count(needle) == 1
p.write_text(s.replace(needle, needle + "\n" + '\n        if exc.code == "history_conflict":\n            import ast, json, traceback\n            from pathlib import Path as DiagnosticPath\n            root = DiagnosticPath(__file__).parent\n            literals = {n.value for p in root.rglob("*.py") for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}\n            facts = {"code": exc.code, "reason": str(exc) if str(exc) in literals else None, "command": sys.argv[1] if sys.argv[1] in {"sync", "run", "message", "check"} else None, "frames": [{"file": DiagnosticPath(f.filename).name, "line": f.lineno, "function": f.name} for f in traceback.extract_tb(exc.__traceback__)[-8:]]}\n            with DiagnosticPath("/tmp/history-errors.jsonl").open("a") as stream:\n                stream.write(json.dumps(facts) + "\\n")\n'.rstrip("\n")))

os.execv("/usr/local/bin/uv", ['uv', 'run', '--locked', '--offline', '--no-sync', 'python', 'scripts/run_native.py', '--inside', '--manifest', '/opt/native/manifest.json', '--client', 'claude', '--suite', 'acceptance', '--report', '/tmp/history-report.json'])
