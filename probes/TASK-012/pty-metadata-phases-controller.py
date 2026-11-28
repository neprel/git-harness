"""Normal private theme/key/security/folder consent, fixed turn, native /exit."""
import stat,errno,fcntl,hashlib,json,os,pty,re,select,shutil,signal,struct,subprocess,sys,termios,time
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


def hooks():
 path=Path('/evidence/native-hooks.jsonl')
 if not path.exists():return []
 return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\n')]

def turns():
 result=[]
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  for line in path.read_bytes().splitlines(keepends=True):
   if not line.endswith(b'\n'):continue
   row=json.loads(line);message=row.get('message',{})
   if row.get('type')=='assistant' and message.get('model')!='<synthetic>' and message.get('stop_reason')=='end_turn' and 'TASK012_FIXED_REPLY' in json.dumps(message.get('content')):
    result.append({'session_id':path.stem,'uuid':row['uuid']})
 return result

def snapshot(label):
 home=Path(os.environ['CLAUDE_CONFIG_DIR'])
 count=lambda:json.loads(Path('/evidence/provider-count.json').read_text())['requests']
 before=count();before_hooks=len(hooks());before_files=len(list(home.glob('projects/**/*.jsonl')))
 command=subprocess.run([client,'agents','--json'],capture_output=True,text=True,timeout=6)
 after=count();after_hooks=len(hooks())
 record={'exit':command.returncode,'stderr':command.stderr,'provider_counts':[before,after],'hook_counts':[before_hooks,after_hooks],'transcript_counts':[before_files,len(list(home.glob('projects/**/*.jsonl')))],'hooks': [row['payload'] for row in hooks()]}
 assert command.returncode==0
 rows=json.loads(command.stdout);assert isinstance(rows,list)
 allowed={'pid','cwd','kind','startedAt','sessionId','name','status'}
 record['rows']=[{key:value for key,value in row.items() if key in allowed} for row in rows]
 matching=[row for row in record['rows'] if row.get('pid')==pid]
 assert len(matching)==1 and matching[0]['cwd']==str(Path.cwd()) and matching[0]['kind']=='interactive'
 record['native_process_start_ticks']=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19]
 path=home/'sessions'/f'{pid}.json'
 descriptor=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
 try:
  info=os.fstat(descriptor)
  assert stat.S_ISREG(info.st_mode) and info.st_size<65536
  raw=os.read(descriptor,65537);assert len(raw)==info.st_size
  published=json.loads(raw)
  current=os.fstat(descriptor)
  assert (info.st_ino,info.st_size,info.st_mtime_ns)==(current.st_ino,current.st_size,current.st_mtime_ns)
 finally:os.close(descriptor)
 allowed={'pid','cwd','kind','startedAt','sessionId','name','status','version','procStart','pidDomain','entrypoint'}
 record['published']={'fields':{key:type(value).__name__ for key,value in published.items()},'values':{key:value for key,value in published.items() if key in allowed},'sha256':hashlib.sha256(raw).hexdigest()}
 assert all(published[key]==value for key,value in matching[0].items())
 record['os_executable_sha256']=hashlib.sha256(Path('/proc',str(pid),'exe').read_bytes()).hexdigest()
 record['os_cwd']=os.readlink(Path('/proc',str(pid),'cwd'))

 record['private_client_paths']=[str(path.relative_to(home)) for path in home.rglob('*') if path.is_file()]
 state.setdefault('phases',{})[label]=record
 assert before==after and before_hooks==after_hooks and record['transcript_counts'][0]==record['transcript_counts'][1]
 return matching[0]

stage='first';ready_at=None;command_at=None;command_text=None;clear_id=None

def issue(text,label):
 global command_at,command_text
 action('type-'+label,text.encode());command_at=time.monotonic();command_text=text

try:
 while time.monotonic()-started<50:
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
  if command_at is not None and now-command_at>.4:
   action('submit-phase-command',b'\r')
   if command_text=='/exit':done.add('quit')
   command_at=None
  if Path('/evidence/provider-held').exists() and 'busy-metadata' not in done:
   current=snapshot('busy-held-second-turn')
   done.add('busy-metadata')
   Path('/tmp/task012-release').write_text('release fixed response')
  completed_turns=turns()
  stops=[row for row in hooks() if row['payload'].get('hook_event_name')=='Stop']
  if stage=='first' and len(completed_turns)>=1 and len(stops)>=1:
   ready_at=ready_at or time.monotonic()
   if now-ready_at>.5:
    current=snapshot('after-first-turn');assert current['sessionId']==native_id
    issue('/clear','clear');stage='clear-wait';ready_at=None
  elif stage=='clear-wait':
   starts=[row['payload'] for row in hooks() if row['payload'].get('hook_event_name')=='SessionStart' and row['payload'].get('source')=='clear']
   if starts and command_at is None:
    clear_id=starts[-1]['session_id'];assert clear_id!=native_id
    ready_at=ready_at or time.monotonic()
    if now-ready_at>.4:
     current=snapshot('after-clear-before-turn');assert current['sessionId']==clear_id
     issue('TASK012_AFTER_CLEAR','second-prompt');stage='second';ready_at=None
  elif stage=='second' and len(completed_turns)>=2 and len(stops)>=2:
   ready_at=ready_at or time.monotonic()
   if now-ready_at>.5:
    current=snapshot('after-second-turn');assert current['sessionId']==clear_id
    issue('/resume '+native_id,'resume-original-id');stage='resume-wait';ready_at=None
  elif stage=='resume-wait' and command_at is None:
   starts=[row['payload'] for row in hooks() if row['payload'].get('hook_event_name')=='SessionStart' and row['payload'].get('source')=='resume']
   if starts:
    assert starts[-1]['session_id']==native_id
    ready_at=ready_at or time.monotonic()
    if now-ready_at>.4:
     current=snapshot('after-resume-before-turn');assert current['sessionId']==native_id
     issue('TASK012_AFTER_RESUME','third-prompt');stage='third';ready_at=None
  elif stage=='third' and len(completed_turns)>=3 and len(stops)>=3:
   ready_at=ready_at or time.monotonic()
   if now-ready_at>.5:
    current=snapshot('after-third-turn');assert current['sessionId']==native_id
    reply_at=time.monotonic();issue('/exit','exit');stage='exiting'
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
 state.update(exit=os.waitstatus_to_exitcode(status),normal_quit_submitted='quit' in done,completed_fixed_turn=reply_at is not None,onboarding_seen=sorted(seen),stage=stage,clear_session_id=clear_id,completed_turns=turns(),hooks_after_exit=[row['payload'] for row in hooks()])
 folder=Path('/evidence/native-transcripts');folder.mkdir()
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  shutil.copyfile(path,folder/path.name)
 Path('/evidence/tui-output.bin').write_bytes(transcript)
 Path('/evidence/tui-controller.json').write_text(json.dumps(state,indent=2)+'\n')
