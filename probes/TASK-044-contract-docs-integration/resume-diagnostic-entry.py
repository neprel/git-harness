import os, subprocess
from pathlib import Path
subprocess.run(["/usr/local/bin/uv", "pip", "install", "--python", ".venv/bin/python", "--offline", "--no-deps", "--reinstall", "/tmp/git_harness-1.0.0-py3-none-any.whl"], check=True)
from git_harness.harnesses.codex import launch
p = Path(launch.__file__)
text = p.read_text()
needle = "    except (GitHarnessError, api.APIError, OSError, ValueError, RuntimeError, psutil.Error):\n        print("
replacement = "    except (GitHarnessError, api.APIError, OSError, ValueError, RuntimeError, psutil.Error) as error:\n        import json, traceback\n        Path('/tmp/codex-resume-exception.json').write_text(json.dumps({'type': type(error).__name__, 'message': str(error)[:500], 'frames': [{'file': Path(f.filename).name, 'line': f.lineno, 'function': f.name} for f in traceback.extract_tb(error.__traceback__)]}, indent=2))\n        print("
assert text.count(needle) == 1
p.write_text(text.replace(needle, replacement))
p = Path("tests/native/codex/controller.py")
text = p.read_text()
needle = "            assert self.status is None, ("
replacement = "            if self.status is not None:\n                _text = re.sub(rb'\\x1b\\[[0-9;?]*[A-Za-z]', b'', bytes(self.transcript)).decode('utf-8', errors='replace')\n                _lines = [line.strip()[:1000] for line in _text.splitlines() if 'git-harness:' in line or line.strip().startswith('Error:')]\n                Path('/tmp/codex-resume-exit.json').write_text(json.dumps({'name': self.name, 'exit': observed_exit, 'error_lines': _lines[-10:]}, indent=2))\n" + needle
assert text.count(needle) == 1
p.write_text(text.replace(needle, replacement))
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "codex", "--suite", "acceptance", "--report", "/tmp/resume-diagnostic.json"])
