"""Verify built artifacts from works/ without installing into the user's Python.

Run: uv run --locked python scripts/verify_distribution.py
Build with uv build, then --prepare-cache after locked dependency provisioning.
The verification itself is offline; preparation resolves locked cache metadata.
No native clients, models, credentials or user session stores are used.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from email.parser import Parser
from importlib.metadata import version as package_version
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-cache", action="store_true")
    args = parser.parse_args(argv)
    product = Path(__file__).resolve().parents[2] / "works"
    assert Path.cwd() == product, "Run from works/"
    uv = shutil.which("uv")
    package_version_text = tomllib.loads((product / "pyproject.toml").read_text())["project"][
        "version"
    ]
    uvx = shutil.which("uvx")
    git = shutil.which("git")
    assert uv is not None and uvx is not None and git is not None
    provisioning = {**os.environ, "UV_OFFLINE": "1", "UV_PYTHON_DOWNLOADS": "never"}
    cache = subprocess.check_output(
        [uv, "--no-config", "cache", "dir"], env=provisioning, text=True
    ).strip()
    constraints = subprocess.check_output(
        [
            uv,
            "--no-config",
            "export",
            "--locked",
            "--all-groups",
            "--no-emit-project",
            "--no-hashes",
        ],
        env=provisioning,
        text=True,
    )
    if args.prepare_cache:
        # Locked sync supplies archives; compile also primes resolver metadata
        # needed by fresh pip/tool environments. No new version is selected.
        with tempfile.TemporaryDirectory(prefix="git-harness-dist-cache-") as directory:
            requirements = Path(directory) / "locked.txt"
            requirements.write_text(constraints)
            subprocess.run(
                [
                    uv,
                    "--no-config",
                    "--quiet",
                    "pip",
                    "compile",
                    "--python",
                    sys.executable,
                    "--output-file",
                    str(Path(directory) / "resolved.txt"),
                    str(requirements),
                ],
                check=True,
            )
        return
    (wheel,) = (product / "dist").glob("*.whl")
    (sdist,) = (product / "dist").glob("*.tar.gz")
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        assert {n.split("/")[0] for n in names if ".dist-info/" not in n} == {"git_harness"}
        metadata = Parser().parsestr(
            archive.read(next(n for n in names if n.endswith("/METADATA"))).decode()
        )
        requirements = metadata.get_all("Requires-Dist")
        assert {re.match(r"[A-Za-z0-9_.-]+", r).group() for r in requirements} == {
            "croniter",
            "psutil",
            "unique-namer",
            "watchdog",
            "mcp",
        }
        assert all(
            "pytest" not in r and "coverage" not in r and "ruff" not in r for r in requirements
        )
        runtime_versions = {
            package["name"]: package["version"]
            for package in tomllib.loads((product / "uv.lock").read_text())["package"]
            if package["name"] in {"croniter", "psutil", "unique-namer", "watchdog", "mcp"}
        }
        assert len(runtime_versions) == 5
        for resource in ("opencode/plugin.ts", "pi/extension.ts"):
            assert f"git_harness/harnesses/{resource}" in names
        assert not any(n.endswith(("hooks.json", "settings.json")) for n in names)
        notice = archive.read(
            next(n for n in names if n.endswith("/THIRD_PARTY_NOTICES.md"))
        ).decode()
        assert "Copyright (c) 2026 xhluca" in notice
        assert any(n.endswith("/licenses/LICENSE") for n in names)
        assert not any(n.startswith(("tests/", "tasks/", "agents/", "probes/")) for n in names)
    with tarfile.open(sdist) as archive:
        names = archive.getnames()
        assert any(n.endswith("/uv.lock") for n in names)
        assert not any("/tests/" in n or "/scripts/" in n for n in names)
        assert not any("/tasks/" in n or "/probes/" in n for n in names)
    with tempfile.TemporaryDirectory(prefix="git-harness-TASK-017-dist-") as temporary:
        root = Path(temporary)
        env = {"HOME": str(root / "home"), "PATH": "/usr/bin:/bin", "TERM": "dumb"}
        # A clean HOME prevents uv config inheritance. Dependency caches are
        # installation input, not native harness state.
        env.update(UV_CACHE_DIR=cache, UV_OFFLINE="1", UV_PYTHON_DOWNLOADS="never")
        constraint_path = root / "locked-requirements.txt"
        constraint_path.write_text(constraints)
        env["UV_CONSTRAINT"] = str(constraint_path)
        env.update(
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            UV_TOOL_DIR=str(root / "tools"),
            UV_TOOL_BIN_DIR=str(root / "tool-bin"),
        )
        Path(env["HOME"]).mkdir()
        assert (
            subprocess.run(
                [git, "rev-parse", "--is-inside-work-tree"],
                cwd=root,
                env=env,
                capture_output=True,
            ).returncode
            != 0
        )
        commands = []

        def run(arguments):
            result = subprocess.run(arguments, cwd=root, env=env, capture_output=True, text=True)
            hint = (
                "Offline uv verification needs provisioned locked cache "
                "(locked sync, uv build, verify_distribution.py --prepare-cache).\n"
                if str(arguments[0]) in {uv, uvx}
                else ""
            )
            assert result.returncode == 0, hint + result.stderr
            commands.append({"argv": [str(a) for a in arguments], "exit": result.returncode})
            return result.stdout

        def check_commands(bin_dir):
            env["PATH"] = f"{bin_dir}{os.pathsep}/usr/bin:/bin"
            assert not (root / ".git").exists()
            expected = f"git-harness {package_version_text}"
            assert run([str(bin_dir / "git-harness"), "--version"]).strip() == expected
            assert run([git, "harness", "--version"]).strip() == expected
            assert "watcher" in run([git, "harness", "-h"])

        for label, artifact in (("wheel", wheel), ("sdist", sdist)):
            venv = root / label
            run([uv, "--no-config", "venv", "--python", sys.executable, str(venv)])
            python = venv / "bin/python"
            run([uv, "--no-config", "pip", "install", "--python", str(python), str(artifact)])
            check_commands(venv / "bin")
            assert "watcher" in run([str(python), "-m", "git_harness", "--help"])
            prime = run([str(venv / "bin/git-harness"), "prime"])
            assert prime.startswith("# Git Harness") and len(prime.split()) <= 200
            assert "--from ." in prime and "--target" in prime
            assert "# Git Harness" in run([git, "harness", "prime"])
            run(
                [
                    str(python),
                    "-c",
                    "\n".join(
                        [
                            "from pathlib import Path",
                            "from git_harness.invocation import ("
                            "installed_invocation, verify_invocation)",
                            "verify_invocation(installed_invocation(), Path.cwd())",
                            (
                                "verify_invocation("
                                'installed_invocation(module="git_harness"), Path.cwd())'
                            ),
                        ]
                    ),
                ]
            )
            # The fake command/harness test uses only installed package APIs.
            # It cannot import the source checkout or rely on pytest.
            run(
                [
                    str(python),
                    "-c",
                    "\n".join(
                        [
                            "from pathlib import Path",
                            "from importlib import resources, metadata",
                            f"locked_runtime={runtime_versions!r}",
                            "assert {n:metadata.version(n) "
                            "for n in locked_runtime} == locked_runtime",
                            "scripts = metadata.distribution('git-harness').entry_points",
                            "assert [(s.name, s.value) for s in scripts "
                            "if s.group == 'console_scripts'] == "
                            "[('git-harness', 'git_harness.cli:main')]",
                            "import git_harness",
                            "from git_harness.cli import main",
                            "from git_harness.commands import COMMANDS",
                            "from git_harness.harnesses import HARNESSES",
                            "from git_harness.harnesses.base import ("
                            "Harness, Unsupported, DiscoverRequest)",
                            "assert 'site-packages' in git_harness.__file__",
                            "assert all(isinstance(a, Harness) for a in HARNESSES.values())",
                            "discovered = HARNESSES['codex'].discover("
                            "DiscoverRequest(Path.cwd(), {}))",
                            "assert isinstance(discovered, Unsupported)",
                            "assert resources.files('git_harness.harnesses.pi')"
                            ".joinpath('extension.ts').is_file()",
                            "class FakeCommand:",
                            " name='installed-fake'; description='installed test'",
                            " def configure(self, parser): "
                            "parser.add_argument('--answer', type=int, default=0)",
                            " def execute(self, args): return args.answer",
                            "COMMANDS['installed-fake']=FakeCommand()",
                            "assert main(['installed-fake']) == 0",
                            "import asyncio, sys",
                            "from mcp import Client, StdioServerParameters",
                            "async def verify_mcp():",
                            " for mode in ('2026-07-28', 'legacy'):",
                            "  params=StdioServerParameters(command=sys.executable, "
                            "args=['-I','-B','-m','git_harness','mcp'])",
                            "  async with Client(params,mode=mode) as client:",
                            "   tools=await client.list_tools()",
                            "   assert len(tools.tools)==10",
                            "   result=await client.call_tool('prime',{})",
                            "   assert result.structured_content['exit_code']==0",
                            "asyncio.run(verify_mcp())",
                        ]
                    ),
                ]
            )
            # Add only a test runner after checking the runtime-only install.
            # The source test file imports the clean installed distribution.
            run(
                [
                    uv,
                    "--no-config",
                    "pip",
                    "install",
                    "--python",
                    str(python),
                    f"pytest=={package_version('pytest')}",
                ]
            )
            run(
                [
                    str(python),
                    "-m",
                    "pytest",
                    "-q",
                    "-c",
                    os.devnull,
                    str(product / "tests/integration/test_interfaces.py"),
                    str(product / "tests/integration/test_config_command.py"),
                    str(product / "tests/unit/test_invocation.py"),
                ]
            )
        version = run(
            [
                uvx,
                "--no-config",
                "--isolated",
                "--python",
                sys.executable,
                "--from",
                str(wheel),
                "git-harness",
                "--version",
            ]
        )
        assert f"git-harness {package_version_text}" in version
        run([uv, "--no-config", "tool", "install", "--python", sys.executable, str(wheel)])
        check_commands(root / "tool-bin")
        print(
            json.dumps(
                {"artifacts": [wheel.name, sdist.name], "checks": len(commands), "result": "passed"}
            )
        )


if __name__ == "__main__":
    main()
