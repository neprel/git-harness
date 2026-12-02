"""Source controls only; actual Native credentials/UI remain to be observed."""

import subprocess
import sys
from pathlib import Path

import pytest
from fallback_source_fixture import SEED, validate

from git_harness.harnesses.antigravity import native

sys.path.insert(0, str(Path(__file__).parents[2] / "works"))
from tests.unit.test_antigravity_native import current as current  # noqa: E402
from tests.unit.test_antigravity_native import selected_current as selected_current  # noqa: E402


def test_missing_owned_client_credential_precedes_address_or_any_unary(
    selected_current, monkeypatch
):
    (session, _, environment, _, _), _ = selected_current
    del environment["ANTIGRAVITY_CSRF_TOKEN"]
    environment["ANTIGRAVITY_SERVER_CSRF_TOKEN"] = "PRIVATE_UNIT_SERVER_ONLY"
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        pytest.fail("missing client credential reached an endpoint or RPC")

    monkeypatch.setattr(native, "_address", forbidden)
    monkeypatch.setattr(native, "_unary", forbidden)
    assert native.send_configured(session, "text", session.owner, 1) == native.ConfiguredSend(False)
    assert not calls


def test_only_normal_initial_turn_is_authorized():
    value = {"contents": [{"role": "user", "parts": [{"text": SEED}]}]}
    validate(value, 0)
    with pytest.raises(ValueError, match="single response"):
        validate(value, 1)


def test_real_source_setup_has_server_only_and_stops_before_native(tmp_path):
    code = r"""
import json,sys
from pathlib import Path
sys.path[:0]=[sys.argv[1],sys.argv[3]]
import fallback_source_probe as p
import native_tmux_view
from git_harness.harnesses.antigravity import native
native.SUPPORTED=True
class NoNative:
    def __init__(self,argv,environment,*args,**kwargs):
        assert environment.get('ANTIGRAVITY_SERVER_CSRF_TOKEN')
        assert 'ANTIGRAVITY_CSRF_TOKEN' not in environment
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        raise RuntimeError('source setup Native0 stop before launch')
native_tmux_view.NativeTmuxView=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='source setup Native0 stop before launch'
assert value['provider']['main']==0
print('source setup Native0 PASS')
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
    assert result.stdout.strip() == "source setup Native0 PASS"
