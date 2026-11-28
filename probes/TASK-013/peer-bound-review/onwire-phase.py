"""Actual /new plus public test-plugin commands drive same-process native routes."""
import urllib.request,urllib.error,copy,errno,fcntl,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
from peer_client import exchange,identity,validate_ack,IDENTITY_KEYS
import uuid
client=sys.argv[1];args=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*args])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
out=Path('/evidence');transcript=bytearray();start=time.monotonic();status=None;command_at=None;command_text=None
proofs=[];checks=[];old_endpoint=None;old_witness=None;reload_nonce=None
report={'pid':pid,'arguments':args,'forced_kill':False,'actions':[]};stage='first';original=None;second=None;ready_at=None

def events():
 p=out/'plugin.jsonl'
 return [r for line in p.read_bytes().splitlines(keepends=True) if line.endswith(b'\n') and (r:=json.loads(line))['pid']==pid] if p.exists() else []
def issue(text):
 global command_at,command_text,ready_at
 os.write(master,text.encode());command_at=time.monotonic();command_text=text;ready_at=None;report['actions'].append('type '+text)
def ready(condition):
 global ready_at
 if not condition:ready_at=None;return False
 ready_at=ready_at or time.monotonic();return time.monotonic()-ready_at>.5

def ask(url,value):
 result=exchange({**value,'endpoint':url},timeout=5)
 proofs.append(result)
 return result['state']
def witness(row):
 value=dict(row['witness'])
 assert value['pid']==pid and identity(pid)=={k:value[k] for k in IDENTITY_KEYS}
 return value
def endpoint(rows,nonce):return next(r['endpoint'] for r in rows if r['kind']=='proof-endpoint' and r['view']==nonce)
def check(url,value,expected,name):
 actual=ask(url,value);checks.append({'name':name,'expected':expected,'actual':actual});assert actual==expected,(name,actual,expected)

