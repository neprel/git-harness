import os,json
from pathlib import Path

for name in ["capsule.py", "import_capsule.py"]:
 p = Path("tests/native/claude") / name
 s = p.read_text()
 needle = '            except (ValueError, TypeError, KeyError, AttributeError)'
 assert s.count(needle) == 1
 start = s.index(needle)
 end = s.index('\n', start)
 diag = '''
                _ms = request.get("messages", [])
                _content = _ms[-1].get("content") if _ms and isinstance(_ms[-1], dict) else None
                _facts = {"message_count": len(_ms), "content_kind": type(_content).__name__, "blocks": []}
                if isinstance(_content, list):
                    for _b in _content[:20]:
                        _text = _b.get("text", "") if isinstance(_b, dict) else ""
                        _facts["blocks"].append({"type": _b.get("type") if isinstance(_b, dict) else None, "keys": sorted(_b) if isinstance(_b, dict) else [], "native_context_heading": _text.splitlines()[1][:80] if _text.startswith("<system-reminder>") and len(_text.splitlines()) > 1 and _text not in (PAYLOAD,) else None, "text_length": len(_text), "text_sha256": __import__("hashlib").sha256(_text.encode()).hexdigest(), "expected_prefix_matches": [i for i, prefix in enumerate(fixture["main_context_prefixes"]) if _text.startswith(prefix)], "exact_payload": _text == PAYLOAD, "system_reminder": _text.startswith("<system-reminder>"), "system_reminder_ended": _text.rstrip().endswith("</system-reminder>")})
                Path("/tmp/claude-" + NAME + "-shape.json").write_text(json.dumps(_facts, indent=2))
'''.replace("NAME", repr(name.removesuffix(".py")))
 s = s[:end] + "\n" + diag.rstrip("\n") + s[end:]
 p.write_text(s)
p = Path("tests/native/claude/channel_fixture.py")
s = p.read_text()
needle = '        self.server.output.joinpath("unexpected-request").touch()'
assert s.count(needle) == 1
s = s.replace(needle, needle + '\n        Path("/tmp/claude-channels-rejected.json").write_text(json.dumps({"status": status, "code": code, "path": urlsplit(self.path).path, "method": self.command}))')
p.write_text(s)

os.execv("/usr/local/bin/uv", ['uv', 'run', '--locked', '--offline', '--no-sync', 'python', 'scripts/run_native.py', '--inside', '--manifest', '/opt/native/manifest.json', '--client', 'claude', '--suite', 'acceptance', '--report', '/tmp/focused-report.json'])
