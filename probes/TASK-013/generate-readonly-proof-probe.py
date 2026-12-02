"""Recorder-only native ABA, expected-witness HTTP replies and actual hot reload."""
import ast
from pathlib import Path
root=Path(__file__).parent
c=(root/'pty-phases3-controller.py').read_text().replace('import errno,','import urllib.request,urllib.error,copy,errno,',1)
c=c.replace("report={'pid':pid", "proofs=[];checks=[];old_endpoint=None;old_witness=None;reload_nonce=None\nreport={'pid':pid",1)
needle='try:\n while time.monotonic()-start<45:'
addition='''def ask(url,witness):
 try:
  with urllib.request.urlopen(urllib.request.Request(url.rstrip('/')+'/proof',data=json.dumps(witness).encode(),headers={'Content-Type':'application/json'}),timeout=2) as response:
   result=json.load(response)
  assert set(result)=={'state'} and result['state'] in {'current','revoked','unknown'}
  return result['state']
 except urllib.error.URLError:return 'unknown'
def witness(row):return {'view':row['nonce'],**row['activation']}
def endpoint(rows,nonce):return next(r['url'] for r in rows if r['kind']=='proof-endpoint' and r['view']==nonce)
def check(url,value,expected,name):
 actual=ask(url,value);checks.append({'name':name,'expected':expected,'actual':actual});assert actual==expected,(name,actual,expected)

try:
 while time.monotonic()-start<65:'''
assert needle in c;c=c.replace(needle,addition,1)
c=c.replace("    original=starts[0]['sessionID'];issue('/new');stage='home'", """    original=starts[0]['sessionID']
    row=next(r for r in rows if r['kind']=='activation-start')
    old_witness=witness(row);old_endpoint=endpoint(rows,row['nonce'])
    check(old_endpoint,old_witness,'current','first-current')
    check(old_endpoint,{**old_witness,'view':'foreign-view'},'unknown','foreign-view')
    check(old_endpoint,{**old_witness,'token':'unknown-token'},'unknown','unknown-token')
    check(old_endpoint,{**old_witness,'sessionID':'foreign-session'},'unknown','foreign-session')
    check(old_endpoint,{'view':old_witness['view'],'token':'unknown'},'unknown','missing-session')
    issue('/new');stage='home'""")
c=c.replace("    issue('TASK013_SECOND_SYNTHETIC_PROMPT');stage='second'", "    check(old_endpoint,old_witness,'revoked','home-old-revoked')\n    issue('TASK013_SECOND_SYNTHETIC_PROMPT');stage='second'")
c=c.replace("    issue('/exit');stage='exit'", """    latest=next(r for r in reversed(rows) if r['kind']=='activation-start')
    current_witness=witness(latest)
    check(old_endpoint,current_witness,'current','same-id-new-current')
    check(old_endpoint,old_witness,'revoked','same-id-old-revoked')
    delayed=[r for r in rows if r['kind']=='delayed-old-end']
    assert delayed and all(r['proof']=={'state':'revoked'} and not r['permitted'] for r in delayed)
    assert any(r['attemptedLabel']==current_witness['token'] and r['expected']['token']==old_witness['token'] for r in delayed)
    report['old_callback_cannot_select_current_test_label']=True
    reload_nonce=latest['nonce']
    plugin=Path.cwd()/'.opencode/plugins/git-harness/tui.ts'
    plugin.write_text(plugin.read_text()+'\\n// actual private hot-reload source edit\\n')
    stage='reload';ready_at=None
   elif stage=='reload' and ready(any(r['kind']=='activation-start' and r['nonce']!=reload_nonce for r in rows)):
    latest=next(r for r in reversed(rows) if r['kind']=='activation-start')
    fresh_url=endpoint(rows,latest['nonce']);fresh=witness(latest)
    assert latest['nonce']!=reload_nonce and fresh['sessionID']==original
    check(fresh_url,fresh,'current','hot-reload-fresh-current')
    check(old_endpoint,old_witness,'unknown','hot-reload-old-endpoint-unknown')
    check(fresh_url,old_witness,'unknown','hot-reload-old-view-cannot-use-new-endpoint')
    assert any(r['kind']=='cleanup-end' and r['nonce']==reload_nonce for r in rows)
    report['hot_reload_same_pid_new_view_nonce']=True
    report['last_proof_endpoint']=fresh_url;report['last_witness']=fresh
    issue('/exit');stage='exit'""",1)
c=c.replace(" report.update(exit=", " if report.get('last_proof_endpoint'):\n  check(report['last_proof_endpoint'],report['last_witness'],'unknown','normal-exit-endpoint-unknown')\n report['proof_checks']=checks\n report.update(exit=",1)
ast.parse(c);(root/'pty-readonly-proof-controller.py').write_text(c)
s=(root/'native-phases3.py').read_text()
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'pid,master=pty.fork()' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('PTY missing')
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'Plugin.define' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'recorder-readonly-proof-tui.ts').read_text()),1);break
else:raise RuntimeError('plugin missing')
s=s.replace('timeout=60)', 'timeout=85)',1).replace('assert len(starts)==3 and', 'assert len(starts)==4 and',1).replace("assert len({x['token'] for x in starts})==3", "assert len({x['token'] for x in starts})==4",1)
needle="  report['route_aba_with_frozen_old_callback_observed']=True"
s=s.replace(needle,needle+"\n  assert report['native_tui']['hot_reload_same_pid_new_view_nonce']\n  assert report['native_tui']['old_callback_cannot_select_current_test_label']\n  assert len(report['native_tui']['proof_checks'])==12\n  report['readonly_exact_expected_witness_checked']=True",1)
ast.parse(s);(root/'native-readonly-proof.py').write_text(s)
