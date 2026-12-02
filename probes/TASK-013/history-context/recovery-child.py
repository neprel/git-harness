"""Native import fixture plus actual common persistence/recovery in fresh processes.

The fixture writer uses product API/codec/context helpers. Product public WRITE
remains unsupported; this does not assert public writer acceptance.
"""
import json,os,sys,uuid
from dataclasses import asdict
from pathlib import Path

import git_harness
assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
sys.path.insert(0,'/workspace/works')
import psutil
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import WriteHistoryResult
from git_harness.harnesses.opencode import origin,read_context
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.harnesses.opencode.history import serialize
from git_harness.history import HistoryStore,SyncRequest,synchronize
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession,Target
from tests.support.history_harness import HistoryHarness

mode,registration,launch,source_root=sys.argv[1:]
class ImportFixture(Adapter):
    fresh=None
    def write_history(self,request):
        assert mode=='import','recovery/checkpoint must never repeat native import'
        record=Path('/evidence/import-attempt.json')
        assert not record.exists(),'only one import attempt is authorized'
        info=json.loads((Path(os.environ['XDG_STATE_HOME'])/'opencode/service.json').read_text())
        process=psutil.Process(info['pid'])
        selected=origin.capture(ProcessIdentity(process.pid,process.create_time()),info['url'])
        assert selected['service_file']==str((Path(os.environ['XDG_STATE_HOME'])/'opencode/service.json').resolve())
        client,backend=origin.connect(selected)
        self.fresh='ses_'+uuid.uuid4().hex
        payload,losses=serialize(request.events,self.fresh,request.launch_directory,timestamp='2026-11-28T00:00:00Z',provider_id='fixture',model_id='test')
        record.write_text(json.dumps({'attempts':1,'session_id':self.fresh})+'\n')
        snapshot=client.import_history(payload,request.launch_directory,request.timeout)
        origin.recheck(selected,backend,client)
        context=read_context.encode(selected,request.launch_directory,backend=backend,imported_cursor=snapshot.cursor,projection=request.projection)
        native=NativeSession('opencode',self.fresh,request.launch_directory,history_context=context)
        return WriteHistoryResult(native,request.projection,True,losses)
    def read_history(self,request):
        if mode=='import' and request.session.session_id==self.fresh:
            raise OSError('fixture interruption after durable verified candidate persistence')
        return super().read_history(request)

try:
    source=HistoryHarness('fixture',Path(source_root))
    result=synchronize(HistoryStore(Target(Path(registration),Path(launch))),{'fixture':source,'opencode':ImportFixture()},dict(os.environ),SyncRequest(8,harness='opencode'))
    print(json.dumps({'result':result.public(),'mode':mode,'exit':0}));raise SystemExit(0)
except GitHarnessError as error:
    print(json.dumps({'error':error.code,'exit':int(error.exit_code),'mode':mode}));raise SystemExit(error.exit_code)
