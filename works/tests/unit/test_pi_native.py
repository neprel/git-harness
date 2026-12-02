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


@pytest.fixture(params=[("Linux", "aarch64"), ("Darwin", "x86_64")])
def parent(request, workspace, monkeypatch):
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
    monkeypatch.setattr(
        native,
        "NODE_SHA256" if request.param[0] == "Linux" else "MAC_NODE_SHA256",
        hashlib.sha256(executable.read_bytes()).hexdigest(),
    )
    monkeypatch.setattr(native, "ENTRY_SHA256", hashlib.sha256(entry.read_bytes()).hexdigest())
    extension = workspace.work / ".pi/extensions/git-harness.ts"
    extension.parent.mkdir(parents=True)
    extension.write_bytes(configuration.render(installed_invocation()))
    profile = Path(workspace.environment["HOME"]) / ".pi/agent"
    context = {
        "client_version": "0.80.6",
        "client_entry": str(entry),
        "explicit_extension": True,
        "mode": "tui",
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
    monkeypatch.setattr(native.platform, "system", lambda: request.param[0])
    monkeypatch.setattr(native.platform, "machine", lambda: request.param[1])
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
        context["explicit_extension"] = False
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


def test_documented_titled_parent_keeps_kernel_and_pinned_client_checks(parent):
    context, extension, argv, _, _ = parent
    argv[:] = ["pi"]
    identity, _ = native.verify(context, str(extension))
    assert identity.pid == context["pid"]


@pytest.mark.parametrize("mode", ["rpc", "json", "print", None, True])
def test_titled_parent_requires_actual_sdk_tui_mode(parent, mode):
    context, extension, argv, _, _ = parent
    argv[:] = ["pi"]
    context["mode"] = mode
    with pytest.raises(ValueError, match="interactive mode"):
        native.verify(context, str(extension))


@pytest.mark.parametrize(
    "change", ["pid", "uid", "node", "entry", "resource", "profile", "command"]
)
def test_titled_parent_does_not_replace_kernel_build_resource_and_origin_checks(parent, change):
    context, extension, argv, fake, _ = parent
    executable = Path(argv[0])
    argv[:] = ["pi"]
    if change == "pid":
        context["pid"] += 1
    elif change == "uid":
        fake.uids = lambda: SimpleNamespace(real=os.getuid() + 1)
    elif change == "node":
        executable.write_bytes(b"different Node")
    elif change == "entry":
        context["client_entry"] = str(extension)
    elif change == "resource":
        extension.write_bytes(b"user resource")
    elif change == "profile":
        context["agent_directory"] = "/other"
    else:
        argv[:] = ["unrelated-node-title"]
    with pytest.raises(ValueError):
        native.verify(context, str(extension))


@pytest.mark.parametrize("route", ["absent", "explicit", "link"])
def test_titled_nested_parent_needs_actual_selected_or_local_resource(
    parent, tmp_path, monkeypatch, route
):
    context, extension, argv, fake, _ = parent
    argv[:] = ["pi"]
    nested = tmp_path / "nested"
    nested.mkdir()
    fake.cwd = lambda: str(nested)
    context["launch_directory"] = str(nested)
    context["explicit_extension"] = route == "explicit"
    monkeypatch.chdir(nested)
    if route == "link":
        local = nested / ".pi/extensions/git-harness.ts"
        local.parent.mkdir(parents=True)
        local.symlink_to(extension)
    if route == "absent":
        with pytest.raises(ValueError, match="extension route"):
            native.verify(context, str(extension))
    else:
        native.verify(context, str(extension))


def test_titled_parent_still_requires_stable_birth(parent):
    context, extension, argv, fake, _ = parent
    argv[:] = ["pi"]
    times = iter([100.25, 101.25])
    fake.create_time = lambda: next(times)
    with pytest.raises(ValueError, match="parent changed"):
        native.verify(context, str(extension))


def test_original_kernel_arguments_must_match_private_selection_fact(parent):
    context, extension, _, _, _ = parent
    context["explicit_extension"] = False
    with pytest.raises(ValueError, match="extension route"):
        native.verify(context, str(extension))


@pytest.mark.parametrize("value", [None, 1, "true"])
def test_selection_fact_cannot_be_repaired_from_configured_root(parent, value):
    context, extension, argv, _, _ = parent
    argv[:] = ["pi"]
    context["explicit_extension"] = value
    with pytest.raises(ValueError, match="extension selection"):
        native.verify(context, str(extension))


def test_configured_root_keeps_unrelated_explicit_extensions(parent):
    context, extension, argv, _, _ = parent
    unrelated = extension.with_name("user-extension.ts")
    unrelated.write_text("// user code, never executed in this test")
    argv[-1] = str(unrelated)
    context["explicit_extension"] = False
    native.verify(context, str(extension))
    assert unrelated.read_text() == "// user code, never executed in this test"


@pytest.mark.parametrize(
    "system,machine,expected",
    [
        ("Linux", "aarch64", True),
        ("Darwin", "x86_64", True),
        ("Linux", "x86_64", False),
        ("Darwin", "arm64", False),
        ("Windows", "AMD64", False),
    ],
)
def test_exact_native_platform_selection(monkeypatch, system, machine, expected):
    monkeypatch.setattr(native.platform, "system", lambda: system)
    monkeypatch.setattr(native.platform, "machine", lambda: machine)
    assert native.supported_platform() is expected


def test_other_os_node_pin_cannot_replace_selected_native_node_pin(parent, monkeypatch):
    context, extension, _, _, _ = parent
    selected = "MAC_NODE_SHA256" if native.platform.system() == "Darwin" else "NODE_SHA256"
    other = "NODE_SHA256" if selected == "MAC_NODE_SHA256" else "MAC_NODE_SHA256"
    monkeypatch.setattr(native, other, "0" * 64)
    assert native.verify(context, str(extension))[0].pid == context["pid"]
    monkeypatch.setattr(native, selected, "0" * 64)
    with pytest.raises(ValueError, match="Node build differs"):
        native.verify(context, str(extension))
