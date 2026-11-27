import ast,hashlib,json
from pathlib import Path
root=Path(__file__).parent
source=(root/'native-writer-proof.py').read_text();tree=ast.parse(source)
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='controller' for x in n.targets))
controller=ast.literal_eval(assignment.value)
# Preserve the exact failed first substantive proof script: extra legitimate pins
# made conservative st_nlink==1 revocation return unknown, as designed.
old=source
for node in ast.walk(ast.parse(old)):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and 'ancestors=[]' in node.value:
  value=node.value.replace("writer_snapshot(payload['session_id'], peer, None)","writer_snapshot(payload['session_id'], peer, 'hook-' + payload['hook_event_name'])")
  old=old.replace(ast.get_source_segment(old,node),repr(value),1);break
assert hashlib.sha256(old.encode()).hexdigest()==json.loads((root/'native-writer-proof2/driver.json').read_text())['script_sha256']
(root/'native-writer-proof2.py').write_text(old)
# Continuous backend control: ordinary second native view and new turn, no unload.
start=controller.index("    rpc = NativeRPC(",controller.index("    report['old_writer_before_unload']"))
end=controller.index("    report['second_view']",start)
continuous=controller[:start]+controller[end:]
continuous=continuous.replace("!= (report['new_writer']['device'], report['new_writer']['inode'])","== (report['new_writer']['device'], report['new_writer']['inode'])")
continuous=continuous.replace("assert not witness_state(report['old_writer'])['writer_lock_held']","assert witness_state(report['old_writer'])['writer_lock_held']")
ast.parse(continuous)
variant=source.replace(ast.get_source_segment(source,assignment.value),repr(continuous),1)
ast.parse(variant);(root/'native-writer-continuous.py').write_text(variant)
# A managed helper that exceeds native End's 3s cap must die before writer reload.
variant=source
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and 'ancestors=[]' in node.value:
  recorder=node.value+"\nif payload['hook_event_name'] == 'SessionEnd':\n time.sleep(4)\n Path('/evidence/UNEXPECTED-end-survived-timeout').touch()\n"
  variant=variant.replace(ast.get_source_segment(variant,node),repr(recorder),1);break
else:raise RuntimeError('recorder absent')
variant=variant.replace("    report['result'] = 'passed'","    assert not Path('/evidence/UNEXPECTED-end-survived-timeout').exists()\n    report['end_timeout_marker_absent'] = True\n    report['result'] = 'passed'",1)
assert 'end_timeout_marker_absent' in variant
ast.parse(variant);(root/'native-writer-end-timeout.py').write_text(variant)
