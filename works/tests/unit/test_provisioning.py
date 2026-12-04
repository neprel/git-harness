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


@pytest.mark.parametrize("change", ["name", "link", "extra", "size", "binary"])
@pytest.mark.parametrize("platform, architecture", [("linux", "aarch64"), ("darwin", "x86_64")])
def test_antigravity_archive_cannot_substitute_members_or_unverified_binary(
    tmp_path, monkeypatch, change, platform, architecture
):
    from tests.native.antigravity import provision
    from tests.support import provisioning

    def download_archive(url, path, digest):
        assert url == (provision.MAC_ARCHIVE_URL if platform == "darwin" else provision.ARCHIVE_URL)
        assert digest == (
            provision.MAC_ARCHIVE_SHA256 if platform == "darwin" else provision.ARCHIVE_SHA256
        )
        with tarfile.open(path, "w:gz") as archive:
            member = tarfile.TarInfo("../escape" if change == "name" else "antigravity")
            member.size = 3
            if change == "link":
                member.type = tarfile.SYMTYPE
                member.linkname = "/unrelated"
                member.size = 0
            archive.addfile(member, io.BytesIO(b"bad") if member.isfile() else None)
            if change == "extra":
                archive.addfile(tarfile.TarInfo("unrelated"))

    monkeypatch.setattr(provisioning, "download", download_archive)
    monkeypatch.setattr(
        provision,
        "MAC_BINARY_SIZE" if platform == "darwin" else "BINARY_SIZE",
        4 if change == "size" else 3,
    )
    with pytest.raises(AssertionError if change == "binary" else ValueError):
        provision.provision(tmp_path / "private", platform=platform, architecture=architecture)
    assert not (tmp_path / "escape").exists()


@pytest.mark.parametrize("platform, architecture", [("linux", "aarch64"), ("darwin", "x86_64")])
def test_antigravity_verified_member_is_data_only_and_destination_is_exclusive(
    tmp_path, monkeypatch, platform, architecture
):
    from tests.native.antigravity import provision
    from tests.support import provisioning

    def download_archive(url, path, digest):
        with tarfile.open(path, "w:gz") as archive:
            member = tarfile.TarInfo("antigravity")
            member.size = 4
            archive.addfile(member, io.BytesIO(b"data"))

    def verified(binary, **options):
        assert binary.read_bytes() == b"data"
        assert options == (
            {"platform": platform, "architecture": architecture} if platform == "darwin" else {}
        )
        return {"clients": {"antigravity": {"synthetic_verified": True}}}

    monkeypatch.setattr(provisioning, "download", download_archive)
    monkeypatch.setattr(provision, "MAC_BINARY_SIZE" if platform == "darwin" else "BINARY_SIZE", 4)
    monkeypatch.setattr(provision, "manifest", verified)
    target = tmp_path / "private"
    assert provision.provision(target, platform=platform, architecture=architecture) == {
        "synthetic_verified": True
    }
    assert (target / "antigravity").stat().st_mode & 0o777 == 0o700
    with pytest.raises(FileExistsError):
        provision.provision(target, platform=platform, architecture=architecture)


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


@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_native_install_uses_lock_ci_without_hooks_or_user_environment(
    tmp_path, monkeypatch, platform
):
    import subprocess

    node = tmp_path / "node"
    destination = tmp_path / "native-codex"

    def fake_run(argv, **kwargs):
        assert argv[:2] == npm_command(node, [])
        assert "ci" in argv and "--ignore-scripts" in argv
        assert set(kwargs["env"]) == {"HOME", "PATH"}
        binary = client_executable(destination, "codex", platform)
        binary.parent.mkdir(parents=True)
        binary.write_text("synthetic pinned binary")

    monkeypatch.setattr(subprocess, "run", fake_run)
    pin = install_client(
        node, destination, "codex", Path(__file__).parents[1] / "native/locks", platform=platform
    )
    assert pin["version"] == "0.165.0" and pin["sha256"]
    with pytest.raises(FileExistsError):
        install_client(
            node,
            destination,
            "codex",
            Path(__file__).parents[1] / "native/locks",
            platform=platform,
        )
    with pytest.raises(ValueError, match="Linux"):
        client_executable(destination, "codex", "unsupported")


@pytest.mark.parametrize(
    "client, relative",
    [
        ("codex", "@openai/codex-darwin-x64/vendor/x86_64-apple-darwin/bin/codex"),
        ("claude", "@anthropic-ai/claude-code-darwin-x64/claude"),
        ("opencode", "@opencode/cli-darwin-x64/bin/opencode"),
        ("pi", ".bin/pi"),
    ],
)
def test_macos_intel_selects_locked_native_package_without_installer(tmp_path, client, relative):
    assert client_executable(tmp_path, client, "darwin") == tmp_path / "node_modules" / relative
    with pytest.raises(ValueError):
        client_executable(tmp_path, client, "darwin", architecture="arm64")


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


