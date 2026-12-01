"""Adversarial private preparation controls; never starts Native."""

import copy
import json
import urllib.error
import urllib.request

import approval_fixture as case
import pytest
from approval_oracle import dialog


def request():
    return {
        "contents": [{"role": "user", "parts": [{"text": case.SEED}]}],
        "tools": [
            {
                "functionDeclarations": [
                    {
                        "name": "run_command",
                        "parameters": {
                            "type": "OBJECT",
                            "properties": {
                                "Cwd": {"type": "STRING"},
                                "CommandLine": {"type": "STRING"},
                                "WaitMsBeforeAsync": {"type": "INTEGER"},
                                "BypassSandbox": {"type": "BOOLEAN"},
                            },
                            "required": [
                                "Cwd",
                                "CommandLine",
                                "WaitMsBeforeAsync",
                                "BypassSandbox",
                            ],
                        },
                    }
                ]
            }
        ],
    }


def test_actual_declaration_bounds_and_false_bypass():
    args, facts = case.command_arguments(request())
    assert args == {
        "Cwd": case.CWD,
        "CommandLine": case.COMMAND,
        "WaitMsBeforeAsync": 100,
        "BypassSandbox": False,
    }
    assert facts["sandbox_bypass_requested"] is False


@pytest.mark.parametrize("mutation", ["unknown", "missing", "duplicate", "type", "ambiguous"])
def test_changed_native_schema_refused(mutation):
    value = request()
    declarations = value["tools"][0]["functionDeclarations"]
    schema = declarations[0]["parameters"]
    if mutation == "unknown":
        schema["properties"]["SafeToAutoRun"] = {"type": "BOOLEAN"}
    elif mutation == "missing":
        del schema["properties"]["Cwd"]
    elif mutation == "duplicate":
        declarations.append(copy.deepcopy(declarations[0]))
    elif mutation == "type":
        schema["properties"]["BypassSandbox"]["type"] = "STRING"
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
        assert (
            first["candidates"][0]["content"]["parts"][0]["functionCall"]["name"] == "run_command"
        )
        with pytest.raises(urllib.error.HTTPError):
            post(server, request())
        assert server.main == 1


def test_cancel_requires_exact_command_public_choices_not_current_selection():
    frame = f"{case.COMMAND}\nDo you want to proceed?\n❯ 1. Yes, proceed\n  3. No, cancel"
    assert dialog(frame)["cancel_digit"] == "3"
    for changed in (
        frame.replace(case.COMMAND, "other"),
        frame.replace("No, cancel", "Yes, always"),
        frame + "\n2. No, cancel",
    ):
        assert dialog(changed) is None
