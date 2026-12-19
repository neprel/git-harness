"""Real-data/error contract of the owner-approved disposable macOS helper."""

import ast
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from tests.native.codex import ps_compat as module
from tests.support.workspace import Workspace


@pytest.fixture
def process(monkeypatch):
    calls = []
    value = SimpleNamespace(
        uid=os.getuid(),
        euid=os.geteuid(),
        status=psutil.STATUS_SLEEPING,
        created=1_700_000_000.75,
        live=True,
        error=None,
    )

    @contextmanager
    def oneshot():
        calls.append("snapshot")
        yield
        calls.append("snapshot-end")

    def observed(name, result):
        calls.append(name)
        if value.error:
            raise value.error
        return result

    def factory(pid):
        calls.append(("pid", pid))
        return SimpleNamespace(
            oneshot=oneshot,
            uids=lambda: observed("uids", SimpleNamespace(real=value.uid, effective=value.euid)),
            status=lambda: observed("status", value.status),
            create_time=lambda: observed("birth", value.created),
            is_running=lambda: observed("same-process", value.live),
        )

    monkeypatch.setattr(module.psutil, "Process", factory)
    monkeypatch.setattr(module, "time", SimpleNamespace(ctime=lambda birth: f"BIRTH={birth}"))

    class Runtime:
        platform = "darwin"
        argv = []

        @property
        def stderr(self):
            return sys.stderr

    monkeypatch.setattr(module, "sys", Runtime())
    return value, calls


@pytest.mark.parametrize(
    "status,letter",
    [
        (psutil.STATUS_IDLE, "I"),
        (psutil.STATUS_RUNNING, "R"),
        (psutil.STATUS_SLEEPING, "S"),
        (psutil.STATUS_STOPPED, "T"),
        (psutil.STATUS_ZOMBIE, "Z"),
    ],
)
def test_exact_query_outputs_observed_state_and_birth(process, capsys, status, letter):
    value, calls = process
    value.status = status
    assert module.main(["-p", "123", "-o", "stat=", "-o", "lstart="]) == 0
    captured = capsys.readouterr()
    assert captured.out == f"{letter} BIRTH={value.created}\n" and captured.err == ""
    assert calls == [
        ("pid", 123),
        "snapshot",
        "uids",
        "status",
        "birth",
        "snapshot-end",
        "same-process",
    ]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["-p", "123"],
        ["-A"],
        ["-p", "123", "-o", "lstart=", "-o", "stat="],
        ["-p", "123", "-o", "stat=", "-o", "lstart=", "SECRET"],
        *[
            ["-p", pid, "-o", "stat=", "-o", "lstart="]
            for pid in ("0", "-1", "+1", "01", "１２", "SECRET")
        ],
    ],
)
def test_other_query_shapes_fail_without_process_lookup(process, capsys, arguments):
    _, calls = process
    assert module.main(arguments) == 1
    captured = capsys.readouterr()
    assert not captured.out and "ValueError" in captured.err and "SECRET" not in captured.err
    assert calls == []


@pytest.mark.parametrize(
    "changed",
    [
        {"uid": -1},
        {"euid": -1},
        {"status": "unknown"},
        {"created": None},
        {"created": True},
        {"created": 0},
        {"created": float("inf")},
        {"created": float("nan")},
        {"live": False},
        {"error": psutil.NoSuchProcess(123)},
        {"error": psutil.AccessDenied(123)},
        {"error": PermissionError("SECRET")},
    ],
)
def test_unknown_foreign_changed_or_inaccessible_identity_never_prints_success(
    process, capsys, changed
):
    value, _ = process
    for key, replacement in changed.items():
        setattr(value, key, replacement)
    assert module.main(["-p", "123", "-o", "stat=", "-o", "lstart="]) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err.startswith("fixture process query refused:")
    assert "SECRET" not in captured.err


def test_cli_is_macos_only_and_does_not_query_other_platform(process, capsys, monkeypatch):
    _, calls = process
    monkeypatch.setattr(module.sys, "platform", "linux")
    assert module.main(["-p", "123", "-o", "stat=", "-o", "lstart="]) == 1
    assert not capsys.readouterr().out and calls == []


