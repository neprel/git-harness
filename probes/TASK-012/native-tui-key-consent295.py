"""Pinned Claude version/help and bare-print local-provider smoke, no delivery."""
import hashlib,json,shutil,sys,uuid
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,run_audited_client,verify_audit,verify_isolation
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
output=Path('/evidence');output.mkdir();report={'audited_root_invocations':0,'scope':'fresh interactive onboarding observation only; interrupted; no lifecycle claim'}
try:
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['claude'];client=record['executable']
 assert record['version']=='2.1.295' and hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']
 report['client']={k:record[k] for k in ['version','sha256','lock_sha256','architecture','elf_machine']}
 root=Path('/tmp/first-claude');root.mkdir();workspace=Workspace(root);environment=workspace.environment
 environment.update(PATH=manifest['node']['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',ANTHROPIC_API_KEY='local-dummy',DISABLE_TELEMETRY='1',DISABLE_ERROR_REPORTING='1',DISABLE_AUTOUPDATER='1',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')
 report['audit_control']=verify_audit(environment=environment,cwd=workspace.work,strace='/usr/bin/strace')
 def invoke(name,argv):
  report['audited_root_invocations']+=1
  result=run_audited_client(([sys.executable,'/tmp/pty-controller.py',client,*argv] if name=='print' else [client,*argv]),environment=environment,cwd=workspace.work,trace=output/(name+'.trace'),strace='/usr/bin/strace',timeout=40)
  (output/(name+'.stdout')).write_bytes(result.stdout);(output/(name+'.stderr')).write_bytes(result.stderr);report[name]={'exit':result.returncode}
  return result
 Path('/tmp/pty-controller.py').write_text('"""Observe fresh private native onboarding, then interrupt; no trust-state writes."""\nimport errno,fcntl,json,os,pty,re,select,signal,struct,sys,termios,time\nfrom pathlib import Path\nclient=sys.argv[1];arguments=sys.argv[2:];pid,master=pty.fork()\nif pid==0:os.execv(client,[client,*arguments])\nfcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack(\'HHHH\',40,120,0,0))\ntranscript=bytearray();started=time.monotonic();status=None;interrupted=False;theme_seen=None;theme_selected=False;api_seen=None;api_selected=None;api_confirmed=False\ntry:\n while time.monotonic()-started<12:\n  if theme_seen is not None and not theme_selected and time.monotonic()-theme_seen>.4:\n   os.write(master,b\'\\r\');theme_selected=True\n  if api_seen is not None and api_selected is None and time.monotonic()-api_seen>.4:\n   os.write(master,b\'\\x1b[A\');api_selected=time.monotonic()\n  if api_selected is not None and not api_confirmed and time.monotonic()-api_selected>.4:\n   os.write(master,b\'\\r\');api_confirmed=True\n  if time.monotonic()-started>6 and not interrupted:\n   os.write(master,b\'\\x03\');interrupted=True\n  if select.select([master],[],[],.1)[0]:\n   try:chunk=os.read(master,65536)\n   except OSError as error:\n    if error.errno==errno.EIO:break\n    raise\n   if not chunk:break\n   transcript.extend(chunk)\n   plain=re.sub(r\'\\x1b\\[[0-?]*[ -/]*[@-~]\',\'\',transcript.decode(\'utf8\',\'replace\'))\n   compact=re.sub(r\'\\s+\',\'\',plain)\n   if \'DoyouwanttousethisAPIkey?\' in compact and api_seen is None:api_seen=time.monotonic()\n   if \'Choosethetextstyle\' in compact and theme_seen is None:theme_seen=time.monotonic()\n   if b\'\\x1b[6n\' in chunk:os.write(master,b\'\\x1b[1;1R\')\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\nfinally:\n if status is None:\n  try:os.killpg(pid,signal.SIGKILL)\n  except ProcessLookupError:pass\n  _,status=os.waitpid(pid,0)\n os.close(master)\n Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n Path(\'/evidence/tui-controller.json\').write_text(json.dumps({\'pid\':pid,\'arguments\':arguments,\'exit\':os.waitstatus_to_exitcode(status),\'interrupted_after_initial_observation\':interrupted,\'normal_default_theme_selected\':theme_selected,\'normal_own_test_api_key_confirmed\':api_confirmed},indent=2)+\'\\n\')\n')
 version=invoke('version',['--version']);assert version.returncode==0 and version.stdout.strip().startswith(b'2.1.295 '),version.stdout
 help_result=invoke('help',['--help']);assert help_result.returncode==0
 native_id=str(uuid.uuid4());report['session_id']=native_id
 # The pinned TUI actually sends HEAD / to its configured local gateway.
 from tests.support.offline_provider import Handler
 heads=[]
 def local_head(self):
  heads.append({'path':self.path,'server_address':self.server.server_address})
  if self.path != '/':
   self.reject(404,'unknown_head_path');return
  self.body(b'', 'application/json', 200)
 Handler.do_HEAD=local_head
 with offline_provider(steps=(Step(text='TASK012_FIXED_REPLY'),)) as provider:
  environment['ANTHROPIC_BASE_URL']=provider.url
  Path(environment['CLAUDE_CONFIG_DIR'],'settings.json').write_text(json.dumps({'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url}))
  report['test_user_gateway_settings']={'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url,'scope':'private user settings only; no auth/onboarding state'}
  try:
   result=invoke('print',['--strict-mcp-config','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--no-chrome','TASK012_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);report['local_head_requests']=heads;provider.assert_clean()
  assert result.returncode==0
  report['onboarding']=json.loads((output/'tui-controller.json').read_text())
  report['initial_ui_captured_bytes']=(output/'tui-output.bin').stat().st_size
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
