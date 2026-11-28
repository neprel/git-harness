from pathlib import Path
import ast
root=Path(__file__).parent;s=(root/'audit-payload-control2.py').read_text()
s=s.replace('import hashlib,json,socket,sys,tempfile','import hashlib,json,socket,sys,tempfile,re',1)
s=s.replace("payload=b'SYNTHETIC_BUFFER_PAYLOAD_CONTROL'", "payload=b'Authorization: Basic SYNTHETIC_HEADER_SENTINEL\\\\r\\\\n\\\\r\\\\nSYNTHETIC_BODY_SENTINEL'",1)
s=s.replace("t.sendto(payload,('::1',{v6.getsockname()[1]}))", "t.sendto(payload,('::1',{v6.getsockname()[1]}))\nt.sendmsg([payload],[],0,('::1',{v6.getsockname()[1]}))",1)
needle="  report['payload_hidden_and_ipv4_ipv6_sendto_sendmsg_sendmmsg_decoded']=True"
s=s.replace(needle,"""  assert 'SYNTHETIC_HEADER_SENTINEL' not in text and 'SYNTHETIC_BODY_SENTINEL' not in text
  assert re.search(r'^\\d+\\s+sendto\\(\\d+,',text,re.M)
  assert f'sin_port=htons({v4.getsockname()[1]})' in text and f'sin6_port=htons({v6.getsockname()[1]})' in text
"""+needle,1)
needle=" report['result']='passed'"
addition=""" for label,family,address in [('connect6',socket.AF_INET6,('2001:db8::1',53)),('sendto6',socket.AF_INET6,('2001:db8::1',53)),('sendmsg6',socket.AF_INET6,('2001:db8::1',53))]:
  operation='s.connect(TARGET)' if label=='connect6' else ('s.sendto(b"SYNTHETIC_HEADER_SENTINEL",TARGET)' if label=='sendto6' else 's.sendmsg([b"SYNTHETIC_BODY_SENTINEL"],[],0,TARGET)')
  source=f'import socket\\ns=socket.socket({family},socket.SOCK_DGRAM)\\ntry:'+operation.replace('TARGET',repr(address))+'\\nexcept OSError:pass'
  trace=out/(label+'-denied.trace')
  try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
  except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
  else:raise AssertionError(label+' external attempt not rejected')
  content=trace.read_text();assert 'ENETUNREACH' in content and '2001:db8::1' in content and 'htons(53)' in content and 'SYNTHETIC_' not in content
  report[label+'_external_attempt_rejected']=True
 # Exercise actual sendmmsg with an external sockaddr, independently of sendto.
 source='import socket,ctypes\\npayload=b"SYNTHETIC_BODY_SENTINEL"\\ns=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)\\n'+command[command.index('class Addr'):]
 source=source.replace(f'socket.htons({v4.getsockname()[1]})','socket.htons(53)').replace('(ctypes.c_ubyte*4)(127,0,0,1)','(ctypes.c_ubyte*4)(198,51,100,1)').replace('==2','==-1')
 trace=out/'sendmmsg-denied.trace'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('sendmmsg external attempt not rejected')
 content=trace.read_text();assert 'sendmmsg(' in content and 'ENETUNREACH' in content and 'htons(53)' in content and 'SYNTHETIC_' not in content
 report['sendmmsg_external_attempt_rejected']=True
 trace=out/'dns-denied.trace'
 source='import socket\\ntry:socket.getaddrinfo("trace-control.invalid",443)\\nexcept OSError:pass'
 try:run_audited_client([sys.executable,'-c',source],environment=env,cwd=root,trace=trace,strace=str(wrapper),timeout=15)
 except IsolationUnavailable as error:assert str(error)=='native client attempted non-loopback connection'
 else:raise AssertionError('actual DNS attempt not rejected')
 assert 'htons(53)' in trace.read_text();report['actual_dns_attempt_rejected']=True
 for mode in ['missing','empty','malformed']:
  fake=root/('synthetic-strace-'+mode)
  payload=''
  if mode=='malformed':payload='1 connect(3, {sa_family=AF_INET, malformed}, 16) = -1 ENETUNREACH\\n'
  body='#!/usr/local/bin/python\\nimport os,sys\\nfrom pathlib import Path\\nargs=sys.argv[1:]\\n'
  if mode!='missing':body+='Path(args[args.index("-o")+1]).write_text('+repr(payload)+')\\n'
  body+='args=args[args.index("--")+1:]\\nos.execv(args[0],args)\\n'
  fake.write_text(body);fake.chmod(0o700)
  try:verify_audit(environment=env,cwd=root,strace=str(fake))
  except IsolationUnavailable:report[mode+'_trace_refused']=True
  else:raise AssertionError(mode+' audit evidence accepted')
"""
assert needle in s;s=s.replace(needle,addition+needle,1)
ast.parse(s);(root/'audit-payload-control3.py').write_text(s)
