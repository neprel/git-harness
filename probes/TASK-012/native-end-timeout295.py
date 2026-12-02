"""Pinned Claude version/help and bare-print local-provider smoke, no delivery."""
import hashlib,json,shutil,sys,uuid,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,run_audited_client,verify_audit,verify_isolation
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
output=Path('/evidence');output.mkdir();report={'audited_root_invocations':0,'scope':'native TUI fixed turn and normal exit plus recorder hooks only; no adapter acceptance'}
proxy=None;proxy_thread=None;proxy_requests=[]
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
  result=run_audited_client(([sys.executable,'/tmp/pty-controller.py',client,*argv] if name=='print' else [client,*argv]),environment=environment,cwd=workspace.work,trace=output/(name+'.trace'),strace='/usr/bin/strace',timeout=60)
  (output/(name+'.stdout')).write_bytes(result.stdout);(output/(name+'.stderr')).write_bytes(result.stderr);report[name]={'exit':result.returncode}
  return result
 Path('/tmp/pty-controller.py').write_text('"""Normal private theme/key/security/folder consent, fixed turn, native /exit."""\nimport errno,fcntl,hashlib,json,os,pty,re,select,shutil,signal,struct,subprocess,sys,termios,time\nfrom pathlib import Path\nclient=sys.argv[1];arguments=sys.argv[2:];native_id=arguments[arguments.index(\'--session-id\')+1]\npid,master=pty.fork()\nif pid==0:os.execv(client,[client,*arguments])\nfcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack(\'HHHH\',40,120,0,0))\ntranscript=bytearray();started=time.monotonic();status=None\nstate={\'pid\':pid,\'arguments\':arguments,\'actions\':[],\'forced_kill\':False}\nseen={};done=set();api_up=None;trust_up=None;quit_at=None;reply_at=None\n\ndef action(name,value):\n os.write(master,value);state[\'actions\'].append(name)\n\n\ndef hooks():\n path=Path(\'/evidence/native-hooks.jsonl\')\n if not path.exists():return []\n return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b\'\\n\')]\n\ndef turns():\n result=[]\n for path in Path(os.environ[\'CLAUDE_CONFIG_DIR\']).glob(\'projects/**/*.jsonl\'):\n  for line in path.read_bytes().splitlines(keepends=True):\n   if not line.endswith(b\'\\n\'):continue\n   row=json.loads(line);message=row.get(\'message\',{})\n   if row.get(\'type\')==\'assistant\' and message.get(\'model\')!=\'<synthetic>\' and message.get(\'stop_reason\')==\'end_turn\' and \'TASK012_FIXED_REPLY\' in json.dumps(message.get(\'content\')):\n    result.append({\'session_id\':path.stem,\'uuid\':row[\'uuid\']})\n return result\n\ndef snapshot(label):\n home=Path(os.environ[\'CLAUDE_CONFIG_DIR\'])\n count=lambda:json.loads(Path(\'/evidence/provider-count.json\').read_text())[\'requests\']\n before=count();before_hooks=len(hooks());before_files=len(list(home.glob(\'projects/**/*.jsonl\')))\n command=subprocess.run([client,\'agents\',\'--json\'],capture_output=True,text=True,timeout=6)\n after=count();after_hooks=len(hooks())\n record={\'exit\':command.returncode,\'stderr\':command.stderr,\'provider_counts\':[before,after],\'hook_counts\':[before_hooks,after_hooks],\'transcript_counts\':[before_files,len(list(home.glob(\'projects/**/*.jsonl\')))],\'hooks\': [row[\'payload\'] for row in hooks()]}\n assert command.returncode==0\n rows=json.loads(command.stdout);assert isinstance(rows,list)\n allowed={\'pid\',\'cwd\',\'kind\',\'startedAt\',\'sessionId\',\'name\',\'status\'}\n record[\'rows\']=[{key:value for key,value in row.items() if key in allowed} for row in rows]\n matching=[row for row in record[\'rows\'] if row.get(\'pid\')==pid]\n assert len(matching)==1 and matching[0][\'cwd\']==str(Path.cwd()) and matching[0][\'kind\']==\'interactive\'\n record[\'native_process_start_ticks\']=Path(\'/proc\',str(pid),\'stat\').read_text().rsplit(\')\',1)[1].split()[19]\n record[\'private_client_paths\']=[str(path.relative_to(home)) for path in home.rglob(\'*\') if path.is_file()]\n state.setdefault(\'phases\',{})[label]=record\n assert before==after and before_hooks==after_hooks and record[\'transcript_counts\'][0]==record[\'transcript_counts\'][1]\n return matching[0]\n\nstage=\'first\';ready_at=None;command_at=None;command_text=None;clear_id=None\n\ndef issue(text,label):\n global command_at,command_text\n action(\'type-\'+label,text.encode());command_at=time.monotonic();command_text=text\n\ntry:\n while time.monotonic()-started<45:\n  now=time.monotonic()\n  if \'theme\' in seen and \'theme\' not in done and now-seen[\'theme\']>.4:\n   action(\'normal-default-theme\',b\'\\r\');done.add(\'theme\')\n  if \'key\' in seen and api_up is None and now-seen[\'key\']>.4:\n   action(\'select-own-local-api-key-Yes\',b\'\\x1b[A\');api_up=time.monotonic()\n  if api_up is not None and \'key\' not in done and now-api_up>.4:\n   action(\'confirm-own-local-api-key\',b\'\\r\');done.add(\'key\')\n  if \'security\' in seen and \'security\' not in done and now-seen[\'security\']>.4:\n   action(\'acknowledge-native-security-notes\',b\'\\r\');done.add(\'security\')\n  if \'trust-default-yes\' in seen and \'trust\' not in done and now-seen[\'trust-default-yes\']>.4:\n   action(\'trust-only-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if \'trust-default-no\' in seen and trust_up is None and now-seen[\'trust-default-no\']>.4:\n   action(\'select-trust-generated-private-workspace\',b\'\\x1b[A\');trust_up=time.monotonic()\n  if trust_up is not None and \'trust\' not in done and now-trust_up>.4:\n   action(\'confirm-trust-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if command_at is not None and now-command_at>.4:\n   action(\'submit-phase-command\',b\'\\r\')\n   if command_text==\'/exit\':done.add(\'quit\')\n   command_at=None\n  completed_turns=turns()\n  stops=[row for row in hooks() if row[\'payload\'].get(\'hook_event_name\')==\'Stop\']\n  if stage==\'first\' and len(completed_turns)>=1 and len(stops)>=1:\n   ready_at=ready_at or time.monotonic()\n   if now-ready_at>.5:\n    current=snapshot(\'after-first-turn\');assert current[\'sessionId\']==native_id\n    issue(\'/clear\',\'clear\');stage=\'clear-wait\';ready_at=None\n  elif stage==\'clear-wait\':\n   starts=[row[\'payload\'] for row in hooks() if row[\'payload\'].get(\'hook_event_name\')==\'SessionStart\' and row[\'payload\'].get(\'source\')==\'clear\']\n   if starts and command_at is None:\n    clear_id=starts[-1][\'session_id\'];assert clear_id!=native_id\n    ready_at=ready_at or time.monotonic()\n    if now-ready_at>.4:\n     current=snapshot(\'after-clear-before-turn\');assert current[\'sessionId\']==clear_id\n     issue(\'TASK012_AFTER_CLEAR\',\'second-prompt\');stage=\'second\';ready_at=None\n  elif stage==\'second\' and len(completed_turns)>=2 and len(stops)>=2:\n   ready_at=ready_at or time.monotonic()\n   if now-ready_at>.5:\n    current=snapshot(\'after-second-turn\');assert current[\'sessionId\']==clear_id\n    issue(\'/resume \'+native_id,\'resume-original-id\');stage=\'resume-wait\';ready_at=None\n  elif stage==\'resume-wait\' and command_at is None:\n   starts=[row[\'payload\'] for row in hooks() if row[\'payload\'].get(\'hook_event_name\')==\'SessionStart\' and row[\'payload\'].get(\'source\')==\'resume\']\n   if starts:\n    assert starts[-1][\'session_id\']==native_id\n    ready_at=ready_at or time.monotonic()\n    if now-ready_at>.4:\n     current=snapshot(\'after-resume-before-turn\');assert current[\'sessionId\']==native_id\n     issue(\'TASK012_AFTER_RESUME\',\'third-prompt\');stage=\'third\';ready_at=None\n  elif stage==\'third\' and len(completed_turns)>=3 and len(stops)>=3:\n   ready_at=ready_at or time.monotonic()\n   if now-ready_at>.5:\n    current=snapshot(\'after-third-turn\');assert current[\'sessionId\']==native_id\n    reply_at=time.monotonic();issue(\'/exit\',\'exit\');stage=\'exiting\'\n  if select.select([master],[],[],.1)[0]:\n   try:chunk=os.read(master,65536)\n   except OSError as error:\n    if error.errno==errno.EIO:break\n    raise\n   if not chunk:break\n   transcript.extend(chunk)\n   plain=re.sub(r\'\\x1b\\[[0-?]*[ -/]*[@-~]\',\'\',transcript.decode(\'utf8\',\'replace\'))\n   compact=re.sub(r\'\\s+\',\'\',plain)\n   for name,match in [(\'theme\',\'Choosethetextstyle\'),(\'key\',\'DoyouwanttousethisAPIkey?\'),(\'security\',\'Securitynotes:\')]:\n    if match in compact and name not in seen:seen[name]=time.monotonic()\n   if str(Path.cwd()) in compact and \'Yes,Itrustthisfolder\' in compact:\n    compact=compact[compact.rfind(\'Accessingworkspace:\'):]\n    if any(marker in compact for marker in [\'❯1.Yes,Itrustthisfolder\',\'❯Yes,Itrustthisfolder\']):seen.setdefault(\'trust-default-yes\',time.monotonic())\n    elif \'❯2.No\' in compact or \'❯No\' in compact:seen.setdefault(\'trust-default-no\',time.monotonic())\n   if b\'\\x1b[6n\' in chunk:os.write(master,b\'\\x1b[1;1R\')\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\nfinally:\n if status is None:\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value\n  else:\n   try:os.killpg(pid,signal.SIGKILL);state[\'forced_kill\']=True\n   except ProcessLookupError:pass\n   _,status=os.waitpid(pid,0)\n os.close(master)\n state.update(exit=os.waitstatus_to_exitcode(status),normal_quit_submitted=\'quit\' in done,completed_fixed_turn=reply_at is not None,onboarding_seen=sorted(seen),stage=stage,clear_session_id=clear_id,completed_turns=turns(),hooks_after_exit=[row[\'payload\'] for row in hooks()])\n folder=Path(\'/evidence/native-transcripts\');folder.mkdir()\n for path in Path(os.environ[\'CLAUDE_CONFIG_DIR\']).glob(\'projects/**/*.jsonl\'):\n  shutil.copyfile(path,folder/path.name)\n Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n Path(\'/evidence/tui-controller.json\').write_text(json.dumps(state,indent=2)+\'\\n\')\n')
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
 original_messages=Handler._messages
 def count_messages(self,request,step,sequence):
  (output/'provider-count.json').write_text(json.dumps({'requests':len(self.server.requests)}))
  return original_messages(self,request,step,sequence)
 Handler._messages=count_messages
 (output/'provider-count.json').write_text(json.dumps({'requests':0}))
 class RejectProxy(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def reject_local(self):
   proxy_requests.append({'method':self.command,'destination':self.path,'status':503,'action':'no_resolution_forwarding_or_tunnel'})
   self.send_error(503,'private offline rejecting proxy')
  do_CONNECT=reject_local
  do_GET=reject_local
  do_POST=reject_local
  do_HEAD=reject_local
 proxy=ThreadingHTTPServer(('127.0.0.1',0),RejectProxy)
 proxy_thread=threading.Thread(target=proxy.serve_forever,daemon=True);proxy_thread.start()
 proxy_url=f'http://127.0.0.1:{proxy.server_port}'
 environment.update(HTTP_PROXY=proxy_url,HTTPS_PROXY=proxy_url,ALL_PROXY=proxy_url,http_proxy=proxy_url,https_proxy=proxy_url,all_proxy=proxy_url,NO_PROXY='127.0.0.1,localhost,::1',no_proxy='127.0.0.1,localhost,::1',CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL='1')
 with offline_provider(steps=(Step(text='TASK012_FIXED_REPLY'),)*8) as provider:
  environment['ANTHROPIC_BASE_URL']=provider.url
  Path(environment['CLAUDE_CONFIG_DIR'],'settings.json').write_text(json.dumps({'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url}))
  report['test_user_gateway_settings']={'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url,'scope':'private user settings only; no auth/onboarding state'}
  Path('/tmp/hook-recorder.py').write_text('import json,os,sys,time\nfrom pathlib import Path\npayload=json.load(sys.stdin)\nancestors=[];pid=os.getpid()\nfor _ in range(10):\n p=Path(\'/proc\')/str(pid)\n try:\n  stat=p.joinpath(\'stat\').read_text().rsplit(\')\',1)[1].split()\n  ancestors.append({\'pid\':pid,\'ppid\':int(stat[1]),\'start_ticks\':stat[19],\'exe\':os.readlink(p/\'exe\'),\'argv\':p.joinpath(\'cmdline\').read_bytes().decode().split(\'\\0\')})\n  pid=int(stat[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={\'payload\':payload,\'ancestors\':ancestors,\'identity_environment\':{key:os.environ.get(key) for key in [\'CLAUDE_CODE_SESSION_ID\',\'CLAUDE_ENV_FILE\',\'CLAUDE_PROJECT_DIR\']},\'boot\':Path(\'/proc/sys/kernel/random/boot_id\').read_text().strip(),\'monotonic_ns\':time.monotonic_ns()}\nwith Path(\'/evidence/native-hooks.jsonl\').open(\'a\') as stream:stream.write(json.dumps(record)+\'\\n\')\nif payload.get(\'hook_event_name\')==\'SessionEnd\' and payload.get(\'reason\')==\'clear\':\n import subprocess\n Path(\'/evidence/timeout-parent.json\').write_text(json.dumps({\'pid\':os.getpid(),\'pgid\':os.getpgrp(),\'monotonic_ns\':time.monotonic_ns()}))\n subprocess.Popen([sys.executable,\'-c\',"import json,os,time\\nfrom pathlib import Path\\np=Path(\'/proc/self/stat\').read_text().rsplit(\')\',1)[1].split()\\nPath(\'/evidence/timeout-grandchild.json\').write_text(json.dumps({\'pid\':os.getpid(),\'ppid\':os.getppid(),\'pgid\':os.getpgrp(),\'start_ticks\':p[19],\'monotonic_ns\':time.monotonic_ns()}))\\ntime.sleep(8)\\nPath(\'/evidence/late-grandchild-marker\').write_text(\'late callback descendant ran\')\\n"])\n time.sleep(8)\n Path(\'/evidence/late-parent-marker\').write_text(\'late callback parent ran\')\n')
  project=workspace.work/'.claude';project.mkdir()
  project.joinpath('settings.json').write_text(json.dumps({'hooks':{event:[{'hooks':[{'type':'command','command':'/usr/local/bin/python /tmp/hook-recorder.py','timeout':3}]}] for event in ['SessionStart','SessionEnd','UserPromptSubmit','Stop']}}))
  try:
   result=invoke('print',['--strict-mcp-config','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--no-chrome','--permission-mode','manual','TASK012_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);report['local_head_requests']=heads;provider.assert_clean()
  assert result.returncode==0
  report['onboarding']=json.loads((output/'tui-controller.json').read_text())
  assert report['onboarding']['exit']==0 and not report['onboarding']['forced_kill'] and report['onboarding']['completed_fixed_turn'] and report['onboarding']['normal_quit_submitted']
  report['hook_events']=[json.loads(line)['payload'] for line in (output/'native-hooks.jsonl').read_text().splitlines()]
  assert [record['hook_event_name'] for record in report['hook_events']].count('SessionStart')==3
  assert [record['hook_event_name'] for record in report['hook_events']].count('SessionEnd')==3
  assert len(report['onboarding']['completed_turns'])==3
  assert all(record['session_id'] in {native_id,report['onboarding']['clear_session_id']} and record['cwd']==str(workspace.work) for record in report['hook_events'])
  report['initial_ui_captured_bytes']=(output/'tui-output.bin').stat().st_size
 parent=json.loads((output/'timeout-parent.json').read_text())
 child=json.loads((output/'timeout-grandchild.json').read_text())
 report['end_timeout']={'configured_seconds':3,'delayed_seconds':8,'parent':parent,'grandchild':child,'late_parent':(output/'late-parent-marker').exists(),'late_grandchild':(output/'late-grandchild-marker').exists()}
 child_path=Path('/proc')/str(child['pid'])/'stat'
 try:
  child_state=child_path.read_text().rsplit(')',1)[1].split()
  report['end_timeout']['same_grandchild_live']=child_state[19]==child['start_ticks'] and child_state[0] not in {'Z','X','x'}
 except FileNotFoundError:report['end_timeout']['same_grandchild_live']=False
 assert not report['end_timeout']['late_parent'] and not report['end_timeout']['late_grandchild'] and not report['end_timeout']['same_grandchild_live']
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:
 report['proxy_requests']=proxy_requests
 if proxy is not None:
  proxy.shutdown();proxy.server_close();proxy_thread.join(3)
  report['proxy_thread_stopped']=not proxy_thread.is_alive()
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
