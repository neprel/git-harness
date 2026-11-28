"""Bind native ABA/hot-reload observations to Unix peer and helper acknowledgements."""
from pathlib import Path
import ast
root=Path(__file__).parent
s=(root.parent/'pty-readonly-proof-controller.py').read_text()
s=s.replace('from pathlib import Path','from pathlib import Path\nfrom peer_client import exchange,identity,validate_ack,IDENTITY_KEYS\nimport uuid',1)
a=s.index('def ask(');b=s.index('def check(',a)
s=s[:a]+'''def ask(url,value):
 result=exchange({**value,'endpoint':url},timeout=5)
 proofs.append(result)
 return result['state']
def witness(row):
 value=dict(row['witness'])
 assert value['pid']==pid and identity(pid)=={k:value[k] for k in IDENTITY_KEYS}
 return value
def endpoint(rows,nonce):return next(r['endpoint'] for r in rows if r['kind']=='proof-endpoint' and r['view']==nonce)
''' +s[b:]
s=s.replace('while time.monotonic()-start<65:', 'while time.monotonic()-start<80:')
needle="    check(old_endpoint,old_witness,'current','first-current')"
addition='''    first_ack=proofs[-1]['ack']
    assert not validate_ack(first_ack,old_witness,uuid.uuid4().hex)
    report['old_ack_replayed_with_new_challenge_refused']=True
    frame_cases=[]
    for name,raw,challenge,budget in [
      ('malformed-request',b'{\\n',None,5),
      ('oversized-request',b'x'*3000+b'\\n',None,5),
      ('incomplete-request',b'{',None,1),
      ('timeout-response',None,'hold-'+uuid.uuid4().hex,1),
      ('oversized-response',None,'oversize-'+uuid.uuid4().hex,5),
      ('malformed-response',None,'malformed-'+uuid.uuid4().hex,5),
    ]:
     result=exchange(old_witness,challenge,timeout=budget,raw_frame=raw)
     assert result['state']=='unknown' and result.get('kernel_peer',{}).get('pid')==pid
     frame_cases.append({'name':name,'result':result})
    report['frame_cases']=frame_cases
'''
assert needle in s;s=s.replace(needle,needle+'\n'+addition.rstrip(),1)
s=s.replace("assert delayed and all(r['proof']=={'state':'revoked'} and not r['permitted'] for r in delayed)","assert delayed and all(r['acknowledgement']['state']=='revoked' and r['acknowledgement']['reason']=='peer_and_exact_ack_verified' and not r['permitted'] and r['helperExit']==0 for r in delayed)")
needle="    report['old_callback_cannot_select_current_test_label']=True"
addition="""    assert not validate_ack(first_ack,current_witness,first_ack['challenge'])
    report['old_ack_cannot_authorize_reentered_same_sid']=True
    assert all(r['acknowledgement']['expected']=={k:r['immutableWitness'][k] for k in ('view','token','sessionID')} for r in delayed)
    assert any(r['immutableWitness']['token']==old_witness['token'] and r['attemptedLabel']==current_witness['token'] for r in delayed)
"""
assert needle in s;s=s.replace(needle,addition+needle,1)
s=s.replace(" report['proof_checks']=checks", " report['proof_checks']=checks\n report['peer_exchanges']=proofs",1)
# Native PTY EIO may precede waitpid's reapable state. Grace is bounded, not forced-success masking.
s=s.replace('finally:\n if status is None:', 'finally:\n reap_deadline=time.monotonic()+2\n while status is None and time.monotonic()<reap_deadline:\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\n  time.sleep(.01)\n if status is None:',1)
ast.parse(s);(root/'phase-controller.py').write_text(s)
