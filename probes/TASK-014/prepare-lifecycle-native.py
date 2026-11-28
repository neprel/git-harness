"""Reuse exact initial source checks and fixed provider with a real native TUI."""
import ast,hashlib
from pathlib import Path
root=Path(__file__).parent;s=(root/'native-initial.py').read_text()
inject="Path('/tmp/pty-controller.py').write_text("+repr((root/'pty-lifecycle-controller.py').read_text())+")\n"
s=s.replace('from tests.support.native_isolation import',inject+'from tests.support.native_isolation import',1)
s=s.replace("report={'scope':'version/help and fresh completed fixed print turn only'", "report={'scope':'native lifecycle/stale-instance recorder only; no authority/admission support'",1)
s=s.replace("result=run_audited_client([client,*args]", "argv=[sys.executable,'/tmp/pty-controller.py',client,*args] if name=='fixed-print' else [client,*args]\n  result=run_audited_client(argv",1).replace('timeout=35)','timeout=90)',1)
s=s.replace("Step(text='TASK014_FIXED_REPLY'),)*3", "Step(text='TASK014_FIXED_REPLY'),)*8")
needle="  try:result=invoke('fixed-print',['--offline','--print','--provider','fixture','--model','test','TASK014_FIRST_SYNTHETIC_PROMPT'])"
addition="""  directory=workspace.work/'.pi/extensions';directory.mkdir(parents=True)
  (directory/'git-harness.ts').write_text(__PLUGIN__)
  env.update(TERM='xterm-256color',COLORTERM='truecolor')
  try:result=invoke('fixed-print',['--offline','--provider','fixture','--model','test','TASK014_FIRST_SYNTHETIC_PROMPT'])""".replace('__PLUGIN__',repr((root/'recorder-lifecycle.ts').read_text()))
assert needle in s;s=s.replace(needle,addition,1)
s=s.replace("assert result.returncode==0 and b'TASK014_FIXED_REPLY' in result.stdout", "assert result.returncode==0\n  state=json.loads((out/'tui-controller.json').read_text());report['native_tui']=state\n  assert state['exit']==0 and not state['forced_kill']\n  starts=[r for r in state['events'] if r['kind']=='start'];assert [r['reason'] for r in starts]==['startup','new','resume','reload']\n  assert len({r['epoch'] for r in starts})==4 and len({r['birth'] for r in starts})==1\n  assert starts[0]['native']['sessionID']==starts[2]['native']['sessionID']==starts[3]['native']['sessionID']!=starts[1]['native']['sessionID']\n  assert all(r['nativeGuardOk'] for r in starts)\n  old=[r for r in state['events'] if r['kind']=='old-probe-result'];assert len(old)==3 and all(r['nativeGuardThrew'] and r['nativeGuardStale'] and r['gateReleased'] for r in old)\n  assert any(r['kind']=='shutdown' and r['reason']=='quit' for r in state['events'])\n  report['native_stale_api_guard_observed']=True")
a=s.index("  sessions=list(");b=s.index(" report['result']='passed'",a)
s=s[:a]+"  sessions=list(Path(env['PI_CODING_AGENT_DIR']).glob('sessions/**/*.jsonl'));assert len(sessions)==2\n  report['native_sessions']=[{'file':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sessions]\n"+s[b:]
ast.parse(s);(root/'native-lifecycle.py').write_text(s);print('Prepared lifecycle recorder',hashlib.sha256(s.encode()).hexdigest())
