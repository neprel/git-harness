import os, subprocess
subprocess.run(["/usr/local/bin/uv", "pip", "install", "--python", ".venv/bin/python", "--offline", "--no-deps", "--reinstall", "/tmp/git_harness-1.0.0-py3-none-any.whl"], check=True)
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", 'claude', "--suite", "acceptance", "--report", "/tmp/native-result.json"])
