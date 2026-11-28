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
   result=subprocess.run([client,'agents','--json'],capture_output=True,text=True,timeout=6)
   time.sleep(.2)
   admin={'exit':result.returncode,'stderr':result.stderr,'stdout_sha256':hashlib.sha256(result.stdout.encode()).hexdigest(),'provider_count_before':before,'provider_count_after':count(),'hook_count_before':before_hooks,'hook_count_after':hook_count(),'native_transcript_count_before':before_files,'native_transcript_count_after':len(list(home.glob('projects/**/*.jsonl')))}
   try:
    data=json.loads(result.stdout)
    assert isinstance(data,list)
    allowed={'id','name','type','status','pid','cwd','sessionId','session_id','createdAt','updatedAt','startedAt','state','instanceId','parentPid','foreground','isActive','version','kind','displayName','isInteractive','launchDirectory','mode'}
    admin['rows']=[{'keys':sorted(row),'values':{key:value for key,value in row.items() if key in allowed}} for row in data]
   except (ValueError,AssertionError,AttributeError) as error:admin['parse_error']=repr(error)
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
