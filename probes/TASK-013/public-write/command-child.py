"""Ordinary CLI with a synthetic source and the inherited real OpenCode writer."""
import json,os,sys
from pathlib import Path
import git_harness
assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
sys.path.insert(0,'/workspace/works')
from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.harnesses.opencode.api import Client
from git_harness.history import HistoryStore,SourceIdentity
from git_harness.session import Target
from tests.support.history_harness import HistoryHarness

mode,registration,launch,source_root=sys.argv[1:]
record=Path('/evidence/import-attempt.json')
original=Client.import_history
fresh=None
def observed(self,payload,cwd,timeout):
    global fresh
    assert mode=='import' and not record.exists(),'native import must not be repeated'
    fresh=json.loads(payload)['info']['id']
    record.write_text(json.dumps({'attempts':1,'session_id':fresh})+'\n')
    return original(self,payload,cwd,timeout)
Client.import_history=observed
class InterruptedRead(Adapter):
    # No write override: exercise public Adapter.write_history and defaults.
    def read_history(self,request):
        if mode=='import' and request.session.session_id==fresh:
            raise OSError('controlled interruption after common candidate persistence')
        return super().read_history(request)
HARNESSES['fixture']=HistoryHarness('fixture',Path(source_root))
HARNESSES['opencode']=InterruptedRead()
target=Target(Path(registration),Path(launch))
os.chdir(target.launch_directory)
code=main(['sync','--target',str(target.path),'--harness','opencode','--json'])
raise SystemExit(code)
