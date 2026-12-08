"""One existing Channels case; closed rejected-request facts, masked synthetic payload."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
argv = json.loads((ROOT / "linux-r5-result-claude.json").read_text())["argv"]
argv[argv.index("--name") + 1] = "git-harness-task044-channel-request"
index = argv.index("git-harness-task044-latest:r5")
argv = argv[:index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/channel-request-entry.py"]
entry = ROOT / "channel-request-entry.py"
entry.write_text('''import sys,json,re,runpy
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
p = Path("tests/native/claude/channel_fixture.py")
s = p.read_text()
needle = '        except (ValueError, TypeError, KeyError):\\n            return self.reject(400, "unexpected_or_duplicate_model_request")'
assert s.count(needle) == 1
injection = \'\'\'
        except (ValueError, TypeError, KeyError) as error:
            import re
            messages = request.get("messages", [])
            content = messages[-1].get("content") if messages and isinstance(messages[-1], dict) else None
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content if isinstance(content, list) else []
            facts = {"reason": str(error) if str(error) in {"unexpected model", "unexpected message context", "unexpected content", "channel payload or context differs"} else None, "message_count": len(messages), "model_matches": request.get("model") == self.server.wire["model"], "blocks": []}
            for block in blocks[:20]:
                text = block.get("text", "") if isinstance(block, dict) else ""
                masked = text.replace(PAYLOAD, "EXACT_CONTROLLED_JSON_PAYLOAD")
                facts["blocks"].append({"type": block.get("type") if isinstance(block, dict) else None, "prefix_matches": [i for i,prefix in enumerate(self.server.wire["main_context_prefixes"]) if text.startswith(prefix)], "exact_envelope": text == ENVELOPE, "payload_count": text.count(PAYLOAD), "masked_channel_wrapper": masked if text.count(PAYLOAD) == 1 and len(masked) < 2048 and re.fullmatch(r'[\\s<>/="A-Za-z0-9:_-]+', masked) else None, "unrecognized_native_heading": text.splitlines()[1][:80] if text.startswith("<system-reminder>") and not any(text.startswith(prefix) for prefix in self.server.wire["main_context_prefixes"]) and len(text.splitlines()) > 1 else None})
            Path("/tmp/channel-request.json").write_text(json.dumps(facts, indent=2))
            return self.reject(400, "unexpected_or_duplicate_model_request")
\'\'\'
p.write_text(s.replace(needle, injection.rstrip("\\n")))
from tests.support import acceptance
acceptance.acceptance_nodes = lambda client: ["/workspace/works/tests/native/test_claude.py::test_channels_existing_tui"]
sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "claude", "--suite", "acceptance", "--report", "/tmp/channel-request-report.json"]
runpy.run_path("scripts/run_native.py", run_name="__main__")
''')
container = subprocess.check_output(argv, text=True).strip()
try:
    subprocess.run(["docker", "cp", str(entry), container + ":/tmp/channel-request-entry.py"], check=True)
    with (ROOT / "channel-request.log").open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for remote in ["channel-request.json", "channel-request-report.json"]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + remote, str(ROOT / remote)], check=True)
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
    (ROOT / "channel-request-result.json").write_text(json.dumps({"source": "linux-r5-source.json", "argv": argv, "container": container, "diagnostic_only": True}, indent=2) + "\n")
