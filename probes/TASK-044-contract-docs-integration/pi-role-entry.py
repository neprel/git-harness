import os
from pathlib import Path
from git_harness.harnesses.pi import history
p = Path(history.__file__)
s = p.read_text()
needle = '            raise HistoryConflict("Pi message role is unsupported")'
assert s.count(needle) == 1
injection = '''
            __import__("pathlib").Path("/tmp/pi-role.json").write_text(_dump({"role": role if isinstance(role, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,48}", role) else None, "message_keys": sorted(message), "entry_type": entry["type"], "content_kind": type(message.get("content")).__name__, "content_block_types": [b.get("type") for b in message.get("content", []) if isinstance(b, dict)] if isinstance(message.get("content"), list) else None}))
'''
p.write_text(s.replace(needle, injection + needle))
os.execv("/usr/local/bin/uv", ["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "pi", "--suite", "acceptance", "--report", "/tmp/pi-role-report.json"])
