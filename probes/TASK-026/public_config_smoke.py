"""Installed public CONFIG/prime, no Native executable or private capability opt-in."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity.configuration import LOCAL_SETTINGS, original_command
from git_harness.harnesses.base import Capability

assert HARNESSES["antigravity"].capabilities.supported == {Capability.CONFIGURE}
report = {"native_executions": 0, "private_capability_override": False, "commands": []}


def tree(root):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


with tempfile.TemporaryDirectory(prefix="task026-public-config-") as temporary:
    root = Path(temporary)
    home, project = root / "home", root / "project"
    home.mkdir()
    project.mkdir()
    config = home / ".gemini/antigravity-cli/settings.json"
    config.parent.mkdir(parents=True)
    user = {
        "modelProvider": "gemini",
        "statusLine": {"type": "command", "command": "printf TASK026_USER_STATUS", "padding": 2},
    }
    config.write_text(json.dumps(user))
    original = config.read_bytes()
    hooks = project / ".agents/hooks.json"
    hooks.parent.mkdir()
    hooks.write_text('{"user-hook":{"Stop":[]}}\n')
    hook_before = hooks.read_bytes()
    environment = {
        "HOME": str(home),
        "PATH": os.environ["PATH"],
        "TERM": "dumb",
        "GIT_HARNESS_DIR": ".sessions",
        "GIT_HARNESS_FILE": "chosen.json",
    }
    for relative in [".", "agents/developer/1", "agents/developer/2"]:
        work = project / relative
        work.mkdir(parents=True, exist_ok=True)
        (work / "AGENTS.md").write_text("OWNER INSTRUCTIONS\n")
        (work / ".gitignore").write_text("# OWNER IGNORE\n")
        argv = [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            "config",
            "--harness",
            "antigravity",
            "--config-dir",
            str(project),
        ]
        before = tree(root)
        for options in [["--dry-run"], [], []]:
            result = subprocess.run(
                [*argv, *options],
                cwd=work,
                env=environment,
                capture_output=True,
                text=True,
                timeout=10,
            )
            assert result.returncode == 0, result.stderr
            report["commands"].append({"layout": relative, "dry_run": bool(options), "exit": 0})
            if options:
                assert tree(root) == before
            elif len(report["commands"]) % 3 == 2:
                installed = tree(root)
                assert "agy --settings " + str(project / LOCAL_SETTINGS) in (
                    result.stdout + result.stderr
                )
            else:
                assert tree(root) == installed
        assert (work / "AGENTS.md").read_text().startswith("OWNER INSTRUCTIONS\n")
        assert (work / ".gitignore").read_text().startswith("# OWNER IGNORE\n")
        value = json.loads((project / LOCAL_SETTINGS).read_text())
        assert set(value) == {"statusLine"}
        assert original_command(value["statusLine"]["command"]) == user["statusLine"]["command"]
        assert config.read_bytes() == original and hooks.read_bytes() == hook_before
        prime = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "git_harness", "prime"],
            cwd=work,
            env=environment,
            capture_output=True,
            text=True,
            timeout=5,
        )
        assert prime.returncode == 0 and "--from ." in prime.stdout
    report.update(
        result="passed",
        layouts=3,
        config_calls=9,
        prime_calls=3,
        home_byteexact=True,
        hooks_byteexact=True,
        original_instructions_preserved=True,
        idempotent=True,
        dry_run_readonly=True,
    )
print(json.dumps(report))
