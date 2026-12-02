"""Run only the exact generated counter hook under raw stdlib Python.

No product package is installed/imported. Fixed release paths are redirected to
an owned temporary directory; concurrent counter writes must remain atomic.
"""
import ast,builtins,json,sys,tempfile,textwrap,threading,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root=Path.cwd().parent;folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'probes/TASK-013/history-context'
module=ast.parse((folder/'generate.py').read_text())
hook=next(node.value.value for node in module.body if isinstance(node,ast.Assign) and any(isinstance(target,ast.Name) and target.id=='hook' for target in node.targets))
source=textwrap.dedent(hook.split('\n with offline_provider')[0])
class Handler:
    def _chat(self,request,step,sequence):return sequence
with tempfile.TemporaryDirectory(prefix='task013-counter-') as directory:
    out=Path(directory);release=out/'release';release.touch()
    def owned_path(value):return release if value=='/tmp/context-release' else Path(value)
    namespace={'Handler':Handler,'out':out,'json':json,'Path':owned_path}
    original=builtins.__import__
    seen=[]
    def imports(name,*args,**kwargs):
        assert not name.startswith('git_harness') and name not in ('namer','psutil'),name
        seen.append(name)
        return original(name,*args,**kwargs)
    builtins.__import__=imports
    try:
        exec(compile(source,'exact-counter-hook','exec'),namespace)
        handler=Handler()
        handler._chat({'text':'ORIGIN_CONTEXT_INPUT'},None,1)
        handler._chat({'text':'ORIGIN_CONTEXT_INPUT'},None,2)
        handler._chat({'text':'ORIGIN_CONTEXT_INPUT ORIGIN_CONTEXT_NEW_TURN'},None,3)
        value=json.loads((out/'provider-count.json').read_text())
        assert value=={'requests':3,'new_turn_requests':1,'unrelated_requests':2,'new_turn_has_imported_context':True},value
        assert json.loads((out/'provider-busy.json').read_text())=={'held_fixed_turn':True}
        with ThreadPoolExecutor(4) as executor:
            futures=[executor.submit(handler._chat,{'text':'ORIGIN_CONTEXT_INPUT ORIGIN_CONTEXT_NEW_TURN'},None,index) for index in range(4,12)]
            while not all(future.done() for future in futures):
                json.loads((out/'provider-count.json').read_text())
                time.sleep(.001)
            for future in futures:future.result()
        final=json.loads((out/'provider-count.json').read_text())
        assert final['requests']==11 and final['new_turn_requests']==9 and final['unrelated_requests']==2,final
    finally:builtins.__import__=original
summary={'result':'passed','runtime_imports':False,'concurrent_atomic_counter':final,'imports':sorted(set(seen))}
(folder/'raw-counter-check.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
