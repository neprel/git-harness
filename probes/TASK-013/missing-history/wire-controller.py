"""Observe pinned absence DTOs through a verified owned native origin; no TUI/model."""
import base64,json,os,subprocess,sys,time,urllib.error,urllib.request,uuid
from pathlib import Path
import git_harness,psutil
from git_harness.harnesses.opencode import origin
from git_harness.harnesses.opencode.api import Client,Endpoint
from git_harness.processes import ProcessIdentity
assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
client=sys.argv[1];root=Path.cwd();out=Path('/evidence');env=dict(os.environ);report={}
def request(path,body=None):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(info['url']+path,data=data,headers={'Authorization':auth,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=3) as response:status=response.status;content_type=response.headers.get('Content-Type');raw=response.read(16385)
    except urllib.error.HTTPError as error:
        with error:status=error.code;content_type=error.headers.get('Content-Type');raw=error.read(16385)
    assert len(raw)<=16384
    return {'status':status,'content_type':content_type,'body':json.loads(raw)}
try:
    started=subprocess.run([client,'service','start'],env=env,cwd=root,capture_output=True,text=True,timeout=15)
    assert started.returncode==0,started.returncode
    info=json.loads((Path(env['XDG_STATE_HOME'])/'opencode/service.json').read_text())
    auth='Basic '+base64.b64encode(('opencode:'+info['password']).encode()).decode()
    backend=ProcessIdentity(info['pid'],psutil.Process(info['pid']).create_time())
    # Create only an empty owned fixture session to initialize/positively check DB access.
    created=request('/api/session',{'title':'missing-history-empty-positive-control','location':{'directory':str(root)}})
    assert created['status']==200
    existing=created['body']['data']['id']
    selected=origin.capture(backend,info['url']);api,actual=origin.connect(selected,instance=backend)
    assert actual==backend
    api._info(time.monotonic()+3)
    assert api.export(existing,root,3).events==()
    unknown='ses_'+uuid.uuid4().hex
    report['session_get']=request('/api/session/'+unknown)
    report['session_export']=request('/api/experimental/session/'+unknown+'/export')
    assert report['session_get']['status']==report['session_export']['status']==404
    report['active']=request('/api/session/active')
    assert report['active']['status']==200 and unknown not in report['active']['body']['data']
    api._info(time.monotonic()+3);origin.recheck(selected,backend,api)
    assert api.export(existing,root,3).events==()
    report['verified_origin_before_after']=True
    report['positive_empty_session_read_before_after']=True
    report['unknown_sid']=unknown
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
    stopped=subprocess.run([client,'service','stop'],env=env,cwd=root,capture_output=True,text=True,timeout=15)
    report['native_service_stop_exit']=stopped.returncode
    (out/'wire-controller.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and report['native_service_stop_exit']==0 else 1)
