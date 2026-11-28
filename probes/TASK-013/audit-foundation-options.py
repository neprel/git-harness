"""No native client: verify zero-length payload tracing preserves sockaddr audit."""
import hashlib,json,socket,sys,tempfile,re
from pathlib import Path
sys.path.insert(0,'/workspace/works')
Path('/workspace/works/tests/support/native_isolation.py').write_text('"""Fail-closed native test confinement. Never used by the runtime package."""\n\nimport errno\nimport ipaddress\nimport json\nimport os\nimport re\nimport socket\nimport subprocess\nimport sys\nimport tempfile\nfrom pathlib import Path\n\n\nclass IsolationUnavailable(RuntimeError):\n    pass\n\n\ndef confinement_command(\n    platform: str, command: list[str], tools: dict[str, str], *, linux_sudo=False\n) -> list[str]:\n    if platform == "darwin" and tools.get("sandbox-exec"):\n        profile = (\n            "(version 1) (allow default) (deny network*) "\n            \'(allow network-outbound (remote ip "localhost:*")) \'\n            \'(allow network-bind (local ip "localhost:*")) \'\n            \'(allow network-inbound (local ip "localhost:*"))\'\n        )\n        return [tools["sandbox-exec"], "-p", profile, *command]\n    if platform == "linux" and tools.get("unshare"):\n        if linux_sudo:\n            if not tools.get("sudo"):\n                raise IsolationUnavailable("non-interactive sudo is required for hosted namespaces")\n            return [\n                tools["sudo"],\n                "--non-interactive",\n                "--",\n                tools["unshare"],\n                "--net",\n                "--pid",\n                "--fork",\n                "--kill-child",\n                "--mount-proc",\n                "--",\n                *command,\n            ]\n        return [\n            tools["unshare"],\n            "--user",\n            "--map-root-user",\n            "--net",\n            "--pid",\n            "--fork",\n            "--kill-child",\n            "--mount-proc",\n            "--",\n            *command,\n        ]\n    raise IsolationUnavailable("no supported OS network confinement; native execution refused")\n\n\ndef enable_loopback() -> None:\n    if sys.platform == "linux":\n        import fcntl\n        import struct\n\n        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as control:\n            interface = struct.pack("16sH14x", b"lo", 0)\n            state = fcntl.ioctl(control, 0x8913, interface)  # SIOCGIFFLAGS\n            flags = struct.unpack("16sH14x", state)[1]\n            if not flags & 1:\n                fcntl.ioctl(control, 0x8914, struct.pack("16sH14x", b"lo", flags | 1))\n\n\ndef verify_isolation() -> dict:\n    """Test actual child socket calls; a timeout is never accepted as denial."""\n    with socket.socket() as listener:\n        listener.bind(("127.0.0.1", 0))\n        listener.listen(2)\n        script = f"""\nimport errno,json,socket\nsocket.create_connection((\'127.0.0.1\',{listener.getsockname()[1]}),1).close()\nresults={{}}\nfor name,family,kind,address in [\n (\'ipv4\',socket.AF_INET,socket.SOCK_STREAM,(\'198.51.100.1\',443)),\n (\'ipv6\',socket.AF_INET6,socket.SOCK_STREAM,(\'2001:db8::1\',443)),\n (\'dns\',socket.AF_INET,socket.SOCK_DGRAM,(\'192.0.2.53\',53))]:\n try:\n  with socket.socket(family,kind) as client:\n   client.settimeout(1)\n   if kind==socket.SOCK_DGRAM: client.sendto(b\'probe\',address)\n   else: client.connect(address)\n except OSError as exc: results[name]=exc.errno\n else: results[name]=0\nprint(json.dumps(results))\n"""\n        result = subprocess.run(\n            [sys.executable, "-c", script],\n            env=dict(os.environ),\n            capture_output=True,\n            text=True,\n            timeout=5,\n        )\n    if result.returncode:\n        raise IsolationUnavailable("loopback/child confinement check failed")\n    try:\n        outcomes = json.loads(result.stdout)\n    except ValueError as exc:\n        raise IsolationUnavailable("invalid confinement evidence") from exc\n    denied = {errno.EPERM, errno.EACCES, errno.ENETUNREACH, errno.EAFNOSUPPORT}\n    if set(outcomes) != {"ipv4", "ipv6", "dns"} or any(v not in denied for v in outcomes.values()):\n        raise IsolationUnavailable("non-loopback egress was not demonstrably denied")\n    return {"loopback": "connected", "child_denials": outcomes}\n\n\ndef audit_network(trace: str) -> None:\n    """Reject attempted external destinations, even when connect was denied."""\n    for line in trace.splitlines():\n        if "AF_INET" not in line:\n            continue\n        addresses = re.findall(r\'inet_addr\\("([^"]+)"\\)|inet_pton\\(AF_INET6, "([^"]+)"\', line)\n        if not addresses:\n            raise IsolationUnavailable("unrecognized internet socket trace; fail closed")\n        for ipv4, ipv6 in addresses:\n            address = ipaddress.ip_address(ipv4 or ipv6)\n            if not (\n                address.is_loopback\n                or (\n                    address.version == 6 and address.ipv4_mapped and address.ipv4_mapped.is_loopback\n                )\n            ):\n                raise IsolationUnavailable("native client attempted non-loopback connection")\n\n\ndef _run_traced(\n    argv: list[str],\n    *,\n    environment: dict[str, str],\n    cwd: Path,\n    trace: Path,\n    strace: str | None,\n    timeout=20,\n) -> subprocess.CompletedProcess:\n    from tests.support.workspace import Processes, Workspace\n\n    with tempfile.TemporaryDirectory(prefix="owned-", dir=cwd) as temporary:\n        workspace = Workspace(Path(temporary))\n        workspace.work = cwd\n        workspace.environment = environment\n        owned = Processes(workspace)\n        process = owned.spawn(\n            [\n                strace,\n                "-f",\n                "-qq",\n                # Decode every destination in message arrays, but never payload bytes.\n                "-v",\n                "-e",\n                "trace=connect,sendto,sendmsg,sendmmsg",\n                "-s",\n                "0",\n                "-o",\n                str(trace),\n                "--",\n                *argv,\n            ]\n        )\n        try:\n            stdout, stderr = process.communicate(timeout=timeout)\n        finally:\n            owned.close()\n            if not trace.exists():\n                raise IsolationUnavailable("native syscall audit was not produced")\n            audit_network(trace.read_text())\n    return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)\n\n\ndef verify_audit(*, environment: dict[str, str], cwd: Path, strace: str) -> dict:\n    """Require a real grandchild loopback syscall, not merely an empty trace."""\n    with (\n        socket.socket() as listener,\n        tempfile.TemporaryDirectory(prefix="audit-control-", dir=cwd) as temporary,\n    ):\n        listener.bind(("127.0.0.1", 0))\n        listener.listen(2)\n        port = listener.getsockname()[1]\n        child = (\n            "import socket;socket.create_connection(("\n            f"\'127.0.0.1\',{port}),1).close();print(\'GIT_HARNESS_AUDIT_CONTROL\')"\n        )\n        parent = (\n            "import subprocess,sys;subprocess.run([sys.executable,\'-I\',\'-B\',\'-c\',"\n            + repr(child)\n            + "],check=True)"\n        )\n        trace = Path(temporary) / "control.trace"\n        result = _run_traced(\n            [sys.executable, "-I", "-B", "-c", parent],\n            environment=environment,\n            cwd=cwd,\n            trace=trace,\n            strace=strace,\n            timeout=5,\n        )\n        if result.returncode != 0 or result.stdout.strip() != b"GIT_HARNESS_AUDIT_CONTROL":\n            raise IsolationUnavailable("syscall audit positive control failed")\n        if not any(\n            "connect(" in line\n            and "AF_INET" in line\n            and "127.0.0.1" in line\n            and f"htons({port})" in line\n            for line in trace.read_text().splitlines()\n        ):\n            raise IsolationUnavailable("syscall audit missed child loopback connection")\n    return {"child_loopback_connect": "captured"}\n\n\ndef run_audited_client(\n    argv: list[str],\n    *,\n    environment: dict[str, str],\n    cwd: Path,\n    trace: Path,\n    strace: str | None,\n    timeout=20,\n) -> subprocess.CompletedProcess:\n    verify_isolation()\n    if sys.platform != "linux" or not strace:\n        raise IsolationUnavailable("audited native client execution requires Linux strace")\n    verify_audit(environment=environment, cwd=cwd, strace=strace)\n    return _run_traced(\n        argv, environment=environment, cwd=cwd, trace=trace, strace=strace, timeout=timeout\n    )\n')
from tests.support.native_isolation import IsolationUnavailable,enable_loopback,verify_isolation,verify_audit,run_audited_client
out=Path('/evidence');out.mkdir();report={'native_client_invocations':0,'foundation_module_sha256':'60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'}
try:
 enable_loopback();report['isolation']=verify_isolation()
 wrapper=Path('/tmp/strace-no-payload');wrapper.write_text('#!/usr/local/bin/python\nimport os,sys,json\nfrom pathlib import Path\nargs=sys.argv[1:]\nwith Path(\'/evidence/effective-strace-options.jsonl\').open(\'a\') as stream:stream.write(json.dumps({\'argv\':[\'/usr/bin/strace\',*args[:args.index(\'--\')]]})+\'\\n\')\nos.execv("/usr/bin/strace",["/usr/bin/strace",*args])\n');wrapper.chmod(0o700)
 root=Path('/tmp/audit-control');root.mkdir();env={'HOME':str(root),'PATH':'/usr/bin:/bin'}
 report['positive_grandchild']=verify_audit(environment=env,cwd=root,strace=str(wrapper))
 with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as v4,socket.socket(socket.AF_INET6,socket.SOCK_DGRAM) as v6:
  v4.bind(('127.0.0.1',0));v6.bind(('::1',0))
  command=f'''import socket,ctypes
payload=b'Authorization: Basic SYNTHETIC_HEADER_SENTINEL\\r\\n\\r\\nSYNTHETIC_BODY_SENTINEL'
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
s.sendto(payload,('127.0.0.1',{v4.getsockname()[1]}))
s.sendmsg([payload],[],0,('127.0.0.1',{v4.getsockname()[1]}))
t=socket.socket(socket.AF_INET6,socket.SOCK_DGRAM)
t.sendto(payload,('::1',{v6.getsockname()[1]}))
t.sendmsg([payload],[],0,('::1',{v6.getsockname()[1]}))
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
s.connect(('127.0.0.1',{v4.getsockname()[1]}))
s.sendmsg([payload])
message.name=None;message.namelen=0
connected=(MMsg*2)(MMsg(message,0),MMsg(message,0))
assert libc.sendmmsg(s.fileno(),connected,2,0)==2
class Addr6(ctypes.Structure):_fields_=[('family',ctypes.c_ushort),('port',ctypes.c_ushort),('flow',ctypes.c_uint),('addr',ctypes.c_ubyte*16),('scope',ctypes.c_uint)]
address6=Addr6(socket.AF_INET6,socket.htons({v6.getsockname()[1]}),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,'::1')),0)
message6=Msg(ctypes.cast(ctypes.pointer(address6),ctypes.c_void_p),ctypes.sizeof(address6),ctypes.pointer(iov),1,None,0,0)
messages6=(MMsg*2)(MMsg(message6,0),MMsg(message6,0))
assert libc.sendmmsg(t.fileno(),messages6,2,0)==2
t.connect(('::1',{v6.getsockname()[1]}))
t.sendmsg([payload])
message6.name=None;message6.namelen=0
connected6=(MMsg*2)(MMsg(message6,0),MMsg(message6,0))
assert libc.sendmmsg(t.fileno(),connected6,2,0)==2
'''
  trace=out/'allowed.trace';r=run_audited_client([sys.executable,'-c',command],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
  text=trace.read_text();assert r.returncode==0 and 'SYNTHETIC_BUFFER_PAYLOAD_CONTROL' not in text
  assert 'sendto(' in text and 'sendmsg(' in text and 'sendmmsg(' in text and '127.0.0.1' in text and '::1' in text
  assert 'SYNTHETIC_HEADER_SENTINEL' not in text and 'SYNTHETIC_BODY_SENTINEL' not in text
  assert re.search(r'^\d+\s+sendto\(\d+,',text,re.M)
  assert f'sin_port=htons({v4.getsockname()[1]})' in text and f'sin6_port=htons({v6.getsockname()[1]})' in text
  assert 'msg_iov=[{iov_base=""...' in text
  assert re.search(r'sendmmsg\(\d+, \[{msg_hdr={msg_name={sa_family=AF_INET,',text)
  assert 'msg_name=NULL' in text
  assert re.search(r'sendmmsg\(\d+, \[{msg_hdr={msg_name={sa_family=AF_INET6,',text)
  for line in text.splitlines():
   for quoted in re.finditer(r'"(?:\\.|[^"\\])*"',line):
    prefix=line[:quoted.start()]
    if prefix.endswith(('inet_addr(','inet_pton(AF_INET6, ','sun_path=')):continue
    assert quoted.group()=='""','nonempty payload byte in trace'
  report['all_nonaddress_quoted_payloads_empty']=True
  report['connected_and_unconnected_ipv4_ipv6_message_arrays']=True
  report['effective_trace_options']=['-v','-s','0']
  report['payload_hidden_and_ipv4_ipv6_sendto_sendmsg_sendmmsg_decoded']=True
 allowed_command=command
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
 for label,family,address in [('connect6',socket.AF_INET6,('2001:db8::1',53)),('sendto6',socket.AF_INET6,('2001:db8::1',53)),('sendmsg6',socket.AF_INET6,('2001:db8::1',53))]:
  operation='s.connect(TARGET)' if label=='connect6' else ('s.sendto(b"SYNTHETIC_HEADER_SENTINEL",TARGET)' if label=='sendto6' else 's.sendmsg([b"SYNTHETIC_BODY_SENTINEL"],[],0,TARGET)')
  source=f'import socket\ns=socket.socket({family},socket.SOCK_DGRAM)\ntry:'+operation.replace('TARGET',repr(address))+'\nexcept OSError:pass'
  trace=out/(label+'-denied.trace')
  try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
  except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
  else:raise AssertionError(label+' external attempt not rejected')
  content=trace.read_text();assert 'ENETUNREACH' in content and '2001:db8::1' in content and 'htons(53)' in content and 'SYNTHETIC_' not in content
  report[label+'_external_attempt_rejected']=True
 # Exercise actual sendmmsg with an external sockaddr, independently of sendto.
 source='import socket,ctypes\npayload=b"SYNTHETIC_BODY_SENTINEL"\ns=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\n'+allowed_command[allowed_command.index('class Addr'):allowed_command.index("s.connect(('127.0.0.1'")]
 source=re.sub(r'socket.htons\(\d+\)','socket.htons(53)',source).replace('(ctypes.c_ubyte*4)(127,0,0,1)','(ctypes.c_ubyte*4)(198,51,100,1)').replace('==2','==-1')
 trace=out/'sendmmsg-denied.trace'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('sendmmsg external attempt not rejected')
 content=trace.read_text();assert 'sendmmsg(' in content and 'ENETUNREACH' in content and 'htons(53)' in content and 'SYNTHETIC_' not in content
 report['sendmmsg_external_attempt_rejected']=True
 definitions=allowed_command[allowed_command.index('class Addr'):allowed_command.index('address=Addr')]
 source='import socket,ctypes\npayload=b"SYNTHETIC_BODY_SENTINEL"\ns=socket.socket(socket.AF_INET6,socket.SOCK_DGRAM)\n'+definitions
 source+='\nclass Addr6(ctypes.Structure):_fields_=[("family",ctypes.c_ushort),("port",ctypes.c_ushort),("flow",ctypes.c_uint),("addr",ctypes.c_ubyte*16),("scope",ctypes.c_uint)]\n'
 source+='address=Addr6(socket.AF_INET6,socket.htons(53),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"2001:db8::1")),0)\ncontent=ctypes.create_string_buffer(payload)\niov=Iov(ctypes.cast(content,ctypes.c_void_p),len(payload))\nmessage=Msg(ctypes.cast(ctypes.pointer(address),ctypes.c_void_p),ctypes.sizeof(address),ctypes.pointer(iov),1,None,0,0)\nmessages=(MMsg*2)(MMsg(message,0),MMsg(message,0))\nassert ctypes.CDLL(None,use_errno=True).sendmmsg(s.fileno(),messages,2,0)==-1'
 trace=out/'sendmmsg6-denied.trace'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('sendmmsg6 external attempt not rejected')
 content=trace.read_text();assert 'sendmmsg(' in content and '2001:db8::1' in content and 'htons(53)' in content and 'ENETUNREACH' in content and 'SYNTHETIC_' not in content
 report['sendmmsg6_external_attempt_rejected']=True
 trace=out/'dns-denied.trace'
 source='import socket\ntry:socket.getaddrinfo("trace-control.invalid",443)\nexcept OSError:pass'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('actual DNS attempt not rejected')
 assert 'htons(53)' in trace.read_text();report['actual_dns_attempt_rejected']=True
 for mode in ['missing','empty','malformed']:
  fake=root/('synthetic-strace-'+mode)
  payload=''
  if mode=='malformed':payload='1 connect(3, {sa_family=AF_INET, malformed}, 16) = -1 ENETUNREACH\n'
  body='#!/usr/local/bin/python\nimport os,sys\nfrom pathlib import Path\nargs=sys.argv[1:]\n'
  if mode!='missing':body+='Path(args[args.index("-o")+1]).write_text('+repr(payload)+')\n'
  body+='args=args[args.index("--")+1:]\nos.execv(args[0],args)\n'
  fake.write_text(body);fake.chmod(0o700)
  try:verify_audit(environment=env,cwd=root,strace=str(fake))
  except IsolationUnavailable:report[mode+'_trace_refused']=True
  else:raise AssertionError(mode+' audit evidence accepted')
 # Partial batch: first destination is allowed, later one external.
 for family,local,external in [(socket.AF_INET,'127.0.0.1','198.51.100.1'),(socket.AF_INET6,'::1','2001:db8::1')]:
  with socket.socket(family,socket.SOCK_DGRAM) as listener:
   listener.bind((local,0));port=listener.getsockname()[1]
   definitions=allowed_command[allowed_command.index('class Addr'):allowed_command.index('address=Addr')]
   source='import socket,ctypes\npayload=b"SYNTHETIC_BODY_SENTINEL"\ns=socket.socket('+str(family)+',socket.SOCK_DGRAM)\n'+definitions
   if family==socket.AF_INET:
    source+=f'first=Addr(socket.AF_INET,socket.htons({port}),(ctypes.c_ubyte*4)(127,0,0,1),(ctypes.c_ubyte*8)())\nsecond=Addr(socket.AF_INET,socket.htons(53),(ctypes.c_ubyte*4)(198,51,100,1),(ctypes.c_ubyte*8)())\n'
   else:
    source+='class Addr6(ctypes.Structure):_fields_=[("family",ctypes.c_ushort),("port",ctypes.c_ushort),("flow",ctypes.c_uint),("addr",ctypes.c_ubyte*16),("scope",ctypes.c_uint)]\n'
    source+=f'first=Addr6(socket.AF_INET6,socket.htons({port}),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"::1")),0)\nsecond=Addr6(socket.AF_INET6,socket.htons(53),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"2001:db8::1")),0)\n'
   source+='content=ctypes.create_string_buffer(payload)\niov=Iov(ctypes.cast(content,ctypes.c_void_p),len(payload))\na=Msg(ctypes.cast(ctypes.pointer(first),ctypes.c_void_p),ctypes.sizeof(first),ctypes.pointer(iov),1,None,0,0)\nb=Msg(ctypes.cast(ctypes.pointer(second),ctypes.c_void_p),ctypes.sizeof(second),ctypes.pointer(iov),1,None,0,0)\nmessages=(MMsg*2)(MMsg(a,0),MMsg(b,0))\nresult=ctypes.CDLL(None,use_errno=True).sendmmsg(s.fileno(),messages,2,0)\nassert result==1,result'
   trace=out/('mixed-sendmmsg-'+str(family)+'.trace')
   try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
   except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
   else:raise AssertionError('later external sendmmsg destination not rejected')
   content=trace.read_text();assert external in content and 'SYNTHETIC_' not in content
   report['mixed_sendmmsg_'+str(family)+'_later_external_rejected']=True
 options=[json.loads(line)['argv'] for line in (out/'effective-strace-options.jsonl').read_text().splitlines()]
 assert options and all(argv.count('-v')==1 and argv.count('-s')==1 and argv[argv.index('-s')+1]=='0' for argv in options)
 report['verified_effective_option_invocations']=len(options)
 report['strace_sha256']=hashlib.sha256(Path('/usr/bin/strace').read_bytes()).hexdigest()
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
