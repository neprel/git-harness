import ast
from pathlib import Path
root=Path(__file__).parent;source=(root/'native-writer-continuous.py').read_text();tree=ast.parse(source)
a=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='controller' for x in n.targets));c=ast.literal_eval(a.value)
needle="                if reply_at is not None and (completed or replayed) and quit_at is None:"
assert needle in c
c=c.replace(needle,"""                if completed and name == 'first' and 'idle_writer_proof' not in state:
                    rollouts = list(Path(os.environ['CODEX_HOME']).glob('sessions/**/*.jsonl'))
                    sid = json.loads(rollouts[0].read_text().splitlines()[0])['payload']['session_id']
                    peer = metadata(sid)['peer'][0]
                    proof = writer_snapshot(sid, peer, 'one-continuous-idle-writer')
                    state['idle_writer_proof'] = proof
                    folder = Path(os.environ['CODEX_HOME']) / 'thread-writer-locks'
                    def shape():
                        return sorted((str(p.name), p.stat().st_ino, p.stat().st_size, p.stat().st_mtime_ns, p.stat().st_mode, p.stat().st_nlink) for p in folder.iterdir())
                    before = shape()
                    state['idle_readonly_checks'] = []
                    for _ in range(5):
                        state['idle_readonly_checks'].append(inspect_writer(proof))
                        time.sleep(.1)
                    assert state['idle_readonly_checks'] == ['current'] * 5
                    assert before == shape()
                    state['native_lock_namespace_unchanged_by_inspection'] = True
"""+needle,1)
c=c.replace("report['old_writer'] = writer_snapshot(native_id, report['before_resume']['peer'][0], 'before-unload')","report['old_writer'] = report['first_view']['idle_writer_proof']",1)
c=c.replace("== (report['new_writer']['device'], report['new_writer']['inode'])","!= (report['new_writer']['device'], report['new_writer']['inode'])",1)
c=c.replace("assert witness_state(report['old_writer'])['writer_lock_held']","assert inspect_writer(report['old_writer']) == 'revoked'",1)
ast.parse(c);source=source.replace(ast.get_source_segment(source,a.value),repr(c),1);ast.parse(source)
(root/'native-writer-stability.py').write_text(source);(root/'pty-writer-stability-controller.py').write_text(c)
