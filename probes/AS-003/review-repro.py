"""Run with uv run --locked python PATH from the reviewed works/ checkout."""

from pathlib import Path
from tempfile import TemporaryDirectory

from git_harness.cli import main
from git_harness.defaults import Environment
from git_harness.session import resolve_target

with TemporaryDirectory() as temporary:
    project = Path(temporary).resolve()
    for folder in (".harness", "custom-state"):
        directory = project / folder
        directory.mkdir()
        descriptor = directory / "agent.json"
        descriptor.write_text(
            '{"agent_id":"a","harness":"codex","codex":{"session_id":"s"}}'
        )
        environment = Environment.from_environ({"GIT_HARNESS_DIR": folder})
        actual = resolve_target(str(directory), project, environment).launch_directory
        print(f"directory={folder}; expected launch=PROJECT; actual={actual.relative_to(project)}")
    malformed = project / "invalid.json"
    malformed.write_text('{"agent_id":"a","harness":"tmux","tmux":{"pane_id":"%1"}}')
    try:
        result = main(["check", "--target", str(malformed), "--json"])
        print(f"malformed selected harness: exit={result}")
    except Exception as error:
        print(f"malformed selected harness: uncaught {type(error).__name__}: {error}")
