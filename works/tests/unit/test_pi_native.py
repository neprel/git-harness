"""Pinned-parent checks against synthetic files/processes; never run Node or Pi."""

import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.pi import configuration, native
from git_harness.history import HistoryConflict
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
                "bin": {"pi": "dist/cli.js"},
            }
        )
    )
    executable = workspace.root / "synthetic-node"
    executable.write_bytes(b"synthetic Node, not executed")
    extension = workspace.work / ".pi/extensions/git-harness.ts"
    extension.parent.mkdir(parents=True)
    extension.write_bytes(configuration.render(installed_invocation(module="git_harness")))
    profile = Path(workspace.environment["HOME"]) / ".pi/agent"
    context = {
        "client_version": "0.80.6",
        "client_entry": str(entry),
        "client_executable": str(executable),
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
    monkeypatch.setattr(native, "_darwin_environment", lambda pid: workspace.environment)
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
        context["client_version"] = []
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


def test_missing_package_release_warns_without_rejecting_actual_entry(parent, capsys, tmp_path):
    context, extension, _, _, entry = parent
    metadata = entry.parent.parent / "package.json"
    value = json.loads(metadata.read_text())
    del value["version"]
    metadata.write_text(json.dumps(value))
    assert native.package(entry) is None
    assert native.verify(context, str(extension))[0].pid == context["pid"]
    from git_harness.diagnostics import run_with_diagnostics
    from git_harness.session import Target

    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: native.verify(context, str(extension)))
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
    diagnostic = (target.runtime_directory / "diagnostics.log").read_text()
    assert "Pi discover" in diagnostic and "package.version" in diagnostic


def test_callback_keeps_old_direct_resource_when_the_installed_template_changes(
    parent, monkeypatch
):
    context, extension, _, _, _ = parent
    before = extension.read_bytes()
    monkeypatch.setattr(
        configuration, "render", lambda executable: configuration.SIGNATURE + b"new template\n"
    )
    identity, _ = native.verify(context, str(extension))
    assert identity.pid == context["pid"] and extension.read_bytes() == before


@pytest.mark.parametrize("change", ["extension", "package"])
def test_wrong_package_or_installed_resource_is_refused(parent, change):
    _, extension, _, _, entry = parent
    path = extension if change == "extension" else entry.parent.parent / "package.json"
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        native.verify(parent[0], str(extension))


@pytest.mark.parametrize("change", ["entry", "module", "node", "extra-module", "version"])
def test_compatible_package_build_changes_are_not_allowlisted(parent, change):
    context, extension, arguments, _, entry = parent
    if change == "version":
        metadata = entry.parent.parent / "package.json"
        value = json.loads(metadata.read_text())
        value["version"] = context["client_version"] = "99.2.0"
        metadata.write_text(json.dumps(value))
    else:
        path = {
            "entry": entry,
            "module": entry.parent / "fake-000.js",
            "node": Path(arguments[0]),
            "extra-module": entry.parent / "extra.js",
        }[change]
        path.write_bytes(b"changed compatible build")
    assert native.verify(context, str(extension))[0].pid == context["pid"]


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
        other = executable.with_name("other-node")
        other.write_bytes(b"different Node")
        fake.exe = lambda: str(other)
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
        ("Linux", "x86_64", True),
        ("Darwin", "arm64", True),
        ("Windows", "AMD64", False),
    ],
)
def test_exact_native_platform_selection(monkeypatch, system, machine, expected):
    monkeypatch.setattr(native.platform, "system", lambda: system)
    monkeypatch.setattr(native.platform, "machine", lambda: machine)
    assert native.supported_platform() is expected


@pytest.mark.parametrize("titled", [False, True])
def test_actual_executable_must_match_native_owned_sdk_observation(parent, titled):
    context, extension, argv, fake, entry = parent
    other = entry.with_name("unrelated-node")
    other.write_bytes(b"other regular executable")
    if titled:
        argv[:] = ["pi"]
    fake.exe = lambda: str(other)
    with pytest.raises(ValueError, match="actual executable"):
        native.verify(context, str(extension))


