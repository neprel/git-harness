import ast
from pathlib import Path
root=Path(__file__).parent
source=(root/'native-writer-hook-order.py').read_text();tree=ast.parse(source)
assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='controller' for x in n.targets))
controller=ast.literal_eval(assignment.value)
old=(root/'writer-witness-helper.py').read_text();new=(root/'writer-proof-helper.py').read_text()
wrapper='''
def writer_snapshot(native_id, peer_pid=None, label=None):
    result = capture_writer(native_id, peer_pid, label)
    result['device'], result['inode'] = result['object']
    return result

def witness_state(record):
    result = inspect_writer(record)
    return {'writer_lock_held': result == 'current', 'classification': result}
'''
assert old in controller;controller=controller.replace(old,new+wrapper,1)
needle="    report['old_writer_before_unload'] = witness_state(report['old_writer'])"
assert needle in controller
controller=controller.replace(needle,needle+'''
    assert report['old_writer_before_unload']['classification'] == 'current'
    report['negative_proof_checks'] = {}
    import copy
    for key, change in [
        ('wrong_boot', lambda r: r['peer'].__setitem__('boot', 'not-this-boot')),
        ('wrong_birth', lambda r: r['peer'].__setitem__('start', '0')),
        ('wrong_executable', lambda r: r['peer'].__setitem__('exe_sha256', '0' * 64)),
        ('wrong_object', lambda r: r.__setitem__('object', [86, 1])),
        ('wrong_coordinator', lambda r: r.__setitem__('coordinator', [86, 1])),
        ('foreign_witness', lambda r: r.__setitem__('witness', '/tmp/unrelated.lock')),
    ]:
        altered = copy.deepcopy(report['old_writer']); change(altered)
        report['negative_proof_checks'][key] = inspect_writer(altered)
        assert report['negative_proof_checks'][key] == 'unknown'
    symlink = Path('/evidence/writer-proof/symlink-negative')
    symlink.symlink_to(report['old_writer']['witness'])
    altered = copy.deepcopy(report['old_writer']); altered['witness'] = str(symlink)
    report['negative_proof_checks']['symlink_witness'] = inspect_writer(altered)
    assert report['negative_proof_checks']['symlink_witness'] == 'unknown'
    unrelated = Path('/evidence/writer-proof/unrelated-empty'); unrelated.touch(mode=0o600)
    altered['witness'] = str(unrelated)
    report['negative_proof_checks']['replaced_witness'] = inspect_writer(altered)
    assert report['negative_proof_checks']['replaced_witness'] == 'unknown'
''',1)
needle="        report['old_writer_after_unload'] = witness_state(report['old_writer'])"
assert needle in controller;controller=controller.replace(needle,needle+"\n        assert report['old_writer_after_unload']['classification'] == 'revoked'",1)
controller=controller.replace("headers = dict(line.lower().split(': ', 1) for line in lines[1:] if ': ' in line)","headers = {key.lower(): value for line in lines[1:] if ': ' in line for key, value in [line.split(': ', 1)]}")
controller=controller.replace(".digest()).decode().lower()", ".digest()).decode()")
(root/'pty-writer-proof-controller.py').write_text(controller)
ast.parse(controller)
source=source.replace(ast.get_source_segment(source,assignment.value),repr(controller),1)
# Recorder observes native FD ownership but publishes no extra witness links.
recorder_tree=ast.parse(source)
for node in ast.walk(recorder_tree):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'ancestors=[]' in node.args[0].value:
        value=node.args[0].value
        value=value.replace("writer_snapshot(payload['session_id'], peer, 'hook-' + payload['hook_event_name'])", "writer_snapshot(payload['session_id'], peer, None)")
        source=source.replace(ast.get_source_segment(source,node.args[0]),repr(value),1)
        break
ast.parse(source);(root/'native-writer-proof.py').write_text(source)
