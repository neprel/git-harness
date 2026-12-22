"""Public configuration uses only private fixtures and adapter-owned synthetic assets."""

import json
import shlex
import stat
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.commands.config import MANAGED
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import Capability, ConfigurationChange, ConfigureResult, Unsupported
from git_harness.invocation import installed_invocation
from tests.support.config_harness import SIGNATURE, ConfigHarness, owns

pytestmark = pytest.mark.integration


def tree(root):
    return {
        p.relative_to(root): (
            p.is_symlink(),
            p.is_dir(),
            p.stat().st_mtime_ns,
            p.read_bytes() if p.is_file() else None,
        )
        for p in root.rglob("*")
    }


@pytest.fixture
def adapter(monkeypatch):
    instance = ConfigHarness()
    monkeypatch.setitem(HARNESSES, instance.name, instance)
    return instance


def config(*args):
    return main(["config", "--harness", "fixture", *args])


def test_first_install_repeated_noop_and_default_supported_selection(adapter, workspace, capsys):
    assert main(["config"]) == 0
    assert [request.dry_run for request in adapter.requests] == [True, False]
    assert all(request.launch_directory == workspace.work for request in adapter.requests)
    assert all(request.config_directory == workspace.work for request in adapter.requests)
    assert (workspace.work / "AGENTS.md").read_text() == MANAGED
    settings = workspace.work / ".fixture/settings.json"
    resource = workspace.work / ".fixture/integration.ts"
    data = json.loads(settings.read_text())
    assert all(len(data["hooks"][event]) == 1 for event in ("start", "stop"))
    assert resource.read_bytes().startswith(SIGNATURE)
    assert not capsys.readouterr().err
    assert not list(workspace.work.rglob("diagnostics.log"))
    before = tree(workspace.root)
    assert config("--harness", "fixture", "--quiet") == 0
    assert tree(workspace.root) == before
    assert [request.dry_run for request in adapter.requests] == [True, False, True, False]
    assert capsys.readouterr().out == ""


def test_dry_run_does_not_create_custom_directories_or_any_file(adapter, workspace, capsys):
    before = tree(workspace.root)
    destination = workspace.root / "new/shared-config"
    assert config("--config-dir", str(destination), "--dry-run") == 0
    assert [request.dry_run for request in adapter.requests] == [True]
    assert tree(workspace.root) == before and not destination.exists()
    report = capsys.readouterr()
    assert "create:" in report.out and str(destination) in report.out
    assert "managed-command" not in report.out and "--from" not in report.out


def test_default_empty_and_explicit_unsupported_never_write(adapter, workspace, monkeypatch):
    before = tree(workspace.root)
    unsupported = ConfigHarness()
    unsupported.name = "unsupported-fixture"
    unsupported.capabilities = replace(unsupported.capabilities, supported=frozenset())
    monkeypatch.setitem(HARNESSES, unsupported.name, unsupported)
    assert main(["config", "--harness", "fixture", "--harness", unsupported.name]) == 4
    assert [request.dry_run for request in adapter.requests] == [True]
    assert tree(workspace.root) == before
    adapter.capabilities = replace(adapter.capabilities, supported=frozenset())
    for name, builtin in HARNESSES.items():
        if name != adapter.name:
            monkeypatch.setattr(
                builtin, "capabilities", replace(builtin.capabilities, supported=frozenset())
            )
    adapter.requests.clear()
    assert main(["config"]) == 4
    assert not adapter.requests and tree(workspace.root) == before
    monkeypatch.setattr(
        adapter, "configure", lambda _: Unsupported(Capability.CONFIGURE, "private")
    )
    adapter.capabilities = replace(
        adapter.capabilities, supported=frozenset({Capability.CONFIGURE})
    )
    assert main(["config"]) == 4 and tree(workspace.root) == before


