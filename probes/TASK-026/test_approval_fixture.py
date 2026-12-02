"""Adversarial private preparation controls; never starts Native."""

import copy
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import approval_fixture as case
import pytest
from approval_oracle import MODE_HINT, composer, dialog


def request():
    # Public schema actually observed from2fa0/d3fd; no generated field guesses.
    declaration = json.loads(
        Path(__file__).with_name("approval-advertised-run-command.json").read_text()
    )
    return {
        "contents": [{"role": "user", "parts": [{"text": case.SEED}]}],
        "tools": [
            {
                "functionDeclarations": [
                    {"name": declaration["name"], "parameters": declaration["parameters"]}
                ]
            }
        ],
    }


def test_actual_declaration_bounds_and_false_bypass():
    args, facts = case.command_arguments(request())
    assert args == {
        "toolSummary": case.TOOL_SUMMARY,
        "CommandLine": case.COMMAND,
        "WaitMsBeforeAsync": 100,
    }
    assert facts["sandbox_bypass_requested"] is False


def test_declaration_diagnostic_contains_only_known_shapes():
    value = request()
    schema = value["tools"][0]["functionDeclarations"][0]["parameters"]
    schema["properties"]["NativePublicArgument"] = {
        "type": "BOOLEAN",
        "description": "PRIVATE_BODY",
    }
    facts = case.declaration_facts(value)
    assert facts["schema"][0]["unknown_fields"] == 1
    assert facts["schema"][0]["fields"]["WaitMsBeforeAsync"] == "INTEGER"
    assert facts["schema"][0]["additional_public_fields"] == {"NativePublicArgument": "BOOLEAN"}
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize("mutation", ["unknown", "missing", "duplicate", "type", "ambiguous"])
def test_changed_native_schema_refused(mutation):
    value = request()
    declarations = value["tools"][0]["functionDeclarations"]
    schema = declarations[0]["parameters"]
    if mutation == "unknown":
        schema["properties"]["SafeToAutoRun"] = {"type": "BOOLEAN"}
    elif mutation == "missing":
        del schema["properties"]["WaitMsBeforeAsync"]
    elif mutation == "duplicate":
        declarations.append(copy.deepcopy(declarations[0]))
    elif mutation == "type":
        schema["properties"]["WaitMsBeforeAsync"]["type"] = "BOOLEAN"
    else:
        declarations[0]["parametersJsonSchema"] = schema
    with pytest.raises(ValueError):
        case.command_arguments(value)


def post(server, value):
    req = urllib.request.Request(
        f"http://127.0.0.1:{server.server_port}" + case.base.PREFIX + ":generateContent",
        data=json.dumps(value).encode(),
        headers={"x-goog-api-key": case.KEY},
    )
    return urllib.request.urlopen(req, timeout=2)


def test_response_only_after_composer_then_user_rejection():
    with case.fixture() as server:
        server.main_ready.set()
        with post(server, request()) as response:
            first = json.load(response)
        assert first["candidates"][0]["content"]["parts"] == [{"text": case.FIRST_REPLY}]
        server.command_ready.set()
        next_request = request()
        next_request["contents"].extend(
            [
                {"role": "model", "parts": [{"text": case.FIRST_REPLY}]},
                {"role": "user", "parts": [{"text": case.COMMAND_INTENT}]},
            ]
        )
        with post(server, next_request) as response:
            second = json.load(response)
        assert (
            second["candidates"][0]["content"]["parts"][0]["functionCall"]["name"] == "run_command"
        )
        with pytest.raises(urllib.error.HTTPError):
            post(server, request())
        assert server.main == 2


def test_cancel_requires_exact_command_public_choices_not_current_selection():
    frame = f"{case.COMMAND}\nDo you want to proceed?\n❯ 1. Yes, proceed\n  3. No, cancel"
    assert dialog(frame)["cancel_digit"] == "3"
    for changed in (
        frame.replace(case.COMMAND, "other"),
        frame.replace("No, cancel", "Yes, always"),
        frame + "\n2. No, cancel",
    ):
        assert dialog(changed) is None


def test_actual_command_permission_labels_cancel_four_only():
    frame = f"Requesting permission for:\n {case.COMMAND}\n> 1. Yes, run command\n 4. No, cancel"
    assert dialog(frame)["cancel_digit"] == "4"
    for changed in (
        frame.replace("run command", "always allow"),
        frame.replace("No, cancel", "No, always deny"),
        frame + "\nDo you want to proceed?",
    ):
        assert dialog(changed) is None


def test_observed_mode_hint_preserves_exact_cursor_and_permission_refusal():
    frame = "Gemini API key\nGemini 3.1 Pro · low\n\n" + MODE_HINT
    output = b"\x1b[?2004h"
    assert composer(frame, (2, 3), output)
    for changed in (
        frame + "\nDo you want to approve command?",
        frame.replace(MODE_HINT, MODE_HINT + " changed"),
        frame + "\n> ",
    ):
        assert not composer(changed, (2, 3), output)
    assert not composer(frame, (0, 3), output)
    assert not composer(frame, (2, 2), output)
    assert not composer(frame, (2, 3), b"\x1b[?2004l")


def test_configured_controller_setup_native0(tmp_path):
    # Real configure writes .agents before the probe adds its own hooks. Execute
    # setup in a subprocess because controller intentionally lowers RLIMIT_FSIZE.
    code = r"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import approval_probe as p
import native_tmux_view
from git_harness.harnesses.antigravity import native
native.SUPPORTED=True
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert argv[-2]=='--settings'
        assert Path(argv[-1]).is_file()
        raise RuntimeError('Native0 deliberate stop before launch')
native_tmux_view.NativeTmuxView=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['stage']=='spawn'
assert value['error_reason']=='Native0 deliberate stop before launch'
assert value['provider']['main']==0
print('configured setup Native0 PASS')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code, str(Path(__file__).parent), str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "configured setup Native0 PASS"
