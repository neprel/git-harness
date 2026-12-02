"""Clear command control regression reuses actual byte-write oracle cases."""

from test_identity_oracle import *  # noqa: F403


def test_actual_clear_entry_imports_without_native():
    import clear_probe as probe

    assert probe.completed_lifecycle({}) is False
    assert probe.guard is not None


def test_linux_actual_public_config_setup_before_native(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    import pytest

    if sys.platform != "linux":
        pytest.skip("actual public config uses supported Linux pin")
    code = r"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
sys.path.insert(0,sys.argv[3])
import clear_probe as p
from tests.native.claude import channel_controller
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        assert args[1].parts[-3:]==('agents','developer','1')
        raise RuntimeError('clear public setup Native0 stop before launch')
channel_controller.View=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='clear public setup Native0 stop before launch'
assert value['public_config']['home_byteexact'] is True
assert value['provider']['main']==0
print('clear public setup Native0 PASS')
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
    assert result.stdout.strip() == "clear public setup Native0 PASS"
