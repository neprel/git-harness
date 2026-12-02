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
"""Private-fixture state/process/listener snapshots; never store credential bytes."""
import hashlib
import os
import stat
from pathlib import Path


def control_state(root):
    files = {}
    for path in sorted(root.rglob('*')):
        info = path.lstat()
        item = {'mode':info.st_mode,'size':info.st_size,'inode':info.st_ino,'mtime_ns':info.st_mtime_ns}
        if stat.S_ISREG(info.st_mode):
            if path.suffix == '.key' or 'credential' in path.name.lower():
                item['content_not_read'] = 'credential/key file: metadata only'
            else:
                descriptor = os.open(path, os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
                try:
                    current=os.fstat(descriptor)
                    assert stat.S_ISREG(current.st_mode) and current.st_size < 4*1024**2
                    digest=hashlib.sha256()
                    while chunk := os.read(descriptor,65536):digest.update(chunk)
                    item['sha256']=digest.hexdigest()
                finally:os.close(descriptor)
        elif stat.S_ISLNK(info.st_mode):item['symlink']=os.readlink(path)
        files[str(path.relative_to(root))]=item
    processes={}
    for path in Path('/proc').iterdir():
        if not path.name.isdigit():continue
        try:
            value=(path/'stat').read_text().rsplit(')',1)[1].split()
            processes[path.name+':'+value[19]]={'pid':int(path.name),'ppid':int(value[1]),'start_ticks':value[19],'exe':os.readlink(path/'exe'),'argv':(path/'cmdline').read_bytes().decode().split('\0')}
        except (OSError,ValueError):continue
    listeners=[]
    for protocol in ['unix','tcp','tcp6']:
        for line in (Path('/proc/net')/protocol).read_text().splitlines()[1:]:
            fields=line.split()
            if (protocol=='unix' and fields[3]=='00010000') or (protocol!='unix' and fields[3]=='0A'):
                listeners.append(protocol+':'+line.strip())
    return {'files':files,'processes':processes,'listeners':sorted(listeners)}


def control_difference(before,after):
    return {
        'changed_paths':sorted(path for path in before['files'].keys()|after['files'].keys() if before['files'].get(path)!=after['files'].get(path)),
        'new_live_processes': [after['processes'][key] for key in sorted(after['processes'].keys()-before['processes'].keys())],
        'new_listeners':sorted(set(after['listeners'])-set(before['listeners'])),
        'removed_listeners':sorted(set(before['listeners'])-set(after['listeners'])),
    }

try:
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['claude'];client=record['executable']
 assert record['version']=='2.1.295' and hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']
 report['client']={k:record[k] for k in ['version','sha256','lock_sha256','architecture','elf_machine']}
 root=Path('/tmp/first-claude');root.mkdir();workspace=Workspace(root);environment=workspace.environment
 environment.update(PATH=manifest['node']['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',ANTHROPIC_API_KEY='local-dummy',DISABLE_TELEMETRY='1',DISABLE_ERROR_REPORTING='1',DISABLE_AUTOUPDATER='1',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')
 Path('/tmp/strace-admin-controls').write_text("#!/usr/local/bin/python\nimport os,sys\nargs=sys.argv[1:]\nindex=args.index('trace=connect,sendto,sendmsg,sendmmsg')\nargs[index] += ',clone,clone3,fork,vfork,execve,exit_group,openat,rename,renameat,renameat2,unlink,unlinkat,mkdir,mkdirat,chmod,fchmod,fchmodat,truncate,ftruncate,write,writev,pwrite64'\nargs[0:0]=['-e','raw=write,writev,pwrite64']\nos.execv('/usr/bin/strace',['/usr/bin/strace',*args])\n")
 Path('/tmp/strace-admin-controls').chmod(0o700)
 report['audit_control']=verify_audit(environment=environment,cwd=workspace.work,strace='/tmp/strace-admin-controls')
 def invoke(name,argv):
  report['audited_root_invocations']+=1
  result=run_audited_client(([sys.executable,'/tmp/pty-controller.py',client,*argv] if name=='print' else [client,*argv]),environment=environment,cwd=workspace.work,trace=output/(name+'.trace'),strace='/tmp/strace-admin-controls',timeout=40)
  (output/(name+'.stdout')).write_bytes(result.stdout);(output/(name+'.stderr')).write_bytes(result.stderr);report[name]={'exit':result.returncode}
  return result
 Path('/tmp/pty-controller.py').write_text('"""Private-fixture state/process/listener snapshots; never store credential bytes."""\nimport hashlib\nimport os\nimport stat\nfrom pathlib import Path\n\n\ndef control_state(root):\n    files = {}\n    for path in sorted(root.rglob(\'*\')):\n        info = path.lstat()\n        item = {\'mode\':info.st_mode,\'size\':info.st_size,\'inode\':info.st_ino,\'mtime_ns\':info.st_mtime_ns}\n        if stat.S_ISREG(info.st_mode):\n            if path.suffix == \'.key\' or \'credential\' in path.name.lower():\n                item[\'content_not_read\'] = \'credential/key file: metadata only\'\n            else:\n                descriptor = os.open(path, os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)\n                try:\n                    current=os.fstat(descriptor)\n                    assert stat.S_ISREG(current.st_mode) and current.st_size < 4*1024**2\n                    digest=hashlib.sha256()\n                    while chunk := os.read(descriptor,65536):digest.update(chunk)\n                    item[\'sha256\']=digest.hexdigest()\n                finally:os.close(descriptor)\n        elif stat.S_ISLNK(info.st_mode):item[\'symlink\']=os.readlink(path)\n        files[str(path.relative_to(root))]=item\n    processes={}\n    for path in Path(\'/proc\').iterdir():\n        if not path.name.isdigit():continue\n        try:\n            value=(path/\'stat\').read_text().rsplit(\')\',1)[1].split()\n            processes[path.name+\':\'+value[19]]={\'pid\':int(path.name),\'ppid\':int(value[1]),\'start_ticks\':value[19],\'exe\':os.readlink(path/\'exe\'),\'argv\':(path/\'cmdline\').read_bytes().decode().split(\'\\0\')}\n        except (OSError,ValueError):continue\n    listeners=[]\n    for protocol in [\'unix\',\'tcp\',\'tcp6\']:\n        for line in (Path(\'/proc/net\')/protocol).read_text().splitlines()[1:]:\n            fields=line.split()\n            if (protocol==\'unix\' and fields[3]==\'00010000\') or (protocol!=\'unix\' and fields[3]==\'0A\'):\n                listeners.append(protocol+\':\'+line.strip())\n    return {\'files\':files,\'processes\':processes,\'listeners\':sorted(listeners)}\n\n\ndef control_difference(before,after):\n    return {\n        \'changed_paths\':sorted(path for path in before[\'files\'].keys()|after[\'files\'].keys() if before[\'files\'].get(path)!=after[\'files\'].get(path)),\n        \'new_live_processes\': [after[\'processes\'][key] for key in sorted(after[\'processes\'].keys()-before[\'processes\'].keys())],\n        \'new_listeners\':sorted(set(after[\'listeners\'])-set(before[\'listeners\'])),\n        \'removed_listeners\':sorted(set(before[\'listeners\'])-set(after[\'listeners\'])),\n    }\n\n"""Normal private theme/key/security/folder consent, fixed turn, native /exit."""\nimport errno,fcntl,hashlib,json,os,pty,re,select,shutil,signal,struct,subprocess,sys,termios,time\nfrom pathlib import Path\nclient=sys.argv[1];arguments=sys.argv[2:];native_id=arguments[arguments.index(\'--session-id\')+1]\npid,master=pty.fork()\nif pid==0:os.execv(client,[client,*arguments])\nfcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack(\'HHHH\',40,120,0,0))\ntranscript=bytearray();started=time.monotonic();status=None\nstate={\'pid\':pid,\'arguments\':arguments,\'actions\':[],\'forced_kill\':False}\nseen={};done=set();api_up=None;trust_up=None;quit_at=None;reply_at=None\n\ndef action(name,value):\n os.write(master,value);state[\'actions\'].append(name)\n\n\ndef completed():\n for path in Path(os.environ[\'CLAUDE_CONFIG_DIR\']).glob(\'projects/**/*.jsonl\'):\n  if path.stem!=native_id:continue\n  for line in path.read_bytes().splitlines():\n   try:r=json.loads(line)\n   except ValueError:continue\n   m=r.get(\'message\',{})\n   if r.get(\'type\')==\'assistant\' and m.get(\'stop_reason\')==\'end_turn\' and \'TASK012_FIXED_REPLY\' in json.dumps(m.get(\'content\')):return True\n return False\n\ntry:\n while time.monotonic()-started<25:\n  now=time.monotonic()\n  if \'theme\' in seen and \'theme\' not in done and now-seen[\'theme\']>.4:\n   action(\'normal-default-theme\',b\'\\r\');done.add(\'theme\')\n  if \'key\' in seen and api_up is None and now-seen[\'key\']>.4:\n   action(\'select-own-local-api-key-Yes\',b\'\\x1b[A\');api_up=time.monotonic()\n  if api_up is not None and \'key\' not in done and now-api_up>.4:\n   action(\'confirm-own-local-api-key\',b\'\\r\');done.add(\'key\')\n  if \'security\' in seen and \'security\' not in done and now-seen[\'security\']>.4:\n   action(\'acknowledge-native-security-notes\',b\'\\r\');done.add(\'security\')\n  if \'trust-default-yes\' in seen and \'trust\' not in done and now-seen[\'trust-default-yes\']>.4:\n   action(\'trust-only-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if \'trust-default-no\' in seen and trust_up is None and now-seen[\'trust-default-no\']>.4:\n   action(\'select-trust-generated-private-workspace\',b\'\\x1b[A\');trust_up=time.monotonic()\n  if trust_up is not None and \'trust\' not in done and now-trust_up>.4:\n   action(\'confirm-trust-generated-private-workspace\',b\'\\r\');done.add(\'trust\')\n  if reply_at is None and b\'TASK012_FIXED_REPLY\' in transcript and completed():\n   home=Path(os.environ[\'CLAUDE_CONFIG_DIR\'])\n   state[\'private_client_path_inventory\']=[{\'path\':str(p.relative_to(home)),\'size\':p.stat().st_size} for p in home.rglob(\'*\') if p.is_file()]\n   count=lambda:json.loads(Path(\'/evidence/provider-count.json\').read_text())[\'requests\']\n   hook_count=lambda:len(Path(\'/evidence/native-hooks.jsonl\').read_text().splitlines())\n   before=count();before_hooks=hook_count();before_files=len(list(home.glob(\'projects/**/*.jsonl\')))\n   metadata_path=home/\'sessions\'/f\'{pid}.json\'\n   metadata_fd=os.open(metadata_path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)\n   try:\n    metadata_stat=os.fstat(metadata_fd)\n    assert stat.S_ISREG(metadata_stat.st_mode) and metadata_stat.st_size<65536\n    metadata_raw=os.read(metadata_fd,65537)\n    assert len(metadata_raw)==metadata_stat.st_size\n    metadata_after=os.fstat(metadata_fd)\n    assert metadata_after.st_mtime_ns==metadata_stat.st_mtime_ns\n   finally:os.close(metadata_fd)\n   metadata=json.loads(metadata_raw)\n   assert isinstance(metadata,dict)\n   metadata_allowed={\'pid\',\'cwd\',\'kind\',\'startedAt\',\'sessionId\',\'name\',\'status\',\'version\',\'parentPid\',\'isActive\'}\n   published={\'relative_path\':str(metadata_path.relative_to(home)),\'sha256\':hashlib.sha256(metadata_raw).hexdigest(),\'fields\':{k:type(v).__name__ for k,v in metadata.items()},\'values\':{k:v for k,v in metadata.items() if k in metadata_allowed},\'stat\':{\'inode\':metadata_stat.st_ino,\'mode\':metadata_stat.st_mode,\'size\':metadata_stat.st_size}}\n   readonly_before=control_state(home.parent)\n   actor={\'pid\':pid,\'start_ticks\':Path(\'/proc\',str(pid),\'stat\').read_text().rsplit(\')\',1)[1].split()[19],\'exe\':os.readlink(Path(\'/proc\',str(pid),\'exe\')),\'exe_sha256\':hashlib.sha256(Path(\'/proc\',str(pid),\'exe\').read_bytes()).hexdigest(),\'cwd\':os.readlink(Path(\'/proc\',str(pid),\'cwd\')),\'requested_session_id\':native_id}\n   query=subprocess.Popen([client,\'agents\',\'--json\'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)\n   query_pid=query.pid\n   stdout,stderr=query.communicate(timeout=6)\n   result=subprocess.CompletedProcess([client,\'agents\',\'--json\'],query.returncode,stdout,stderr)\n   time.sleep(.2)\n   admin={\'exit\':result.returncode,\'stderr\':result.stderr,\'stdout_sha256\':hashlib.sha256(result.stdout.encode()).hexdigest(),\'provider_count_before\':before,\'provider_count_after\':count(),\'hook_count_before\':before_hooks,\'hook_count_after\':hook_count(),\'native_transcript_count_before\':before_files,\'native_transcript_count_after\':len(list(home.glob(\'projects/**/*.jsonl\')))}\n   try:\n    data=json.loads(result.stdout)\n    assert isinstance(data,list)\n    allowed={\'id\',\'name\',\'type\',\'status\',\'pid\',\'cwd\',\'sessionId\',\'session_id\',\'createdAt\',\'updatedAt\',\'startedAt\',\'state\',\'instanceId\',\'parentPid\',\'foreground\',\'isActive\',\'version\',\'kind\',\'displayName\',\'isInteractive\',\'launchDirectory\',\'mode\'}\n    admin[\'rows\']=[{\'keys\':sorted(row),\'values\':{key:value for key,value in row.items() if key in allowed}} for row in data]\n   except (ValueError,AssertionError,AttributeError) as error:admin[\'parse_error\']=repr(error)\n   readonly_after=control_state(home.parent)\n   admin[\'native_published_metadata\']=published\n   admin[\'query_pid\']=query_pid\n   admin[\'actor_identity\']=actor\n   admin[\'control_difference\']=control_difference(readonly_before,readonly_after)\n   admin[\'control_before\']=readonly_before\n   admin[\'control_after\']=readonly_after\n   matching=[row[\'values\'] for row in admin.get(\'rows\',[]) if row[\'values\'].get(\'pid\')==pid]\n   assert len(matching)==1 and matching[0][\'sessionId\']==native_id and matching[0][\'cwd\']==actor[\'cwd\']==str(Path.cwd())\n   state[\'native_admin\']=admin\n   Path(\'/evidence/native-admin-active.json\').write_text(json.dumps(admin,indent=2)+\'\\n\')\n   assert result.returncode==0 and \'parse_error\' not in admin\n   assert admin[\'provider_count_before\']==admin[\'provider_count_after\'] and admin[\'hook_count_before\']==admin[\'hook_count_after\'] and admin[\'native_transcript_count_before\']==admin[\'native_transcript_count_after\']\n   reply_at=time.monotonic()\n\n  if reply_at is not None and quit_at is None and now-reply_at>.8:\n   action(\'type-native-exit-command\',b\'/exit\');quit_at=time.monotonic()\n  if quit_at is not None and \'quit\' not in done and now-quit_at>.4:\n   action(\'submit-native-exit-command\',b\'\\r\');done.add(\'quit\')\n  if select.select([master],[],[],.1)[0]:\n   try:chunk=os.read(master,65536)\n   except OSError as error:\n    if error.errno==errno.EIO:break\n    raise\n   if not chunk:break\n   transcript.extend(chunk)\n   plain=re.sub(r\'\\x1b\\[[0-?]*[ -/]*[@-~]\',\'\',transcript.decode(\'utf8\',\'replace\'))\n   compact=re.sub(r\'\\s+\',\'\',plain)\n   for name,match in [(\'theme\',\'Choosethetextstyle\'),(\'key\',\'DoyouwanttousethisAPIkey?\'),(\'security\',\'Securitynotes:\')]:\n    if match in compact and name not in seen:seen[name]=time.monotonic()\n   if str(Path.cwd()) in compact and \'Yes,Itrustthisfolder\' in compact:\n    compact=compact[compact.rfind(\'Accessingworkspace:\'):]\n    if any(marker in compact for marker in [\'❯1.Yes,Itrustthisfolder\',\'❯Yes,Itrustthisfolder\']):seen.setdefault(\'trust-default-yes\',time.monotonic())\n    elif \'❯2.No\' in compact or \'❯No\' in compact:seen.setdefault(\'trust-default-no\',time.monotonic())\n   if b\'\\x1b[6n\' in chunk:os.write(master,b\'\\x1b[1;1R\')\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\nfinally:\n if status is None:\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value\n  else:\n   try:os.killpg(pid,signal.SIGKILL);state[\'forced_kill\']=True\n   except ProcessLookupError:pass\n   _,status=os.waitpid(pid,0)\n os.close(master)\n state.update(exit=os.waitstatus_to_exitcode(status),normal_quit_submitted=\'quit\' in done,completed_fixed_turn=reply_at is not None,onboarding_seen=sorted(seen))\n folder=Path(\'/evidence/native-transcripts\');folder.mkdir()\n for path in Path(os.environ[\'CLAUDE_CONFIG_DIR\']).glob(\'projects/**/*.jsonl\'):\n  if path.stem==native_id:shutil.copyfile(path,folder/path.name)\n Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n Path(\'/evidence/tui-controller.json\').write_text(json.dumps(state,indent=2)+\'\\n\')\n')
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
  Path('/tmp/hook-recorder.py').write_text("import json,os,sys,time\nfrom pathlib import Path\npayload=json.load(sys.stdin)\nancestors=[];pid=os.getpid()\nfor _ in range(10):\n p=Path('/proc')/str(pid)\n try:\n  stat=p.joinpath('stat').read_text().rsplit(')',1)[1].split()\n  ancestors.append({'pid':pid,'ppid':int(stat[1]),'start_ticks':stat[19],'exe':os.readlink(p/'exe'),'argv':p.joinpath('cmdline').read_bytes().decode().split('\\0')})\n  pid=int(stat[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={'payload':payload,'ancestors':ancestors,'identity_environment':{key:os.environ.get(key) for key in ['CLAUDE_CODE_SESSION_ID','CLAUDE_ENV_FILE','CLAUDE_PROJECT_DIR']},'boot':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'monotonic_ns':time.monotonic_ns()}\nwith Path('/evidence/native-hooks.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\\n')\n")
  project=workspace.work/'.claude';project.mkdir()
  project.joinpath('settings.json').write_text(json.dumps({'hooks':{event:[{'hooks':[{'type':'command','command':'/usr/local/bin/python /tmp/hook-recorder.py','timeout':3}]}] for event in ['SessionStart','SessionEnd']}}))
  try:
   result=invoke('print',['--strict-mcp-config','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--no-chrome','--permission-mode','manual','TASK012_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);report['local_head_requests']=heads;provider.assert_clean()
  assert result.returncode==0
  report['onboarding']=json.loads((output/'tui-controller.json').read_text())
  assert report['onboarding']['native_admin']['exit']==0
  assert report['onboarding']['exit']==0 and not report['onboarding']['forced_kill'] and report['onboarding']['completed_fixed_turn'] and report['onboarding']['normal_quit_submitted']
  report['hook_events']=[json.loads(line)['payload'] for line in (output/'native-hooks.jsonl').read_text().splitlines()]
  assert [record['hook_event_name'] for record in report['hook_events']]==['SessionStart','SessionEnd']
  assert all(record['session_id']==native_id and record['cwd']==str(workspace.work) for record in report['hook_events'])
  report['initial_ui_captured_bytes']=(output/'tui-output.bin').stat().st_size
  readonly_before=control_state(root)
  count_before=len(provider.requests)
  result=invoke('agents-after-exit',['agents','--json'])
  readonly_after=control_state(root)
  report['admin_after_exit']={'exit':result.returncode,'rows':json.loads(result.stdout),'provider_counts':[count_before,len(provider.requests)],'control_before':readonly_before,'control_after':readonly_after,'difference':control_difference(readonly_before,readonly_after)}
  assert result.returncode==0 and json.loads(result.stdout)==[] and count_before==len(provider.requests)
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:
 report['proxy_requests']=proxy_requests
 if proxy is not None:
  proxy.shutdown();proxy.server_close();proxy_thread.join(3)
  report['proxy_thread_stopped']=not proxy_thread.is_alive()
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