def test_selective_upgrade_preserves_unrelated_actions_matchers_plugins_and_order(
    adapter, workspace, capsys
):
    root = workspace.work / ".fixture"
    root.mkdir()
    invocation = list(installed_invocation(module="git_harness"))
    invocation[0] = "/old/installed/python"  # Same stable command at a moved install.
    old = {"type": "command", "command": shlex.join((*invocation, "prime"))}
    first = {"matcher": "first", "hooks": [{"type": "http", "url": "http://fixture.invalid"}]}
    one = {"type": "command", "command": "echo user-one"}
    two = {"type": "command", "command": "echo user-two"}
    three = {"type": "command", "command": "echo user-three"}
    mixed = {"matcher": "keep this matcher", "hooks": [one, old, two], "extra": "preserve"}
    duplicate = {"matcher": "another matcher", "hooks": [old, three]}
    last = {"matcher": "last", "hooks": [{"type": "command", "command": "echo last"}]}
    initial = {
        "z": {"private": "SYNTHETIC_SECRET"},
        "hooks": {"start": [first, mixed, duplicate, last], "other-event": [{"unrelated": True}]},
        "plugins": ["unrelated-plugin"],
    }
    settings = root / "settings.json"
    settings.write_text(json.dumps(initial))
    settings.chmod(0o640)
    resource = root / "integration.ts"
    resource.write_bytes(SIGNATURE + b"old owned resource\n")
    assert config() == 0
    output = capsys.readouterr()
    assert "SYNTHETIC_SECRET" not in output.out + output.err
    current = json.loads(settings.read_text())
    groups = current["hooks"]["start"]
    assert groups[0] == first and groups[-1] == last
    assert groups[1]["matcher"] == mixed["matcher"] and groups[1]["extra"] == "preserve"
    assert groups[1]["hooks"][0] == one and groups[1]["hooks"][-1] == two
    assert len(groups[1]["hooks"]) == 3 and owns(groups[1]["hooks"][1])
    assert groups[2] == {"matcher": "another matcher", "hooks": [three]}
    assert current["hooks"]["other-event"] == initial["hooks"]["other-event"]
    assert current["z"] == initial["z"] and current["plugins"] == initial["plugins"]
    assert list(current) == ["z", "hooks", "plugins"]
    assert stat.S_IMODE(settings.stat().st_mode) == 0o640
    assert resource.read_bytes() != SIGNATURE + b"old owned resource\n"
    before = tree(workspace.root)
    assert config() == 0 and tree(workspace.root) == before


@pytest.mark.parametrize(
    "contents",
    [
        b"",
        b"broken",
        b"[]",
        b'{"hooks":[]}',
        b'{"hooks":{"start":{}}}',
        b'{"hooks":{"start":[{"matcher":"","hooks":{}}]}}',
        b'{"hooks":{"start":[{"matcher":"","hooks":[{"type":"command","command":1}]}]}}',
        b'{"x":1,"x":2}',
        b'{"x":NaN}',
        b"\xff",
    ],
)
def test_invalid_existing_native_config_refuses_all_writes(adapter, workspace, contents, capsys):
    root = workspace.work / ".fixture"
    root.mkdir()
    path = root / "settings.json"
    path.write_bytes(contents)
    before = tree(workspace.root)
    assert config() == 2
    assert tree(workspace.root) == before and path.read_bytes() == contents
    assert "create:" not in capsys.readouterr().out


def test_conflicting_user_typescript_refuses_without_touching_settings(adapter, workspace):
    root = workspace.work / ".fixture"
    root.mkdir()
    settings = root / "settings.json"
    settings.write_text('{ "unrelated": true }\n')
    resource = root / "integration.ts"
    resource.write_text("// user-owned plugin\n")
    before = tree(workspace.root)
    assert config() == 6 and tree(workspace.root) == before


def test_custom_config_root_and_two_nested_launches_remain_independent(
    adapter, workspace, monkeypatch
):
    shared = workspace.work / "common-config"
    one, two = [workspace.work / "agents" / "role" / value for value in ("1", "2")]
    one.mkdir(parents=True)
    two.mkdir()
    monkeypatch.chdir(one)
    assert config("--config-dir", str(shared)) == 0
    assert (one / "AGENTS.md").is_file() and not (two / "AGENTS.md").exists()
    assert (shared / ".fixture/settings.json").is_file()
    assert adapter.requests[0].launch_directory == one
    assert adapter.requests[0].config_directory == shared
    before = (shared / ".fixture/settings.json").read_bytes()
    monkeypatch.chdir(two)
    assert config("--config-dir", str(shared)) == 0
    assert adapter.requests[-1].launch_directory == two
    assert (shared / ".fixture/settings.json").read_bytes() == before
    assert (two / "AGENTS.md").is_file()
    assert not (workspace.work / "AGENTS.md").exists()
    assert not (shared / "AGENTS.md").exists()
    assert not (one / ".fixture").exists() and not (two / ".fixture").exists()


