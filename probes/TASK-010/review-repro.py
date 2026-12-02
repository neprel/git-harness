"""From exact reviewed works/: uv run --locked python PATH/TO/THIS.py."""

import subprocess
import sys
import venv
from pathlib import Path
from tempfile import TemporaryDirectory

from git_harness.commands.config import artifact_ignores
from git_harness.defaults import Environment

print("Python:", sys.version.split()[0])
with TemporaryDirectory() as temporary:
    root = Path(temporary)
    cases = (
        {},
        {"GIT_HARNESS_FILE": ".git-harness-config-agent.json"},
        {"GIT_HARNESS_DIR": "watchers", "GIT_HARNESS_FILE": "session.pid"},
        {"GIT_HARNESS_FILE": "agent.json\nindex"},
    )
    for number, values in enumerate(cases):
        project = root / str(number)
        project.mkdir()
        settings = Environment.from_environ(values)
        subprocess.run(["git", "-c", "init.templateDir=", "init", "-q", str(project)], check=True)
        (project / ".gitignore").write_text(artifact_ignores(settings))
        descriptor = project / settings.session_dir / settings.session_file
        descriptor.parent.mkdir()
        descriptor.write_text('{"agent_id":"fixture","harness":"codex","codex":{"session_id":"A"}}')
        result = subprocess.run(
            ["git", "-c", "core.excludesfile=/dev/null", "check-ignore", "--no-index", "-v",
             str(descriptor.relative_to(project))],
            cwd=project, capture_output=True, text=True,
        )
        print("persistent descriptor:", repr(str(descriptor.relative_to(project))), "ignored:", result.returncode == 0)
        if result.stdout:
            print("matched:", result.stdout.strip())
        history = project / settings.session_dir / "history/index.json"
        history.parent.mkdir(exist_ok=True)
        history.write_text("{}")
        result = subprocess.run(
            ["git", "-c", "core.excludesfile=/dev/null", "check-ignore", "--no-index", "-v",
             str(history.relative_to(project))],
            cwd=project, capture_output=True, text=True,
        )
        print("persistent history ignored:", result.returncode == 0)
    for symlinks in (False, True):
        fresh = root / f"python-{symlinks}"
        venv.EnvBuilder(with_pip=False, symlinks=symlinks).create(fresh)
        result = subprocess.run([str(fresh / "bin/python"), "--version"], capture_output=True, text=True)
        print("venv symlinks:", symlinks, "interpreter smoke exit:", result.returncode)
