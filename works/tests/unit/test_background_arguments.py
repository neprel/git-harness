"""Application options are distinct from the original interpreter invocation."""

import sys

import pytest

from git_harness.cli import build_parser, main
from git_harness.commands import timer, watcher
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity, foreground_arguments
from git_harness.session import NativeSession, RuntimeOwner, Target


@pytest.mark.parametrize("name,module", [("timer", timer), ("watcher", watcher)])
@pytest.mark.parametrize(
    "flag,verbose,quiet",
    [
        ("--background", False, False),
        ("-b", False, False),
        ("-bv", True, False),
        ("-vb", True, False),
        ("-bvb", True, False),
        ("-qb", False, True),
    ],
)
@pytest.mark.parametrize(
    "prefix",
    [
        ("-b", "-m", "git_harness"),
        ("-bb", "/private/bin/git-harness"),
        ("-W", "timer", "-m", "git_harness"),
    ],
)
def test_commands_preserve_interpreter_boundary_values_and_verbosity(
    tmp_path, monkeypatch, name, module, flag, verbose, quiet, prefix
):
    options = [
        name,
        *(["--every", "1m"] if name == "timer" else ["--path", "tasks/**"]),
        flag,
        "--message=-b",
        "--name=--background",
    ]
    invocation = (sys.executable, *prefix, *options)
    monkeypatch.setattr(sys, "orig_argv", invocation)
    target = Target(tmp_path / "selected.json", tmp_path)
    owner = RuntimeOwner("test", ProcessIdentity(42, 100), "fixture")
    monkeypatch.setattr(module, "resolve_target", lambda *a: target)
    monkeypatch.setattr(module, "read_registration", lambda *a: {})
    monkeypatch.setattr(module, "registered_owner", lambda *a: (owner, True))
    monkeypatch.setattr(
        module, "native_session", lambda *a: NativeSession("fake", "current", tmp_path, owner=owner)
    )
    observed = []

    def start(spec, child, timeout, **kwargs):
        observed.append(child)
        return {"id": "fixture", "record": {"pid": 42}}

    monkeypatch.setattr(module, "start_background", start)
    assert main(options) == 0
    child = observed[0]
    assert child[: len(prefix)] == prefix
    parsed = build_parser().parse_args(
        [*child[len(prefix) :], "--worker-bootstrap", "/private/ready.json"]
    )
    assert not parsed.background and parsed.verbose is verbose and parsed.quiet is quiet
    assert parsed.message == "-b" and parsed.name == "--background"
    assert parsed.worker_bootstrap == "/private/ready.json"


def test_unknown_application_suffix_is_rejected_without_guessing():
    with pytest.raises(GitHarnessError, match="application invocation"):
        foreground_arguments(("python", "-m", "other", "-b"), ("timer", "-b"))


@pytest.mark.parametrize("name", ["timer", "watcher"])
def test_separated_dash_value_remains_invalid(name):
    options = [name, *(["--every", "1m"] if name == "timer" else ["--path", "tasks/**"])]
    assert main([*options, "--message", "-b"]) == 2