def test_symlinks_to_instructions_ignore_native_config_and_resources_are_preserved(
    adapter, workspace
):
    root = workspace.work / ".fixture"
    root.mkdir()
    instructions, ignore, settings, resource = [
        workspace.root / name for name in ("instructions", "ignore", "settings", "resource")
    ]
    instructions.write_text("user prefix\n")
    ignore.write_text("user-ignore\n")
    settings.write_text('{"user":"preserve"}\n')
    resource.write_bytes(SIGNATURE + b"old")
    for file in (instructions, ignore, settings, resource):
        file.chmod(0o640)
    aliases = {
        workspace.work / "AGENTS.md": instructions,
        workspace.work / ".gitignore": ignore,
        root / "settings.json": settings,
        root / "integration.ts": resource,
    }
    for alias, referent in aliases.items():
        alias.symlink_to(referent)
    assert config() == 0
    assert all(
        alias.is_symlink() and alias.resolve() == referent for alias, referent in aliases.items()
    )
    assert all(stat.S_IMODE(file.stat().st_mode) == 0o640 for file in aliases.values())
    assert instructions.read_text().startswith("user prefix\n")
    assert ignore.read_text().startswith("user-ignore\n")
    assert json.loads(settings.read_text())["user"] == "preserve"


def test_config_directory_symlink_is_kept(adapter, workspace):
    destination = workspace.root / "configuration"
    destination.mkdir()
    alias = workspace.work / "config-link"
    alias.symlink_to(destination, target_is_directory=True)
    assert config("--config-dir", str(alias)) == 0
    assert alias.is_symlink() and (destination / ".fixture/settings.json").is_file()


def test_common_file_changed_during_native_install_is_not_overwritten(adapter, workspace):
    instructions = workspace.work / "AGENTS.md"
    adapter.before_apply = lambda: instructions.write_text("external user edit\n")
    assert config() == 6
    assert instructions.read_text() == "external user edit\n"
    assert not (workspace.work / ".gitignore").exists()


@pytest.mark.parametrize(
    "mode", ["relative", "outside", "reserved", "duplicate", "bad-action", "shape"]
)
def test_invalid_or_overlapping_adapter_plans_refuse_before_write(
    adapter, workspace, monkeypatch, mode
):
    destination = workspace.work / ".fixture/file"
    paths = {
        "relative": destination.relative_to(workspace.work),
        "outside": workspace.root / "outside",
        "reserved": workspace.work / "AGENTS.md",
    }
    change = ConfigurationChange(
        paths.get(mode, destination), "delete" if mode == "bad-action" else "create", "plan"
    )
    result = (
        object()
        if mode == "shape"
        else ConfigureResult((change, change) if mode == "duplicate" else (change,))
    )
    monkeypatch.setattr(adapter, "configure", lambda _: result)
    before = tree(workspace.root)
    assert config() == 6 and tree(workspace.root) == before


@pytest.mark.parametrize(
    "error,code", [(ValueError("SYNTHETIC_SECRET"), 2), (OSError("SYNTHETIC_SECRET"), 1)]
)
def test_adapter_exceptions_are_fixed_diagnostics_without_contents(
    adapter, workspace, monkeypatch, error, code, capsys
):
    def fail(_):
        raise error

    monkeypatch.setattr(adapter, "configure", fail)
    before = tree(workspace.root)
    assert config() == code and tree(workspace.root) == before
    assert "SYNTHETIC_SECRET" not in capsys.readouterr().err


