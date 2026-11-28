"""Pinned Claude version/help and bare-print local-provider smoke, no delivery."""
import hashlib,json,shutil,sys,uuid
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,run_audited_client,verify_audit,verify_isolation
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
output=Path('/evidence');output.mkdir();report={'audited_root_invocations':0,'scope':'native TUI fixed turn and normal exit plus recorder hooks only; no adapter acceptance'}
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
 Path('/tmp/pty-controller.py').write_text('"""Normal private theme/key/security/folder consent, fixed turn, native /exit."""\nimport errno,fcntl,json,os,pty,re,select,signal,struct,sys,termios,time\nfrom pathlib import Path\nclient=sys.argv[1];arguments=sys.argv[2:];native_id=arguments[arguments.index(\'--session-id\')+1]\npid,master=pty.fork()\nif pid==0:os.execv(client,[client,*arguments])\nfcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack(\'HHHH\',40,120,0,0))\ntranscript=bytearray();started=time.monotonic();status=None\nstate={\'pid\':pid,\'arguments\':arguments,\'actions\':[],\'forced_kill\':False}\nseen={};done=set();api_up=None;trust_up=None;quit_at=None;reply_at=None\n\ndef action(name,value):\n os.write(master,value);state[\'actions\'].append(name)\n\n\ndef completed():\n for path in Path(os.environ[\'CLAUDE_CONFIG_DIR\']).glob(\'projects/**/*.jsonl\'):\n  if path.stem!=native_id:continue\n  for line in path.read_bytes().splitlines():\n   try:r=json.loads(line)\n   except ValueError:continue\n   m=r.get(\'message\',{})\n   if r.get(\'type\')==\'assistant\' and m.get(\'stop_reason\')==\'end_turn\' and \'TASK012_FIXED_REPLY\' in json.dumps(m.get(\'content\')):return True\n return False\n\ntry:\n while time.monotonic()-started<25:\n  now=time.monotonic()\n  if \'theme\' in seen and \'theme\' not in done and now-seen[\'theme\']>.4:\n   action(\'normal-default-theme\',b\'\\r\');done.add(\'theme\')\n  if \'key\' in seen and api_up is None and now-seen[\'key\']>.4:\n   action(\'select-own-local-api-key-Yes\',b\'\\x1b[A\');api_up=time.monotonic()\n  if api_up is not None and \'key\' not in done and now-api_up>.4:\n   action(\'confirm-own-local-api-key\',b\'\\r\');done.add(\'key\')\n  if \'security\' in seen and \'security\' not in done and now-seen[\'security\']>.4:\n   action(\'acknowledge-native-security-notes\',b\'\\r\');done.add(\'security\')\n  if \'trust-default-yes\' in seen and \'trust\' not in done and now-seen[\'trust-default-yes\']>.4:\n   action(\'trust-only-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if \'trust-default-no\' in seen and trust_up is None and now-seen[\'trust-default-no\']>.4:\n   action(\'select-trust-generated-private-workspace\',b\'\\x1b[A\');trust_up=time.monotonic()\n  if trust_up is not None and \'trust\' not in done and now-trust_up>.4:\n   action(\'confirm-trust-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if reply_at is None and b\'TASK012_FIXED_REPLY\' in transcript and completed():reply_at=time.monotonic()\n  if reply_at is not None and quit_at is None and now-reply_at>.8:\n   action(\'type-native-exit-command\',b\'/exit\');quit_at=time.monotonic()\n  if quit_at is not None and \'quit\' not in done and now-quit_at>.4:\n   action(\'submit-native-exit-command\',b\'\\r\');done.add(\'quit\')\n  if select.select([master],[],[],.1)[0]:\n   try:chunk=os.read(master,65536)\n   except OSError as error:\n    if error.errno==errno.EIO:break\n    raise\n   if not chunk:break\n   transcript.extend(chunk)\n   plain=re.sub(r\'\\x1b\\[[0-?]*[ -/]*[@-~]\',\'\',transcript.decode(\'utf8\',\'replace\'))\n   compact=re.sub(r\'\\s+\',\'\',plain)\n   for name,match in [(\'theme\',\'Choosethetextstyle\'),(\'key\',\'DoyouwanttousethisAPIkey?\'),(\'security\',\'Securitynotes:\')]:\n    if match in compact and name not in seen:seen[name]=time.monotonic()\n   if str(Path.cwd()) in compact and \'Yes,Itrustthisfolder\' in compact:\n    if any(marker in compact for marker in [\'❯1.Yes,Itrustthisfolder\',\'❯Yes,Itrustthisfolder\']):seen.setdefault(\'trust-default-yes\',time.monotonic())\n    elif \'❯2.No\' in compact or \'❯No\' in compact:seen.setdefault(\'trust-default-no\',time.monotonic())\n   if b\'\\x1b[6n\' in chunk:os.write(master,b\'\\x1b[1;1R\')\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\nfinally:\n if status is None:\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value\n  else:\n   try:os.killpg(pid,signal.SIGKILL);state[\'forced_kill\']=True\n   except ProcessLookupError:pass\n   _,status=os.waitpid(pid,0)\n os.close(master)\n state.update(exit=os.waitstatus_to_exitcode(status),normal_quit_submitted=\'quit\' in done,completed_fixed_turn=reply_at is not None,onboarding_seen=sorted(seen))\n Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n Path(\'/evidence/tui-controller.json\').write_text(json.dumps(state,indent=2)+\'\\n\')\n')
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
  Path('/tmp/hook-recorder.py').write_text("import json,os,sys,time\nfrom pathlib import Path\npayload=json.load(sys.stdin)\nancestors=[];pid=os.getpid()\nfor _ in range(10):\n p=Path('/proc')/str(pid)\n try:\n  stat=p.joinpath('stat').read_text().rsplit(')',1)[1].split()\n  ancestors.append({'pid':pid,'ppid':int(stat[1]),'start_ticks':stat[19],'exe':os.readlink(p/'exe'),'argv':p.joinpath('cmdline').read_bytes().decode().split('\\0')})\n  pid=int(stat[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={'payload':payload,'ancestors':ancestors,'identity_environment':{key:os.environ.get(key) for key in ['CLAUDE_CODE_SESSION_ID','CLAUDE_ENV_FILE','CLAUDE_PROJECT_DIR']},'boot':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'monotonic_ns':time.monotonic_ns()}\nwith Path('/evidence/native-hooks.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\\n')\n")
  project=workspace.work/'.claude';project.mkdir()
  project.joinpath('settings.json').write_text(json.dumps({'hooks':{event:[{'hooks':[{'type':'command','command':'/usr/local/bin/python /tmp/hook-recorder.py','timeout':3}]}] for event in ['SessionStart','SessionEnd']}}))
  try:
   result=invoke('print',['--strict-mcp-config','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--no-chrome','TASK012_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);report['local_head_requests']=heads;provider.assert_clean()
  assert result.returncode==0
  report['onboarding']=json.loads((output/'tui-controller.json').read_text())
  assert report['onboarding']['exit']==0 and not report['onboarding']['forced_kill'] and report['onboarding']['completed_fixed_turn'] and report['onboarding']['normal_quit_submitted']
  report['hook_events']=[json.loads(line)['payload'] for line in (output/'native-hooks.jsonl').read_text().splitlines()]
  assert [record['hook_event_name'] for record in report['hook_events']]==['SessionStart','SessionEnd']
  assert all(record['session_id']==native_id and record['cwd']==str(workspace.work) for record in report['hook_events'])
  report['initial_ui_captured_bytes']=(output/'tui-output.bin').stat().st_size
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
