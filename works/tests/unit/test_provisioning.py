import hashlib
import io
import json
import tarfile
from contextlib import contextmanager
from pathlib import Path

import pytest

from tests.support.provisioning import (
    CLIENTS,
    client_executable,
    download,
    extract_node,
    install_client,
    npm_command,
    sha256,
)

pytestmark = pytest.mark.unit


def test_claude_uses_verified_linux_package_without_windows_postinstall_stub(tmp_path):
    assert client_executable(tmp_path, "claude", "linux") == (
        tmp_path / "node_modules/@anthropic-ai/claude-code-linux-x64/claude"
    )


@pytest.mark.parametrize("client", CLIENTS)
def test_integrity_locks_pin_exact_client_and_every_download(client):
    lock = json.loads((Path(__file__).parents[1] / "native/locks" / f"{client}.json").read_text())
    package, version = CLIENTS[client]
    assert lock["lockfileVersion"] == 3
    assert lock["packages"][""]["dependencies"] == {package: version}
    assert lock["packages"][f"node_modules/{package}"]["version"] == version
    for name, record in lock["packages"].items():
        if name:
            assert record["resolved"].startswith("https://registry.npmjs.org/")
            assert record["integrity"].startswith("sha512-")


def test_download_checksum_and_private_artifact_creation(tmp_path, monkeypatch):
    import urllib.request

    @contextmanager
    def fake_response(url, timeout):
        assert url == "https://example.invalid/pinned" and timeout == 20
        yield io.BytesIO(b"synthetic archive")

    monkeypatch.setattr(urllib.request, "urlopen", fake_response)
    path = tmp_path / "archive"
    expected = hashlib.sha256(b"synthetic archive").hexdigest()
    download("https://example.invalid/pinned", path, expected)
    assert sha256(path) == expected
    with pytest.raises(FileExistsError):
        download("https://example.invalid/pinned", path, expected)
    with pytest.raises(ValueError, match="checksum"):
        download("https://example.invalid/pinned", tmp_path / "bad", "0" * 64)


@pytest.mark.parametrize(
    "name,link", [("../escape", None), ("/absolute", None), ("node/link", "/escape")]
)
def test_archives_cannot_escape_destination(tmp_path, name, link):
    archive = tmp_path / "malformed.tar"
    with tarfile.open(archive, "w") as output:
        info = tarfile.TarInfo(name)
        if link:
            info.type = tarfile.SYMTYPE
            info.linkname = link
        output.addfile(info)
    with pytest.raises(ValueError):
        extract_node(archive, tmp_path / "output")


def test_native_install_uses_lock_ci_without_hooks_or_user_environment(tmp_path, monkeypatch):
    import subprocess

    node = tmp_path / "node"
    destination = tmp_path / "native-codex"

    def fake_run(argv, **kwargs):
        assert argv[:2] == npm_command(node, [])
        assert "ci" in argv and "--ignore-scripts" in argv
        assert set(kwargs["env"]) == {"HOME", "PATH"}
        binary = client_executable(destination, "codex", "linux")
        binary.parent.mkdir(parents=True)
        binary.write_text("synthetic pinned binary")

    monkeypatch.setattr(subprocess, "run", fake_run)
    pin = install_client(node, destination, "codex", Path(__file__).parents[1] / "native/locks")
    assert pin["version"] == "0.165.0" and pin["sha256"]
    with pytest.raises(FileExistsError):
        install_client(node, destination, "codex", Path(__file__).parents[1] / "native/locks")
    with pytest.raises(ValueError, match="Linux"):
        client_executable(destination, "codex", "darwin")


def test_arm64_keeps_exact_locked_candidates_and_refuses_unknown_clients(tmp_path):
    assert client_executable(tmp_path, "codex", "linux", architecture="aarch64") == (
        tmp_path
        / "node_modules/@openai/codex-linux-arm64/vendor/aarch64-unknown-linux-musl/bin/codex"
    )
    assert client_executable(tmp_path, "claude", "linux", architecture="aarch64") == (
        tmp_path / "node_modules/@anthropic-ai/claude-code-linux-arm64/claude"
    )
    assert client_executable(tmp_path, "opencode", "linux", architecture="aarch64") == (
        tmp_path / "node_modules/@opencode/cli-linux-arm64/bin/opencode"
    )
    assert client_executable(tmp_path, "pi", "linux", architecture="aarch64") == (
        tmp_path / "node_modules/.bin/pi"
    )
    with pytest.raises(ValueError, match="only"):
        client_executable(tmp_path, "unknown-client", "linux", architecture="aarch64")
    with pytest.raises(ValueError, match="architecture"):
        client_executable(tmp_path, "codex", "linux", architecture="unknown")
    from tests.support.provisioning import NODE_ARCHIVES

    assert NODE_ARCHIVES[("linux", "aarch64")] == (
        "linux-arm64.tar.xz",
        "0b2d9f564b6594222a62c82e1df2efe119dd4a4aff29644f4dd325bf360b6bcc",
    )
    assert CLIENTS["codex"][1] == "0.165.0"
    assert CLIENTS["claude"][1] == "2.1.295"


@pytest.mark.parametrize(
    ("client", "version", "suffix"),
    [
        ("claude", "2.1.295", "/claude-code-linux-arm64/claude"),
        ("opencode", "2.0.23", "/cli-linux-arm64/bin/opencode"),
        ("pi", "0.80.6", "/pi-coding-agent/dist/cli.js"),
    ],
)
def test_arm64_installs_unchanged_lock_without_scripts(
    tmp_path, monkeypatch, client, version, suffix
):
    import subprocess

    node = tmp_path / "node"
    destination = tmp_path / ("native-" + client)
    locks = Path(__file__).parents[1] / "native/locks"

    def fake_run(argv, **kwargs):
        assert argv[:2] == npm_command(node, [])
        assert "ci" in argv and "--ignore-scripts" in argv
        assert set(kwargs["env"]) == {"HOME", "PATH"}
        assert (destination / "package-lock.json").read_bytes() == (
            locks / (client + ".json")
        ).read_bytes()
        executable = client_executable(destination, client, "linux", architecture="aarch64")
        executable.parent.mkdir(parents=True)
        if client == "pi":
            entry = destination / "node_modules/@earendil-works/pi-coding-agent/dist/cli.js"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(b"synthetic locked arm64 client")
            executable.symlink_to("../@earendil-works/pi-coding-agent/dist/cli.js")
        else:
            executable.write_bytes(b"synthetic locked arm64 client")

    monkeypatch.setattr(subprocess, "run", fake_run)
    pin = install_client(node, destination, client, locks, architecture="aarch64")
    assert pin["version"] == version
    assert pin["lock_sha256"] == sha256(locks / (client + ".json"))
    assert pin["executable"].endswith(suffix)
