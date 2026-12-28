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


@pytest.mark.parametrize(
    "outcome,copy_error",
    [("success", False), ("failed", False), ("interrupt", False), ("interrupt", True)],
)
def test_antigravity_same_report_is_copied_before_temporary_cleanup(
    tmp_path, monkeypatch, outcome, copy_error
):
    import subprocess
    import sys
    from types import SimpleNamespace

    from tests.native.antigravity import capsule, controller

    monkeypatch.setattr(
        capsule,
        "sys",
        SimpleNamespace(platform="darwin", executable=sys.executable, exc_info=sys.exc_info),
    )
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: "arm64"))
    monkeypatch.setattr(capsule, "current_runtime", lambda: {"controlled": "unchanged"})
    monkeypatch.setattr(capsule, "verify_client", lambda _: None)
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)
    monkeypatch.setattr(capsule, "verify_isolation", lambda: {})
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {"schema_version": 1, "clients": {"antigravity": {"executable": sys.executable}}}
        )
    )
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda key, default=None: manifest if key == "--native-manifest" else None
        )
    )
    selected, copies = [], []
    primary = run_native.NativeInterrupted(15)

    def exercise(argv, **kwargs):
        root = Path(argv[4])
        selected.append(root)
        (root / "evidence").mkdir(parents=True)
        controller.write_report(
            root,
            {
                "stage": "busy-from",
                "result": "passed" if outcome == "success" else "failed",
                "error_type": "OSError",
            },
        )
        if outcome == "interrupt":
            raise primary
        return subprocess.CompletedProcess(argv, int(outcome == "failed"), b"", b"")

    actual = capsule.shutil.copytree

    def copy(source, destination):
        copies.append(Path(source))
        assert Path(source).is_dir()
        assert json.loads((Path(source) / "controller.json").read_bytes())["stage"] == "busy-from"
        if copy_error:
            raise OSError("PRIVATE_OBSERVER")
        return actual(source, destination)

    monkeypatch.setattr(capsule, "run_audited_client", exercise)
    monkeypatch.setattr(capsule, "shutil", SimpleNamespace(copytree=copy))
    out = tmp_path / "antigravity-evidence"
    if outcome == "interrupt":
        with pytest.raises(run_native.NativeInterrupted) as caught:
            capsule.exercise(request, out, checkpoint_only=True)
        assert caught.value is primary
    else:
        result = capsule.exercise(request, out, checkpoint_only=True)
        assert result["result"] == ("passed" if outcome == "success" else "failed")
    assert len(copies) == 1 and not selected[0].exists()
    if not copy_error:
        retained = out / "observations/controller.json"
        assert retained.stat().st_mode & 0o777 == 0o600
        assert json.loads(retained.read_bytes())["stage"] == "busy-from"


def test_antigravity_report_bound_preserves_last_observation_on_error(tmp_path):
    from tests.native.antigravity.controller import write_report

    root = tmp_path / "native"
    (root / "evidence").mkdir(parents=True)
    write_report(root, {"stage": "busy-from"})
    path = root / "evidence/controller.json"
    before = path.read_bytes()
    with pytest.raises(ValueError, match="existing bound"):
        write_report(root, {"stage": "X" * (2 * 1024**2)})
    assert path.read_bytes() == before and path.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("copy_error", [False, True])
