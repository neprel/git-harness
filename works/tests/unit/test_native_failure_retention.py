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


@pytest.mark.parametrize(
    "outcome,copy_error",
    [
        ("success", False),
        ("controller", False),
        ("oracle", False),
        ("interrupt", False),
        ("controller", True),
        ("interrupt", True),
    ],
)
def test_opencode_failure_retains_selected_workspace_before_its_private_root_cleanup(
    tmp_path, monkeypatch, outcome, copy_error
):
    from contextlib import contextmanager
    from types import SimpleNamespace

    from tests.native import test_opencode as fixture
    from tests.support.provisioning import NODE_VERSION

    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "clients": {"opencode": {"executable": "/never-executed/opencode"}},
                "node": {
                    "directory": "/never-executed/node",
                    "version": NODE_VERSION,
                    "sha256": "known",
                },
            }
        )
    )
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda key, default=None: {
                "--native-manifest": manifest,
                "--native-client": "opencode",
            }.get(key, default)
        ),
        getfixturevalue=lambda name: tmp_path,
    )
    monkeypatch.setattr(fixture, "verify_isolation", lambda: {})
    monkeypatch.setattr(fixture, "verify_client", lambda pin: None)
    monkeypatch.setattr(fixture, "sha256", lambda path: "known")

    events = []

    @contextmanager
    def provider(**kwargs):
        try:
            yield SimpleNamespace(
                url="http://127.0.0.1:1", requests=[{}], assert_clean=lambda: None
            )
        finally:
            events.append("provider-cleanup")

    monkeypatch.setattr(fixture, "offline_provider", provider)
    primary = run_native.NativeInterrupted(15)
    roots, copies = [], []

    def controller(*arguments, environment, cwd):
        root = Path(environment["TASK013_WORKSPACE"])
        roots.append(root)
        selected = root / "selected-private-context.json"
        selected.write_text('{"basis":"PRIVATE_SELECTED"}')
        selected.chmod(0o600)
        report = {
            "result": "failed" if outcome == "oracle" else "passed",
            "forced_tui": False,
            "forced_server": False,
            "server_exit": 0,
        }
        (Path(environment["TASK013_EVIDENCE"]) / "controller.json").write_text(json.dumps(report))
        if outcome == "interrupt":
            raise primary
        return SimpleNamespace(returncode=int(outcome == "controller"), stderr=b"PRIVATE_STDERR")

    monkeypatch.setattr(fixture, "run_audited_client", controller)
    actual = run_native.retain_private_evidence

    def retain(root, destination):
        assert Path(root).exists()
        copies.append(Path(root))
        events.append("copy")
        if copy_error:
            raise OSError("PRIVATE_OBSERVER")
        actual(root, destination)

    monkeypatch.setattr(run_native, "retain_private_evidence", retain)
    if outcome == "success":
        assert fixture._exercise(request, monkeypatch, "family")["result"] == "passed"
    else:
        expected = (
            run_native.NativeInterrupted
            if outcome == "interrupt"
            else AssertionError
            if outcome == "oracle"
            else pytest.fail.Exception
        )
        with pytest.raises(expected) as error:
            fixture._exercise(request, monkeypatch, "family")
        if outcome == "interrupt":
            assert error.value is primary
    assert len(roots) == 1 and not roots[0].exists()
    assert copies == ([] if outcome == "success" else roots)
    if outcome != "success":
        assert events == ["copy", "provider-cleanup"]
    archive = tmp_path / "opencode-evidence/native-workspace.private"
    if outcome == "success" or copy_error:
        assert not archive.exists()
    else:
        assert json.loads((archive / "selected-private-context.json").read_text()) == {
            "basis": "PRIVATE_SELECTED"
        }
        assert (archive / "selected-private-context.json").stat().st_mode & 0o777 == 0o600
    public = tmp_path / "native-failure.json"
    if public.exists():
        assert "PRIVATE" not in public.read_text()


