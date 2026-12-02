"""Actual saved-frame and failed-report controls for the two fixture corrections."""
import ast,copy,hashlib,json,re
from pathlib import Path
p=Path('../probes/TASK-011');source=(p/'footer-native-controller.py').read_bytes();tree=ast.parse(source)
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='footer')
context={'re':re};exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'corrected-footer','exec'),context)
frame=(p/'native-footer-first/final.txt').read_text();report=json.loads((p/'native-footer-first/footer-controller.json').read_text())
sid=report['hook_records'][0]['payload']['session_id'];line=context['footer'](frame,sid)
assert line and sid in line and 'Ready' in line
wrong=sid[:-1]+('0' if sid[-1]!='0' else '1');assert context['footer'](frame,wrong) is None

def find_block(node):
 for _,value in ast.iter_fields(node):
  if isinstance(value,list):
   for index,child in enumerate(value):
    if isinstance(child,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='hook_sid' for t in child.targets):return value[index:index+4]
    if isinstance(child,ast.AST):
     found=find_block(child)
     if found:return found
  elif isinstance(value,ast.AST):
   found=find_block(value)
   if found:return found
 return None
block=find_block(tree);assert block and len(block)==4
code=compile(ast.fix_missing_locations(ast.Module(body=block,type_ignores=[])),'corrected-hook-diagnostics','exec')
observations=[]
for label,value,expected in [('missing_main_sid',copy.deepcopy(report),True),('matching_main_sid',copy.deepcopy(report),True),('wrong_main_sid',copy.deepcopy(report),False),('different_end_sid',copy.deepcopy(report),False)]:
 if label=='matching_main_sid':value['session_id']=sid
 if label=='wrong_main_sid':value['session_id']=wrong
 if label=='different_end_sid':value['hook_records'][1]['payload']['session_id']=wrong
 try:exec(code,{'report':value});passed=True
 except AssertionError:passed=False
 assert passed==expected
 observations.append({'case':label,'diagnostics_accept':passed,'expected':expected})
print(json.dumps({'result':'passed','native_invocations':0,'controller_sha256':hashlib.sha256(source).hexdigest(),'actual_saved_frame_full_sid_match':True,'wrong_full_sid_refused':True,'cleanup_controls':observations,'scope':'saved native frame/report replay only; no native draft/resize/completion proof'},indent=2))
