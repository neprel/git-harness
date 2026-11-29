"""Exact frozen controller: visible unsent text survives clear but Enter still sent."""
import ast
import json
import subprocess
import tempfile
from pathlib import Path
folder=Path(__file__).resolve().parents[1]
root=folder.parents[1]
def frozen(name):
 return subprocess.check_output(['git','show','7d50417:probes/TASK-012/'+name],cwd=root).decode()
source=frozen('test_tmux_composer_source.py');tree=ast.parse(source)
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='screens' for t in n.targets):
  n.value.elts[6]=ast.Constant('❯ TASK012_UNSENT_世界\n  second line\n? for shortcuts')
  n.value.elts[7]=ast.Constant('❯ TASK012_UNSENT_世界\n  second line/exit\n? for shortcuts')
with tempfile.TemporaryDirectory(prefix='task012-review-no-clear-') as tmp:
 directory=Path(tmp);directory.joinpath('tmux-composer-controller.py').write_text(frozen('tmux-composer-controller.py'))
 namespace={'__file__':str(directory/'test_tmux_composer_source.py')}
 exec(compile(ast.fix_missing_locations(tree),'<frozen existing policy fake with clear failure>', 'exec'),namespace)
 case=directory/'case';case.mkdir()
 state,calls,code=namespace['exercise'](case)
 assert code==0 and state['result']=='observed'
 assert 'TASK012_UNSENT' in state['snapshots']['after-clear-multiline']['text']
 assert 'TASK012_UNSENT' in state['snapshots']['native-exit-before-submit']['text']
 assert state['actions'][-1]=='submit-native-exit'
 print(json.dumps({'freeze':'7d50417','native_invocations':0,'native_subprocesses':0,'Git_read_subprocesses':2,'result':'reproduced','controller_exit':code,'reported_result':state['result'],'after_clear':state['snapshots']['after-clear-multiline']['text'],'before_Enter':state['snapshots']['native-exit-before-submit']['text'],'final_action':state['actions'][-1]},indent=2))