@pytest.mark.parametrize("layout", ["dist/cli.js", "dist/bundle/cli.js", "other/entry.js"])
def test_package_declared_actual_entry_supports_changed_distribution(parent, layout):
    context, extension, argv, _, entry = parent
    root = entry.parent.parent
    current = root / layout
    current.parent.mkdir(parents=True, exist_ok=True)
    current.write_bytes(b"compatible new entry")
    metadata = json.loads((root / "package.json").read_text())
    metadata["bin"]["pi"] = layout
    metadata["version"] = context["client_version"] = "99.0.0"
    (root / "package.json").write_text(json.dumps(metadata))
    context["client_entry"] = argv[1] = str(current)
    native.verify(context, str(extension))
    metadata["bin"]["pi"] = "foreign.js"
    (root / "foreign.js").write_bytes(b"other entry")
    (root / "package.json").write_text(json.dumps(metadata))
    with pytest.raises(ValueError, match="entry differs"):
        native.verify(context, str(extension))


def procargs(arguments=(b"node", b"cli.js", b"--offline"), *, padding=0, entries=None):
    """Synthetic kernel result, never a native client or upstream snapshot."""
    if entries is None:
        entries = [
            b"HOME=/synthetic/home",
            b"PI_CODING_AGENT_DIR=relative-profile",
            b"GIT_HARNESS_DIR=.private",
            b"GIT_HARNESS_FILE=agent.json",
            b"GIT_HARNESS_HISTORY_MAX_SIZE=512K",
            b"_GIT_HARNESS_PI_REGISTRATION=/target",
        ]
    return (
        len(arguments).to_bytes(4, native.sys.byteorder, signed=True)
        + b"/synthetic/node\0\0"
        + b"\0".join(arguments)
        + b"\0"
        + b"\0" * padding
        + b"\0".join(entries)
        + b"\0\0"
    )


@pytest.mark.parametrize(
    "arguments,padding",
    [
        ((b"node", b"cli.js", b"--offline"), 0),
        ((b"pi", b"", b""), 222),
        ((b"pi",), 8192),
    ],
)
def test_darwin_kernel_parser_recovers_exact_six_values(arguments, padding):
    result = native._procargs_environment(procargs(arguments, padding=padding))
    assert result == {
        "HOME": "/synthetic/home",
        "PI_CODING_AGENT_DIR": "relative-profile",
        "GIT_HARNESS_DIR": ".private",
        "GIT_HARNESS_FILE": "agent.json",
        "GIT_HARNESS_HISTORY_MAX_SIZE": "512K",
        "_GIT_HARNESS_PI_REGISTRATION": "/target",
    }


def test_darwin_environment_keeps_equals_fsdecoding_and_existing_last_value_semantics():
    result = native._procargs_environment(
        procargs(
            entries=[
                b"HOME=/old",
                b"SYNTHETIC=a=b",
                b"HOME=/new",
                b"SYNTHETIC_FS=\xff",
            ]
        )
    )
    assert result == {"HOME": "/new", "SYNTHETIC": "a=b", "SYNTHETIC_FS": os.fsdecode(b"\xff")}


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"\0" * 4,
        (-1).to_bytes(4, native.sys.byteorder, signed=True) + b"exe\0node\0HOME=/x\0\0",
        (999).to_bytes(4, native.sys.byteorder, signed=True) + b"exe\0node\0HOME=/x\0\0",
        (1).to_bytes(4, native.sys.byteorder, signed=True) + b"exe",
        (1).to_bytes(4, native.sys.byteorder, signed=True) + b"exe\0node",
        procargs(entries=[]),
        procargs(entries=[b"PRIVATE_PAYLOAD"]),
        procargs(entries=[b"=PRIVATE_PAYLOAD"]),
        procargs()[:-2],
        procargs()[:-1],
    ],
)
def test_malformed_restricted_empty_or_truncated_kernel_environment_refuses(raw):
    with pytest.raises(ValueError) as caught:
        native._procargs_environment(raw)
    assert "PRIVATE_PAYLOAD" not in str(caught.value)


def fake_environment_sysctl(monkeypatch, raw, *, status=0, reported_size=None):
    calls = []

    class Call:
        def __call__(self, mib, count, data, size, new, new_size):
            calls.append((list(mib), count, new, new_size, len(data)))
            if status:
                return status
            native.ctypes.memmove(data, raw, len(raw))
            pointer = native.ctypes.cast(size, native.ctypes.POINTER(native.ctypes.c_size_t))
            pointer[0] = len(raw) if reported_size is None else reported_size
            return 0

    call = Call()
    monkeypatch.setattr(native.os, "sysconf", lambda name: 1024 if name == "SC_ARG_MAX" else 0)
    monkeypatch.setattr(native.ctypes, "CDLL", lambda name, use_errno: SimpleNamespace(sysctl=call))
    return calls, call


