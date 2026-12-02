"""Generate one authorized private directory-mode fault, no native file edits."""
import ast
from pathlib import Path
root=Path(__file__).parent
source=(root/'native-writer-proof.py').read_text();tree=ast.parse(source)
a=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='controller' for x in n.targets))
c=ast.literal_eval(a.value)
needle="    assert report['old_writer_before_unload']['writer_lock_held']\n"
assert needle in c
c=c.replace(needle,needle+'''
    import errno, stat
    lock_directory = Path(os.environ['CODEX_HOME']) / 'thread-writer-locks'
    original_directory_mode = stat.S_IMODE(lock_directory.stat().st_mode)
    canary = lock_directory / ('.task011-permission-canary-' + uuid.uuid4().hex)
    canary.write_bytes(b'private directory permission control')
    def security(pid):
        fields = dict(line.split(':', 1) for line in (Path('/proc') / str(pid) / 'status').read_text().splitlines() if ':' in line)
        return {key: fields[key].strip() for key in ['Uid', 'Gid', 'CapEff', 'CapPrm', 'CapBnd', 'NoNewPrivs']}
    report['directory_fault'] = {
        'controller': security(os.getpid()),
        'native_peer': security(report['before_resume']['peer'][0]),
        'native_task_ids_before': sorted(int(p.name) for p in (Path('/proc') / str(report['before_resume']['peer'][0]) / 'task').iterdir()),
        'original_mode': oct(original_directory_mode),
        'fault_mode': '0o500',
    }
    for identity in ['controller', 'native_peer']:
        effective = int(report['directory_fault'][identity]['CapEff'], 16)
        assert effective & ((1 << 1) | (1 << 2) | (1 << 3)) == 0
        assert report['directory_fault'][identity]['Uid'].split()[1] == str(os.geteuid())
    lock_directory.chmod(0o500)
    assert stat.S_IMODE(lock_directory.stat().st_mode) == 0o500
    try:
        canary.unlink()
    except OSError as error:
        report['directory_fault']['effective_unlink_denial_errno'] = error.errno
        assert error.errno in {errno.EACCES, errno.EPERM}
    else:
        raise AssertionError('directory fault ineffective: unlink succeeded')
''',1)
c=c.replace("        assert report['old_writer_after_unload']['classification'] == 'revoked'", "        report['old_object_after_unload'] = {'path_exists': Path(report['old_writer']['native_path']).exists(), 'kernel_locks': holders(Path(report['old_writer']['witness']).stat()), 'link_count': Path(report['old_writer']['witness']).stat().st_nlink}",1)
c=c.replace("    assert (report['old_writer']['device'], report['old_writer']['inode']) != (report['new_writer']['device'], report['new_writer']['inode'])\n    assert not witness_state(report['old_writer'])['writer_lock_held']", """    report['old_proof_after_reload'] = witness_state(report['old_writer'])
    report['same_pinned_object_reacquired'] = report['old_writer']['object'] == report['new_writer']['object']
    report['candidate_reports_old_current_after_observed_unload'] = report['old_proof_after_reload']['classification'] == 'current'
    report['directory_fault']['native_task_ids_after'] = sorted(int(p.name) for p in (Path('/proc') / str(report['after_resume']['peer'][0]) / 'task').iterdir())
    report['native_lock_size_after_reload'] = Path(report['old_writer']['native_path']).stat().st_size
    assert report['native_lock_size_after_reload'] == 0
""",1)
needle="finally:\n    stopped = subprocess.run([client, 'app-server', 'daemon', 'stop']"
assert needle in c
c=c.replace(needle,"""finally:
    if 'original_directory_mode' in globals():
        lock_directory.chmod(original_directory_mode)
        report.setdefault('directory_fault', {})['restored_mode'] = oct(stat.S_IMODE(lock_directory.stat().st_mode))
        assert stat.S_IMODE(lock_directory.stat().st_mode) == original_directory_mode
        canary.unlink(missing_ok=True)
    stopped = subprocess.run([client, 'app-server', 'daemon', 'stop']""",1)
c=c.replace('quit_at = now','quit_at = time.monotonic()')
ast.parse(c);source=source.replace(ast.get_source_segment(source,a.value),repr(c),1)
# Add file-operation observation to the existing audited strace path without
# altering syscall-network auditing, isolation or positive child control.
wrapper="""#!/usr/local/bin/python
import os,sys
args=sys.argv[1:]
index=args.index('trace=connect,sendto,sendmsg,sendmmsg')
args[index] += ',unlink,unlinkat,chmod,fchmodat,flock'
os.execv('/usr/bin/strace', ['/usr/bin/strace', *args])
"""
needle="    report['audit_control'] = verify_audit("
idx=source.index(needle)
source=source[:idx]+"    Path('/tmp/strace-directory-fault').write_text("+repr(wrapper)+")\n    Path('/tmp/strace-directory-fault').chmod(0o700)\n"+source[idx:]
source=source.replace("strace='/usr/bin/strace'", "strace='/tmp/strace-directory-fault'")
source=source.replace("assert len(provider.requests) == 4", "assert len(provider.requests) >= 2")
needle="    report['result'] = 'passed'"
assert needle in source
source=source.replace(needle,"""    native_path = controller_result['old_writer']['native_path']
    lines = (output / 'exec.trace').read_text().splitlines()
    denied_native_unlinks = [line for line in lines if native_path in line and ('unlink(' in line or 'unlinkat(' in line) and ('EACCES' in line or 'EPERM' in line)]
    report['native_lock_unlink_denials'] = denied_native_unlinks
    assert denied_native_unlinks, 'native unlink denial not captured'
    tids = controller_result['directory_fault']['native_task_ids_before'] + controller_result['directory_fault'].get('native_task_ids_after', [])
    report['native_denial_thread_ids_verified'] = all(int(line.split()[0]) in tids for line in denied_native_unlinks)
    assert report['native_denial_thread_ids_verified']
    report['result'] = 'passed'""",1)
ast.parse(source);(root/'pty-writer-directory-fault-controller.py').write_text(c);(root/'native-writer-directory-fault.py').write_text(source)
