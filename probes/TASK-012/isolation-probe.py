"""Inside the disposable Docker namespace: audit a synthetic child before any native client."""

import hashlib
import json
import os
import platform
import socket
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import IsolationUnavailable, enable_loopback, run_audited_client, verify_audit, verify_isolation

report = {'platform': sys.platform, 'architecture': platform.machine(),
          'kernel': platform.release(), 'native_clients_executed': 0,
          'proc_executable': os.readlink('/proc/self/exe'),
          'strace_sha256': hashlib.sha256(Path('/usr/bin/strace').read_bytes()).hexdigest()}
try:
    enable_loopback()
    report['confinement'] = verify_isolation()
    with tempfile.TemporaryDirectory(prefix='task012-audit-') as temporary:
        root = Path(temporary)
        home = root / 'home'
        home.mkdir()
        environment = {'HOME': str(home), 'PATH': '/usr/bin:/bin'}
        report['mandatory_child_audit'] = verify_audit(environment=environment, cwd=root, strace='/usr/bin/strace')
        with socket.socket() as listener:
            listener.bind(('127.0.0.1', 0))
            listener.listen(2)
            command = ('import socket;socket.create_connection(('
                       f'"127.0.0.1",{listener.getsockname()[1]}),1).close();print("AUDIT_FIXED")')
            trace = root / 'allowed.trace'
            result = run_audited_client([sys.executable, '-c', command],
                environment=environment, cwd=root, trace=trace,
                strace='/usr/bin/strace', timeout=15)
            report['allowed_audit'] = {'exit': result.returncode,
                'stdout': result.stdout.decode(), 'stderr': result.stderr.decode(),
                'captured_loopback_connect': 'connect(' in trace.read_text() and
                                             '127.0.0.1' in trace.read_text()}
            if result.returncode != 0 or result.stdout.strip() != b'AUDIT_FIXED' or not report['allowed_audit']['captured_loopback_connect']:
                raise IsolationUnavailable('synthetic loopback syscall audit did not pass')
        command = ('import socket\ntry: socket.create_connection(("198.51.100.1",443),1)'
                   '\nexcept OSError: pass')
        try:
            run_audited_client([sys.executable, '-c', command], environment=environment,
                cwd=root, trace=root / 'denied.trace', strace='/usr/bin/strace', timeout=15)
        except IsolationUnavailable as error:
            if str(error) != 'native client attempted non-loopback connection':
                raise
            report['blocked_external_attempt_rejected_by_audit'] = True
        else:
            raise IsolationUnavailable('audit failed to reject external attempt')
    report['result'] = 'passed'
except (IsolationUnavailable, OSError) as error:
    report['result'] = 'unavailable'
    report['reason'] = str(error)
Path('/evidence').mkdir()
Path('/evidence/preflight.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'] == 'passed' else 4)
