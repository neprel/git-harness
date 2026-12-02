"""Actual switch setup and exact finite private command controls."""


def test_actual_switch_entry_imports_without_native():
    import switch_probe as probe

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
import switch_probe as p
from tests.native.claude import channel_controller
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        assert args[1].parts[-3:]==('agents','developer','1')
        raise RuntimeError('switch public setup Native0 stop before launch')
channel_controller.View=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='switch public setup Native0 stop before launch'
assert value['public_config']['home_byteexact'] is True
assert value['provider']['main']==0
print('switch public setup Native0 PASS')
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
    assert result.stdout.strip() == "switch public setup Native0 PASS"


def test_resume_literal_write_and_no_retry(monkeypatch):
    import os
    from types import SimpleNamespace

    import psutil
    import switch_oracle as oracle

    command = "/resume 11111111-2222-3333-4444-555555555555"
    reader, writer = os.pipe()
    os.set_blocking(reader, False)
    view = SimpleNamespace(
        pid=os.getpid(), birth=psutil.Process().create_time(), master=writer, output=b""
    )
    observed = []

    def inspect(frame, cursor, output, expected):
        observed.append(expected)
        return {"verified": frame == expected}

    monkeypatch.setattr(oracle, "inspect_composer", inspect)
    try:
        state = {}
        oracle.command_step(view, "", (2, 0), command, state)
        assert os.read(reader, 200) == b"\x1b[200~" + command.encode() + b"\x1b[201~"
        oracle.command_step(view, command, (2 + len(command), 0), command, state)
        assert os.read(reader, 200) == b"\r"
        oracle.command_step(view, command, (2 + len(command), 0), command, state)
        import pytest

        with pytest.raises(BlockingIOError):
            os.read(reader, 200)
        with pytest.raises(AssertionError):
            oracle.command_step(view, "", (2, 0), "/resume other", {})
    finally:
        os.close(reader)
        os.close(writer)


def test_actual_callback_quantization_cannot_be_used_as_strict_enter_order():
    import json
    from pathlib import Path

    value = json.loads((Path(__file__).parent / "switch-native-result/terms.json").read_text())
    prior = value["identity"]["clear"]["view"]
    after = value["latest_command_views"]["resume"]
    enter = value["commands"]["resume"]["enter_started_at"]
    assert 0 < enter - after["callback"][0] < 0.01
    assert tuple(after["callback"]) > tuple(prior["callback"])
    assert after["native_id"] == value["original_session_id"]
    assert after["generation"] not in {prior["generation"], value["original_view"]["generation"]}
    assert all(after[k] == prior[k] for k in ("process", "home", "cwd", "target"))
