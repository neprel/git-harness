import hashlib
import io
import json
import tarfile
from contextlib import contextmanager
from pathlib import Path

import pytest

from tests.support.provisioning import (
    CLIENTS,
    NODE_ARCHIVES,
    NODE_BINARIES,
    NODE_VERSION,
    client_executable,
    download,
    extract_node,
    install_client,
    npm_command,
    sha256,
    verify_node,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("key", list(NODE_ARCHIVES))
@pytest.mark.parametrize("change", [None, "version", "archive", "declared-binary", "binary"])
def test_node_verification_binds_version_archive_binary_and_actual_cpu(
    tmp_path, monkeypatch, key, change
):
    assert set(NODE_BINARIES) == set(NODE_ARCHIVES)
    binary = tmp_path / "bin/node"
    binary.parent.mkdir(exist_ok=True)
    binary.write_bytes(b"synthetic Node data; never executed")
    digest = sha256(binary)
    monkeypatch.setitem(NODE_BINARIES, key, digest)
    record = dict(
        version=NODE_VERSION,
        directory=str(tmp_path),
        sha256=digest,
        archive_sha256=NODE_ARCHIVES[key][1],
    )
    if change == "version":
        record["version"] = "0.0.0"
    elif change == "archive":
        record["archive_sha256"] = "0" * 64
    elif change == "declared-binary":
        record["sha256"] = "0" * 64
    elif change == "binary":
        binary.write_bytes(b"changed")
    if change:
        with pytest.raises(ValueError, match="OS/CPU"):
            verify_node(record, *key)
    else:
        verify_node(record, *key)
        with pytest.raises(ValueError, match="unavailable"):
            verify_node(record, key[0], "unsupported")


class PhaseStream(io.StringIO):
    def __init__(self):
        super().__init__()
        self.flushed = ""

    def flush(self):
        self.flushed = self.getvalue()


def release_metadata(version, platform="linux", architecture="x86_64"):
    name = (
        "agy_cli_linux_arm64.tar.gz"
        if platform == "linux"
        else "agy_cli_mac_arm64.tar.gz"
        if architecture == "arm64"
        else "agy_cli_mac_x64.tar.gz"
    )
    return {
        "tag_name": version,
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": name,
                "digest": "sha256:" + "a" * 64,
                "browser_download_url": "https://github.com/google-antigravity/antigravity-cli/releases/download/"
                + version
                + "/"
                + name,
            }
        ],
    }


def mock_release(monkeypatch, metadata):
    import urllib.request

    from tests.native.antigravity import provision

    @contextmanager
    def response(request):
        assert request.full_url == provision.LATEST_URL
        yield io.BytesIO(json.dumps(metadata).encode())

    monkeypatch.setattr(urllib.request, "urlopen", response)


@pytest.mark.parametrize("change", ["name", "link", "extra", "empty"])
@pytest.mark.parametrize(
    "platform, architecture", [("linux", "aarch64"), ("darwin", "x86_64"), ("darwin", "arm64")]
)
def test_antigravity_archive_cannot_substitute_members(
    tmp_path, monkeypatch, change, platform, architecture
):
    from tests.native.antigravity import provision
    from tests.support import provisioning

    mock_release(monkeypatch, release_metadata("v9.0.0", platform, architecture))

    def download_archive(url, path, digest):
        assert "/v9.0.0/" in url and digest == "a" * 64
        with tarfile.open(path, "w:gz") as archive:
            member = tarfile.TarInfo("../escape" if change == "name" else "antigravity")
            member.size = 0 if change == "empty" else 3
            if change == "link":
                member.type = tarfile.SYMTYPE
                member.linkname = "/unrelated"
                member.size = 0
            archive.addfile(member, io.BytesIO(b"bad") if member.isfile() else None)
            if change == "extra":
                archive.addfile(tarfile.TarInfo("unrelated"))

    monkeypatch.setattr(provisioning, "download", download_archive)
    with pytest.raises(ValueError):
        provision.provision(tmp_path / "private", platform=platform, architecture=architecture)
    assert not (tmp_path / "escape").exists()


