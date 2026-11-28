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

"""Normal private theme/key/security/folder consent, fixed turn, native /exit."""
import errno,fcntl,hashlib,json,os,pty,re,select,shutil,signal,struct,subprocess,sys,termios,time
from pathlib import Path
client=sys.argv[1];arguments=sys.argv[2:];native_id=arguments[arguments.index('--session-id')+1]
pid,master=pty.fork()
if pid==0:os.execv(client,[client,*arguments])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
transcript=bytearray();started=time.monotonic();status=None
state={'pid':pid,'arguments':arguments,'actions':[],'forced_kill':False}
seen={};done=set();api_up=None;trust_up=None;quit_at=None;reply_at=None

def action(name,value):
 os.write(master,value);state['actions'].append(name)


def completed():
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  if path.stem!=native_id:continue
  for line in path.read_bytes().splitlines():
   try:r=json.loads(line)
   except ValueError:continue
   m=r.get('message',{})
   if r.get('type')=='assistant' and m.get('stop_reason')=='end_turn' and 'TASK012_FIXED_REPLY' in json.dumps(m.get('content')):return True
 return False

try:
 while time.monotonic()-started<25:
  now=time.monotonic()
  if 'theme' in seen and 'theme' not in done and now-seen['theme']>.4:
   action('normal-default-theme',b'\r');done.add('theme')
  if 'key' in seen and api_up is None and now-seen['key']>.4:
   action('select-own-local-api-key-Yes',b'\x1b[A');api_up=time.monotonic()
  if api_up is not None and 'key' not in done and now-api_up>.4:
   action('confirm-own-local-api-key',b'\r');done.add('key')
  if 'security' in seen and 'security' not in done and now-seen['security']>.4:
   action('acknowledge-native-security-notes',b'\r');done.add('security')
  if 'trust-default-yes' in seen and 'trust' not in done and now-seen['trust-default-yes']>.4:
   action('trust-only-generated-private-workspace',b'\r');done.add('trust')
  if 'trust-default-no' in seen and trust_up is None and now-seen['trust-default-no']>.4:
   action('select-trust-generated-private-workspace',b'\x1b[A');trust_up=time.monotonic()
  if trust_up is not None and 'trust' not in done and now-trust_up>.4:
   action('confirm-trust-generated-private-workspace',b'\r');done.add('trust')
  if reply_at is None and b'TASK012_FIXED_REPLY' in transcript and completed():
   home=Path(os.environ['CLAUDE_CONFIG_DIR'])
   state['private_client_path_inventory']=[{'path':str(p.relative_to(home)),'size':p.stat().st_size} for p in home.rglob('*') if p.is_file()]
   count=lambda:json.loads(Path('/evidence/provider-count.json').read_text())['requests']
   hook_count=lambda:len(Path('/evidence/native-hooks.jsonl').read_text().splitlines())
   before=count();before_hooks=hook_count();before_files=len(list(home.glob('projects/**/*.jsonl')))
   metadata_path=home/'sessions'/f'{pid}.json'
   metadata_fd=os.open(metadata_path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
   try:
    metadata_stat=os.fstat(metadata_fd)
    assert stat.S_ISREG(metadata_stat.st_mode) and metadata_stat.st_size<65536
    metadata_raw=os.read(metadata_fd,65537)
    assert len(metadata_raw)==metadata_stat.st_size
    metadata_after=os.fstat(metadata_fd)
    assert metadata_after.st_mtime_ns==metadata_stat.st_mtime_ns
   finally:os.close(metadata_fd)
   metadata=json.loads(metadata_raw)
   assert isinstance(metadata,dict)
   metadata_allowed={'pid','cwd','kind','startedAt','sessionId','name','status','version','parentPid','isActive'}
   published={'relative_path':str(metadata_path.relative_to(home)),'sha256':hashlib.sha256(metadata_raw).hexdigest(),'fields':{k:type(v).__name__ for k,v in metadata.items()},'values':{k:v for k,v in metadata.items() if k in metadata_allowed},'stat':{'inode':metadata_stat.st_ino,'mode':metadata_stat.st_mode,'size':metadata_stat.st_size}}
   readonly_before=control_state(home.parent)
   actor={'pid':pid,'start_ticks':Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19],'exe':os.readlink(Path('/proc',str(pid),'exe')),'exe_sha256':hashlib.sha256(Path('/proc',str(pid),'exe').read_bytes()).hexdigest(),'cwd':os.readlink(Path('/proc',str(pid),'cwd')),'requested_session_id':native_id}
   query=subprocess.Popen([client,'agents','--json'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   query_pid=query.pid
   stdout,stderr=query.communicate(timeout=6)
   result=subprocess.CompletedProcess([client,'agents','--json'],query.returncode,stdout,stderr)
   time.sleep(.2)
   admin={'exit':result.returncode,'stderr':result.stderr,'stdout_sha256':hashlib.sha256(result.stdout.encode()).hexdigest(),'provider_count_before':before,'provider_count_after':count(),'hook_count_before':before_hooks,'hook_count_after':hook_count(),'native_transcript_count_before':before_files,'native_transcript_count_after':len(list(home.glob('projects/**/*.jsonl')))}
   try:
    data=json.loads(result.stdout)
    assert isinstance(data,list)
    allowed={'id','name','type','status','pid','cwd','sessionId','session_id','createdAt','updatedAt','startedAt','state','instanceId','parentPid','foreground','isActive','version','kind','displayName','isInteractive','launchDirectory','mode'}
    admin['rows']=[{'keys':sorted(row),'values':{key:value for key,value in row.items() if key in allowed}} for row in data]
   except (ValueError,AssertionError,AttributeError) as error:admin['parse_error']=repr(error)
   readonly_after=control_state(home.parent)
   admin['native_published_metadata']=published
   admin['query_pid']=query_pid
   admin['actor_identity']=actor
   admin['control_difference']=control_difference(readonly_before,readonly_after)
   admin['control_before']=readonly_before
   admin['control_after']=readonly_after
   matching=[row['values'] for row in admin.get('rows',[]) if row['values'].get('pid')==pid]
   assert len(matching)==1 and matching[0]['sessionId']==native_id and matching[0]['cwd']==actor['cwd']==str(Path.cwd())
   state['native_admin']=admin
   Path('/evidence/native-admin-active.json').write_text(json.dumps(admin,indent=2)+'\n')
   assert result.returncode==0 and 'parse_error' not in admin
   assert admin['provider_count_before']==admin['provider_count_after'] and admin['hook_count_before']==admin['hook_count_after'] and admin['native_transcript_count_before']==admin['native_transcript_count_after']
   reply_at=time.monotonic()

  if reply_at is not None and quit_at is None and now-reply_at>.8:
   action('type-native-exit-command',b'/exit');quit_at=time.monotonic()
  if quit_at is not None and 'quit' not in done and now-quit_at>.4:
   action('submit-native-exit-command',b'\r');done.add('quit')
  if select.select([master],[],[],.1)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno==errno.EIO:break
    raise
   if not chunk:break
   transcript.extend(chunk)
   plain=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',transcript.decode('utf8','replace'))
   compact=re.sub(r'\s+','',plain)
   for name,match in [('theme','Choosethetextstyle'),('key','DoyouwanttousethisAPIkey?'),('security','Securitynotes:')]:
    if match in compact and name not in seen:seen[name]=time.monotonic()
   if str(Path.cwd()) in compact and 'Yes,Itrustthisfolder' in compact:
    compact=compact[compact.rfind('Accessingworkspace:'):]
    if any(marker in compact for marker in ['❯1.Yes,Itrustthisfolder','❯Yes,Itrustthisfolder']):seen.setdefault('trust-default-yes',time.monotonic())
    elif '❯2.No' in compact or '❯No' in compact:seen.setdefault('trust-default-no',time.monotonic())
   if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
finally:
 if status is None:
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value
  else:
   try:os.killpg(pid,signal.SIGKILL);state['forced_kill']=True
   except ProcessLookupError:pass
   _,status=os.waitpid(pid,0)
 os.close(master)
 state.update(exit=os.waitstatus_to_exitcode(status),normal_quit_submitted='quit' in done,completed_fixed_turn=reply_at is not None,onboarding_seen=sorted(seen))
 folder=Path('/evidence/native-transcripts');folder.mkdir()
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  if path.stem==native_id:shutil.copyfile(path,folder/path.name)
 Path('/evidence/tui-output.bin').write_bytes(transcript)
 Path('/evidence/tui-controller.json').write_text(json.dumps(state,indent=2)+'\n')
