"""Selective edits preserve user bytes, aliases and file modes."""

import json
import stat

import pytest

from git_harness.commands.config import BEGIN, END, MANAGED
from git_harness.configuration import (
    FileEdit,
    json_edit,
    managed_block,
    owned_entries,
    resource_edit,
)
from git_harness.errors import GitHarnessError

pytestmark = pytest.mark.unit


def test_managed_block_appends_updates_preserves_outside_and_crlf():
    for newline in ("\n", "\r\n"):
        text = "# user-owned" + newline
        result = managed_block(text, MANAGED, BEGIN, END)
        assert result.startswith(text) and result.endswith(newline)
        assert managed_block(result, MANAGED, BEGIN, END) == result
        if newline == "\r\n":
            assert "\n" not in result.replace("\r\n", "")
        old = BEGIN + newline + "old managed instructions" + newline + END
        original = "prefix" + newline + old + newline + "suffix"
        updated = managed_block(original, MANAGED, BEGIN, END)
        assert updated.startswith("prefix" + newline) and updated.endswith(newline + "suffix")
    assert len(MANAGED.split()) < 100


@pytest.mark.parametrize(
    "text",
    [
        BEGIN,
        END,
        END + "\n" + BEGIN,
        BEGIN + "\n" + BEGIN + "\n" + END,
        BEGIN + "\n" + END + "\n" + END,
        "inline " + BEGIN + "\n" + END,
    ],
)
def test_ambiguous_markers_refuse_before_writing(tmp_path, text):
    path = tmp_path / "AGENTS.md"
    path.write_text(text)
    with pytest.raises(GitHarnessError) as error:
        FileEdit.text(path, lambda value: managed_block(value, MANAGED, BEGIN, END))
    assert error.value.exit_code == 2 and path.read_text() == text


def test_atomic_text_noop_preserves_mode_mtime_and_symlink(tmp_path):
    referent = tmp_path / "instructions.md"
    referent.write_text("user text\n")
    referent.chmod(0o640)
    link = tmp_path / "AGENTS.md"
    link.symlink_to(referent)
    edit = FileEdit.text(link, lambda text: text + "managed\n")
    edit.apply()
    assert link.is_symlink() and referent.read_text() == "user text\nmanaged\n"
    assert stat.S_IMODE(referent.stat().st_mode) == 0o640
    before = referent.stat().st_mtime_ns
    unchanged = FileEdit.text(link, lambda text: text)
    assert unchanged.action == "unchanged"
    unchanged.apply()
    assert referent.stat().st_mtime_ns == before and link.is_symlink()


@pytest.mark.parametrize("change", ["bytes", "mode", "alias"])
def test_concurrent_file_changes_are_not_overwritten(tmp_path, change):
    one, two, alias = (tmp_path / name for name in ("one", "two", "alias"))
    one.write_text("old")
    two.write_text("other")
    alias.symlink_to(one)
    edit = FileEdit.text(alias, lambda _: "new")
    if change == "bytes":
        one.write_text("external change")
    elif change == "mode":
        one.chmod(0o400)
    else:
        alias.unlink()
        alias.symlink_to(two)
    with pytest.raises(GitHarnessError) as error:
        edit.apply()
    assert error.value.exit_code == 6 and one.read_text() != "new" and two.read_text() == "other"


@pytest.mark.parametrize("kind", ["directory", "dangling", "parent-file", "parent-link", "loop"])
def test_invalid_file_layout_refuses_without_creating_paths(tmp_path, kind):
    path = tmp_path / "target"
    if kind == "directory":
        path.mkdir()
    elif kind == "dangling":
        path.symlink_to(tmp_path / "absent")
    elif kind == "parent-file":
        path.write_text("not a directory")
        path = path / "child"
    elif kind == "parent-link":
        path.symlink_to(tmp_path / "absent")
        path = path / "child"
    else:
        path.symlink_to(path)
    with pytest.raises(GitHarnessError) as error:
        FileEdit.text(path, lambda _: "new")
    assert error.value.exit_code == 2 and not (tmp_path / "absent").exists()


@pytest.mark.parametrize(
    "contents", [b"", b"[]", b"null", b"broken", b'{"a":1,"a":2}', b'{"a":NaN}', b"\xff"]
)
def test_invalid_existing_json_is_never_replaced(tmp_path, contents):
    path = tmp_path / "settings.json"
    path.write_bytes(contents)
    with pytest.raises(GitHarnessError) as error:
        json_edit(path, lambda _: {"new": True})
    assert error.value.exit_code == 2 and path.read_bytes() == contents


