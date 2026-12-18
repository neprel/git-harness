"""Synthetic Git-ignore and adapter-context discovery; never invokes Native."""
import hashlib
import json
import subprocess
import tempfile
from dataclasses import replace
from pathlib import Path

from git_harness.commands.config import artifact_ignores
from git_harness.configuration import configuration_prefix
from git_harness.defaults import Environment
from git_harness.history import HistoryConflict, HistoryStore, NativeCursor, SourceIdentity
from git_harness.session import NativeSession, Target, _runtime_directory
from git_harness.harnesses.codex import read_context as codex
from git_harness.harnesses.claude import read_context as claude
from git_harness.harnesses.pi import read_context as pi
from git_harness.harnesses.opencode import read_context as opencode
from git_harness.harnesses.antigravity import read_context as agy

SID='10000000-0000-4000-8000-000000000000'
CODEX_SID='01900000-0000-7000-8000-000000000001'
OPEN_SID='ses_22222222222242228222222222222222'
rows=[]
with tempfile.TemporaryDirectory(prefix='gh-task055-discovery-') as temporary:
    root=Path(temporary).resolve()
    settings=[('default','.harness','agent.json',None),
              ('custom','.sessions','cycle.json',None),
              ('literal-names','sessions box','worker [1].json',None),
              ('temporary-collision','.git-harness-config-records','.git-harness-config-public.json',None),
              ('public-pid-collision','watchers','0123456789abcdef0123456789abcdef.pid',None),
              ('runtime-name-collision','.agent.json.runtime','agent.json',None),
              ('explicit-file','.sessions','cycle.json','explicit/chosen.json')]
    for label,directory,filename,explicit in settings:
        repo=root/label;repo.mkdir()
        subprocess.run(['git','init','--quiet',str(repo)],check=True,capture_output=True)
        env=Environment.from_environ({'GIT_HARNESS_DIR':directory,'GIT_HARNESS_FILE':filename})
        (repo/'.gitignore').write_text(artifact_ignores(env))
        selected=repo/explicit if explicit else repo/directory/filename
        selected.parent.mkdir(parents=True,exist_ok=True)
        target=Target(selected,repo)
        _runtime_directory(target)
        store=HistoryStore(target,env)
        _runtime_directory(store.lock_target)
        # Existing worker launch writes this same private PID rule before records.
        for kind in ['watchers','timers']:
            folder=selected.parent/kind;folder.mkdir(exist_ok=True)
            (folder/'.gitignore').write_text('*.pid\n')
        checks=[(selected,False,'persistent descriptor'),
                (store.index_path,False,'persistent index'),
                (store.root/'2026-12-17.001.jsonl',False,'persistent JSONL'),
                (target.runtime_directory/'owners.json',True,'local owner proof'),
                (target.runtime_directory/'mutation.lock',True,'local lock'),
                (store.runtime/'import.json',True,'local pending import'),
                (selected.parent/'watchers'/'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.pid',True,'worker PID'),
                (selected.parent/'timers'/'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.pid',True,'timer PID'),
                (repo/'nested'/(configuration_prefix(env)+'TEMP'),True,'atomic config temporary')]
        records=[]
        for path,expected,purpose in checks:
            relative=str(path.relative_to(repo))
            result=subprocess.run(['git','-C',str(repo),'check-ignore','--no-index','--quiet','--',relative],capture_output=True)
            assert result.returncode in (0,1),(label,purpose,result.stderr)
            actual=result.returncode==0;assert actual==expected,(label,relative,actual,expected)
            records.append({'path':relative,'purpose':purpose,'ignored':actual})
        rows.append({'case':label,'patterns':artifact_ignores(env).splitlines(),'checks':records})
    a=root/'computer-A';b=root/'computer-B';cwd=a/'project/agents/developer/1';moved=b/'renamed/agents/developer/1'
    for p in [cwd,moved,a/'home',b/'home']:p.mkdir(parents=True)
    contexts=[]
    native=NativeSession('codex',CODEX_SID,cwd)
    contexts.append(('codex',native,codex.encode(native,a/'home/.codex'),lambda n:codex.home(n),'home'))
    native=NativeSession('claude',SID,cwd)
    contexts.append(('claude',native,claude.encode(native,a/'home/.claude'),lambda n:claude.home(n),'home'))
    native=NativeSession('pi',SID,cwd);agent=a/'home/.pi/agent';folder=agent/'sessions/known'
    contexts.append(('pi',native,pi.encode(native,agent_dir=agent,session_file=folder/'session.jsonl',session_dir=folder),lambda n:pi.decode(n)['agent_directory'],'agent_directory'))
    native=NativeSession('opencode',OPEN_SID,cwd);origin={'version':1,'mode':'managed','service_file':str(a/'state/opencode/service.json'),'database':str(a/'data/opencode/opencode.db')}
    contexts.append(('opencode',native,opencode.encode(origin,cwd),lambda n:opencode.parse(n.history_context,n.session_id).launch_directory,'origin.database'))
    native=NativeSession('antigravity',SID,cwd)
    contexts.append(('antigravity',native,agy.encode(native,a/'home'),lambda n:agy.home(n),'home'))
    findings=[]
    def paths(value,prefix=''):
        if isinstance(value,dict):
            return [field for k,v in value.items() for field in paths(v,prefix+'.'+k if prefix else k)]
        return [prefix] if isinstance(value,str) and Path(value).is_absolute() else []
    for name,native,context,read,key in contexts:
        captured=replace(native,history_context=context);read(captured)
        record=json.loads(context);absolute=paths(record)
        changed=json.loads(context)
        if '.' in key:
            outer,inner=key.split('.');changed[outer][inner]='relative-native-path'
        else:changed[key]='relative-native-path'
        try:read(replace(native,history_context=json.dumps(changed)))
        except (HistoryConflict,ValueError):relative_rejected=True
        else:relative_rejected=False
        assert relative_rejected,name
        try:read(replace(captured,launch_directory=moved))
        except (HistoryConflict,ValueError):relocation='rejects mismatched current cwd'
        else:relocation='retains old captured origin; does not rebase'
        findings.append({'harness':name,'absolute_context_fields':absolute,'valid_current_format_readable':True,
                         'relative_substitution_rejected':True,'changed_current_cwd':relocation})
    store=HistoryStore(Target(cwd/'descriptor.json',cwd))
    native=NativeSession('codex',CODEX_SID,cwd);original=codex.encode(native,a/'home/.codex')
    cursor=NativeCursor('codex',CODEX_SID,'synthetic',0,hashlib.sha256(b'').hexdigest())
    source=SourceIdentity('codex',CODEX_SID)
    with store.writer(create=True) as writer:
        writer.checkpoint(source,(),cursor,initialize_source=True,history_context=original)
        writer.checkpoint(source,(),cursor,validated_from=cursor,history_context=None)
        assert writer.snapshot.sessions[source.key].history_context==original
        try:writer.checkpoint(source,(),cursor,validated_from=cursor,history_context=codex.encode(native,b/'home/.codex'))
        except HistoryConflict:conflict=True
        else:conflict=False
        assert conflict
print(json.dumps({'scope':'synthetic temporary repos/contexts; no owner or Native data read','ignore_cases':rows,
                  'five_adapter_contexts':findings,'existing_context_not_erased_by_none':True,
                  'different_known_context_refused':True,'temporary_repositories_removed':True},indent=2))