@pytest.mark.parametrize(
    "platform, architecture", [("linux", "aarch64"), ("darwin", "x86_64"), ("darwin", "arm64")]
)
def test_antigravity_resolves_each_latest_release_and_records_actual_artifacts(
    tmp_path, monkeypatch, platform, architecture
):
    from tests.native.antigravity import provision
    from tests.support import provisioning

    for index, body in enumerate((b"data", b"changed binary bytes and size")):
        if platform == "darwin":
            cpu = 0x0100000C if architecture == "arm64" else 0x01000007
            body = b"\xcf\xfa\xed\xfe" + cpu.to_bytes(4, "little") + body
        version = f"v9.{index}.0"
        archive = tmp_path / f"release{index}.tgz"
        with tarfile.open(archive, "w:gz") as output:
            member = tarfile.TarInfo("antigravity")
            member.size = len(body)
            output.addfile(member, io.BytesIO(body))
        metadata = release_metadata(version, platform, architecture)
        metadata["assets"][0]["digest"] = "sha256:" + sha256(archive)
        mock_release(monkeypatch, metadata)
        # Only download response is mocked; real checksum and extraction are tested.
        real_open = provision.urllib.request.urlopen

        @contextmanager
        def response(request, metadata=metadata, archive=archive, real_open=real_open):
            if isinstance(request, str):
                assert request == metadata["assets"][0]["browser_download_url"]
                yield io.BytesIO(archive.read_bytes())
            else:
                with real_open(request) as result:
                    yield result

        monkeypatch.setattr(provision.urllib.request, "urlopen", response)
        target = tmp_path / f"private{index}"
        record = provision.provision(target, platform=platform, architecture=architecture)
        assert record["version"] == version[1:]
        assert Path(record["executable"]).read_bytes() == body
        assert record["archive_sha256"] == sha256(archive)
        assert record["source"] == metadata["assets"][0]["browser_download_url"]
        provisioning.verify_client(record)
        assert (target / "antigravity").stat().st_mode & 0o777 == 0o700
        with pytest.raises(FileExistsError):
            provision.provision(target, platform=platform, architecture=architecture)


@pytest.mark.parametrize("architecture", ["arm64", "x86_64"])
@pytest.mark.parametrize("change", ["magic", "cpu"])
def test_macos_antigravity_refuses_integrity_valid_archive_with_wrong_cpu(
    tmp_path, monkeypatch, architecture, change
):
    from tests.native.antigravity import provision

    cpu = 0x0100000C if architecture == "arm64" else 0x01000007
    header = b"BAD!" if change == "magic" else b"\xcf\xfa\xed\xfe"
    header += (0 if change == "cpu" else cpu).to_bytes(4, "little")
    archive = tmp_path / "verified.tgz"
    with tarfile.open(archive, "w:gz") as output:
        member = tarfile.TarInfo("antigravity")
        member.size = len(header)
        output.addfile(member, io.BytesIO(header))
    metadata = release_metadata("v9.0.0", "darwin", architecture)
    metadata["assets"][0]["digest"] = "sha256:" + sha256(archive)

    @contextmanager
    def response(request):
        if isinstance(request, str):
            assert request == metadata["assets"][0]["browser_download_url"]
            yield io.BytesIO(archive.read_bytes())
        else:
            assert request.full_url == provision.LATEST_URL
            yield io.BytesIO(json.dumps(metadata).encode())

    monkeypatch.setattr(provision.urllib.request, "urlopen", response)
    with pytest.raises(ValueError, match="CPU"):
        provision.provision(tmp_path / "new", platform="darwin", architecture=architecture)


@pytest.mark.parametrize(
    "change", ["draft", "prerelease", "tag", "missing", "duplicate", "digest", "url"]
)
def test_antigravity_latest_failure_never_falls_back(monkeypatch, change):
    from tests.native.antigravity import provision

    metadata = release_metadata("v9.0.0")
    if change in {"draft", "prerelease"}:
        metadata[change] = True
    elif change == "tag":
        metadata["tag_name"] = None
    elif change == "missing":
        metadata["assets"] = []
    elif change == "duplicate":
        metadata["assets"] *= 2
    else:
        metadata["assets"][0]["digest" if change == "digest" else "browser_download_url"] = (
            "untrusted"
        )
    mock_release(monkeypatch, metadata)
    with pytest.raises(ValueError):
        provision.latest_asset("linux", "aarch64")


