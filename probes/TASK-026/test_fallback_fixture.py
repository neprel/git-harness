"""Narrow Native integration preparation; no repeat of the shared transport matrix."""

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import fallback_fixture as case
import pytest


def value(turn):
    texts = (
        [case.SEED]
        + ([case.REPLY, case.SECOND] if turn >= 1 else [])
        + ([case.SECOND_REPLY, case.COMMAND_INTENT] if turn == 2 else [])
    )
    declaration = json.loads(
        Path(__file__).with_name("approval-advertised-run-command.json").read_text()
    )
    return {
        "contents": [
            {"role": "user" if i % 2 == 0 else "model", "parts": [{"text": text}]}
            for i, text in enumerate(texts)
        ],
        "tools": [
            {
                "functionDeclarations": [
                    {"name": declaration["name"], "parameters": declaration["parameters"]}
                ]
            }
        ],
    }


def test_original_context_and_blocked_inputs_are_enforced():
    for turn in range(3):
        case.validate(value(turn), turn)
    altered = value(2)
    altered["contents"][-1]["parts"][0]["text"] += case.DRAFT_MESSAGE
    with pytest.raises(ValueError, match="unsubmitted"):
        case.validate(altered, 2)


def test_fixed_three_turn_http_budget():
    with case.fixture() as server:
        server.main_ready.set()
        server.positive_ready.set()
        server.command_ready.set()
        for turn in range(3):
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + case.base.PREFIX + ":generateContent",
                data=json.dumps(value(turn)).encode(),
                headers={"x-goog-api-key": case.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                body = json.load(response)
            if turn == 2:
                call = body["candidates"][0]["content"]["parts"][0]["functionCall"]
                assert call["name"] == "run_command" and call["args"]["CommandLine"] == case.COMMAND
                assert "BypassSandbox" not in call["args"]
        assert server.main == 3 and not server.rejected


def test_actual_fallback_entry_setup_without_native(tmp_path):
    code = r"""
import json,sys
from pathlib import Path
sys.path[:0]=[sys.argv[1],sys.argv[3]]
import fallback_probe as p
import native_tmux_view
from git_harness.harnesses.antigravity import native
native.SUPPORTED=True
class NoNative:
    def __init__(self,argv,environment,*args,**kwargs):
        assert environment.get('ANTIGRAVITY_SERVER_CSRF_TOKEN')
        assert 'ANTIGRAVITY_CSRF_TOKEN' not in environment
        assert argv[argv.index('--mode')+1]=='accept-edits'
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        raise RuntimeError('fallback Native0 stop before launch')
native_tmux_view.NativeTmuxView=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='fallback Native0 stop before launch'
assert value['provider']['main']==0
print('fallback setup Native0 PASS')
"""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            code,
            str(Path(__file__).parent),
            str(tmp_path),
            str(Path(__file__).parents[2] / "works"),
        ],
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "fallback setup Native0 PASS"