@pytest.mark.parametrize("copy_error", [False, True])
def test_owned_sigterm_unwinds_held_opencode_provider_and_both_private_copies(tmp_path, copy_error):
    """Exercise real nested capture/provider cleanup, not a blocked pytest stub."""
    import sys
    import textwrap

    from tests.support.workspace import Processes, Workspace

    workspace = Workspace(tmp_path / "nested")
    temporary = workspace.root / "tmp"
    temporary.mkdir()
    workspace.environment["TMPDIR"] = str(temporary)
    program = textwrap.dedent('''
        import ast,json,os,signal,sys,threading,time
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        import pytest
        from scripts import run_native
        from tests.native import test_opencode as fixture
        from tests.support.provisioning import NODE_VERSION
        from tests.support.workspace import Processes,Workspace
        run_native.sys.platform='linux'
        os.chdir(run_native.ROOT)
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        fixture.verify_isolation=lambda:{}
        fixture.verify_client=lambda pin:None
        fixture.sha256=lambda path:'known'
        root=Path(sys.argv[2])
        manifest=root/'manifest.json'
        manifest.write_text(json.dumps({'schema_version':1,
            'clients':{'opencode':{'executable':'/never-executed/opencode'}},
            'node':{'directory':'/never-executed/node','version':NODE_VERSION,'sha256':'known'}}))
        previous=signal.getsignal(signal.SIGTERM)
        original_copy=run_native.retain_private_evidence
        def retain(directory,destination):
            if sys.argv[3]=='copy-error' and destination.name=='native-workspace.private':
                raise OSError('PRIVATE_COPY_ERROR')
            return original_copy(directory,destination)
        run_native.retain_private_evidence=retain
        def controller(argv,*,environment,cwd):
            selected=Path(environment['TASK013_WORKSPACE'])
            (root/'selected-workspace').write_text(str(selected))
            code="""
        import ast,json,os,sys,urllib.request
        from pathlib import Path
        from tests.support.native_isolation import FAILURE_REPORT_LIMIT
        source=Path(sys.argv[1])
        nodes=[n for n in ast.parse(source.read_text()).body
            if isinstance(n,ast.FunctionDef) and n.name in {'write_private','private_opener'}]
        out=Path(os.environ['TASK013_EVIDENCE'])
        report={'forced_tui':False,'forced_server':False,'transition_native_api_attempts':1}
        transcript=bytearray(b'PRIVATE_TUI')
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'))
        write_private()
        Path(os.environ['TASK013_WORKSPACE'],'selected-private').write_text('PRIVATE_CONTEXT')
        config=json.loads(Path(os.environ['OPENCODE_CONFIG']).read_text())
        url=config['providers']['fixture']['settings']['baseURL']+'/chat/completions'
        body={'model':'fixture/test','messages':[{'role':'user','content':'SEND_IDLE'}],'tools':[{}]}
        with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode(),
            headers={'Content-Type':'application/json'})) as response: response.read()
        """
            # Isolated controller has the same capture/TERM cleanup boundary;
            # only the official Native executable is replaced by owned Python.
            code='import sys;sys.path.insert(0,'+repr(str(run_native.ROOT))+')\\n'+code
            def held():
                path=Path(environment['TASK013_EVIDENCE'])/'provider-held'
                while not path.exists(): time.sleep(.01)
                print('HELD',flush=True)
            threading.Thread(target=held,daemon=True).start()
            owned=Processes(SimpleNamespace(work=cwd,environment=environment))
            return owned.capture([sys.executable,'-I','-c',code,
                str(fixture.SUPPORT/'send_controller.py')])
        fixture.run_audited_client=controller
        def exercise(arguments):
            base=Path(arguments[arguments.index('--basetemp')+1])
            (root/'selected-basetemp').write_text(str(base))
            case=base/'test-case';case.mkdir()
            request=SimpleNamespace(config=SimpleNamespace(getoption=lambda key,default=None:{
                '--native-manifest':manifest,'--native-client':'opencode'}.get(key,default)),
                getfixturevalue=lambda name:case)
            fixture._exercise(request,pytest.MonkeyPatch(),'send')
        pytest.main=exercise
        result=run_native.main(['--inside','--client','opencode','--suite','acceptance',
            '--manifest',str(manifest),'--report',str(root/'report.json')])
        (root/'status.json').write_text(json.dumps({'exit':result,
            'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(result)
    ''')
    owned = Processes(workspace)
    child = owned.spawn(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            program,
            str(run_native.ROOT),
            str(workspace.root),
            "copy-error" if copy_error else "copy-success",
        ]
    )
    try:
        while child.stdout.readline() != b"HELD\n":
            assert child.poll() is None, child.stderr.read().decode()
        selected = Path((workspace.root / "selected-workspace").read_text())
        base = Path((workspace.root / "selected-basetemp").read_text())
        owned.close()  # Same TERM→one second→KILL boundary as the real watchdog.
        assert child.returncode == 143
        assert json.loads((workspace.root / "status.json").read_text()) == {
            "exit": 143,
            "restored": True,
        }
        assert not selected.exists() and not base.exists()
        archive = workspace.root / "report.private/test-case/opencode-evidence"
        if copy_error:
            assert not (archive / "native-workspace.private").exists()
        else:
            assert (
                archive / "native-workspace.private/selected-private"
            ).read_text() == "PRIVATE_CONTEXT"
        state = json.loads((archive / "controller.json").read_text())
        assert state["transition_native_api_attempts"] == 1 and "result" not in state
        assert (archive / "tui.bin").read_bytes() == b"PRIVATE_TUI"
        assert (archive / "controller.json").stat().st_mode & 0o777 == 0o600
        assert "PRIVATE" not in (workspace.root / "report.json").read_text()
    finally:
        owned.close()