def test_darwin_reader_uses_only_exact_parent_and_kernel_bound(monkeypatch):
    calls, call = fake_environment_sysctl(monkeypatch, procargs(padding=128))
    assert native._darwin_environment(123456)["HOME"] == "/synthetic/home"
    assert calls == [([1, 49, 123456], 3, None, 0, 1024)]
    assert call.restype is native.ctypes.c_int
    assert len(call.argtypes) == 6


@pytest.mark.parametrize("capacity", [0, -1])
def test_darwin_reader_refuses_unknown_kernel_capacity(monkeypatch, capacity):
    monkeypatch.setattr(native.os, "sysconf", lambda _: capacity)
    monkeypatch.setattr(native.ctypes, "CDLL", lambda *a, **k: pytest.fail("unexpected read"))
    with pytest.raises(ValueError, match="capacity"):
        native._darwin_environment(123456)


def test_darwin_read_permission_failure_does_not_use_helper_environment(monkeypatch):
    calls, _ = fake_environment_sysctl(monkeypatch, b"", status=-1)
    monkeypatch.setattr(native.ctypes, "get_errno", lambda: 1)
    monkeypatch.setenv("HOME", "/helper/must-not-be-used")
    with pytest.raises(OSError) as caught:
        native._darwin_environment(123456)
    assert caught.value.errno == 1
    assert len(calls) == 1


@pytest.mark.parametrize("reported_size", [0, 1025])
def test_darwin_reader_refuses_invalid_return_length(monkeypatch, reported_size):
    fake_environment_sysctl(monkeypatch, procargs(), reported_size=reported_size)
    with pytest.raises(ValueError, match="size"):
        native._darwin_environment(123456)


@pytest.mark.parametrize("home", [None, "", "relative", "bad\0home"])
def test_captured_invalid_home_cannot_use_helper_home(parent, workspace, monkeypatch, home):
    context, extension, _, _, _ = parent
    monkeypatch.setenv("HOME", "/helper/must-not-be-used")
    if home is None:
        del workspace.environment["HOME"]
    else:
        workspace.environment["HOME"] = home
    with pytest.raises(HistoryConflict):
        native.verify(context, str(extension))


def test_six_selected_values_remain_exact_and_unrelated_environment_is_omitted(parent, workspace):
    context, _, _, fake, _ = parent
    workspace.environment.update(
        {
            "PI_CODING_AGENT_DIR": "relative-profile",
            "GIT_HARNESS_DIR": ".custom",
            "GIT_HARNESS_FILE": "custom.json",
            "GIT_HARNESS_HISTORY_MAX_SIZE": "512K",
            native.REGISTRATION: "/synthetic/target",
            "UNRELATED": "PRIVATE_PAYLOAD",
        }
    )
    environment = native.snapshot(fake)[-1]
    assert environment == {
        key: workspace.environment[key]
        for key in (
            "HOME",
            "PI_CODING_AGENT_DIR",
            "GIT_HARNESS_DIR",
            "GIT_HARNESS_FILE",
            "GIT_HARNESS_HISTORY_MAX_SIZE",
            native.REGISTRATION,
        )
    }
    assert context["pid"] == fake.pid


def test_profile_mutation_between_snapshots_remains_refused(parent, workspace, monkeypatch):
    context, extension, _, fake, _ = parent
    original = native.client_files

    def change_profile(*arguments):
        original(*arguments)
        workspace.environment["PI_CODING_AGENT_DIR"] = "/changed-profile"

    monkeypatch.setattr(native, "client_files", change_profile)
    with pytest.raises(ValueError, match="parent changed"):
        native.verify(context, str(extension))


def test_linux_snapshot_preserves_exact_existing_environ_call(parent, monkeypatch):
    _, _, _, fake, _ = parent
    monkeypatch.setattr(native.platform, "system", lambda: "Linux")
    monkeypatch.setattr(
        native, "_darwin_environment", lambda *a: pytest.fail("Darwin read on Linux")
    )
    original = fake.environ
    calls = []

    def environment():
        calls.append(True)
        return original()

    fake.environ = environment
    assert native.snapshot(fake)[-1]["HOME"] == original()["HOME"]
    assert calls == [True]
