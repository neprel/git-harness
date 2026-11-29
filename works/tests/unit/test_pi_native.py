"""Pinned-parent checks against synthetic files/processes; never run Node or Pi."""

import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.pi import configuration, native
from git_harness.invocation import installed_invocation

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def parent(workspace, monkeypatch):
    workspace.environment["GIT_HARNESS_HISTORY_MAX_SIZE"] = "1"
    root = workspace.root / "synthetic-package"
    dist = root / "dist"
    dist.mkdir(parents=True)
    entry = dist / "cli.js"
    entry.write_bytes(b"synthetic CLI, not executed")
    for index in range(163):
        (dist / f"fake-{index:03}.js").write_bytes(b"synthetic module")
    # cli.js and cli/args.js sort differently as paths versus relative strings.
    (dist / "cli").mkdir()
    (dist / "cli/args.js").write_bytes(b"synthetic nested module")
    (root / "package.json").write_text(
        json.dumps(
            {
                "name": "@earendil-works/pi-coding-agent",
                "version": "0.80.6",
            }
        )
    )
    records = [
        (str(p.relative_to(root)), hashlib.sha256(p.read_bytes()).hexdigest())
        for p in sorted(dist.rglob("*.js"), key=lambda p: str(p.relative_to(root)))
    ]
    digest = hashlib.sha256(json.dumps(records, separators=(",", ":")).encode()).hexdigest()
    monkeypatch.setattr(native, "MODULES_SHA256", digest)
    executable = workspace.root / "synthetic-node"
    executable.write_bytes(b"synthetic Node, not executed")
    monkeypatch.setattr(native, "NODE_SHA256", hashlib.sha256(executable.read_bytes()).hexdigest())
    monkeypatch.setattr(native, "ENTRY_SHA256", hashlib.sha256(entry.read_bytes()).hexdigest())
    extension = workspace.work / ".pi/extensions/git-harness.ts"
    extension.parent.mkdir(parents=True)
    extension.write_bytes(configuration.render(installed_invocation()))
    profile = Path(workspace.environment["HOME"]) / ".pi/agent"
    context = {
        "client_version": "0.80.6",
        "pid": 123456,
        "session_id": SID,
        "launch_directory": str(workspace.work),
        "agent_directory": str(profile),
        "session_directory": str(profile / "sessions/known"),
        "session_file": str(profile / "sessions/known/native.jsonl"),
        "leaf_id": "1234abcd",
        "idle": True,
        "pending": False,
        "closing": False,
    }
    arguments = [str(executable), str(entry), "-e", str(extension)]
    fake = SimpleNamespace(
        pid=context["pid"],
        create_time=lambda: 100.25,
        environ=lambda: workspace.environment,
        uids=lambda: SimpleNamespace(real=os.getuid()),
        exe=lambda: str(executable),
        cmdline=lambda: arguments.copy(),
        cwd=lambda: str(workspace.work),
    )
    monkeypatch.setattr(native.psutil, "Process", lambda *_: fake)
    monkeypatch.setattr(native.platform, "system", lambda: "Linux")
    monkeypatch.setattr(native.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(native, "process_alive", lambda _: True)
    monkeypatch.chdir(workspace.work)
    return context, extension, arguments, fake, entry


def test_verified_synthetic_parent_returns_exact_birth_and_environment(parent, workspace):
    context, extension, _, _, _ = parent
    identity, environment = native.verify(context, str(extension))
    assert identity.pid == context["pid"] and identity.created_at == 100.25
    assert environment["HOME"] == workspace.environment["HOME"]
    assert environment["GIT_HARNESS_HISTORY_MAX_SIZE"] == "1"
    assert not Path(context["session_file"]).exists()


@pytest.mark.parametrize("change", ["version", "pid", "cwd", "profile", "leaf", "bool", "extra"])
def test_changed_sdk_context_is_refused(parent, change):
    context, extension, _, _, _ = parent
    if change == "version":
        context["client_version"] = "0.80.7"
    elif change == "pid":
        context["pid"] += 1
    elif change == "cwd":
        context["launch_directory"] = "/other"
    elif change == "profile":
        context["agent_directory"] = "/other"
    elif change == "leaf":
        context["leaf_id"] = "guess-from-tail"
    elif change == "bool":
        context["pending"] = 1
    else:
        context["extra"] = True
    with pytest.raises(ValueError):
        native.verify(context, str(extension))


@pytest.mark.parametrize(
    "change", ["entry", "module", "extension", "node", "package", "extra-module"]
)
def test_modified_native_or_installed_resource_is_refused(parent, change):
    context, extension, arguments, _, entry = parent
    path = {
        "entry": entry,
        "module": entry.parent / "fake-000.js",
        "extension": extension,
        "node": Path(arguments[0]),
        "package": entry.parent.parent / "package.json",
        "extra-module": entry.parent / "extra.js",
    }[change]
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        native.verify(context, str(extension))


@pytest.mark.parametrize("arguments", [["--print"], ["--mode", "rpc"], ["--no-session"], ["-p"]])
def test_other_native_routes_are_not_assumed_interactive(parent, arguments):
    context, extension, argv, _, _ = parent
    argv.extend(arguments)
    with pytest.raises(ValueError):
        native.verify(context, str(extension))


@pytest.mark.parametrize("route", ["default", "relative", "local-link", "ancestor"])
def test_configured_tui_extension_routes(parent, monkeypatch, tmp_path, route):
    context, extension, argv, fake, _ = parent
    if route == "relative":
        argv[-1] = ".pi/extensions/git-harness.ts"
    else:
        del argv[2:]
    if route in {"local-link", "ancestor"}:
        nested = tmp_path / "nested"
        nested.mkdir()
        fake.cwd = lambda: str(nested)
        context["launch_directory"] = str(nested)
        monkeypatch.chdir(nested)
        if route == "local-link":
            local = nested / ".pi/extensions/git-harness.ts"
            local.parent.mkdir(parents=True)
            local.symlink_to(extension)
    if route == "ancestor":
        with pytest.raises(ValueError, match="extension route"):
            native.verify(context, str(extension))
    else:
        identity, _ = native.verify(context, str(extension))
        assert identity.pid == context["pid"]


def test_parent_change_during_verification_is_refused(parent):
    context, extension, _, fake, _ = parent
    count = 0

    def birth():
        nonlocal count
        count += 1
        return 100.25 if count == 1 else 101.25

    fake.create_time = birth
    with pytest.raises(ValueError, match="parent changed"):
        native.verify(context, str(extension))


def test_raw_file_rejects_symlink_fifo_and_size_without_waiting(tmp_path):
    file = tmp_path / "file"
    file.write_bytes(b"data")
    assert native.raw_file(file, 4) == b"data"
    with pytest.raises(ValueError):
        native.raw_file(file, 3)
    link = tmp_path / "link"
    link.symlink_to(file)
    with pytest.raises(OSError):
        native.raw_file(link, 4)
    fifo = tmp_path / "fifo"
    os.mkfifo(fifo)
    with pytest.raises(ValueError):
        native.raw_file(fifo, 4)