@pytest.mark.parametrize("boundary", ["configure", "cleanup"])
def test_antigravity_owned_term_preserves_stage_through_nested_capture_and_archive(
    workspace, copy_error, boundary
):
    import sys
    import textwrap

    from tests.support.workspace import Processes

    program = textwrap.dedent('''
        import json, os, signal, sys, threading, time
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        import pytest
        from scripts import run_native
        from tests.native.antigravity import capsule
        from tests.support.workspace import Processes
        root=Path(sys.argv[2]);os.chdir(run_native.ROOT)
        # Report policy only; actual host signals/owned processes remain unchanged.
        run_native.sys=SimpleNamespace(**dict(vars(sys),platform='darwin'))
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        capsule.sys=SimpleNamespace(platform='darwin',executable=sys.executable,exc_info=sys.exc_info)
        capsule.platform=SimpleNamespace(machine=lambda:'arm64')
        capsule.current_runtime=lambda:{'controlled':'unchanged'}
        capsule.verify_client=lambda value:None
        capsule.enable_loopback=lambda:None
        capsule.verify_isolation=lambda:{}
        manifest=root/'manifest.json'
        manifest.write_text(json.dumps({'schema_version':1,'clients':{
            'antigravity':{'executable':sys.executable}},'node':{}}))
        actualcopy=capsule.shutil.copytree
        def copy(source,destination):
            if sys.argv[3]=='copy-error': raise OSError('PRIVATE_OBSERVER')
            return actualcopy(source,destination)
        capsule.shutil=SimpleNamespace(copytree=copy)
        def capture(argv,*,environment,cwd,progress):
            selected=Path(argv[4])
            (root/'selected-native').write_text(str(selected))
            code="""
        import signal,sys
        from contextlib import contextmanager
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        from tests.native.antigravity import controller
        root=Path(sys.argv[2]);boundary=sys.argv[3]
        controller.sys=SimpleNamespace(platform='linux',executable=sys.executable)
        controller.resource.setrlimit=lambda *args:None
        def configure(*args):
            if boundary=='configure':signal.pause()
            raise ValueError('PRIVATE_PRIMARY')
        def release():
            assert boundary=='cleanup'
            signal.pause()
        @contextmanager
        def provider(*args,**kwargs):
            yield SimpleNamespace(server_port=1,release_first=SimpleNamespace(set=release))
        controller.configure=configure
        controller.wire.fixture=provider
        raise SystemExit(controller.main(root,Path(sys.executable),delivery_only=True))
        """
            def ready():
                path=selected/'evidence/controller.json'
                while True:
                    if path.exists():
                        state=json.loads(path.read_bytes())
                        if sys.argv[4]=='configure' or state.get('error_type')=='ValueError':break
                    time.sleep(.01)
                print('HELD',flush=True)
            threading.Thread(target=ready,daemon=True).start()
            owned=Processes(SimpleNamespace(work=cwd,environment=dict(os.environ)))
            return owned.capture([sys.executable,'-I','-c',code,str(run_native.ROOT),str(selected),
                                  sys.argv[4]],
                                 progress=progress)
        capsule.run_audited_client=capture
        capsule_progress=None
        def exercise(arguments):
            global capsule_progress
            base=Path(arguments[arguments.index('--basetemp')+1]);(root/'selected-base').write_text(str(base))
            out=base/'test-case/antigravity-evidence';out.parent.mkdir(parents=True)
            request=SimpleNamespace(config=SimpleNamespace(getoption=lambda key,default=None:{
                '--native-manifest':manifest,'--native-progress-report':root/'report.json'}.get(key,default)))
            try:
                capsule.exercise(request,out,delivery_only=True)
            finally:
                capsule_progress=json.loads((root/'report.json').read_bytes())
        pytest.main=exercise
        previous=signal.getsignal(signal.SIGTERM)
        status=run_native.main(['--inside','--client','antigravity','--suite','acceptance',
            '--manifest',str(manifest),'--report',str(root/'report.json')])
        inner=json.loads((root/'report.json').read_bytes())
        run_native.confinement_command=lambda *args,**kwargs:['controlled-inner-transport']
        class OuterCapture:
            def __init__(self,workspace):pass
            def capture(self,*args,**kwargs):
                (root/'report.json').write_text(json.dumps(inner))
                raise run_native.NativeInterrupted(15)
        run_native.Processes=OuterCapture
        outer=run_native.main(['--client','antigravity','--suite','acceptance',
            '--manifest',str(manifest),'--report',str(root/'report.json')])
        (root/'status.json').write_text(json.dumps({'exit':status,'capsule_progress':capsule_progress,
            'outer_exit':outer,'inner':inner,'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(status)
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
            boundary,
        ]
    )
    try:
        while child.stdout.readline() != b"HELD\n":
            assert child.poll() is None, child.stderr.read().decode()
        selected = Path((workspace.root / "selected-native").read_text())
        base = Path((workspace.root / "selected-base").read_text())
        owned.close()  # The existing TERM→one second→KILL boundary, unchanged.
        assert child.returncode == 143, child.stderr.read().decode()
        status = json.loads((workspace.root / "status.json").read_bytes())
        assert status["exit"] == status["outer_exit"] == 143 and status["restored"] is True
        assert not selected.exists() and not base.exists()
        report = (
            workspace.root
            / "report.private/test-case/antigravity-evidence/observations/controller.json"
        )
        if copy_error:
            assert not report.exists()
        else:
            state = json.loads(report.read_bytes())
            assert state["stage"] == "configure-primary"
            if boundary == "cleanup":
                assert state["result"] == "failed" and state["error_type"] == "ValueError"
            else:
                assert "result" not in state and "error_type" not in state
            assert report.stat().st_mode & 0o777 == 0o600
        capsule_progress = status["capsule_progress"]
        public = json.loads((workspace.root / "report.json").read_text())
        assert capsule_progress["case"] == "antigravity-delivery"
        assert capsule_progress["phase"] == "capture-cleanup-complete"
        for observed in (
            capsule_progress,
            status["inner"]["inner_progress"],
            public["inner_progress"],
        ):
            assert observed["case"] == "antigravity-delivery"
            assert observed["phase"] == "capture-cleanup-complete"
            assert observed["controller"]["stage"] == "configure-primary"
            assert observed["controller"]["root_exit"] == -15
            assert (observed["controller"].get("error_type") == "ValueError") == (
                boundary == "cleanup"
            )
        assert "PRIVATE" not in json.dumps(public)
    finally:
        owned.close()


def test_antigravity_actual_entry_retains_closed_primary_before_cleanup_error(
    tmp_path, monkeypatch
):
    import sys
    from contextlib import contextmanager
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    root = tmp_path / "native"
    path = root / "evidence/controller.json"
    primary = OSError("PRIVATE_PRIMARY_MESSAGE")
    cleanup = RuntimeError("PRIVATE_CLEANUP_MESSAGE")
    monkeypatch.setattr(
        controller, "sys", SimpleNamespace(platform="linux", executable=sys.executable)
    )
    monkeypatch.setattr(controller.resource, "setrlimit", lambda *args: None)

    def configure(*args):
        initial = json.loads(path.read_bytes())
        assert initial["stage"] == "configure-primary" and "error_type" not in initial
        raise primary

    def release():
        retained = json.loads(path.read_bytes())
        assert retained["stage"] == "configure-primary"
        assert retained["result"] == "failed" and retained["error_type"] == "OSError"
        assert "PRIVATE" not in path.read_text()
        raise cleanup

    @contextmanager
    def provider(*args, **kwargs):
        yield SimpleNamespace(server_port=1, release_first=SimpleNamespace(set=release))

    monkeypatch.setattr(controller, "configure", configure)
    monkeypatch.setattr(controller.wire, "fixture", provider)
    with pytest.raises(RuntimeError) as caught:
        controller.main(root, Path(sys.executable), delivery_only=True)
    assert caught.value is cleanup
    assert path.stat().st_mode & 0o777 == 0o600
    assert json.loads(path.read_bytes())["error_type"] == "OSError"


@pytest.mark.parametrize("copy_error", [False, True])
def test_cycle_default_controller_term_keeps_semantic_phase_through_actual_chain(
    workspace, copy_error
):
    """No Native client: actual runner/capsule/provider/capture/default TERM path."""
    import sys
    import textwrap

    from tests.support.workspace import Processes

    program = textwrap.dedent('''
        import json, os, signal, sys, threading, time
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        import pytest
        from scripts import run_native
        from tests.native import test_cross_harness_cycle as capsule
        from tests.support.workspace import Processes
        root=Path(sys.argv[2]);os.chdir(run_native.ROOT)
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        # Only the reporting policy is controlled; kernel signals remain native to this host.
        run_native.sys=SimpleNamespace(**dict(vars(sys),platform='darwin'))
        capsule.sys=SimpleNamespace(platform='darwin',executable=sys.executable,exception=sys.exception)
        capsule.platform=SimpleNamespace(machine=lambda:'arm64')
        capsule.current_runtime=lambda:{'controlled':'unchanged'}
        capsule.verify_client=lambda value:None
        capsule.verify_node=lambda *args:None
        capsule.enable_loopback=lambda:None
        capsule.verify_isolation=lambda:{}
        actual_copy=capsule.shutil.copytree
        def copy(source,destination):
            if sys.argv[3]=='copy-error': raise OSError('PRIVATE_COPY_ERROR')
            return actual_copy(source,destination)
        capsule.shutil=SimpleNamespace(copytree=copy)
        manifest=root/'manifest.json'
        manifest.write_text(json.dumps({'schema_version':1,'clients':{
            name:{'executable':sys.executable,'version':'controlled'}
            for name in capsule.CLIENT_NAMES},'node':{'version':'22.19.0'}}))
        def capture(argv,*,environment,cwd):
            selected=Path(argv[7]).parent
            evidence=Path(argv[8])
            (root/'selected-native').write_text(str(selected))
            code="""
        import signal,sys
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        from tests.native import cycle_controller as controller
        actual=controller.Cycle
        class HeldCycle(actual):
            def __init__(self,root,out,manifest,server):
                root.mkdir(parents=True,exist_ok=True)
                self.out,self.server=out,server
                self.target=SimpleNamespace(path=root/'agent.json')
                self.env={};self.view=None
                self.report={'result':'incomplete','phases':[],
                             'private':'PRIVATE_CYCLE_CONTEXT'}
            def run(self):
                self.progress('completion-wait')
                signal.pause()
        controller.Cycle=HeldCycle
        controller.git_harness=SimpleNamespace(__file__='/fixture/site-packages/git_harness/__init__.py')
        controller.sys=SimpleNamespace(platform='darwin',argv=['controller',*sys.argv[2:]])
        controller.platform=SimpleNamespace(machine=lambda:'arm64')
        controller.main()
        """
            def ready():
                while not (evidence/'controller.json').exists(): time.sleep(.01)
                print('HELD',flush=True)
            threading.Thread(target=ready,daemon=True).start()
            owned=Processes(SimpleNamespace(work=cwd,environment=dict(os.environ)))
            return owned.capture([sys.executable,'-I','-c',code,str(run_native.ROOT),
                                  argv[7],argv[8],str(manifest)])
        capsule.run_audited_client=capture
        def exercise(arguments):
            base=Path(arguments[arguments.index('--basetemp')+1])
            (root/'selected-base').write_text(str(base))
            output=base/'test-case';output.mkdir(parents=True)
            request=SimpleNamespace(config=SimpleNamespace(
                option=SimpleNamespace(native_progress_report=root/'report.json'),
                getoption=lambda key,default=None:{'--native-manifest':manifest}.get(key,default)))
            capsule.exercise(request,output)
        pytest.main=exercise
        previous=signal.getsignal(signal.SIGTERM)
        status=run_native.main(['--inside','--client','codex','--suite','cycle',
            '--manifest',str(manifest),'--report',str(root/'report.json')])
        (root/'status.json').write_text(json.dumps({'exit':status,
            'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(status)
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
        selected = Path((workspace.root / "selected-native").read_text())
        base = Path((workspace.root / "selected-base").read_text())
        owned.close()  # Existing TERM→one second→KILL, no new handler or grace.
        assert child.returncode == 143, child.stderr.read().decode()
        assert json.loads((workspace.root / "status.json").read_bytes()) == {
            "exit": 143,
            "restored": True,
        }
        assert not selected.exists() and not base.exists()
        archive = workspace.root / "report.private/test-case"
        retained = archive / "cycle-evidence/observations/controller.json"
        public = (workspace.root / "report.json").read_text()
        assert "PRIVATE_CYCLE_CONTEXT" not in public and "PRIVATE_COPY_ERROR" not in public
        if copy_error:
            assert not retained.exists()
            assert json.loads(public).get("inner_progress", {}).get("phase") == "workspace-teardown"
        else:
            state = json.loads(retained.read_bytes())
            assert state["stage"] == "completion-wait" and state["result"] == "incomplete"
            assert retained.stat().st_mode & 0o777 == 0o600
            projected = json.loads((archive / "native-failure.json").read_bytes())
            assert projected["stage"] == "completion-wait"
            assert json.loads(public).get("inner_progress", {}).get("phase") == "completion-wait"
    finally:
        owned.close()


@pytest.mark.parametrize("case", ["native-mcp-tmux", "mcp-owned-windows"])
def test_later_cycle_wrapper_term_replaces_completed_prior_case(workspace, case):
    """Actual runner and selected wrapper; controlled Python/SDK boundary, no Native."""
    import sys
    import textwrap

    from tests.support.workspace import Processes

    program = textwrap.dedent('''
        import json, os, signal, sys, threading, time
        from contextlib import contextmanager
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        import pytest
        from scripts import run_native
        from tests.support.workspace import Processes, Workspace
        root=Path(sys.argv[2]);case=sys.argv[3];os.chdir(run_native.ROOT)
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        manifest=root/'manifest.json'
        manifest.write_text(json.dumps({'schema_version':1,'clients':{
            name:{'executable':sys.executable,'version':'controlled'}
            for name in ('claude','codex','opencode','pi','antigravity')},
            'node':{'version':'22.19.0'}}))
        report=root/'report.json'
        def exercise(arguments):
            base=Path(arguments[arguments.index('--basetemp')+1])
            (root/'selected-base').write_text(str(base))
            output=base/'test-case';output.mkdir(parents=True)
            request=SimpleNamespace(
                node=SimpleNamespace(name='test_explicit_run_owns_new_windows_and_continues_after_mcp_eof'),
                config=SimpleNamespace(option=SimpleNamespace(native_progress_report=report),
                    getoption=lambda key,default=None:{'--native-manifest':manifest,
                        '--native-progress-report':report}.get(key,default)))
            # The prior suite node has completed. A later node must replace it.
            run_native.write_incomplete_report(report,'shared-cycle','workspace-teardown')
            if case=='native-mcp-tmux':
                from tests.native import test_mcp_switch as capsule
                capsule.sys=SimpleNamespace(**dict(vars(sys),platform='darwin'))
                capsule.platform=SimpleNamespace(machine=lambda:'arm64')
                capsule.verify_client=lambda value:None
                capsule.verify_node=lambda *args:None
                capsule.current_runtime=lambda:{'controlled':'unchanged'}
                capsule.verify_isolation=lambda:{}
                def capture(argv,*,environment,cwd):
                    evidence=Path(argv[8]);selected=evidence.parent
                    (root/'selected-private').write_text(str(selected))
                    code="""
        import signal,sys
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        from tests.native import mcp_switch as controller
        from tests.native.cycle_controller import Cycle
        class HeldSwitch:
            def __init__(self,root,out,manifest,server):
                self.out=out
                self.report={'result':'incomplete','phases':[],
                    'stage':'registration-wait','private':'PRIVATE_CYCLE_BODY'}
                self.pane=SimpleNamespace(dispose=lambda:None)
            capture_report=Cycle.capture_report
            def run(self):
                self.capture_report()
                signal.pause()
        controller.Switch=HeldSwitch
        controller.sys=SimpleNamespace(argv=['controller',*sys.argv[2:]])
        controller.main()
        """
                    def ready():
                        while not (evidence/'controller.json').exists(): time.sleep(.01)
                        print('HELD',flush=True)
                    threading.Thread(target=ready,daemon=True).start()
                    owned=Processes(SimpleNamespace(work=cwd,environment=dict(os.environ)))
                    return owned.capture([sys.executable,'-I','-c',code,str(run_native.ROOT),
                        argv[7],argv[8],str(manifest)])
                capsule.run_audited_client=capture
                capsule.test_generated_mcp_and_native_tmux_survive_managed_switch(request,output)
            else:
                from tests.integration import test_mcp_stdio as capsule
                import shutil
                # Body transport is controlled below; this unused prerequisite
                # is modeled without looking up or executing a host renderer.
                shutil.which=lambda name,**kwargs:'/controlled/tmux' if name=='tmux' else None
                workspace=Workspace(output)
                owned=Processes(workspace)
                fixture=contextmanager(capsule.context.__wrapped__)
                def held(coroutine):
                    coroutine.close()
                    print('HELD',flush=True)
                    signal.pause()
                capsule.asyncio.run=held
                try:
                    with fixture(workspace,owned,request) as context:
                        capsule.test_explicit_run_owns_new_windows_and_continues_after_mcp_eof(
                            context,request)
                finally:
                    owned.close()
        pytest.main=exercise
        previous=signal.getsignal(signal.SIGTERM)
        status=run_native.main(['--inside','--client','codex','--suite','cycle',
            '--manifest',str(manifest),'--report',str(report)])
        (root/'status.json').write_text(json.dumps({'exit':status,
            'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(status)
    ''')
    owned = Processes(workspace)
    child = owned.spawn(
        [sys.executable, "-I", "-B", "-c", program, str(run_native.ROOT), str(workspace.root), case]
    )
    try:
        while child.stdout.readline() != b"HELD\n":
            assert child.poll() is None, child.stderr.read().decode()
        base = Path((workspace.root / "selected-base").read_text())
        before = json.loads((workspace.root / "report.json").read_bytes())
        owned.close()  # Existing TERM→one second→KILL and actual host reporting policy.
        assert child.returncode == 143, child.stderr.read().decode()
        assert json.loads((workspace.root / "status.json").read_bytes()) == {
            "exit": 143,
            "restored": True,
        }
        assert not base.exists()
        archive = workspace.root / "report.private/test-case"
        failure = json.loads((archive / "native-failure.json").read_bytes())
        assert failure["case"] == case and failure["error_type"] == "NativeInterrupted"
        if case == "native-mcp-tmux":
            selected = Path((workspace.root / "selected-private").read_text())
            assert not selected.exists()
            private = archive / "mcp-switch-evidence/observations/controller.json"
            assert json.loads(private.read_bytes())["private"] == "PRIVATE_CYCLE_BODY"
            assert private.stat().st_mode & 0o777 == 0o600
        public = json.loads((workspace.root / "report.json").read_bytes())
        current = public["inner_progress"] if sys.platform == "darwin" else public
        assert before["case"] == current["case"] == case
        assert before["phase"] == "controller-wait"
        assert current["phase"] == "workspace-teardown"
        assert current["controller"]["error_type"] == "NativeInterrupted"
        assert "PRIVATE" not in (workspace.root / "report.json").read_text()
    finally:
        owned.close()


def test_owned_window_wrapper_keeps_body_primary_through_cleanup_and_observer_error(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from tests.integration import test_mcp_stdio as capsule
    from tests.support import native_isolation

    root = tmp_path / "control"
    root.mkdir()
    original = RuntimeError("PRIVATE_ORIGINAL")
    cause = ValueError("PRIVATE_CAUSE")
    original.__cause__ = cause
    params = SimpleNamespace(env={}, cwd=str(tmp_path))
    progress = tmp_path / "public.json"
    request = SimpleNamespace(config=SimpleNamespace(getoption=lambda *args, **kwargs: progress))

    def failed_body(coroutine):
        coroutine.close()
        raise original

    import fcntl

    def failed_cleanup(gate, operation):
        if operation == fcntl.LOCK_UN:
            raise OSError("PRIVATE_CLEANUP")

    def failed_observer(*args, **kwargs):
        raise OSError("PRIVATE_OBSERVER")

    import shutil

    # No renderer is used: the body is replaced before its first action.
    monkeypatch.setattr(
        shutil, "which", lambda name, **kwargs: "/controlled/tmux" if name == "tmux" else None
    )
    monkeypatch.setattr(capsule.asyncio, "run", failed_body)
    monkeypatch.setattr(fcntl, "flock", failed_cleanup)
    monkeypatch.setattr(native_isolation, "record_failure", failed_observer)
    with pytest.raises(RuntimeError) as caught:
        capsule.test_explicit_run_owns_new_windows_and_continues_after_mcp_eof(
            (params, None, root), request
        )
    assert caught.value is original and caught.value.__cause__ is cause
    assert "PRIVATE" not in progress.read_text()


def _imported_complete_timeout_note(root):
    """Closed facts from this owned control's existing files, before its cleanup."""
    import os
    import stat

    facts = {}

    def read(name, path, limit=16384):
        try:
            descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(descriptor, "rb") as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode) or before.st_uid != os.geteuid():
                    facts[name] = "unsafe"
                    return None
                if before.st_size > limit:
                    facts[name] = "overbound"
                    return None
                raw = stream.read(limit + 1)
                after = os.fstat(stream.fileno())
            if len(raw) > limit:
                facts[name] = "overbound"
            elif (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev,
                after.st_ino,
                after.st_size,
                after.st_mtime_ns,
            ):
                facts[name] = "changed"
            else:
                facts[name] = "read"
                return raw
        except FileNotFoundError:
            facts[name] = "missing"
        except OSError:
            facts[name] = "read-error"
        return None

    def document(name, path, limit=16384):
        raw = read(name, path, limit)
        if raw is not None:
            try:
                return json.loads(raw)
            except (ValueError, UnicodeError, RecursionError):
                facts[name] = "malformed"
        return None

    raw_base = read("selected_base", root / "selected-base")
    base = None
    if raw_base is not None:
        try:
            candidate = Path(raw_base.decode())
            if (
                "\0" not in str(candidate)
                and candidate.is_relative_to(root / "tmpdir")
                and candidate.resolve().is_relative_to((root / "tmpdir").resolve())
            ):
                base = candidate
            else:
                facts["selected_base"] = "unsafe"
        except (UnicodeError, ValueError, OSError):
            facts["selected_base"] = "malformed"
    read("selected_native", root / "selected-native")  # Never dereference this external path.
    controller = document("controller_status", root / "controller-status.json")
    facts["controller_exit_one"] = (
        controller[0] == 1
        if type(controller) is list and len(controller) == 1 and type(controller[0]) is int
        else None
    )
    outer = document("outer_status", root / "status.json")
    facts["outer_exit_one"] = (
        outer["exit"] == 1 if type(outer) is dict and type(outer.get("exit")) is int else None
    )
    facts["controller_report"] = "unavailable"
    if base is not None:
        state = document(
            "controller_report",
            base / "test-case/claude-import-evidence/owned-controller.json",
            2 * 1024 * 1024,
        )
        facts["controller_cleanup_started"] = (
            state.get("cleanup_started") is True if type(state) is dict else None
        )
        facts["controller_value_error"] = (
            state.get("error_type") == "ValueError" if type(state) is dict else None
        )
    archive = document(
        "archive_report",
        root / "report.private/test-case/claude-import-evidence/owned-controller.json",
        2 * 1024 * 1024,
    )
    facts["archived_value_error"] = (
        archive.get("error_type") == "ValueError" if type(archive) is dict else None
    )
    return "imported_complete_timeout: " + json.dumps(facts, sort_keys=True)


@pytest.mark.parametrize(
    "boundary,copy_error",
    [("prepare", False), ("cleanup", False), ("complete", False), ("cleanup", True)],
)
def test_imported_claude_actual_scenario_report_reaches_runner_boundary(
    workspace, boundary, copy_error
):
    """Actual ImportedScenario/wrapper; only Native prepare/metadata entry is controlled."""
    import contextlib
    import subprocess
    import sys
    import textwrap

    from tests.support.workspace import Processes

    program = textwrap.dedent('''
        import json,os,signal,socket,sys,threading,time
        from contextlib import contextmanager
        from pathlib import Path
        from types import SimpleNamespace
        sys.path.insert(0,sys.argv[1])
        import pytest
        from scripts import run_native
        from tests.native import test_claude
        from tests.native.claude import import_capsule as capsule
        from tests.support import native_isolation
        from tests.support.workspace import Processes
        root=Path(sys.argv[2]);mode=sys.argv[3];os.chdir(run_native.ROOT)
        if sys.argv[4]=='copy-error':
            def unavailable(*args):raise OSError('PRIVATE_COPY_ERROR')
            run_native.retain_private_evidence=unavailable
        run_native.sys=SimpleNamespace(**dict(vars(sys),platform='darwin'))
        run_native.enable_loopback=lambda:None
        run_native.verify_isolation=lambda:{}
        native_isolation.enable_loopback=lambda:None
        native_isolation.verify_isolation=lambda:{}
        capsule.sys=SimpleNamespace(**dict(vars(sys),platform='darwin'))
        capsule.platform=SimpleNamespace(machine=lambda:'arm64')
        capsule.verify_client=lambda record:None
        capsule.verify_node=lambda *args:None
        # Numeric private HTTP servers need no host name resolution in this control.
        control_name=socket.getfqdn
        socket.getfqdn=lambda name='':name if name=='127.0.0.1' else control_name(name)
        @contextmanager
        def startup(*args,**kwargs):
            yield
        capsule.startup=startup
        manifest=root/'manifest.json'
        manifest.write_text(json.dumps({'schema_version':1,'clients':{'claude':{
            'executable':sys.executable,'version':'controlled','sha256':'0'*64,'lock_sha256':'0'*64}},
            'node':{'version':'22.19.0','directory':str(root),
                    'sha256':'0'*64,'archive_sha256':'0'*64}}))
        actual_audited=native_isolation.run_audited_client
        def audited(argv,*,environment,cwd,progress=None):
            output=Path(argv[-1]);selected=Path(cwd).parent
            (root/'selected-native').write_text(str(selected))
            code="""
        import json,os,signal,sys
        from pathlib import Path
        sys.path.insert(0,sys.argv[1])
        from tests.native.claude import import_controller as controller
        mode=sys.argv[3];output=Path(sys.argv[2])
        sys.argv=['import_controller.py',str(output)]
        def held(caller):
            (output/'owned-probe-stages.jsonl').write_text(json.dumps({'stage':mode,'caller':caller}))
            while True: signal.pause()
        def prepare(*args):
            if mode=='prepare':held('prepare_native_project')
            raise ValueError('PRIVATE_FIXED_PRIMARY')
        controller.base.prepare_native_project=prepare
        original=controller.base.Scenario.capture_metadata
        def metadata(self,*args,**kwargs):
            caller=sys._getframe(1).f_code.co_name
            if mode=='cleanup' and caller=='cleanup':held(caller)
            return original(self,*args,**kwargs)
        controller.base.Scenario.capture_metadata=metadata
        raise SystemExit(controller.main())
        """
            if mode!='complete':
                def ready():
                    while not (output/'owned-probe-stages.jsonl').exists():time.sleep(.01)
                    print('HELD',flush=True)
                threading.Thread(target=ready,daemon=True).start()
            children=[];spawn=Processes.spawn
            def observe_spawn(self,*args,**kwargs):
                child=spawn(self,*args,**kwargs);children.append(child);return child
            Processes.spawn=observe_spawn
            try:
                return actual_audited([sys.executable,'-I','-B','-c',code,
                                       str(run_native.ROOT),str(output),mode],
                                      environment=environment,cwd=cwd,progress=progress)
            finally:
                Processes.spawn=spawn
                (root/'controller-status.json').write_text(json.dumps(
                    [child.returncode for child in children]))
        native_isolation.run_audited_client=audited
        def exercise(arguments):
            import xml.etree.ElementTree as ET
            base=Path(arguments[arguments.index('--basetemp')+1])
            (root/'selected-base').write_text(str(base))
            output=base/'test-case';output.mkdir()
            request=SimpleNamespace(config=SimpleNamespace(
                getoption=lambda key,default=None:{'--native-manifest':manifest,
                    '--native-client':'claude','--native-progress-report':root/'report.json'}.get(key,default)))
            run_native.write_incomplete_report(root/'report.json','claude-imported','call')
            try:
                test_claude.test_imported_core_context(request,pytest.MonkeyPatch(),output)
            except AssertionError:
                junit=Path(arguments[arguments.index('--junitxml')+1])
                suite=ET.Element('testsuite');case=ET.SubElement(suite,'testcase',name='controlled-import')
                ET.SubElement(case,'failure',type='AssertionError').text='strict failure retained'
                ET.ElementTree(suite).write(junit)
                return 1
            raise AssertionError('controlled Native preparation failure became a pass')
        pytest.main=exercise
        previous=signal.getsignal(signal.SIGTERM)
        code=run_native.main(['--inside','--client','claude','--suite','acceptance',
            '--manifest',str(manifest),'--report',str(root/'report.json')])
        (root/'status.json').write_text(json.dumps({'exit':code,
            'restored':signal.getsignal(signal.SIGTERM)==previous}))
        raise SystemExit(code)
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
            boundary,
            "copy-error" if copy_error else "copy-valid",
        ]
    )
    try:
        if boundary == "complete":
            try:
                stdout, stderr = child.communicate(timeout=30)
            except subprocess.TimeoutExpired as error:
                # Optional evidence cannot replace this known primary or skip cleanup.
                with contextlib.suppress(BaseException):
                    error.add_note(_imported_complete_timeout_note(workspace.root))
                raise
            assert child.returncode == 1, stderr.decode()
        else:
            while child.stdout.readline() != b"HELD\n":
                assert child.poll() is None, child.stderr.read().decode()
            owned.close()  # Unchanged actual TERM/one-second/KILL route.
            assert child.returncode == 143, child.stderr.read().decode()
        assert json.loads((workspace.root / "controller-status.json").read_text()) == [
            1 if boundary == "complete" else -15
        ]
        assert json.loads((workspace.root / "status.json").read_text()) == {
            "exit": 1 if boundary == "complete" else 143,
            "restored": True,
        }
        selected = Path((workspace.root / "selected-native").read_text())
        base = Path((workspace.root / "selected-base").read_text())
        assert not selected.parent.exists() and not base.exists()
        archive = workspace.root / "report.private/test-case/claude-import-evidence"
        public = json.loads((workspace.root / "report.json").read_text())
        state = archive / "owned-controller.json"
        if boundary == "complete":
            assert public["tests"] == public["failures"] == public["exit"] == 1
            retained = json.loads(state.read_text())
            assert retained["error_type"] == "ValueError"
            assert retained["error"] == "ValueError('PRIVATE_FIXED_PRIMARY')"
        elif copy_error:
            assert not archive.exists()
            assert public["inner_progress"]["controller"]["stage"] == "native preparation"
            assert public["inner_progress"]["controller"]["error_type"] == "ValueError"
            assert public["exit"] == 143 and public["error_type"] == "NativeInterrupted"
        else:
            retained = json.loads(state.read_text())
            assert state.stat().st_mode & 0o777 == 0o600
            assert retained["stage"] == "native preparation"
            assert retained.get("cleanup_started", False) == (boundary == "cleanup")
            if boundary == "cleanup":
                assert retained["error_type"] == "ValueError"
                assert retained["error"] == "ValueError('PRIVATE_FIXED_PRIMARY')"
            else:
                assert "error_type" not in retained
            observed = public["inner_progress"]
            assert observed["case"] == "claude-imported" and observed["phase"] == "call"
            assert observed["controller"]["stage"] == "native preparation"
            assert (observed["controller"].get("error_type") == "ValueError") == (
                boundary == "cleanup"
            )
            witness = json.loads((archive / "owned-probe-stages.jsonl").read_text())
            assert witness == {
                "stage": boundary,
                "caller": "cleanup" if boundary == "cleanup" else "prepare_native_project",
            }
            assert public["exit"] == 143
            assert public["error_type"] == "NativeInterrupted"
        assert "PRIVATE_FIXED_PRIMARY" not in json.dumps(public)
    finally:
        owned.close()


@pytest.mark.parametrize(
    "boundary,fault",
    [
        ("entry", None),
        ("hash-complete", None),
        ("proxy-name", None),
        ("provider-entry", None),
        ("audited-entry", None),
        ("controller-complete", None),
        ("provider-teardown", None),
        ("entry", "timeout"),
        ("controller-complete", "timeout"),
        ("provider-teardown", "timeout"),
        ("provider-teardown", "observer-interrupt"),
    ],
)
def test_imported_complete_control_wait_spans_actual_ordered_boundaries(
    workspace, monkeypatch, boundary, fault
):
    """Observe the existing complete consumer while its real outer child is gated."""
    import contextlib
    import os
    import subprocess

    from tests.support.workspace import Processes

    spawn = Processes.spawn
    observed = []
    descriptors = []
    children = []
    primary = subprocess.TimeoutExpired("controlled owned program", 30)
    cause = ValueError("PRIVATE_CAUSE")
    primary.__cause__ = cause
    if fault == "observer-interrupt":

        def unavailable(_root):
            raise KeyboardInterrupt("PRIVATE_OBSERVER")

        monkeypatch.setitem(globals(), "_imported_complete_timeout_note", unavailable)

    def controlled_spawn(self, argv, **kwargs):
        arguments = list(argv)
        program_index = arguments.index("-c") + 1
        program = arguments[program_index]
        assert "actual_audited=native_isolation.run_audited_client" in program
        resolver_check = """
        native_lookup=socket.gethostbyaddr
        def checked_lookup(name):
            assert name!='127.0.0.1','synthetic private server attempted name resolution'
            return native_lookup(name)
        socket.gethostbyaddr=checked_lookup
        saved_name=control_name
        control_name=lambda name:'controlled-delegate'
        assert socket.getfqdn('127.0.0.1')=='127.0.0.1'
        assert socket.getfqdn('fixed.invalid')=='controlled-delegate'
        control_name=saved_name
        """
        import textwrap

        anchor = "previous=signal.getsignal(signal.SIGTERM)"
        program = program.replace(anchor, textwrap.dedent(resolver_check) + anchor)
        ready_read, ready_write = os.pipe()
        release_read, release_write = os.pipe()
        descriptors.extend((ready_read, ready_write, release_read, release_write))
        gate = f"os.write({ready_write},b'R');os.read({release_read},1)"
        if boundary in {"entry", "hash-complete", "proxy-name", "provider-entry"}:
            anchor = "previous=signal.getsignal(signal.SIGTERM)"
            if boundary == "entry":
                installed = gate
            elif boundary == "hash-complete":
                installed = (
                    "def verified(record):\n    " + gate + "\ncapsule.verify_client=verified"
                )
            elif boundary == "proxy-name":
                installed = (
                    "import socket\nactual_name=socket.getfqdn\nname_seen=False\n"
                    "def named(host):\n    global name_seen\n"
                    "    if not name_seen:\n        assert host=='127.0.0.1'\n"
                    "        name_seen=True\n        " + gate + "\n"
                    "    return actual_name(host)\nsocket.getfqdn=named"
                )
            else:
                installed = (
                    "from tests.support import offline_provider as provider_module\n"
                    "actual_provider=provider_module.offline_provider\n"
                    "@contextmanager\ndef provider(*args,**kwargs):\n    " + gate + "\n"
                    "    with actual_provider(*args,**kwargs) as current: yield current\n"
                    "provider_module.offline_provider=provider"
                )
            replacement = installed + "\n" + anchor
        elif boundary == "audited-entry":
            anchor = "output=Path(argv[-1]);selected=Path(cwd).parent"
            replacement = gate + "\n    " + anchor
        elif boundary == "controller-complete":
            anchor = "[child.returncode for child in children]))"
            replacement = anchor + "\n        " + gate
        else:
            anchor = "def startup(*args,**kwargs):\n    yield"
            replacement = (
                "def startup(*args,**kwargs):\n    try:\n        yield\n    finally:\n        "
                + gate
            )
        assert program.count(anchor) == 1
        arguments[program_index] = program.replace(anchor, replacement)
        child = spawn(self, arguments, pass_fds=(ready_write, release_read), **kwargs)
        children.append(child)
        os.close(ready_write)
        os.close(release_read)
        descriptors.remove(ready_write)
        descriptors.remove(release_read)
        communicate = child.communicate
        sampled = False

        def observe(*args, **kwargs):
            nonlocal sampled
            if sampled:
                return communicate(*args, **kwargs)
            sampled = True
            assert kwargs == {"timeout": 30} and not args
            try:
                assert os.read(ready_read, 1) == b"R"
                root = workspace.root
                status = root / "controller-status.json"
                snapshot = {
                    "root_running": child.poll() is None,
                    "base_selected": (root / "selected-base").exists(),
                    "native_selected": (root / "selected-native").exists(),
                    "controller_complete": status.exists()
                    and json.loads(status.read_bytes()) == [1],
                    "outer_complete": (root / "status.json").exists(),
                    "archived": (root / "report.private").exists(),
                }
                observed.append(snapshot)
                if boundary in {"hash-complete", "proxy-name", "provider-entry", "audited-entry"}:
                    note = _imported_complete_timeout_note(root)
                    facts = json.loads(note.partition(": ")[2])
                    assert facts["selected_base"] == "read"
                    for key in (
                        "selected_native",
                        "controller_status",
                        "controller_report",
                        "outer_status",
                        "archive_report",
                    ):
                        assert facts[key] == "missing"
                if fault:
                    # Model expiry at the supplied bound without a30-second sleep.
                    assert child.poll() is None and kwargs["timeout"] == primary.timeout
                    raise primary
                # A held root is not complete even if its actual controller is.
                with pytest.raises(subprocess.TimeoutExpired):
                    communicate(timeout=0)
            finally:
                if not fault:
                    os.write(release_write, b"x")
            return communicate(*args, **kwargs)

        child.communicate = observe
        return child

    monkeypatch.setattr(Processes, "spawn", controlled_spawn)
    try:
        if fault:
            with pytest.raises(subprocess.TimeoutExpired) as caught:
                test_imported_claude_actual_scenario_report_reaches_runner_boundary(
                    workspace, "complete", False
                )
            assert caught.value is primary and caught.value.__cause__ is cause
            if fault == "observer-interrupt":
                assert not getattr(primary, "__notes__", [])
            else:
                assert len(primary.__notes__) == 1
                note = primary.__notes__[0]
                assert note.startswith("imported_complete_timeout: ")
                facts = json.loads(note.partition(": ")[2])
                assert facts["controller_status"] == ("missing" if boundary == "entry" else "read")
                assert facts["controller_exit_one"] is (None if boundary == "entry" else True)
                assert facts["outer_status"] == facts["archive_report"] == "missing"
                assert str(workspace.root) not in note and "PRIVATE" not in note
        else:
            test_imported_claude_actual_scenario_report_reaches_runner_boundary(
                workspace, "complete", False
            )
        assert children and all(child.poll() is not None for child in children)
    finally:
        for descriptor in descriptors:
            with contextlib.suppress(OSError):
                os.close(descriptor)
    assert observed == [
        {
            "root_running": True,
            "base_selected": boundary != "entry",
            "native_selected": boundary in {"controller-complete", "provider-teardown"},
            "controller_complete": boundary in {"controller-complete", "provider-teardown"},
            "outer_complete": False,
            "archived": False,
        }
    ]


@pytest.mark.parametrize(
    "change", ["missing", "symlink", "foreign-base", "malformed", "overbound", "fifo", "private"]
)
def test_imported_timeout_note_is_bounded_closed_and_data_only(workspace, change):
    import os

    root = workspace.root
    if change == "symlink":
        source = root / "PRIVATE_MARKER"
        source.write_text("PRIVATE_VALUE")
        (root / "selected-base").symlink_to(source)
    elif change == "foreign-base":
        (root / "selected-base").write_text(str(workspace.work))
    elif change == "malformed":
        (root / "controller-status.json").write_text("PRIVATE_NOT_JSON")
    elif change == "overbound":
        (root / "controller-status.json").write_text(" " * 16385)
    elif change == "fifo":
        os.mkfifo(root / "controller-status.json")
    elif change == "private":
        base = root / "tmpdir/native-tests-controlled"
        evidence = base / "test-case/claude-import-evidence"
        evidence.mkdir(parents=True)
        (root / "selected-base").write_text(str(base))
        (root / "selected-native").write_text("/PRIVATE_EXTERNAL_PATH")
        (root / "controller-status.json").write_text("[1]")
        (root / "status.json").write_text(json.dumps({"exit": 1, "PRIVATE": str(root)}))
        state = {"error_type": "ValueError", "cleanup_started": True, "error": "PRIVATE_BODY"}
        (evidence / "owned-controller.json").write_text(json.dumps(state))
        archive = root / "report.private/test-case/claude-import-evidence"
        archive.mkdir(parents=True)
        (archive / "owned-controller.json").write_text(json.dumps(state))
    note = _imported_complete_timeout_note(root)
    assert "PRIVATE" not in note and str(root) not in note and len(note.encode()) < 16384
    facts = json.loads(note.partition(": ")[2])
    if change in {"symlink", "foreign-base"}:
        assert facts["selected_base"] in {"read-error", "unsafe"}
        assert facts["controller_report"] == "unavailable"
    elif change in {"malformed", "overbound", "fifo"}:
        assert (
            facts["controller_status"]
            == {"malformed": "malformed", "overbound": "overbound", "fifo": "unsafe"}[change]
        )
        assert facts["controller_exit_one"] is None
    elif change == "private":
        assert facts["controller_exit_one"] is facts["outer_exit_one"] is True
        assert facts["controller_value_error"] is facts["archived_value_error"] is True
    else:
        assert facts["controller_status"] == "missing" and facts["controller_exit_one"] is None


@pytest.mark.parametrize(
    "change", ["missing", "symlink", "fifo", "malformed", "overbound", "valid"]
)
def test_antigravity_same_private_snapshot_read_is_bounded_and_nonblocking(tmp_path, change):
    import os

    from tests.native.antigravity.capsule import read_controller_state

    path = tmp_path / "controller.json"
    if change == "symlink":
        foreign = tmp_path / "PRIVATE"
        foreign.write_text('{"stage":"watcher"}')
        path.symlink_to(foreign)
    elif change == "fifo":
        os.mkfifo(path)
    elif change == "malformed":
        path.write_text("PRIVATE_INVALID")
    elif change == "overbound":
        path.write_bytes(b" " * (2 * 1024**2 + 1))
    elif change == "valid":
        path.write_text('{"stage":"watcher","raw":"PRIVATE"}')
    if change == "valid":
        assert read_controller_state(path) == {"stage": "watcher", "raw": "PRIVATE"}
    else:
        with pytest.raises((OSError, ValueError)):
            read_controller_state(path)


@pytest.mark.parametrize("boundary", ["prepare", "cleanup"])
@pytest.mark.parametrize("fault", [None, "missing", "observer"])
def test_imported_state_projects_before_real_capture_close_returns(workspace, boundary, fault):
    """Actual nested capture; only its completed close return is held before unwind."""
    import ast
    import inspect
    import shutil
    import signal
    import sys
    import textwrap

    from tests.support.workspace import Processes

    tree = ast.parse(
        inspect.getsource(test_imported_claude_actual_scenario_report_reaches_runner_boundary)
    )
    assignment = next(
        node
        for node in tree.body[0].body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "program" for t in node.targets)
    )
    program = eval(
        compile(ast.Expression(assignment.value), "<existing imported program>", "eval"),
        {"textwrap": textwrap},
    )
    anchor = "child=spawn(self,*args,**kwargs);children.append(child);return child"
    assert program.count(anchor) == 1
    program = program.replace(
        anchor,
        """child=spawn(self,*args,**kwargs);children.append(child)
        actual_close=self.close
        def held_close():
            actual_close()
            (output/'owned-probe-stages.jsonl').write_text(json.dumps({
                'stage':'actual-close-return-held','native_exit':child.returncode}))
            while True: signal.pause()
        self.close=held_close
        return child""",
    )
    if fault is not None:
        anchor = "children=[];spawn=Processes.spawn"
        before = (
            "(output/'owned-controller.json').unlink()"
            if fault == "missing"
            else "raise OSError('PRIVATE_OBSERVER')"
        )
        program = program.replace(
            anchor,
            "actual_progress=progress\n"
            "    def observed_progress(stage,*facts):\n"
            "        if stage=='cleanup-started': " + before + "\n"
            "        if actual_progress is not None: actual_progress(stage,*facts)\n"
            "    progress=observed_progress\n    " + anchor,
        )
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
            boundary,
            "copy-valid",
        ]
    )
    selected = base = None
    try:
        while child.stdout.readline() != b"HELD\n":
            assert child.poll() is None, child.stderr.read().decode()
        selected = Path((workspace.root / "selected-native").read_text()).resolve()
        base = Path((workspace.root / "selected-base").read_text()).resolve()
        assert selected.parent.parent == Path("/tmp").resolve()
        assert selected.parent.name.startswith("gh-claude-import-")
        assert base.is_relative_to(workspace.root.resolve()) and base.name.startswith(
            "native-tests-"
        )
        evidence = base / "test-case/claude-import-evidence"
        state = json.loads((evidence / "owned-controller.json").read_bytes())
        assert state["stage"] == "native preparation"
        assert (state.get("error_type") == "ValueError") == (boundary == "cleanup")
        owned.close()  # Existing TERM→1s→KILL; no new handler or grace.
        assert child.returncode == -signal.SIGKILL
        assert json.loads((evidence / "owned-probe-stages.jsonl").read_bytes()) == {
            "stage": "actual-close-return-held",
            "native_exit": -signal.SIGTERM,
        }
        assert (evidence / "owned-controller.json").exists() is (fault != "missing")
        assert not (workspace.root / "controller-status.json").exists()
        assert not (workspace.root / "status.json").exists()
        assert not (workspace.root / "report.private").exists()
        public = json.loads((workspace.root / "report.json").read_bytes())
        assert public["case"] == "claude-imported" and public["phase"] == "call"
        if fault is None:
            assert public["controller"]["stage"] == "native preparation"
            assert (public["controller"].get("error_type") == "ValueError") == (
                boundary == "cleanup"
            )
        else:
            assert "controller" not in public
        assert "PRIVATE" not in json.dumps(public)
    finally:
        owned.close()
        # Root KILL cannot run its TemporaryDirectory exits; the test owns these paths.
        if base is not None:
            shutil.rmtree(base)
        if selected is not None:
            shutil.rmtree(selected.parent)
