"""Existing pytest/temporary-directory boundary, controlled without Native clients."""

import json
from pathlib import Path

import pytest

from scripts import report_ci, run_native


@pytest.mark.parametrize(
    "outcome,suite,copy_error",
    [
        ("success", "acceptance", False),
        ("success", "cycle", False),
        ("nonzero", "acceptance", False),
        ("nonzero", "cycle", False),
        ("nonzero", "foundation", False),
        ("nonzero", "adapter", False),
        ("interrupt", "acceptance", False),
        ("native_interrupt", "acceptance", False),
        ("exception", "acceptance", False),
        ("nonzero", "acceptance", True),
        ("native_interrupt", "acceptance", True),
        ("exception", "acceptance", True),
        ("existing", "acceptance", False),
    ],
)
def test_actual_runner_retains_once_before_temp_cleanup_and_preserves_primary(
    tmp_path,
    monkeypatch,
    capsys,
    outcome,
    suite,
    copy_error,
):
    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native.sys, "platform", "linux")
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(
        report_ci,
        "summarize",
        lambda path: {
            "tests": 1,
            "failures": int(outcome == "nonzero"),
            "errors": 0,
            "skipped": 0,
        },
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {"opencode": {"version": "controlled"}},
                "node": {
                    "version": "controlled",
                    "sha256": "controlled",
                    "archive_sha256": "controlled",
                },
            }
        )
    )
    public = tmp_path / "report.json"
    selected, copies = [], []
    eligible = suite in {"acceptance", "cycle"}
    archive = public.with_suffix(".private")
    if outcome == "existing":
        archive.mkdir()
        (archive / "prior").write_text("preserve")
    if outcome == "native_interrupt":
        primary = run_native.NativeInterrupted(15)
    elif outcome == "interrupt":
        primary = KeyboardInterrupt("PRIVATE_PRIMARY")
    else:
        primary = RuntimeError("PRIVATE_PRIMARY")

    def exercise(arguments):
        root = Path(arguments[arguments.index("--basetemp") + 1])
        selected.append(root)
        out = root / "test-case/opencode-evidence"
        out.mkdir(parents=True)
        (out / "controller.json").write_text('{"private":"PRIVATE_SELECTED"}')
        (out / "controller.json").chmod(0o600)
        (out / "tui.bin").write_bytes(b"PRIVATE_TUI")
        if outcome in {"interrupt", "native_interrupt", "exception"}:
            raise primary
        return 2 if outcome in {"nonzero", "existing"} else 0

    monkeypatch.setattr(pytest, "main", exercise)
    actual_copy = run_native.retain_private_evidence

    def retain(root, destination):
        copies.append(Path(root))
        assert Path(root).exists()
        if copy_error:
            raise RuntimeError("PRIVATE_OBSERVER")
        actual_copy(root, destination)

    monkeypatch.setattr(run_native, "retain_private_evidence", retain)
    arguments = [
        "--inside",
        "--client",
        "opencode",
        "--suite",
        suite,
        "--manifest",
        str(manifest),
        "--report",
        str(public),
    ]
    if outcome in {"interrupt", "exception"}:
        with pytest.raises(type(primary)) as failure:
            run_native.main(arguments)
        assert failure.value is primary
    else:
        assert run_native.main(arguments) == (
            143 if outcome == "native_interrupt" else 2 if outcome in {"nonzero", "existing"} else 0
        )
    assert len(selected) == 1 and not selected[0].exists()
    assert copies == (selected if eligible and outcome != "success" else [])
    archive = public.with_suffix(".private")
    if outcome == "existing":
        assert (archive / "prior").read_text() == "preserve"
        assert list(archive.iterdir()) == [archive / "prior"]
    elif outcome == "success" or copy_error or not eligible:
        assert not archive.exists()
    else:
        retained = archive / "test-case/opencode-evidence"
        assert (
            json.loads((retained / "controller.json").read_text())["private"] == "PRIVATE_SELECTED"
        )
        assert (retained / "tui.bin").read_bytes() == b"PRIVATE_TUI"
        assert (retained / "controller.json").stat().st_mode & 0o777 == 0o600
    captured = capsys.readouterr()
    assert "PRIVATE" not in captured.out + captured.err
    assert "PRIVATE" not in public.read_text()


@pytest.mark.parametrize("eligible", [True, False])
def test_actual_owned_sigterm_reaches_runner_finally_and_restores_handler(tmp_path, eligible):
    import signal
    import sys
    import textwrap

    from tests.support.workspace import Processes, Workspace

    workspace = Workspace(tmp_path / "controlled")
    temporary = workspace.root / "tmp"
    temporary.mkdir()
    workspace.environment["TMPDIR"] = str(temporary)
    selected = workspace.root / "selected-root"
    public = workspace.root / "report.json"
    status = workspace.root / "status.json"
    manifest = workspace.root / "manifest.json"
    manifest.write_text(
        json.dumps({"clients": {"opencode": {"version": "controlled"}}, "node": {}})
    )
    source = textwrap.dedent("""
        import json, os, signal, sys, time
        from pathlib import Path
        sys.path.insert(0,sys.argv[1])
        from scripts import run_native
        import pytest
        run_native.sys.platform='linux'
        os.chdir(run_native.ROOT)
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        root=Path(sys.argv[2])
        previous=signal.getsignal(signal.SIGTERM)
        def blocked(arguments):
            temporary=Path(arguments[arguments.index('--basetemp')+1])
            (root/'selected-root').write_text(str(temporary))
            out=temporary/'test-case/opencode-evidence'
            out.mkdir(parents=True)
            (out/'controller.json').write_text('{"private":"PRIVATE_SELECTED"}')
            (out/'tui.bin').write_bytes(b'PRIVATE_TUI')
            print('BLOCKED',flush=True)
            while True: time.sleep(1)
        pytest.main=blocked
        code=run_native.main(['--inside','--client','opencode','--suite',sys.argv[3],
            '--manifest',str(root/'manifest.json'),'--report',str(root/'report.json')])
        (root/'status.json').write_text(json.dumps({
            'exit':code,'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(code)
    """)
    owned = Processes(workspace)
    child = owned.spawn(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            source,
            str(run_native.ROOT),
            str(workspace.root),
            "acceptance" if eligible else "adapter",
        ]
    )
    try:
        while True:
            row = child.stdout.readline()
            assert row, child.stderr.read().decode()
            if row == b"BLOCKED\n":
                break
        actual_temporary = Path(selected.read_text())
        assert actual_temporary.is_relative_to(temporary)
        owned.close()  # Actual approved one-second TERM→KILL cleanup path.
        if eligible:
            assert child.returncode == 128 + signal.SIGTERM
            assert json.loads(status.read_text()) == {"exit": 143, "restored": True}
            assert not actual_temporary.exists()
            out = public.with_suffix(".private") / "test-case/opencode-evidence"
            assert (
                json.loads((out / "controller.json").read_text())["private"] == "PRIVATE_SELECTED"
            )
            assert (out / "tui.bin").read_bytes() == b"PRIVATE_TUI"
        else:
            assert child.returncode == -signal.SIGTERM
            assert not status.exists() and not public.with_suffix(".private").exists()
        assert "PRIVATE" not in public.read_text()
    finally:
        owned.close()
