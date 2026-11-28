"""No native client: verify zero-length payload tracing preserves sockaddr audit."""
import hashlib,json,socket,sys,tempfile
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import IsolationUnavailable,enable_loopback,verify_isolation,verify_audit,run_audited_client
out=Path('/evidence');out.mkdir();report={'native_client_invocations':0}
try:
 enable_loopback();report['isolation']=verify_isolation()
 wrapper=Path('/tmp/strace-no-payload');wrapper.write_text('#!/usr/local/bin/python\nimport os,sys\nargs=sys.argv[1:];args[args.index("-s")+1]="0"\nos.execv("/usr/bin/strace",["/usr/bin/strace",*args])\n');wrapper.chmod(0o700)
 root=Path('/tmp/audit-control');root.mkdir();env={'HOME':str(root),'PATH':'/usr/bin:/bin'}
 report['positive_grandchild']=verify_audit(environment=env,cwd=root,strace=str(wrapper))
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as v4,socket.socket(socket.AF_INET6,socket.SOCK_DGRAM) as v6:
  v4.bind(('127.0.0.1',0));v6.bind(('::1',0))
  command=f'''import socket,ctypes
payload=b'SYNTHETIC_BUFFER_PAYLOAD_CONTROL'
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
s.sendto(payload,('127.0.0.1',{v4.getsockname()[1]}))
s.sendmsg([payload],[],0,('127.0.0.1',{v4.getsockname()[1]}))
t=socket.socket(socket.AF_INET6,socket.SOCK_DGRAM)
t.sendto(payload,('::1',{v6.getsockname()[1]}))
class Addr(ctypes.Structure):_fields_=[('family',ctypes.c_ushort),('port',ctypes.c_ushort),('addr',ctypes.c_ubyte*4),('pad',ctypes.c_ubyte*8)]
class Iov(ctypes.Structure):_fields_=[('base',ctypes.c_void_p),('length',ctypes.c_size_t)]
class Msg(ctypes.Structure):_fields_=[('name',ctypes.c_void_p),('namelen',ctypes.c_uint),('iov',ctypes.POINTER(Iov)),('iovlen',ctypes.c_size_t),('control',ctypes.c_void_p),('controllen',ctypes.c_size_t),('flags',ctypes.c_int)]
class MMsg(ctypes.Structure):_fields_=[('msg',Msg),('length',ctypes.c_uint)]
address=Addr(socket.AF_INET,socket.htons({v4.getsockname()[1]}),(ctypes.c_ubyte*4)(127,0,0,1),(ctypes.c_ubyte*8)())
content=ctypes.create_string_buffer(payload)
iov=Iov(ctypes.cast(content,ctypes.c_void_p),len(payload))
message=Msg(ctypes.cast(ctypes.pointer(address),ctypes.c_void_p),ctypes.sizeof(address),ctypes.pointer(iov),1,None,0,0)
messages=(MMsg*2)(MMsg(message,0),MMsg(message,0))
libc=ctypes.CDLL(None,use_errno=True)
assert libc.sendmmsg(s.fileno(),messages,2,0)==2
'''
  trace=out/'allowed.trace';r=run_audited_client([sys.executable,'-c',command],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
  text=trace.read_text();assert r.returncode==0 and 'SYNTHETIC_BUFFER_PAYLOAD_CONTROL' not in text
  assert 'sendto(' in text and 'sendmsg(' in text and 'sendmmsg(' in text and '127.0.0.1' in text and '::1' in text
  report['payload_hidden_and_ipv4_ipv6_sendto_sendmsg_sendmmsg_decoded']=True
 for operation,command in {
  'connect':'s.connect(("198.51.100.1",443))',
  'sendto':'s.sendto(b"SYNTHETIC_BUFFER_PAYLOAD_CONTROL",("198.51.100.1",53))',
  'sendmsg':'s.sendmsg([b"SYNTHETIC_BUFFER_PAYLOAD_CONTROL"],[],0,("198.51.100.1",53))',
 }.items():
  source='import socket\ns=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\ntry:'+command+'\nexcept OSError:pass'
  trace=out/(operation+'-denied.trace')
  try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
  except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
  else:raise AssertionError(operation+' external attempt not rejected')
  assert 'SYNTHETIC_BUFFER_PAYLOAD_CONTROL' not in trace.read_text()
  report[operation+'_external_attempt_rejected']=True
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
