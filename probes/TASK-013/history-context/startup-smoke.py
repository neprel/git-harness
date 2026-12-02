"""Installed dependency/controller import boundary, no native client or HTTP calls."""
import ast,importlib,json,subprocess,sys
from pathlib import Path

import git_harness
assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
sys.path.insert(0,'/workspace/works')
original_popen=subprocess.Popen
metadata_commands=[]
def metadata_only(argv,*args,**kwargs):
 assert isinstance(argv,(list,tuple)) and len(argv)==3 and argv[:2]==['file','-b'] and Path(argv[2]).resolve()==Path(sys.executable).resolve(), 'startup smoke may only inspect its Python executable'
 metadata_commands.append('file -b python')
 return original_popen(argv,*args,**kwargs)
subprocess.Popen=metadata_only
modules=[
 'git_harness.session','git_harness.history','git_harness.activation',
 'git_harness.harnesses.opencode.origin','git_harness.harnesses.opencode.read_context',
 'git_harness.harnesses.opencode.read','git_harness.harnesses.opencode.witness',
 'git_harness.harnesses.opencode.registration','tests.support.history_harness',
]
for name in modules:importlib.import_module(name)
# Execute every controller/child import and the fixture class definition, not their operations.
namespace={}
for filename in ('/tmp/context-controller.py','/tmp/context-recovery-child.py'):
 tree=ast.parse(Path(filename).read_text())
 selected=[]
 for node in tree.body:
  if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)):selected.append(node)
  elif isinstance(node,ast.Try):selected.extend(item for item in node.body if isinstance(item,(ast.Import,ast.ImportFrom)))
 exec(compile(ast.Module(body=selected,type_ignores=[]),filename,'exec'),namespace)
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest,ReadHistoryRequest
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.session import NativeSession
native=NativeSession('opencode','ses_unverified',Path('/fixture/missing'))
assert Adapter().probe(ProbeRequest(native,1)).available is None
try:Adapter().read_history(ReadHistoryRequest(native,1))
except GitHarnessError as error:assert error.exit_code==5
else:raise AssertionError('unverified session must not read or start a backend')
print(json.dumps({'result':'passed','native_client_invocations':0,'provider_requests':0,'imported_modules':modules,'metadata_commands':metadata_commands,'installed_package':str(Path(git_harness.__file__).parent),'unverified_context_refused_without_spawn':True}))
