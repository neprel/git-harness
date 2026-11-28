"""Probe-only Linux peer-bound exchange and immutable acknowledgement checks."""
import hashlib,json,os,socket,stat,struct,sys,time,uuid
from pathlib import Path
MAX_FRAME=4096
NATIVE_SHA='371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671'
IDENTITY_KEYS=('pid','uid','gid','birth','namespace','exe_sha256')

def identity(pid):
 root=Path('/proc')/str(pid)
 before=(root/'stat').read_text().rsplit(')',1)[1].split()[19]
 uid,gid=root.stat().st_uid,root.stat().st_gid
 namespace=os.readlink(root/'ns/pid')
 with (root/'exe').open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
 after=(root/'stat').read_text().rsplit(')',1)[1].split()[19]
 if before!=after:raise ValueError('process changed')
 return {'pid':pid,'uid':uid,'gid':gid,'birth':before,'namespace':namespace,'exe_sha256':digest}

def _pairs(pairs):
 out={}
 for key,value in pairs:
  if key in out:raise ValueError('duplicate key')
  out[key]=value
 return out

def load(raw):return json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite')))
def encoded(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def witness(value):return {key:value[key] for key in ('view','token','sessionID')}

def validate_ack(ack,expected,challenge):
 try:
  return (isinstance(ack,dict) and set(ack)=={'challenge','expected','state'}
   and ack['challenge']==challenge and ack['expected']==witness(expected)
   and ack['state'] in ('current','revoked','unknown'))
 except (KeyError,TypeError):return False

def exchange(expected,challenge=None,timeout=3,raw_frame=None):
 """Never read a mutable descriptor/registration or discover another endpoint."""
 challenge=challenge or uuid.uuid4().hex
 result={'state':'unknown','reason':'unverified','challenge':challenge,'expected':None}
 deadline=time.monotonic()+timeout;connection=None
 def budget():
  left=deadline-time.monotonic()
  if left<=0:raise TimeoutError('budget')
  return left
 try:
  if type(timeout) not in (int,float) or timeout<=0:raise ValueError('budget')
  if not isinstance(expected,dict) or set(expected)!=set(IDENTITY_KEYS)|{'endpoint','view','token','sessionID'}:raise ValueError('witness shape')
  if any(not isinstance(expected[k],str) or not expected[k] for k in ('endpoint','view','token','sessionID','birth','namespace','exe_sha256')):raise ValueError('witness fields')
  if any(type(expected[k]) is not int or expected[k]<0 for k in ('pid','uid','gid')) or expected['pid']<=0:raise ValueError('OS identity')
  result['expected']=witness(expected)
  frozen=encoded(expected);expected=load(frozen)
  expected_identity={k:expected[k] for k in IDENTITY_KEYS}
  if expected['exe_sha256']!=NATIVE_SHA:raise ValueError('expected native executable')
  if identity(expected['pid'])!=expected_identity:raise ValueError('pre-connect OS identity')
  budget()
  path=Path(expected['endpoint']);parent=path.parent.lstat();node=path.lstat()
  if not path.is_absolute() or len(os.fsencode(path))>=108:raise ValueError('socket path')
  if not stat.S_ISDIR(parent.st_mode) or stat.S_IMODE(parent.st_mode)!=0o700 or parent.st_uid!=expected['uid']:raise ValueError('socket parent')
  if not stat.S_ISSOCK(node.st_mode) or stat.S_IMODE(node.st_mode)!=0o600 or node.st_uid!=expected['uid']:raise ValueError('socket mode')
  connection=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);connection.settimeout(budget());connection.connect(str(path))
  peer=struct.unpack('3i',connection.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,struct.calcsize('3i')))
  result['kernel_peer']={'pid':peer[0],'uid':peer[1],'gid':peer[2]}
  if peer!=(expected['pid'],expected['uid'],expected['gid']):
   result['reason']='wrong_kernel_peer';return result
  if identity(peer[0])!=expected_identity:raise ValueError('connected OS identity')
  request={'challenge':challenge,'expected':witness(expected)}
  raw=encoded(request)+b'\n' if raw_frame is None else raw_frame
  connection.settimeout(budget());connection.sendall(raw)
  received=bytearray()
  while b'\n' not in received and len(received)<=MAX_FRAME:
   connection.settimeout(budget());chunk=connection.recv(min(1024,MAX_FRAME+1-len(received)))
   if not chunk:break
   received.extend(chunk)
  if len(received)>MAX_FRAME or not received.endswith(b'\n') or received.count(b'\n')!=1:raise ValueError('response frame')
  ack=load(received[:-1].decode('utf-8'))
  if not validate_ack(ack,expected,challenge):raise ValueError('ack binding')
  if identity(peer[0])!=expected_identity:raise ValueError('post-response OS identity')
  again=path.lstat();parent_again=path.parent.lstat()
  if (again.st_dev,again.st_ino,again.st_mode,again.st_uid)!=(node.st_dev,node.st_ino,node.st_mode,node.st_uid):raise ValueError('socket changed')
  if (parent_again.st_dev,parent_again.st_ino,parent_again.st_mode,parent_again.st_uid)!=(parent.st_dev,parent.st_ino,parent.st_mode,parent.st_uid):raise ValueError('parent changed')
  budget()
  result.update(state=ack['state'],reason='peer_and_exact_ack_verified',ack=ack)
 except (OSError,ValueError,KeyError,TypeError,UnicodeError,OverflowError):
  result['reason']='unknown_or_invalid_exchange'
 finally:
  if connection is not None:connection.close()
 result['elapsed_seconds']=time.monotonic()-(deadline-timeout)
 return result

if __name__=='__main__':
 expected=load(sys.argv[1]);challenge=sys.argv[2] if len(sys.argv)>2 else None
 print(json.dumps(exchange(expected,challenge),sort_keys=True))
