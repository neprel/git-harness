"""Concise primary Markdown, valid examples and no mutation/model dependency."""

import shlex

import pytest

from git_harness.cli import build_parser, main
from git_harness.commands import COMMANDS
from git_harness.commands.prime import PRIME

pytestmark = pytest.mark.integration


def test_prime_is_primary_markdown_under_200_words_with_all_commands(workspace, capsys):
    before = {p: (p.stat().st_mtime_ns, p.is_dir()) for p in workspace.root.rglob("*")}
    assert main(["prime", "--quiet"]) == 0
    output = capsys.readouterr()
    assert output.out == PRIME and output.err == "" and len(PRIME.split()) <= 200
    assert all(f"git-harness {name}" in PRIME for name in COMMANDS)
    assert "default" in PRIME and "foreground" in PRIME and "--background" in PRIME
    assert "--from ." in PRIME and "received `from` value as `--target`" in PRIME
    assert {p: (p.stat().st_mtime_ns, p.is_dir()) for p in workspace.root.rglob("*")} == before
    for line in PRIME.splitlines():
        if line.startswith("uvx git-harness "):
            argv = shlex.split(line)[2:]
            if argv == ["--help"]:
                with pytest.raises(SystemExit) as error:
                    build_parser().parse_args(argv)
                assert error.value.code == 0
            else:
                assert build_parser().parse_args(argv).command in COMMANDS
