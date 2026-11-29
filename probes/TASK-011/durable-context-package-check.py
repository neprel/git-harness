"""Compare committed runtime bytes and exercise private hooks from isolated wheel."""
import hashlib
import json
import subprocess
import tarfile
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
revision = 'b6a3cd422c676a0a6b6874ceba71dfd2cc35f9da'
wheel = root / 'works/dist/git_harness-0.1.0-py3-none-any.whl'
sdist = root / 'works/dist/git_harness-0.1.0.tar.gz'
paths = subprocess.check_output(['git', '-C', str(root), 'ls-tree', '-r', '--name-only', revision,
                                 'works/src/git_harness']).decode().splitlines()
with zipfile.ZipFile(wheel) as archive, tarfile.open(sdist) as source:
    for path in paths:
        original = subprocess.check_output(['git', '-C', str(root), 'show', revision + ':' + path])
        assert archive.read(path.removeprefix('works/src/')) == original
        member = 'git_harness-0.1.0/' + path.removeprefix('works/')
        assert source.extractfile(member).read() == original
code = '''
import hashlib,json,subprocess,tempfile
from pathlib import Path
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.codex import configuration,registration,read_context,storage,probe
from git_harness.harnesses.base import ReadHistoryRequest,WriteHistoryRequest,ProbeRequest
from git_harness.history import ProjectionBoundary
from dataclasses import replace
from types import SimpleNamespace
import os,psutil
from git_harness import session
from git_harness.harnesses.base import Capabilities
from git_harness.processes import ProcessIdentity
from git_harness.invocation import installed_invocation
with tempfile.TemporaryDirectory(prefix="task011-wheel-hook-") as value:
    work=Path(value)
    path=work/".codex/hooks.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"user_setting":42,"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"keep-user-command"}]}]}}))
    request=ConfigureRequest(work,work,{},installed_invocation())
    configuration.hook_edit(request).apply()
    data=json.loads(path.read_text())
    assert data["user_setting"]==42
    assert data["hooks"]["SessionStart"][0]["hooks"][0]["command"]=="keep-user-command"
    assert configuration.hook_edit(request).action=="unchanged"
    command=data["hooks"]["SessionEnd"][0]["hooks"][0]["command"]
    result=subprocess.run(["/bin/sh","-c",command],input=b'{"hook_event_name":"SessionEnd"}',capture_output=True,cwd=work,env={"HOME":str(work),"PATH":"/usr/bin:/bin"},timeout=15)
    assert result.returncode==5 and result.stdout==b"",result
    assert b"history sync refused" in result.stderr and b"trigger stop refused" in result.stderr
    assert not (work/".harness").exists()
    native=storage.materialize(WriteHistoryRequest(work,{"CODEX_HOME":str(work/"codex-home")},(),ProjectionBoundary(1,0,None),10)).session
    read=storage.read(ReadHistoryRequest(replace(native,history_path=None),10),{"CODEX_HOME":"relative-wrong"})
    assert read.session.history_context==native.history_context
    assert read_context.home(read.session)==(work/"codex-home").resolve()
    target=session.Target((work/"selected.json").resolve(),work.resolve())
    owner=session.RuntimeOwner("",ProcessIdentity(os.getpid(),psutil.Process().create_time()),"installed-context-test")
    native=replace(native,owner=owner)
    data=session.register(target,native,SimpleNamespace(name="codex",capabilities=Capabilities()),2)
    restored=session.native_session(session.Target(target.path,work/"wrong-hint"),data)
    assert restored.history_context==native.history_context
    assert restored.launch_directory==work.resolve()
    assert set(session._proofs(target)[session._digest(data)]["native_contexts"]["codex"])=={"target","descriptor","boot","owner","launch_directory","history_context"}
    assert not probe.probe(ProbeRequest(native,1)).safe_terminal
    modules={m.__name__:{"path":m.__file__,"sha256":hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()} for m in (configuration,registration,read_context,storage,probe,session)}
print(json.dumps({"modules":modules,"cold_End_guard_exit":result.returncode,"selective_config_preserved":True,"native_invocations":0}))
'''
command = ['uv','run','--isolated','--offline','--no-project','--with',str(wheel),
           'python','-I','-c',code]
completed = subprocess.run(command, capture_output=True, text=True, timeout=60)
assert completed.returncode == 0, completed.stderr
installed = json.loads(completed.stdout)
for name, record in installed['modules'].items():
    relative = 'works/src/' + name.replace('.', '/') + '.py'
    expected = subprocess.check_output(['git','-C',str(root),'show',revision+':'+relative])
    assert hashlib.sha256(expected).hexdigest() == record['sha256']
report = {'revision':revision,'runtime_files_matched_wheel_and_sdist':len(paths),
          'wheel_sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),
          'sdist_sha256':hashlib.sha256(sdist.read_bytes()).hexdigest(),
          'installed_wheel_test':installed,'argv':command,'result':'passed'}
(root/'probes/TASK-011/durable-context-package-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