def test_installer_uses_private_absolute_python_and_real_source_without_changing_path(tmp_path):
    workspace = Workspace(tmp_path / "private")
    before = dict(workspace.environment)
    facts = module.install(workspace)
    body = (workspace.bin / "ps").read_text()
    assert body.startswith(f"#!{sys.executable}\n")
    assert repr(str(Path(module.__file__).resolve())) in body
    assert "runpy.run_path(" in body and workspace.environment == before
    assert (
        facts["name"] == "fixture_psutil_status_birth"
        and facts["psutil_version"] == psutil.__version__
    )
    assert len(facts["source_sha256"]) == 64


@pytest.mark.parametrize("kind", ["file", "directory", "dangling-link"])
def test_installer_preserves_an_existing_private_path(tmp_path, kind):
    workspace = Workspace(tmp_path / "private")
    target = workspace.bin / "ps"
    if kind == "file":
        target.write_text("existing")
    elif kind == "directory":
        target.mkdir()
    else:
        target.symlink_to(workspace.bin / "missing")
    with pytest.raises(FileExistsError):
        module.install(workspace)
    if kind == "file":
        assert target.read_text() == "existing"
    elif kind == "directory":
        assert target.is_dir()
    else:
        assert target.is_symlink()


@pytest.mark.parametrize(
    "mac,ordinary", [(False, False), (False, True), (True, False), (True, True)]
)
def test_actual_capsule_installs_only_in_ordinary_macos_profile(tmp_path, mac, ordinary):
    source = Path(__file__).parents[1] / "native/codex/capsule.py"
    tree = ast.parse(source.read_text())
    branch = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.If) and ast.unparse(n.test) == "mac and ordinary"
    )
    workspace = Workspace(tmp_path / "private")
    report = {}
    exec(
        compile(ast.Module(body=[branch], type_ignores=[]), str(source), "exec"),
        dict(
            mac=mac,
            ordinary=ordinary,
            report=report,
            workspace=workspace,
            install_ps_compat=module.install,
            out=tmp_path / "evidence",
            json=json,
        ),
    )
    assert (workspace.bin / "ps").exists() is (mac and ordinary)
    assert ("ordinary_process_query_fixture" in report) is (mac and ordinary)
    disclosure = tmp_path / "native-observation.json"
    assert disclosure.exists() is (mac and ordinary)
    if disclosure.exists():
        facts = json.loads(disclosure.read_text())
        assert facts["case"] == "codex-ordinary-test-process-query"
        assert facts["configured_helper"] == report["ordinary_process_query_fixture"]
        assert "gate" not in facts and "passed" not in facts


@pytest.mark.parametrize("configured", [False, True])
def test_actual_public_observation_discloses_configured_helper_without_changing_gate(configured):
    source = Path(__file__).parents[1] / "native/codex/capsule.py"
    tree = ast.parse(source.read_text())
    branch = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.If)
        and ast.unparse(n.test) == "'ordinary_process_query_fixture' in report"
    )
    report = (
        {"ordinary_process_query_fixture": {"name": "fixture_psutil_status_birth"}}
        if configured
        else {}
    )
    observation = {"gate": True}
    exec(
        compile(ast.Module(body=[branch], type_ignores=[]), str(source), "exec"),
        dict(report=report, observation=observation),
    )
    assert observation["gate"] is True
    assert ("process_query_fixture" in observation) is configured
    assert len(json.dumps(observation).encode()) < 2048


def test_each_query_reads_new_identity_data_instead_of_cached_output(process, capsys):
    value, calls = process
    arguments = ["-p", "123", "-o", "stat=", "-o", "lstart="]
    assert module.main(arguments) == 0
    first = capsys.readouterr().out
    value.created += 1
    value.status = psutil.STATUS_ZOMBIE
    assert module.main(arguments) == 0
    second = capsys.readouterr().out
    assert first == "S BIRTH=1700000000.75\n"
    assert second == "Z BIRTH=1700000001.75\n"
    assert calls.count(("pid", 123)) == 2
