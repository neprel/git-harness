from pathlib import Path
import ast
root=Path(__file__).parent;s=(root/'audit-payload-control6.py').read_text()
needle=" options=[json.loads(line)['argv']"
index=s.index(needle)
addition=""" # Partial batch: first destination is allowed, later one external.
 for family,local,external in [(socket.AF_INET,'127.0.0.1','198.51.100.1'),(socket.AF_INET6,'::1','2001:db8::1')]:
  with socket.socket(family,socket.SOCK_DGRAM) as listener:
   listener.bind((local,0));port=listener.getsockname()[1]
   definitions=allowed_command[allowed_command.index('class Addr'):allowed_command.index('address=Addr')]
   source='import socket,ctypes\\npayload=b"SYNTHETIC_BODY_SENTINEL"\\ns=socket.socket('+str(family)+',socket.SOCK_DGRAM)\\n'+definitions
   if family==socket.AF_INET:
    source+=f'first=Addr(socket.AF_INET,socket.htons({port}),(ctypes.c_ubyte*4)(127,0,0,1),(ctypes.c_ubyte*8)())\\nsecond=Addr(socket.AF_INET,socket.htons(53),(ctypes.c_ubyte*4)(198,51,100,1),(ctypes.c_ubyte*8)())\\n'
   else:
    source+='class Addr6(ctypes.Structure):_fields_=[("family",ctypes.c_ushort),("port",ctypes.c_ushort),("flow",ctypes.c_uint),("addr",ctypes.c_ubyte*16),("scope",ctypes.c_uint)]\\n'
    source+=f'first=Addr6(socket.AF_INET6,socket.htons({port}),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"::1")),0)\\nsecond=Addr6(socket.AF_INET6,socket.htons(53),0,(ctypes.c_ubyte*16)(*socket.inet_pton(socket.AF_INET6,"2001:db8::1")),0)\\n'
   source+='content=ctypes.create_string_buffer(payload)\\niov=Iov(ctypes.cast(content,ctypes.c_void_p),len(payload))\\na=Msg(ctypes.cast(ctypes.pointer(first),ctypes.c_void_p),ctypes.sizeof(first),ctypes.pointer(iov),1,None,0,0)\\nb=Msg(ctypes.cast(ctypes.pointer(second),ctypes.c_void_p),ctypes.sizeof(second),ctypes.pointer(iov),1,None,0,0)\\nmessages=(MMsg*2)(MMsg(a,0),MMsg(b,0))\\nresult=ctypes.CDLL(None,use_errno=True).sendmmsg(s.fileno(),messages,2,0)\\nassert result==1,result'
   trace=out/('mixed-sendmmsg-'+str(family)+'.trace')
   try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
   except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
   else:raise AssertionError('later external sendmmsg destination not rejected')
   content=trace.read_text();assert external in content and 'SYNTHETIC_' not in content
   report['mixed_sendmmsg_'+str(family)+'_later_external_rejected']=True
"""
s=s[:index]+addition+s[index:];ast.parse(s);(root/'audit-payload-control7.py').write_text(s)
