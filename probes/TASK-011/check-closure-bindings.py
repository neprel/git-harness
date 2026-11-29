"""Current native-suite setup to audited boundary, all native operations replaced."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'works'))
from tests.native.codex import capsule
from git_harness.harnesses.codex import configuration
from git_harness.harnesses.base import ConfigureRequest
from git_harness.invocation import installed_invocation

class NativeBoundaryReached(Exception):pass
real_sha=hashlib.sha256
with tempfile.TemporaryDirectory(prefix='task011-port-bindings-') as tmp:
 root=Path(tmp).resolve();client=root/'native-codex-not-executable';client.write_bytes(b'fake-client-no-execution');node=root/'node/bin/node';node.parent.mkdir(parents=True);node.write_bytes(b'fake-node-no-execution')
 manifest=root/'manifest.json';manifest.write_text(json.dumps({'schema_version':1,'clients':{'codex':{'version':'0.165.0','executable':str(client),'sha256':'b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f','lock_sha256':'ee7293355674d1fb886f0603fe4da05fb7b3ddb33dc7b265d083ed8f06f067f2'}},'node':{'version':'22.19.0','directory':str(root/'node'),'sha256':'79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f'}}))
 def digest(raw):
  value={b'fake-client-no-execution':'b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f',b'fake-node-no-execution':'79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f'}.get(raw)
  return NS(hexdigest=lambda:value) if value else real_sha(raw)
 class Monkey:
  def setattr(self,obj,name,value):patcher=patch.object(obj,name,value);patcher.start();patches.append(patcher)
 patches=[];calls=[]
 def configure(argv,**kw):
  assert argv[:4]==[sys.executable,'-I','-m','git_harness'] and argv[4:7]==['config','--harness','codex']
  configuration.configure(ConfigureRequest(kw['cwd'],Path(argv[-1]),kw['env'],installed_invocation()))
  return subprocess.CompletedProcess(argv,0,'synthetic current config-only call','')
 def boundary(argv,**kw):
  assert argv==[sys.executable,'-I',str(capsule.SUPPORT/'controller.py'),str(client)]
  assert Path(argv[2]).is_file() and kw['timeout']==103
  env=kw['environment'];assert env['GIT_HARNESS_NATIVE_PACKAGE']==str(Path(capsule.git_harness.__file__).resolve())
  assert env['GIT_HARNESS_NATIVE_SUPPORT']==str(capsule.SUPPORT) and env['GIT_HARNESS_NATIVE_MANIFEST']==str(manifest)
  assert kw['cwd']==root/'workspace/work' and Path(env['CODEX_HOME']).is_relative_to(root/'workspace')
  calls.append({'argv':argv,'timeout':kw['timeout'],'current_package':env['GIT_HARNESS_NATIVE_PACKAGE']})
  raise NativeBoundaryReached('no audited child or native process executed')
 class Paths:
  def __call__(self,value):return NS(is_file=lambda:True) if str(value)=='/.dockerenv' else Path(value)
 try:
  with patch.object(capsule,'sys',NS(platform='linux',executable=sys.executable)),patch.object(capsule,'platform',NS(machine=lambda:'aarch64')),patch.object(capsule,'Path',Paths()),patch.object(capsule,'hashlib',NS(sha256=digest)),patch.object(capsule,'enable_loopback',lambda:None),patch.object(capsule,'verify_isolation',lambda:{'synthetic':'not native isolation evidence'}),patch.object(capsule,'verify_audit',lambda **kw:{'synthetic':'no native audit claim'}),patch.object(capsule.subprocess,'run',configure),patch.object(capsule,'run_audited_client',boundary):
   try:capsule.exercise(NS(config=NS(getoption=lambda name:manifest if name=='--native-manifest' else 'codex')),Monkey(),root/'evidence',root/'workspace')
   except AssertionError as e:assert 'NativeBoundaryReached' in str(e)
   else:raise AssertionError('expected intentional boundary failure')
  assert len(calls)==1
  report=json.loads((root/'evidence/report.json').read_text());assert report['result']=='failed' and report['native_provider_HTTP_attempts']==[]
 finally:
  for patcher in reversed(patches):patcher.stop()
print(json.dumps({'result':'passed','native_invocations':0,'actual_subprocesses':0,'binding_calls':calls,'qualification':'setup reached current audited boundary then deliberately refused; no native pass/isolation/audit claimed'},indent=2))
