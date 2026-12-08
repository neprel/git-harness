"""Private installed-wheel configuration for all five adapters; zero native calls."""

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
    with tempfile.TemporaryDirectory(prefix="task044-installed-") as directory:
        root = Path(directory)
        home, fake_bin = root / "home", root / "bin"
        home.mkdir(mode=0o700)
        fake_bin.mkdir(mode=0o700)
        forbidden = root / "native-invoked"
        for name in ("codex", "claude", "opencode", "pi", "agy"):
            fake = fake_bin / name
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
        }

        def run(arguments, cwd=root):
            result = subprocess.run(
                arguments, cwd=cwd, env=environment, capture_output=True, text=True
            )
            assert result.returncode == 0, result.stderr
            assert not forbidden.exists(), "configuration executed a native client"
            return result.stdout

        venv = root / "venv"
        run([uv, "--no-config", "venv", "--python", sys.executable, str(venv)])
        python, cli = venv / "bin/python", venv / "bin/git-harness"
        run([uv, "--no-config", "pip", "install", "--offline", "--python", str(python), str(wheel)])
        origin = Path(run([
            str(python), "-I", "-c", "import git_harness;print(git_harness.__file__)"
        ]).strip())
        assert origin.is_relative_to(venv)
        invocation = run([
            str(python), "-I", "-c",
            "import json;from pathlib import Path;from git_harness.invocation import "
            "installed_invocation,verify_invocation;v=installed_invocation();"
            "verify_invocation(v,Path.cwd());print(json.dumps(v))"
        ])
        assert any(str(origin.parent) in token for token in json.loads(invocation))
        global_settings = home / ".gemini/antigravity-cli/settings.json"
        global_settings.parent.mkdir(parents=True)
        global_settings.write_text(json.dumps({
            "user_setting": True, "statusLine": {"command": "private-user-status"}
        }))
        global_before = global_settings.read_bytes()
        results = {}
        for harness in ("codex", "claude", "opencode", "pi", "antigravity"):
            work = root / harness
            work.mkdir(mode=0o700)
            agents = work / "AGENTS.md"
            agents.write_text("Preserve private user instructions.\n")
            seeded = {
                "codex": [(".codex/hooks.json", {"user_setting": True, "hooks": {"Other": []}})],
                "claude": [
                    (".claude/settings.json", {"user_setting": True, "hooks": {"Other": []}}),
                    (".mcp.json", {"mcpServers": {"user-server": {"command": "private-user-tool"}}}),
                ],
                "opencode": [(".opencode/cli.json", {"user_setting": True})],
                "pi": [(".pi/settings.json", {"user_setting": True})],
                "antigravity": [(".agents/hooks.json", {"user_setting": True})],
            }[harness]
            for relative, value in seeded:
                path = work / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(value))

            def snapshot():
                return {str(p.relative_to(work)): p.read_bytes()
                        for p in work.rglob("*") if p.is_file()}

            before = snapshot()
            run([str(cli), "config", "--harness", harness, "--dry-run"], work)
            assert snapshot() == before
            run([str(cli), "config", "--harness", harness], work)
            first = snapshot()
            run([str(cli), "config", "--harness", harness], work)
            assert snapshot() == first
            assert agents.read_text().startswith("Preserve private user instructions.\n")
            for relative, value in seeded:
                current = json.loads((work / relative).read_text())
                if "user_setting" in value:
                    assert current["user_setting"] is True
                if "mcpServers" in value:
                    assert current["mcpServers"]["user-server"] == value["mcpServers"]["user-server"]
                if "hooks" in value:
                    assert current["hooks"]["Other"] == []
            assert global_settings.read_bytes() == global_before
            results[harness] = {
                "dry_run_unchanged": True, "idempotent_install": True,
                "user_content_preserved": True, "managed_file_count": len(first),
            }
        print(json.dumps({
            "platform": sys.platform, "architecture": platform.machine(),
            "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
            "installed_origin_inside_private_venv": True,
            "installed_invocation_verified": True, "native_client_invocations": 0,
            "adapters": results,
        }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