def test_claude_uses_verified_linux_package_without_windows_postinstall_stub(tmp_path):
    assert client_executable(tmp_path, "claude", "linux") == (
        tmp_path / "node_modules/@anthropic-ai/claude-code-linux-x64/claude"
    )


@pytest.mark.parametrize("client", CLIENTS)
def test_historical_integrity_locks_preserve_exact_client_and_every_download(client):
    lock = json.loads((Path(__file__).parents[1] / "native/locks" / f"{client}.json").read_text())
    package, _ = CLIENTS[client]
    version = lock["packages"][f"node_modules/{package}"]["version"]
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
    def fake_response(url):
        assert url == "https://example.invalid/pinned"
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


def mock_npm(
    monkeypatch,
    node,
    destination,
    client,
    version,
    *,
    platform="linux",
    architecture="x86_64",
    defect=None,
):
    import subprocess
    from types import SimpleNamespace

    calls = []
    package = CLIENTS[client][0]

    def run(argv, **kwargs):
        assert argv[:2] == npm_command(node, [])
        assert set(kwargs["env"]) == {"HOME", "PATH"}
        assert kwargs["env"]["HOME"] == str(destination / "home")
        assert kwargs["cwd"] == destination and kwargs["check"]
        command = argv[2]
        calls.append(command)
        if command == "view":
            assert package + "@latest" in argv and "--prefer-online" in argv
            if defect == "offline":
                raise subprocess.CalledProcessError(1, argv)
            return SimpleNamespace(stdout=json.dumps(None if defect == "resolution" else version))
        assert "--ignore-scripts" in argv and "--no-audit" in argv and "--no-fund" in argv
        if command == "install":
            assert "--package-lock-only" in argv
            assert json.loads((destination / "package.json").read_text())["dependencies"] == {
                package: version
            }
            record = {
                "version": "wrong" if defect == "lock_version" else version,
                "integrity": "sha512-synthetic",
                "resolved": "https://registry.npmjs.org/example.tgz",
            }
            if defect == "integrity":
                del record["integrity"]
            if defect == "registry":
                record["resolved"] = "https://other.invalid/package.tgz"
            (destination / "package-lock.json").write_text(
                json.dumps(
                    {
                        "packages": {
                            "": {"dependencies": {package: version}},
                            "node_modules/" + package: record,
                        }
                    }
                )
            )
        elif command == "ci":
            executable = client_executable(destination, client, platform, architecture=architecture)
            executable.parent.mkdir(parents=True, exist_ok=True)
            if defect != "missing":
                if defect == "escape":
                    outside = destination.parent / "outside"
                    outside.write_bytes(b"outside")
                    executable.symlink_to(outside)
                else:
                    executable.write_bytes(b"synthetic client " + version.encode())
            installed = destination / "node_modules" / package / "package.json"
            installed.parent.mkdir(parents=True, exist_ok=True)
            installed.write_text(
                json.dumps(
                    {"name": package, "version": "wrong" if defect == "installed" else version}
                )
            )
        else:
            pytest.fail("unexpected npm command")
        return SimpleNamespace(stdout="")

    monkeypatch.setattr(subprocess, "run", run)
    return calls


@pytest.mark.parametrize("client", CLIENTS)
@pytest.mark.parametrize("platform,architecture", [("linux", "aarch64"), ("darwin", "x86_64")])
def test_native_install_resolves_latest_each_time_and_uses_fresh_integrity_lock(
    tmp_path, monkeypatch, client, platform, architecture
):
    from tests.support.provisioning import verify_client

    monkeypatch.setenv("GITHUB_TOKEN", "synthetic-job-token-not-a-credential")
    node = tmp_path / "node"
    for index in range(2):
        destination = tmp_path / f"native{index}"
        version = f"9.{index}.0"
        calls = mock_npm(
            monkeypatch,
            node,
            destination,
            client,
            version,
            platform=platform,
            architecture=architecture,
        )
        record = install_client(
            node, destination, client, platform=platform, architecture=architecture
        )
        assert calls == ["view", "install", "ci"]
        assert record["version"] == version
        assert record["lock_sha256"] == sha256(destination / "package-lock.json")
        verify_client(record)
        with pytest.raises(FileExistsError):
            install_client(node, destination, client, platform=platform, architecture=architecture)