def test_json_create_and_noop_preserve_unrelated_order_and_raw_bytes(tmp_path):
    path = tmp_path / "settings.json"
    edit = json_edit(path, lambda data: {**data, "owned": 1})
    assert edit.action == "create" and not path.exists()
    edit.apply()
    raw = '{ "z": [1,2], "a": "世界", "owned": 1 }\n'
    path.write_text(raw)
    before = path.stat().st_mtime_ns
    edit = json_edit(path, lambda data: data)
    edit.apply()
    assert path.read_text() == raw and path.stat().st_mtime_ns == before
    edit = json_edit(path, lambda data: {**data, "owned": 2})
    edit.apply()
    assert list(json.loads(path.read_text())) == ["z", "a", "owned"]
    assert json.loads(path.read_text())["z"] == [1, 2]


@pytest.mark.parametrize("value", [[], {"bad": float("inf")}, {"bad": object()}])
def test_invalid_json_update_refuses_before_write(tmp_path, value):
    path = tmp_path / "settings.json"
    with pytest.raises(GitHarnessError) as error:
        json_edit(path, lambda _: value)
    assert error.value.exit_code == 2 and not path.exists()


def test_owned_array_replacement_preserves_unrelated_entries_order_and_input():
    entries = [
        {"matcher": "first", "command": "external"},
        {"owned": 1},
        {"matcher": "middle", "command": "external2"},
        {"owned": 2},
        {"matcher": "last", "command": "external3"},
    ]
    original = json.loads(json.dumps(entries))

    def owns(item):
        return "owned" in item

    result = owned_entries(entries, [{"owned": 3}], owns)
    assert result == [entries[0], {"owned": 3}, entries[2], entries[4]]
    assert entries == original
    assert owned_entries([entries[0]], [{"owned": 3}], owns) == [entries[0], {"owned": 3}]
    with pytest.raises(GitHarnessError):
        owned_entries({}, [], owns)


def test_resource_ownership_allows_create_upgrade_and_identical_noop(tmp_path):
    path = tmp_path / "integration.ts"
    signature = b"// managed-fixture\n"
    create = resource_edit(path, signature + b"old", signature)
    create.apply()
    resource_edit(path, signature + b"new", signature).apply()
    before = path.stat().st_mtime_ns
    resource_edit(path, signature + b"new", signature).apply()
    assert path.stat().st_mtime_ns == before
    path.write_bytes(b"// user-owned plugin")
    with pytest.raises(GitHarnessError) as error:
        resource_edit(path, signature + b"new", signature)
    assert error.value.exit_code == 6 and path.read_bytes() == b"// user-owned plugin"


def test_atomic_replace_failure_cleans_only_its_temporary_file(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    path.write_text("old")
    edit = FileEdit.text(path, lambda _: "new")
    before = set(tmp_path.iterdir())

    def fail(*_):
        raise OSError("synthetic rename failure")

    monkeypatch.setattr("git_harness.configuration.os.replace", fail)
    with pytest.raises(OSError):
        edit.apply()
    assert path.read_text() == "old" and set(tmp_path.iterdir()) == before


def test_existing_mode_is_preserved_without_optional_fchmod(tmp_path, monkeypatch):
    import git_harness.configuration as configuration

    path = tmp_path / "settings.json"
    path.write_text("old")
    path.chmod(0o640)
    monkeypatch.delattr(configuration.os, "fchmod")
    FileEdit.text(path, lambda _: "new").apply()
    assert path.read_text() == "new" and stat.S_IMODE(path.stat().st_mode) == 0o640


def test_configuration_temporary_namespace_is_snapshotted_and_restored_on_error(
    workspace, monkeypatch
):
    from git_harness import configuration
    from git_harness.defaults import Environment

    environment = Environment.from_environ({"GIT_HARNESS_FILE": ".git-harness-config-_descriptor"})
    prefixes = []
    original = configuration.tempfile.mkstemp

    def create(*args, **kwargs):
        prefixes.append(kwargs["prefix"])
        return original(*args, **kwargs)

    monkeypatch.setattr(configuration.tempfile, "mkstemp", create)
    with pytest.raises(RuntimeError), configuration.configuration_temporaries(environment):
        monkeypatch.setenv("GIT_HARNESS_FILE", "changed-after-startup")
        FileEdit.bytes(workspace.work / "inside", b"owned").apply()
        raise RuntimeError("test scope exit")
    FileEdit.bytes(workspace.work / "outside", b"owned").apply()
    assert prefixes == [".git-harness-config-__", ".git-harness-config-"]
