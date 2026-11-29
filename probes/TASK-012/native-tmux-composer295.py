"""One bounded native terminal observation, no model or delivery acceptance."""
import hashlib,json,shutil,sys,uuid,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,run_audited_client,verify_audit,verify_isolation
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
output=Path('/evidence');output.mkdir();report={'audited_root_invocations':0,'scope':'one TUI, explicit raw framed ASCII/Unicode observations, zero model calls; no adapter acceptance'}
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
  result=run_audited_client(([sys.executable,'/tmp/pty-controller.py',client,*argv] if name=='print' else [client,*argv]),environment=environment,cwd=workspace.work,trace=output/(name+'.trace'),strace='/usr/bin/strace',timeout=40)
  (output/(name+'.stdout')).write_bytes(result.stdout);(output/(name+'.stderr')).write_bytes(result.stderr);report[name]={'exit':result.returncode}
  return result
 Path('/tmp/pty-controller.py').write_text('"""One private Claude TUI: observe rendered composer; never submit probe text."""\nimport hashlib\nimport json\nimport os\nimport shlex\nimport subprocess\nimport sys\nimport time\nfrom pathlib import Path\n\nclient, *arguments = sys.argv[1:]\nsocket = \'/tmp/task012-composer.sock\'\nstarted = time.monotonic()\nstate = {\'scope\': \'terminal observations only\', \'actions\': [], \'snapshots\': {}, \'forced_cleanup\': False}\ntrace = Path(\'/evidence/tmux-screens.jsonl\')\nknown = {}\n\n\ndef tmux(*args, data=None):\n    remaining = 32 - (time.monotonic() - started)\n    if remaining <= 0:\n        raise TimeoutError(\'finite terminal observation deadline\')\n    return subprocess.run(\n        [\'tmux\', \'-S\', socket, *args], input=data, text=True,\n        capture_output=True, check=True, timeout=min(3, remaining),\n    ).stdout\n\n\ndef identity(pid):\n    try:\n        fields = (Path(\'/proc\') / str(pid) / \'stat\').read_text().rsplit(\')\', 1)[1].split()\n        return fields[19], fields[0]\n    except FileNotFoundError:\n        return None\n    except (OSError, ValueError, IndexError):\n        return (\'unknown\', \'unknown\')\n\n\ndef screen():\n    if Path(\'/evidence/unexpected-model\').exists():\n        raise RuntimeError(\'unexpected model POST; stop without another action\')\n    text = tmux(\'capture-pane\', \'-p\', \'-t\', \'%0\')\n    fields = tmux(\'display-message\', \'-p\', \'-t\', \'%0\',\n                  \'#{pane_pid}\\t#{pane_dead}\\t#{pane_in_mode}\\t#{bracket_paste_flag}\\t#{cursor_x}\\t#{cursor_y}\\t#{pane_width}\\t#{pane_height}\\t#{pane_dead_status}\\t#{pid}\')\n    row = {\'elapsed\': time.monotonic() - started, \'text\': text, \'fields\': fields.strip().split(\'\\t\')}\n    for label, index in [(\'native\', 0), (\'tmux\', 9)]:\n        pid = int(row[\'fields\'][index])\n        current = identity(pid)\n        if label not in known and current and current[0] != \'unknown\':\n            known[label] = (pid, current[0])\n    try:\n        native = json.loads((Path(os.environ[\'CLAUDE_CONFIG_DIR\']) / \'sessions\' / (row[\'fields\'][0] + \'.json\')).read_text())\n        row[\'native\'] = {key: native.get(key) for key in (\'pid\', \'sessionId\', \'cwd\', \'status\', \'procStart\', \'pidDomain\', \'version\', \'kind\', \'entrypoint\')}\n    except (OSError, ValueError):\n        row[\'native\'] = None\n    with trace.open(\'a\') as stream:\n        stream.write(json.dumps(row) + \'\\n\')\n    return row\n\n\ndef action(label, *keys):\n    tmux(\'send-keys\', \'-t\', \'%0\', *keys)\n    state[\'actions\'].append(label)\n\n\ndef frame(payload, label):\n    assert not any((ord(c) < 32 and c not in \'\\n\\t\') or ord(c) == 127 for c in payload), \'unsupported payload controls\'\n    raw = \'\\x1b[200~\' + payload + \'\\x1b[201~\'\n    tmux(\'load-buffer\', \'-b\', \'task012\', \'-\', data=raw)\n    stored = tmux(\'save-buffer\', \'-b\', \'task012\', \'-\')\n    assert stored == raw, \'stored raw frame differs\'\n    state.setdefault(\'frames\', []).append({\'label\': label, \'utf8_hex\': stored.encode(\'utf8\').hex(), \'sha256\': hashlib.sha256(stored.encode(\'utf8\')).hexdigest()})\n    tmux(\'paste-buffer\', \'-r\', \'-d\', \'-b\', \'task012\', \'-t\', \'%0\')\n    state[\'actions\'].append(label)\n\n\ndef exact_input(row, value):\n    # Only these two finite fixture inputs, at the observed120-column layout.\n    # This is not a product composer parser or general terminal attestation.\n    parts = value.split(\'\\n\')\n    expected = [\'❯ \' + parts[0], *[\'  \' + part for part in parts[1:]]]\n    lines = [line.replace(\'\\u00a0\', \' \') for line in row[\'text\'].splitlines()]\n    matches = [i for i, line in enumerate(lines) if line.rstrip() == expected[0]]\n    assert len(matches) == 1, \'exact fixed input first line not rendered\'\n    index = matches[0]\n    assert [line.rstrip() for line in lines[index:index+len(expected)]] == expected, \'exact fixed input differs\'\n    last = expected[-1]\n    # The Unicode payload ends in ASCII on its second line; cursor x is a cell\n    # coordinate, not a Unicode character count of the CJK-containing first line.\n    assert int(row[\'fields\'][4]) == len(last) and int(row[\'fields\'][5]) == index + len(expected) - 1, \'cursor not at exact fixed input end\'\n\n\ndef settled(label):\n    time.sleep(.35)\n    state[\'snapshots\'][label] = screen()\n    return state[\'snapshots\'][label]\n\n\ntry:\n    # Only this generated private workspace and dummy API key receive consent.\n    tmux(\'-f\', \'/dev/null\', \'new-session\', \'-d\', \'-s\', \'only\', \'-x\', \'120\', \'-y\', \'40\',\n         \'-c\', str(Path.cwd()), \'exec \' + shlex.join([client, *arguments]))\n    tmux(\'set-option\', \'-g\', \'status\', \'off\')\n    tmux(\'set-window-option\', \'-t\', \'only\', \'remain-on-exit\', \'on\')\n    done = set()\n    while time.monotonic() - started < 22:\n        row = screen()\n        compact = \'\'.join(row[\'text\'].split())\n        if \'Choosethetextstyle\' in compact and \'theme\' not in done:\n            action(\'normal-theme\', \'Enter\'); done.add(\'theme\')\n        elif \'DoyouwanttousethisAPIkey?\' in compact and \'key\' not in done:\n            action(\'select-private-dummy-key\', \'Up\'); time.sleep(.35)\n            action(\'confirm-private-dummy-key\', \'Enter\'); done.add(\'key\')\n        elif \'Securitynotes:\' in compact and \'security\' not in done:\n            action(\'normal-security-notes\', \'Enter\'); done.add(\'security\')\n        elif \'Accessingworkspace:\' in compact and \'Yes,Itrustthisfolder\' in compact and \'trust\' not in done:\n            assert str(Path.cwd()) in compact\n            if \'❯No\' in compact or \'❯2.No\' in compact:\n                action(\'select-generated-workspace-trust\', \'Up\'); time.sleep(.35)\n            action(\'confirm-generated-workspace-trust\', \'Enter\'); done.add(\'trust\')\n        elif \'trust\' in done and \'?forshortcuts\' in compact:\n            settled(\'empty\')\n            break\n        time.sleep(.15)\n    else:\n        raise TimeoutError(\'ordinary onboarding or empty composer not observed\')\n    frame(\'TASK012_UNSENT\', \'type-without-submit\')\n    exact_input(settled(\'typed-ascii\'), \'TASK012_UNSENT\')\n    action(\'clear-unsent-ascii\', \'C-c\')\n    cleared = settled(\'after-clear-ascii\')\n    assert \'TASK012_UNSENT\' not in cleared[\'text\'], \'ASCII probe was not cleared\'\n    assert set(known) == {\'native\', \'tmux\'}, \'known child identities unavailable\'\n    payload = \'TASK012_UNSENT_世界\\nsecond line\'\n    frame(payload, \'bracketed-paste-without-submit\')\n    exact_input(settled(\'pasted-unicode-multiline\'), payload)\n    # Probe text is never followed by Enter. Ctrl-C is an observation, not a\n    # product clearing policy. A failure stops the finite case without retry.\n    action(\'clear-unsent-multiline\', \'C-c\')\n    cleared = settled(\'after-clear-multiline\')\n    assert \'TASK012_UNSENT\' not in cleared[\'text\'] and \'second line\' not in cleared[\'text\'], \'multiline probe was not cleared\'\n    action(\'type-native-exit\', \'-l\', \'/exit\')\n    before_exit = settled(\'native-exit-before-submit\')\n    assert \'TASK012_UNSENT\' not in before_exit[\'text\'] and \'second line\' not in before_exit[\'text\'], \'probe remains before exit\'\n    exit_lines = [line.replace(\'\\u00a0\', \' \').strip() for line in before_exit[\'text\'].splitlines()]\n    assert exit_lines.count(\'❯ /exit\') == 1, \'exact native exit composer not rendered\'\n    action(\'submit-native-exit\', \'Enter\')\n    for _ in range(20):\n        time.sleep(.1)\n        row = screen()\n        if row[\'fields\'][1] == \'1\':\n            state[\'native_exit_observed\'] = True\n            state[\'native_exit_status\'] = row[\'fields\'][8]\n            break\n    assert state.get(\'native_exit_observed\') and row[\'fields\'][8] == \'0\', \'native exit not verified\'\n    state[\'result\'] = \'observed\'\nexcept Exception as error:\n    state[\'result\'] = \'failed\'\n    state[\'error\'] = repr(error)\nfinally:\n    # The private tmux server is created under the audited root. Never inspect\n    # another server. The outer Docker driver removes the entire container.\n    try:\n        state[\'last_screen\'] = screen()\n    except Exception as error:\n        state[\'last_screen_error\'] = repr(error)\n    try:\n        tmux(\'kill-server\')\n        state[\'forced_cleanup\'] = not state.get(\'native_exit_observed\', False)\n    except Exception as error:\n        state[\'cleanup_note\'] = repr(error)\n    remaining = []\n    for _ in range(20):\n        remaining = []\n        for label, (pid, birth) in known.items():\n            current = identity(pid)\n            if current and (current[0] == \'unknown\' or current[0] == birth and current[1] not in {\'Z\', \'X\', \'x\'}):\n                remaining.append({\'label\': label, \'pid\': pid, \'observation\': current})\n        remaining_time = 32 - (time.monotonic() - started)\n        if not remaining or remaining_time <= 0:\n            break\n        time.sleep(min(.05, remaining_time))\n    state[\'known_children\'] = known\n    state[\'known_remaining\'] = remaining\n    if remaining:\n        state[\'result\'] = \'failed\'\n    Path(\'/evidence/tui-controller.json\').write_text(json.dumps(state, indent=2) + \'\\n\')\nraise SystemExit(0 if state[\'result\'] == \'observed\' else 1)\n')
 native_id=str(uuid.uuid4());report['session_id']=native_id
 # The pinned TUI actually sends HEAD / to its configured local gateway.
 from tests.support.offline_provider import Handler
 heads=[]
 all_http=[]
 original_parse=Handler.parse_request
 def record_http(self):
  valid=original_parse(self)
  if valid:
   all_http.append({'method':self.command,'path':self.path})
   (output/'all-http.json').write_text(json.dumps(all_http,indent=2)+'\n')
   if self.command=='POST':(output/'unexpected-model').touch()
  return valid
 Handler.parse_request=record_http
 def local_head(self):
  heads.append({'path':self.path,'server_address':self.server.server_address})
  if self.path != '/':
   self.reject(404,'unknown_head_path');return
  self.body(b'', 'application/json', 200)
 Handler.do_HEAD=local_head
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
 with offline_provider(steps=(), max_requests=0) as provider:
  environment['ANTHROPIC_BASE_URL']=provider.url
  Path(environment['CLAUDE_CONFIG_DIR'],'settings.json').write_text(json.dumps({'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url}))
  report['test_user_gateway_settings']={'forceLoginMethod':'gateway','forceLoginGatewayUrl':provider.url,'scope':'private user settings only; no auth/onboarding state'}
  Path('/tmp/hook-recorder.py').write_text("import json,os,sys,time\nfrom pathlib import Path\npayload=json.load(sys.stdin)\nancestors=[];pid=os.getpid()\nfor _ in range(10):\n p=Path('/proc')/str(pid)\n try:\n  stat=p.joinpath('stat').read_text().rsplit(')',1)[1].split()\n  ancestors.append({'pid':pid,'ppid':int(stat[1]),'start_ticks':stat[19],'exe':os.readlink(p/'exe'),'argv':p.joinpath('cmdline').read_bytes().decode().split('\\0')})\n  pid=int(stat[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={'payload':payload,'ancestors':ancestors,'identity_environment':{key:os.environ.get(key) for key in ['CLAUDE_CODE_SESSION_ID','CLAUDE_ENV_FILE','CLAUDE_PROJECT_DIR']},'boot':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'monotonic_ns':time.monotonic_ns()}\nwith Path('/evidence/native-hooks.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\\n')\n")
  project=workspace.work/'.claude';project.mkdir()
  project.joinpath('settings.json').write_text(json.dumps({'hooks':{event:[{'hooks':[{'type':'command','command':'/usr/local/bin/python /tmp/hook-recorder.py','timeout':3}]}] for event in ['SessionStart','SessionEnd']}}))
  try:
   result=invoke('print',['--strict-mcp-config','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--no-chrome','--permission-mode','manual'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);report['local_head_requests']=heads;report['all_http']=all_http;provider.assert_clean()
  assert result.returncode==0
  report['onboarding']=json.loads((output/'tui-controller.json').read_text())
  assert report['onboarding'].get('result')=='observed' and report['onboarding'].get('native_exit_status')=='0' and report['onboarding'].get('native_exit_observed') is True and report['onboarding'].get('forced_cleanup') is False and report['onboarding'].get('known_remaining')==[]
  report['hook_events']=[json.loads(line)['payload'] for line in (output/'native-hooks.jsonl').read_text().splitlines()]
  assert [record['hook_event_name'] for record in report['hook_events']]==['SessionStart','SessionEnd']
  assert all(record['session_id']==native_id and record['cwd']==str(workspace.work) for record in report['hook_events'])
  report['screen_snapshots']=len(report['onboarding']['snapshots'])
  assert report['provider_requests']==0 and report['provider_rejections']==[] and not any(r['method']=='POST' for r in all_http)
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:
 report['proxy_requests']=proxy_requests
 if proxy is not None:
  proxy.shutdown();proxy.server_close();proxy_thread.join(3)
  report['proxy_thread_stopped']=not proxy_thread.is_alive()
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
