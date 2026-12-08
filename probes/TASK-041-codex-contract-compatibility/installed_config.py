"""Private installed-wheel Codex configuration; no native executable invocation."""

import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main(wheel):
    uv = shutil.which("uv")
    assert uv
    wheel = Path(wheel).resolve(strict=True)
    cache = subprocess.check_output([uv, "cache", "dir"], text=True).strip()
    with tempfile.TemporaryDirectory(prefix="task041-installed-") as directory:
        root = Path(directory)
        home, work, fake_bin = (root / name for name in ("home", "launch", "bin"))
        for path in (home, work, fake_bin):
            path.mkdir(mode=0o700)
        forbidden = root / "native-invoked"
        fake = fake_bin / "codex"
        fake.write_text(
            f"#!{sys.executable}\nfrom pathlib import Path\n"
            f"Path({str(forbidden)!r}).touch()\nraise SystemExit(99)\n"
        )
        fake.chmod(0o700)
        environment = {
            "HOME": str(home),
            "PATH": str(fake_bin) + ":/usr/bin:/bin",
            "UV_CACHE_DIR": cache,
            "TERM": "dumb",
            "NO_COLOR": "1",
            "CODEX_HOME": str(home / ".codex"),
        }

        def run(arguments):
            result = subprocess.run(
                arguments, cwd=work, env=environment, capture_output=True, text=True
            )
            assert result.returncode == 0, result.stderr
            assert not forbidden.exists(), "configuration executed a native client"
            return result.stdout

        venv = root / "venv"
        run([uv, "--no-config", "venv", "--python", sys.executable, str(venv)])
        python = venv / "bin/python"
        run([uv, "--no-config", "pip", "install", "--offline", "--python", str(python), str(wheel)])
        origin = Path(
            run([str(python), "-I", "-c", "import git_harness;print(git_harness.__file__)"]).strip()
        )
        assert origin.is_relative_to(venv)
        cli = venv / "bin/git-harness"
        hooks = work / ".codex/hooks.json"
        hooks.parent.mkdir()
        user_hook = {"matcher": "resume", "hooks": [{"type": "command", "command": "user-hook"}]}
        original = {"user_setting": True, "hooks": {"SessionStart": [user_hook], "Other": []}}
        hooks.write_text(json.dumps(original))
        agents = work / "AGENTS.md"
        agents.write_text("Preserve private user instructions.\n")

        def snapshot():
            return {
                str(p.relative_to(work)): p.read_bytes() for p in work.rglob("*") if p.is_file()
            }

        before = snapshot()
        run([str(cli), "config", "--harness", "codex", "--dry-run"])
        assert snapshot() == before
        run([str(cli), "config", "--harness", "codex"])
        first = snapshot()
        run([str(cli), "config", "--harness", "codex"])
        assert snapshot() == first
        value = json.loads(hooks.read_text())
        assert value["user_setting"] is True and value["hooks"]["Other"] == []
        assert user_hook in value["hooks"]["SessionStart"]
        assert agents.read_text().startswith("Preserve private user instructions.\n")
        invocation = json.loads(
            run(
                [
                    str(python),
                    "-I",
                    "-c",
                    "import json;from git_harness.invocation import installed_invocation;"
                    "print(json.dumps(installed_invocation()))",
                ]
            )
        )
        run(
            [
                str(python),
                "-I",
                "-c",
                "import json,sys;from pathlib import Path;"
                "from git_harness.invocation import verify_invocation;"
                "verify_invocation(tuple(json.loads(sys.argv[1])),Path.cwd())",
                json.dumps(invocation),
            ]
        )
        assert any(str(origin) in token or str(origin.parent) in token for token in invocation)
        print(
            json.dumps(
                {
                    "platform": sys.platform,
                    "architecture": platform.machine(),
                    "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
                    "installed_origin_inside_private_venv": True,
                    "dry_run_unchanged": True,
                    "idempotent_install": True,
                    "user_content_preserved": True,
                    "installed_invocation_verified": True,
                    "native_client_invocations": 0,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main(sys.argv[1])
