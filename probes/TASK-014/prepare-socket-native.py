import ast
from pathlib import Path
r=Path(__file__).parent;s=(r/'native-admission-exact.py').read_text();tree=ast.parse(s)
node=next(n for n in tree.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='write_text')
controller=ast.literal_eval(node.value.args[0]);controller=controller.replace('import re,errno,fcntl,','import socket,stat,hashlib,uuid\nimport re,errno,fcntl,')
a=controller.index('  if typed is None:\n');b=controller.index('  if select.select',a)
controller=controller[:a]+'''  if typed is None and stage=='first' and ready((out/'socket.json').exists()):
   descriptor=json.loads((out/'socket.json').read_text());path=Path(descriptor['path'])
   assert descriptor['pid']==pid and stat.S_IMODE(path.parent.stat().st_mode)==0o700
   assert stat.S_IMODE(path.stat().st_mode)==0o600
   assert path.stat().st_uid==path.parent.stat().st_uid==os.getuid()
   native_birth=Path(f'/proc/{pid}/stat').read_text().rsplit(') ',1)[1].split()[19]
   def query(overrides=None,raw=None,partial=False):
    request={'agent_id':descriptor['agent_id'],'session_id':descriptor['session_id'],'challenge':uuid.uuid4().hex};request.update(overrides or {})
    frame=raw if raw is not None else (json.dumps(request,separators=(',',':'))+'\\n').encode()
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as stream:
     stream.settimeout(1.5);stream.connect(str(path))
     credentials=struct.unpack('3i',stream.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
     assert credentials==(pid,os.getuid(),os.getgid())
     stream.sendall(frame);response=bytearray()
     while True:
      try:chunk=stream.recv(4096)
      except ConnectionResetError:break
      if not chunk:break
      response.extend(chunk)
     assert Path(f'/proc/{pid}/stat').read_text().rsplit(') ',1)[1].split()[19]==native_birth
     if raw is not None:return bytes(response)
     decoded=json.loads(response);assert all(decoded[k]==v for k,v in request.items());return decoded['status']
   assert query()=='observed'
   assert query({'agent_id':'foreign-agent'})=='unknown'
   assert query({'session_id':'foreign-session'})=='unknown'
   for frame in [b'{"agent_id":1,"agent_id":2}\\n',b'{bad}\\n',b'{}\\n{}\\n',b'x'*4097,b'partial',b'\\xff\\n']:
    assert query(raw=frame)==b''
   assert query()=='observed'
   report['socket_controls']={'peer_pid_uid_gid_verified':True,'birth_stable':True,'parent_mode':'0700','socket_mode':'0600','correct_reads':2,'wrong_expected_identity':2,'bad_frame_timeout_cases':6,'descriptor':descriptor}
   issue('/quit');stage='quit'
'''+controller[b:]
controller=controller.replace("(out/'tui-output.bin').write_bytes(transcript);", "report['socket_gone_after_quit']=not Path(report.get('socket_controls',{}).get('descriptor',{}).get('path','/does-not-exist')).exists()\n (out/'tui-output.bin').write_bytes(transcript);")
(r/'pty-socket-controller.py').write_text(controller)
lines=s.splitlines(keepends=True);s=''.join(lines[:node.lineno-1])+"Path('/tmp/pty-controller.py').write_text("+repr(controller)+")\n"+''.join(lines[node.end_lineno:])
a=s.index('from tests.support.offline_provider import Handler');b=s.index('from tests.support.native_isolation import',a);s=s[:a]+s[b:]
a=s.index("  (directory/'git-harness.ts').write_text(");b=s.index('  env.update(',a);s=s[:a]+"  (directory/'git-harness.ts').write_text("+repr((r/'recorder-socket.ts').read_text())+")\n"+s[b:]
s=s.replace("['--offline','--provider','fixture','--model','test','TASK014_FIRST_SYNTHETIC_PROMPT']","['--offline','--provider','fixture','--model','test']")
a=s.index("  rows=state['events'];");b=s.index(" report['result']='passed'",a)
s=s[:a]+'''  rows=state['events'];assert len([r for r in rows if r['kind']=='readonly-action'])==2
  assert not any(r['kind']=='server-error' for r in rows)
  assert state['socket_controls']['peer_pid_uid_gid_verified'] and state['socket_gone_after_quit']
  assert len(provider.requests)==0
  report['probe_only_socket_controls_verified']=True
'''+s[b:]
s=s.replace('current-instance void-return admission counterexample only; no receipt/authority acceptance','probe-only readonly Unix socket controls; no lifecycle/owner/receipt acceptance')
(r/'native-socket.py').write_text(s)
