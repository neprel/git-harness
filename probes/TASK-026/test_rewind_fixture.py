"""Actual switch setup and exact finite private command controls."""


def test_actual_rewind_entry_imports_without_native():
    import rewind_probe as probe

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
import rewind_probe as p
from tests.native.claude import channel_controller
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        assert args[1].parts[-3:]==('agents','developer','1')
        raise RuntimeError('rewind public setup Native0 stop before launch')
channel_controller.View=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='rewind public setup Native0 stop before launch'
assert value['public_config']['home_byteexact'] is True
assert value['provider']['main']==0
print('rewind public setup Native0 PASS')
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
    assert result.stdout.strip() == "rewind public setup Native0 PASS"


def test_single_private_rewind_prompt_and_visible_hint():
    from rewind_oracle import menu

    text = (
        "Rewind Conversation (chat only)\n> TASK026_NATIVE_CONTEXT_SEED\n"
        "(current)\n↑/↓ Navigate · enter Select · esc Cancel"
    )
    assert menu(text, "TASK026_NATIVE_CONTEXT_SEED")
    assert menu(text.replace("enter Select", "unknown"), "TASK026_NATIVE_CONTEXT_SEED") is None
    assert (
        menu(
            text.replace("↑/↓ Navigate", "TASK026_NATIVE_CONTEXT_SEED\n↑/↓ Navigate"),
            "TASK026_NATIVE_CONTEXT_SEED",
        )
        is None
    )
    scoped = menu(
        "> TASK026_NATIVE_CONTEXT_SEED\nold reply\n" + text,
        "TASK026_NATIVE_CONTEXT_SEED",
    )
    assert scoped and scoped["controlled_prompt_rows"] == [3]
    assert menu(text + "\nRequesting permission", "TASK026_NATIVE_CONTEXT_SEED") is None


def test_actual_selection_requires_both_prompt_and_current_style_change():
    from rewind_oracle import selection_changed

    before = {
        "prompt": "plain prompt",
        "current": "highlight current",
        "prompt_row": 17,
        "current_row": 20,
    }
    after = {**before, "prompt": "highlight prompt", "current": "plain current"}
    assert selection_changed(before, after)
    assert not selection_changed(before, before)
    assert not selection_changed(before, {**before, "prompt": "highlight prompt"})
    assert not selection_changed(before, {**after, "prompt_row": 18})
