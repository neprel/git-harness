from pathlib import Path
import ast
root=Path(__file__).parent;s=(root/'audit-payload-control4.py').read_text()
needle="assert libc.sendmmsg(s.fileno(),messages,2,0)==2\n"
addition="""s.connect(('127.0.0.1',{v4.getsockname()[1]}))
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
"""
assert needle in s;s=s.replace(needle,needle+addition,1)
# Negative IPv4 sendmmsg source needs only the first unconnected case.
s=s.replace("allowed_command[allowed_command.index('class Addr'):]", "allowed_command[allowed_command.index('class Addr'):allowed_command.index(\"s.connect(('127.0.0.1'\")]",1)
needle="  report['effective_trace_options']=['-v','-s','0']"
addition="""  assert 'msg_name=NULL' in text
  assert re.search(r'sendmmsg\\(\\d+, \\[{msg_hdr={msg_name={sa_family=AF_INET6,',text)
  for line in text.splitlines():
   for quoted in re.finditer(r'"(?:\\\\.|[^"\\\\])*"',line):
    prefix=line[:quoted.start()]
    if prefix.endswith(('inet_addr(','inet_pton(AF_INET6, ','sun_path=')):continue
    assert quoted.group()=='""','nonempty payload byte in trace'
  report['all_nonaddress_quoted_payloads_empty']=True
  report['connected_and_unconnected_ipv4_ipv6_message_arrays']=True
"""
assert needle in s;s=s.replace(needle,addition+needle,1)
# Add an actual unconnected IPv6 sendmmsg negative.
needle=" trace=out/'dns-denied.trace'"
addition=""" definitions=allowed_command[allowed_command.index('class Addr'):allowed_command.index('address=Addr')]
 source='import socket,ctypes\\npayload=b"SYNTHETIC_BODY_SENTINEL"\\ns=socket.socket(socket.AF_INET6,socket.SOCK_DGRAM)\\n'+definitions
 source+='\\nclass Addr6(ctypes.Structure):_fields_=[("family",ctypes.c_ushort),("port",ctypes.c_ushort),("flow",ctypes.c_uint),("addr",ctypes.c_ubyte*16),("scope",ctypes.c_uint)]\\n'
 source+='address=Addr6(socket.AF_INET6,socket.htons(53),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"2001:db8::1")),0)\\ncontent=ctypes.create_string_buffer(payload)\\niov=Iov(ctypes.cast(content,ctypes.c_void_p),len(payload))\\nmessage=Msg(ctypes.cast(ctypes.pointer(address),ctypes.c_void_p),ctypes.sizeof(address),ctypes.pointer(iov),1,None,0,0)\\nmessages=(MMsg*2)(MMsg(message,0),MMsg(message,0))\\nassert ctypes.CDLL(None,use_errno=True).sendmmsg(s.fileno(),messages,2,0)==-1'
 trace=out/'sendmmsg6-denied.trace'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('sendmmsg6 external attempt not rejected')
 content=trace.read_text();assert 'sendmmsg(' in content and '2001:db8::1' in content and 'htons(53)' in content and 'ENETUNREACH' in content and 'SYNTHETIC_' not in content
 report['sendmmsg6_external_attempt_rejected']=True
"""
assert needle in s;s=s.replace(needle,addition+needle,1)
ast.parse(s);(root/'audit-payload-control5.py').write_text(s)
