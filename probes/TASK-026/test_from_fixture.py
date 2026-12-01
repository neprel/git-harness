"""Sender-envelope fidelity controls; no Native execution."""

import copy
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import from_fixture as case
import pytest


def context():
    return {
        "contents": [
            {"role": "user", "parts": [{"text": case.SEED}]},
            {"role": "model", "parts": [{"text": case.REPLY}]},
            {
                "role": "user",
                "parts": [{"text": "Native wrapper\n" + case.WIRE + "\nNative suffix"}],
            },
        ]
    }


def test_valid_wrapped_wire_preserves_original_unicode_and_newline():
    case.validate(context(), 1)
    decoded = json.loads(case.WIRE)
    assert set(decoded) == {"from", "message"}
    assert decoded["message"] == case.SECOND and "\n" in decoded["message"]


@pytest.mark.parametrize("change", ["sender", "message", "role", "duplicate", "context", "split"])
def test_changed_wire_or_context_refused(change):
    value = copy.deepcopy(context())
    part = value["contents"][-1]["parts"][0]
    if change == "sender":
        part["text"] = part["text"].replace(case.SENDER, "/tmp/other.json")
    elif change == "message":
        part["text"] = part["text"].replace("Привет", "altered")
    elif change == "role":
        value["contents"][-1]["role"] = "model"
    elif change == "duplicate":
        part["text"] += case.WIRE
    elif change == "context":
        value["contents"][0]["parts"][0]["text"] = "other"
    else:
        part["text"] = case.WIRE[:20]
        value["contents"][-1]["parts"].append({"text": case.WIRE[20:]})
    with pytest.raises(ValueError):
        case.validate(value, 1)


def test_finite_http_provider_and_callback_restoration():
    previous = case.base.validate_seed
    with case.fixture() as server:
        server.main_ready.set()
        server.send_ready.set()
        for value in ({"contents": context()["contents"][:1]}, context()):
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + case.base.PREFIX + ":generateContent",
                data=json.dumps(value).encode(),
                headers={"x-goog-api-key": case.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                assert response.status == 200
        assert server.main == 2 and not server.rejected
        assert server.requests[-1]["structure"]["exact_sender_envelope_occurrences"] == 1
    assert case.base.validate_seed is previous


def test_actual_from_entry_setup_without_native(tmp_path):
    code = r"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
sys.path.insert(0,sys.argv[3])
import from_probe as p
from git_harness.harnesses.antigravity import native
from tests.native.claude import channel_controller
native.SUPPORTED=True
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert '--mode' not in argv
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        raise RuntimeError('from setup Native0 stop before launch')
channel_controller.View=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='from setup Native0 stop before launch'
assert value['provider']['main']==0
print('from setup Native0 PASS')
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
    assert result.stdout.strip() == "from setup Native0 PASS"
