import json,subprocess
from pathlib import Path
image='sha256:1cd4c89b4c62811225663ef4a6775fdfa3a6e8b5451a161c197fd1e73cbbf449'
program=r'''import json,subprocess,tempfile,time,shlex
from pathlib import Path
child="""import os,sys,tty
from pathlib import Path
tty.setraw(0)
os.write(1,b'\\x1b[?1h')
Path(sys.argv[1]).touch()
raw=os.read(0,3)
Path(sys.argv[2]).write_text(raw.hex())
"""
results=[]
with tempfile.TemporaryDirectory(prefix='review-key-packet-') as td:
 root=Path(td)
 for label in ['semantic','literal_csi']:
  sock=root/(label+'.sock');ready=root/(label+'.ready');output=root/(label+'.hex')
  args=['tmux','-f','/dev/null','-S',str(sock),'new-session','-d','-x','120','-y','40',shlex.join(['/usr/local/bin/python','-I','-S','-c',child,str(ready),str(output)])]
  subprocess.run(args,check=True,capture_output=True)
  try:
   end=time.monotonic()+3
   while not ready.exists():
    assert time.monotonic()<end
    time.sleep(.01)
   time.sleep(.1)
   keys=['Up'] if label=='semantic' else ['-l','\x1b[A']
   subprocess.run(['tmux','-S',str(sock),'send-keys','-t','0',*keys],check=True,capture_output=True)
   while not output.exists():
    assert time.monotonic()<end
    time.sleep(.01)
   results.append({'recipe':label,'hex':output.read_text()})
  finally:subprocess.run(['tmux','-S',str(sock),'kill-server'],capture_output=True)
assert results==[{'recipe':'semantic','hex':'1b4f41'},{'recipe':'literal_csi','hex':'1b5b41'}],results
print(json.dumps({'python_only_control':'application_cursor_mode','packets':results,'native_invocations':0}))
'''
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
c=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',c],capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 v=json.loads(result.stdout);Path('/tmp/task018-review-packets.json').write_text(json.dumps(v,indent=2)+'\n')
 print(json.dumps(v))
finally:
 subprocess.run(['docker','rm','--force',c],check=True,capture_output=True)
 assert set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())==before
