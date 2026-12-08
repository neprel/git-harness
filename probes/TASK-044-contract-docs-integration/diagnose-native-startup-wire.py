"""Focused disposable diagnostics, preserving assertions and native inputs."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
client = sys.argv[1]
assert client in {"pi", "claude"}
round = "r3" if client == "pi" else "r4"
argv = json.loads((ROOT / ("linux-" + round + "-result-" + client + ".json")).read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-diagnostic-" + client
image = argv.index("git-harness-task044-latest:" + round)
argv = argv[:image + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/focused-entry.py"]
if client == "pi":
    mutation = '''
p = Path("tests/native/pi/controller.py")
s = p.read_text()
needle = '        if not self.trusted and self.trust_at is None'
assert s.count(needle) == 1
s = s.replace(needle, '        if self.trusted and not target.path.exists():\\n            Path("/tmp/pi-startup-frame.json").write_text(json.dumps({"trusted": self.trusted, "target_present": False, "frame": plain[-6000:]}))\\n' + needle)
p.write_text(s)
'''
else:
    mutation = '''
for name in ["capsule.py", "import_capsule.py"]:
 p = Path("tests/native/claude") / name
 s = p.read_text()
 needle = '            except (ValueError, TypeError, KeyError, AttributeError)'
 assert s.count(needle) == 1
 start = s.index(needle)
 end = s.index('\\n', start)
 diag = \'\'\'
                _ms = request.get("messages", [])
                _content = _ms[-1].get("content") if _ms and isinstance(_ms[-1], dict) else None
                _facts = {"message_count": len(_ms), "content_kind": type(_content).__name__, "blocks": []}
                if isinstance(_content, list):
                    for _b in _content[:20]:
                        _text = _b.get("text", "") if isinstance(_b, dict) else ""
                        _facts["blocks"].append({"type": _b.get("type") if isinstance(_b, dict) else None, "keys": sorted(_b) if isinstance(_b, dict) else [], "native_context_heading": _text.splitlines()[1][:80] if _text.startswith("<system-reminder>") and len(_text.splitlines()) > 1 and _text not in (PAYLOAD,) else None, "text_length": len(_text), "text_sha256": __import__("hashlib").sha256(_text.encode()).hexdigest(), "expected_prefix_matches": [i for i, prefix in enumerate(fixture["main_context_prefixes"]) if _text.startswith(prefix)], "exact_payload": _text == PAYLOAD, "system_reminder": _text.startswith("<system-reminder>"), "system_reminder_ended": _text.rstrip().endswith("</system-reminder>")})
                Path("/tmp/claude-" + NAME + "-shape.json").write_text(json.dumps(_facts, indent=2))
\'\'\'.replace("NAME", repr(name.removesuffix(".py")))
 s = s[:end] + "\\n" + diag.rstrip("\\n") + s[end:]
 p.write_text(s)
p = Path("tests/native/claude/channel_fixture.py")
s = p.read_text()
needle = '        self.server.output.joinpath("unexpected-request").touch()'
assert s.count(needle) == 1
s = s.replace(needle, needle + '\\n        Path("/tmp/claude-channels-rejected.json").write_text(json.dumps({"status": status, "code": code, "path": urlsplit(self.path).path, "method": self.command}))')
p.write_text(s)
'''
entry = ROOT / ("focused-" + client + "-entry.py")
entry.write_text('import os,json\nfrom pathlib import Path\n' + mutation + '\nos.execv("/usr/local/bin/uv", ' + repr(["uv", "run", "--locked", "--offline", "--no-sync", "python", "scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", client, "--suite", "acceptance", "--report", "/tmp/focused-report.json"]) + ')\n')
container = subprocess.check_output(argv, text=True).strip()
subprocess.run(["docker", "cp", str(entry), container + ":/tmp/focused-entry.py"], check=True)
(ROOT / ("focused-" + client + "-container-third.json")).write_text(json.dumps({"container": container, "argv": argv, "source": "linux-" + round + "-source.json", "diagnostic_only": True}, indent=2) + "\n")
with (ROOT / ("focused-" + client + "-third.log")).open("w") as log:
    result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
print("diagnostic exit", result.returncode)
# Deliberately retain the owned stopped/running container until bounded facts
# are copied by the operator; remove it explicitly after that capture.