try:
 while time.monotonic()-start<80:
  now=time.monotonic();rows=events();routes=[r['route'] for r in rows if r['kind']=='route'];current=routes[-1] if routes else {}
  starts=[r['activation'] for r in rows if r['kind']=='activation-start'];success=[r['sessionID'] for r in rows if r['kind']=='succeeded']
  if command_at is not None and now-command_at>.4:
   os.write(master,b'\r');report['actions'].append('submit '+command_text);command_at=None
  if command_at is None:
   if stage=='first' and ready(bool(starts and starts[0]['sessionID'] in success)):
    original=starts[0]['sessionID']
    row=next(r for r in rows if r['kind']=='activation-start')
    old_witness=witness(row);old_endpoint=endpoint(rows,row['nonce'])
    check(old_endpoint,old_witness,'current','first-current')
    first_ack=proofs[-1]['ack']
    report['review_onwire_controls']=[]
    for attack in ['review-replay-','review-mismatch-','review-duplicate-']:
     result=exchange(old_witness,attack+uuid.uuid4().hex,timeout=3)
     assert result['state']=='unknown' and result['reason']=='unknown_or_invalid_exchange'
     assert result['kernel_peer']['pid']==pid
     report['review_onwire_controls'].append({'attack':attack,'result':result})
    assert not validate_ack(first_ack,old_witness,uuid.uuid4().hex)
    report['old_ack_replayed_with_new_challenge_refused']=True
    frame_cases=[]
    for name,raw,challenge,budget in [
      ('malformed-request',b'{\n',None,5),
      ('oversized-request',b'x'*3000+b'\n',None,5),
      ('incomplete-request',b'{',None,1),
      ('timeout-response',None,'hold-'+uuid.uuid4().hex,1),
      ('oversized-response',None,'oversize-'+uuid.uuid4().hex,5),
      ('malformed-response',None,'malformed-'+uuid.uuid4().hex,5),
    ]:
     result=exchange(old_witness,challenge,timeout=budget,raw_frame=raw)
     assert result['state']=='unknown' and result.get('kernel_peer',{}).get('pid')==pid
     frame_cases.append({'name':name,'result':result})
    report['frame_cases']=frame_cases
    check(old_endpoint,{**old_witness,'view':'foreign-view'},'unknown','foreign-view')
    check(old_endpoint,{**old_witness,'token':'unknown-token'},'unknown','unknown-token')
    check(old_endpoint,{**old_witness,'sessionID':'foreign-session'},'unknown','foreign-session')
    check(old_endpoint,{'view':old_witness['view'],'token':'unknown'},'unknown','missing-session')
    issue('/new');stage='home'
   elif stage=='home' and ready(current.get('type')=='home'):
    check(old_endpoint,old_witness,'revoked','home-old-revoked')
    issue('TASK013_SECOND_SYNTHETIC_PROMPT');stage='second'
   elif stage=='second' and any(value!=original for value in success):
    second=next(value for value in success if value!=original);stage='released';ready_at=None
   elif stage=='released' and ready(any(r['kind']=='delayed-old-end' and r['expected']['sessionID']==original and r.get('current',{}).get('sessionID')==original and r['expected']['token']!=r['current']['token'] for r in rows)):
    latest=next(r for r in reversed(rows) if r['kind']=='activation-start')
    current_witness=witness(latest)
    check(old_endpoint,current_witness,'current','same-id-new-current')
    result=exchange(current_witness,'review-old-expected-'+uuid.uuid4().hex,timeout=3)
    assert result['state']=='unknown' and result['reason']=='unknown_or_invalid_exchange'
    assert result['kernel_peer']['pid']==pid
    report['review_onwire_controls'].append({'attack':'review-old-expected-','result':result})
    check(old_endpoint,old_witness,'revoked','same-id-old-revoked')
    delayed=[r for r in rows if r['kind']=='delayed-old-end']
    assert delayed and all(r['acknowledgement']['state']=='revoked' and r['acknowledgement']['reason']=='peer_and_exact_ack_verified' and not r['permitted'] and r['helperExit']==0 for r in delayed)
    assert any(r['attemptedLabel']==current_witness['token'] and r['expected']['token']==old_witness['token'] for r in delayed)
    assert not validate_ack(first_ack,current_witness,first_ack['challenge'])
    report['old_ack_cannot_authorize_reentered_same_sid']=True
    assert all(r['acknowledgement']['expected']=={k:r['immutableWitness'][k] for k in ('view','token','sessionID')} for r in delayed)
    assert any(r['immutableWitness']['token']==old_witness['token'] and r['attemptedLabel']==current_witness['token'] for r in delayed)
    report['old_callback_cannot_select_current_test_label']=True
    reload_nonce=latest['nonce']
    plugin=Path.cwd()/'.opencode/plugins/git-harness/tui.ts'
    plugin.write_text(plugin.read_text()+'\n// actual private hot-reload source edit\n')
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
    issue('/exit');stage='exit'
  if select.select([master],[],[],.1)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno==errno.EIO:break
    raise
   if not chunk:break
   transcript.extend(chunk)
   if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
finally:
 reap_deadline=time.monotonic()+2
 while status is None and time.monotonic()<reap_deadline:
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
  time.sleep(.01)
 if status is None:
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value
  else:
   report['forced_kill']=True
   try:os.kill(pid,signal.SIGKILL)
   except ProcessLookupError:pass
   _,status=os.waitpid(pid,0)
 os.close(master)
 if report.get('last_proof_endpoint'):
  check(report['last_proof_endpoint'],report['last_witness'],'unknown','normal-exit-endpoint-unknown')
 report['proof_checks']=checks
 report['peer_exchanges']=proofs
 report.update(exit=os.waitstatus_to_exitcode(status),stage=stage,original=original,second=second,events=events())
 (out/'tui-output.bin').write_bytes(transcript);(out/'tui-controller.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['exit']==0 and not report['forced_kill'] and stage=='exit' else 1)
