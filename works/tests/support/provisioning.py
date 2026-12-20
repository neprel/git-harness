"""Latest native clients and verified prerequisites; installation is opt-in.

Client pins/path choices follow session-migrate install-native-test-clis.sh at
fefb719088dc0157b16f071065daa30434a0b980 (MIT, see LICENSE.session-migrate).
Changes: pinned Node archive hashes, resolved client integrity locks, no lifecycle
scripts, private install roots and content-free manifests. Never executes a
native client during installation.
"""

import hashlib
import json
import re
import subprocess
import sys
import tarfile
import urllib.request
from contextlib import suppress
from pathlib import Path

NODE_VERSION = "22.19.0"
NODE_ARCHIVES = {
    ("linux", "x86_64"): (
        "linux-x64.tar.xz",
        "c0649af18e6a24f6fe5535a3e86b341dd49a8e71117c8b68bde973ef834f16f2",
    ),
    ("linux", "aarch64"): (
        "linux-arm64.tar.xz",
        "0b2d9f564b6594222a62c82e1df2efe119dd4a4aff29644f4dd325bf360b6bcc",
    ),
    ("darwin", "arm64"): (
        "darwin-arm64.tar.gz",
        "c59006db713c770d6ec63ae16cb3edc11f49ee093b5c415d667bb4f436c6526d",
    ),
    ("darwin", "x86_64"): (
        "darwin-x64.tar.gz",
        "3cfed4795cd97277559763c5f56e711852d2cc2420bda1cea30c8aa9ac77ce0c",
    ),
}
NODE_BINARIES = {
    ("linux", "x86_64"): "596b5144ff242737f1c1be6a5f0ccb3907dbba2482344143cb1a6898633402a9",
    ("linux", "aarch64"): "79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f",
    ("darwin", "arm64"): "0d005c18e095027ca8f9fe1cc1126f767ee4ad7b004f4d6fb781ec4228a7c5d1",
    ("darwin", "x86_64"): "8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133",
}
CLIENTS = {
    "codex": ("@openai/codex", "latest"),
    "claude": ("@anthropic-ai/claude-code", "latest"),
    "opencode": ("@opencode/cli", "latest"),
    "pi": ("@earendil-works/pi-coding-agent", "latest"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024**2):
            digest.update(chunk)
    return digest.hexdigest()


def verify_node(record, platform, architecture):
    """Verify the already pinned archive/binary for the actual OS and CPU."""
    key = (platform, architecture)
    if key not in NODE_ARCHIVES or key not in NODE_BINARIES:
        raise ValueError("Node platform artifact is unavailable")
    if (
        record.get("version") != NODE_VERSION
        or record.get("archive_sha256") != NODE_ARCHIVES[key][1]
        or record.get("sha256") != NODE_BINARIES[key]
        or sha256(Path(record["directory"]) / "bin/node") != NODE_BINARIES[key]
    ):
        raise ValueError("Node archive/binary does not match the selected OS/CPU")


def verify_client(record):
    """Verify a resolved installation, never compare it to a historical build."""
    if (
        not isinstance(record.get("version"), str)
        or not record["version"]
        or record["version"] == "latest"
    ):
        raise ValueError("resolved native version is missing")
    if sha256(Path(record["executable"])) != record["sha256"]:
        raise ValueError("resolved native executable changed")
    if "lock_file" in record:
        if sha256(Path(record["lock_file"])) != record["lock_sha256"]:
            raise ValueError("resolved native lock changed")
    elif "archive_file" in record:
        if sha256(Path(record["archive_file"])) != record["archive_sha256"]:
            raise ValueError("resolved native archive changed")
    else:
        raise ValueError("resolved native installation integrity is missing")


def download(url: str, path: Path, expected: str) -> None:
    with urllib.request.urlopen(url) as response, path.open("xb") as stream:
        while chunk := response.read(1024**2):
            if stream.tell() + len(chunk) > 200 * 1024**2:
                raise ValueError("native prerequisite download exceeded budget")
            stream.write(chunk)
    if sha256(path) != expected:
        raise ValueError("native prerequisite checksum mismatch")


def extract_node(archive: Path, destination: Path) -> Path:
    with tarfile.open(archive) as source:
        roots = set()
        for member in source.getmembers():
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts or member.isdev() or member.islnk():
                raise ValueError("unsafe native prerequisite archive")
            target = destination / path
            if not target.resolve().is_relative_to(destination.resolve()):
                raise ValueError("archive path escaped destination")
            if member.issym() and not (target.parent / member.linkname).resolve().is_relative_to(
                destination.resolve()
            ):
                raise ValueError("archive symlink escaped destination")
            roots.add(path.parts[0])
            source.extract(member, destination, filter="data")
    if len(roots) != 1:
        raise ValueError("unexpected Node archive layout")
    return destination / roots.pop()


def npm_command(node: Path, arguments: list[str]) -> list[str]:
    return [str(node / "bin/node"), str(node / "lib/node_modules/npm/bin/npm-cli.js"), *arguments]


def client_executable(
    root: Path, client: str, platform: str, *, architecture: str = "x86_64"
) -> Path:
    if platform == "darwin" and architecture in {"arm64", "x86_64"}:
        label, triple = {
            "arm64": ("arm64", "aarch64"),
            "x86_64": ("x64", "x86_64"),
        }[architecture]
        relative = {
            "codex": f"@openai/codex-darwin-{label}/vendor/{triple}-apple-darwin/bin/codex",
            "claude": f"@anthropic-ai/claude-code-darwin-{label}/claude",
            "opencode": f"@opencode/cli-darwin-{label}/bin/opencode",
            "pi": ".bin/pi",
        }[client]
        return root / "node_modules" / relative
    if platform != "linux":
        raise ValueError("native client provisioning requires a supported Linux or macOS CPU")
    if architecture == "aarch64":
        if client not in {"codex", "claude", "opencode", "pi"}:
            raise ValueError(
                "native arm64 provisioning is currently Codex, Claude, OpenCode or Pi only"
            )
        relative = {
            "codex": "@openai/codex-linux-arm64/vendor/aarch64-unknown-linux-musl/bin/codex",
            "claude": "@anthropic-ai/claude-code-linux-arm64/claude",
            "opencode": "@opencode/cli-linux-arm64/bin/opencode",
            "pi": ".bin/pi",
        }[client]
        return root / "node_modules" / relative
    if architecture != "x86_64":
        raise ValueError("native client architecture is unavailable")
    relative = {
        "codex": "@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/bin/codex",
        "opencode": "@opencode/cli-linux-x64/bin/opencode",
        # The top-level npm bin points to a Windows stub until postinstall.
        # Select the integrity-locked Linux optional package without hooks.
        "claude": "@anthropic-ai/claude-code-linux-x64/claude",
        "pi": ".bin/pi",
    }[client]
    return root / "node_modules" / relative


def _npm_error_code(stderr):
    """Closed npm codes only; captured output never becomes diagnostic text."""
    if type(stderr) not in {bytes, str} or len(stderr) > 65536:
        return "unknown"
    raw = stderr.encode("utf-8", errors="replace") if type(stderr) is str else stderr
    if len(raw) > 65536:
        return "unknown"
    raw = re.sub(rb"\x1b\[[0-9;]*m", b"", raw)
    codes = re.findall(rb"^npm (?:error|ERR!) code ([A-Z][A-Z0-9_]{1,31})\r?$", raw, re.M)
    if len(codes) != 1 or codes[0] not in {
        b"E401",
        b"E403",
        b"E404",
        b"ETARGET",
        b"ERESOLVE",
        b"EINTEGRITY",
        b"EBADENGINE",
        b"EBADPLATFORM",
        b"ENOTFOUND",
        b"ECONNRESET",
        b"ETIMEDOUT",
        b"EAI_AGAIN",
        b"ENOSPC",
        b"EACCES",
        b"ENOENT",
        b"ENOVERSIONS",
        b"EUNSUPPORTEDPROTOCOL",
        b"EJSONPARSE",
    }:
        return "unknown"
    return codes[0].decode("ascii")


def _npm_run(client, phase, *args, **kwargs):
    try:
        return subprocess.run(*args, **kwargs)
    except subprocess.CalledProcessError as error:
        code = _npm_error_code(error.stderr)
        status = error.returncode
        if type(status) is not int or not -255 <= status <= 255:
            status = "unknown"
        # Diagnostic output cannot replace the original acquisition failure.
        with suppress(Exception):
            print(
                f"native provision: client={client} phase={phase} failed "
                f"returncode={status} npm_code={code}",
                file=sys.stderr,
                flush=True,
            )
        raise


def install_client(
    node: Path,
    destination: Path,
    client: str,
    *,
    architecture: str = "x86_64",
    platform: str = "linux",
) -> dict:
    package, tag = CLIENTS[client]
    client_executable(destination, client, platform, architecture=architecture)
    destination.mkdir(mode=0o700)
    home = destination / "home"
    home.mkdir()
    environment = {"HOME": str(home), "PATH": str(node / "bin") + ":/usr/bin:/bin"}
    print(f"native provision: client={client} phase=resolve", file=sys.stderr, flush=True)
    version = json.loads(
        _npm_run(
            client,
            "resolve",
            npm_command(
                node,
                [
                    "view",
                    package + "@" + tag,
                    "version",
                    "--json",
                    "--prefer-online",
                    "--registry=https://registry.npmjs.org/",
                    "--cache",
                    str(destination / "cache"),
                ],
            ),
            cwd=destination,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    )
    if not isinstance(version, str) or not version or version == "latest":
        raise ValueError("latest native release resolution is invalid")
    (destination / "package.json").write_text(
        json.dumps(
            {
                "name": f"git-harness-native-{client}",
                "version": "0.0.0",
                "private": True,
                "dependencies": {package: version},
            }
        )
    )
    print(f"native provision: client={client} phase=lock", file=sys.stderr, flush=True)
    _npm_run(
        client,
        "lock",
        npm_command(
            node,
            [
                "install",
                "--package-lock-only",
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
                "--registry=https://registry.npmjs.org/",
                "--cache",
                str(destination / "cache"),
            ],
        ),
        cwd=destination,
        env=environment,
        check=True,
        capture_output=True,
    )
    lock = destination / "package-lock.json"
    value = json.loads(lock.read_text())
    if (
        value["packages"][""]["dependencies"] != {package: version}
        or value["packages"]["node_modules/" + package]["version"] != version
    ):
        raise ValueError("resolved native dependency lock differs from latest resolution")
    for key, record in value["packages"].items():
        if key and (
            not record.get("integrity")
            or not record.get("resolved", "").startswith("https://registry.npmjs.org/")
        ):
            raise ValueError("resolved native dependency lock lacks public-registry integrity")
    print(f"native provision: client={client} phase=ci", file=sys.stderr, flush=True)
    _npm_run(
        client,
        "ci",
        npm_command(
            node,
            [
                "ci",
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
                "--cache",
                str(destination / "cache"),
            ],
        ),
        cwd=destination,
        env=environment,
        check=True,
        capture_output=True,
    )
    print(f"native provision: client={client} phase=verify", file=sys.stderr, flush=True)
    executable = client_executable(
        destination, client, platform, architecture=architecture
    ).resolve()
    if not executable.is_relative_to(destination.resolve()) or not executable.is_file():
        raise ValueError("resolved native executable is unavailable")
    installed = json.loads((destination / "node_modules" / package / "package.json").read_text())
    if installed.get("name") != package or installed.get("version") != version:
        raise ValueError("installed native package differs from resolved latest release")
    return {
        "version": version,
        "package": package,
        "platform": platform,
        "architecture": architecture,
        "source": "https://registry.npmjs.org/" + package,
        "executable": str(executable),
        "sha256": sha256(executable),
        "lock_sha256": sha256(lock),
        "lock_file": str(lock),
    }