@pytest.mark.parametrize(
    "defect",
    [
        "offline",
        "resolution",
        "lock_version",
        "integrity",
        "registry",
        "installed",
        "missing",
        "escape",
    ],
)
def test_latest_install_failure_has_no_fallback(tmp_path, monkeypatch, defect, capsys):
    import subprocess

    node, destination = tmp_path / "node", tmp_path / "native"
    calls = mock_npm(monkeypatch, node, destination, "codex", "9.0.0", defect=defect)
    with pytest.raises(subprocess.CalledProcessError if defect == "offline" else ValueError):
        install_client(node, destination, "codex")
    assert calls.count("view") == 1
    assert ("ci" in calls) == (defect in {"installed", "missing", "escape"})
    phases = ["resolve"]
    if defect not in {"offline", "resolution"}:
        phases.append("lock")
    if "ci" in calls:
        phases += ["ci", "verify"]
    captured = capsys.readouterr()
    assert captured.out == ""
    lines = [f"native provision: client=codex phase={phase}" for phase in phases]
    if defect == "offline":
        lines.append(
            "native provision: client=codex phase=resolve failed returncode=1 npm_code=unknown"
        )
    assert captured.err.splitlines() == lines


@pytest.mark.parametrize("artifact", ["executable", "lock_file", "archive_file"])
def test_manifest_integrity_refuses_changed_installed_artifact(tmp_path, artifact):
    from tests.support.provisioning import verify_client

    executable, provenance = tmp_path / "client", tmp_path / "provenance"
    executable.write_bytes(b"client")
    provenance.write_bytes(b"integrity")
    key = "archive_file" if artifact == "archive_file" else "lock_file"
    record = {
        "version": "9.0.0",
        "executable": str(executable),
        "sha256": sha256(executable),
        key: str(provenance),
        "archive_sha256" if key == "archive_file" else "lock_sha256": sha256(provenance),
    }
    verify_client(record)
    Path(record[artifact]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        verify_client(record)


@pytest.mark.parametrize(
    "client, relative",
    [
        ("codex", "@openai/codex-darwin-x64/vendor/x86_64-apple-darwin/bin/codex"),
        ("claude", "@anthropic-ai/claude-code-darwin-x64/claude"),
        ("opencode", "@opencode/cli-darwin-x64/bin/opencode"),
        ("pi", ".bin/pi"),
    ],
)
@pytest.mark.parametrize("architecture", ["x86_64", "arm64"])
def test_macos_selects_locked_native_package_without_installer(
    tmp_path, client, relative, architecture
):
    if architecture == "arm64":
        relative = relative.replace("darwin-x64", "darwin-arm64").replace(
            "x86_64-apple", "aarch64-apple"
        )
    assert (
        client_executable(tmp_path, client, "darwin", architecture=architecture)
        == tmp_path / "node_modules" / relative
    )
    with pytest.raises(ValueError):
        client_executable(tmp_path, client, "darwin", architecture="unsupported")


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
    assert CLIENTS["codex"][1] == "latest"
    assert CLIENTS["claude"][1] == "latest"


@pytest.mark.parametrize(
    "os_name,architecture,client,change",
    [
        ("darwin", cpu, "pi", change)
        for cpu in ("x86_64", "arm64")
        for change in ("valid", "hash", "missing", "magic", "cpu")
    ]
    + [
        ("darwin", "x86_64", "all", "valid"),
        ("darwin", "arm64", "all", "valid"),
        ("linux", "aarch64", "all", "valid"),
    ],
)
def test_pi_provision_records_only_verified_platform_addon(
    monkeypatch, tmp_path, os_name, architecture, client, change, capsys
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
    mac_cpu = 0x0100000C if architecture == "arm64" else 0x01000007

    def download(url, path, digest):
        path.write_bytes(b"synthetic archive, not extracted or executed")

    def extract(archive, target):
        node = target / "fake-node"
        (node / "bin").mkdir(parents=True)
        (node / "bin/node").write_bytes(b"synthetic node, never executed")
        monkeypatch.setitem(NODE_BINARIES, (os_name, architecture), sha256(node / "bin/node"))
        return node

    def install(node, target, name, **options):
        installs.append((name, options))
        if name != "pi":
            entry = target / "bin" / name
            entry.parent.mkdir(parents=True)
            header = bytearray(64)
            if os_name == "darwin":
                header[:8] = b"\xcf\xfa\xed\xfe" + mac_cpu.to_bytes(4, "little")
            else:
                header[:6] = b"\x7fELF\x02\x01"
                header[18:20] = (183).to_bytes(2, "little")
            entry.write_bytes(header)
        else:
            root = target / "node_modules/@earendil-works/pi-coding-agent"
            entry = root / "dist/cli.js"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(b"synthetic JS, never executed")
            suffix = (
                ("darwin-arm64" if architecture == "arm64" else "darwin-x64")
                if os_name == "darwin"
                else "linux-arm64-gnu"
            )
            addon = root / f"node_modules/@mariozechner/clipboard-{suffix}/clipboard.{suffix}.node"
            addon.parent.mkdir(parents=True)
            header = bytearray(64)
            if os_name == "darwin":
                header[:8] = b"\xcf\xfa\xed\xfe" + mac_cpu.to_bytes(4, "little")
                if change == "magic":
                    header[0] = 0
                if change == "cpu":
                    header[4:8] = (0x01000007 if architecture == "arm64" else 0x0100000C).to_bytes(
                        4, "little"
                    )
            else:
                header[:6] = b"\x7fELF\x02\x01"
                header[18:20] = (183).to_bytes(2, "little")
            if change != "missing":
                addon.write_bytes(header)
        return {"version": "9.0.0", "executable": str(entry)}

    def digest(path):
        if path.name.startswith("clipboard."):
            return "0" * 64 if change == "hash" else mac_hash if os_name == "darwin" else arm_hash
        return real_sha(path)

    monkeypatch.chdir(provision.ROOT)
    monkeypatch.setattr(
        provision, "sys", type("System", (), {"platform": os_name, "stderr": sys.stderr})
    )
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
    if change in {"magic", "cpu"}:
        with pytest.raises(AssertionError):
            provision.main()
        assert not (destination / "manifest.json").exists()
    else:
        provision.main()
        captured = capsys.readouterr()
        assert json.loads(captured.out) == {
            "manifest": str(destination / "manifest.json"),
            "clients": [*provision.CLIENTS, "antigravity"] if client == "all" else [client],
        }
        expected_phases = [
            "native provision: client=node phase=download",
            "native provision: client=node phase=extract",
            "native provision: client=node phase=complete",
        ]
        for name, _ in installs:
            expected_phases += [
                f"native provision: client={name} phase=platform",
                f"native provision: client={name} phase=complete",
            ]
        if client == "all":
            expected_phases.append("native provision: client=antigravity phase=complete")
        expected_phases.append(f"native provision: client={client} phase=manifest")
        assert captured.err.splitlines() == expected_phases
        manifest = json.loads((destination / "manifest.json").read_text())
        pin = manifest["clients"]["pi"]
        assert pin["architecture"] == architecture
        key = "optional_darwin_addon" if os_name == "darwin" else "optional_arm_addon"
        if change == "missing":
            assert key not in pin
            assert checked == []
            return
        assert pin[key]["sha256"] == (
            "0" * 64 if change == "hash" else mac_hash if os_name == "darwin" else arm_hash
        )
        assert pin[key]["mach_o_cpu" if os_name == "darwin" else "elf_machine"] == (
            mac_cpu if os_name == "darwin" else 183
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
    assert checked == []


@pytest.mark.parametrize("change", ["valid", "magic", "cpu"])
def test_single_arm_claude_provision_requires_verified_elf(monkeypatch, tmp_path, change):
    import sys

    from scripts import provision_native as provision

    destination = tmp_path / "new"
    installs = []

    def download(url, path, digest):
        path.write_bytes(b"synthetic archive, never extracted or executed")

    def extract(archive, target):
        node = target / "fake-node"
        (node / "bin").mkdir(parents=True)
        (node / "bin/node").write_bytes(b"synthetic node, never executed")
        monkeypatch.setitem(NODE_BINARIES, ("linux", "aarch64"), sha256(node / "bin/node"))
        return node

    def install(node, target, name, **options):
        installs.append((name, options))
        entry = target / "bin" / name
        entry.parent.mkdir(parents=True)
        header = bytearray(64)
        header[:6] = b"\x7fELF\x02\x01"
        header[18:20] = (62 if change == "cpu" else 183).to_bytes(2, "little")
        if change == "magic":
            header[0] = 0
        entry.write_bytes(header)
        return {"version": "9.0.0", "executable": str(entry), "architecture": "aarch64"}

    monkeypatch.chdir(provision.ROOT)
    monkeypatch.setattr(
        provision, "sys", type("System", (), {"platform": "linux", "stderr": sys.stderr})
    )
    monkeypatch.setattr(provision.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(provision, "download", download)
    monkeypatch.setattr(provision, "extract_node", extract)
    monkeypatch.setattr(provision, "install_client", install)
    monkeypatch.setattr(
        sys, "argv", ["provision_native", "--destination", str(destination), "--client", "claude"]
    )
    if change == "valid":
        provision.main()
        manifest = json.loads((destination / "manifest.json").read_text())
        assert set(manifest["clients"]) == {"claude"}
        pin = manifest["clients"]["claude"]
        assert pin["architecture"] == "aarch64"
        assert pin["elf_machine"] == 183
    else:
        with pytest.raises(AssertionError):
            provision.main()
        assert not (destination / "manifest.json").exists()
    assert installs == [("claude", {"architecture": "aarch64", "platform": "linux"})]


@pytest.mark.parametrize("mode", ["job-environment", "build-secret"])
def test_latest_metadata_uses_job_auth_only_for_official_api(monkeypatch, tmp_path, mode):
    import urllib.request

    from tests.native.antigravity import provision

    token = "synthetic-job-token-not-a-credential"
    secret = tmp_path / "build-secret"
    secret.write_text(token + "\n")
    original_path = provision.Path
    monkeypatch.setattr(
        provision,
        "Path",
        lambda value: secret if str(value) == "/run/secrets/github_token" else original_path(value),
    )
    if mode == "job-environment":
        monkeypatch.setenv("GITHUB_TOKEN", token)
    else:
        monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    @contextmanager
    def response(request):
        assert request.full_url == provision.LATEST_URL
        assert request.get_header("Authorization") == "Bearer " + token
        yield io.BytesIO(json.dumps(release_metadata("v99.0.0")).encode())

    monkeypatch.setattr(urllib.request, "urlopen", response)
    result = provision.latest_asset("linux", "aarch64")
    assert result[0] == "v99.0.0" and token not in json.dumps(result)


@pytest.mark.parametrize("fail_at", [None, "view", "install", "ci"])
def test_npm_phases_are_flushed_before_io_and_keep_original_failure(
    tmp_path, monkeypatch, capsys, fail_at
):
    from types import SimpleNamespace

    from tests.support import provisioning

    node, destination = tmp_path / "private-node", tmp_path / "private-payload"
    mock_npm(monkeypatch, node, destination, "codex", "9.0.0")
    original = provisioning.subprocess.run
    stream = PhaseStream()
    monkeypatch.setattr(provisioning, "sys", SimpleNamespace(stderr=stream))
    failure = provisioning.subprocess.CalledProcessError(
        17, ["RAW_ARGUMENT_MUST_NOT_BE_LOGGED"], stderr="SECRET_NPM_STDERR"
    )
    commands = []
    phases = {"view": "resolve", "install": "lock", "ci": "ci"}

    def observed(argv, **kwargs):
        command = argv[2]
        commands.append(command)
        assert stream.flushed.splitlines()[-1] == (
            f"native provision: client=codex phase={phases[command]}"
        )
        if command == fail_at:
            raise failure
        return original(argv, **kwargs)

    monkeypatch.setattr(provisioning.subprocess, "run", observed)
    if fail_at is None:
        assert install_client(node, destination, "codex")["version"] == "9.0.0"
    else:
        with pytest.raises(provisioning.subprocess.CalledProcessError) as caught:
            install_client(node, destination, "codex")
        assert caught.value is failure and caught.value.returncode == 17
    expected = [phases[command] for command in commands]
    if fail_at is None:
        expected.append("verify")
    expected_lines = [f"native provision: client=codex phase={phase}" for phase in expected]
    if fail_at is not None:
        expected_lines.append(
            f"native provision: client=codex phase={phases[fail_at]} failed "
            "returncode=17 npm_code=unknown"
        )
    assert stream.flushed.splitlines() == expected_lines
    assert stream.flushed == stream.getvalue()
    assert str(tmp_path) not in stream.getvalue()
    assert "SECRET" not in stream.getvalue() and "RAW_ARGUMENT" not in stream.getvalue()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "stderr,code",
    [
        (b"npm error code ETARGET\nSECRET_RAW_URL\n", "ETARGET"),
        ("npm ERR! code E404\nSECRET_AUTH_ARG\n", "E404"),
        (b"\x1b[31mnpm error code ERESOLVE\x1b[0m\n", "ERESOLVE"),
        (b"npm error code SECRET_TOKEN\n", "unknown"),
        (b"npm error code ETARGET\nnpm error code E404\n", "unknown"),
        (b"npm error code ETARGET\n" + b"SECRET" * 11000, "unknown"),
        (b"SECRET npm error code E404\n", "unknown"),
        (None, "unknown"),
        ({"SECRET": "ETARGET"}, "unknown"),
    ],
)
def test_npm_failure_retains_only_closed_code_and_original_exception(
    monkeypatch, capsys, stderr, code
):
    from types import SimpleNamespace

    from tests.support import provisioning

    argv = ["PRIVATE_NODE_PATH", "RAW_SECRET_ARGUMENT"]
    failure = provisioning.subprocess.CalledProcessError(17, argv, stderr=stderr)
    calls = []

    def run(*args, **kwargs):
        calls.append((args, kwargs))
        raise failure

    stream = PhaseStream()
    monkeypatch.setattr(provisioning, "sys", SimpleNamespace(stderr=stream))
    monkeypatch.setattr(provisioning.subprocess, "run", run)
    with pytest.raises(provisioning.subprocess.CalledProcessError) as caught:
        provisioning._npm_run("pi", "lock", argv, check=True, capture_output=True)
    assert caught.value is failure and caught.value.stderr is stderr
    assert calls == [((argv,), {"check": True, "capture_output": True})]
    assert (
        stream.flushed
        == stream.getvalue()
        == (f"native provision: client=pi phase=lock failed returncode=17 npm_code={code}\n")
    )
    assert "SECRET" not in stream.getvalue() and "PRIVATE" not in stream.getvalue()
    assert capsys.readouterr().out == ""


def test_npm_failure_diagnostic_io_never_replaces_primary(monkeypatch):
    from types import SimpleNamespace

    from tests.support import provisioning

    failure = provisioning.subprocess.CalledProcessError(1, [], stderr=b"npm error code E404\n")

    def run(*args, **kwargs):
        raise failure

    def write(*args):
        raise OSError("closed diagnostic stream")

    monkeypatch.setattr(provisioning, "sys", SimpleNamespace(stderr=SimpleNamespace(write=write)))
    monkeypatch.setattr(provisioning.subprocess, "run", run)
    with pytest.raises(provisioning.subprocess.CalledProcessError) as caught:
        provisioning._npm_run("pi", "lock", [])
    assert caught.value is failure


@pytest.mark.parametrize("fail_at", [None, "metadata", "download", "integrity"])
def test_antigravity_phases_precede_io_without_authorization_or_payload(
    tmp_path, monkeypatch, capsys, fail_at
):
    from types import SimpleNamespace

    from tests.native.antigravity import provision

    archive = tmp_path / "private-archive.tgz"
    with tarfile.open(archive, "w:gz") as output:
        member = tarfile.TarInfo("antigravity")
        member.size = 4
        output.addfile(member, io.BytesIO(b"data"))
    metadata = release_metadata("v9.0.0")
    metadata["assets"][0]["digest"] = "sha256:" + sha256(archive)
    stream = PhaseStream()
    monkeypatch.setattr(provision, "sys", SimpleNamespace(stderr=stream))
    monkeypatch.setenv("GITHUB_TOKEN", "DUMMY_AUTH_MUST_NOT_BE_LOGGED")
    failure = OSError("PRIVATE_IO_PAYLOAD")
    seen = []

    @contextmanager
    def response(request):
        phase = "download" if isinstance(request, str) else "metadata"
        seen.append(phase)
        assert stream.flushed.splitlines()[-1] == (
            f"native provision: client=antigravity phase={phase}"
        )
        if phase == "metadata":
            assert request.get_header("Authorization") == "Bearer DUMMY_AUTH_MUST_NOT_BE_LOGGED"
        if phase == fail_at:
            raise failure
        yield io.BytesIO(
            b"checksum mismatch"
            if phase == "download" and fail_at == "integrity"
            else archive.read_bytes()
            if phase == "download"
            else json.dumps(metadata).encode()
        )

    real_open = provision.tarfile.open

    def open_archive(*args, **kwargs):
        seen.append("extract")
        assert (
            stream.flushed.splitlines()[-1] == "native provision: client=antigravity phase=extract"
        )
        return real_open(*args, **kwargs)

    monkeypatch.setattr(provision.urllib.request, "urlopen", response)
    monkeypatch.setattr(provision.tarfile, "open", open_archive)
    if fail_at is None:
        assert provision.provision(tmp_path / "native")["version"] == "9.0.0"
    elif fail_at == "integrity":
        with pytest.raises(ValueError, match="checksum mismatch"):
            provision.provision(tmp_path / "native")
        assert not (tmp_path / "native/antigravity").exists()
    else:
        with pytest.raises(OSError) as caught:
            provision.provision(tmp_path / "native")
        assert caught.value is failure
    assert stream.flushed.splitlines() == [
        f"native provision: client=antigravity phase={phase}" for phase in seen
    ]
    assert "DUMMY_AUTH" not in stream.getvalue() and "PRIVATE" not in stream.getvalue()
    assert "https://" not in stream.getvalue() and str(tmp_path) not in stream.getvalue()
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("fail_at", [None, "download", "extract", "verify"])
def test_node_only_cli_phases_preserve_json_and_abort_before_later_operations(
    tmp_path, monkeypatch, capsys, fail_at
):
    import sys
    from types import SimpleNamespace

    from scripts import provision_native as provision

    stream = PhaseStream()
    destination = tmp_path / "private-node-only"
    failure = OSError("PRIVATE_NODE_PAYLOAD")
    seen = []

    def download_node(url, path, digest):
        seen.append("download")
        assert stream.flushed.splitlines()[-1] == "native provision: client=node phase=download"
        if fail_at == "download":
            raise failure
        path.write_bytes(b"synthetic archive; never executed")

    def extract_node_archive(archive, target):
        seen.append("extract")
        assert stream.flushed.splitlines()[-1] == "native provision: client=node phase=extract"
        if fail_at == "extract":
            raise failure
        node = target / "synthetic-node"
        (node / "bin").mkdir(parents=True)
        (node / "bin/node").write_bytes(b"synthetic Node; never executed")
        monkeypatch.setitem(
            NODE_BINARIES,
            ("linux", "aarch64"),
            "0" * 64 if fail_at == "verify" else sha256(node / "bin/node"),
        )
        return node

    monkeypatch.chdir(provision.ROOT)
    monkeypatch.setattr(provision, "sys", SimpleNamespace(platform="linux", stderr=stream))
    monkeypatch.setattr(provision.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(provision, "download", download_node)
    monkeypatch.setattr(provision, "extract_node", extract_node_archive)
    monkeypatch.setattr(
        provision, "install_client", lambda *args, **kwargs: pytest.fail("node only")
    )
    monkeypatch.setattr(
        sys, "argv", ["provision_native", "--destination", str(destination), "--node-only"]
    )
    if fail_at is None:
        provision.main()
        assert json.loads(capsys.readouterr().out) == {
            "manifest": str(destination / "manifest.json"),
            "clients": [],
        }
        assert json.loads((destination / "manifest.json").read_text())["clients"] == {}
        expected = ["download", "extract", "complete", "manifest"]
    else:
        with pytest.raises(ValueError if fail_at == "verify" else OSError) as caught:
            provision.main()
        if fail_at != "verify":
            assert caught.value is failure
        assert not (destination / "manifest.json").exists()
        assert capsys.readouterr().out == ""
        expected = seen
    assert stream.flushed.splitlines() == [
        f"native provision: client=node phase={phase}" for phase in expected
    ]
    assert str(tmp_path) not in stream.getvalue() and "PRIVATE" not in stream.getvalue()