@pytest.mark.parametrize(
    "directory,filename", [(".harness", "agent.json"), ("sessions[1]", "custom?.json")]
)
def test_git_ignore_rules_are_literal_and_hide_history_not_public_configuration(
    adapter, workspace, monkeypatch, directory, filename
):
    import os
    import shutil
    import subprocess

    git = shutil.which("git", path=os.defpath)
    assert git is not None
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_HARNESS_DIR", directory)
    monkeypatch.setenv("GIT_HARNESS_FILE", filename)
    subprocess.run([git, "init", "--quiet", str(workspace.work)], check=True, capture_output=True)
    assert config() == 0
    ignored = [
        f"{directory}/watchers/a.pid",
        f"{directory}/timers/b.pid",
        f"{directory}/.{filename}.runtime/owners.json",
        f".{filename}.runtime/owners.json",
        "watchers/a.pid",
        "timers/b.pid",
        ".git-harness-config-partial",
        "nested/.git-harness-config-partial",
        f"{directory}/history/index.json",
        f"{directory}/history/2026-11-27.001.jsonl",
        "history/index.json",
    ]
    visible = [
        f"{directory}/{filename}",
        filename,
        "watchers/user.md",
        ".fixture/settings.json",
        ".fixture/integration.ts",
    ]
    if directory != ".harness":
        visible.extend(["sessions1/watchers/a.pid", "sessions1/.customx.json.runtime/owners.json"])
    for relative in ignored + visible:
        path = workspace.work / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text("synthetic")
        result = subprocess.run(
            [git, "check-ignore", "--quiet", "--", relative],
            cwd=workspace.work,
            capture_output=True,
        )
        assert result.returncode == (0 if relative in ignored else 1), relative


def test_missing_configured_executable_preflight_installs_nothing(adapter, workspace, monkeypatch):
    invocation = list(installed_invocation(module="git_harness"))
    invocation[0] = "/old/installed/python"
    monkeypatch.setattr(
        "git_harness.commands.config.installed_invocation", lambda **kwargs: tuple(invocation)
    )
    before = tree(workspace.root)
    assert config() == 3
    assert [request.dry_run for request in adapter.requests] == [True]
    assert tree(workspace.root) == before


@pytest.mark.parametrize(
    "file,contents", [("AGENTS.md", b"<!-- git-harness:begin -->"), (".gitignore", b"\xff")]
)
def test_invalid_common_files_refuse_before_native_preflight(adapter, workspace, file, contents):
    (workspace.work / file).write_bytes(contents)
    before = tree(workspace.root)
    assert config() == 2 and not adapter.requests
    assert tree(workspace.root) == before


def test_common_file_alias_collision_refuses_before_native_preflight(adapter, workspace):
    referent = workspace.root / "shared-file"
    referent.write_text("user data\n")
    for name in ("AGENTS.md", ".gitignore"):
        (workspace.work / name).symlink_to(referent)
    before = tree(workspace.root)
    assert config() == 6 and not adapter.requests and tree(workspace.root) == before


@pytest.mark.parametrize("mode,code", [("unsupported", 4), ("changed", 6)])
def test_actual_native_configuration_contract_change_cannot_publish_common_files(
    adapter, workspace, monkeypatch, mode, code
):
    original = adapter.configure

    def configure(request):
        if request.dry_run:
            return original(request)
        if mode == "unsupported":
            return Unsupported(Capability.CONFIGURE, "changed")
        return ConfigureResult((), ("different result",))

    monkeypatch.setattr(adapter, "configure", configure)
    before = tree(workspace.root)
    assert config() == code and tree(workspace.root) == before


def test_selected_adapter_plan_overlap_is_rejected_before_any_install(
    adapter, workspace, monkeypatch
):
    other = ConfigHarness()
    other.name = "other"
    monkeypatch.setitem(HARNESSES, "other", other)
    before = tree(workspace.root)
    assert main(["config"]) == 6
    assert [request.dry_run for request in adapter.requests] == [True]
    assert [request.dry_run for request in other.requests] == [True]
    assert tree(workspace.root) == before


@pytest.mark.parametrize("mode", ["file", "dangling"])
def test_invalid_configuration_directory_is_preserved(adapter, workspace, mode):
    path = workspace.work / "config-root"
    if mode == "file":
        path.write_text("user file")
    else:
        path.symlink_to(workspace.root / "absent-root")
    assert config("--config-dir", str(path)) == 2
    assert not adapter.requests and not (workspace.work / "AGENTS.md").exists()
    if mode == "file":
        assert path.read_text() == "user file"
    else:
        assert path.is_symlink() and not (workspace.root / "absent-root").exists()