@pytest.mark.parametrize(
    "os_name,architecture,client,change",
    [("darwin", "x86_64", "pi", change) for change in ("valid", "hash", "magic", "cpu")]
    + [("darwin", "x86_64", "all", "valid"), ("linux", "aarch64", "all", "valid")],
)
def test_pi_provision_records_only_verified_platform_addon(
    monkeypatch, tmp_path, os_name, architecture, client, change
):
    import sys

    from git_harness.harnesses.pi import native
    from scripts import provision_native as provision
    from tests.native.antigravity import provision as agy

    destination = tmp_path / "new"
    checked, installs, agy_calls = [], [], []
    arm_hash = "38ce36bb76a741d23d3bcedafd4f84965ed9b7e12aef30f80cfb2b07035df0cf"
    mac_hash = "57a7dad2e361cf1f5537c5e0f4b7d40d6ca793a8aa133d14f1330bd7c5670d70"
    real_sha = provision.sha256

    def download(url, path, digest):
        path.write_bytes(b"synthetic archive, not extracted or executed")

    def extract(archive, target):
        node = target / "fake-node"
        (node / "bin").mkdir(parents=True)
        (node / "bin/node").write_bytes(b"synthetic node, never executed")
        return node

    def install(node, target, name, locks, **options):
        installs.append((name, options))
        if name != "pi":
            entry = target / "bin" / name
            entry.parent.mkdir(parents=True)
            header = bytearray(64)
            if os_name == "darwin":
                header[:8] = b"\xcf\xfa\xed\xfe" + (0x01000007).to_bytes(4, "little")
            else:
                header[:6] = b"\x7fELF\x02\x01"
                header[18:20] = (183).to_bytes(2, "little")
            entry.write_bytes(header)
        else:
            root = target / "node_modules/@earendil-works/pi-coding-agent"
            entry = root / "dist/cli.js"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(b"synthetic JS, never executed")
            suffix = "darwin-x64" if os_name == "darwin" else "linux-arm64-gnu"
            addon = root / f"node_modules/@mariozechner/clipboard-{suffix}/clipboard.{suffix}.node"
            addon.parent.mkdir(parents=True)
            header = bytearray(64)
            if os_name == "darwin":
                header[:8] = b"\xcf\xfa\xed\xfe" + (0x01000007).to_bytes(4, "little")
                if change == "magic":
                    header[0] = 0
                if change == "cpu":
                    header[4:8] = (0x0100000C).to_bytes(4, "little")
            else:
                header[:6] = b"\x7fELF\x02\x01"
                header[18:20] = (183).to_bytes(2, "little")
            addon.write_bytes(header)
        return {"version": provision.CLIENTS[name][1], "executable": str(entry)}

    def digest(path):
        if path.name.startswith("clipboard."):
            return "0" * 64 if change == "hash" else mac_hash if os_name == "darwin" else arm_hash
        return real_sha(path)

    monkeypatch.chdir(provision.ROOT)
    monkeypatch.setattr(provision, "sys", type("System", (), {"platform": os_name}))
    monkeypatch.setattr(provision.platform, "machine", lambda: architecture)
    monkeypatch.setattr(provision, "download", download)
    monkeypatch.setattr(provision, "extract_node", extract)
    monkeypatch.setattr(provision, "install_client", install)
    monkeypatch.setattr(provision, "sha256", digest)
    monkeypatch.setattr(native, "client_files", lambda *values: checked.append(values))

    def provision_agy(path, **options):
        agy_calls.append((path, options))
        return {"version": "1.5.20"}

    monkeypatch.setattr(agy, "provision", provision_agy)
    monkeypatch.setattr(
        sys, "argv", ["provision_native", "--destination", str(destination), "--client", client]
    )
    if change != "valid":
        with pytest.raises(AssertionError):
            provision.main()
        assert not (destination / "manifest.json").exists()
    else:
        provision.main()
        manifest = json.loads((destination / "manifest.json").read_text())
        pin = manifest["clients"]["pi"]
        assert pin["architecture"] == architecture
        key = "optional_darwin_addon" if os_name == "darwin" else "optional_arm_addon"
        assert pin[key]["sha256"] == (mac_hash if os_name == "darwin" else arm_hash)
        assert pin[key]["mach_o_cpu" if os_name == "darwin" else "elf_machine"] == (
            0x01000007 if os_name == "darwin" else 183
        )
        assert ("optional_arm_addon" if os_name == "darwin" else "optional_darwin_addon") not in pin
        assert len(installs) == (1 if client == "pi" else 4)
        if client == "all":
            assert set(manifest["clients"]) == {*provision.CLIENTS, "antigravity"}
            assert {name for name, _ in installs} == set(provision.CLIENTS)
            assert all(
                options == {"architecture": architecture, "platform": os_name}
                for _, options in installs
            )
            assert agy_calls == [
                (destination / "antigravity", {"platform": os_name, "architecture": architecture})
            ]
        else:
            assert agy_calls == []
    assert len(checked) == 1
