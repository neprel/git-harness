"""Compose the approved one-container native Unix peer experiment."""
import ast,hashlib
from pathlib import Path
root=Path(__file__).parent
c=(root.parent/'concurrent-view-proof-controller.py').read_text()
c=c.replace('import errno,','import tempfile,errno,',1)
c=c.replace('from pathlib import Path','from pathlib import Path\nfrom peer_client import exchange,identity,IDENTITY_KEYS\n',1)
c=c.replace("server=None;views=[];proof_checks=[]", "server=None;views=[];proof_checks=[];peer_exchanges=[]",1)
c=c.replace("p=out/'plugin.jsonl';return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []", "p=out/'plugin.jsonl';return [json.loads(x) for x in p.read_bytes().splitlines(keepends=True) if x.endswith(b'\\n')] if p.exists() else []")
c=c.replace("endpoint=next(r['url'] for r in rows if r['kind']=='proof-endpoint')", "endpoint=next(r['endpoint'] for r in rows if r['kind']=='proof-endpoint')")
c=c.replace("view.update(birth=birth(pid),url=endpoint,witness={'view':activation['nonce'],**activation['activation']})", "view.update(birth=birth(pid),url=endpoint,witness=dict(activation['witness']))\n assert view['witness']['pid']==pid and identity(pid)=={k:view['witness'][k] for k in IDENTITY_KEYS}")
a=c.index('def proof(');b=c.index('def check(',a)
c=c[:a]+'''def proof(view,expected=None):
 value={**(expected or view['witness']),'endpoint':view['url']}
 result=exchange(value,timeout=5)
 peer_exchanges.append(result)
 return result['state']
''' +c[b:]
c=c.replace('env=env,timeout=45)', 'env=env,timeout=90)',1)
# Ephemeral wrong-process fixture, not a helper daemon or native-auth endpoint.
needle=" assert counts()==baseline\n admitted=request"
addition=''' wrong_directory=Path(tempfile.mkdtemp(prefix='task013-wrong-peer-'));wrong_directory.chmod(0o700)
 wrong_path=wrong_directory/'view.sock'
 wrong_script="""import json,os,socket,sys
from pathlib import Path
p=Path(sys.argv[1]);s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.bind(str(p));p.chmod(0o600);s.listen(1);s.settimeout(8);print('ready',flush=True)
c,_=s.accept();c.settimeout(2);raw=c.recv(4096)
if raw:
 try:
  r=json.loads(raw);c.sendall((json.dumps({'challenge':r['challenge'],'expected':r['expected'],'state':'current'})+'\\\\n').encode())
 except (ValueError,OSError):pass
c.close();s.close();print(json.dumps({'received_bytes':len(raw),'forged_current_configured':True}),flush=True)
"""
 wrong=subprocess.Popen([sys.executable,'-c',wrong_script,str(wrong_path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  assert select.select([wrong.stdout],[],[],8)[0] and wrong.stdout.readline().strip()=='ready'
  forged=exchange({**one['witness'],'endpoint':str(wrong_path)},timeout=5)
  assert forged['state']=='unknown' and forged['reason']=='wrong_kernel_peer'
  assert forged['kernel_peer']['pid']==wrong.pid and wrong.pid!=one['pid']
  stdout,stderr=wrong.communicate(timeout=5);assert wrong.returncode==0 and not stderr
  wrong_result=json.loads(stdout);assert wrong_result['received_bytes']==0 and wrong_result['forged_current_configured']
  report['wrong_process_forged_current_refused']={'exchange':forged,'fixture':wrong_result}
 finally:
  if wrong.poll() is None:wrong.kill();wrong.communicate()
  wrong_path.unlink(missing_ok=True);wrong_directory.rmdir()
'''
assert needle in c;c=c.replace(needle," assert counts()==baseline\n"+addition+" admitted=request",1)
c=c.replace(" report['proof_checks']=proof_checks;report['provider_counts']", " report['peer_exchanges']=peer_exchanges\n report['proof_checks']=proof_checks;report['provider_counts']",1)
ast.parse(c);(root/'control.py').write_text(c)
s=(root.parent/'native-concurrent-view-proof.py').read_text()
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""One explicitly'):
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('root controller absent')
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'pid,master=pty.fork()' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'phase-controller.py').read_text()),1);break
else:raise RuntimeError('phase controller absent')
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'Plugin.define' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'peer-plugin.ts').read_text()),1);break
else:raise RuntimeError('plugin absent')
s=s.replace('timeout=95)', 'timeout=110)',1)
needle='from tests.support.native_isolation import'
s=s.replace(needle,"Path('/tmp/peer_client.py').write_text("+repr((root/'peer_client.py').read_text())+")\n"+needle,1)
needle="  assert not report['server_views'].get('unexpected_view_cleanup',False)"
extra="""
  first=report['server_views']['first_view']
  assert first['hot_reload_same_pid_new_view_nonce'] and first['old_callback_cannot_select_current_test_label']
  assert first['old_ack_cannot_authorize_reentered_same_sid'] and first['old_ack_replayed_with_new_challenge_refused']
  assert len(first['frame_cases'])==6 and len(first['proof_checks'])==12
  assert len(report['server_views']['proof_checks'])==14
  assert report['server_views']['wrong_process_forged_current_refused']['exchange']['reason']=='wrong_kernel_peer'
  report['peer_bound_native_control_verified']=True
"""
assert needle in s;s=s.replace(needle,needle+extra,1)
reportmeta={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['peer_client.py','peer-plugin.ts','phase-controller.py','control.py']}
s=s.replace(" report['client']={k:record[k]", " report['peer_control_source_hashes']="+repr(reportmeta)+"\n report['client']={k:record[k]",1)
ast.parse(s);(root.parent/'native-peer-bound.py').write_text(s)
print('Prepared probe-only scripts; SHA256',hashlib.sha256(s.encode()).hexdigest())
