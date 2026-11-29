from dataclasses import asdict, replace
import sys
import psutil
import pytest
from git_harness import session, activation as binding
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.unit.test_activation import activation as activation
from tests.unit.test_native_contexts import Adapter


def test_retained_enrollment_refuses_context_from_another_boot(activation, processes):
    target, adapter, make_native = activation
    native = replace(make_native(), history_context='original-enrolled-origin')
    session.register(target, native, adapter, 2)
    proc = psutil.Process(native.owner.process.pid)
    proc.terminate()
    proc.wait(timeout=3)
    child = processes.spawn([sys.executable, '-c', 'import time;time.sleep(60)'])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    other = Adapter('other')
    current = session.register(target, NativeSession('other', 'OTHER', target.launch_directory,
        owner=RuntimeOwner('', identity, 'other-runtime')), other, 2,
        adapters={adapter.name: adapter, other.name: other})
    entries = session._proofs(target)
    slot = entries[session._digest(current)]['native_contexts'][adapter.name]
    assert slot['boot'] == native.invocation.key.boot
    slot['boot'] = 'os-boot-v1:' + ('0' * 64 if native.invocation.key.boot[-64:] != '0' * 64 else '1' * 64)
    session.atomic_json(target.runtime_directory/'owners.json', {'version':1,'entries':entries,
        'enrollments':[asdict(e) for e in binding.known_enrollments(target)]})
    with pytest.raises(GitHarnessError):
        session.retained_native_sessions(target, adapter.name, native.session_id)
