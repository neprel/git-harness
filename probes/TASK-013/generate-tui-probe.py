import ast
from pathlib import Path
root=Path(__file__).parent;s=(root/'native-initial2.py').read_text();controller=(root/'pty-tui-controller.py').read_text();plugin=(root/'recorder-tui.ts').read_text()
needle=" root=Path('/tmp/task013');"
s=s.replace(needle," Path('/tmp/pty-tui-controller.py').write_text("+repr(controller)+")\n"+needle,1)
needle=" config.write_text(json.dumps({'warming':False,"
s=s.replace(needle," config.write_text(json.dumps({'model':'fixture/test','warming':False,",1)
needle="  env['OPENCODE_CONFIG']=str(config)"
assert needle in s;s=s.replace(needle,needle+"\n  env.update(TERM='xterm-256color',COLORTERM='truecolor')\n  directory=workspace.work/'.opencode/plugins/git-harness';directory.mkdir(parents=True)\n  (directory/'tui.ts').write_text("+repr(plugin)+")",1)
s=s.replace("r=run_audited_client([client,*args],environment", "r=run_audited_client(([sys.executable,'/tmp/pty-tui-controller.py',client,*args] if name=='fixed-run' else [client,*args]),environment",1)
needle="['run','--standalone','--model','fixture/test','--format','json','TASK013_FIRST_SYNTHETIC_PROMPT']"
assert needle in s;s=s.replace(needle,"['--standalone','--prompt','TASK013_FIRST_SYNTHETIC_PROMPT']",1)
s=s.replace("assert r.returncode==0 and b'TASK013_FIXED_REPLY' in r.stdout","assert r.returncode==0\n  report['native_tui']=json.loads((out/'tui-controller.json').read_text())\n  assert report['native_tui']['exit']==0 and not report['native_tui']['forced_kill']\n  assert any(event['kind']=='cleanup-end' for event in report['native_tui']['events'])",1)
ast.parse(s);(root/'native-tui-recorder.py').write_text(s)
