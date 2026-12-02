"""Exercise exact frozen Responses helper before any native observation."""
import ast,hashlib,json,sys,urllib.request
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tests.support.offline_provider import Handler,Step,offline_provider

path=Path('../probes/TASK-011/native-embedded.py');tree=ast.parse(path.read_text())
function=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='embedded_response')
original_responses=Handler._responses
exec(compile(ast.fix_missing_locations(ast.Module(body=[function],type_ignores=[])),str(path),'exec'),globals())
Handler._responses=embedded_response
try:
 with offline_provider(steps=(Step(),)*2) as provider:
  observations=[]
  for prompt,reply,stream in [('TASK011_EMBED_NEW','TASK011_EMBED_NEW_REPLY',False),('TASK011_EMBED_NEW TASK011_EMBED_NEW_REPLY TASK011_EMBED_RESUME','TASK011_EMBED_RESUME_REPLY',True)]:
   request=urllib.request.Request(provider.url+'/v1/responses',data=json.dumps({'model':'fixture-model','input':prompt,'stream':stream}).encode(),headers={'Content-Type':'application/json'})
   with urllib.request.urlopen(request,timeout=5) as response:
    body=response.read();assert response.status==200 and reply.encode() in body
   observations.append({'stream':stream,'expected_reply':reply,'observed':True})
  provider.assert_clean();assert len(provider.requests)==2
finally:Handler._responses=original_responses
print(json.dumps({'result':'passed','capsule_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'scope':'actual local HTTP Responses helper only; no native client','observations':observations},indent=2))