def test_explicit_selection_cannot_enable_undeclared_configuration(adapter, workspace, monkeypatch):
    adapter.capabilities = replace(adapter.capabilities, supported=frozenset())
    monkeypatch.setattr(
        adapter, "configure", lambda _: pytest.fail("unsupported method was called")
    )
    before = tree(workspace.root)
    assert config() == 4 and tree(workspace.root) == before


@pytest.mark.parametrize(
    "directory,filename",
    [
        ("history", "agent.json"),
        ("History", "index.json"),
        (".harness", "history"),
        ("history", "history"),
        (".harness", ".git-harness-config-agent.json"),
        (".git-harness-config-root", "agent.json"),
        (".git-harness-config-_root", ".git-harness-config-__descriptor"),
        ("watchers", "session.pid"),
        ("timers", "session.pid"),
        ("watchers", "0123456789abcdef0123456789abcdef.pid"),
        ("timers", "0123456789abcdef0123456789abcdef.pid"),
        (".agent.json.runtime", "agent.json"),
        (".harness", "agent.json\nindex"),
        ("root\nindex", "agent.json"),
        ("root\rindex", "agent.json\rindex"),
    ],
)
def test_persistent_name_collisions_keep_descriptors_visible_and_actual_artifacts_ignored(
    adapter, workspace, monkeypatch, directory, filename
):
    import os
    import shutil
    import subprocess

    from git_harness import configuration

    git = shutil.which("git", path=os.defpath)
    assert git is not None
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_HARNESS_DIR", directory)
    monkeypatch.setenv("GIT_HARNESS_FILE", filename)
    subprocess.run([git, "init", "-q", str(workspace.work)], check=True)
    user = "# user first\nuser-only/\n"
    (workspace.work / ".gitignore").write_text(user)
    staged = []
    original = configuration.os.replace

    def replace(source, destination):
        staged.append(Path(source))
        original(source, destination)

    monkeypatch.setattr(configuration.os, "replace", replace)
    assert config() == 0
    text = (workspace.work / ".gitignore").read_text()
    assert text.startswith(user) and "\n!" not in text
    before = tree(workspace.root)
    assert config() == 0 and tree(workspace.root) == before

    def ignored(relative):
        result = subprocess.run(
            [git, "check-ignore", "--no-index", "-q", "--", relative],
            cwd=workspace.work,
        )
        assert result.returncode in (0, 1)
        return result.returncode == 0

    visible = [f"{directory}/{filename}"]
    if directory.casefold() != filename.casefold():
        visible.append(filename)
    for relative in visible:
        path = workspace.work / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("persistent")
        assert not ignored(relative), relative
    assert ignored(f"{directory}/history/index.json")
    assert ignored(f"{directory}/history/2026-11-27.001.jsonl")
    assert ignored(f"{directory}/history/.index.json.runtime/transaction.json")
    if directory.casefold() != "history":
        assert ignored("history/index.json")
    else:
        assert "/history/" not in text.splitlines()  # No broad rule hiding DIR/FILE.
    assert staged
    for path in staged:
        assert ignored(str(path.relative_to(workspace.work))), path
    for kind in ("watchers", "timers"):
        assert ignored(f"{directory}/{kind}/a.pid")
    assert ignored(f"{directory}/.{filename}.runtime/owners.json")
    if directory in {"watchers", "timers"}:
        for index in range(32):
            stem = "0123456789abcdef0123456789abcdef"
            changed = stem[:index] + ("1" if stem[index] == "0" else "0") + stem[index + 1 :]
            assert ignored(f"{directory}/{changed}.pid")
    assert ignored("user-only/keep.json")


