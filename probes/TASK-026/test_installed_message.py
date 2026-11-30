"""Actual installed parser regression; no command dispatch or Native call."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from installed_message import argv  # noqa: E402

from git_harness.cli import build_parser  # noqa: E402


def test_command_first_argv_parses_exact_unicode_target_and_timeout_without_dispatch():
    target = SimpleNamespace(path=Path("/tmp/controlled target/chosen.json"))
    text = "TASK026_BUSY_SEND_Привет\nλ🙂"
    invocation = argv(sys.executable, target, text)
    parsed = build_parser().parse_args(invocation[5:])
    assert parsed.command == "message" and parsed.message == text
    assert parsed.target == str(target.path) and parsed.target_explicit and parsed.timeout == 2
    # The exact old fixture defect is a parser refusal before any dispatch.
    with pytest.raises(SystemExit) as failure:
        build_parser().parse_args(
            ["--target", str(target.path), "--timeout", "2s", "message", text]
        )
    assert failure.value.code == 2
