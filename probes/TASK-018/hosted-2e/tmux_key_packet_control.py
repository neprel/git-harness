"""Actual private Python PTYs compare tmux symbolic Up and accepted CSI Up; Native0."""
import json
import subprocess
from pathlib import Path

probe=Path.cwd().parent/'probes/TASK-018/hosted-2e'
image=json.loads((probe/'consent-trigger-late-image.json').read_text())['image']
program=r'''
import json,subprocess,sys,time,shlex
from pathlib import Path
results=[]
for label,keys in [('symbolic',['Up']),('accepted_csi',['-l','\x1b[A'])]:
 root=Path('/tmp')/label;root.mkdir()
 child="import os,tty;from pathlib import Path;tty.setraw(0);os.write(1,b'\\x1b[?1h');Path("+repr(str(root/'ready'))+").touch();raw=os.read(0,3);Path("+repr(str(root/'packet'))+").write_text(raw.hex())"
 command=['tmux','-S',str(root/'socket')]
 subprocess.run([*command,'new-session','-d','-x','120','-y','40',shlex.join([sys.executable,'-I','-S','-c',child])],check=True,capture_output=True)
 try:
  end=time.monotonic()+3
  while not (root/'ready').exists() and time.monotonic()<end:time.sleep(.01)
  assert (root/'ready').exists();time.sleep(.05)
  subprocess.run([*command,'send-keys','-t','%0',*keys],check=True,capture_output=True)
  while not (root/'packet').exists() and time.monotonic()<end:time.sleep(.01)
  packet=(root/'packet').read_text();results.append({'fixture':label,'packet_hex':packet})
 finally:subprocess.run([*command,'kill-server'],capture_output=True)
assert results[1]['packet_hex']=='1b5b41'
print(json.dumps({'native_invocations':0,'application_cursor_mode':True,'controls':results}))
'''
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 facts=json.loads(result.stdout);(probe/'tmux-key-packet-control.json').write_text(json.dumps(facts,indent=2)+'\n');print(json.dumps(facts))
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 missing=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert missing.returncode==1 and 'no such object' in missing.stderr.lower()
