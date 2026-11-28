"""Exercise exact generated capsule counter through actual local Responses HTTP."""
import ast,hashlib,json,os,sys,tempfile,threading,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tests.support.offline_provider import Handler,Step,offline_provider

capsule=Path('../probes/TASK-011/native-footer.py')
tree=ast.parse(capsule.read_text())
function=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='counted_responses')
# Use the actual frozen fixture function, without executing capsule setup/native code.
code=compile(ast.fix_missing_locations(ast.Module(body=[function],type_ignores=[])),str(capsule),'exec')
original_responses=Handler._responses
counter_lock=threading.Lock()
with tempfile.TemporaryDirectory() as directory:
 out=Path(directory)
 (out/'footer-provider-count.json').write_text('{"requests":0}\n')
 exec(code,globals())
 Handler._responses=counted_responses
 try:
  with offline_provider(steps=(Step(text='fixed'),)*2) as provider:
   observations=[]
   for sequence,stream in enumerate((False,True),1):
    request=urllib.request.Request(provider.url+'/v1/responses',data=json.dumps({'model':'fixture-model','input':'synthetic','stream':stream}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=5) as response:
     body=response.read()
     assert response.status==200 and b'fixed' in body
    count=json.loads((out/'footer-provider-count.json').read_text())['requests']
    assert count==sequence==len(provider.requests)
    observations.append({'stream':stream,'counter':count,'actual_requests':len(provider.requests)})
   provider.assert_clean()
   assert [path for path,_ in provider.requests]==['/v1/responses']*2
 finally:Handler._responses=original_responses
print(json.dumps({'result':'passed','capsule_sha256':hashlib.sha256(capsule.read_bytes()).hexdigest(),'scope':'actual local HTTP fixture Responses counter, no native client','observations':observations},indent=2))
