"""Python-only method/selection controls; never start a Native executable."""

import importlib.util
import json
import shutil
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location(
    "schema_probe", Path(__file__).with_name("antigravity_initialize_schema.py")
)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def database(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE conversation_summaries (id TEXT PRIMARY KEY, extra INTEGER)")
        db.execute("INSERT INTO conversation_summaries VALUES ('PRIVATE BODY', 9)")


def test_readonly_schema_excludes_rows_and_refuses_alias_missing_oversize(tmp_path):
    path = tmp_path / "summary.db"
    database(path)
    before = path.read_bytes()
    columns, facts = probe.read_schema(path)
    assert [row[1] for row in columns] == ["id", "extra"]
    assert "PRIVATE" not in json.dumps([columns, facts])
    assert path.read_bytes() == before
    alias = tmp_path / "alias"
    alias.symlink_to(path)
    with pytest.raises(ValueError):
        probe.read_schema(alias)
    with pytest.raises(FileNotFoundError):
        probe.read_schema(tmp_path / "absent")
    path.write_bytes(b"x" * (2 * 1024**2 + 1))
    with pytest.raises(ValueError):
        probe.read_schema(path)


@pytest.mark.parametrize(
    "failure", [None, "nonzero", "falsezero", "live", "requests", "registration", "init"]
)
def test_exact_prefix_then_stop_before_schema_on_failed_initialization(tmp_path, failure):
    def workspace(root):
        (root / "work/.claude").mkdir(parents=True)
        (root / "work/.claude/settings.json").write_text('{"unrelated":true}')
        return SimpleNamespace(root=root, work=root / "work")

    source = workspace(tmp_path / "native")
    selected = []
    server = SimpleNamespace(url="http://fixture", requests=[], discoveries=0)
    setup = {
        "stage": "closed",
        "foreground_exit": 0,
        "owner_gone": True,
        "registration_present": False,
    }
    if failure == "nonzero":
        setup["foreground_exit"] = 5
    if failure == "falsezero":
        setup["foreground_exit"] = False
    if failure == "live":
        setup["owner_gone"] = False
    if failure == "registration":
        setup["registration_present"] = True
    if failure == "requests":
        server.requests.append("must stop")
    home = tmp_path / "home"
    database(home / ".gemini/antigravity-cli/conversation_summaries.db")

    def initialize():
        assert selected and selected[0].root.name == "native-receiving"
        for w in (source, selected[0]):
            settings = json.loads((w.work / ".claude/settings.json").read_text())
            assert settings == {
                "unrelated": True,
                "disabledMcpjsonServers": ["git-harness", "git-harness-tools"],
            }
        if failure == "init":
            raise RuntimeError("initialization failed")

    absent = tmp_path / "absent"
    case = SimpleNamespace(
        workspace=source,
        server=server,
        select_workspace=selected.append,
        initialize_antigravity=initialize,
        report={"antigravity_initialization": setup},
        env={"HOME": str(home)},
        store=SimpleNamespace(index_path=absent),
        target=SimpleNamespace(path=absent),
    )
    out = tmp_path / "out"
    out.mkdir()

    def call():
        return probe.observe(
            case,
            lambda root, manifest, url: workspace(root),
            {"clients": {"antigravity": {"version": "synthetic"}}},
            server,
            out,
            "id TEXT PRIMARY KEY",
        )

    if failure:
        with pytest.raises((ValueError, RuntimeError)):
            call()
        assert not (out / "schema.private.json").exists()
    else:
        call()
        value = json.loads((out / "schema.private.json").read_text())
        assert value["equal"] is False
        assert "PRIVATE BODY" not in json.dumps(value)
        assert (out / "schema.private.json").stat().st_mode & 0o777 == 0o600
        assert len(selected) == 1
        shutil.rmtree(home)
        assert json.loads((out / "schema.private.json").read_text())["actual"] == value["actual"]