def test_ignore_collision_fix_does_not_override_existing_user_choices(
    adapter, workspace, monkeypatch
):
    import os
    import shutil
    import subprocess

    git = shutil.which("git", path=os.defpath)
    assert git is not None
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_HARNESS_FILE", ".git-harness-config-agent.json")
    subprocess.run([git, "init", "-q", str(workspace.work)], check=True)
    user = "# user's independent choice\n*.json\n"
    (workspace.work / ".gitignore").write_text(user)
    assert config() == 0
    assert (workspace.work / ".gitignore").read_text().startswith(user)
    result = subprocess.run(
        [git, "check-ignore", "--no-index", "-v", "--", ".harness/.git-harness-config-agent.json"],
        cwd=workspace.work,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0 and "*.json" in result.stdout


def test_history_ignore_replaces_only_managed_rules_without_untracking_or_changing_data(
    adapter, workspace, monkeypatch
):
    import os
    import subprocess

    git = "/usr/bin/git"
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run([git, "init", "-q", str(workspace.work)], check=True)
    root = workspace.work / ".harness"
    history = root / "history"
    history.mkdir(parents=True)
    descriptor = root / "agent.json"
    descriptor.write_text(
        json.dumps(
            {
                "triggers": {
                    "timers": {
                        "hourly": {
                            "cron": None,
                            "every": 60,
                            "timezone": None,
                            "check_interval": 30,
                            "unavailable_timeout": 600,
                            "timeout": 15,
                            "message": "saved reminder",
                            "log_file": None,
                        }
                    }
                }
            }
        )
        + "\n"
    )
    index = history / "index.json"
    index.write_text('{"existing":"portable index"}\n')
    subprocess.run([git, "add", "--", str(index)], cwd=workspace.work, check=True)
    segment = history / "2026-12-22.001.jsonl"
    segment.write_text('{"existing":"portable event"}\n')
    private = history / ".index.json.runtime/transaction.json"
    private.parent.mkdir()
    private.write_text('{"private":"do not transfer"}\n')
    expected = {p: p.read_bytes() for p in (descriptor, index, segment, private)}
    old = (
        "# user prefix\nuser-only/\n# git-harness:begin\n"
        "/.harness/*\n/obsolete-artifact/\n# git-harness:end\n# user suffix\n"
    )
    ignore = workspace.work / ".gitignore"
    ignore.write_text(old)
    before = tree(workspace.root)
    assert config("--dry-run") == 0 and tree(workspace.root) == before
    assert config() == 0
    result = ignore.read_text()
    assert result.startswith("# user prefix\nuser-only/\n") and result.endswith("# user suffix\n")
    assert "/obsolete-artifact/" not in result and "/.harness/*" not in result
    assert all(p.read_bytes() == data for p, data in expected.items())
    assert (
        subprocess.run(
            [git, "check-ignore", "--no-index", "-q", "--", str(descriptor)], cwd=workspace.work
        ).returncode
        == 1
    )
    assert (
        subprocess.run(
            [git, "check-ignore", "--no-index", "-q", "--", str(segment)], cwd=workspace.work
        ).returncode
        == 0
    )
    subprocess.run([git, "add", "-f", "--", str(segment)], cwd=workspace.work, check=True)
    tracked = subprocess.check_output([git, "ls-files"], cwd=workspace.work, text=True).splitlines()
    assert tracked == [".harness/history/2026-12-22.001.jsonl", ".harness/history/index.json"]
    before = tree(workspace.root)
    assert config() == 0 and tree(workspace.root) == before


@pytest.mark.parametrize("alias", [False, True])
def test_launch_ignore_does_not_claim_external_configuration_or_symlink_referent(
    adapter, workspace, monkeypatch, alias
):
    import os
    import subprocess

    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    subprocess.run(["/usr/bin/git", "init", "-q", str(workspace.root)], check=True)
    external = workspace.root / "external-config"
    external.mkdir()
    selected = external
    if alias:
        selected = workspace.work / "external-link"
        selected.symlink_to(external, target_is_directory=True)
    assert config("--config-dir", str(selected)) == 0
    assert (workspace.work / ".gitignore").is_file() and not (external / ".gitignore").exists()
    if alias:
        assert selected.is_symlink()
    for parent, ignored in ((workspace.work / "nested", True), (external / ".fixture", False)):
        parent.mkdir(exist_ok=True)
        temporary = parent / ".git-harness-config-interrupted"
        temporary.write_text("interrupted temporary")
        result = subprocess.run(
            ["/usr/bin/git", "check-ignore", "--no-index", "-q", "--", str(temporary)],
            cwd=workspace.root,
        )
        assert result.returncode == (0 if ignored else 1)
