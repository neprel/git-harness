import ast
from pathlib import Path
root=Path(__file__).parent;c=(root/'pty-admin-controller.py').read_text()
# Reuse explicit native consent, native /exit and cleanup; replace turn control.
start=c.index('def completed():');end=c.index('\ntry:',start)
c=c[:start]+'''def hooks():
 path=Path('/evidence/native-hooks.jsonl')
 if not path.exists():return []
 return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\\n')]

def turns():
 result=[]
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  for line in path.read_bytes().splitlines(keepends=True):
   if not line.endswith(b'\\n'):continue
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
 record['private_client_paths']=[str(path.relative_to(home)) for path in home.rglob('*') if path.is_file()]
 state.setdefault('phases',{})[label]=record
 assert before==after and before_hooks==after_hooks and record['transcript_counts'][0]==record['transcript_counts'][1]
 return matching[0]

stage='first';ready_at=None;command_at=None;command_text=None;clear_id=None

def issue(text,label):
 global command_at,command_text
 action('type-'+label,text.encode());command_at=time.monotonic();command_text=text
''' +c[end:]
start=c.index("  if reply_at is None and b'TASK012_FIXED_REPLY'");end=c.index("  if select.select([master]",start)
c=c[:start]+'''  if command_at is not None and now-command_at>.4:
   action('submit-phase-command',b'\\r')
   if command_text=='/exit':done.add('quit')
   command_at=None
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
''' +c[end:]
c=c.replace('time.monotonic()-started<25','time.monotonic()-started<35')
c=c.replace("if path.stem==native_id:shutil.copyfile(path,folder/path.name)","shutil.copyfile(path,folder/path.name)")
c=c.replace("onboarding_seen=sorted(seen)","onboarding_seen=sorted(seen),stage=stage,clear_session_id=clear_id,completed_turns=turns(),hooks_after_exit=[row['payload'] for row in hooks()]")
ast.parse(c);(root/'pty-phases-controller.py').write_text(c)
s=(root/'native-admin-active295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(c),1);break
else:raise RuntimeError('controller absent')
s=s.replace("for event in ['SessionStart','SessionEnd']", "for event in ['SessionStart','SessionEnd','UserPromptSubmit','Stop']",1)
s=s.replace("  assert report['onboarding']['native_admin']['exit']==0\n",'',1)
s=s.replace("  assert [record['hook_event_name'] for record in report['hook_events']]==['SessionStart','SessionEnd']", "  assert [record['hook_event_name'] for record in report['hook_events']].count('SessionStart')==3\n  assert [record['hook_event_name'] for record in report['hook_events']].count('SessionEnd')==3\n  assert len(report['onboarding']['completed_turns'])==3",1)
s=s.replace("  assert all(record['session_id']==native_id and record['cwd']==str(workspace.work) for record in report['hook_events'])", "  assert all(record['session_id'] in {native_id,report['onboarding']['clear_session_id']} and record['cwd']==str(workspace.work) for record in report['hook_events'])",1)
ast.parse(s);(root/'native-phases295.py').write_text(s)
